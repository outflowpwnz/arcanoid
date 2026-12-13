import {
  ARENA,
  BONUSES,
  GAME_HEIGHT,
  GAME_WIDTH,
  LIVES,
  SCORE,
  evaluateLevelRamp,
  getLevelDifficulty,
  setArenaHeight,
} from '../config.js';
import { CHARACTER_SKINS, getSkinById, recordUnlockProgressScore } from '../skins.js';
import { LevelGenerator } from '../LevelGenerator.js';
import { PlayerEntity } from '../entities/PlayerEntity.js';
import { D20Ball } from '../entities/D20Ball.js';
import { BrickGrid } from '../entities/BrickGrid.js';

export class ArkanoidScene extends Phaser.Scene {
  constructor() {
    super({ key: 'ArkanoidScene' });
    this.phase = 'ready'; // ready | serving | playing | d20-event | hurt-recover | level-clear | gameover
    this.score = 0;
    this.level = 1;
    this.lives = LIVES.start;
    this.comboCount = 0;
    this.difficulty = getLevelDifficulty(1);
    this.waveActiveSeconds = 0;
    this.waveTotalBricks = 1;
    this.waveRamp = 0;
    this.waveRampRelief = 0;
    this.currentBallSpeed = this.difficulty.startBallSpeed;
    this.currentPaddleWidthLogical = this.difficulty.startPaddleWidthLogical;
    this.lastReportedRampPct = -1;
    this.lastReportedWideSec = -1;
    this.pendingD20Brick = null;
    this.balls = [];
    this.pointerTargetX = null;
    this.pointerActive = false;
    this.pointerDownPos = null;
    this.activeTouchPointerId = null;
    this.usingPointerEventsForTouch = false;
    this.lastTouchGameX = null;
    this.touchDragTargetX = null;
    this.domInputCleanup = null;
    this.runStartedAt = 0;
    this.widgetPaused = false;
    this.userPaused = false;
    this.stats = this.createEmptyStats();
  }

  createEmptyStats() {
    return {
      bricksBroken: 0,
      d20Checks: 0,
      d20Successes: 0,
      d20Crits: 0,
      d20CritFails: 0,
      bonusesCollected: 0,
      maxCombo: 0,
    };
  }

  getAssetBase() {
    const base = this.registry.get('assetBase') || './assets/';
    return base.endsWith('/') ? base : `${base}/`;
  }

  preload() {
    const base = this.getAssetBase();
    for (const skin of CHARACTER_SKINS) {
      this.load.json(`${skin.textureKey}-meta`, `${base}${skin.metaPath}`);
      this.load.spritesheet(skin.textureKey, `${base}${skin.sheetPath}`, {
        frameWidth: 48,
        frameHeight: 64,
      });
    }
    this.load.json('d20-ball-meta', `${base}gameplay/d20-ball-sheet.json`);
    this.load.image('paddle-left', `${base}gameplay/paddle-left.png`);
    this.load.image('paddle-mid', `${base}gameplay/paddle-mid.png`);
    this.load.image('paddle-right', `${base}gameplay/paddle-right.png`);
    this.load.image('brick-multiball', `${base}gameplay/brick-multiball.png`);
    this.load.image('brick-wide-paddle', `${base}gameplay/brick-wide-paddle.png`);
    this.load.spritesheet('d20-ball', `${base}gameplay/d20-ball-sheet.png`, {
      frameWidth: 16,
      frameHeight: 16,
    });
  }

  create() {
    const activeSkin = getSkinById(this.registry.get('skinId'));
    this.activeSkin = activeSkin;
    this.skinMeta = this.cache.json.get(`${activeSkin.textureKey}-meta`);
    this.ballMeta = this.cache.json.get('d20-ball-meta');

    this.backdropGfx = null;
    this.drawBackdrop();

    this.brickGrid = new BrickGrid(this);
    this.player = new PlayerEntity(this, GAME_WIDTH / 2, ARENA.floorY, this.skinMeta, activeSkin.textureKey);
    this.player.setPerks(activeSkin.perks);
    this.attachStartingBalls();

    this.launchHint = this.add
      .text(GAME_WIDTH / 2, ARENA.floorY - 148, 'ТАП ИЛИ ПРОБЕЛ — БРОСИТЬ D20', {
        fontFamily: 'monospace',
        fontSize: '13px',
        fontStyle: 'bold',
        color: '#e9d5ff',
        backgroundColor: '#1b1538cc',
        padding: { x: 10, y: 5 },
      })
      .setOrigin(0.5)
      .setDepth(40)
      .setVisible(false);

    this.tweens.add({
      targets: this.launchHint,
      alpha: { from: 1, to: 0.45 },
      duration: 750,
      yoyo: true,
      repeat: -1,
    });

    this.setupInputs();
    this.prepareWave(1, true);
    this.phase = 'ready';
    this.attachStartingBalls();
    this.launchHint.setVisible(false);

    this.emitHud();
    this.game.events.emit('arkanoid-ready', this);
  }

