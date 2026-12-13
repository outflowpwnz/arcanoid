import { ARENA } from '../config.js';

/**
 * Playable character entity with a detached, dynamically scalable 9-slice pixel-art paddle.
 * Ready for level-based shrinking and future temporary buff/debuff width modifiers.
 */
export class PlayerEntity {
  /**
   * @param {Phaser.Scene} scene
   * @param {number} x
   * @param {number} y
   * @param {object} meta - Loaded from skin's body-sheet.json
   * @param {string} textureKey - Phaser spritesheet key for active character skin
   */
  constructor(scene, x, y, meta, textureKey = 'skin-sergey') {
    this.scene = scene;
    this.meta = meta;
    this.textureKey = textureKey;
    this.startX = x;
    this.startY = y;
    this.scale = meta.defaultScale || 2.0;

    this.sprite = scene.add.sprite(x, y, this.textureKey, 0);
    this.sprite.setOrigin(meta.origin.x, meta.origin.y);
    this.sprite.setScale(this.scale);
    this.sprite.setDepth(20);

    // Subtle ground shadow under Sergey's feet
    this.shadow = scene.add.ellipse(x, y + 2, 56, 12, 0x090717, 0.55);
    this.shadow.setDepth(10);

    // Detached 3-part pixel-art paddle (left cap + tiled middle + right cap)
    this.paddleContainer = scene.add.container(x, y);
    this.paddleContainer.setDepth(25);

    this.paddleLeft = scene.add.image(0, 0, 'paddle-left').setOrigin(0, 0.5).setScale(this.scale);
    this.paddleMid = scene.add.tileSprite(0, 0, 16, 9, 'paddle-mid').setOrigin(0.5, 0.5).setScale(this.scale);
    this.paddleRight = scene.add.image(0, 0, 'paddle-right').setOrigin(1, 0.5).setScale(this.scale);
    this.paddleContainer.add([this.paddleMid, this.paddleLeft, this.paddleRight]);

    this.state = 'idle';
    this.direction = 'front';
    this.baseMoveSpeed = 540;
    this.moveSpeedMul = 1.0;
    this.moveSpeed = this.baseMoveSpeed;
    this.perkWidthMul = 1.0;

    // Dynamic width state (logical pixels before scale) + persistent buff/debuff timers
    this.baseWidthLogical = meta.paddle.baseWidth || 56;
    this.currentWidthLogical = this.baseWidthLogical;
    this.targetWidthLogical = this.baseWidthLogical;
    this.widthModifiers = new Map(); // id -> { multiplier, remainingMs }
    this.blinkPhase = 0;

    this.registerAnimations();
    this.playAnimation('idle');
    this.applyPaddleWidth(this.currentWidthLogical);
    this.syncPaddleTransform();

    this.sprite.on('animationcomplete', (anim) => {
      if (anim.key === `${this.textureKey}-hurt`) {
        this.state = 'idle';
        this.direction = 'front';
        this.sprite.setFlipX(false);
        this.playAnimation('idle');
      }
    });
  }

  setSkin(textureKey, meta, perks = null) {
    this.textureKey = textureKey;
    if (meta) {
      this.meta = meta;
      this.sprite.setOrigin(meta.origin.x, meta.origin.y);
    }
    if (perks) {
      this.setPerks(perks);
    }
    this.registerAnimations();
    this.sprite.setTexture(this.textureKey, 0);
    this.playAnimation(this.state === 'defeat' ? 'idle' : this.state, false);
    this.syncPaddleTransform();
  }

  setPerks(perks = {}) {
    this.perkWidthMul = perks.paddleWidthMul || 1.0;
    this.moveSpeedMul = perks.moveSpeedMul || 1.0;
    this.moveSpeed = Math.round(this.baseMoveSpeed * this.moveSpeedMul);
    this.recomputeTargetWidth();
  }

  setFloorY(newFloorY) {
    this.startY = newFloorY;
    this.sprite.y = newFloorY;
    this.syncPaddleTransform();
  }

  registerAnimations() {
    const { anims } = this.scene;
    for (const [name, cfg] of Object.entries(this.meta.animations)) {
      const key = `${this.textureKey}-${name}`;
      if (anims.exists(key)) continue;
      anims.create({
        key,
        frames: anims.generateFrameNumbers(this.textureKey, { frames: cfg.frames }),
        frameRate: cfg.frameRate,
        repeat: cfg.repeat,
      });
    }
  }

  playAnimation(name, ignoreIfPlaying = true) {
    const key = `${this.textureKey}-${name}`;
    this.sprite.play(key, ignoreIfPlaying);
  }

  playRun(dir) {
    this.direction = dir;
    this.sprite.setFlipX(dir === 'left');
    this.playAnimation('run', true);
  }

