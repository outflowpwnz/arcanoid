import { GAME_HEIGHT, GAME_MAX_HEIGHT, GAME_WIDTH, setArenaHeight } from '../game/config.js';
import {
  CHARACTER_SKINS,
  getSkinById,
  getUnlockProgressScore,
  getUnlockedCount,
  isSkinUnlocked,
  loadSavedSkinId,
  recordUnlockProgressScore,
  saveSkinId,
} from '../game/skins.js';
import { ArkanoidScene } from '../game/scenes/ArkanoidScene.js';
import { LocalMockAdapter } from '../api/ApiAdapter.js';
import { D20PopupController } from './D20PopupController.js';
import { FloatingLauncherController } from './FloatingLauncherController.js';
import { WIDGET_STYLES } from './widgetStyles.js';

/**
 * Self-contained floating Web Component for embedding Dicefest Arkanoid on Bitrix pages:
 *   <dicefest-arkanoid auth-token="..." api-base="/api/..." season-id="2026-spring"></dicefest-arkanoid>
 *
 * Starts collapsed as a draggable pixel-art floating button snapping to any of the 4 screen corners.
 * Clicking expands the full-screen game; clicking "Выход" collapses it back to the corner button.
 *
 * Host integration API:
 *   widget.open() / widget.close() / widget.toggle() / widget.setCorner('bottom-right')
 *   widget.onLogin = ({ seasonId, bestScore, source }) => { ... };
 *   widget.onExit = () => { ... };
 *   widget.setAuth({ authToken: '...', userName: '...' });
 *   widget.addEventListener('login-request', (e) => { ... });
 *   widget.addEventListener('exit-request', (e) => { ... });
 */
export class DicefestArkanoidElement extends HTMLElement {
  static get observedAttributes() {
    return ['auth-token', 'api-base', 'season-id', 'user-name', 'asset-base', 'skin', 'open', 'corner'];
  }

  constructor() {
    super();
    this.attachShadow({ mode: 'open' });
    this.game = null;
    this.scene = null;
    this.popup = null;
    this.launcher = null;
    this.adapter = null;
    this.resizeObserver = null;
    this.mounted = false;
    this.isOpen = false;
    this.isPaused = false;
    this.activeSkinId = 'vova';
    this.pendingSkinId = 'vova';
    this.menuScreen = 'home'; // home | characters | rating | howto
    this.newlyUnlockedInRun = [];
    this.hasUnseenUnlock = false;
    this.toastTimer = null;
    this._onLogin = null;
    this._onExit = null;
    this._onKeyDown = this.handleGlobalKeyDown.bind(this);
    this._lastArenaH = GAME_HEIGHT;
    this._lastTouchPadH = 0;
  }

  get onLogin() {
    return this._onLogin;
  }

  set onLogin(fn) {
    this._onLogin = typeof fn === 'function' ? fn : null;
  }

  get onExit() {
    return this._onExit;
  }

  set onExit(fn) {
    this._onExit = typeof fn === 'function' ? fn : null;
  }

  /**
   * Public host API: dynamically update Bitrix auth state after login modal completes.
   */
  setAuth({ authToken = '', userName = '' } = {}) {
    if (authToken) {
      this.setAttribute('auth-token', authToken);
    } else {
      this.removeAttribute('auth-token');
    }
    if (userName) {
      this.setAttribute('user-name', userName);
    }
    if (this.adapter) {
      this.adapter.setAuth({ authToken, userName });
    }
    this.refreshAuthUi();
  }

  connectedCallback() {
    if (this.mounted) return;
    this.mounted = true;

    this.initAdapter();
    const progress = this.getProgressScore();
    this.activeSkinId = loadSavedSkinId(this.getAttribute('skin') || '', progress);
    this.pendingSkinId = this.activeSkinId;
    this.renderShell();
    this.initLauncher();
    this.initPopup();
    this.bindUiEvents();
    this.refreshMenuDynamicUi();
    window.addEventListener('keydown', this._onKeyDown);

    if (this.hasAttribute('open')) {
      this.open();
    } else {
      this.isOpen = false;
    }
  }

