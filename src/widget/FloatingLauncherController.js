const CORNER_STORAGE_KEY = 'dicefest_arkanoid_launcher_corner';
const VALID_CORNERS = ['top-left', 'top-right', 'bottom-left', 'bottom-right'];

/**
 * Controls the floating pixel-art Arkanoid launcher button.
 * Supports smooth pointer dragging + flick/throw inertia snapping to any of the 4 viewport corners,
 * while cleanly distinguishing taps/clicks (to expand the game) from drags.
 */
export class FloatingLauncherController {
  /**
   * @param {HTMLElement} buttonEl
   * @param {{ onActivate: () => void, initialCorner?: string, margin?: number }} options
   */
  constructor(buttonEl, { onActivate, initialCorner = '', margin = 16 } = {}) {
    this.el = buttonEl;
    this.onActivate = onActivate;
    this.margin = margin;
    this.corner = this.loadCorner(initialCorner);

    this.x = 0;
    this.y = 0;
    this.dragging = false;
    this.moved = false;
    this.pointerId = null;
    this.startPointerX = 0;
    this.startPointerY = 0;
    this.startElX = 0;
    this.startElY = 0;
    this.samples = [];

    this._onPointerDown = (e) => this.handlePointerDown(e);
    this._onPointerMove = (e) => this.handlePointerMove(e);
    this._onPointerUp = (e) => this.handlePointerUp(e);
    this._onResize = () => this.snapToCorner(this.corner, false);
    this._onKeyDown = (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        if (typeof this.onActivate === 'function') this.onActivate();
      }
    };

    this.bind();
    this.snapToCorner(this.corner, false);
  }

  loadCorner(preferred) {
    if (VALID_CORNERS.includes(preferred)) return preferred;
    try {
      const saved = window.localStorage.getItem(CORNER_STORAGE_KEY);
      if (saved && VALID_CORNERS.includes(saved)) return saved;
    } catch (_err) {
      // Ignore storage access errors
    }
    return 'bottom-right';
  }

  saveCorner(corner) {
    try {
      window.localStorage.setItem(CORNER_STORAGE_KEY, corner);
    } catch (_err) {
      // Ignore storage write errors
    }
  }

  bind() {
    this.el.addEventListener('pointerdown', this._onPointerDown);
    this.el.addEventListener('pointermove', this._onPointerMove);
    this.el.addEventListener('pointerup', this._onPointerUp);
    this.el.addEventListener('pointercancel', this._onPointerUp);
    this.el.addEventListener('keydown', this._onKeyDown);
    window.addEventListener('resize', this._onResize);
  }

  destroy() {
    this.el.removeEventListener('pointerdown', this._onPointerDown);
    this.el.removeEventListener('pointermove', this._onPointerMove);
    this.el.removeEventListener('pointerup', this._onPointerUp);
    this.el.removeEventListener('pointercancel', this._onPointerUp);
    this.el.removeEventListener('keydown', this._onKeyDown);
    window.removeEventListener('resize', this._onResize);
  }

  getMetrics() {
    const vw = Math.max(240, window.innerWidth || document.documentElement.clientWidth || 390);
    const vh = Math.max(240, window.innerHeight || document.documentElement.clientHeight || 680);
    const w = this.el.offsetWidth || 68;
    const h = this.el.offsetHeight || 68;
    const m = this.margin;
    return {
      vw,
      vh,
      w,
      h,
      minX: m,
      maxX: Math.max(m, vw - w - m),
      minY: m,
      maxY: Math.max(m, vh - h - m),
    };
  }

  getCornerCoords(corner) {
    const { minX, maxX, minY, maxY } = this.getMetrics();
    switch (corner) {
      case 'top-left':
        return { x: minX, y: minY };
      case 'top-right':
        return { x: maxX, y: minY };
      case 'bottom-left':
        return { x: minX, y: maxY };
      case 'bottom-right':
      default:
        return { x: maxX, y: maxY };
    }
  }

  applyPosition(x, y, animate = false) {
    this.x = x;
    this.y = y;
    this.el.classList.toggle('snapping', animate);
    this.el.style.transform = `translate3d(${Math.round(x)}px, ${Math.round(y)}px, 0)`;
  }

  snapToCorner(corner, animate = true) {
    const valid = VALID_CORNERS.includes(corner) ? corner : 'bottom-right';
    this.corner = valid;
    this.el.dataset.corner = valid;
    this.saveCorner(valid);
    const coords = this.getCornerCoords(valid);
    this.applyPosition(coords.x, coords.y, animate);
  }

  handlePointerDown(evt) {
    if (evt.button !== undefined && evt.button !== 0) return;
    this.dragging = true;
    this.moved = false;
    this.pointerId = evt.pointerId;
    this.startPointerX = evt.clientX;
    this.startPointerY = evt.clientY;
    this.startElX = this.x;
    this.startElY = this.y;
    this.samples = [{ x: evt.clientX, y: evt.clientY, t: performance.now() }];

    this.el.classList.remove('snapping');
    this.el.classList.add('dragging');
    try {
      this.el.setPointerCapture(evt.pointerId);
    } catch (_err) {
      // Synthetic pointer events in tests may skip capture
    }
  }

  handlePointerMove(evt) {
    if (!this.dragging) return;
    if (this.pointerId !== null && evt.pointerId !== this.pointerId) return;

    const dx = evt.clientX - this.startPointerX;
    const dy = evt.clientY - this.startPointerY;
    if (!this.moved && Math.hypot(dx, dy) > 8) {
      this.moved = true;
    }
    if (!this.moved) return;

    evt.preventDefault();
    const { minX, maxX, minY, maxY } = this.getMetrics();
    const nx = Math.max(minX - 6, Math.min(maxX + 6, this.startElX + dx));
    const ny = Math.max(minY - 6, Math.min(maxY + 6, this.startElY + dy));
    this.applyPosition(nx, ny, false);

    const now = performance.now();
    this.samples.push({ x: evt.clientX, y: evt.clientY, t: now });
    while (this.samples.length > 2 && now - this.samples[0].t > 100) {
      this.samples.shift();
    }
  }

  handlePointerUp(evt) {
    if (!this.dragging) return;
    if (this.pointerId !== null && evt.pointerId !== this.pointerId) return;

    this.dragging = false;
    this.el.classList.remove('dragging');
    try {
      if (this.pointerId !== null) this.el.releasePointerCapture(this.pointerId);
    } catch (_err) {
      // Ignore release errors
    }
    this.pointerId = null;

    if (!this.moved) {
      // Clean tap / click -> open the Arkanoid overlay!
      if (typeof this.onActivate === 'function') {
        this.onActivate();
      }
      return;
    }

    // Compute flick/throw velocity (px/ms) for natural 4-corner flinging
    let vx = 0;
    let vy = 0;
    if (this.samples.length >= 2) {
      const first = this.samples[0];
      const last = this.samples[this.samples.length - 1];
      const dt = Math.max(12, last.t - first.t);
      vx = (last.x - first.x) / dt;
      vy = (last.y - first.y) / dt;
    }

    const { vw, vh, w, h } = this.getMetrics();
    // Project center forward with throw inertia (~240ms)
    const projCx = this.x + w / 2 + vx * 240;
    const projCy = this.y + h / 2 + vy * 240;

    const isRight = projCx >= vw / 2;
    const isBottom = projCy >= vh / 2;
    const targetCorner = `${isBottom ? 'bottom' : 'top'}-${isRight ? 'right' : 'left'}`;
    this.snapToCorner(targetCorner, true);
  }
}
