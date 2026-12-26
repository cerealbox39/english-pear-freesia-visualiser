import * as THREE from "three";
import { OrchardAudio, DURATION } from "./audio.js";
import { createWorld, pathCenterX, WALK_START_Z, EYE_HEIGHT } from "./world.js";
import {
  WALK_HOLD,
  WALK_END,
  STOP_END,
  LOOK_START,
  LOOK_END,
  SQUAT_START,
  SQUAT_END,
  PICK_CLOSE_START,
  PICK_CLOSE_END,
  breathAmount,
  cruiseZ,
  stopZ,
  pickCloseZ,
} from "./timeline.js";

const canvas = document.getElementById("view");
const startScreen = document.getElementById("start-screen");
const endScreen = document.getElementById("end-screen");
const hud = document.getElementById("hud");
const startBtn = document.getElementById("start");
const againBtn = document.getElementById("again");
const replayBtn = document.getElementById("replay");
const muteBtn = document.getElementById("mute");
const noteLabel = document.getElementById("note-label");

const mobile = window.matchMedia("(pointer: coarse)").matches || window.innerWidth < 768;
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: !mobile,
  alpha: false,
  powerPreference: "high-performance",
  preserveDrawingBuffer: true,
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, mobile ? 1.5 : 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NoToneMapping;
renderer.shadowMap.enabled = false;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.05, 40);
camera.position.set(pathCenterX(WALK_START_Z), EYE_HEIGHT, WALK_START_Z);
scene.add(camera);

const world = await createWorld(scene, camera);
const audio = new OrchardAudio();

let playing = false;
let finished = false;
let muted = false;
let startMs = 0;
let idleTime = 0;
let frozenTime = null;