  resizeArena(newHeight) {
    setArenaHeight(newHeight);
    if (this.scale && (this.scale.height !== ARENA.bottom || this.scale.width !== GAME_WIDTH)) {
      this.scale.setGameSize(GAME_WIDTH, ARENA.bottom);
      this.scale.refresh();
    }
    this.drawBackdrop();
    if (this.player) {
      this.player.setFloorY(ARENA.floorY);
    }
    if (this.launchHint) {
      this.launchHint.setY(ARENA.floorY - 148);
    }
    if ((this.phase === 'ready' || this.phase === 'serving') && this.player) {
      const rect = this.player.getPaddleRect();
      for (const b of this.balls) {
        if (b.attached) {
          b.attachToPaddle(rect);
        }
      }
    }
  }

  setSkin(skinId) {
    const skin = getSkinById(skinId);
    this.activeSkin = skin;
    this.registry.set('skinId', skin.id);
    if (this.player) {
      const meta = this.cache.json.get(`${skin.textureKey}-meta`);
      this.player.setSkin(skin.textureKey, meta, skin.perks);
      if (this.phase === 'ready' || this.phase === 'serving') {
        this.player.currentWidthLogical = this.player.targetWidthLogical;
        this.player.applyPaddleWidth(this.player.currentWidthLogical);
        this.attachStartingBalls();
      }
      if (this.isEffectivelyPaused() && this.player.sprite && this.player.sprite.anims) {
        this.player.sprite.anims.pause();
      }
      this.emitHud();
    }
  }

  get ball() {
    return this.balls[0] || null;
  }

  clearExtraBalls() {
    while (this.balls.length > 1) {
      const extra = this.balls.pop();
      extra.destroy();
    }
  }

  resetToSingleBall() {
    this.clearExtraBalls();
    if (this.balls.length === 0) {
      this.balls.push(new D20Ball(this, this.ballMeta));
    }
    this.balls[0].sprite.clearTint();
    this.balls[0].setSpeed(this.currentBallSpeed);
  }

  attachStartingBalls() {
    const count = 1 + (this.activeSkin && this.activeSkin.perks ? this.activeSkin.perks.extraStartBalls || 0 : 0);
    while (this.balls.length > count) {
      const extra = this.balls.pop();
      extra.destroy();
    }
    while (this.balls.length < count) {
      this.balls.push(new D20Ball(this, this.ballMeta));
    }
    const paddleRect = this.player.getPaddleRect();
    if (count === 1) {
      this.balls[0].sprite.clearTint();
      this.balls[0].setSpeed(this.currentBallSpeed);
      this.balls[0].attachToPaddle(paddleRect, 0);
    } else {
      const spread = 16;
      for (let i = 0; i < count; i++) {
        const b = this.balls[i];
        const offsetX = (i - (count - 1) / 2) * spread * 2;
        if (i === 0) {
          b.sprite.clearTint();
        } else {
          b.sprite.setTint(0xd8b4fe);
        }
        b.setSpeed(this.currentBallSpeed);
        b.attachToPaddle(paddleRect, offsetX);
      }
    }
  }

  attachPrimaryBall() {
    this.attachStartingBalls();
  }

  setAllBallsPaused(paused) {
    for (const b of this.balls) {
      b.setPaused(paused);
    }
  }

  setAllBallsSpeed(speed) {
    for (const b of this.balls) {
      b.setSpeed(speed);
    }
  }

  drawBackdrop() {
    if (!this.backdropGfx) {
      this.backdropGfx = this.add.graphics();
      this.backdropGfx.setDepth(0);
    }
    const g = this.backdropGfx;
    g.clear();

    const totalH = ARENA.bottom;
    const bands = [0x110e24, 0x15112d, 0x191436, 0x14102a];
    const bh = Math.ceil(totalH / bands.length);
    bands.forEach((col, i) => {
      g.fillStyle(col, 1);
      g.fillRect(0, i * bh, GAME_WIDTH, bh);
    });

    g.lineStyle(1, 0x2a2352, 0.35);
    for (let x = ARENA.left; x <= ARENA.right; x += 32) {
      g.lineBetween(x, ARENA.top, x, totalH);
    }
    for (let y = ARENA.top; y <= totalH; y += 32) {
      g.lineBetween(ARENA.left, y, ARENA.right, y);
    }

    g.lineStyle(4, 0x3b2d7a, 0.9);
    g.strokeRect(ARENA.left - 2, ARENA.top - 2, ARENA.right - ARENA.left + 4, totalH - ARENA.top + 8);
    g.lineStyle(2, 0x8b6df0, 0.7);
    g.lineBetween(ARENA.left, ARENA.top, ARENA.right, ARENA.top);
    g.lineBetween(ARENA.left, ARENA.top, ARENA.left, totalH);
    g.lineBetween(ARENA.right, ARENA.top, ARENA.right, totalH);

    g.fillStyle(0x1f1844, 0.85);
    g.fillRect(ARENA.left + 2, ARENA.floorY - 4, ARENA.right - ARENA.left - 4, 16);
    g.lineStyle(2, 0x5641a6, 0.6);
    g.lineBetween(ARENA.left + 4, ARENA.floorY - 4, ARENA.right - 4, ARENA.floorY - 4);
  }

