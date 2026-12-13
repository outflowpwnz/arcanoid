import { BRICK_LAYOUT } from './config.js';

/**
 * Generates endless vertical Arkanoid wave layouts designed for classic
 * "breakout pockets, side chimneys, and roof ricochet" combos.
 * Invariant: EVERY map has exactly ONE unique D20 block (type 4).
 */
export class LevelGenerator {
  /**
   * @param {number} level - 1-based level index
   * @returns {Array<{col: number, row: number, type: 1|2|3|4}>}
   */
  static generate(level) {
    const cols = BRICK_LAYOUT.cols; // 8
    const patternIdx = (level - 1) % 6;
    const tierBoost = Math.floor((level - 1) / 3); // Gradually upgrades armor on repeated cycles

    const cells = this.buildPattern(patternIdx, cols, level, tierBoost);

    // Place EXACTLY ONE unique D20 block (type 4) in an interesting reachable spot
    const preferredD20 = cells.filter(
      (cell) => cell.col >= 2 && cell.col <= cols - 3 && cell.row >= 1 && cell.row <= 4
    );
    const d20Pool = preferredD20.length > 0 ? preferredD20 : cells;
    const d20Cell = d20Pool[Math.floor(Math.random() * d20Pool.length)];
    d20Cell.type = 4;

    const specials = [d20Cell];

    // Helper: pick an unused normal cell spaced away from existing special blocks
    const placeBonus = (bonusType, preferFn) => {
      const isSpaced = (cell, minDist) =>
        specials.every((sp) => Math.abs(sp.col - cell.col) + Math.abs(sp.row - cell.row) >= minDist);

      const candidates = cells.filter((c) => c.type <= 3);
      let pool = candidates.filter((c) => preferFn(c) && isSpaced(c, 2));
      if (pool.length === 0) pool = candidates.filter((c) => isSpaced(c, 2));
      if (pool.length === 0) pool = candidates;
      if (pool.length === 0) return;

      const chosen = pool[Math.floor(Math.random() * pool.length)];
      chosen.type = bonusType;
      specials.push(chosen);
    };

    // Smart wave bonus distribution:
    // - Level 1: 1 Multiball (+d20), 0 Wide Paddle (paddle already wide at 100px)
    // - Levels 2-3: 1 Multiball + 1 Wide Paddle
    // - Levels 4+: 1-2 Multiball (35% for 2nd) + 1-2 Wide Paddle (45% for 2nd)
    const multiballCount = level >= 4 && Math.random() < 0.35 ? 2 : 1;
    const widePaddleCount =
      level === 1 ? 0 : level >= 4 && Math.random() < 0.45 ? 2 : 1;

    for (let i = 0; i < multiballCount; i++) {
      // Multiball rewards reaching mid/upper tiers & pockets
      placeBonus(5, (c) => c.row <= 3);
    }
    for (let i = 0; i < widePaddleCount; i++) {
      // Wide paddle sits in reachable mid/lower zones for tactical pickup
      placeBonus(6, (c) => c.row >= 2);
    }

    return cells;
  }

  static clampType(t) {
    return Math.max(1, Math.min(3, t));
  }

