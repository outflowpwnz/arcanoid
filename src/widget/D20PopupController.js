import { getSkinById } from '../game/skins.js';

/**
 * Controls the D20 Skill Check popup inside the <dicefest-arkanoid> Shadow DOM.
 * Left: Layered pseudo-pixel-art portrait of the active character skin (bg, base, face, fx1, fx2)
 *       with independent animated layers per outcome.
 * Right: Random DC target + interactive animated D20 roll (Click / Tap / Space).
 */
export class D20PopupController {
  /**
   * @param {ShadowRoot} root
   * @param {string} assetBaseUrl - e.g. './assets/sprites/'
   * @param {string} initialSkinId
   */
  constructor(root, assetBaseUrl, initialSkinId = 'sergey') {
    this.root = root;
    this.assetBase = assetBaseUrl.endsWith('/') ? assetBaseUrl : `${assetBaseUrl}/`;
    this.sharedLayersBase = `${this.assetBase}portraits/shared/`;
    this.skin = getSkinById(initialSkinId);
    this.charLayersBase = `${this.assetBase}${this.skin.portraitLayersDir}`;

    this.overlay = root.getElementById('d20-modal');
    this.card = root.getElementById('d20-card');
    this.portraitWrap = root.getElementById('d20-portrait-wrap');
    this.layerBg = root.getElementById('d20-layer-bg');
    this.layerBase = root.getElementById('d20-layer-base');
    this.layerFace = root.getElementById('d20-layer-face');
    this.layerFx1 = root.getElementById('d20-layer-fx1');
    this.layerFx2 = root.getElementById('d20-layer-fx2');

    this.emotionBadge = root.getElementById('d20-emotion-badge');
    this.dcValueEl = root.getElementById('d20-dc-value');
    this.dieBox = root.getElementById('d20-die-box');
    this.dieNumEl = root.getElementById('d20-die-num');
    this.resultTitleEl = root.getElementById('d20-result-title');
    this.resultDescEl = root.getElementById('d20-result-desc');
    this.actionBtn = root.getElementById('d20-action-btn');

    this.phase = 'closed'; // closed | waiting | rolling | resolved
    this.currentDc = 10;
    this.currentOutcome = null;
    this.currentRoll = null;
    this.onResolveCallback = null;
    this.rollTimer = null;

    this.applySkinAssets();
    this.preloadSharedLayers();
    this.bindEvents();
  }

  setSkin(skinId) {
    this.skin = getSkinById(skinId);
    this.charLayersBase = `${this.assetBase}${this.skin.portraitLayersDir}`;
    this.applySkinAssets();
  }

  applySkinAssets() {
    const theme = this.skin.portraitTheme || 'default';
    this.portraitWrap.dataset.skin = this.skin.id;
    this.portraitWrap.dataset.theme = theme;
    this.card.dataset.skin = this.skin.id;
    this.card.dataset.theme = theme;

    this.layerBase.src = `${this.charLayersBase}${this.skin.basePortraitFile}`;
    this.layerBase.alt = this.skin.name;
    const filesToPreload = [
      this.skin.basePortraitFile,
      'face-wait.png',
      'face-crit-fail.png',
      'face-poker.png',
      'face-success.png',
      'face-crit-success.png',
    ];
    if (this.skin.customPortraitLayers) {
      filesToPreload.push(
        'bg-wait.png',
        'bg-crit-fail.png',
        'bg-poker.png',
        'bg-success.png',
        'bg-crit-success.png',
        'fx-wait.png',
        'fx-crit-fail-1.png',
        'fx-crit-fail-2.png',
        'fx-poker.png',
        'fx-success-1.png',
        'fx-success-2.png',
        'fx-crit-success-1.png',
        'fx-crit-success-2.png'
      );
    }
    filesToPreload.forEach((f) => {
      const img = new Image();
      img.src = `${this.charLayersBase}${f}`;
    });
  }

  preloadSharedLayers() {
    const files = [
      'bg-wait.png',
      'bg-crit-fail.png',
      'bg-poker.png',
      'bg-success.png',
      'bg-crit-success.png',
      'fx-wait.png',
      'fx-crit-fail-shock.png',
      'fx-crit-fail-sweat.png',
      'fx-poker.png',
      'fx-success-1.png',
      'fx-success-2.png',
      'fx-crit-success-1.png',
      'fx-crit-success-2.png',
    ];
    files.forEach((f) => {
      const img = new Image();
      img.src = `${this.sharedLayersBase}${f}`;
    });
  }

