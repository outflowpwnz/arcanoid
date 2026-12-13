import { ARENA, BRICK_LAYOUT, BRICK_STYLES } from '../config.js';

/**
 * Manages the colored pixel-styled brick grid (1-HP, 2-HP, 3-HP, and unique D20 block).
 */
export class BrickGrid {
  /**
   * @param {Phaser.Scene} scene
   */
  constructor(scene) {
    this.scene = scene;
    this.bricks = [];
    this.pulseTime = 0;
  }

  clear() {
    for (const b of this.bricks) {
      b.gfx.destroy();
      if (b.sprite) b.sprite.destroy();
      if (b.label) b.label.destroy();
    }
    this.bricks.length = 0;
  }

  /**
   * Build visual & logical bricks from LevelGenerator cell list.
   */
  build(cells) {
    this.clear();

    const usableW = ARENA.right - ARENA.left - BRICK_LAYOUT.marginX * 2;
    const totalGaps = (BRICK_LAYOUT.cols - 1) * BRICK_LAYOUT.gap;
    const brickW = Math.floor((usableW - totalGaps) / BRICK_LAYOUT.cols);
    const brickH = BRICK_LAYOUT.height;
    const gridTotalW = brickW * BRICK_LAYOUT.cols + totalGaps;
    const startX = Math.round((ARENA.left + ARENA.right - gridTotalW) / 2);

    for (const cell of cells) {
      const style = BRICK_STYLES[cell.type] || BRICK_STYLES[1];
      const x = startX + cell.col * (brickW + BRICK_LAYOUT.gap);
      const y = BRICK_LAYOUT.topY + cell.row * (brickH + BRICK_LAYOUT.gap);

      const gfx = this.scene.add.graphics();
      gfx.setDepth(12);

      let sprite = null;
      if (style.texture) {
        sprite = this.scene.add
          .image(x + brickW / 2, y + brickH / 2, style.texture)
          .setDisplaySize(brickW, brickH)
          .setDepth(13);
      }

      let label = null;
      if (style.isD20) {
        label = this.scene.add
          .text(x + brickW / 2, y + brickH / 2, 'd20', {
            fontFamily: 'monospace',
            fontSize: '12px',
            fontStyle: 'bold',
            color: '#fef08a',
            stroke: '#1e1038',
            strokeThickness: 3,
          })
          .setOrigin(0.5, 0.5)
          .setDepth(14);
      }

      const brick = {
        col: cell.col,
        row: cell.row,
        type: cell.type,
        isD20: Boolean(style.isD20),
        bonus: style.bonus || null,
        maxHp: style.hp,
        hp: style.hp,
        alive: true,
        hitCooldownUntil: 0,
        rect: {
          left: x,
          right: x + brickW,
          top: y,
          bottom: y + brickH,
          width: brickW,
          height: brickH,
          cx: x + brickW / 2,
          cy: y + brickH / 2,
        },
        style,
        gfx,
        sprite,
        label,
      };

      this.drawBrick(brick, 0);
      this.bricks.push(brick);
    }
  }