  setupInputs() {
    this.cursors = this.input.keyboard.createCursorKeys();
    this.keys = this.input.keyboard.addKeys({
      left: Phaser.Input.Keyboard.KeyCodes.A,
      right: Phaser.Input.Keyboard.KeyCodes.D,
      space: Phaser.Input.Keyboard.KeyCodes.SPACE,
    });

    this.input.keyboard.on('keydown-SPACE', () => {
      if (this.isEffectivelyPaused()) return;
      if (this.phase === 'serving') {
        this.launchBall();
      }
    });

    // Use native DOM pointer + touch listeners directly inside Shadow DOM across the whole
    // widget surface so full-screen mobile swipes work reliably while the finger is held down.
    const canvas = this.game && this.game.canvas;
    const surfaceEl =
      this.registry.get('inputSurfaceEl') ||
      this.registry.get('stageEl') ||
      (canvas && canvas.parentElement) ||
      canvas;
    if (!surfaceEl || !canvas) return;

    const toGameCoords = (clientX, clientY) => {
      const rect = canvas.getBoundingClientRect();
      const w = Math.max(1, rect.width);
      const h = Math.max(1, rect.height);
      return {
        x: ((clientX - rect.left) / w) * GAME_WIDTH,
        y: ((clientY - rect.top) / h) * ARENA.bottom,
      };
    };

    const isInteractivePlayfieldEvent = (evt) => {
      if (this.isEffectivelyPaused()) return false;
      if (this.phase !== 'serving' && this.phase !== 'playing' && this.phase !== 'hurt-recover') {
        return false;
      }
      const t = evt.target;
      if (t instanceof Element && (t.closest('.overlay') || t.closest('button'))) {
        return false;
      }
      return true;
    };

    const beginTouchDrag = (pos) => {
      this.pointerActive = true;
      this.lastTouchGameX = pos.x;
      this.touchDragTargetX = this.player ? this.player.sprite.x : pos.x;
      this.pointerDownPos = {
        x: pos.x,
        y: pos.y,
        time: performance.now(),
        pointerType: 'touch',
      };
    };

    const moveTouchDrag = (pos) => {
      if (this.lastTouchGameX === null) {
        this.lastTouchGameX = pos.x;
        this.touchDragTargetX = this.player ? this.player.sprite.x : pos.x;
      }
      const dx = pos.x - this.lastTouchGameX;
      this.lastTouchGameX = pos.x;
      const bounds = this.player ? this.player.getHorizontalBounds() : { minX: ARENA.left, maxX: ARENA.right };
      const base = this.touchDragTargetX !== null ? this.touchDragTargetX : this.player.sprite.x;
      this.touchDragTargetX = Phaser.Math.Clamp(base + dx, bounds.minX, bounds.maxX);
      this.pointerTargetX = this.touchDragTargetX;
    };

    const endTouchDrag = (pos, checkTapLaunch = true) => {
      const down = this.pointerDownPos;
      this.pointerActive = false;
      this.pointerTargetX = null;
      this.lastTouchGameX = null;
      this.touchDragTargetX = null;
      this.pointerDownPos = null;
      this.activeTouchPointerId = null;

      if (checkTapLaunch && !this.isEffectivelyPaused() && this.phase === 'serving' && down && pos) {
        const dist = Math.hypot(pos.x - down.x, pos.y - down.y);
        const elapsed = performance.now() - down.time;
        // Quick tap launches; dragging/swiping anywhere on screen only moves while held
        if (dist < 24 && elapsed < 320) {
          this.launchBall();
        }
      }
    };

    const onPointerDown = (evt) => {
      if (!isInteractivePlayfieldEvent(evt)) return;
      if (evt.pointerType === 'mouse' && evt.button !== 0) return;

      const pos = toGameCoords(evt.clientX, evt.clientY);

      if (evt.pointerType === 'touch' || evt.pointerType === 'pen') {
        this.usingPointerEventsForTouch = true;
        this.activeTouchPointerId = evt.pointerId;
        beginTouchDrag(pos);
        if (typeof surfaceEl.setPointerCapture === 'function') {
          try {
            surfaceEl.setPointerCapture(evt.pointerId);
          } catch (_err) {
            // ignore synthetic events without active pointerId
          }
        }
        return;
      }

      // Desktop mouse click
      this.pointerActive = true;
      this.pointerTargetX = pos.x;
      this.pointerDownPos = {
        x: pos.x,
        y: pos.y,
        time: performance.now(),
        pointerType: 'mouse',
      };
    };

    const onPointerMove = (evt) => {
      if (!isInteractivePlayfieldEvent(evt)) return;

      if (evt.pointerType === 'touch' || evt.pointerType === 'pen') {
        if (this.activeTouchPointerId === null || evt.pointerId !== this.activeTouchPointerId) {
          return;
        }
        const pos = toGameCoords(evt.clientX, evt.clientY);
        moveTouchDrag(pos);
        return;
      }

      // Desktop mouse tracks cursor smoothly at the exact same speed limit as keyboard
      const pos = toGameCoords(evt.clientX, evt.clientY);
      this.pointerTargetX = pos.x;
    };

    const onPointerUp = (evt) => {
      if (evt.pointerType === 'touch' || evt.pointerType === 'pen') {
        if (this.activeTouchPointerId !== null && evt.pointerId !== this.activeTouchPointerId) {
          return;
        }
        if (typeof surfaceEl.releasePointerCapture === 'function') {
          try {
            if (surfaceEl.hasPointerCapture && surfaceEl.hasPointerCapture(evt.pointerId)) {
              surfaceEl.releasePointerCapture(evt.pointerId);
            }
          } catch (_err) {
            // ignore
          }
        }
        const pos = toGameCoords(evt.clientX, evt.clientY);
        endTouchDrag(pos, true);
        return;
      }

      if (this.isEffectivelyPaused()) {
        this.pointerActive = false;
        this.pointerDownPos = null;
        return;
      }

      const pos = toGameCoords(evt.clientX, evt.clientY);
      this.pointerActive = false;
      if (this.phase === 'serving' && this.pointerDownPos) {
        const dist = Math.hypot(pos.x - this.pointerDownPos.x, pos.y - this.pointerDownPos.y);
        const elapsed = performance.now() - this.pointerDownPos.time;
        if (dist < 24 && elapsed < 320) {
          this.launchBall();
        }
      }
      this.pointerDownPos = null;
    };

    const onPointerCancel = (evt) => {
      if (evt.pointerType === 'touch' || evt.pointerType === 'pen') {
        if (this.activeTouchPointerId === null || evt.pointerId === this.activeTouchPointerId) {
          endTouchDrag(null, false);
        }
        return;
      }
      this.pointerActive = false;
      this.pointerDownPos = null;
    };

    // Always block page scroll / browser back-swipe during active touch play,
    // and provide fallback tracking if Pointer Events didn't fire for touch.
    const onTouchStart = (evt) => {
      if (!isInteractivePlayfieldEvent(evt)) return;
      if (evt.cancelable) evt.preventDefault();
      if (this.usingPointerEventsForTouch) return;
      const touch = evt.changedTouches && evt.changedTouches[0];
      if (!touch) return;
      beginTouchDrag(toGameCoords(touch.clientX, touch.clientY));
    };

    const onTouchMove = (evt) => {
      if (!isInteractivePlayfieldEvent(evt)) return;
      if (evt.cancelable) evt.preventDefault();
      if (this.usingPointerEventsForTouch) return;
      const touch = evt.touches && evt.touches[0];
      if (!touch) return;
      moveTouchDrag(toGameCoords(touch.clientX, touch.clientY));
    };

    const onTouchEnd = (evt) => {
      if (this.usingPointerEventsForTouch) return;
      const touch = evt.changedTouches && evt.changedTouches[0];
      const pos = touch ? toGameCoords(touch.clientX, touch.clientY) : null;
      endTouchDrag(pos, true);
    };

    const onTouchCancel = () => {
      if (this.usingPointerEventsForTouch) return;
      endTouchDrag(null, false);
    };

    surfaceEl.addEventListener('pointerdown', onPointerDown);
    surfaceEl.addEventListener('pointermove', onPointerMove);
    surfaceEl.addEventListener('pointerup', onPointerUp);
    surfaceEl.addEventListener('pointercancel', onPointerCancel);
    surfaceEl.addEventListener('touchstart', onTouchStart, { passive: false });
    surfaceEl.addEventListener('touchmove', onTouchMove, { passive: false });
    surfaceEl.addEventListener('touchend', onTouchEnd, { passive: true });
    surfaceEl.addEventListener('touchcancel', onTouchCancel, { passive: true });

    const cleanup = () => {
      surfaceEl.removeEventListener('pointerdown', onPointerDown);
      surfaceEl.removeEventListener('pointermove', onPointerMove);
      surfaceEl.removeEventListener('pointerup', onPointerUp);
      surfaceEl.removeEventListener('pointercancel', onPointerCancel);
      surfaceEl.removeEventListener('touchstart', onTouchStart);
      surfaceEl.removeEventListener('touchmove', onTouchMove);
      surfaceEl.removeEventListener('touchend', onTouchEnd);
      surfaceEl.removeEventListener('touchcancel', onTouchCancel);
    };

    this.domInputCleanup = cleanup;
    this.events.once('shutdown', cleanup);
    this.events.once('destroy', cleanup);
  }

