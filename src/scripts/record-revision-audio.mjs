import fs from "node:fs";
import puppeteer from "../node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js";

const browser = await puppeteer.launch({
  executablePath: "/usr/bin/google-chrome",
  headless: false,
  protocolTimeout: 600000,
  userDataDir: "/tmp/chrome-revision-audio-" + Date.now(),
  args: [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--use-gl=angle",
    "--use-angle=swiftshader-webgl",
    "--enable-unsafe-swiftshader",
    "--force-device-scale-factor=1",
    "--window-size=520,360",
    "--autoplay-policy=no-user-gesture-required",
  ],
});
const page = await browser.newPage();
page.setViewport({ width: 480, height: 270, deviceScaleFactor: 1 });
page.on("pageerror", (err) => console.error("pageerror", err.message));
await page.setCacheEnabled(false);
await page.goto("http://127.0.0.1:4173/?revaudio=" + Date.now(), {
  waitUntil: "domcontentloaded",
  timeout: 60000,
});
await page.waitForFunction(() => window.__orchardCapture && window.__orchardCapture.getAudioStream, {
  timeout: 180000,
});
const audioSrc = await page.evaluate(async () => (await fetch("/js/audio.js", { cache: "no-store" })).text());
if (!audioSrc.includes("inhaling ? 0.68 : 0.38")) throw new Error("stale breath gain");
if (!audioSrc.includes("stem-pluck.wav")) throw new Error("pluck sample missing");
if (!audioSrc.includes("beginPicture")) throw new Error("picture-clock schedule missing");
if (!audioSrc.includes("playStemPluck(origin + SNAP_AT)")) throw new Error("pluck not scheduled on picture start");
if (!audioSrc.includes("this.bedBus")) throw new Error("bed bus missing");
if (!audioSrc.includes("this.gains.hum.gain.setTargetAtTime(0.0001, now, 0.14)")) throw new Error("hum still active");
const loadedDuration = await page.evaluate(() => window.__orchardCapture.duration);
if (loadedDuration !== 15) throw new Error("stale duration " + loadedDuration);

await page.evaluate(() => {
  window.__adRec = { ready: false, error: null, elapsedAtStart: null, chunks: [], mime: null, rec: null };
  const realRaf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = (cb) =>
    realRaf((ts) => {
      try {
        const cap = window.__orchardCapture;
        const state = window.__adRec;
        if (cap && state && !state.ready && !state.rec && cap.isPlaying()) {
          const stream = cap.getAudioStream();
          if (stream && stream.getAudioTracks().length) {
            const mime = MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
              ? "audio/webm;codecs=opus"
              : "audio/webm";
            const rec = new MediaRecorder(stream, { mimeType: mime, audioBitsPerSecond: 192000 });
            state.mime = mime;
            state.rec = rec;
            state.elapsedAtStart = cap.elapsed();
            rec.ondataavailable = (event) => {
              if (event.data && event.data.size) state.chunks.push(event.data);
            };
            rec.start(50);
            state.ready = true;
          }
        }
      } catch (err) {
        window.__adRec.error = String(err && err.message ? err.message : err);
      }
      cb(ts);
    });
});

await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => resolve())));
await page.click("#start");
await page.waitForFunction(() => window.__adRec && (window.__adRec.ready || window.__adRec.error), {
  timeout: 20000,
});
const arm = await page.evaluate(() => ({
  ready: window.__adRec.ready,
  error: window.__adRec.error,
  elapsedAtStart: window.__adRec.elapsedAtStart,
}));
console.log("armed", JSON.stringify(arm));
if (!arm.ready) throw new Error(arm.error || "recorder did not start");
if (arm.elapsedAtStart > 0.12) throw new Error("recorder started late at " + arm.elapsedAtStart);

await page.waitForFunction(() => window.__orchardCapture.elapsed() >= 14.98, { timeout: 120000 });
await new Promise((r) => setTimeout(r, 250));

const b64 = await page.evaluate(async () => {
  const state = window.__adRec;
  const stopped = new Promise((resolve) => {
    state.rec.onstop = resolve;
  });
  if (state.rec.state !== "inactive") state.rec.stop();
  await stopped;
  const blob = new Blob(state.chunks, { type: state.mime });
  const buffer = await blob.arrayBuffer();
  const bytes = new Uint8Array(buffer);
  let binary = "";
  const step = 0x8000;
  for (let i = 0; i < bytes.length; i += step) {
    binary += String.fromCharCode(...bytes.subarray(i, i + step));
  }
  return {
    mime: state.mime,
    size: bytes.length,
    data: btoa(binary),
    elapsedAtStart: state.elapsedAtStart,
    elapsedAtStop: window.__orchardCapture.elapsed(),
  };
});

fs.writeFileSync("/tmp/orchard-revision-audio.webm", Buffer.from(b64.data, "base64"));
console.log(JSON.stringify({
  mime: b64.mime,
  size: b64.size,
  elapsedAtStart: b64.elapsedAtStart,
  elapsedAtStop: b64.elapsedAtStop,
}));
await browser.close();
