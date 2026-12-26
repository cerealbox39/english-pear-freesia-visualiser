import { DURATION, BREATH_START, BREATH_END, SNAP_AT, breathAmount } from "./timeline.js";

function clamp01(v) {
  return Math.min(1, Math.max(0, v));
}

function smoothstep(edge0, edge1, x) {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}

function makePinkNoise(ctx, seconds = 2.4) {
  const buffer = ctx.createBuffer(1, Math.floor(ctx.sampleRate * seconds), ctx.sampleRate);
  const data = buffer.getChannelData(0);
  let b0 = 0;
  let b1 = 0;
  let b2 = 0;
  let b3 = 0;
  let b4 = 0;
  let b5 = 0;
  let b6 = 0;
  for (let i = 0; i < data.length; i += 1) {
    const white = Math.random() * 2 - 1;
    b0 = 0.99886 * b0 + white * 0.0555179;
    b1 = 0.99332 * b1 + white * 0.0750759;
    b2 = 0.969 * b2 + white * 0.153852;
    b3 = 0.8665 * b3 + white * 0.3104856;
    b4 = 0.55 * b4 + white * 0.5329522;
    b5 = -0.7616 * b5 - white * 0.016898;
    data[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362) * 0.11;
    b6 = white * 0.115926;
  }
  return buffer;
}

function makeImpulse(ctx, seconds = 1.7, decay = 2.8) {
  const length = Math.floor(ctx.sampleRate * seconds);
  const impulse = ctx.createBuffer(2, length, ctx.sampleRate);
  for (let c = 0; c < 2; c += 1) {
    const data = impulse.getChannelData(c);
    for (let i = 0; i < length; i += 1) {
      data[i] = (Math.random() * 2 - 1) * (1 - i / length) ** decay;
    }
  }
  return impulse;
}

function stageWeights(t) {
  const pear = 1 - smoothstep(4.2, 6.2, t);
  const freesia = smoothstep(4.4, 6.4, t) * (1 - smoothstep(10.2, 11.6, t));
  const woods = smoothstep(10.4, 11.8, t);
  return { pear, freesia, woods };
}

