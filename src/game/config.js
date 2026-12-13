export const GAME_WIDTH = 480;
export const GAME_HEIGHT = 680;
export const GAME_MAX_HEIGHT = 980;

export const ARENA = {
  left: 14,
  right: GAME_WIDTH - 14,
  top: 14,
  bottom: GAME_HEIGHT,
  floorY: GAME_HEIGHT - 12,
  touchPadHeight: 0,
};

export function setArenaHeight(height, touchPadHeight = 0) {
  const clampedH = Math.max(GAME_HEIGHT, Math.min(GAME_MAX_HEIGHT, Math.round(height)));
  const clampedPad = Math.max(0, Math.min(84, Math.round(touchPadHeight)));
  ARENA.bottom = clampedH;
  ARENA.touchPadHeight = clampedPad;
  ARENA.floorY = clampedH - 12 - clampedPad;
  return ARENA;
}

export const LIVES = {
  start: 3,
  max: 5,
};

export const SCORE = {
  byType: {
    1: 10,
    2: 25,
    3: 40,
    4: 50,
    5: 30,
    6: 20,
  },
  d20CritSuccess: 75,
  levelClearBase: 50,
  levelClearStep: 15,
  comboStep: 0.15,
  comboMax: 2.0,
};

export const BONUSES = {
  maxBalls: 5,
  widePaddleMultiplier: 1.4,
  widePaddleDurationMs: 12000,
  widePaddleWarnMs: 2500,
};

export const BRICK_LAYOUT = {
  cols: 8,
  gap: 5,
  topY: 76,
  height: 22,
  marginX: 22,
};

export const BRICK_STYLES = {
  1: {
    hp: 1,
    label: '1 удар',
    fill: 0x38bdf8,
    light: 0xbae6fd,
    dark: 0x0369a1,
    border: 0x131122,
    particle: 0x7dd3fc,
  },
  2: {
    hp: 2,
    label: '2 удара',
    fill: 0xf59e0b,
    light: 0xfde68a,
    dark: 0xb45309,
    border: 0x131122,
    particle: 0xfcd34d,
  },
  3: {
    hp: 3,
    label: '3 удара',
    fill: 0xf43f5e,
    light: 0xfecdd3,
    dark: 0x9f1239,
    border: 0x131122,
    particle: 0xfda4af,
  },
  4: {
    hp: 1,
    isD20: true,
    label: 'D20 событие',
    fill: 0x8b5cf6,
    light: 0xfde047,
    dark: 0x4c1d95,
    border: 0xfacc15,
    particle: 0xfde047,
  },
  5: {
    hp: 1,
    bonus: 'multiball',
    texture: 'brick-multiball',
    label: '+Кубик',
    fill: 0x16a34a,
    light: 0x86efac,
    dark: 0x14532d,
    border: 0x4ade80,
    particle: 0x86efac,
  },
  6: {
    hp: 1,
    bonus: 'wide-paddle',
    texture: 'brick-wide-paddle',
    label: 'Широкая палка',
    fill: 0x0ea5e9,
    light: 0xbae6fd,
    dark: 0x075985,
    border: 0x38bdf8,
    particle: 0x7dd3fc,
  },
};

/**
 * Compute wave progression parameters for a given 1-based level number.
 * Sawtooth difficulty curve:
 * - Each wave starts at a higher baseline (startBallSpeed, startPaddleWidthLogical).
 * - Inside a wave, intensity ramps 0..1 from active flight time + bricks cleared.
 * - Next wave resets ramp to 0 for a brief breather at the higher baseline.
 */
export function getLevelDifficulty(level) {
  const lvl = Math.max(1, level);
  const startBallSpeed = Math.min(490, 335 + (lvl - 1) * 20);
  const maxBallSpeed = Math.min(630, startBallSpeed + 140);

  const startPaddleWidthLogical = Math.max(38, 54 - (lvl - 1) * 2.5);
  const minPaddleWidthLogical = Math.max(26, startPaddleWidthLogical - 11);

  const dcMin = Math.min(11, 7 + Math.floor((lvl - 1) / 2));
  const dcMax = Math.min(18, 16 + Math.floor((lvl - 1) / 2));

  return {
    level: lvl,
    startBallSpeed,
    maxBallSpeed,
    ballSpeed: startBallSpeed,
    startPaddleWidthLogical,
    minPaddleWidthLogical,
    paddleWidthLogical: startPaddleWidthLogical,
    rampDurationSec: 40,
    dcMin,
    dcMax,
  };
}

/**
 * Evaluate current ball speed and paddle width for an intra-level ramp in [0, 1].
 */
export function evaluateLevelRamp(difficulty, ramp) {
  const t = Math.max(0, Math.min(1, ramp));
  const ballSpeed = Math.round(
    difficulty.startBallSpeed + (difficulty.maxBallSpeed - difficulty.startBallSpeed) * t
  );
  const paddleWidthLogical =
    difficulty.startPaddleWidthLogical -
    (difficulty.startPaddleWidthLogical - difficulty.minPaddleWidthLogical) * t;
  return {
    ballSpeed,
    paddleWidthLogical,
  };
}