  returnToMenu() {
    this.userPaused = false;
    this.syncPauseState();
    this.phase = 'ready';
    this.pendingD20Brick = null;
    this.score = 0;
    this.level = 1;
    this.lives = LIVES.start;
    this.comboCount = 0;
    this.prepareWave(1, true);
    this.attachStartingBalls();
    this.launchHint.setVisible(false);
    this.emitHud();
    this.game.events.emit('arkanoid-state', { phase: this.phase });
  }

  startNewRun() {
    this.userPaused = false;
    this.syncPauseState();
    this.score = 0;
    this.level = 1;
    this.lives = LIVES.start;
    this.comboCount = 0;
    this.pendingD20Brick = null;
    this.stats = this.createEmptyStats();
    this.runStartedAt = Date.now();
    this.player.setPerks(this.activeSkin.perks);

    this.prepareWave(1, true);
    this.phase = 'serving';
    this.attachStartingBalls();
    this.launchHint.setVisible(true);
    this.emitHud();
    this.game.events.emit('arkanoid-state', { phase: this.phase });
  }

  /**
   * Prepare wave N.
   * When resetPosition=false (advancing to next wave), active timed buffs on Sergey
   * (e.g. Wide Paddle) seamlessly carry over with their remaining duration!
   */
  prepareWave(levelNum, resetPosition = false) {
    this.level = levelNum;
    this.difficulty = getLevelDifficulty(levelNum);
    this.comboCount = 0;
    this.waveActiveSeconds = 0;
    this.waveRamp = 0;
    this.waveRampRelief = 0;
    this.lastReportedRampPct = -1;
    this.lastReportedWideSec = -1;
    this.currentBallSpeed = this.difficulty.startBallSpeed;
    this.currentPaddleWidthLogical = this.difficulty.startPaddleWidthLogical;

    if (resetPosition) {
      this.player.reset(this.currentPaddleWidthLogical);
    } else {
      // Carry over active timed width modifiers into the next wave!
      this.player.setBaseWidthLogical(this.currentPaddleWidthLogical);
    }

    const cells = LevelGenerator.generate(levelNum);
    this.waveTotalBricks = Math.max(1, cells.length);
    this.brickGrid.build(cells);
    this.attachPrimaryBall();
    this.emitHud();
  }