  /**
   * Set level-based base paddle width (in logical pixels, e.g. 56 -> 112px at 2x).
   */
  setBaseWidthLogical(logicalWidth) {
    const minW = 22;
    const maxW = this.meta.paddle.maxWidth || 84;
    this.baseWidthLogical = Phaser.Math.Clamp(logicalWidth, minW, maxW);
    this.recomputeTargetWidth();
  }

  /**
   * Add or extend a timed width modifier (duration counts down only during active gameplay
   * and carries over seamlessly into subsequent levels!).
   */
  addWidthModifier(id, multiplier, durationMs = 0, extendIfActive = false, maxDurationMs = 20000) {
    const existing = this.widthModifiers.get(id);
    let nextRemaining = durationMs;
    if (existing && durationMs > 0) {
      nextRemaining = extendIfActive
        ? Math.min(maxDurationMs, existing.remainingMs + durationMs)
        : Math.max(existing.remainingMs, durationMs);
    }
    this.widthModifiers.set(id, { multiplier, remainingMs: nextRemaining });
    this.recomputeTargetWidth();
  }

  getModifierRemainingMs(id) {
    const mod = this.widthModifiers.get(id);
    return mod ? Math.max(0, mod.remainingMs) : 0;
  }

  removeWidthModifier(id) {
    if (this.widthModifiers.delete(id)) {
      this.recomputeTargetWidth();
    }
  }

  clearWidthModifiers() {
    this.widthModifiers.clear();
    this.recomputeTargetWidth();
    this.setPaddleTint(null);
  }

  setPaddleTint(tint) {
    if (tint === null) {
      this.paddleLeft.clearTint();
      this.paddleMid.clearTint();
      this.paddleRight.clearTint();
    } else {
      this.paddleLeft.setTint(tint);
      this.paddleMid.setTint(tint);
      this.paddleRight.setTint(tint);
    }
  }

  recomputeTargetWidth() {
    let mul = this.perkWidthMul || 1.0;
    for (const mod of this.widthModifiers.values()) {
      mul *= mod.multiplier;
    }
    const minW = 24;
    const maxW = Math.max(this.meta.paddle.maxWidth || 84, 102);
    this.targetWidthLogical = Phaser.Math.Clamp(this.baseWidthLogical * mul, minW, maxW);
  }

  applyPaddleWidth(logicalWidth) {
    const capW = this.meta.paddle.capWidth || 8;
    const totalLogical = Math.max(capW * 2 + 2, logicalWidth);
    const midLogical = Math.max(2, totalLogical - capW * 2);

    const halfWorld = (totalLogical * this.scale) / 2;
    this.paddleLeft.setPosition(-halfWorld, 0);
    this.paddleRight.setPosition(halfWorld, 0);
    this.paddleMid.setSize(midLogical, this.meta.paddle.height || 9);
    this.paddleMid.setPosition(0, 0);
  }

  getCurrentPaddleOffsetY() {
    const offsets = this.meta.paddle.frameOffsetsY;
    const anim = this.sprite.anims.currentAnim;
    const frame = this.sprite.anims.currentFrame;
    if (offsets && anim && frame) {
      const prefix = `${this.textureKey}-`;
      const animName = anim.key.startsWith(prefix) ? anim.key.slice(prefix.length) : anim.key;
      const list = offsets[animName];
      const idx = Math.max(0, (frame.index || 1) - 1);
      if (list && list[idx] !== undefined) {
        return list[idx];
      }
    }
    return this.meta.paddle.offsetY || -52.5;
  }

  syncPaddleTransform() {
    const offsetY = this.getCurrentPaddleOffsetY();
    this.paddleContainer.setPosition(
      Math.round(this.sprite.x + (this.meta.paddle.offsetX || 0) * this.scale),
      Math.round(this.sprite.y + offsetY * this.scale)
    );
    this.shadow.setPosition(this.sprite.x, this.sprite.y + 2);
  }

  getPaddleRect() {
    const w = this.currentWidthLogical * this.scale;
    const h = (this.meta.paddle.height || 9) * this.scale;
    const cx = this.paddleContainer.x;
    const cy = this.paddleContainer.y;
    return {
      left: cx - w / 2,
      right: cx + w / 2,
      top: cy - h / 2,
      bottom: cy + h / 2,
      width: w,
      height: h,
      cx,
      cy,
    };
  }

  flashPaddle() {
    this.scene.tweens.add({
      targets: this.paddleContainer,
      scaleY: 1.18,
      duration: 60,
      yoyo: true,
      ease: 'Quad.easeOut',
    });
  }

  triggerHurt() {
    if (this.state === 'defeat') return;
    this.state = 'hurt';
    this.direction = 'front';
    this.sprite.setFlipX(false);
    this.playAnimation('hurt', false);
    this.scene.cameras.main.shake(150, 0.008);
  }

