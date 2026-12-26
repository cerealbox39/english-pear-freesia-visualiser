import { DURATION, BREATH_START, BREATH_END, breathAmount } from "./timeline.js";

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

    this.noiseBuffer = makePinkNoise(ctx);
    this.buildBreeze();
    this.buildFreshAir();
    this.buildFloralPad();
    this.buildHum();
    this.buildBees();
    this.buildBreath();
    this.scheduleSceneEvents();

    const now = ctx.currentTime;
    this.master.gain.cancelScheduledValues(now);
    this.master.gain.setValueAtTime(this.muted ? 0 : 0.0001, now);
    if (!this.muted) {
      this.master.gain.exponentialRampToValueAtTime(1, now + 0.9);
    }
    this.running = true;
    this.startedAt = now;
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
    gain.connect(this.bus);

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
    gain.connect(this.bus);
    this.nodes.push(high, air, gain);
    this.gains.fresh = gain;
  }

  buildFloralPad() {
    const ctx = this.ctx;
    const gain = ctx.createGain();
    gain.gain.value = 0.0001;
    gain.connect(this.bus);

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
    filter.connect(this.bus);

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
      gain.connect(this.bus);
      osc.start();
      am.start();
      this.nodes.push(osc, am, amGain, filter, gain);
      this.beeGains.push(gain);
    }
  }

  scheduleSceneEvents() {
    const leafTimes = [0.4, 1.6, 2.9, 4.3, 5.8, 7.4, 9.1, 10.8];
    leafTimes.forEach((t) => this.later(t, () => this.playLeaves(0.07)));

    const birdTimes = [3.2, 6.4, 9.6, 12.4];
    birdTimes.forEach((t, i) => this.later(t, () => this.playBird(i)));
  }

  later(seconds, fn) {
    const id = window.setTimeout(fn, seconds * 1000);
    this.timers.push(id);
  }

  playLeaves(level) {
    if (!this.ctx || !this.running) return;
    const ctx = this.ctx;
    const src = ctx.createBufferSource();
    src.buffer = this.noiseBuffer;
    const filter = ctx.createBiquadFilter();
    filter.type = "highpass";
    filter.frequency.value = 1800;
    const gain = ctx.createGain();
    const now = ctx.currentTime;
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.exponentialRampToValueAtTime(level, now + 0.04);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.28);
    src.connect(filter);
    filter.connect(gain);
    gain.connect(this.bus);
    src.start();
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
    gain.connect(this.bus);
    osc.start();
    osc.stop(now + 0.38);
  }

  playBird(index) {
    if (!this.ctx || !this.running) return;
    const ctx = this.ctx;
    const pan = ctx.createStereoPanner();
    pan.pan.value = index % 2 === 0 ? -0.45 : 0.5;
    pan.connect(this.bus);

    const now = ctx.currentTime;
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
    const filter = ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 1480;
    filter.Q.value = 0.62;
    const gain = ctx.createGain();
    gain.gain.value = 0.0001;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(this.bus);
    this.nodes.push(filter, gain);
    this.gains.breath = gain;
    this.breathFilter = filter;
  }

  setProgress(t) {
    if (!this.ctx || !this.running) return;
    const { pear, freesia, woods } = stageWeights(t);
    const now = this.ctx.currentTime;
    const fadeStart = DURATION - 0.38;
    const fade = t > fadeStart ? 1 - smoothstep(fadeStart, DURATION, t) : 1;
    // A quiet breath sits over the orchard bed, then the bed returns as it settles.
    const breath = breathAmount(t);
    const breathDuck = 1 - 0.18 * breath;
    const span = Math.max(BREATH_END - BREATH_START, 0.001);
    const breathU = Math.min(1, Math.max(0, (t - BREATH_START) / span));
    const inhaling = breathU < 0.5;
    if (this.gains.breath && this.breathFilter) {
      const level = breath * (inhaling ? 0.042 : 0.028);
      this.gains.breath.gain.setTargetAtTime(Math.max(level, 0.0001), now, 0.045);
      this.breathFilter.frequency.setTargetAtTime(inhaling ? 1520 : 940, now, 0.08);
    }

    this.gains.breeze.gain.setTargetAtTime((0.15 * pear + 0.095 * freesia + 0.065 * woods) * fade * breathDuck, now, 0.08);
    this.gains.fresh.gain.setTargetAtTime((0.046 * pear + 0.016 * freesia) * fade * breathDuck, now, 0.08);
    this.gains.floral.gain.setTargetAtTime(0.82 * freesia * fade * breathDuck, now, 0.12);
    this.gains.hum.gain.setTargetAtTime(0.78 * woods * fade * breathDuck, now, 0.14);

    this.beeGains.forEach((gain, i) => {
      const nearby = pear * (i === 0 ? 0.018 : 0.005);
      const drowsy = woods * (0.012 + i * 0.003);
      const level = (nearby + drowsy) * fade;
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
    this.gains = {};
    this.beeGains = [];
  }
}

export { DURATION, stageWeights };