function smoothstep(edge0, edge1, x) {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

function noteState(t) {
  if (t < 0) return { text: "", opacity: 0 };
  if (t < 4.6) {
    const opacity = t < 0.4 ? t / 0.4 : t > 4.15 ? (4.6 - t) / 0.45 : 1;
    return { text: "Williams pear", opacity: Math.max(0, opacity) };
  }
  if (t < 10.4) {
    const local = t - 4.6;
    const opacity = local < 0.35 ? local / 0.35 : t > 9.95 ? (10.4 - t) / 0.45 : 1;
    return { text: "White freesia", opacity: Math.max(0, opacity) };
  }
  const local = t - 10.4;
  const opacity = local < 0.35 ? local / 0.35 : t > 14.2 ? (DURATION - t) / 0.8 : 1;
  return { text: "Patchouli", opacity: Math.max(0, opacity) };
}

function strollEase(u) {
  // Accelerate into the stroll, then hold a steady pace.
  const accel = 0.18;
  const cruiseSpeed = 1 / (1 - 0.5 * accel);
  if (u <= 0) return 0;
  if (u >= 1) return 1;
  if (u < accel) {
    const s = u / accel;
    const integ = s * s * s - 0.5 * s * s * s * s;
    return accel * cruiseSpeed * integ;
  }
  const accelDist = accel * cruiseSpeed * 0.5;
  return accelDist + (u - accel) * cruiseSpeed;
}

function walkZ(t) {
  // A composed hold, then a slow stroll, then an ease to a stop before the squat.
  const cruise = cruiseZ();
  if (t <= WALK_HOLD) return WALK_START_Z;
  if (t <= WALK_END) {
    const u = (t - WALK_HOLD) / (WALK_END - WALK_HOLD);
    return THREE.MathUtils.lerp(WALK_START_Z, cruise, strollEase(u));
  }
  return THREE.MathUtils.lerp(cruise, stopZ(), smoothstep(WALK_END, STOP_END, t));
}

function placeCamera(t, time, breathScale = 1) {
  const walked = walkZ(Math.min(DURATION, Math.max(0, t)));
  // After the squat, ease in so the stem being picked stays readable beside the hand.
  const pickClose = smoothstep(PICK_CLOSE_START, PICK_CLOSE_END, t);
  const z = THREE.MathUtils.lerp(walked, pickCloseZ(), pickClose);
  const x = pathCenterX(z);
  const walking = (1 - smoothstep(WALK_END - 0.35, STOP_END - 0.4, t)) * smoothstep(WALK_HOLD, WALK_HOLD + 0.8, t);
  // Slower footfalls: each rise is a deliberate step, not a quick bob.
  const bob = reduceMotion ? 0 : Math.sin(time * 2.15) * 0.0075 * walking;
  const sway = reduceMotion ? 0 : Math.sin(time * 1.075) * 0.006 * walking;
  // Walk at eye level, then look down and squat. The hand comes in only after that.
  const lookDown = smoothstep(LOOK_START, LOOK_END, t);
  const squat = smoothstep(SQUAT_START, SQUAT_END, t);
  let eye = THREE.MathUtils.lerp(1.52, 1.2, lookDown);
  eye = THREE.MathUtils.lerp(eye, 0.78, squat);
  eye = THREE.MathUtils.lerp(eye, 0.62, pickClose);
  // After the flower is close, a small inhale lifts the view and settles.
  const breath = reduceMotion ? 0 : breathAmount(t) * breathScale;
  camera.position.set(x + sway, eye + bob + 0.0065 * breath, z);

  if (Math.abs(camera.fov - 58) > 0.01) {
    camera.fov = 58;
    camera.updateProjectionMatrix();
  }

  let lookAhead = THREE.MathUtils.lerp(2.55, 1.05, lookDown);
  lookAhead = THREE.MathUtils.lerp(lookAhead, 0.64, squat);
  lookAhead = THREE.MathUtils.lerp(lookAhead, 0.3, pickClose);
  const lookZ = z - lookAhead;
  const lookX = pathCenterX(lookZ) + 0.012;
  let lookY = THREE.MathUtils.lerp(1.34, 0.4, lookDown);
  lookY = THREE.MathUtils.lerp(lookY, 0.16, squat);
  lookY = THREE.MathUtils.lerp(lookY, 0.22, pickClose);
  lookY += 0.0028 * breath;
  camera.lookAt(lookX, lookY, lookZ);
}

function drawFrame(shown, clock) {
  // Place the hand and size the held flower before the breath moves the camera,
  // so the inhale cannot rescale the bloom. Then apply the breath and draw.
  placeCamera(shown, clock, 0);
  world.update(clock, shown, camera);
  placeCamera(shown, clock, 1);
  renderer.render(scene, camera);
  world.drawPickBloom(renderer, camera);
}

function setHudVisible(visible) {
  hud.hidden = !visible;
}

function showStart() {
  startScreen.hidden = false;
  endScreen.hidden = true;
  setHudVisible(false);
  noteLabel.style.opacity = "0";
}

function showEnd() {
  endScreen.hidden = false;
  startScreen.hidden = true;
  setHudVisible(true);
}

async function beginWalk() {
  finished = false;
  playing = false;
  startScreen.hidden = true;
  endScreen.hidden = true;
  setHudVisible(true);
  try {
    await audio.start();
    audio.setMuted(muted);
  } catch (err) {
    console.warn("Audio could not start", err);
  }
  // Start the picture only once the orchard sound is running, so the breath
  // and the view stay on the same clock.
  audio.beginPicture();
  startMs = performance.now();
  playing = true;
}

function stopWalkVisuals() {
  playing = false;
}

muteBtn.addEventListener("click", () => {
  muted = !muted;
  muteBtn.setAttribute("aria-pressed", String(muted));
  muteBtn.textContent = muted ? "Unmute" : "Mute";
  audio.setMuted(muted);
});

startBtn.addEventListener("click", () => {
  beginWalk();
});
againBtn.addEventListener("click", () => {
  beginWalk();
});
replayBtn.addEventListener("click", () => {
  beginWalk();
});

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

function frame(now) {
  requestAnimationFrame(frame);
  idleTime = now / 1000;
  let t = 0;
  if (playing) {
    t = Math.min(DURATION, (now - startMs) / 1000);
    audio.setProgress(t);
    if (t >= DURATION && !finished) {
      finished = true;
      stopWalkVisuals();
      showEnd();
    }
  } else if (finished) {
    t = DURATION;
  }

  const shown = frozenTime != null ? frozenTime : playing || finished ? t : 0;
  const clock = frozenTime != null || playing || finished ? shown : idleTime;
  drawFrame(shown, clock);

  const label = noteState(playing || finished ? t : -1);
  noteLabel.textContent = label.text;
  noteLabel.style.opacity = String(label.opacity);

}

drawFrame(0, 0);
requestAnimationFrame(frame);
showStart();

window.__orchardCapture = {
  canvas,
  scene,
  camera,
  renderer,
  duration: DURATION,
  isPlaying() {
    return playing;
  },
  elapsed() {
    if (!playing && !finished) return 0;
    return Math.min(DURATION, (performance.now() - startMs) / 1000);
  },
  getAudioStream() {
    return audio.captureStream ? audio.captureStream() : null;
  },
  seek(seconds) {
    frozenTime = Math.max(0, Math.min(DURATION, seconds));
    playing = false;
    finished = frozenTime >= DURATION;
    startScreen.hidden = true;
    endScreen.hidden = true;
    hud.hidden = true;
    noteLabel.style.opacity = "0";
  },
  renderAt(seconds) {
    const t = Math.max(0, Math.min(DURATION, seconds));
    frozenTime = t;
    playing = false;
    finished = t >= DURATION;
    startScreen.hidden = true;
    endScreen.hidden = true;
    hud.hidden = true;
    noteLabel.style.opacity = "0";
    const note = noteState(t);
    noteLabel.textContent = note.text;
    noteLabel.style.opacity = String(note.opacity);
    drawFrame(t, t);
  },
};
