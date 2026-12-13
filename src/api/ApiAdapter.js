/**
 * Backend integration contract for Bitrix seasonal ratings (infoblocks).
 * In Stage 1 we use LocalMockAdapter; in Stage 2 we plug in BitrixApiAdapter
 * pointing at api-base with auth-token & season-id.
 */
export class LocalMockAdapter {
  /**
   * @param {{ authToken?: string, apiBase?: string, seasonId?: string, userName?: string }} config
   */
  constructor(config = {}) {
    this.authToken = (config.authToken || '').trim();
    this.apiBase = (config.apiBase || '').trim();
    this.seasonId = (config.seasonId || '2026-spring').trim();
    this.userName = (config.userName || '').trim();
    this.storageKey = `dicefest_arkanoid_best_${this.seasonId}`;
  }

  setAuth({ authToken = '', userName = '' } = {}) {
    this.authToken = (authToken || '').trim();
    if (userName) {
      this.userName = userName.trim();
    }
  }

  isAuthorized() {
    return this.authToken.length > 0;
  }

  getContext() {
    return {
      authorized: this.isAuthorized(),
      seasonId: this.seasonId,
      userName: this.userName || (this.isAuthorized() ? 'Игрок Dicefest' : 'Гость'),
      bestScore: this.getLocalBestScore(),
    };
  }

  getLocalBestScore() {
    try {
      const raw = window.localStorage.getItem(this.storageKey);
      return raw ? Math.max(0, parseInt(raw, 10) || 0) : 0;
    } catch (_err) {
      return 0;
    }
  }

  /**
   * Returns seasonal leaderboard rows (mocked locally until Bitrix infoblock API is wired).
   */
  getLeaderboard() {
    const mockPlayers = [
      { name: 'Мастер Кубов', score: 2680, level: 7, skinName: 'Босс Молокосос' },
      { name: 'Агриколов PRO', score: 1940, level: 6, skinName: 'Сергей' },
      { name: 'Наташа d20', score: 1420, level: 5, skinName: 'Алина' },
      { name: 'Кирилл Крит', score: 960, level: 4, skinName: 'Перс #2' },
      { name: 'Лена Мипл', score: 610, level: 3, skinName: 'Вова' },
      { name: 'Новичок Феста', score: 310, level: 2, skinName: 'Вова' },
    ];

    const best = this.getLocalBestScore();
    const ctx = this.getContext();
    const rows = mockPlayers.map((p) => ({ ...p, isCurrentUser: false }));

    if (best > 0) {
      rows.push({
        name: ctx.authorized ? ctx.userName : `${ctx.userName} (локально)`,
        score: best,
        level: Math.max(1, Math.floor(best / 350) + 1),
        skinName: 'Вы',
        isCurrentUser: true,
        isGuestLocal: !ctx.authorized,
      });
    }

    rows.sort((a, b) => b.score - a.score);
    return rows.map((row, idx) => ({ ...row, rank: idx + 1 }));
  }

  /**
   * Persist best score locally and return a Bitrix-ready result payload.
   * @param {{ score: number, level: number, durationMs: number, stats: object }} payload
   */
  async submitRun(payload) {
    const prevBest = this.getLocalBestScore();
    const isNewBest = payload.score > prevBest;
    const bestScore = Math.max(prevBest, payload.score);

    try {
      window.localStorage.setItem(this.storageKey, String(bestScore));
    } catch (_err) {
      // Ignore storage quota / privacy mode errors
    }

    return {
      savedToServer: false, // Will become true with BitrixApiAdapter
      authorized: this.isAuthorized(),
      seasonId: this.seasonId,
      bestScore,
      isNewBest,
      pendingServerPayload: {
        seasonId: this.seasonId,
        score: payload.score,
        level: payload.level,
        durationMs: payload.durationMs,
        stats: payload.stats,
      },
    };
  }
}