  drawBrick(brick, pulse = 0) {
    const { gfx, rect, style, hp, maxHp, isD20, bonus } = brick;
    gfx.clear();
    if (!brick.alive) return;

    const { left: x, top: y, width: w, height: h } = rect;

    // Bonus bricks use their own dedicated pixel-art sprite + subtle animated rim glow
    if (bonus) {
      gfx.lineStyle(2, style.border, 0.35 + pulse * 0.55);
      gfx.strokeRect(x - 1, y - 1, w + 2, h + 2);
      return;
    }

    // Outer pixel border
    const borderColor = isD20 ? (pulse > 0.5 ? 0xfef08a : 0xfacc15) : style.border;
    gfx.fillStyle(borderColor, 1);
    gfx.fillRect(x, y, w, h);

    // Main body fill
    gfx.fillStyle(style.fill, 1);
    gfx.fillRect(x + 2, y + 2, w - 4, h - 4);

    // Top specular highlight bevel
    gfx.fillStyle(style.light, isD20 ? 0.55 + pulse * 0.35 : 0.72);
    gfx.fillRect(x + 2, y + 2, w - 4, 3);
    gfx.fillRect(x + 2, y + 2, 3, h - 5);

    // Bottom & right shadow bevel
    gfx.fillStyle(style.dark, 0.85);
    gfx.fillRect(x + 2, y + h - 5, w - 4, 3);
    gfx.fillRect(x + w - 5, y + 3, 3, h - 6);

    // Subtle durability pips for multi-HP blocks (top-right corner dots)
    if (maxHp > 1) {
      for (let p = 0; p < maxHp; p++) {
        const px = x + w - 8 - p * 6;
        const py = y + 6;
        const filled = p < hp;
        gfx.fillStyle(filled ? 0xffffff : 0x131122, filled ? 0.92 : 0.55);
        gfx.fillRect(px, py, 3, 3);
      }
    }

    // Pixel damage cracks when damaged
    const dmg = maxHp - hp;
    if (dmg >= 1) {
      gfx.lineStyle(2, 0x131122, 0.85);
      gfx.beginPath();
      gfx.moveTo(x + Math.round(w * 0.28), y + 2);
      gfx.lineTo(x + Math.round(w * 0.38), y + Math.round(h * 0.48));
      gfx.lineTo(x + Math.round(w * 0.26), y + Math.round(h * 0.75));
      gfx.strokePath();
    }
    if (dmg >= 2) {
      gfx.lineStyle(2, 0x131122, 0.9);
      gfx.beginPath();
      gfx.moveTo(x + Math.round(w * 0.72), y + h - 2);
      gfx.lineTo(x + Math.round(w * 0.6), y + Math.round(h * 0.52));
      gfx.lineTo(x + Math.round(w * 0.76), y + Math.round(h * 0.28));
      gfx.strokePath();
    }
  }

  /**
   * Apply 1 hit to a standard (non-D20) brick.
   * @returns {{ destroyed: boolean }}
   */
  damageBrick(brick) {
    if (!brick.alive) return { destroyed: false };
    brick.hp -= 1;
    if (brick.hp <= 0) {
      this.destroyBrick(brick);
      return { destroyed: true };
    }
    this.drawBrick(brick, 0);
    this.spawnHitSparks(brick.rect.cx, brick.rect.cy, brick.style.particle, 5);
    return { destroyed: false };
  }

  /**
   * Immediately shatter any brick (including D20 brick after passing check).
   */
  destroyBrick(brick, extraCelebration = false) {
    if (!brick.alive) return;
    brick.alive = false;
    brick.gfx.clear();
    if (brick.sprite) {
      brick.sprite.setVisible(false);
    }
    if (brick.label) {
      brick.label.setVisible(false);
    }
    this.spawnHitSparks(
      brick.rect.cx,
      brick.rect.cy,
      extraCelebration ? 0xfde047 : brick.style.particle,
      extraCelebration ? 18 : 10
    );
  }

  spawnHitSparks(x, y, color, count) {
    for (let i = 0; i < count; i++) {
      const size = Phaser.Math.Between(3, 6);
      const p = this.scene.add.rectangle(x, y, size, size, color).setDepth(35);
      const angle = Phaser.Math.FloatBetween(0, Math.PI * 2);
      const dist = Phaser.Math.FloatBetween(18, 56);
      this.scene.tweens.add({
        targets: p,
        x: x + Math.cos(angle) * dist,
        y: y + Math.sin(angle) * dist + 14,
        alpha: 0,
        scaleX: 0.4,
        scaleY: 0.4,
        duration: Phaser.Math.Between(240, 440),
        ease: 'Quad.easeOut',
        onComplete: () => p.destroy(),
      });
    }
  }

  getRemainingCount() {
    let count = 0;
    for (const b of this.bricks) {
      if (b.alive) count++;
    }
    return count;
  }

  update(dtSec) {
    this.pulseTime += dtSec * 3.6;
    const pulse = (Math.sin(this.pulseTime) + 1) * 0.5;
    for (const b of this.bricks) {
      if (!b.alive) continue;
      if (b.isD20) {
        this.drawBrick(b, pulse);
        if (b.label) {
          b.label.setScale(1 + pulse * 0.08);
        }
      } else if (b.bonus) {
        this.drawBrick(b, pulse);
      }
    }
  }
}