  applyWaveRamp(forceHud = false) {
    const remaining = this.brickGrid ? this.brickGrid.getRemainingCount() : this.waveTotalBricks;
    const clearedRatio = Phaser.Math.Clamp(
      (this.waveTotalBricks - remaining) / Math.max(1, this.waveTotalBricks),
      0,
      1
    );
    const timeRatio = Phaser.Math.Clamp(
      this.waveActiveSeconds / Math.max(1, this.difficulty.rampDurationSec),
      0,
      1
    );

    const rawRamp = timeRatio * 0.55 + clearedRatio * 0.45;
    this.waveRamp = Phaser.Math.Clamp(rawRamp - this.waveRampRelief, 0, 1);

    const evaluated = evaluateLevelRamp(this.difficulty, this.waveRamp);
    this.currentBallSpeed = evaluated.ballSpeed;
    this.currentPaddleWidthLogical = evaluated.paddleWidthLogical;

    this.setAllBallsSpeed(this.currentBallSpeed);
    this.player.setBaseWidthLogical(this.currentPaddleWidthLogical);

    const rampPct = Math.round(this.waveRamp * 100);
    const wideSec = Math.ceil(this.player.getModifierRemainingMs('wide-paddle') / 1000);
    if (
      forceHud ||
      Math.abs(rampPct - this.lastReportedRampPct) >= 1 ||
      wideSec !== this.lastReportedWideSec
    ) {
      this.lastReportedRampPct = rampPct;
      this.lastReportedWideSec = wideSec;
      this.emitHud();
    }
  }

  launchBall() {
    if (this.phase !== 'serving' || this.balls.length === 0) return;
    let launchedAny = false;
    if (this.balls.length === 1) {
      launchedAny = this.balls[0].launch(this.currentBallSpeed);
    } else {
      const angles = [-18, 18, -28, 28];
      for (let i = 0; i < this.balls.length; i++) {
        const ang = angles[i % angles.length];
        if (this.balls[i].launch(this.currentBallSpeed, ang)) {
          launchedAny = true;
        }
      }
    }
    if (launchedAny) {
      this.phase = 'playing';
      this.launchHint.setVisible(false);
      this.player.flashPaddle();
      this.emitHud();
      this.game.events.emit('arkanoid-state', { phase: this.phase });
    }
  }

