export const DEFAULT_SKIN_ID = 'vova';
export const SKIN_STORAGE_KEY = 'dicefest_arkanoid_skin';
export const UNLOCK_SCORE_STORAGE_KEY = 'dicefest_arkanoid_unlock_best';

/**
 * Character skins registry in unlock progression order.
 * Vova is the default baseline character (no bonuses).
 * Locked characters stay hidden behind a silhouette until the player reaches unlockScore.
 */
export const CHARACTER_SKINS = [
  {
    id: 'vova',
    name: 'Вова',
    shortName: 'Вова',
    subtitle: 'Стартовый герой',
    unlockScore: 0,
    perkBadge: 'Классика',
    perkDesc: 'Базовый персонаж без бонусов — честный старт.',
    perks: {
      extraStartBalls: 0,
      paddleWidthMul: 1.0,
      moveSpeedMul: 1.0,
    },
    textureKey: 'skin-vova',
    sheetPath: 'characters/vova/sheet.png',
    metaPath: 'characters/vova/sheet.json',
    avatarPath: 'characters/vova/avatar.png',
    portraitLayersDir: 'characters/vova/portrait/',
    basePortraitFile: 'base.png',
    defeatTitle: 'Вова повержен!',
    critFailSubject: 'Вова в шоке',
  },
  {
    id: 'guest2',
    name: 'Настольщик #2',
    shortName: 'Перс #2',
    subtitle: 'Поло и рашгард',
    unlockScore: 400,
    perkBadge: '↔ Длинная палка',
    perkDesc: 'Палка на +25% шире на протяжении всей игры.',
    perks: {
      extraStartBalls: 0,
      paddleWidthMul: 1.25,
      moveSpeedMul: 1.0,
    },
    textureKey: 'skin-guest2',
    sheetPath: 'characters/guest2/sheet.png',
    metaPath: 'characters/guest2/sheet.json',
    avatarPath: 'characters/guest2/avatar.png',
    portraitLayersDir: 'characters/guest2/portrait/',
    basePortraitFile: 'base.png',
    defeatTitle: 'Настольщик #2 повержен!',
    critFailSubject: 'Настольщик в шоке',
  },
  {
    id: 'alina',
    name: 'Алина',
    shortName: 'Алина',
    subtitle: 'Бандана и клетка',
    unlockScore: 900,
    perkBadge: '⚡ Скорость',
    perkDesc: 'Передвижение персонажа на +32% быстрее.',
    perks: {
      extraStartBalls: 0,
      paddleWidthMul: 1.0,
      moveSpeedMul: 1.32,
    },
    textureKey: 'skin-alina',
    sheetPath: 'characters/alina/sheet.png',
    metaPath: 'characters/alina/sheet.json',
    avatarPath: 'characters/alina/avatar.png',
    portraitLayersDir: 'characters/alina/portrait/',
    basePortraitFile: 'base.png',
    defeatTitle: 'Алина повержена!',
    critFailSubject: 'Алина в шоке',
  },
  {
    id: 'sergey',
    name: 'Сергей Агриколов',
    shortName: 'Сергей',
    subtitle: 'Костюм и галстук',
    unlockScore: 1500,
    perkBadge: '🎲 2 кубика',
    perkDesc: 'Каждый раунд стартует сразу с 2 кубиками d20!',
    perks: {
      extraStartBalls: 1,
      paddleWidthMul: 1.0,
      moveSpeedMul: 1.0,
    },
    textureKey: 'skin-sergey',
    sheetPath: 'characters/sergey/sheet.png',
    metaPath: 'characters/sergey/sheet.json',
    avatarPath: 'characters/sergey/avatar.png',
    portraitLayersDir: 'characters/sergey/portrait/',
    basePortraitFile: 'base.png',
    defeatTitle: 'Сергей повержен!',
    critFailSubject: 'Сергей в шоке',
  },
  {
    id: 'docha',
    name: 'Босс Молокосос',
    shortName: 'Босс',
    subtitle: 'Гига-Малютка из сухого бассейна',
    unlockScore: 2300,
    perkBadge: '👑 Всё вместе!',
    perkDesc: 'Длинная палка (+25%) + скорость (+32%) + 2 кубика d20 со старта!',
    perks: {
      extraStartBalls: 1,
      paddleWidthMul: 1.25,
      moveSpeedMul: 1.32,
    },
    textureKey: 'skin-docha',
    sheetPath: 'characters/docha/sheet.png',
    metaPath: 'characters/docha/sheet.json',
    avatarPath: 'characters/docha/avatar.png',
    portraitLayersDir: 'characters/docha/portrait/',
    basePortraitFile: 'base.png',
    customPortraitLayers: true,
    portraitTheme: 'ballpit',
    defeatTitle: 'Босс Молокосос устал!',
    critFailSubject: 'Босс Молокосос в ярости',
    d20Copy: {
      waitBadge: 'СОВЕТ БОССА D20',
      'crit-fail': {
        badge: 'БОСС В ЯРОСТИ!',
        desc: 'Босс Молокосос раскидал шарики: минус 1 жизнь, блок остался целым!',
      },
      fail: {
        badge: 'ОСУЖДЕНИЕ БОССА',
        desc: 'Босс Молокосос осуждающе прищурился… Ничего не произошло.',
      },
      success: {
        badge: 'ОДОБРЕНО БОССОМ!',
        desc: 'Кулачок вверх! Уникальный блок разбит (+50 очков).',
      },
      'crit-success': {
        badge: 'КОРОНА БОССА · 20!',
        desc: 'Не все герои носят плащи! Блок разбит (+75 очков) и +1 жизнь!',
      },
    },
  },
];