export class OrchardAudio {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.muted = false;
    this.running = false;
    this.nodes = [];
    this.timers = [];
    this.gains = {};
    this.playedLeaves = new Set();
    this.playedBirds = new Set();
    this.pluckPlayed = false;
    this.pictureStarted = false;
    this.pictureOrigin = 0;
  }

  async start() {
    this.stop();
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AudioCtx();
    if (this.ctx.state === "suspended") {
      await this.ctx.resume();
    }

    const ctx = this.ctx;
    this.master = ctx.createGain();
    this.master.gain.value = this.muted ? 0 : 0.0001;
    this.master.connect(ctx.destination);
    this.captureDest = ctx.createMediaStreamDestination();
    this.master.connect(this.captureDest);

    const compressor = ctx.createDynamicsCompressor();
    compressor.threshold.value = -18;
    compressor.knee.value = 16;
    compressor.ratio.value = 2.4;
    compressor.attack.value = 0.01;
    compressor.release.value = 0.22;
    compressor.connect(this.master);

    const dry = ctx.createGain();
    dry.gain.value = 0.82;
    dry.connect(compressor);

    const wet = ctx.createGain();
    wet.gain.value = 0.22;
    const convolver = ctx.createConvolver();
    convolver.buffer = makeImpulse(ctx);
    convolver.connect(wet);
    wet.connect(compressor);

    this.bus = ctx.createGain();
    this.bus.gain.value = 1;
    this.bus.connect(dry);
    this.bus.connect(convolver);

    // Orchard bed, breath, and leaf sounds sit on their own bus so the last
    // five seconds can keep the bird calls and drop everything else, including
    // the bed's reverb tail.
    this.bedBus = ctx.createGain();
    this.bedBus.gain.value = 1;
    this.bedBus.connect(dry);
    this.bedConvolver = ctx.createConvolver();
    this.bedConvolver.buffer = convolver.buffer;
    this.bedWet = ctx.createGain();
    this.bedWet.gain.value = 0.22;
    this.bedBus.connect(this.bedConvolver);
    this.bedConvolver.connect(this.bedWet);
    this.bedWet.connect(compressor);

    this.noiseBuffer = makePinkNoise(ctx);
    this.pluckBuffer = await this.loadPluckSample();
    this.playedLeaves = new Set();
    this.playedBirds = new Set();
    this.pluckPlayed = false;
    this.buildBreeze();
    this.buildFreshAir();
    this.buildFloralPad();
    this.buildHum();
    this.buildBees();
    this.buildBreath();

    const now = ctx.currentTime;
    this.master.gain.cancelScheduledValues(now);
    this.master.gain.setValueAtTime(this.muted ? 0 : 0.0001, now);
    if (!this.muted) {
      this.master.gain.exponentialRampToValueAtTime(1, now + 0.9);
    }
    this.running = true;
    this.startedAt = now;
    this.pictureStarted = false;
    this.pictureOrigin = 0;
  }

  // Lock scene sounds to the picture start on the audio clock. Waiting for the
  // next animation frame let a slow pick frame push the stem snap late.
  beginPicture() {
    if (!this.ctx || !this.running || this.pictureStarted) return;
    this.pictureStarted = true;
    this.pictureOrigin = this.ctx.currentTime;
    this.scheduleSceneEvents();
  }

  loopNoise() {
    const src = this.ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    src.loop = true;
    src.start();
    this.nodes.push(src);
    return src;
  }

  buildBreeze() {
    const ctx = this.ctx;
    const src = this.loopNoise();
    const filter = ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 620;
    filter.Q.value = 0.7;

    const gain = ctx.createGain();
    gain.gain.value = 0.18;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(this.bedBus);

    const lfo = ctx.createOscillator();
    lfo.frequency.value = 0.13;
    const lfoGain = ctx.createGain();
    lfoGain.gain.value = 180;
    lfo.connect(lfoGain);
    lfoGain.connect(filter.frequency);
    lfo.start();

    const amp = ctx.createOscillator();
    amp.frequency.value = 0.09;
    const ampGain = ctx.createGain();
    ampGain.gain.value = 0.05;
    amp.connect(ampGain);
    ampGain.connect(gain.gain);
    amp.start();

    this.nodes.push(lfo, amp, filter, gain, lfoGain, ampGain);
    this.gains.breeze = gain;
  }

  buildFreshAir() {
    const ctx = this.ctx;
    const src = this.loopNoise();
    const high = ctx.createBiquadFilter();
    high.type = "highpass";
    high.frequency.value = 2800;
    const air = ctx.createBiquadFilter();
    air.type = "bandpass";
    air.frequency.value = 5400;
    air.Q.value = 0.8;
    const gain = ctx.createGain();
    gain.gain.value = 0.045;
    src.connect(high);
    high.connect(air);
    air.connect(gain);
    gain.connect(this.bedBus);
    this.nodes.push(high, air, gain);
    this.gains.fresh = gain;
  }

  buildFloralPad() {
    const ctx = this.ctx;
    const gain = ctx.createGain();
    gain.gain.value = 0.0001;
    gain.connect(this.bedBus);

    const freqs = [392.0, 493.88, 587.33];
    freqs.forEach((freq, i) => {
      const osc = ctx.createOscillator();
      osc.type = "sine";
      osc.frequency.value = freq;
      const g = ctx.createGain();
      g.gain.value = 0.018 - i * 0.003;
      const filter = ctx.createBiquadFilter();
      filter.type = "lowpass";
      filter.frequency.value = 1400;
      osc.connect(filter);
      filter.connect(g);
      g.connect(gain);
      osc.start();
      this.nodes.push(osc, g, filter);
    });

    this.nodes.push(gain);
    this.gains.floral = gain;
  }

  buildHum() {
    const ctx = this.ctx;
    const gain = ctx.createGain();
    gain.gain.value = 0.0001;
    const filter = ctx.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.value = 280;
    gain.connect(filter);
    filter.connect(this.bedBus);

    [82.4, 123.5, 164.8].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      osc.type = i === 0 ? "sine" : "triangle";
      osc.frequency.value = freq;
      const g = ctx.createGain();
      g.gain.value = 0.07 - i * 0.015;
      osc.connect(g);
      g.connect(gain);
      osc.start();
      this.nodes.push(osc, g);
    });

    this.nodes.push(gain, filter);
    this.gains.hum = gain;
  }

  buildBees() {
    const ctx = this.ctx;
    this.beeGains = [];
    for (let i = 0; i < 3; i += 1) {
      const osc = ctx.createOscillator();
      osc.type = "sawtooth";
      osc.frequency.value = 178 + i * 14;
      const am = ctx.createOscillator();
      am.frequency.value = 36 + i * 5;
      const amGain = ctx.createGain();
      amGain.gain.value = 40;
      am.connect(amGain);
      amGain.connect(osc.frequency);

      const filter = ctx.createBiquadFilter();
      filter.type = "bandpass";
      filter.frequency.value = 420;
      filter.Q.value = 2.2;

      const gain = ctx.createGain();
      gain.gain.value = 0.0001;
      osc.connect(filter);
      filter.connect(gain);
      gain.connect(this.bedBus);
      osc.start();
      am.start();
      this.nodes.push(osc, am, amGain, filter, gain);
      this.beeGains.push(gain);
    }
  }

  scheduleSceneEvents() {
    const origin = this.pictureOrigin;
    const leafTimes = [0.4, 1.6, 2.9, 4.3, 5.8, 7.4, 9.1];
    leafTimes.forEach((time) => {
      this.playedLeaves.add(time);
      this.playLeaves(0.07, origin + time);
    });
    const birdTimes = [3.2, 6.4, 9.6, 12.4, 13.55, 14.35];
    birdTimes.forEach((time, index) => {
      this.playedBirds.add(time);
      this.playBird(index, origin + time);
    });
    this.pluckPlayed = true;
    this.playStemPluck(origin + SNAP_AT);
  }

  // Scene sounds are scheduled on the audio clock at picture start. This
  // fallback only covers a cue that was not scheduled.
  cueSceneEvents(t) {
    if (this.pictureStarted) return;
    const leafTimes = [0.4, 1.6, 2.9, 4.3, 5.8, 7.4, 9.1];
    leafTimes.forEach((time) => {
      if (t >= time && !this.playedLeaves.has(time)) {
        this.playedLeaves.add(time);
        this.playLeaves(0.07);
      }
    });
    const birdTimes = [3.2, 6.4, 9.6, 12.4, 13.55, 14.35];
    birdTimes.forEach((time, index) => {
      if (t >= time && !this.playedBirds.has(time)) {
        this.playedBirds.add(time);
        this.playBird(index);
      }
    });
    if (t >= SNAP_AT && !this.pluckPlayed) {
      this.pluckPlayed = true;
      this.playStemPluck();
    }
  }

  playLeaves(level, when) {
    if (!this.ctx || !this.running) return;
    const ctx = this.ctx;
    const src = ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    const filter = ctx.createBiquadFilter();
    filter.type = "highpass";
    filter.frequency.value = 1800;
    const gain = ctx.createGain();
    const now = when ?? ctx.currentTime;
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(level, now + 0.04);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.28);
    src.connect(filter);
    filter.connect(gain);
    gain.connect(this.bedBus);
    src.start(now);
    src.stop(now + 0.32);
  }

  playDew() {
    if (!this.ctx || !this.running) return;
    const ctx = this.ctx;
    const osc = ctx.createOscillator();
    osc.type = "sine";
    osc.frequency.value = 1760 + Math.random() * 420;
    const gain = ctx.createGain();
    const now = ctx.currentTime;
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(0.018, now + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.35);
    osc.connect(gain);
    gain.connect(this.bedBus);
    osc.start();
    osc.stop(now + 0.38);
  }

  async loadPluckSample() {
    try {
      const response = await fetch("./assets/stem-pluck.wav", { cache: "no-store" });
      if (!response.ok) return null;
      const bytes = await response.arrayBuffer();
      return await this.ctx.decodeAudioData(bytes.slice(0));
    } catch (err) {
      console.warn("Stem pluck sample could not load", err);
      return null;
    }
  }

  playStemPluck(when) {
    if (!this.ctx || !this.running) return;
    const ctx = this.ctx;
    const now = when ?? ctx.currentTime;

    // Real stem-snap sample, trimmed so the fibrous break lands on the detach.
    if (this.pluckBuffer) {
      const src = ctx.createBufferSource();
      src.buffer = this.pluckBuffer;
      const high = ctx.createBiquadFilter();
      high.type = "highpass";
      high.frequency.value = 700;
      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.exponentialRampToValueAtTime(0.72, now + 0.003);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + this.pluckBuffer.duration);
      src.connect(high);
      high.connect(gain);
      gain.connect(this.bus);
      src.start(now);
      src.stop(now + this.pluckBuffer.duration + 0.02);
    }

    // If the recorded snap is unavailable, fall back to a short fibrous
    // synthesis matched to the same reference break.
    if (!this.pluckBuffer) {
    const tickLen = Math.floor(ctx.sampleRate * 0.016);
    const tickBuf = ctx.createBuffer(1, tickLen, ctx.sampleRate);
    const tickData = tickBuf.getChannelData(0);
    for (let i = 0; i < tickLen; i += 1) {
      const env = Math.exp(-i / (ctx.sampleRate * 0.0028));
      tickData[i] = (Math.random() * 2 - 1) * env;
    }
    const tick = ctx.createBufferSource();
    tick.buffer = tickBuf;
    const tickHigh = ctx.createBiquadFilter();
    tickHigh.type = "highpass";
    tickHigh.frequency.value = 3600;
    const tickBand = ctx.createBiquadFilter();
    tickBand.type = "bandpass";
    tickBand.frequency.value = 6200;
    tickBand.Q.value = 0.85;
    const tickGain = ctx.createGain();
    tickGain.gain.setValueAtTime(0.0001, now);
    tickGain.gain.exponentialRampToValueAtTime(0.22, now + 0.0015);
    tickGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.014);
    tick.connect(tickHigh);
    tickHigh.connect(tickBand);
    tickBand.connect(tickGain);
    tickGain.connect(this.bus);
    tick.start(now);
    tick.stop(now + 0.018);

    const snapLen = Math.floor(ctx.sampleRate * 0.11);
    const snapBuf = ctx.createBuffer(1, snapLen, ctx.sampleRate);
    const snapData = snapBuf.getChannelData(0);
    for (let i = 0; i < snapLen; i += 1) {
      const env = Math.exp(-i / (ctx.sampleRate * 0.016));
      // A couple of irregular fibre tears inside the snap, not a flat hiss.
      const tear = i % 37 < 3 ? 1.7 : 1;
      snapData[i] = (Math.random() * 2 - 1) * env * tear;
    }
    const snap = ctx.createBufferSource();
    snap.buffer = snapBuf;
    const snapHigh = ctx.createBiquadFilter();
    snapHigh.type = "highpass";
    snapHigh.frequency.value = 1200;
    const snapBand = ctx.createBiquadFilter();
    snapBand.type = "bandpass";
    // Reference stem breaks peak near 2.4 kHz, with a short fibrous tail.
    snapBand.frequency.value = 2450;
    snapBand.Q.value = 0.85;
    const snapGain = ctx.createGain();
    snapGain.gain.setValueAtTime(0.0001, now);
    snapGain.gain.exponentialRampToValueAtTime(0.24, now + 0.0025);
    snapGain.gain.exponentialRampToValueAtTime(0.0001, now + 0.092);
    snap.connect(snapHigh);
    snapHigh.connect(snapBand);
    snapBand.connect(snapGain);
    snapGain.connect(this.bus);
    snap.start(now);
    snap.stop(now + 0.095);
    }

    const rustleLen = Math.floor(ctx.sampleRate * 0.16);
    const rustleBuf = ctx.createBuffer(1, rustleLen, ctx.sampleRate);
    const rustleData = rustleBuf.getChannelData(0);
    for (let i = 0; i < rustleLen; i += 1) {
      const env = Math.sin((Math.PI * i) / rustleLen) ** 1.4;
      rustleData[i] = (Math.random() * 2 - 1) * env;
    }
    const rustle = ctx.createBufferSource();
    rustle.buffer = rustleBuf;
    const rustleFilter = ctx.createBiquadFilter();
    rustleFilter.type = "bandpass";
    rustleFilter.frequency.value = 2800;
    rustleFilter.Q.value = 0.7;
    const rustleGain = ctx.createGain();
    const rustleAt = now + 0.012;
    rustleGain.gain.setValueAtTime(0.0001, rustleAt);
    rustleGain.gain.exponentialRampToValueAtTime(this.pluckBuffer ? 0.032 : 0.055, rustleAt + 0.02);
    rustleGain.gain.exponentialRampToValueAtTime(0.0001, rustleAt + 0.14);
    rustle.connect(rustleFilter);
    rustleFilter.connect(rustleGain);
    rustleGain.connect(this.bus);
    rustle.start(rustleAt);
    rustle.stop(rustleAt + 0.16);
  }

  playBird(index, when) {
    if (!this.ctx || !this.running) return;
    const ctx = this.ctx;
    const pan = ctx.createStereoPanner();
    pan.pan.value = index % 2 === 0 ? -0.45 : 0.5;
    pan.connect(this.bus);

    const now = when ?? ctx.currentTime;
    for (let n = 0; n < 3; n += 1) {
      const osc = ctx.createOscillator();
      osc.type = "sine";
      const start = now + n * 0.11;
      const base = 1680 + index * 70;
      osc.frequency.setValueAtTime(base, start);
      osc.frequency.exponentialRampToValueAtTime(base * 1.28, start + 0.05);
      osc.frequency.exponentialRampToValueAtTime(base * 0.92, start + 0.1);
      const gain = ctx.createGain();
      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.exponentialRampToValueAtTime(0.03, start + 0.015);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + 0.1);
      osc.connect(gain);
      gain.connect(pan);
      osc.start(start);
      osc.stop(start + 0.12);
    }
  }

  buildBreath() {
    const ctx = this.ctx;
    const src = this.loopNoise();
    // Keep the inhale in the nasal mid band. A highpass stops the low rumble
    // that sat under the earlier breath, and the breath stays off the orchard
    // bed so it can still be heard after that bed drops away.
    const high = ctx.createBiquadFilter();
    high.type = "highpass";
    high.frequency.value = 720;
    high.Q.value = 0.7;
    const filter = ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 1380;
    filter.Q.value = 0.72;
    const gain = ctx.createGain();
    gain.gain.value = 0.0001;
    src.connect(high);
    high.connect(filter);
    filter.connect(gain);
    gain.connect(this.bus);
    this.nodes.push(high, filter, gain);
    this.gains.breath = gain;
    this.breathFilter = filter;
  }

  setProgress(t) {
    if (!this.ctx || !this.running) return;
    this.cueSceneEvents(t);
    const { pear, freesia, woods } = stageWeights(t);
    const now = this.ctx.currentTime;
    const fadeStart = DURATION - 0.38;
    const fade = t > fadeStart ? 1 - smoothstep(fadeStart, DURATION, t) : 1;
    // After the flower is close, the orchard bed drops away so the ending is
    // the inhale and the bird calls, without a continuous low rumble.
    const ending = smoothstep(12.45, 13.05, t);
    const bed = 1 - ending;
    if (this.bedBus) {
      this.bedBus.gain.cancelScheduledValues(now);
      this.bedBus.gain.setTargetAtTime(Math.max(bed, 0.0001), now, 0.06);
    }
    if (this.bedWet) {
      this.bedWet.gain.cancelScheduledValues(now);
      this.bedWet.gain.setTargetAtTime(Math.max(0.22 * bed, 0.0001), now, 0.06);
    }
    // A gentle inhale as the flower comes close. It stays clearly audible
    // after the bed has gone, and it is filtered above the low rumble.
    const breath = breathAmount(t);
    const breathDuck = 1 - 0.22 * breath;
    const span = Math.max(BREATH_END - BREATH_START, 0.001);
    const breathU = Math.min(1, Math.max(0, (t - BREATH_START) / span));
    const inhaling = breathU < 0.5;
    if (this.gains.breath && this.breathFilter) {
      // rev16: closing breath is about 11 dB gentler than rev15 (x 0.2818),
      // so it sits near the orchard bed instead of jumping out at the end.
      const level = breath * (inhaling ? 0.68 : 0.38) * 0.2818;
      this.gains.breath.gain.setTargetAtTime(Math.max(level, 0.0001), now, 0.04);
      this.breathFilter.frequency.setTargetAtTime(inhaling ? 1460 : 1080, now, 0.08);
    }

    // rev17: opening breeze/static bed about 6 dB softer, a gentle breezy walk.
    this.gains.breeze.gain.setTargetAtTime((0.15 * pear + 0.095 * freesia + 0.065 * woods) * fade * breathDuck * bed * 0.5012, now, 0.08);
    // rev17: tame the airy high hiss (band around 5.4 kHz) by about 8 dB.
    this.gains.fresh.gain.setTargetAtTime((0.046 * pear + 0.016 * freesia) * fade * breathDuck * bed * 0.3981, now, 0.08);
    this.gains.floral.gain.setTargetAtTime(0.82 * freesia * fade * breathDuck * bed, now, 0.12);
    // The pick stays on the freesia lawn. The old low hum read as a rumble
    // through the last five seconds, so it stays out of the ending.
    this.gains.hum.gain.setTargetAtTime(0.0001, now, 0.14);

    this.beeGains.forEach((gain, i) => {
      const nearby = pear * (i === 0 ? 0.018 : 0.005);
      const drowsy = woods * (0.012 + i * 0.003);
      const level = (nearby + drowsy) * fade * bed;
      gain.gain.setTargetAtTime(Math.max(level, 0.0001), now, 0.12);
    });

    if (!this.muted) {
      const master = t > DURATION - 0.32 ? 1 * (1 - smoothstep(DURATION - 0.32, DURATION, t) * 0.45) : 1;
      this.master.gain.setTargetAtTime(Math.max(master, 0.0001), now, 0.08);
    }
  }

  captureStream() {
    return this.captureDest ? this.captureDest.stream : null;
  }

  setMuted(muted) {
    this.muted = muted;
    if (!this.master || !this.ctx) return;
    const now = this.ctx.currentTime;
    this.master.gain.cancelScheduledValues(now);
    this.master.gain.setTargetAtTime(muted ? 0.0001 : 1, now, 0.04);
  }

  stop() {
    this.running = false;
    this.timers.forEach((id) => window.clearTimeout(id));
    this.timers = [];
    this.playedLeaves = new Set();
    this.playedBirds = new Set();
    this.pluckPlayed = false;
    this.pictureStarted = false;
    this.pictureOrigin = 0;
    this.nodes.forEach((node) => {
      try {
        if (typeof node.stop === "function") node.stop();
      } catch {
        /* already stopped */
      }
      try {
        node.disconnect();
      } catch {
        /* already disconnected */
      }
    });
    this.nodes = [];
    if (this.ctx) {
      this.ctx.close().catch(() => {});
    }
    this.ctx = null;
    this.master = null;
    this.bedBus = null;
    this.bedWet = null;
    this.bedConvolver = null;
    this.gains = {};
    this.beeGains = [];
  }
}

export { DURATION, stageWeights };