  triggerDefeat() {
    this.state = 'defeat';
    this.direction = 'front';
    this.sprite.setFlipX(false);
    this.setPaddleTint(null);
    this.playAnimation('defeat', false);
    this.scene.cameras.main.shake(260, 0.012);
  }

  reset(baseWidthLogical = null) {
    this.state = 'idle';
    this.direction = 'front';
    this.sprite.setPosition(this.startX, this.startY);
    this.sprite.setFlipX(false);
    this.clearWidthModifiers();
    if (baseWidthLogical !== null) {
      this.setBaseWidthLogical(baseWidthLogical);
    }
    this.currentWidthLogical = this.targetWidthLogical;
    this.applyPaddleWidth(this.currentWidthLogical);
    this.playAnimation('idle', false);
    this.syncPaddleTransform();
  }

  getHorizontalBounds() {
    const halfPaddle = (this.currentWidthLogical * this.scale) / 2;
    const halfBody = (this.meta.frameWidth * 0.36) * this.scale;
    const halfSpan = Math.max(halfPaddle, halfBody);
    return {
      minX: ARENA.left + halfSpan,
      maxX: ARENA.right - halfSpan,
    };
  }

  update(dtSec, input) {
    // Tick timed buff/debuff modifiers ONLY when active gameplay is running
    const tickModifiers = input.tickModifiers !== false;
    if (tickModifiers && this.widthModifiers.size > 0) {
      let expired = false;
      const dtMs = dtSec * 1000;
      for (const [id, mod] of this.widthModifiers.entries()) {
        if (mod.remainingMs > 0) {
          mod.remainingMs -= dtMs;
          if (mod.remainingMs <= 0) {
            this.widthModifiers.delete(id);
            expired = true;
          }
        }
      }
      if (expired) {
        this.recomputeTargetWidth();
      }
    }

    // Visual highlight / expiration warning for Wide Paddle buff
    const wideRem = this.getModifierRemainingMs('wide-paddle');
    if (wideRem > 0) {
      if (wideRem <= 2500) {
        this.blinkPhase += dtSec * 16;
        this.setPaddleTint(Math.sin(this.blinkPhase) > 0 ? 0x99f6e4 : null);
      } else {
        this.setPaddleTint(0xbef8ff);
      }
    } else {
      this.setPaddleTint(null);
    }

    // Smoothly interpolate paddle width changes
    if (Math.abs(this.currentWidthLogical - this.targetWidthLogical) > 0.15) {
      this.currentWidthLogical = Phaser.Math.Linear(
        this.currentWidthLogical,
        this.targetWidthLogical,
        Math.min(1, dtSec * 10)
      );
      this.applyPaddleWidth(this.currentWidthLogical);
    } else if (this.currentWidthLogical !== this.targetWidthLogical) {
      this.currentWidthLogical = this.targetWidthLogical;
      this.applyPaddleWidth(this.currentWidthLogical);
    }

    if (this.state === 'defeat' || this.state === 'hurt') {
      this.syncPaddleTransform();
      return;
    }

    const { left, right, targetX } = input;
    const halfPaddle = (this.currentWidthLogical * this.scale) / 2;
    const halfBody = (this.meta.frameWidth * 0.36) * this.scale;
    const halfSpan = Math.max(halfPaddle, halfBody);
    const minX = ARENA.left + halfSpan;
    const maxX = ARENA.right - halfSpan;

    const maxStep = this.moveSpeed * dtSec;
    let vx = 0;

    if (left && !right) {
      const nextX = Phaser.Math.Clamp(this.sprite.x - maxStep, minX, maxX);
      vx = (nextX - this.sprite.x) / Math.max(dtSec, 0.001);
      this.sprite.x = nextX;
    } else if (right && !left) {
      const nextX = Phaser.Math.Clamp(this.sprite.x + maxStep, minX, maxX);
      vx = (nextX - this.sprite.x) / Math.max(dtSec, 0.001);
      this.sprite.x = nextX;
    } else if (targetX !== null) {
      const clampedTarget = Phaser.Math.Clamp(targetX, minX, maxX);
      const diff = clampedTarget - this.sprite.x;
      if (Math.abs(diff) > 1.0) {
        const step = Phaser.Math.Clamp(diff, -maxStep, maxStep);
        const nextX = Phaser.Math.Clamp(this.sprite.x + step, minX, maxX);
        vx = (nextX - this.sprite.x) / Math.max(dtSec, 0.001);
        this.sprite.x = nextX;
      }
    }

    if (Math.abs(vx) > 18) {
      this.state = 'run';
      this.playRun(vx < 0 ? 'left' : 'right');
    } else {
      this.state = 'idle';
      this.direction = 'front';
      this.sprite.setFlipX(false);
      this.playAnimation('idle', true);
    }

    this.syncPaddleTransform();
  }
}