export function getSkinById(id) {
  return CHARACTER_SKINS.find((s) => s.id === id) || CHARACTER_SKINS[0];
}

export function isUnlockAllEnabled() {
  try {
    if (window.__DICEFEST_UNLOCK_ALL__) return true;
    const params = new URLSearchParams(window.location.search);
    return params.get('unlock') === 'all';
  } catch (_err) {
    return false;
  }
}

export function getUnlockProgressScore(extraScore = 0) {
  let stored = 0;
  try {
    const raw = window.localStorage.getItem(UNLOCK_SCORE_STORAGE_KEY);
    stored = raw ? Math.max(0, parseInt(raw, 10) || 0) : 0;
  } catch (_err) {
    stored = 0;
  }
  return Math.max(stored, extraScore || 0);
}

/**
 * Updates highest achieved unlock score and returns any newly unlocked skin objects.
 */
export function recordUnlockProgressScore(score) {
  const prev = getUnlockProgressScore(0);
  const next = Math.max(prev, Math.max(0, Math.round(score || 0)));
  if (next > prev) {
    try {
      window.localStorage.setItem(UNLOCK_SCORE_STORAGE_KEY, String(next));
    } catch (_err) {
      // Ignore storage write errors
    }
  }
  if (isUnlockAllEnabled()) return [];
  return CHARACTER_SKINS.filter((s) => s.unlockScore > prev && s.unlockScore <= next);
}

export function isSkinUnlocked(skinOrId, progressScore = getUnlockProgressScore()) {
  if (isUnlockAllEnabled()) return true;
  const skin = typeof skinOrId === 'string' ? getSkinById(skinOrId) : skinOrId;
  return progressScore >= (skin.unlockScore || 0);
}

export function getUnlockedCount(progressScore = getUnlockProgressScore()) {
  return CHARACTER_SKINS.filter((s) => isSkinUnlocked(s, progressScore)).length;
}

export function loadSavedSkinId(preferredId = '', progressScore = getUnlockProgressScore()) {
  if (preferredId && CHARACTER_SKINS.some((s) => s.id === preferredId && isSkinUnlocked(s, progressScore))) {
    return preferredId;
  }
  try {
    const saved = window.localStorage.getItem(SKIN_STORAGE_KEY);
    if (saved && CHARACTER_SKINS.some((s) => s.id === saved && isSkinUnlocked(s, progressScore))) {
      return saved;
    }
  } catch (_err) {
    // Ignore storage access errors
  }
  return DEFAULT_SKIN_ID;
}

export function saveSkinId(id) {
  try {
    window.localStorage.setItem(SKIN_STORAGE_KEY, id);
  } catch (_err) {
    // Ignore storage access errors
  }
}
