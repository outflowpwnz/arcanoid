import { ARENA } from '../config.js';

/**
 * Spinning pixel-art D20 die ball with sub-stepped circle-vs-AABB Arkanoid physics.
 */
export class D20Ball {
  /**
   * @param {Phaser.Scene} scene
   * @param {object} meta - Loaded from assets/sprites/d20-ball-sheet.json
   */
  constructor(scene, meta) {
    this.scene = scene;
    this.meta = meta;
    this.scale = 1.5; // 16x16 -> 24x24 crisp pixel d20
    this.radius = (meta.radius || 7) * this.scale; // ~10.5px collision radius

    this.sprite = scene.add.sprite(0, 0, 'd20-ball', 0);
    this.sprite.setScale(this.scale);
    this.sprite.setDepth(30);

    // Subtle pixel trail graphics
    this.trail = [];
    this.trailGfx = scene.add.graphics();
    this.trailGfx.setDepth(18);

    this.vx = 0;
    this.vy = 0;
    this.speed = 300;
    this.attached = true;
    this.attachOffsetX = 0;

    this.registerAnimation();
    this.sprite.play('d20-spin');
    this.sprite.anims.timeScale = 0.45;
  }

  registerAnimation() {
    const { anims } = this.scene;
    if (anims.exists('d20-spin')) return;
    anims.create({
      key: 'd20-spin',
      frames: anims.generateFrameNumbers('d20-ball', {
        start: 0,
        end: (this.meta.frames || 12) - 1,
      }),
      frameRate: this.meta.frameRate || 14,
      repeat: -1,
    });
  }

  setSpeed(newSpeed) {
    this.speed = newSpeed;
    if (!this.attached) {
      const mag = Math.hypot(this.vx, this.vy) || 1;
      this.vx = (this.vx / mag) * this.speed;
      this.vy = (this.vy / mag) * this.speed;
    }
  }

  attachToPaddle(paddleRect, offsetX = null) {
    if (offsetX !== null) {
      this.attachOffsetX = offsetX;
    }
    this.attached = true;
    this.vx = 0;
    this.vy = 0;
    this.trail.length = 0;
    this.trailGfx.clear();
    this.sprite.setPosition(paddleRect.cx + this.attachOffsetX, paddleRect.top - this.radius - 2);
    this.sprite.anims.timeScale = 0.45;
    this.sprite.setVisible(true);
  }

  launch(speed, customAngleDeg = null) {
    if (!this.attached) return false;
    this.speed = speed;
    this.attached = false;
    let angleDeg;
    if (customAngleDeg !== null) {
      angleDeg = customAngleDeg;
    } else {
      // Launch upward with slight random horizontal angle (-26° .. +26° excluding dead-vertical)
      const dir = Math.random() < 0.5 ? -1 : 1;
      angleDeg = dir * Phaser.Math.Between(14, 28);
    }
    const rad = Phaser.Math.DegToRad(angleDeg - 90);
    this.vx = Math.cos(rad) * this.speed;
    this.vy = Math.sin(rad) * this.speed;
    this.sprite.anims.timeScale = 1.15;
    return true;
  }

  /**
   * Spawn an extra airborne ball directly from a broken bonus brick.
   */
  launchFrom(x, y, speed, angleDeg = null, tint = null) {
    this.speed = speed;
    this.attached = false;
    this.trail.length = 0;
    this.trailGfx.clear();
    this.sprite.setPosition(x, y);
    this.sprite.setVisible(true);
    if (tint !== null) {
      this.sprite.setTint(tint);
    }
    const deg = angleDeg !== null ? angleDeg : Phaser.Math.Between(35, 145);
    const rad = Phaser.Math.DegToRad(deg);
    this.vx = Math.cos(rad) * this.speed;
    this.vy = Math.sin(rad) * this.speed;
    this.enforceMinVerticalSpeed();
    this.sprite.anims.timeScale = 1.15;
  }

  destroy() {
    this.trail.length = 0;
    this.trailGfx.destroy();
    this.sprite.destroy();
  }

  setPaused(paused) {
    if (paused) {
      this.sprite.anims.pause();
    } else {
      this.sprite.anims.resume();
    }
  }

