export const WIDGET_STYLES = /* css */ `
  :host {
    position: fixed;
    inset: 0;
    z-index: 99999;
    display: block;
    width: 100%;
    height: 100dvh;
    background: transparent;
    color: #f3efff;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    box-sizing: border-box;
    user-select: none;
    -webkit-user-select: none;
    pointer-events: none;
    overflow: hidden;
  }

  :host([open]) {
    pointer-events: auto;
  }

  *, *::before, *::after {
    box-sizing: border-box;
  }

  /* =========================================================
     FLOATING DRAGGABLE 4-CORNER LAUNCHER BUTTON
     ========================================================= */
  .floating-launcher {
    position: fixed;
    top: 0;
    left: 0;
    z-index: 100;
    width: 68px;
    height: 68px;
    padding: 4px;
    border: none;
    border-radius: 16px;
    background: radial-gradient(circle at 50% 30%, #2c1e66 0%, #140e30 85%);
    box-shadow:
      0 10px 26px rgba(8, 5, 22, 0.72),
      0 0 0 2px rgba(250, 204, 21, 0.55),
      0 0 18px rgba(139, 92, 246, 0.45);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: grab;
    pointer-events: auto;
    touch-action: none;
    will-change: transform;
    transition: opacity 0.22s ease, box-shadow 0.18s ease;
  }

  .floating-launcher.snapping {
    transition: transform 0.38s cubic-bezier(0.22, 1.15, 0.36, 1), opacity 0.22s ease, box-shadow 0.18s ease;
  }

  .floating-launcher:hover:not(.dragging) {
    box-shadow:
      0 12px 30px rgba(8, 5, 22, 0.8),
      0 0 0 2px #fde047,
      0 0 24px rgba(167, 139, 250, 0.75);
  }

  .floating-launcher.dragging {
    cursor: grabbing;
    box-shadow:
      0 18px 40px rgba(8, 5, 22, 0.85),
      0 0 0 3px #fde047,
      0 0 28px rgba(250, 204, 21, 0.55);
  }

  .floating-launcher.dragging .launcher-icon {
    transform: scale(1.08);
  }

  :host([open]) .floating-launcher {
    opacity: 0;
    pointer-events: none;
  }

  .launcher-icon {
    width: 56px;
    height: 56px;
    display: block;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    pointer-events: none;
    transition: transform 0.14s ease;
  }

  .launcher-tag {
    position: absolute;
    bottom: -6px;
    left: 50%;
    transform: translateX(-50%);
    padding: 1px 6px;
    border-radius: 999px;
    background: linear-gradient(180deg, #facc15 0%, #d97706 100%);
    border: 1px solid #131122;
    color: #1c1005;
    font-family: monospace;
    font-size: 9px;
    font-weight: 900;
    letter-spacing: 0.08em;
    pointer-events: none;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.55);
  }

  .widget-shell {
    position: relative;
    display: flex;
    align-items: stretch;
    justify-content: center;
    width: 100%;
    height: 100%;
    background: radial-gradient(circle at 50% 25%, #1d163f 0%, #0b0918 75%);
    overflow: hidden;
    opacity: 0;
    visibility: hidden;
    pointer-events: none;
    transform: scale(0.96);
    transition: opacity 0.24s ease, transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), visibility 0.24s ease;
  }

  :host([open]) .widget-shell {
    opacity: 1;
    visibility: visible;
    pointer-events: auto;
    transform: scale(1);
  }

  /* Responsive Side Ears (visible automatically on landscape / desktop screens) */
  .ear {
    flex: 1 1 0;
    min-width: 0;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    position: relative;
    background: linear-gradient(180deg, #100c24 0%, #171133 50%, #0d0a1e 100%);
  }

  .ear-left {
    border-right: 1px solid rgba(139, 109, 240, 0.22);
  }

  .ear-right {
    border-left: 1px solid rgba(139, 109, 240, 0.22);
  }

  .ear-placeholder {
    width: calc(100% - 32px);
    max-width: 280px;
    height: calc(100% - 48px);
    max-height: 620px;
    border: 1px dashed rgba(139, 109, 240, 0.22);
    border-radius: 14px;
    background:
      radial-gradient(circle at 50% 30%, rgba(139, 92, 246, 0.12), transparent 65%),
      repeating-linear-gradient(
        -45deg,
        rgba(255, 255, 255, 0.015),
        rgba(255, 255, 255, 0.015) 10px,
        transparent 10px,
        transparent 20px
      );
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 10px;
    padding: 20px;
    text-align: center;
    color: rgba(196, 181, 253, 0.45);
    pointer-events: none;
  }

  .ear-placeholder .ear-title {
    font-family: monospace;
    font-size: 12px;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: rgba(216, 180, 254, 0.6);
  }

  .ear-placeholder .ear-sub {
    font-size: 12px;
    line-height: 1.45;
  }

  /* Hide placeholder text cleanly when ears are very narrow */
  @media (max-width: 720px) {
    .ear-placeholder {
      opacity: 0;
    }
  }

  /* Center Vertical Arcade Column: full-bleed on portrait mobile, proportional on wide screens */
  .arcade-column {
    position: relative;
    flex: 0 1 auto;
    width: min(100%, calc(100dvh * 480 / 740));
    max-width: 100%;
    min-width: 0;
    height: 100%;
    display: flex;
    flex-direction: column;
    background: #110e24;
    box-shadow: 0 0 42px rgba(0, 0, 0, 0.65);
    overflow: hidden;
  }

  @media (max-aspect-ratio: 480/740) {
    .ear {
      display: none;
    }
    .arcade-column {
      flex: 1 1 100%;
      width: 100%;
      padding-bottom: env(safe-area-inset-bottom, 0px);
    }
  }

  /* Top Compact Arcade HUD (with iPhone safe-area-inset-top support) */
  .hud-bar {
    flex: 0 0 auto;
    min-height: 54px;
    padding: calc(6px + env(safe-area-inset-top, 0px)) 12px 6px;
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    align-items: center;
    gap: 8px;
    background: linear-gradient(180deg, #1f1744 0%, #151030 100%);
    border-bottom: 2px solid #4c369e;
    z-index: 5;
  }

  .hud-group {
    display: flex;
    flex-direction: column;
    gap: 1px;
  }

  .hud-right-wrap {
    display: flex;
    align-items: center;
    justify-content: flex-end;
    gap: 8px;
  }

  .hud-group.right {
    align-items: flex-end;
    text-align: right;
  }

  .hud-pause-btn {
    width: 30px;
    height: 30px;
    padding: 0;
    border-radius: 8px;
    border: 1px solid rgba(196, 181, 253, 0.42);
    background: rgba(139, 92, 246, 0.22);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    opacity: 0;
    pointer-events: none;
    transform: scale(0.9);
    transition: opacity 0.16s ease, transform 0.16s ease, background 0.15s ease, border-color 0.15s ease;
    flex-shrink: 0;
  }

  .hud-pause-btn.visible {
    opacity: 1;
    pointer-events: auto;
    transform: scale(1);
  }

  .hud-pause-btn:hover {
    background: rgba(139, 92, 246, 0.42);
    border-color: #facc15;
  }

  .hud-pause-btn:active {
    transform: scale(0.94);
  }

  .pause-bars {
    display: inline-flex;
    align-items: center;
    gap: 3px;
  }

  .pause-bars span {
    display: block;
    width: 3px;
    height: 11px;
    border-radius: 1.5px;
    background: #ede9fe;
  }

  .hud-label {
    font-family: monospace;
    font-size: 10px;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #a796e6;
  }

  .hud-value {
    font-family: monospace;
    font-size: 17px;
    font-weight: 800;
    color: #fff;
    line-height: 1.1;
  }

  .hud-value.combo {
    color: #fde047;
    font-size: 12px;
    margin-left: 5px;
  }

  .hud-center {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
  }

  .wave-pill {
    font-family: monospace;
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(139, 92, 246, 0.28);
    border: 1px solid rgba(196, 181, 253, 0.45);
    color: #ede9fe;
  }

  .lives-row {
    display: flex;
    align-items: center;
    gap: 3px;
    font-size: 15px;
    line-height: 1;
  }

  .heart {
    color: #fb7185;
    text-shadow: 0 0 8px rgba(251, 113, 133, 0.65);
    transition: transform 0.2s ease, opacity 0.2s ease;
  }

  .heart.lost {
    color: #3b2f63;
    text-shadow: none;
    opacity: 0.45;
  }

  .heart.bonus {
    color: #fde047;
    text-shadow: 0 0 10px rgba(253, 224, 71, 0.75);
  }

  /* Slim 3px intra-level tempo/intensity ramp bar right under HUD */
  .tempo-track {
    flex: 0 0 auto;
    width: 100%;
    height: 3px;
    background: #171232;
    overflow: hidden;
    z-index: 5;
  }

  .tempo-fill {
    width: 0%;
    height: 100%;
    background: linear-gradient(90deg, #8b5cf6 0%, #f59e0b 65%, #f43f5e 100%);
    transition: width 0.22s linear;
  }

  /* Active Buff Overlay Strip (zero layout shift) */
  .buff-strip {
    position: absolute;
    top: calc(62px + env(safe-area-inset-top, 0px));
    left: 10px;
    right: 10px;
    display: flex;
    justify-content: center;
    gap: 8px;
    pointer-events: none;
    z-index: 12;
  }

  /* Unlock / Info Toast Banner */
  .toast-banner {
    position: absolute;
    top: calc(64px + env(safe-area-inset-top, 0px));
    left: 50%;
    transform: translate(-50%, -14px);
    max-width: calc(100% - 24px);
    padding: 8px 14px;
    border-radius: 10px;
    font-size: 12px;
    font-weight: 800;
    text-align: center;
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.25s ease, transform 0.25s ease;
    z-index: 45;
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.65);
  }

  .toast-banner.visible {
    opacity: 1;
    transform: translate(-50%, 0);
  }

  .toast-banner.unlock {
    background: linear-gradient(180deg, #422006 0%, #291506 100%);
    border: 2px solid #facc15;
    color: #fef08a;
  }

  .toast-banner.info {
    background: linear-gradient(180deg, #271b59 0%, #181138 100%);
    border: 1px solid #a78bfa;
    color: #ede9fe;
  }

  .buff-pill {
    display: none;
    font-family: monospace;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 9px;
    border-radius: 999px;
    letter-spacing: 0.04em;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.45);
  }

  .buff-pill.visible {
    display: inline-flex;
    align-items: center;
  }

  .buff-pill.multiball {
    background: rgba(22, 163, 74, 0.9);
    border: 1px solid #86efac;
    color: #f0fdf4;
  }

  .buff-pill.wide {
    background: rgba(14, 165, 233, 0.9);
    border: 1px solid #bae6fd;
    color: #f0f9ff;
  }

  .buff-pill.wide.warn {
    background: rgba(245, 158, 11, 0.92);
    border-color: #fde68a;
    color: #1c1917;
  }

  /* Phaser Playfield Mount */
  .stage-wrap {
    position: relative;
    flex: 1 1 auto;
    min-height: 0;
    min-width: 0;
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #110e24;
    overflow: hidden;
  }

  #phaser-mount {
    width: 100%;
    height: 100%;
    min-width: 0;
    min-height: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
    touch-action: none;
  }

  #phaser-mount canvas {
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    display: block;
    max-width: 100% !important;
    max-height: 100% !important;
    touch-action: none;
  }

  /* Full-stage Overlays (Start & Game Over) */
  .overlay {
    position: absolute;
    inset: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 18px;
    background: rgba(11, 8, 26, 0.82);
    backdrop-filter: blur(4px);
    opacity: 0;
    pointer-events: none;
    transition: opacity 0.22s ease;
    z-index: 20;
  }

  .overlay.open {
    opacity: 1;
    pointer-events: auto;
  }

  .panel-card {
    width: 100%;
    max-width: 390px;
    max-height: calc(100% - 12px);
    display: flex;
    flex-direction: column;
    background: linear-gradient(180deg, #211847 0%, #161131 100%);
    border: 2px solid #7c5ce6;
    border-radius: 14px;
    padding: 18px 16px;
    text-align: center;
    box-shadow: 0 18px 48px rgba(0, 0, 0, 0.65);
    overflow: hidden;
  }

  .menu-screen {
    display: none;
    flex-direction: column;
    min-height: 0;
    width: 100%;
  }

  .menu-screen.active {
    display: flex;
  }

  .badge-tag {
    display: inline-block;
    align-self: center;
    font-family: monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.1em;
    padding: 4px 10px;
    border-radius: 999px;
    background: rgba(139, 92, 246, 0.25);
    border: 1px solid rgba(196, 181, 253, 0.45);
    color: #ddd6fe;
    margin-bottom: 8px;
  }

  .badge-tag.paused {
    background: rgba(250, 204, 21, 0.22);
    border-color: rgba(250, 204, 21, 0.65);
    color: #fef08a;
  }

  .panel-card h2 {
    margin: 0 0 10px;
    font-size: 22px;
    line-height: 1.2;
    color: #fff;
  }

  .panel-card p {
    margin: 0 0 10px;
    font-size: 13px;
    line-height: 1.4;
    color: #c4b5fd;
  }

  /* Active Hero Pill on Home Screen */
  .active-hero-pill {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 7px 10px;
    margin-bottom: 12px;
    border-radius: 11px;
    border: 1px solid rgba(196, 181, 253, 0.35);
    background: rgba(12, 9, 28, 0.72);
    color: #fff;
    cursor: pointer;
    text-align: left;
    transition: border-color 0.16s ease, background 0.16s ease;
  }

  .active-hero-pill:hover {
    border-color: #facc15;
    background: rgba(139, 92, 246, 0.2);
  }

  .hero-pill-avatar {
    width: 40px;
    height: 40px;
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.2);
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    flex-shrink: 0;
    object-fit: cover;
  }

  .hero-pill-info {
    display: flex;
    flex-direction: column;
    min-width: 0;
    flex: 1;
  }

  .hero-pill-name {
    font-size: 14px;
    font-weight: 800;
    color: #fff;
    line-height: 1.2;
  }

  .hero-pill-perk {
    font-size: 11px;
    font-weight: 700;
    color: #fde047;
    margin-top: 2px;
  }

  .hero-pill-chevron {
    font-size: 20px;
    color: #a78bfa;
    line-height: 1;
    padding-right: 2px;
  }

  .btn-play {
    margin-bottom: 10px;
  }

  .btn-restart-pause {
    display: none;
    width: 100%;
    padding: 9px 14px;
    margin-top: -3px;
    margin-bottom: 10px;
    font-size: 13px;
  }

  .btn-restart-pause.visible {
    display: block;
  }

  /* Clean Main Menu Sections */
  .menu-nav {
    display: flex;
    flex-direction: column;
    gap: 7px;
    margin-bottom: 10px;
  }

  .menu-nav-btn {
    display: flex;
    align-items: center;
    gap: 10px;
    width: 100%;
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid rgba(139, 109, 240, 0.36);
    background: rgba(15, 11, 36, 0.78);
    color: #ede9fe;
    font-family: inherit;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    text-align: left;
    transition: border-color 0.15s ease, background 0.15s ease, transform 0.1s ease;
  }

  .menu-nav-btn:hover {
    border-color: #c4b5fd;
    background: rgba(139, 92, 246, 0.24);
    transform: translateY(-1px);
  }

  .menu-nav-btn.exit {
    border-color: rgba(148, 163, 184, 0.24);
    background: rgba(12, 9, 28, 0.45);
    color: #94a3b8;
  }

  .menu-nav-btn.exit:hover {
    border-color: rgba(248, 113, 113, 0.45);
    color: #fca5a5;
    background: rgba(244, 63, 94, 0.12);
  }

  .nav-icon {
    width: 20px;
    text-align: center;
    font-size: 15px;
    flex-shrink: 0;
  }

  .nav-label {
    flex: 1;
  }

  .nav-meta {
    font-family: monospace;
    font-size: 11px;
    font-weight: 800;
    color: #a796e6;
    padding: 2px 7px;
    border-radius: 999px;
    background: rgba(139, 92, 246, 0.18);
  }

  .nav-meta:empty {
    display: none;
  }

  .nav-meta.has-new {
    background: rgba(250, 204, 21, 0.25);
    color: #fef08a;
    border: 1px solid #facc15;
  }

  /* Auth Bar & Login Button */
  .auth-bar {
    margin-top: 2px;
  }

  .auth-status {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 7px 10px;
    border-radius: 9px;
    font-size: 11px;
    text-align: left;
  }

  .auth-status.guest {
    background: rgba(245, 158, 11, 0.12);
    border: 1px solid rgba(251, 191, 36, 0.4);
    color: #fde68a;
  }

  .auth-status.authed {
    justify-content: center;
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.42);
    color: #a7f3d0;
    font-weight: 700;
  }

  .btn-login {
    flex-shrink: 0;
    padding: 5px 12px;
    border-radius: 7px;
    border: 1px solid #fde047;
    background: linear-gradient(180deg, #f59e0b 0%, #d97706 100%);
    color: #1c1005;
    font-family: monospace;
    font-size: 11px;
    font-weight: 900;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    cursor: pointer;
    transition: filter 0.12s ease, transform 0.1s ease;
  }

  .btn-login:hover {
    filter: brightness(1.1);
    transform: translateY(-1px);
  }

  /* Subscreen Header */
  .subscreen-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 10px;
  }

  .subscreen-header h3 {
    margin: 0;
    font-size: 17px;
    font-weight: 800;
    color: #fff;
  }

  .btn-back {
    padding: 5px 9px;
    border-radius: 7px;
    border: 1px solid rgba(196, 181, 253, 0.35);
    background: rgba(12, 9, 28, 0.72);
    color: #ddd6fe;
    font-family: monospace;
    font-size: 11px;
    font-weight: 700;
    cursor: pointer;
  }

  .btn-back:hover {
    border-color: #c4b5fd;
    color: #fff;
  }

  .sub-pill {
    font-family: monospace;
    font-size: 11px;
    font-weight: 800;
    padding: 3px 8px;
    border-radius: 999px;
    background: rgba(139, 92, 246, 0.25);
    border: 1px solid rgba(196, 181, 253, 0.35);
    color: #e9d5ff;
  }

  .sub-hint {
    font-size: 12px !important;
    margin: 0 0 8px !important;
    color: #b8a9ef !important;
  }

  /* Characters List (Unlocked + Secret Silhouettes) */
  .chars-list,
  .rating-list,
  .howto-scroll {
    touch-action: pan-y;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: thin;
    scrollbar-color: #5b45b8 rgba(12, 9, 28, 0.35);
  }

  .chars-list::-webkit-scrollbar,
  .rating-list::-webkit-scrollbar,
  .howto-scroll::-webkit-scrollbar {
    width: 6px;
  }

  .chars-list::-webkit-scrollbar-track,
  .rating-list::-webkit-scrollbar-track,
  .howto-scroll::-webkit-scrollbar-track {
    background: rgba(12, 9, 28, 0.35);
    border-radius: 999px;
  }

  .chars-list::-webkit-scrollbar-thumb,
  .rating-list::-webkit-scrollbar-thumb,
  .howto-scroll::-webkit-scrollbar-thumb {
    background: #5b45b8;
    border-radius: 999px;
  }

  .chars-list {
    display: flex;
    flex-direction: column;
    gap: 7px;
    flex: 1 1 auto;
    min-height: 0;
    overflow-y: auto;
    max-height: 360px;
    padding-right: 2px;
    text-align: left;
  }

  .chars-footer {
    flex: 0 0 auto;
    margin-top: 10px;
    padding-top: 8px;
    border-top: 1px solid rgba(139, 109, 240, 0.24);
  }

  .chars-footer .btn-primary {
    width: 100%;
    padding: 11px 16px;
  }

  .char-row {
    display: flex;
    align-items: center;
    gap: 9px;
    width: 100%;
    padding: 7px 9px;
    border-radius: 10px;
    border: 2px solid rgba(139, 109, 240, 0.28);
    background: rgba(12, 9, 28, 0.78);
    color: #ede9fe;
    text-align: left;
  }

  .char-row.unlocked {
    cursor: pointer;
    transition: border-color 0.15s ease, background 0.15s ease;
  }

  .char-row.unlocked:hover {
    border-color: rgba(196, 181, 253, 0.75);
    background: rgba(139, 92, 246, 0.2);
  }

  .char-row.unlocked.active {
    border-color: #facc15;
    background: rgba(139, 92, 246, 0.3);
    box-shadow: 0 0 12px rgba(250, 204, 21, 0.28);
  }

  .char-row.locked {
    border-style: dashed;
    border-color: rgba(148, 163, 184, 0.28);
    background: rgba(10, 8, 22, 0.72);
    opacity: 0.88;
  }

  .char-avatar {
    width: 46px;
    height: 46px;
    border-radius: 8px;
    border: 1px solid rgba(255, 255, 255, 0.2);
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    flex-shrink: 0;
    object-fit: cover;
  }

  .char-silhouette {
    width: 46px;
    height: 46px;
    border-radius: 8px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 50% 42%, #2b234e 0%, #0e0a20 75%);
    border: 1px solid rgba(148, 163, 184, 0.32);
  }

  .sil-q {
    font-family: monospace;
    font-size: 24px;
    font-weight: 900;
    color: #64748b;
    text-shadow: 0 2px 6px rgba(0, 0, 0, 0.8);
  }

  .char-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
    flex: 1;
    min-width: 0;
  }

  .char-top-line {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    flex-wrap: wrap;
  }

  .char-name {
    font-size: 13px;
    font-weight: 800;
    color: #fff;
  }

  .char-row.locked .char-name {
    color: #94a3b8;
  }

  .char-perk-pill {
    font-family: monospace;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 999px;
    background: rgba(250, 204, 21, 0.16);
    border: 1px solid rgba(250, 204, 21, 0.45);
    color: #fef08a;
  }

  .char-lock-pill {
    font-family: monospace;
    font-size: 10px;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.16);
    color: #cbd5e1;
  }

  .char-desc {
    font-size: 11px;
    line-height: 1.3;
    color: #c4b5fd;
  }

  .char-row.locked .char-desc {
    color: #94a3b8;
  }

  .char-radio {
    position: relative;
    width: 20px;
    height: 20px;
    border-radius: 50%;
    border: 2px solid rgba(196, 181, 253, 0.52);
    background: rgba(15, 11, 36, 0.85);
    flex-shrink: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    transition: border-color 0.16s ease, box-shadow 0.16s ease, background 0.16s ease;
  }

  .char-row.unlocked:hover .char-radio {
    border-color: #ddd6fe;
  }

  .char-radio::after {
    content: '';
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: #facc15;
    transform: scale(0);
    transition: transform 0.16s cubic-bezier(0.22, 1, 0.36, 1);
  }

  .char-radio.checked,
  .char-row.active .char-radio {
    border-color: #facc15;
    background: rgba(250, 204, 21, 0.14);
    box-shadow: 0 0 10px rgba(250, 204, 21, 0.45);
  }

  .char-radio.checked::after,
  .char-row.active .char-radio::after {
    transform: scale(1);
  }

  .char-progress-track {
    margin-top: 3px;
    width: 100%;
    height: 5px;
    border-radius: 999px;
    background: rgba(148, 163, 184, 0.2);
    overflow: hidden;
  }

  .char-progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #8b5cf6, #facc15);
  }

  .char-progress-txt {
    font-family: monospace;
    font-size: 10px;
    color: #94a3b8;
    margin-top: 1px;
  }

  /* Rating Section */
  .rating-list {
    display: flex;
    flex-direction: column;
    gap: 6px;
    overflow-y: auto;
    max-height: 310px;
    text-align: left;
  }

  .rating-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 7px 10px;
    border-radius: 9px;
    background: rgba(12, 9, 28, 0.72);
    border: 1px solid rgba(139, 109, 240, 0.24);
  }

  .rating-row.me {
    border-color: #facc15;
    background: rgba(139, 92, 246, 0.28);
  }

  .r-rank {
    width: 26px;
    text-align: center;
    font-family: monospace;
    font-size: 13px;
    font-weight: 800;
    color: #c4b5fd;
    flex-shrink: 0;
  }

  .r-player {
    display: flex;
    flex-direction: column;
    flex: 1;
    min-width: 0;
  }

  .r-name {
    font-size: 13px;
    font-weight: 800;
    color: #fff;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }

  .r-meta {
    font-size: 10px;
    color: #a796e6;
  }

  .r-score {
    font-family: monospace;
    font-size: 15px;
    font-weight: 900;
    color: #fef08a;
  }

  /* How-to-Play Section */
  .howto-scroll {
    display: flex;
    flex-direction: column;
    gap: 10px;
    overflow-y: auto;
    max-height: 410px;
    text-align: left;
  }

  .howto-block {
    padding: 9px 10px;
    border-radius: 10px;
    background: rgba(12, 9, 28, 0.6);
    border: 1px solid rgba(139, 109, 240, 0.22);
  }

  .howto-title {
    font-family: monospace;
    font-size: 11px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #fde047;
    margin-bottom: 6px;
  }

  .howto-text {
    margin: 0 !important;
    font-size: 12px !important;
    line-height: 1.45 !important;
    color: #ddd6fe !important;
  }

  .legend-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    text-align: left;
  }

  .legend-item {
    display: flex;
    align-items: center;
    gap: 7px;
    padding: 5px 7px;
    border-radius: 7px;
    background: rgba(12, 9, 28, 0.65);
    border: 1px solid rgba(139, 109, 240, 0.22);
    font-size: 11px;
    color: #e9d5ff;
  }

  .swatch {
    width: 13px;
    height: 13px;
    border-radius: 3px;
    flex-shrink: 0;
    border: 1px solid #131122;
  }

  .swatch.c1 { background: #38bdf8; }
  .swatch.c2 { background: #f59e0b; }
  .swatch.c3 { background: #f43f5e; }
  .swatch.c4 { background: #8b5cf6; border-color: #fde047; }
  .swatch.c5 { background: #16a34a; border-color: #86efac; }
  .swatch.c6 { background: #0ea5e9; border-color: #bae6fd; }

  .d20-rules {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 5px;
    font-size: 11px;
    color: #ddd6fe;
  }

  .d20-rules li {
    display: flex;
    align-items: center;
    gap: 7px;
  }

  .d20-rules span {
    display: inline-block;
    min-width: 30px;
    text-align: center;
    font-family: monospace;
    font-size: 10px;
    font-weight: 900;
    padding: 2px 4px;
    border-radius: 5px;
  }

  .tag-cf { background: rgba(244, 63, 94, 0.28); color: #fda4af; }
  .tag-fl { background: rgba(148, 163, 184, 0.25); color: #cbd5e1; }
  .tag-ok { background: rgba(16, 185, 129, 0.25); color: #6ee7b7; }
  .tag-cr { background: rgba(250, 204, 21, 0.28); color: #fef08a; }

  .stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
    margin: 10px 0 12px;
  }

  .stat-box {
    background: rgba(12, 9, 28, 0.65);
    border: 1px solid rgba(139, 109, 240, 0.28);
    border-radius: 10px;
    padding: 8px 6px;
  }

  .stat-box .s-lbl {
    font-family: monospace;
    font-size: 10px;
    color: #a796e6;
    text-transform: uppercase;
  }

  .stat-box .s-val {
    font-family: monospace;
    font-size: 18px;
    font-weight: 800;
    color: #fff;
    margin-top: 2px;
  }

  /* Game Over Newly Unlocked Character Card */
  .go-unlock-box {
    display: none;
    margin-bottom: 10px;
  }

  .unlock-reward-card {
    display: flex;
    align-items: center;
    gap: 9px;
    padding: 8px 10px;
    border-radius: 10px;
    background: linear-gradient(180deg, rgba(250, 204, 21, 0.18) 0%, rgba(139, 92, 246, 0.2) 100%);
    border: 2px solid #facc15;
    text-align: left;
  }

  .unlock-avatar {
    width: 44px;
    height: 44px;
    border-radius: 8px;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    flex-shrink: 0;
  }

  .unlock-meta {
    flex: 1;
    min-width: 0;
  }

  .unlock-kicker {
    font-family: monospace;
    font-size: 10px;
    font-weight: 900;
    color: #fde047;
  }

  .unlock-name {
    font-size: 12px;
    font-weight: 800;
    color: #fff;
  }

  .unlock-desc {
    font-size: 10px;
    color: #e9d5ff;
  }

  .btn-equip {
    flex-shrink: 0;
    padding: 6px 10px;
    border-radius: 7px;
    border: 1px solid #fef08a;
    background: #facc15;
    color: #1c1005;
    font-family: monospace;
    font-size: 11px;
    font-weight: 900;
    cursor: pointer;
  }

  .auth-banner {
    margin: 0 0 10px;
    padding: 8px 10px;
    border-radius: 10px;
    font-size: 11px;
    line-height: 1.35;
    text-align: left;
  }

  .auth-banner.with-btn {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }

  .auth-banner.guest {
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(251, 191, 36, 0.45);
    color: #fde68a;
  }

  .auth-banner.authed {
    background: rgba(16, 185, 129, 0.14);
    border: 1px solid rgba(52, 211, 153, 0.45);
    color: #a7f3d0;
  }

  .go-actions {
    display: grid;
    grid-template-columns: 1.35fr 1fr;
    gap: 8px;
  }

  .btn-primary {
    width: 100%;
    padding: 12px 14px;
    border: 2px solid #c4b5fd;
    border-radius: 10px;
    background: linear-gradient(180deg, #8b5cf6 0%, #6d28d9 100%);
    color: #fff;
    font-family: monospace;
    font-size: 14px;
    font-weight: 800;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    cursor: pointer;
    box-shadow: 0 6px 18px rgba(109, 40, 217, 0.45);
    transition: transform 0.12s ease, filter 0.12s ease;
  }

  .btn-primary:hover:not(:disabled) {
    filter: brightness(1.1);
    transform: translateY(-1px);
  }

  .btn-primary:active:not(:disabled) {
    transform: translateY(1px);
  }

  .btn-primary:disabled {
    opacity: 0.65;
    cursor: default;
  }

  .btn-secondary {
    width: 100%;
    padding: 12px 12px;
    border: 1px solid rgba(196, 181, 253, 0.4);
    border-radius: 10px;
    background: rgba(15, 11, 36, 0.85);
    color: #e9d5ff;
    font-family: monospace;
    font-size: 13px;
    font-weight: 800;
    text-transform: uppercase;
    cursor: pointer;
    transition: border-color 0.12s ease, background 0.12s ease;
  }

  .btn-secondary:hover {
    border-color: #c4b5fd;
    background: rgba(139, 92, 246, 0.25);
  }

  /* =========================================================
     D20 SKILL-CHECK POPUP + UNIQUE SERGEY EMOTION ANIMATIONS
     ========================================================= */
  .d20-card {
    width: 100%;
    max-width: 430px;
    background: linear-gradient(180deg, #211847 0%, #14102b 100%);
    border: 2px solid #8b5cf6;
    border-radius: 14px;
    padding: 14px;
    box-shadow: 0 20px 56px rgba(0, 0, 0, 0.78);
    transition: border-color 0.25s ease, box-shadow 0.25s ease;
  }

  .d20-card[data-outcome="crit-fail"] {
    border-color: #f43f5e;
    box-shadow: 0 0 36px rgba(244, 63, 94, 0.55);
  }

  .d20-card[data-outcome="fail"] {
    border-color: #94a3b8;
    box-shadow: 0 16px 40px rgba(15, 23, 42, 0.7);
  }

  .d20-card[data-outcome="success"] {
    border-color: #34d399;
    box-shadow: 0 0 34px rgba(52, 211, 153, 0.48);
  }

  .d20-card[data-outcome="crit-success"] {
    border-color: #facc15;
    box-shadow: 0 0 42px rgba(250, 204, 21, 0.65);
  }

  .d20-layout {
    display: grid;
    grid-template-columns: 136px 1fr;
    gap: 14px;
    align-items: center;
  }

  @media (max-width: 390px) {
    .d20-layout {
      grid-template-columns: 112px 1fr;
      gap: 10px;
    }
  }

  .d20-left {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }

  .portrait-wrap {
    position: relative;
    width: 128px;
    height: 128px;
    border-radius: 10px;
    overflow: hidden;
    background: #131122;
    border: 3px solid #8466e0;
    box-shadow: 0 8px 20px rgba(0, 0, 0, 0.55);
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
  }

  @media (max-width: 390px) {
    .portrait-wrap {
      width: 108px;
      height: 108px;
    }
  }

  .portrait-wrap[data-outcome="crit-fail"] {
    border-color: #ee4862;
    box-shadow: 0 0 18px rgba(238, 72, 98, 0.6);
  }

  .portrait-wrap[data-outcome="fail"] {
    border-color: #848cac;
  }

  .portrait-wrap[data-outcome="success"] {
    border-color: #44e0ac;
    box-shadow: 0 0 18px rgba(68, 224, 172, 0.45);
  }

  .portrait-wrap[data-outcome="crit-success"] {
    border-color: #ffd44a;
    box-shadow: 0 0 22px rgba(255, 212, 74, 0.65);
  }

  /* Stacked pixel-art portrait layers */
  .p-char-group,
  .p-layer {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }

  .p-layer {
    display: block;
    image-rendering: pixelated;
    image-rendering: crisp-edges;
    object-fit: cover;
  }

  .p-bg { z-index: 1; }
  .p-char-group { z-index: 2; }
  .p-base { z-index: 1; }
  .p-face { z-index: 2; }
  .p-fx1 { z-index: 4; }
  .p-fx2 { z-index: 5; }

  /* === 1. WAIT: calm breathing + bobbing '?' === */
  .portrait-wrap[data-outcome="wait"] .p-bg {
    animation: bg-breathe 3s ease-in-out infinite;
  }
  .portrait-wrap[data-outcome="wait"] .p-char-group {
    animation: char-idle 2.4s ease-in-out infinite;
  }
  .portrait-wrap[data-outcome="wait"] .p-fx1 {
    animation: fx-float-q 1.6s ease-in-out infinite;
  }

  /* === 2. CRIT FAIL (1): pulsing alarm rays + shaking Sergey + trembling eyes + blinking shock + sliding sweat drop === */
  .portrait-wrap[data-outcome="crit-fail"] .p-bg {
    animation: bg-alarm-spin 4.5s linear infinite;
  }
  .portrait-wrap[data-outcome="crit-fail"] .p-char-group {
    animation: char-crit-fail 0.55s cubic-bezier(0.36, 0.07, 0.19, 0.97) both,
               char-shiver 0.24s linear 0.55s infinite;
  }
  .portrait-wrap[data-outcome="crit-fail"] .p-face {
    animation: face-shock-pop 0.35s ease-out both,
               face-tremble 0.14s steps(2) 0.35s infinite;
  }
  .portrait-wrap[data-outcome="crit-fail"] .p-fx1 {
    animation: fx-shock-flash 0.38s steps(2) infinite;
  }
  .portrait-wrap[data-outcome="crit-fail"] .p-fx2 {
    animation: fx-sweat-drop 1.25s ease-in infinite;
  }

  /* === 3. POKER FACE (< DC): cool desat bg + slump + eyelid blink + drifting '...' === */
  .portrait-wrap[data-outcome="fail"] .p-bg {
    animation: bg-poker-dim 1.2s ease-out forwards;
  }
  .portrait-wrap[data-outcome="fail"] .p-char-group {
    animation: char-poker-slump 0.7s ease-out forwards;
  }
  .portrait-wrap[data-outcome="fail"] .p-face {
    animation: face-poker-blink 2.8s steps(1) infinite;
  }
  .portrait-wrap[data-outcome="fail"] .p-fx1 {
    animation: fx-dots-drift 1.8s ease-in-out infinite;
  }

  /* === 4. SUCCESS (>= DC): emerald glow + happy hop + smiling pop + alternating sparkles === */
  .portrait-wrap[data-outcome="success"] .p-bg {
    animation: bg-success-pulse 1.8s ease-in-out infinite;
  }
  .portrait-wrap[data-outcome="success"] .p-char-group {
    animation: char-success-hop 0.75s cubic-bezier(0.22, 1, 0.36, 1) both,
               char-happy-bob 1.5s ease-in-out 0.75s infinite;
  }
  .portrait-wrap[data-outcome="success"] .p-face {
    animation: face-smile-pop 0.35s ease-out both;
  }
  .portrait-wrap[data-outcome="success"] .p-fx1 {
    animation: fx-twinkle 0.9s ease-in-out infinite;
  }
  .portrait-wrap[data-outcome="success"] .p-fx2 {
    animation: fx-twinkle 0.9s ease-in-out 0.45s infinite;
  }

  /* === 5. CRIT SUCCESS (20): spinning golden starburst + ecstatic bounce + beaming face + sparkling gold stars === */
  .portrait-wrap[data-outcome="crit-success"] .p-bg {
    animation: bg-gold-spin 5.5s linear infinite;
  }
  .portrait-wrap[data-outcome="crit-success"] .p-char-group {
    animation: char-crit-bounce 0.85s ease-out both,
               char-crit-party 0.9s ease-in-out 0.85s infinite;
  }
  .portrait-wrap[data-outcome="crit-success"] .p-face {
    animation: face-crit-glow 0.7s ease-in-out infinite alternate;
  }
  .portrait-wrap[data-outcome="crit-success"] .p-fx1 {
    animation: fx-star-rise 1.05s ease-in-out infinite;
  }
  .portrait-wrap[data-outcome="crit-success"] .p-fx2 {
    animation: fx-star-rise 1.05s ease-in-out 0.52s infinite;
  }

  /* Keyframes for layered portrait animations */
  @keyframes bg-breathe {
    0%, 100% { transform: scale(1.04); filter: brightness(1); }
    50% { transform: scale(1.1); filter: brightness(1.12); }
  }
  @keyframes char-idle {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-2px); }
  }
  @keyframes fx-float-q {
    0%, 100% { transform: translateY(0); opacity: 0.75; }
    50% { transform: translateY(-4px); opacity: 1; }
  }

  @keyframes bg-alarm-spin {
    0% { transform: scale(1.48) rotate(0deg); filter: brightness(0.95); }
    50% { transform: scale(1.56) rotate(180deg); filter: brightness(1.28); }
    100% { transform: scale(1.48) rotate(360deg); filter: brightness(0.95); }
  }
  @keyframes char-crit-fail {
    0% { transform: translate(0, 0) scale(1); }
    18% { transform: translate(-7px, -2px) rotate(-5deg) scale(1.05); }
    36% { transform: translate(7px, 2px) rotate(5deg) scale(1.05); }
    55% { transform: translate(-5px, 2px) rotate(-3deg); }
    75% { transform: translate(4px, 1px) rotate(2deg); }
    100% { transform: translate(0, 2px) rotate(0) scale(0.98); }
  }
  @keyframes char-shiver {
    0%, 100% { transform: translate(-1px, 2px); }
    50% { transform: translate(1px, 2px); }
  }
  @keyframes face-shock-pop {
    0% { transform: scale(0.8); opacity: 0; }
    60% { transform: scale(1.08); opacity: 1; }
    100% { transform: scale(1); opacity: 1; }
  }
  @keyframes face-tremble {
    0% { transform: translate(0, 0); }
    50% { transform: translate(1px, -1px); }
    100% { transform: translate(-1px, 0); }
  }
  @keyframes fx-shock-flash {
    0% { opacity: 1; transform: scale(1.05); }
    50% { opacity: 0.2; transform: scale(0.96); }
    100% { opacity: 1; transform: scale(1.05); }
  }
  @keyframes fx-sweat-drop {
    0% { transform: translateY(-4px); opacity: 0; }
    18% { transform: translateY(0px); opacity: 1; }
    80% { transform: translateY(14px); opacity: 1; }
    100% { transform: translateY(18px); opacity: 0; }
  }

  @keyframes bg-poker-dim {
    0% { filter: saturate(1); }
    100% { filter: saturate(0.45) brightness(0.88); }
  }
  @keyframes char-poker-slump {
    0% { transform: translateY(-2px) scale(1.02); filter: saturate(1); }
    100% { transform: translateY(2px) scale(0.97); filter: saturate(0.75); }
  }
  @keyframes face-poker-blink {
    0%, 86%, 100% { opacity: 1; transform: translateY(0); }
    90%, 95% { opacity: 0.7; transform: translateY(1px); }
  }
  @keyframes fx-dots-drift {
    0%, 100% { transform: translateX(0); opacity: 0.45; }
    50% { transform: translateX(3px); opacity: 1; }
  }

  @keyframes bg-success-pulse {
    0%, 100% { transform: scale(1.02); filter: brightness(1); }
    50% { transform: scale(1.1); filter: brightness(1.22); }
  }
  @keyframes char-success-hop {
    0% { transform: translateY(0) scale(1); }
    35% { transform: translateY(-9px) scale(1.06); }
    68% { transform: translateY(2px) scale(0.98); }
    100% { transform: translateY(-2px) scale(1.02); }
  }
  @keyframes char-happy-bob {
    0%, 100% { transform: translateY(-2px) scale(1.02); }
    50% { transform: translateY(-5px) scale(1.03); }
  }
  @keyframes face-smile-pop {
    0% { transform: scale(0.88); opacity: 0; }
    100% { transform: scale(1); opacity: 1; }
  }
  @keyframes fx-twinkle {
    0%, 100% { opacity: 0.25; transform: scale(0.9) translateY(1px); }
    50% { opacity: 1; transform: scale(1.08) translateY(-3px); }
  }

  @keyframes bg-gold-spin {
    0% { transform: scale(1.52) rotate(0deg); filter: brightness(1.08); }
    50% { transform: scale(1.6) rotate(180deg); filter: brightness(1.32); }
    100% { transform: scale(1.52) rotate(360deg); filter: brightness(1.08); }
  }
  @keyframes char-crit-bounce {
    0% { transform: scale(0.92) rotate(-4deg); }
    30% { transform: translateY(-10px) scale(1.1) rotate(4deg); }
    60% { transform: translateY(1px) scale(1.02) rotate(-2deg); }
    100% { transform: translateY(-3px) scale(1.04) rotate(0); }
  }
  @keyframes char-crit-party {
    0%, 100% { transform: translateY(-3px) rotate(-2deg) scale(1.04); }
    50% { transform: translateY(-7px) rotate(2deg) scale(1.06); }
  }
  @keyframes face-crit-glow {
    0% { filter: brightness(1); }
    100% { filter: brightness(1.25) drop-shadow(0 0 4px rgba(255, 224, 92, 0.8)); }
  }
  @keyframes fx-star-rise {
    0% { opacity: 0.2; transform: translateY(3px) scale(0.9); }
    50% { opacity: 1; transform: translateY(-4px) scale(1.1); }
    100% { opacity: 0.2; transform: translateY(3px) scale(0.9); }
  }

  /* =========================================================================
   * UNIQUE BALL-PIT ANIMATIONS FOR "БОСС МОЛОКОСОС" (data-theme="ballpit")
   * ========================================================================= */
  .portrait-wrap[data-theme="ballpit"] {
    border-color: #f472b6;
    box-shadow: 0 8px 22px rgba(244, 114, 182, 0.35);
  }

  /* 1. WAIT: cozy dry ball-pit sway + bobbing foreground balls */
  .portrait-wrap[data-theme="ballpit"][data-outcome="wait"] .p-bg {
    animation: docha-bg-float 3.2s ease-in-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="wait"] .p-char-group {
    animation: docha-pit-sway 2.6s ease-in-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="wait"] .p-fx1 {
    animation: docha-balls-bob 1.9s ease-in-out infinite;
  }

  /* 2. CRIT FAIL (1): ball-pit quake + flying exploded balls + boss tantrum shake */
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-fail"] .p-bg {
    animation: docha-bg-quake 0.36s steps(2) infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-fail"] .p-char-group {
    animation: docha-tantrum 0.52s cubic-bezier(0.36, 0.07, 0.19, 0.97) both,
               char-shiver 0.2s linear 0.52s infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-fail"] .p-fx1 {
    animation: docha-balls-explode 0.65s ease-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-fail"] .p-fx2 {
    animation: docha-anger-pulse 0.55s ease-in-out infinite;
  }

  /* 3. POKER (< DC): dramatic slow Boss-Baby zoom-in stare in quiet ball pit */
  .portrait-wrap[data-theme="ballpit"][data-outcome="fail"] .p-bg {
    animation: bg-poker-dim 1s ease-out forwards;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="fail"] .p-char-group {
    animation: docha-boss-stare 1.6s ease-out forwards;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="fail"] .p-fx1 {
    animation: docha-poker-drift 2.1s ease-in-out infinite;
  }

  /* 4. SUCCESS (>= DC): cheerful ball-pit bounce + tossed balls fountain */
  .portrait-wrap[data-theme="ballpit"][data-outcome="success"] .p-bg {
    animation: docha-bg-float 2s ease-in-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="success"] .p-char-group {
    animation: docha-happy-jump 0.72s cubic-bezier(0.22, 1, 0.36, 1) both,
               docha-pit-sway 1.6s ease-in-out 0.72s infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="success"] .p-fx1 {
    animation: docha-balls-toss 1.15s ease-in-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="success"] .p-fx2 {
    animation: fx-twinkle 0.85s ease-in-out infinite;
  }

  /* 5. CRIT SUCCESS (20): royal ball-pit glow + confetti balls + descending Golden Boss Crown! */
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-success"] .p-bg {
    animation: docha-bg-royal 2.2s ease-in-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-success"] .p-char-group {
    animation: docha-boss-triumph 0.85s cubic-bezier(0.22, 1, 0.36, 1) both,
               docha-pit-sway 1.3s ease-in-out 0.85s infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-success"] .p-fx1 {
    animation: docha-confetti-pop 1.1s ease-in-out infinite;
  }
  .portrait-wrap[data-theme="ballpit"][data-outcome="crit-success"] .p-fx2 {
    animation: docha-crown-descend 0.65s cubic-bezier(0.22, 1, 0.36, 1) both,
               docha-crown-hover 1.5s ease-in-out 0.65s infinite;
  }

  @keyframes docha-bg-float {
    0%, 100% { transform: scale(1.03) translateY(0); filter: brightness(1); }
    50% { transform: scale(1.07) translateY(-1px); filter: brightness(1.1); }
  }
  @keyframes docha-pit-sway {
    0%, 100% { transform: translateY(0) rotate(-1.5deg); }
    50% { transform: translateY(-3px) rotate(1.5deg); }
  }
  @keyframes docha-balls-bob {
    0%, 100% { transform: translateY(1px) scale(1); }
    50% { transform: translateY(-3px) scale(1.03); }
  }
  @keyframes docha-bg-quake {
    0% { transform: scale(1.08) translate(-2px, 1px); filter: brightness(0.95) saturate(1.2); }
    50% { transform: scale(1.12) translate(2px, -1px); filter: brightness(1.22) saturate(1.4); }
    100% { transform: scale(1.08) translate(-2px, 1px); filter: brightness(0.95) saturate(1.2); }
  }
  @keyframes docha-tantrum {
    0% { transform: scale(1) rotate(0); }
    20% { transform: translate(-6px, -3px) rotate(-6deg) scale(1.08); }
    42% { transform: translate(6px, 2px) rotate(6deg) scale(1.08); }
    64% { transform: translate(-4px, 2px) rotate(-4deg) scale(1.03); }
    100% { transform: translate(0, 1px) rotate(0) scale(1.02); }
  }
  @keyframes docha-balls-explode {
    0% { transform: scale(0.96) translateY(2px); opacity: 0.9; }
    50% { transform: scale(1.1) translateY(-4px); opacity: 1; }
    100% { transform: scale(0.96) translateY(2px); opacity: 0.85; }
  }
  @keyframes docha-anger-pulse {
    0%, 100% { transform: scale(0.95) translateY(0); opacity: 0.9; }
    50% { transform: scale(1.12) translateY(2px); opacity: 1; }
  }
  @keyframes docha-boss-stare {
    0% { transform: scale(1) translateY(0); }
    100% { transform: scale(1.14) translateY(3px); filter: contrast(1.06) saturate(0.85); }
  }
  @keyframes docha-poker-drift {
    0%, 100% { transform: translate(0, 0); opacity: 0.7; }
    50% { transform: translate(3px, -2px); opacity: 1; }
  }
  @keyframes docha-happy-jump {
    0% { transform: translateY(0) scale(1); }
    35% { transform: translateY(-9px) scale(1.08) rotate(-3deg); }
    68% { transform: translateY(2px) scale(0.97) rotate(2deg); }
    100% { transform: translateY(-2px) scale(1.03) rotate(0); }
  }
  @keyframes docha-balls-toss {
    0%, 100% { transform: translateY(4px) scale(0.98); opacity: 0.85; }
    45% { transform: translateY(-7px) scale(1.06); opacity: 1; }
  }
  @keyframes docha-bg-royal {
    0%, 100% { transform: scale(1.06); filter: brightness(1.05) saturate(1.15); }
    50% { transform: scale(1.14); filter: brightness(1.3) saturate(1.35); }
  }
  @keyframes docha-boss-triumph {
    0% { transform: scale(0.92) translateY(4px); }
    38% { transform: scale(1.1) translateY(-8px) rotate(3deg); }
    70% { transform: scale(1.03) translateY(0) rotate(-2deg); }
    100% { transform: scale(1.05) translateY(-2px) rotate(0); }
  }
  @keyframes docha-confetti-pop {
    0%, 100% { transform: translateY(3px) scale(0.96); opacity: 0.78; }
    50% { transform: translateY(-6px) scale(1.08); opacity: 1; }
  }
  @keyframes docha-crown-descend {
    0% { transform: translateY(-22px) scale(0.85) rotate(-8deg); opacity: 0; }
    65% { transform: translateY(2px) scale(1.08) rotate(3deg); opacity: 1; }
    100% { transform: translateY(0) scale(1) rotate(0); opacity: 1; }
  }
  @keyframes docha-crown-hover {
    0%, 100% { transform: translateY(0) scale(1); filter: drop-shadow(0 0 4px rgba(250, 204, 21, 0.7)); }
    50% { transform: translateY(-4px) scale(1.05); filter: drop-shadow(0 0 8px rgba(254, 240, 138, 0.95)); }
  }

  .emotion-badge {
    font-family: monospace;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 0.06em;
    padding: 3px 8px;
    border-radius: 6px;
    background: rgba(139, 92, 246, 0.28);
    color: #ede9fe;
    text-align: center;
    width: 100%;
  }

  .d20-card[data-outcome="crit-fail"] .emotion-badge {
    background: rgba(244, 63, 94, 0.28);
    color: #fda4af;
  }

  .d20-card[data-outcome="fail"] .emotion-badge {
    background: rgba(148, 163, 184, 0.24);
    color: #cbd5e1;
  }

  .d20-card[data-outcome="success"] .emotion-badge {
    background: rgba(16, 185, 129, 0.25);
    color: #6ee7b7;
  }

  .d20-card[data-outcome="crit-success"] .emotion-badge {
    background: rgba(250, 204, 21, 0.28);
    color: #fef08a;
  }

  .d20-right {
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 8px;
  }

  .dc-row {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    width: 100%;
    padding: 5px 10px;
    border-radius: 8px;
    background: rgba(12, 9, 28, 0.68);
    border: 1px solid rgba(196, 181, 253, 0.3);
    font-family: monospace;
    font-size: 12px;
    color: #c4b5fd;
  }

  .dc-row strong {
    font-size: 17px;
    color: #fde047;
  }

  /* Geometric Hexagon/Icosahedron D20 Die Visual */
  .d20-die-box {
    width: 78px;
    height: 78px;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    clip-path: polygon(50% 2%, 95% 26%, 95% 74%, 50% 98%, 5% 74%, 5% 26%);
    background: linear-gradient(145deg, #a78bfa 0%, #6d28d9 52%, #3b177a 100%);
    box-shadow: inset 0 0 0 3px #f3e8ff;
    transition: transform 0.15s ease;
  }

  .d20-die-box::before {
    content: '';
    position: absolute;
    inset: 6px;
    clip-path: polygon(50% 6%, 92% 76%, 8% 76%);
    background: rgba(255, 255, 255, 0.14);
    pointer-events: none;
  }

  .d20-die-box:hover {
    transform: scale(1.06);
  }

  .d20-die-box.rolling {
    animation: d20-tumble 0.22s linear infinite;
  }

  .d20-die-box.landed {
    animation: d20-pop 0.32s cubic-bezier(0.22, 1, 0.36, 1);
  }

  .d20-card[data-outcome="crit-fail"] .d20-die-box {
    background: linear-gradient(145deg, #fb7185 0%, #be123c 60%, #4c0519 100%);
  }

  .d20-card[data-outcome="success"] .d20-die-box {
    background: linear-gradient(145deg, #6ee7b7 0%, #059669 60%, #064e3b 100%);
  }

  .d20-card[data-outcome="crit-success"] .d20-die-box {
    background: linear-gradient(145deg, #fef08a 0%, #eab308 55%, #854d0e 100%);
  }

  .d20-die-num {
    position: relative;
    z-index: 2;
    font-family: monospace;
    font-size: 24px;
    font-weight: 900;
    color: #fff;
    text-shadow: 0 2px 6px rgba(15, 10, 35, 0.85);
  }

  .d20-card[data-outcome="crit-success"] .d20-die-num {
    color: #1e1038;
    text-shadow: 0 1px 0 rgba(255, 255, 255, 0.7);
  }

  @keyframes d20-tumble {
    0% { transform: rotate(0deg) scale(1.06); }
    50% { transform: rotate(180deg) scale(0.95); }
    100% { transform: rotate(360deg) scale(1.06); }
  }

  @keyframes d20-pop {
    0% { transform: scale(1.32); }
    100% { transform: scale(1); }
  }

  .d20-result-title {
    font-size: 14px;
    font-weight: 800;
    color: #fff;
    line-height: 1.25;
  }

  .d20-result-desc {
    font-size: 12px;
    line-height: 1.35;
    color: #c4b5fd;
    min-height: 32px;
  }

  .d20-card .btn-primary {
    padding: 9px 12px;
    font-size: 13px;
  }
`;