  checkSkinUnlocks() {
    const newlyUnlocked = recordUnlockProgressScore(this.score);
    if (newlyUnlocked.length > 0) {
      this.game.events.emit('arkanoid-skin-unlocked', {
        skins: newlyUnlocked,
        score: this.score,
      });
    }
  }

  getComboMultiplier() {
    if (this.comboCount <= 1) return 1.0;
    return Math.min(SCORE.comboMax, +(1 + (this.comboCount - 1) * SCORE.comboStep).toFixed(2));
  }

  addScore(basePoints, worldX, worldY, customColor = '#fef08a') {
    const mult = this.getComboMultiplier();
    const earned = Math.round(basePoints * mult);
    this.score += earned;
    const label = mult > 1 ? `+${earned} x${mult.toFixed(1)}` : `+${earned}`;
    this.spawnFloatingText(worldX, worldY, label, customColor);
    this.checkSkinUnlocks();
    this.emitHud();
    return earned;
  }

  spawnFloatingText(x, y, text, color = '#fef08a', fontSize = '14px') {
    const txt = this.add
      .text(Phaser.Math.Clamp(x, 54, GAME_WIDTH - 54), y, text, {
        fontFamily: 'monospace',
        fontSize,
        fontStyle: 'bold',
        color,
        stroke: '#131122',
        strokeThickness: 4,
      })
      .setOrigin(0.5)
      .setDepth(45);

    this.tweens.add({
      targets: txt,
      y: y - 34,
      alpha: 0,
      duration: 780,
      ease: 'Cubic.easeOut',
      onComplete: () => txt.destroy(),
    });
  }

  activateBonusBlock(brick) {
    this.stats.bonusesCollected += 1;

    if (brick.bonus === 'multiball') {
      if (this.balls.length < BONUSES.maxBalls) {
        const extraBall = new D20Ball(this, this.ballMeta);
        // Launch at a fun downward-angled spread so it immediately plays into the field
        const angleDeg = Math.random() < 0.5 ? Phaser.Math.Between(42, 72) : Phaser.Math.Between(108, 138);
        extraBall.launchFrom(brick.rect.cx, brick.rect.cy, this.currentBallSpeed, angleDeg, 0xbef8d5);
        this.balls.push(extraBall);
        this.spawnFloatingText(brick.rect.cx, brick.rect.cy - 18, '+1 D20!', '#86efac', '15px');
        this.emitHud();
      } else {
        this.addScore(20, brick.rect.cx, brick.rect.cy - 18, '#86efac');
      }
      return;
    }

    if (brick.bonus === 'wide-paddle') {
      this.player.addWidthModifier(
        'wide-paddle',
        BONUSES.widePaddleMultiplier,
        BONUSES.widePaddleDurationMs,
        true,
        20000
      );
      this.player.flashPaddle();
      this.spawnFloatingText(brick.rect.cx, brick.rect.cy - 18, 'ПАЛКА +40%!', '#7dd3fc', '15px');
      this.emitHud();
    }
  }

  handleBrickHit(brick) {
    if (brick.isD20) {
      this.triggerD20Event(brick);
      return true; // Signals caller to pause ball loop immediately
    }

    const { destroyed } = this.brickGrid.damageBrick(brick);
    if (destroyed) {
      this.stats.bricksBroken += 1;
      this.comboCount += 1;
      if (this.comboCount > this.stats.maxCombo) {
        this.stats.maxCombo = this.comboCount;
      }

      if (brick.bonus) {
        this.activateBonusBlock(brick);
      }

      const pts = SCORE.byType[brick.type] || 10;
      const color =
        brick.type === 5
          ? '#86efac'
          : brick.type === 6
          ? '#7dd3fc'
          : brick.type === 3
          ? '#fda4af'
          : brick.type === 2
          ? '#fde68a'
          : '#7dd3fc';
      this.applyWaveRamp(false);
      this.addScore(pts, brick.rect.cx, brick.rect.cy, color);
      this.checkWaveClear();
    } else {
      this.cameras.main.shake(55, 0.0025);
    }
    return false;
  }

  triggerD20Event(brick) {
    this.phase = 'd20-event';
    this.pendingD20Brick = brick;
    this.stats.d20Checks += 1;
    this.setAllBallsPaused(true);

    const dc = Phaser.Math.Between(this.difficulty.dcMin, this.difficulty.dcMax);
    this.game.events.emit('arkanoid-d20-trigger', {
      dc,
      level: this.level,
      lives: this.lives,
      maxLives: LIVES.max,
    });
    this.game.events.emit('arkanoid-state', { phase: this.phase });
  }

