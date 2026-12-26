import fs from "node:fs";
import puppeteer from "../node_modules/puppeteer-core/lib/esm/puppeteer/puppeteer-core.js";

const FPS = 30;
const DURATION = 15;
const OUT = process.env.FRAME_DIR || "/tmp/revision-frames";
fs.rmSync(OUT, { recursive: true, force: true });
fs.mkdirSync(OUT, { recursive: true });

const browser = await puppeteer.launch({
  executablePath: "/usr/bin/google-chrome",
  headless: "new",
  protocolTimeout: 180000,
  userDataDir: "/tmp/chrome-revision-render-" + Date.now(),
  args: [
    "--no-sandbox",
    "--disable-dev-shm-usage",
    "--use-gl=angle",
    "--use-angle=swiftshader-webgl",
    "--enable-unsafe-swiftshader",
  ],
});
const page = await browser.newPage();
page.on("pageerror", (err) => console.error("PAGEERROR", err.message));
await page.setViewport({ width: 1280, height: 720, deviceScaleFactor: 1 });
await page.setCacheEnabled(false);
await page.goto("http://127.0.0.1:4173/?revisionrender=" + Date.now(), {
  waitUntil: "domcontentloaded",
  timeout: 60000,
});
await page.waitForFunction(() => window.__orchardCapture && window.__orchardCapture.renderAt, {
  timeout: 180000,
});
const duration = await page.evaluate(() => window.__orchardCapture.duration);
if (duration !== 15) throw new Error("stale duration " + duration);
const world = await page.evaluate(async () => (await fetch("/js/world.js", { cache: "no-store" })).text());
if (!world.includes("textureFromImage(paintings.ground, 5.6)")) throw new Error("stale ground repeat");
if (!world.includes("gripLocal(paintings.handPickOpen, 1468, 292)")) throw new Error("stale open grip");
if (!world.includes("pass(1)") || !world.includes("pass(3)")) throw new Error("layered pick passes missing");

const total = Math.round(DURATION * FPS);
const started = Date.now();
for (let i = 0; i <= total; i += 1) {
  const t = Math.min(DURATION, i / FPS);
  const dataUrl = await page.evaluate((seconds) => {
    window.__orchardCapture.renderAt(seconds);
    return window.__orchardCapture.canvas.toDataURL("image/jpeg", 0.92);
  }, t);
  const buf = Buffer.from(dataUrl.split(",")[1], "base64");
  if (buf.length < 20000) throw new Error("blank frame " + i);
  fs.writeFileSync(`${OUT}/frame-${String(i).padStart(4, "0")}.jpg`, buf);
  if (i % 15 === 0) {
    console.log(`frame ${i} t ${t.toFixed(3)} elapsed ${((Date.now() - started) / 1000).toFixed(1)}`);
  }
}
console.log("done", total + 1);
await browser.close();