  disconnectedCallback() {
    window.removeEventListener('keydown', this._onKeyDown);
    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
      this.resizeObserver = null;
    }
    if (this.toastTimer) {
      clearTimeout(this.toastTimer);
      this.toastTimer = null;
    }
    if (this.launcher) {
      this.launcher.destroy();
      this.launcher = null;
    }
    if (this.popup) {
      this.popup.destroy();
      this.popup = null;
    }
    if (this.game) {
      this.game.destroy(true);
      this.game = null;
    }
    this.mounted = false;
  }

  attributeChangedCallback(name, _oldVal, newVal) {
    if (!this.mounted) return;
    if (name === 'open') {
      if (this.hasAttribute('open')) {
        if (!this.isOpen) this.open();
      } else if (this.isOpen) {
        this.close();
      }
      return;
    }
    if (name === 'corner' && newVal && this.launcher) {
      this.launcher.snapToCorner(newVal, true);
      return;
    }
    if (name === 'skin' && newVal) {
      this.selectSkin(newVal);
      return;
    }
    this.initAdapter();
    this.syncBestScoreHud();
    this.refreshAuthUi();
    this.refreshMenuDynamicUi();
  }

  getAssetBase() {
    const raw = this.getAttribute('asset-base') || './assets/';
    return raw.endsWith('/') ? raw : `${raw}/`;
  }

  open() {
    if (!this.mounted) return;
    this.isOpen = true;
    if (!this.hasAttribute('open')) {
      this.setAttribute('open', '');
    }
    this.ensureGameInitialized();
    if (this.scene) {
      this.scene.setPausedByWidget(false);
    }
    requestAnimationFrame(() => {
      this.syncResponsiveArena();
    });
    this.dispatchEvent(new CustomEvent('widget-open', { bubbles: true, composed: true }));
  }

  close() {
    if (!this.mounted) return;
    this.isOpen = false;
    if (this.hasAttribute('open')) {
      this.removeAttribute('open');
    }
    if (this.scene) {
      this.scene.setPausedByWidget(true);
    }
    if (this.launcher) {
      this.launcher.snapToCorner(this.launcher.corner, false);
    }
    this.dispatchEvent(new CustomEvent('widget-close', { bubbles: true, composed: true }));
  }

  toggle() {
    if (this.isOpen) this.close();
    else this.open();
  }

  setCorner(corner) {
    if (this.launcher) {
      this.launcher.snapToCorner(corner, true);
    }
  }

  initLauncher() {
    const btn = this.shadowRoot.getElementById('launcher-btn');
    if (!btn) return;
    this.launcher = new FloatingLauncherController(btn, {
      initialCorner: this.getAttribute('corner') || '',
      onActivate: () => this.open(),
    });
  }

  ensureGameInitialized() {
    if (this.game) return;
    this.initPhaser();
  }

  getProgressScore() {
    const localBest = this.adapter ? this.adapter.getLocalBestScore() : 0;
    return getUnlockProgressScore(localBest);
  }

  initAdapter() {
    this.adapter = new LocalMockAdapter({
      authToken: this.getAttribute('auth-token') || '',
      apiBase: this.getAttribute('api-base') || '',
      seasonId: this.getAttribute('season-id') || '2026-spring',
      userName: this.getAttribute('user-name') || '',
    });
    // Sync existing season best into unlock progress storage
    const best = this.adapter.getLocalBestScore();
    if (best > 0) {
      recordUnlockProgressScore(best);
    }
  }

  triggerLogin(source = 'menu') {
    const ctx = this.adapter ? this.adapter.getContext() : { seasonId: '', bestScore: 0 };
    const detail = {
      source,
      seasonId: ctx.seasonId,
      bestScore: ctx.bestScore,
    };

    const evt = new CustomEvent('login-request', {
      detail,
      bubbles: true,
      composed: true,
      cancelable: true,
    });
    this.dispatchEvent(evt);

    let handled = evt.defaultPrevented;
    if (typeof this._onLogin === 'function') {
      this._onLogin(detail);
      handled = true;
    }

    if (!handled) {
      this.showToast('Авторизация подключится через виджет Битрикс (callback onLogin)', 'info');
    }
  }

  triggerExit() {
    this.close();
    const evt = new CustomEvent('exit-request', {
      detail: { screen: this.menuScreen },
      bubbles: true,
      composed: true,
      cancelable: true,
    });
    this.dispatchEvent(evt);
    if (typeof this._onExit === 'function') {
      this._onExit();
    }
  }

  showToast(message, variant = 'unlock') {
    if (!this.unlockToast) return;
    this.unlockToast.textContent = message;
    this.unlockToast.className = `toast-banner visible ${variant}`;
    if (this.toastTimer) clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => {
      this.unlockToast.classList.remove('visible');
    }, 3200);
  }

  renderShell() {
    const ctx = this.adapter.getContext();
    const assetBase = this.getAssetBase();
    this.shadowRoot.innerHTML = `
      <style>${WIDGET_STYLES}</style>

      <!-- Floating Draggable 4-Corner Launcher Button (visible while collapsed) -->
      <button
        type="button"
        class="floating-launcher"
        id="launcher-btn"
        aria-label="Открыть Dicefest Arkanoid"
        title="Dicefest Arkanoid — нажми чтобы играть или перекинь в любой угол"
      >
        <img class="launcher-icon" src="${assetBase}ui/launcher-icon.png" alt="Dicefest Arkanoid" draggable="false" />
        <span class="launcher-tag">PLAY</span>
      </button>

      <div class="widget-shell" id="widget-shell">
        <aside class="ear ear-left" aria-hidden="true">
          <slot name="ear-left">
            <div class="ear-placeholder">
              <div class="ear-title">DICEFEST · ЛЕВОЕ УХО</div>
              <div class="ear-sub">Слот под боковой арт<br/>для широких экранов</div>
            </div>
          </slot>
        </aside>

        <section class="arcade-column">
          <header class="hud-bar">
            <div class="hud-group">
              <span class="hud-label">Счёт</span>
              <div>
                <span class="hud-value" id="hud-score">0</span>
                <span class="hud-value combo" id="hud-combo"></span>
              </div>
            </div>

            <div class="hud-center">
              <span class="wave-pill" id="hud-level">УРОВЕНЬ 1</span>
              <div class="lives-row" id="hud-lives" aria-label="Жизни"></div>
            </div>

            <div class="hud-right-wrap">
              <div class="hud-group right">
                <span class="hud-label">Рекорд</span>
                <span class="hud-value" id="hud-best">${ctx.bestScore}</span>
              </div>
              <button
                type="button"
                class="hud-pause-btn"
                id="btn-hud-pause"
                aria-label="Пауза (Esc)"
                title="Пауза (Esc)"
              >
                <span class="pause-bars" aria-hidden="true"><span></span><span></span></span>
              </button>
            </div>
          </header>
          <div class="tempo-track" title="Темп уровня">
            <div class="tempo-fill" id="hud-tempo"></div>
          </div>

          <div class="buff-strip" id="hud-buffs">
            <span class="buff-pill multiball" id="buff-balls"></span>
            <span class="buff-pill wide" id="buff-wide"></span>
          </div>

          <div class="toast-banner" id="unlock-toast" role="status" aria-live="polite"></div>

          <div class="stage-wrap" id="stage-wrap">
            <div id="phaser-mount"></div>

            <!-- Main Start Menu & Sub-Screens Overlay -->
            <div class="overlay open" id="start-overlay">
              <div class="panel-card menu-card">

                <!-- 1. HOME MENU -->
                <div class="menu-screen active" id="screen-home" data-screen="home">
                  <span class="badge-tag" id="home-badge">DICEFEST · ARKANOID</span>
                  <h2 id="home-title">Dicefest Arkanoid</h2>

                  <button type="button" class="active-hero-pill" id="home-hero-pill" data-menu-nav="characters" title="Сменить персонажа">
                    <img class="hero-pill-avatar" id="home-hero-avatar" alt="" />
                    <div class="hero-pill-info">
                      <span class="hero-pill-name" id="home-hero-name">Вова</span>
                      <span class="hero-pill-perk" id="home-hero-perk">Классика</span>
                    </div>
                    <span class="hero-pill-chevron">›</span>
                  </button>

                  <button type="button" class="btn-primary btn-play" id="btn-start">▶ Играть</button>
                  <button type="button" class="btn-secondary btn-restart-pause" id="btn-restart-pause">↺ Начать заново</button>

                  <nav class="menu-nav" aria-label="Разделы игры">
                    <button type="button" class="menu-nav-btn" data-menu-nav="characters">
                      <span class="nav-icon">👤</span>
                      <span class="nav-label">Персонажи</span>
                      <span class="nav-meta" id="nav-chars-count">1/5</span>
                    </button>
                    <button type="button" class="menu-nav-btn" data-menu-nav="rating">
                      <span class="nav-icon">🏆</span>
                      <span class="nav-label">Рейтинг</span>
                      <span class="nav-meta">Сезон</span>
                    </button>
                    <button type="button" class="menu-nav-btn" data-menu-nav="howto">
                      <span class="nav-icon">❓</span>
                      <span class="nav-label">Как играть</span>
                      <span class="nav-meta">Правила</span>
                    </button>
                    <button type="button" class="menu-nav-btn exit" id="btn-exit">
                      <span class="nav-icon">🚪</span>
                      <span class="nav-label">Выход</span>
                      <span class="nav-meta"></span>
                    </button>
                  </nav>

                  <div class="auth-bar" id="home-auth-bar"></div>
                </div>

                <!-- 2. CHARACTERS SECTION -->
                <div class="menu-screen" id="screen-characters" data-screen="characters">
                  <div class="subscreen-header">
                    <button type="button" class="btn-back" data-menu-nav="home">← Назад</button>
                    <h3>Персонажи</h3>
                    <span class="sub-pill" id="chars-header-count">1/5</span>
                  </div>
                  <p class="sub-hint">Набирай очки в забегах, чтобы открывать скрытых героев с уникальными бонусами!</p>
                  <div class="chars-list" id="chars-list" role="radiogroup" aria-label="Выбор персонажа"></div>
                  <div class="chars-footer">
                    <button type="button" class="btn-primary" id="btn-chars-confirm">Принять</button>
                  </div>
                </div>

                <!-- 3. RATING SECTION -->
                <div class="menu-screen" id="screen-rating" data-screen="rating">
                  <div class="subscreen-header">
                    <button type="button" class="btn-back" data-menu-nav="home">← Назад</button>
                    <h3>Рейтинг</h3>
                    <span class="sub-pill" id="rating-season-pill">${ctx.seasonId}</span>
                  </div>
                  <div class="rating-auth-slot" id="rating-auth-slot"></div>
                  <div class="rating-list" id="rating-list"></div>
                </div>

                <!-- 4. HOW TO PLAY SECTION -->
                <div class="menu-screen" id="screen-howto" data-screen="howto">
                  <div class="subscreen-header">
                    <button type="button" class="btn-back" data-menu-nav="home">← Назад</button>
                    <h3>Как играть</h3>
                    <span class="sub-pill">D20</span>
                  </div>

                  <div class="howto-scroll">
                    <div class="howto-block">
                      <div class="howto-title">Управление</div>
                      <p class="howto-text">
                        <strong>ПК:</strong> мышь или клавиши A/D / стрелки · Пробел или клик — бросок · Esc — пауза.<br/>
                        <strong>Телефон:</strong> веди пальцем по нижней зоне экрана · тап — бросок.
                      </p>
                    </div>

                    <div class="howto-block">
                      <div class="howto-title">Блоки и бонусы</div>
                      <div class="legend-grid">
                        <div class="legend-item"><span class="swatch c1"></span><span>1 удар · 10</span></div>
                        <div class="legend-item"><span class="swatch c2"></span><span>2 удара · 25</span></div>
                        <div class="legend-item"><span class="swatch c3"></span><span>3 удара · 40</span></div>
                        <div class="legend-item"><span class="swatch c4"></span><span>D20 блок · 50+</span></div>
                        <div class="legend-item"><span class="swatch c5"></span><span>+Кубик · 30</span></div>
                        <div class="legend-item"><span class="swatch c6"></span><span>Палка ↔ · 20</span></div>
                      </div>
                    </div>

                    <div class="howto-block">
                      <div class="howto-title">Уникальный D20-блок (1 на карте)</div>
                      <ul class="d20-rules">
                        <li><span class="tag-cf">1</span> Крит-провал: −1 ♥, блок остаётся целым</li>
                        <li><span class="tag-fl">&lt;DC</span> Покер-фейс: ничего не происходит</li>
                        <li><span class="tag-ok">≥DC</span> Успех: блок разбит (+50 очков)</li>
                        <li><span class="tag-cr">20</span> Крит-успех: блок разбит (+75) и +1 ♥</li>
                      </ul>
                    </div>
                  </div>
                </div>

              </div>
            </div>

            <!-- Game Over Overlay -->
            <div class="overlay" id="gameover-overlay">
              <div class="panel-card">
                <span class="badge-tag" id="go-badge">ИГРА ОКОНЧЕНА</span>
                <h2 id="go-title">${getSkinById(this.activeSkinId).defeatTitle}</h2>

                <div class="stats-grid">
                  <div class="stat-box">
                    <div class="s-lbl">Очки</div>
                    <div class="s-val" id="go-score">0</div>
                  </div>
                  <div class="stat-box">
                    <div class="s-lbl">Уровень</div>
                    <div class="s-val" id="go-level">1</div>
                  </div>
                  <div class="stat-box">
                    <div class="s-lbl">Рекорд</div>
                    <div class="s-val" id="go-best">0</div>
                  </div>
                </div>

                <div class="go-unlock-box" id="go-unlock-box"></div>
                <div class="go-auth-slot" id="go-auth-slot"></div>

                <div class="go-actions">
                  <button type="button" class="btn-primary" id="btn-restart">Сыграть ещё</button>
                  <button type="button" class="btn-secondary" id="btn-go-menu">В меню</button>
                </div>
              </div>
            </div>

            <!-- D20 Skill Check Popup -->
            <div class="overlay" id="d20-modal">
              <div class="d20-card" id="d20-card" data-outcome="wait">
                <div class="d20-layout">
                  <div class="d20-left">
                    <div class="portrait-wrap" id="d20-portrait-wrap" data-outcome="wait">
                      <img class="p-layer p-bg" id="d20-layer-bg" alt="" />
                      <div class="p-char-group" id="d20-char-group">
                        <img class="p-layer p-base" id="d20-layer-base" alt="" />
                        <img class="p-layer p-face" id="d20-layer-face" alt="" />
                      </div>
                      <img class="p-layer p-fx1" id="d20-layer-fx1" alt="" />
                      <img class="p-layer p-fx2" id="d20-layer-fx2" alt="" />
                    </div>
                    <div class="emotion-badge" id="d20-emotion-badge">ПРОВЕРКА D20</div>
                  </div>

                  <div class="d20-right">
                    <div class="dc-row">
                      <span>СЛОЖНОСТЬ:</span>
                      <strong id="d20-dc-value">12</strong>
                    </div>

                    <div class="d20-die-box" id="d20-die-box" title="Нажмите, чтобы бросить d20">
                      <span class="d20-die-num" id="d20-die-num">d20</span>
                    </div>

                    <div class="d20-result-title" id="d20-result-title">Нужно выбросить 12+</div>
                    <div class="d20-result-desc" id="d20-result-desc"></div>

                    <button type="button" class="btn-primary" id="d20-action-btn">Бросить d20</button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <aside class="ear ear-right" aria-hidden="true">
          <slot name="ear-right">
            <div class="ear-placeholder">
              <div class="ear-title">DICEFEST · ПРАВОЕ УХО</div>
              <div class="ear-sub">Слот под боковой арт<br/>для широких экранов</div>
            </div>
          </slot>
        </aside>
      </div>
    `;

    this.hudScore = this.shadowRoot.getElementById('hud-score');
    this.hudCombo = this.shadowRoot.getElementById('hud-combo');
    this.hudLevel = this.shadowRoot.getElementById('hud-level');
    this.hudLives = this.shadowRoot.getElementById('hud-lives');
    this.hudBest = this.shadowRoot.getElementById('hud-best');
    this.hudTempo = this.shadowRoot.getElementById('hud-tempo');
    this.buffBalls = this.shadowRoot.getElementById('buff-balls');
    this.buffWide = this.shadowRoot.getElementById('buff-wide');
    this.unlockToast = this.shadowRoot.getElementById('unlock-toast');

    this.startOverlay = this.shadowRoot.getElementById('start-overlay');
    this.gameoverOverlay = this.shadowRoot.getElementById('gameover-overlay');
    this.d20Modal = this.shadowRoot.getElementById('d20-modal');
    this.btnHudPause = this.shadowRoot.getElementById('btn-hud-pause');
    this.btnStart = this.shadowRoot.getElementById('btn-start');
    this.btnRestartPause = this.shadowRoot.getElementById('btn-restart-pause');
    this.btnCharsConfirm = this.shadowRoot.getElementById('btn-chars-confirm');
    this.homeBadge = this.shadowRoot.getElementById('home-badge');
    this.homeTitle = this.shadowRoot.getElementById('home-title');

    this.homeHeroAvatar = this.shadowRoot.getElementById('home-hero-avatar');
    this.homeHeroName = this.shadowRoot.getElementById('home-hero-name');
    this.homeHeroPerk = this.shadowRoot.getElementById('home-hero-perk');
    this.navCharsCount = this.shadowRoot.getElementById('nav-chars-count');
    this.charsHeaderCount = this.shadowRoot.getElementById('chars-header-count');
    this.charsListEl = this.shadowRoot.getElementById('chars-list');
    this.ratingListEl = this.shadowRoot.getElementById('rating-list');
    this.ratingSeasonPill = this.shadowRoot.getElementById('rating-season-pill');
    this.homeAuthBar = this.shadowRoot.getElementById('home-auth-bar');
    this.ratingAuthSlot = this.shadowRoot.getElementById('rating-auth-slot');

    this.goBadge = this.shadowRoot.getElementById('go-badge');
    this.goTitle = this.shadowRoot.getElementById('go-title');
    this.goScore = this.shadowRoot.getElementById('go-score');
    this.goLevel = this.shadowRoot.getElementById('go-level');
    this.goBest = this.shadowRoot.getElementById('go-best');
    this.goUnlockBox = this.shadowRoot.getElementById('go-unlock-box');
    this.goAuthSlot = this.shadowRoot.getElementById('go-auth-slot');
  }

  initPopup() {
    this.popup = new D20PopupController(this.shadowRoot, this.getAssetBase(), this.activeSkinId);
  }

  computeResponsiveArenaSize(stageWrap) {
    const rect = stageWrap.getBoundingClientRect();
    const w = Math.max(1, rect.width);
    const h = Math.max(1, rect.height);
    const ratio = h / w;
    const baseRatio = GAME_HEIGHT / GAME_WIDTH;

    if (ratio > baseRatio + 0.03) {
      const targetH = Math.min(GAME_MAX_HEIGHT, Math.max(GAME_HEIGHT, Math.round(GAME_WIDTH * ratio)));
      const touchPadH = targetH >= 770 ? 54 : targetH >= 715 ? 28 : 0;
      return { height: targetH, touchPadHeight: touchPadH };
    }
    return { height: GAME_HEIGHT, touchPadHeight: 0 };
  }

  syncResponsiveArena() {
    const stageWrap = this.shadowRoot.getElementById('stage-wrap');
    if (!stageWrap) return;
    const { height, touchPadHeight } = this.computeResponsiveArenaSize(stageWrap);
    if (height !== this._lastArenaH || touchPadHeight !== this._lastTouchPadH) {
      this._lastArenaH = height;
      this._lastTouchPadH = touchPadHeight;
      setArenaHeight(height, touchPadHeight);
      if (this.scene) {
        this.scene.resizeArena(height, touchPadHeight);
      }
    }
    if (this.game && this.game.scale) {
      this.game.scale.refresh();
    }
  }

  initPhaser() {
    const mountEl = this.shadowRoot.getElementById('phaser-mount');
    const stageWrap = this.shadowRoot.getElementById('stage-wrap');
    const initialSize = this.computeResponsiveArenaSize(stageWrap);
    this._lastArenaH = initialSize.height;
    this._lastTouchPadH = initialSize.touchPadHeight;
    setArenaHeight(initialSize.height, initialSize.touchPadHeight);

    this.game = new Phaser.Game({
      type: Phaser.AUTO,
      parent: mountEl,
      width: GAME_WIDTH,
      height: initialSize.height,
      backgroundColor: '#110e24',
      pixelArt: true,
      antialias: false,
      roundPixels: true,
      scale: {
        mode: Phaser.Scale.FIT,
        autoCenter: Phaser.Scale.CENTER_BOTH,
      },
      scene: [ArkanoidScene],
    });

    this.game.registry.set('assetBase', this.getAssetBase());
    this.game.registry.set('skinId', this.activeSkinId);
    this.game.registry.set('stageEl', stageWrap);

    this.game.events.on('arkanoid-ready', (scene) => {
      this.scene = scene;
      this.scene.setPausedByWidget(!this.isOpen);
      this.scene.setPausedByUser(this.isPaused);
      this.syncResponsiveArena();
      this.syncPauseButtonVisibility();
      this.dispatchEvent(new CustomEvent('ready', { detail: { scene }, bubbles: true, composed: true }));
    });

    this.game.events.on('arkanoid-state', () => {
      this.syncPauseButtonVisibility();
    });

    this.game.events.on('arkanoid-hud', (hud) => {
      this.updateHud(hud);
    });

    this.game.events.on('arkanoid-skin-unlocked', ({ skins }) => {
      if (!skins || skins.length === 0) return;
      for (const s of skins) {
        if (!this.newlyUnlockedInRun.some((u) => u.id === s.id)) {
          this.newlyUnlockedInRun.push(s);
        }
      }
      this.hasUnseenUnlock = true;
      const latest = skins[skins.length - 1];
      this.showToast(`🔓 Открыт персонаж: ${latest.name} (${latest.perkBadge})!`, 'unlock');
      this.refreshMenuDynamicUi();
    });

    this.game.events.on('arkanoid-d20-trigger', (payload) => {
      this.popup.open(payload, (result) => {
        if (this.scene) {
          this.scene.resolveD20Outcome(result);
        }
      });
    });

    this.game.events.on('arkanoid-gameover', async (runResult) => {
      this.isPaused = false;
      const submission = await this.adapter.submitRun(runResult);
      const extraUnlocked = recordUnlockProgressScore(submission.bestScore);
      for (const s of extraUnlocked) {
        if (!this.newlyUnlockedInRun.some((u) => u.id === s.id)) {
          this.newlyUnlockedInRun.push(s);
        }
      }
      this.showGameOver(runResult, submission);
      this.refreshMenuDynamicUi();
      this.syncPauseButtonVisibility();
      this.dispatchEvent(
        new CustomEvent('gameover', {
          detail: { ...runResult, ...submission, unlockedSkins: [...this.newlyUnlockedInRun] },
          bubbles: true,
          composed: true,
        })
      );
    });

    if (typeof ResizeObserver !== 'undefined') {
      this.resizeObserver = new ResizeObserver(() => {
        this.syncResponsiveArena();
      });
      this.resizeObserver.observe(stageWrap);
    }
  }

  syncPauseButtonVisibility() {
    if (!this.btnHudPause) return;
    const canShow =
      Boolean(this.scene && this.scene.canPauseGame()) &&
      !this.isPaused &&
      !this.startOverlay.classList.contains('open') &&
      !this.gameoverOverlay.classList.contains('open') &&
      !(this.d20Modal && this.d20Modal.classList.contains('open'));
    this.btnHudPause.classList.toggle('visible', canShow);
  }

  pauseGame() {
    if (!this.isOpen || !this.scene || !this.scene.canPauseGame() || this.isPaused) return;
    if (
      this.gameoverOverlay.classList.contains('open') ||
      (this.d20Modal && this.d20Modal.classList.contains('open'))
    ) {
      return;
    }
    this.isPaused = true;
    this.scene.setPausedByUser(true);
    this.setMenuScreen('home');
    this.startOverlay.classList.add('open');
    this.syncPauseButtonVisibility();
  }

  resumeGame() {
    if (!this.isPaused) return;
    this.isPaused = false;
    this.startOverlay.classList.remove('open');
    if (this.scene) {
      this.scene.setPausedByUser(false);
    }
    this.refreshMenuDynamicUi();
    this.syncPauseButtonVisibility();
  }

  startNewRunFromMenu() {
    if (!this.scene) return;
    this.isPaused = false;
    this.newlyUnlockedInRun = [];
    this.startOverlay.classList.remove('open');
    this.gameoverOverlay.classList.remove('open');
    this.scene.startNewRun();
    this.refreshMenuDynamicUi();
    this.syncPauseButtonVisibility();
  }

  handleGlobalKeyDown(evt) {
    if (evt.key !== 'Escape' || !this.isOpen) return;
    if (
      this.gameoverOverlay.classList.contains('open') ||
      (this.d20Modal && this.d20Modal.classList.contains('open'))
    ) {
      return;
    }

    if (!this.startOverlay.classList.contains('open')) {
      if (this.scene && this.scene.canPauseGame()) {
        evt.preventDefault();
        this.pauseGame();
      }
      return;
    }

    if (this.menuScreen !== 'home') {
      evt.preventDefault();
      this.pendingSkinId = this.activeSkinId;
      this.setMenuScreen('home');
      return;
    }

    if (this.isPaused) {
      evt.preventDefault();
      this.resumeGame();
    }
  }

  setMenuScreen(screenName) {
    if (screenName === 'characters') {
      this.hasUnseenUnlock = false;
      this.pendingSkinId = this.activeSkinId;
    } else if (this.menuScreen === 'characters' && screenName === 'home') {
      this.pendingSkinId = this.activeSkinId;
    }
    this.menuScreen = screenName;
    this.shadowRoot.querySelectorAll('.menu-screen').forEach((el) => {
      el.classList.toggle('active', el.dataset.screen === screenName);
    });
    this.refreshMenuDynamicUi();
  }

  bindUiEvents() {
    const btnRestart = this.shadowRoot.getElementById('btn-restart');
    const btnGoMenu = this.shadowRoot.getElementById('btn-go-menu');
    const btnExit = this.shadowRoot.getElementById('btn-exit');

    this.btnStart.addEventListener('click', () => {
      if (this.isPaused) {
        this.resumeGame();
      } else {
        this.startNewRunFromMenu();
      }
    });

    if (this.btnRestartPause) {
      this.btnRestartPause.addEventListener('click', () => {
        this.startNewRunFromMenu();
      });
    }

    if (this.btnHudPause) {
      this.btnHudPause.addEventListener('click', () => {
        this.pauseGame();
      });
    }

    if (this.btnCharsConfirm) {
      this.btnCharsConfirm.addEventListener('click', () => {
        if (this.pendingSkinId && this.pendingSkinId !== this.activeSkinId) {
          this.selectSkin(this.pendingSkinId);
        }
        if (this.isPaused) {
          this.resumeGame();
        } else {
          this.setMenuScreen('home');
        }
      });
    }

    btnRestart.addEventListener('click', () => {
      this.startNewRunFromMenu();
    });

    btnGoMenu.addEventListener('click', () => {
      this.isPaused = false;
      this.gameoverOverlay.classList.remove('open');
      this.setMenuScreen('home');
      this.startOverlay.classList.add('open');
      if (this.scene) {
        this.scene.returnToMenu();
      }
      this.syncPauseButtonVisibility();
    });

    btnExit.addEventListener('click', () => {
      this.triggerExit();
    });

    // Delegate menu navigation, character selection, and login buttons across Shadow DOM
    this.shadowRoot.addEventListener('click', (evt) => {
      const target = evt.target;
      if (!(target instanceof Element)) return;

      const navBtn = target.closest('[data-menu-nav]');
      if (navBtn) {
        const dest = navBtn.getAttribute('data-menu-nav');
        if (dest) this.setMenuScreen(dest);
        return;
      }

      const loginBtn = target.closest('[data-login-trigger]');
      if (loginBtn) {
        const source = loginBtn.getAttribute('data-login-trigger') || 'menu';
        this.triggerLogin(source);
        return;
      }

      const pickRow = target.closest('[data-pick-skin]');
      if (pickRow) {
        const skinId = pickRow.getAttribute('data-pick-skin');
        if (skinId) {
          this.pickPendingSkin(skinId);
        }
        return;
      }

      const skinRow = target.closest('[data-select-skin]');
      if (skinRow) {
        const skinId = skinRow.getAttribute('data-select-skin');
        if (skinId && this.selectSkin(skinId)) {
          const s = getSkinById(skinId);
          this.showToast(`Выбран персонаж: ${s.name}!`, 'info');
        }
      }
    });
  }

  pickPendingSkin(skinId) {
    const progress = this.getProgressScore();
    const skin = getSkinById(skinId);
    if (!isSkinUnlocked(skin, progress)) {
      this.showToast(`Нужно ${skin.unlockScore} очков, чтобы открыть этого героя!`, 'info');
      return false;
    }
    this.pendingSkinId = skin.id;
    this.refreshMenuDynamicUi();
    return true;
  }

  selectSkin(skinId) {
    const progress = this.getProgressScore();
    const skin = getSkinById(skinId);
    if (!isSkinUnlocked(skin, progress)) {
      this.showToast(`Нужно ${skin.unlockScore} очков, чтобы открыть этого героя!`, 'info');
      return false;
    }

    this.activeSkinId = skin.id;
    this.pendingSkinId = skin.id;
    saveSkinId(skin.id);

    if (this.goTitle) {
      this.goTitle.textContent = skin.defeatTitle;
    }
    if (this.popup) {
      this.popup.setSkin(skin.id);
    }
    if (this.scene) {
      this.scene.setSkin(skin.id);
    }
    this.refreshMenuDynamicUi();
    return true;
  }

  refreshMenuDynamicUi() {
    const progress = this.getProgressScore();
    const activeSkin = getSkinById(this.activeSkinId);
    const assetBase = this.getAssetBase();
    const unlockedCount = getUnlockedCount(progress);
    const totalCount = CHARACTER_SKINS.length;

    // 0. Pause vs Start Menu mode
    if (this.homeBadge) {
      this.homeBadge.textContent = this.isPaused ? 'ПАУЗА' : 'DICEFEST · ARKANOID';
      this.homeBadge.classList.toggle('paused', this.isPaused);
    }
    if (this.homeTitle) {
      this.homeTitle.textContent = this.isPaused ? 'Игра на паузе' : 'Dicefest Arkanoid';
    }
    if (this.btnStart) {
      this.btnStart.textContent = this.isPaused ? '▶ Продолжить' : '▶ Играть';
    }
    if (this.btnRestartPause) {
      this.btnRestartPause.classList.toggle('visible', this.isPaused);
    }

    // 1. Home Hero Pill
    if (this.homeHeroAvatar) {
      this.homeHeroAvatar.src = `${assetBase}${activeSkin.avatarPath}`;
      this.homeHeroAvatar.alt = activeSkin.name;
    }
    if (this.homeHeroName) {
      this.homeHeroName.textContent = activeSkin.name;
    }
    if (this.homeHeroPerk) {
      this.homeHeroPerk.textContent = activeSkin.perkBadge;
    }

    // 2. Nav badges
    if (this.navCharsCount) {
      this.navCharsCount.textContent = `${unlockedCount}/${totalCount}`;
      this.navCharsCount.classList.toggle('has-new', this.hasUnseenUnlock);
    }
    if (this.charsHeaderCount) {
      this.charsHeaderCount.textContent = `${unlockedCount}/${totalCount}`;
    }

    // 3. Characters List (Locked heroes stay hidden behind silhouette '?', unlocked use radio circles!)
    if (this.charsListEl) {
      const selectedId = this.pendingSkinId || this.activeSkinId;
      this.charsListEl.innerHTML = CHARACTER_SKINS.map((skin) => {
        const unlocked = isSkinUnlocked(skin, progress);
        const isSelected = unlocked && skin.id === selectedId;
        if (!unlocked) {
          const pct = Math.min(100, Math.round((progress / Math.max(1, skin.unlockScore)) * 100));
          return `
            <div class="char-row locked" data-skin-id="${skin.id}">
              <div class="char-silhouette" aria-hidden="true">
                <span class="sil-q">?</span>
              </div>
              <div class="char-info">
                <div class="char-top-line">
                  <span class="char-name">Секретный герой</span>
                  <span class="char-lock-pill">🔒 ${skin.unlockScore}</span>
                </div>
                <div class="char-desc">Откроется при счёте ${skin.unlockScore} очков</div>
                <div class="char-progress-track">
                  <div class="char-progress-fill" style="width:${pct}%"></div>
                </div>
                <div class="char-progress-txt">${progress} / ${skin.unlockScore}</div>
              </div>
            </div>
          `;
        }

        return `
          <button
            type="button"
            role="radio"
            aria-checked="${isSelected ? 'true' : 'false'}"
            class="char-row unlocked${isSelected ? ' active' : ''}"
            data-pick-skin="${skin.id}"
            data-skin-id="${skin.id}"
          >
            <img class="char-avatar" src="${assetBase}${skin.avatarPath}" alt="${skin.name}" />
            <div class="char-info">
              <div class="char-top-line">
                <span class="char-name">${skin.name}</span>
                <span class="char-perk-pill">${skin.perkBadge}</span>
              </div>
              <div class="char-desc">${skin.perkDesc}</div>
            </div>
            <span class="char-radio${isSelected ? ' checked' : ''}" aria-hidden="true"></span>
          </button>
        `;
      }).join('');
    }

    if (this.btnCharsConfirm) {
      if (this.isPaused) {
        this.btnCharsConfirm.textContent =
          this.pendingSkinId !== this.activeSkinId ? 'Принять и продолжить' : 'Продолжить';
      } else {
        this.btnCharsConfirm.textContent = 'Принять';
      }
    }

    // 4. Leaderboard
    this.renderLeaderboard();

    // 5. Auth bars
    this.refreshAuthUi();
  }

  renderLeaderboard() {
    if (!this.ratingListEl || !this.adapter) return;
    const ctx = this.adapter.getContext();
    if (this.ratingSeasonPill) {
      this.ratingSeasonPill.textContent = ctx.seasonId;
    }
    const rows = this.adapter.getLeaderboard();
    this.ratingListEl.innerHTML = rows
      .map((row) => {
        const medal = row.rank === 1 ? '🥇' : row.rank === 2 ? '🥈' : row.rank === 3 ? '🥉' : `#${row.rank}`;
        const cls = row.isCurrentUser ? 'rating-row me' : 'rating-row';
        return `
          <div class="${cls}">
            <span class="r-rank">${medal}</span>
            <div class="r-player">
              <span class="r-name">${row.name}</span>
              <span class="r-meta">Уровень ${row.level} · ${row.skinName}</span>
            </div>
            <span class="r-score">${row.score}</span>
          </div>
        `;
      })
      .join('');
  }

  refreshAuthUi() {
    if (!this.adapter) return;
    const ctx = this.adapter.getContext();

    if (this.homeAuthBar) {
      if (ctx.authorized) {
        this.homeAuthBar.innerHTML = `
          <div class="auth-status authed">
            <span>✓ ${ctx.userName} · Сезон «${ctx.seasonId}»</span>
          </div>
        `;
      } else {
        this.homeAuthBar.innerHTML = `
          <div class="auth-status guest">
            <span>Войдите, чтобы сохранять рейтинг</span>
            <button type="button" class="btn-login" data-login-trigger="menu">Войти</button>
          </div>
        `;
      }
    }

    if (this.ratingAuthSlot) {
      if (ctx.authorized) {
        this.ratingAuthSlot.innerHTML = `
          <div class="auth-banner authed">
            Вы авторизованы как <strong>${ctx.userName}</strong>. Результаты сезона «${ctx.seasonId}» готовы к отправке в рейтинг Битрикс.
          </div>
        `;
      } else {
        this.ratingAuthSlot.innerHTML = `
          <div class="auth-banner guest with-btn">
            <span>Вы играете как гость. Войдите, чтобы попасть в сезонный рейтинг!</span>
            <button type="button" class="btn-login" data-login-trigger="rating">Войти</button>
          </div>
        `;
      }
    }

    if (this.goAuthSlot) {
      if (ctx.authorized) {
        this.goAuthSlot.innerHTML = `
          <div class="auth-banner authed">
            Сезон «${ctx.seasonId}»: профиль <strong>${ctx.userName}</strong> авторизован.
          </div>
        `;
      } else {
        this.goAuthSlot.innerHTML = `
          <div class="auth-banner guest with-btn">
            <span>Войдите на сайт, чтобы зафиксировать рекорд в рейтинге!</span>
            <button type="button" class="btn-login" data-login-trigger="gameover">Войти</button>
          </div>
        `;
      }
    }
  }

  syncBestScoreHud() {
    if (this.hudBest && this.adapter) {
      this.hudBest.textContent = String(this.adapter.getLocalBestScore());
    }
  }

  updateHud({ score, level, lives, maxLives, combo, rampPct = 0, ballCount = 1, widePaddleSec = 0 }) {
    this.hudScore.textContent = String(score);
    this.hudCombo.textContent = combo > 1 ? `x${combo.toFixed(1)}` : '';
    this.hudLevel.textContent = `УРОВЕНЬ ${level}`;
    if (this.hudTempo) {
      this.hudTempo.style.width = `${Math.max(0, Math.min(100, rampPct))}%`;
    }
    if (this.buffBalls) {
      if (ballCount > 1) {
        this.buffBalls.textContent = `D20 ×${ballCount}`;
        this.buffBalls.classList.add('visible');
      } else {
        this.buffBalls.classList.remove('visible');
      }
    }
    if (this.buffWide) {
      if (widePaddleSec > 0) {
        this.buffWide.textContent = `↔ ПАЛКА ${widePaddleSec}с`;
        this.buffWide.classList.add('visible');
        this.buffWide.classList.toggle('warn', widePaddleSec <= 3);
      } else {
        this.buffWide.classList.remove('visible', 'warn');
      }
    }

    const bestNow = Math.max(score, this.adapter.getLocalBestScore());
    this.hudBest.textContent = String(bestNow);

    const totalSlots = Math.max(3, Math.min(maxLives || 5, lives));
    let html = '';
    for (let i = 0; i < totalSlots; i++) {
      const cls = i < lives ? (i >= 3 ? 'heart bonus' : 'heart') : 'heart lost';
      html += `<span class="${cls}">♥</span>`;
    }
    this.hudLives.innerHTML = html;
  }

  showGameOver(runResult, submission) {
    const skin = getSkinById(this.activeSkinId);
    const assetBase = this.getAssetBase();

    if (this.goTitle) {
      this.goTitle.textContent = skin.defeatTitle;
    }
    this.goScore.textContent = String(runResult.score);
    this.goLevel.textContent = String(runResult.level);
    this.goBest.textContent = String(submission.bestScore);
    this.goBadge.textContent = submission.isNewBest ? 'НОВЫЙ РЕКОРД!' : 'ИГРА ОКОНЧЕНА';

    if (this.goUnlockBox) {
      if (this.newlyUnlockedInRun.length > 0) {
        const latest = this.newlyUnlockedInRun[this.newlyUnlockedInRun.length - 1];
        this.goUnlockBox.innerHTML = `
          <div class="unlock-reward-card">
            <img class="unlock-avatar" src="${assetBase}${latest.avatarPath}" alt="${latest.name}" />
            <div class="unlock-meta">
              <div class="unlock-kicker">🔓 НОВЫЙ ПЕРСОНАЖ ОТКРЫТ!</div>
              <div class="unlock-name">${latest.name} · ${latest.perkBadge}</div>
              <div class="unlock-desc">${latest.perkDesc}</div>
            </div>
            <button type="button" class="btn-equip" data-select-skin="${latest.id}">Взять</button>
          </div>
        `;
        this.goUnlockBox.style.display = 'block';
      } else {
        this.goUnlockBox.innerHTML = '';
        this.goUnlockBox.style.display = 'none';
      }
    }

    this.refreshAuthUi();
    this.gameoverOverlay.classList.add('open');
  }
}

export function registerDicefestArkanoid() {
  if (!customElements.get('dicefest-arkanoid')) {
    customElements.define('dicefest-arkanoid', DicefestArkanoidElement);
  }
}