  resolveD20Outcome(result) {
    if (this.phase !== 'd20-event') return;
    const brick = this.pendingD20Brick;
    this.pendingD20Brick = null;
    this.setAllBallsPaused(false);

    if (brick) {
      brick.hitCooldownUntil = this.time.now + 320;
    }

    const { outcome } = result;

    if (outcome === 'crit-fail') {
      this.stats.d20CritFails += 1;
      this.loseLife('КРИТ-ПРОВАЛ! -1 ♥');
      return;
    }

    if (outcome === 'fail') {
      if (brick) {
        this.spawnFloatingText(brick.rect.cx, brick.rect.cy, 'МИМО...', '#cbd5e1', '13px');
      }
      this.phase = 'playing';
      this.game.events.emit('arkanoid-state', { phase: this.phase });
      return;
    }

    if (outcome === 'success') {
      this.stats.d20Successes += 1;
      if (brick) {
        this.brickGrid.destroyBrick(brick, false);
        this.stats.bricksBroken += 1;
        this.comboCount += 1;
        if (this.comboCount > this.stats.maxCombo) this.stats.maxCombo = this.comboCount;
        this.addScore(SCORE.byType[4], brick.rect.cx, brick.rect.cy, '#6ee7b7');
      }
      this.phase = 'playing';
      this.game.events.emit('arkanoid-state', { phase: this.phase });
      this.checkWaveClear();
      return;
    }

    if (outcome === 'crit-success') {
      this.stats.d20Successes += 1;
      this.stats.d20Crits += 1;
      if (this.lives < LIVES.max) {
        this.lives += 1;
      }
      if (brick) {
        this.brickGrid.destroyBrick(brick, true);
        this.stats.bricksBroken += 1;
        this.comboCount += 1;
        if (this.comboCount > this.stats.maxCombo) this.stats.maxCombo = this.comboCount;
        this.addScore(SCORE.d20CritSuccess, brick.rect.cx, brick.rect.cy, '#fde047');
        this.spawnFloatingText(brick.rect.cx, brick.rect.cy - 22, '+1 ♥ КРИТ!', '#fde047', '15px');
      }
      this.emitHud();
      this.phase = 'playing';
      this.game.events.emit('arkanoid-state', { phase: this.phase });
      this.checkWaveClear();
    }
  }

  loseLife(reasonText = '-1 ♥') {
    this.lives = Math.max(0, this.lives - 1);
    this.comboCount = 0;

    if (this.waveRamp > 0.04) {
      this.waveRampRelief = Math.min(0.55, this.waveRampRelief + this.waveRamp * 0.25);
      this.waveActiveSeconds *= 0.78;
      this.applyWaveRamp(true);
    }

    // Clear extra multiball dice on life loss
    this.clearExtraBalls();
    if (this.balls[0]) {
      this.balls[0].sprite.setVisible(false);
      this.balls[0].trailGfx.clear();
    }

    this.emitHud();
    this.spawnFloatingText(this.player.sprite.x, this.player.sprite.y - 120, reasonText, '#fb7185', '15px');

    if (this.lives <= 0) {
      this.phase = 'gameover';
      this.launchHint.setVisible(false);
      this.player.triggerDefeat();
      this.game.events.emit('arkanoid-state', { phase: this.phase });

      this.time.delayedCall(950, () => {
        this.game.events.emit('arkanoid-gameover', {
          score: this.score,
          level: this.level,
          durationMs: Date.now() - this.runStartedAt,
          stats: { ...this.stats },
        });
      });
      return;
    }

    this.phase = 'hurt-recover';
    this.player.triggerHurt();
    this.game.events.emit('arkanoid-state', { phase: this.phase });

    this.time.delayedCall(520, () => {
      if (this.phase !== 'hurt-recover') return;
      this.phase = 'serving';
      this.attachPrimaryBall();
      this.launchHint.setVisible(true);
      this.emitHud();
      this.game.events.emit('arkanoid-state', { phase: this.phase });
    });
  }

  checkWaveClear() {
    if (this.brickGrid.getRemainingCount() > 0) return;

    this.phase = 'level-clear';
    const clearBonus = SCORE.levelClearBase + (this.level - 1) * SCORE.levelClearStep;
    this.score += clearBonus;
    this.checkSkinUnlocks();
    this.emitHud();

    const banner = this.add
      .text(
        GAME_WIDTH / 2,
        Math.round(ARENA.bottom / 2) - 40,
        `УРОВЕНЬ ${this.level} ПРОЙДЕН!\n+${clearBonus} ОЧКОВ`,
        {
          fontFamily: 'monospace',
          fontSize: '20px',
          fontStyle: 'bold',
          align: 'center',
          color: '#fef08a',
          backgroundColor: '#1b1338ee',
          padding: { x: 16, y: 12 },
          stroke: '#131122',
          strokeThickness: 4,
        }
      )
      .setOrigin(0.5)
      .setDepth(50);

    this.setAllBallsPaused(true);
    this.game.events.emit('arkanoid-state', { phase: this.phase });

    this.time.delayedCall(1250, () => {
      banner.destroy();
      if (this.phase !== 'level-clear') return;
      this.prepareWave(this.level + 1, false);
      this.setAllBallsPaused(false);
      this.phase = 'serving';
      this.launchHint.setVisible(true);
      this.game.events.emit('arkanoid-state', { phase: this.phase });
    });
  }