  /**
   * Sub-stepped update to prevent tunneling through bricks or paddle at high speeds.
   * @returns {{ missed: boolean, hitPaddle: boolean, hitWall: boolean, hitBrick: object|null }}
   */
  update(dtSec, paddleRect, bricks, isPlayerAlive) {
    const result = {
      missed: false,
      hitPaddle: false,
      hitWall: false,
      hitBrick: null,
    };

    if (this.attached) {
      this.sprite.setPosition(paddleRect.cx + this.attachOffsetX, paddleRect.top - this.radius - 2);
      return result;
    }

    const totalDist = Math.hypot(this.vx * dtSec, this.vy * dtSec);
    const steps = Math.max(1, Math.ceil(totalDist / 5));
    const stepDt = dtSec / steps;

    for (let s = 0; s < steps; s++) {
      this.sprite.x += this.vx * stepDt;
      this.sprite.y += this.vy * stepDt;

      // Arena wall collisions (left / right / top)
      if (this.sprite.x - this.radius < ARENA.left) {
        this.sprite.x = ARENA.left + this.radius;
        this.vx = Math.abs(this.vx);
        result.hitWall = true;
      } else if (this.sprite.x + this.radius > ARENA.right) {
        this.sprite.x = ARENA.right - this.radius;
        this.vx = -Math.abs(this.vx);
        result.hitWall = true;
      }

      if (this.sprite.y - this.radius < ARENA.top) {
        this.sprite.y = ARENA.top + this.radius;
        this.vy = Math.abs(this.vy);
        result.hitWall = true;
      }

      // Paddle bounce (only when falling downward and Sergey is alive)
      if (isPlayerAlive && this.vy > 0 && this.circleIntersectsRect(this.sprite.x, this.sprite.y, this.radius, paddleRect)) {
        // Place ball cleanly above paddle
        this.sprite.y = paddleRect.top - this.radius - 0.5;
        const hitNorm = Phaser.Math.Clamp(
          (this.sprite.x - paddleRect.cx) / Math.max(1, paddleRect.width / 2),
          -1,
          1
        );
        // Bounce angle between -64° and +64° from vertical
        const maxAngle = Phaser.Math.DegToRad(64);
        const angle = hitNorm * maxAngle;
        this.vx = Math.sin(angle) * this.speed;
        this.vy = -Math.cos(angle) * this.speed;
        this.enforceMinVerticalSpeed();
        result.hitPaddle = true;
        break;
      }

      // Brick collisions
      const now = this.scene.time.now;
      for (let i = 0; i < bricks.length; i++) {
        const brick = bricks[i];
        if (!brick.alive) continue;
        if (brick.hitCooldownUntil && now < brick.hitCooldownUntil) continue;

        if (this.circleIntersectsRect(this.sprite.x, this.sprite.y, this.radius, brick.rect)) {
          this.resolveRectBounce(brick.rect);
          brick.hitCooldownUntil = now + (brick.isD20 ? 220 : 45);
          result.hitBrick = brick;
          break;
        }
      }

      if (result.hitBrick) {
        break;
      }

      // Bottom miss check
      if (this.sprite.y - this.radius > ARENA.bottom + 8) {
        result.missed = true;
        break;
      }
    }

    // Spin speed reflects current ball speed & horizontal direction
    const speedFactor = Phaser.Math.Clamp(this.speed / 280, 0.9, 2.2);
    this.sprite.anims.timeScale = speedFactor;
    this.sprite.setFlipX(this.vx < 0);

    this.updateTrail();
    return result;
  }

  circleIntersectsRect(cx, cy, r, rect) {
    const closestX = Phaser.Math.Clamp(cx, rect.left, rect.right);
    const closestY = Phaser.Math.Clamp(cy, rect.top, rect.bottom);
    const dx = cx - closestX;
    const dy = cy - closestY;
    return dx * dx + dy * dy <= r * r;
  }

  resolveRectBounce(rect) {
    const cx = this.sprite.x;
    const cy = this.sprite.y;
    const overlapLeft = cx + this.radius - rect.left;
    const overlapRight = rect.right - (cx - this.radius);
    const overlapTop = cy + this.radius - rect.top;
    const overlapBottom = rect.bottom - (cy - this.radius);

    const minX = Math.min(overlapLeft, overlapRight);
    const minY = Math.min(overlapTop, overlapBottom);

    if (minX < minY) {
      if (overlapLeft < overlapRight) {
        this.sprite.x = rect.left - this.radius - 0.5;
        this.vx = -Math.abs(this.vx);
      } else {
        this.sprite.x = rect.right + this.radius + 0.5;
        this.vx = Math.abs(this.vx);
      }
    } else {
      if (overlapTop < overlapBottom) {
        this.sprite.y = rect.top - this.radius - 0.5;
        this.vy = -Math.abs(this.vy);
      } else {
        this.sprite.y = rect.bottom + this.radius + 0.5;
        this.vy = Math.abs(this.vy);
      }
    }
    this.enforceMinVerticalSpeed();
  }

  enforceMinVerticalSpeed() {
    const minVy = this.speed * 0.25;
    if (Math.abs(this.vy) < minVy) {
      const signY = this.vy >= 0 ? 1 : -1;
      const signX = this.vx >= 0 ? 1 : -1;
      this.vy = signY * minVy;
      this.vx = signX * Math.sqrt(Math.max(1, this.speed * this.speed - this.vy * this.vy));
    }
  }

  updateTrail() {
    this.trail.push({ x: this.sprite.x, y: this.sprite.y });
    if (this.trail.length > 7) {
      this.trail.shift();
    }
    this.trailGfx.clear();
    for (let i = 0; i < this.trail.length - 1; i++) {
      const pt = this.trail[i];
      const t = (i + 1) / this.trail.length;
      const size = Math.max(2, Math.round(t * 7));
      this.trailGfx.fillStyle(0xb89eff, t * 0.34);
      this.trailGfx.fillRect(Math.round(pt.x - size / 2), Math.round(pt.y - size / 2), size, size);
    }
  }
}