  setPortraitLayers(outcome) {
    const useCustom = Boolean(this.skin.customPortraitLayers);
    const bgFxBase = useCustom ? this.charLayersBase : this.sharedLayersBase;

    const layerConfig = {
      wait: {
        bg: 'bg-wait.png',
        face: 'face-wait.png',
        fx1: 'fx-wait.png',
        fx2: null,
      },
      'crit-fail': {
        bg: 'bg-crit-fail.png',
        face: 'face-crit-fail.png',
        fx1: useCustom ? 'fx-crit-fail-1.png' : 'fx-crit-fail-shock.png',
        fx2: useCustom ? 'fx-crit-fail-2.png' : 'fx-crit-fail-sweat.png',
      },
      fail: {
        bg: 'bg-poker.png',
        face: 'face-poker.png',
        fx1: 'fx-poker.png',
        fx2: null,
      },
      success: {
        bg: 'bg-success.png',
        face: 'face-success.png',
        fx1: 'fx-success-1.png',
        fx2: 'fx-success-2.png',
      },
      'crit-success': {
        bg: 'bg-crit-success.png',
        face: 'face-crit-success.png',
        fx1: 'fx-crit-success-1.png',
        fx2: 'fx-crit-success-2.png',
      },
    };

    const cfg = layerConfig[outcome] || layerConfig.wait;
    this.layerBg.src = `${bgFxBase}${cfg.bg}`;
    this.layerBase.src = `${this.charLayersBase}${this.skin.basePortraitFile}`;
    this.layerFace.src = `${this.charLayersBase}${cfg.face}`;

    if (cfg.fx1) {
      this.layerFx1.src = `${bgFxBase}${cfg.fx1}`;
      this.layerFx1.style.display = 'block';
    } else {
      this.layerFx1.style.display = 'none';
    }

    if (cfg.fx2) {
      this.layerFx2.src = `${bgFxBase}${cfg.fx2}`;
      this.layerFx2.style.display = 'block';
    } else {
      this.layerFx2.style.display = 'none';
    }

    const theme = this.skin.portraitTheme || 'default';
    this.portraitWrap.dataset.skin = this.skin.id;
    this.portraitWrap.dataset.theme = theme;
    this.card.dataset.skin = this.skin.id;
    this.card.dataset.theme = theme;

    this.portraitWrap.dataset.outcome = '';
    void this.portraitWrap.offsetWidth;
    this.portraitWrap.dataset.outcome = outcome;
  }

  bindEvents() {
    this.actionBtn.addEventListener('click', () => this.handlePrimaryAction());
    this.dieBox.addEventListener('click', () => {
      if (this.phase === 'waiting') {
        this.startRoll();
      }
    });

    this._onKeyDown = (evt) => {
      if (this.phase === 'closed' || this.phase === 'rolling') return;
      if (evt.code === 'Space' || evt.code === 'Enter') {
        evt.preventDefault();
        evt.stopPropagation();
        this.handlePrimaryAction();
      }
    };
    window.addEventListener('keydown', this._onKeyDown, true);
  }

  destroy() {
    window.removeEventListener('keydown', this._onKeyDown, true);
    if (this.rollTimer) clearInterval(this.rollTimer);
  }

  open({ dc }, onResolve) {
    this.currentDc = dc;
    this.currentOutcome = null;
    this.currentRoll = null;
    this.onResolveCallback = onResolve;
    this.phase = 'waiting';

    this.card.dataset.outcome = 'wait';
    this.setPortraitLayers('wait');
    this.emotionBadge.textContent = (this.skin.d20Copy && this.skin.d20Copy.waitBadge) || 'ПРОВЕРКА D20';
    this.dcValueEl.textContent = String(dc);
    this.dieNumEl.textContent = 'd20';
    this.dieBox.classList.remove('rolling', 'landed');
    this.resultTitleEl.textContent = `Нужно выбросить ${dc}+`;
    this.resultDescEl.textContent = '1 — крит-провал (-1 ♥) · 20 — крит-успех (+1 ♥)';
    this.actionBtn.textContent = 'Бросить d20';
    this.actionBtn.disabled = false;

    this.overlay.classList.add('open');
  }

