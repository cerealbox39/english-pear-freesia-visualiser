export const DURATION = 15;

export const WALK_START_Z = 0.55;
// Same ground speed as the approved stroll. The clip is shorter because the
// pauses around the look-down, pick, and breath are tighter, not because the
// walk itself is faster.
export const WALK_SPEED = (0.55 - -4.58) / (12.8 - 0.7);

export const WALK_HOLD = 0.5;
export const WALK_END = 8.7;
export const STOP_END = 9.45;

export const LOOK_START = 8.85;
export const LOOK_END = 9.7;
export const SQUAT_START = 9.1;
export const SQUAT_END = 9.95;

export const PICK_CLOSE_START = 10.0;
export const PICK_CLOSE_END = 10.7;

export const HAND_IN = 10.05;
export const REACH_END = 10.75;
export const PINCH_TURN_START = 10.55;
export const PINCH_TURN_END = 11.05;
// Fingers stay open through the reach, then close around the stem.
export const FINGER_CLOSE_START = 10.78;
export const FINGER_CLOSE_END = 11.12;
export const PULL_START = 11.15;
export const PULL_END = 11.55;
export const SNAP_AT = 11.68;
export const LIFT_START = 11.82;
export const LIFT_END = 12.15;
export const CLOSE_START = 12.25;
export const CLOSE_END = 13.05;

export const BREATH_START = 13.18;
export const BREATH_PEAK = 13.85;
export const BREATH_END = 14.55;

export function cruiseZ() {
  return WALK_START_Z - WALK_SPEED * (WALK_END - WALK_HOLD);
}

export function stopZ() {
  return cruiseZ() - 0.34;
}

export function pickCloseZ() {
  return stopZ() - 0.48;
}

export function pickTargetZ() {
  return stopZ() - 0.76;
}

export function smoothstep(edge0, edge1, x) {
  const t = Math.min(1, Math.max(0, (x - edge0) / (edge1 - edge0)));
  return t * t * (3 - 2 * t);
}

export function breathAmount(t) {
  if (t <= BREATH_START || t >= BREATH_END) return 0;
  const u = (t - BREATH_START) / (BREATH_END - BREATH_START);
  // Raised cosine: rest at the start, the peak, and the end, with no snap
  // into or out of the inhale.
  return 0.5 - 0.5 * Math.cos(Math.PI * 2 * u);
}