  emitHud() {
    const wideMs = this.player ? this.player.getModifierRemainingMs('wide-paddle') : 0;
    this.game.events.emit('arkanoid-hud', {
      score: this.score,
      level: this.level,
      lives: this.lives,
      maxLives: LIVES.max,
      combo: this.getComboMultiplier(),
      paddleWidthPct: Math.round((this.currentPaddleWidthLogical / 56) * 100),
      ballSpeed: this.currentBallSpeed,
      rampPct: Math.round(this.waveRamp * 100),
      ballCount: this.balls.length,
      widePaddleSec: Math.ceil(wideMs / 1000),
    });
  }

  canPauseGame() {
    return (
      this.phase === 'serving' ||
      this.phase === 'playing' ||
      this.phase === 'hurt-recover' ||
      this.phase === 'level-clear'
    );
  }

  isEffectivelyPaused() {
    return this.widgetPaused || this.userPaused;
  }

  syncPauseState() {
    const paused = this.isEffectivelyPaused();
    const keepBallsPaused = paused || this.phase === 'd20-event' || this.phase === 'level-clear';
    this.setAllBallsPaused(keepBallsPaused);

    if (this.time) {
      this.time.paused = paused;
    }
    if (this.tweens) {
      if (paused) this.tweens.pauseAll();
      else this.tweens.resumeAll();
    }
    if (this.player && this.player.sprite && this.player.sprite.anims) {
      if (paused) {
        this.player.sprite.anims.pause();
      } else {
        this.player.sprite.anims.resume();
      }
    }
  }

  setPausedByWidget(paused) {
    this.widgetPaused = Boolean(paused);
    this.syncPauseState();
  }

  setPausedByUser(paused) {
    this.userPaused = Boolean(paused);
    this.syncPauseState();
  }

  update(_time, delta) {
    if (this.isEffectivelyPaused()) return;
    const dtSec = Math.min(delta / 1000, 0.04);

    if (this.phase === 'd20-event' || this.phase === 'ready') {
      if (this.phase === 'ready') {
        this.brickGrid.update(dtSec);
        this.player.syncPaddleTransform();
        const rect = this.player.getPaddleRect();
        for (const b of this.balls) {
          if (b.attached) b.attachToPaddle(rect);
        }
      }
      return;
    }

    this.brickGrid.update(dtSec);

    const left = this.cursors.left.isDown || this.keys.left.isDown;
    const right = this.cursors.right.isDown || this.keys.right.isDown;

    if (left || right) {
      this.pointerTargetX = null;
    }

    const canMove = this.phase === 'serving' || this.phase === 'playing';
    // Timed buffs tick down ONLY during active playing (paused on level-clear, hurt-recover, d20-event, serving!)
    this.player.update(dtSec, {
      left: canMove && left,
      right: canMove && right,
      targetX: canMove ? this.pointerTargetX : null,
      tickModifiers: this.phase === 'playing',
    });

    const paddleRect = this.player.getPaddleRect();

    if (this.phase === 'serving') {
      for (const b of this.balls) {
        if (b.attached) b.attachToPaddle(paddleRect);
      }
      return;
    }

    if (this.phase === 'playing') {
      this.waveActiveSeconds += dtSec;
      this.applyWaveRamp(false);

      const isAlive = this.player.state !== 'defeat' && this.player.state !== 'hurt';

      // Iterate backward so removing lost extra balls is safe
      for (let i = this.balls.length - 1; i >= 0; i--) {
        const b = this.balls[i];
        const stepRes = b.update(dtSec, paddleRect, this.brickGrid.bricks, isAlive);

        if (stepRes.hitPaddle) {
          this.comboCount = 0;
          this.player.flashPaddle();
          this.emitHud();
        }

        if (stepRes.hitBrick) {
          const pausedByD20 = this.handleBrickHit(stepRes.hitBrick);
          if (pausedByD20 || this.phase !== 'playing') {
            return;
          }
        }

        if (stepRes.missed) {
          if (this.balls.length > 1) {
            // Extra ball lost — no life penalty!
            const missedX = b.sprite.x;
            b.destroy();
            this.balls.splice(i, 1);
            this.spawnFloatingText(missedX, ARENA.floorY - 30, 'D20 УЛЕТЕЛ', '#94a3b8', '11px');
            this.emitHud();
          } else {
            // Last ball lost — lose a life!
            this.loseLife('ПРОМАХ! -1 ♥');
            return;
          }
        }
      }
    }
  }
}