  handlePrimaryAction() {
    if (this.phase === 'waiting') {
      this.startRoll();
    } else if (this.phase === 'resolved') {
      this.finishAndClose();
    }
  }

  startRoll() {
    if (this.phase !== 'waiting') return;
    this.phase = 'rolling';
    this.actionBtn.disabled = true;
    this.actionBtn.textContent = 'Кубик катится...';
    this.dieBox.classList.add('rolling');
    this.emotionBadge.textContent = 'БРОСОК...';

    // Fair 1..20 roll (with optional test hook for QA verification)
    const forced = typeof window.__DICEFEST_FORCE_ROLL__ === 'number' ? window.__DICEFEST_FORCE_ROLL__ : null;
    const finalRoll = forced !== null ? Math.max(1, Math.min(20, Math.round(forced))) : 1 + Math.floor(Math.random() * 20);
    if (forced !== null) {
      delete window.__DICEFEST_FORCE_ROLL__;
    }

    let ticks = 0;
    const totalTicks = 15;
    this.rollTimer = setInterval(() => {
      ticks += 1;
      const preview = 1 + Math.floor(Math.random() * 20);
      this.dieNumEl.textContent = String(preview);

      if (ticks >= totalTicks) {
        clearInterval(this.rollTimer);
        this.rollTimer = null;
        this.landRoll(finalRoll);
      }
    }, 55);
  }

  landRoll(roll) {
    this.currentRoll = roll;
    this.dieBox.classList.remove('rolling');
    this.dieBox.classList.add('landed');
    this.dieNumEl.textContent = String(roll);

    let outcome = 'fail';
    if (roll === 1) {
      outcome = 'crit-fail';
    } else if (roll === 20) {
      outcome = 'crit-success';
    } else if (roll >= this.currentDc) {
      outcome = 'success';
    } else {
      outcome = 'fail';
    }

    this.currentOutcome = outcome;
    this.applyOutcomeVisuals(outcome, roll, this.currentDc);

    this.phase = 'resolved';
    this.actionBtn.disabled = false;
    this.actionBtn.textContent = 'Продолжить';
  }

  applyOutcomeVisuals(outcome, roll, dc) {
    this.card.dataset.outcome = outcome;
    this.setPortraitLayers(outcome);

    const map = {
      'crit-fail': {
        badge: 'КРИТ-ПРОВАЛ!',
        title: `Выпала ${roll}! Ой-ой...`,
        desc: `${this.skin.critFailSubject}: вы теряете 1 жизнь, блок остаётся целым.`,
      },
      fail: {
        badge: 'ПОКЕР-ФЕЙС',
        title: `Выпало ${roll} (нужно ${dc}+)`,
        desc: 'Ничего не произошло — кубик отскакивает, блок стоит на месте.',
      },
      success: {
        badge: 'УСПЕХ!',
        title: `Выпало ${roll} против ${dc}!`,
        desc: 'Отличный бросок! Уникальный блок разбит (+50 очков).',
      },
      'crit-success': {
        badge: 'НАТУРАЛЬНАЯ 20!',
        title: 'КРИТ-УСПЕХ — 20!',
        desc: 'Легендарно! Блок разбит (+75 очков) и +1 жизнь!',
      },
    };

    const info = map[outcome];
    const customCopy = this.skin.d20Copy && this.skin.d20Copy[outcome];
    this.emotionBadge.textContent = (customCopy && customCopy.badge) || info.badge;
    this.resultTitleEl.textContent = (customCopy && customCopy.title) || info.title;
    this.resultDescEl.textContent = (customCopy && customCopy.desc) || info.desc;
  }

  finishAndClose() {
    if (this.phase !== 'resolved') return;
    const outcome = this.currentOutcome;
    const roll = this.currentRoll;
    const dc = this.currentDc;
    const cb = this.onResolveCallback;

    this.phase = 'closed';
    this.overlay.classList.remove('open');
    this.onResolveCallback = null;

    if (typeof cb === 'function') {
      cb({ outcome, roll, dc });
    }
  }
}