  /**
   * 6 curated breakout architectures with deliberate weak-spot entries,
   * side channels, interior pockets, and horizontal ricochet corridors.
   */
  static buildPattern(patternIdx, cols, level, tierBoost) {
    const cells = [];
    const armor = this.clampType(2 + (level >= 3 ? 1 : 0)); // 2-HP early, 3-HP from wave 3+
    const heavy = this.clampType(2 + (level >= 2 ? 1 : 0));
    const soft = tierBoost >= 2 ? 2 : 1;

    const add = (row, col, type) => {
      if (col < 0 || col >= cols) return;
      cells.push({ row, col, type: this.clampType(type) });
    };

    switch (patternIdx) {
      case 0: {
        // 1. "Боковые дымоходы" (Side Chimneys -> Roof Ricochet)
        // Open side channels (col 0 & 7 on bottom rows) + soft roof core above armored shelf!
        // Launching d20 along the left/right wall sends it straight onto the roof for chaos.
        for (let c = 1; c <= 6; c++) add(0, c, soft);
        for (let c = 1; c <= 6; c++) add(1, c, c === 1 || c === 6 ? 1 : soft);
        for (let c = 1; c <= 6; c++) add(2, c, c === 3 || c === 4 ? 1 : 2);
        // Armored lower shelf with soft side gates
        for (let c = 1; c <= 6; c++) add(4, c, c === 3 || c === 4 ? 1 : armor);
        for (let c = 2; c <= 5; c++) add(5, c, soft);
        break;
      }

      case 1: {
        // 2. "Карман-бутылка" (Central Funnel Pocket)
        // Solid outer walls trap the ball inside a hollow chamber full of fragile bricks!
        for (let c = 0; c < cols; c++) add(0, c, heavy);
        for (let r = 1; r <= 5; r++) {
          add(r, 0, armor);
          add(r, cols - 1, armor);
        }
        // Soft treasure cluster inside the chamber
        for (let r = 1; r <= 3; r++) {
          for (let c = 2; c <= 5; c++) {
            add(r, c, r === 2 && (c === 3 || c === 4) ? 2 : 1);
          }
        }
        // Bottom bottleneck with 2-wide soft plug in center (cols 3 & 4)
        for (let c = 1; c <= 6; c++) {
          add(5, c, c === 3 || c === 4 ? 1 : heavy);
        }
        break;
      }

      case 2: {
        // 3. "Этажи-пинбол" (Horizontal Ricochet Corridors)
        // Wide empty corridors between horizontal shelves — bounce ball inside a floor and watch it sweep!
        for (let c = 0; c < cols; c++) add(0, c, c === 0 || c === 7 ? 1 : heavy);
        for (let c = 1; c <= 6; c++) add(1, c, soft);
        // Row 2 is an open horizontal pinball tunnel!
        for (let c = 0; c < cols; c++) add(3, c, c === 3 || c === 4 ? 1 : armor);
        for (let c = 0; c < cols; c++) add(4, c, c === 0 || c === 7 ? 1 : soft);
        // Row 5 is another open corridor!
        for (let c = 1; c <= 6; c++) add(6, c, c === 2 || c === 5 ? 1 : 2);
        break;
      }

      case 3: {
        // 4. "Две камеры" (Twin Pinball Chambers)
        // Central armored divider splits the map into left & right chambers with narrow bottom entries.
        for (let r = 0; r <= 5; r++) {
          add(r, 3, r === 0 ? 1 : heavy);
          add(r, 4, r === 0 ? 1 : heavy);
        }
        // Left & right soft interiors
        for (let r = 0; r <= 3; r++) {
          add(r, 0, r === 3 ? armor : 1);
          add(r, 1, soft);
          add(r, 2, r === 1 ? 2 : 1);

          add(r, 5, r === 1 ? 2 : 1);
          add(r, 6, soft);
          add(r, 7, r === 3 ? armor : 1);
        }
        // Bottom doors into left/right chambers (col 1 & col 6 are soft 1-HP entry gates)
        add(5, 0, armor);
        add(5, 1, 1);
        add(5, 2, armor);
        add(5, 5, armor);
        add(5, 6, 1);
        add(5, 7, armor);
        break;
      }

      case 4: {
        // 5. "Цитадель" (Armored Ring with Hollow Pinball Core)
        // Break one weak corner brick to unleash the d20 inside the soft inner core!
        for (let c = 1; c <= 6; c++) add(0, c, heavy);
        for (let c = 1; c <= 6; c++) add(5, c, c === 1 || c === 6 ? 1 : armor);
        for (let r = 1; r <= 4; r++) {
          add(r, 1, r === 2 ? 1 : armor);
          add(r, 6, r === 2 ? 1 : armor);
        }
        // Soft inner core with small air gaps for rapid bounces
        for (let r = 1; r <= 4; r++) {
          for (let c = 2; c <= 5; c++) {
            if ((r === 2 || r === 3) && (c === 2 || c === 5)) continue;
            add(r, c, (r + c) % 2 === 0 ? 1 : soft);
          }
        }
        // Side bumper bricks outside citadel
        add(2, 0, 1);
        add(3, 0, 2);
        add(2, 7, 1);
        add(3, 7, 2);
        break;
      }

      default: {
        // 6. "Крыша-каскад" (Roof Cascade & Side Pockets)
        // Staggered diagonal ramps funnel the d20 up behind the top rows!
        for (let c = 0; c < cols; c++) add(0, c, c === 0 || c === 7 ? 1 : soft);
        for (let c = 0; c < cols; c++) add(1, c, (c % 2 === 0) ? 2 : 1);
        for (let c = 1; c <= 6; c++) add(3, c, c === 1 || c === 6 ? 1 : armor);
        for (let c = 2; c <= 5; c++) add(4, c, soft);
        for (let c = 0; c < cols; c++) {
          if (c === 3 || c === 4) continue; // Center vertical tunnel straight to middle!
          add(6, c, c === 2 || c === 5 ? heavy : 2);
        }
        break;
      }
    }

    // Extra row of tricky bricks on high waves (level >= 4) while preserving channels
    if (level >= 4 && patternIdx !== 2) {
      for (let c = 2; c <= 5; c++) {
        if (!cells.some((b) => b.row === 6 && b.col === c)) {
          add(6, c, c === 3 || c === 4 ? 1 : heavy);
        }
      }
    }

    return cells;
  }
}
