// Standalone zero-dependency hysteresis auto-quality controller for ERT OS 4000 GROUND WebGL2 renderer (Item 10).
// Drops quickly on slow frames (>55 ms for 2 consecutive frames), rises slowly on sustained fast frames (<20 ms for 10 consecutive frames + cooldown).

(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.ERTAutoQuality = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const TIERS = Object.freeze([
    Object.freeze({ id: 'light', scale: 0.65, fast: 2, labelAr: 'خفيف', labelEn: 'Light' }),
    Object.freeze({ id: 'med',   scale: 0.85, fast: 1, labelAr: 'متوسط', labelEn: 'Medium' }),
    Object.freeze({ id: 'high',  scale: 1.00, fast: 0, labelAr: 'عالٍ', labelEn: 'High' })
  ]);

  const TIER_IDX = { light: 0, med: 1, high: 2 };

  const DEFAULTS = Object.freeze({
    initialTier: 'high',
    downThresholdMs: 55,
    downFrames: 2,
    upThresholdMs: 20,
    upEmaCeilingMs: 22,
    upFrames: 10,
    cooldownFrames: 8,
    emaAlpha: 0.25,
    maxValidFrameMs: 2000
  });

  function createAutoQuality(userOpts) {
    const cfg = Object.assign({}, DEFAULTS, userOpts || {});
    let manual = 'auto';
    let idx = TIER_IDX[cfg.initialTier] ?? 2;
    let emaMs = null;
    let slowStreak = 0;
    let fastStreak = 0;
    let cooldown = 0;
    let frameCount = 0;
    let transitions = [];

    function tierObj(i) {
      return TIERS[Math.max(0, Math.min(TIERS.length - 1, i))];
    }

    function setManual(mode) {
      if (mode === 'auto' || Object.prototype.hasOwnProperty.call(TIER_IDX, mode)) {
        manual = mode;
        if (mode !== 'auto') {
          idx = TIER_IDX[mode];
          slowStreak = 0;
          fastStreak = 0;
          cooldown = 0;
        }
      }
      return getState();
    }

    function reset(initialTier) {
      manual = 'auto';
      idx = TIER_IDX[initialTier || cfg.initialTier] ?? 2;
      emaMs = null;
      slowStreak = 0;
      fastStreak = 0;
      cooldown = 0;
      frameCount = 0;
      transitions = [];
      return getState();
    }

    function pushFrame(rawMs) {
      if (typeof rawMs !== 'number' || !Number.isFinite(rawMs) || rawMs < 0) {
        return { changed: false, state: getState() };
      }
      const ms = Math.min(rawMs, cfg.maxValidFrameMs);
      frameCount++;
      emaMs = emaMs === null ? ms : emaMs + cfg.emaAlpha * (ms - emaMs);

      if (manual !== 'auto') {
        return { changed: false, state: getState() };
      }

      const cooling = cooldown > 0;
      if (cooling) cooldown--;

      // Fast downgrade path (never blocked by upgrade cooldown)
      if (ms > cfg.downThresholdMs) {
        slowStreak++;
        fastStreak = 0;
        if (slowStreak >= cfg.downFrames && idx > 0) {
          const from = tierObj(idx).id;
          idx--;
          const to = tierObj(idx).id;
          slowStreak = 0;
          fastStreak = 0;
          cooldown = cfg.cooldownFrames;
          const ev = { frame: frameCount, from, to, dir: 'down', ms: +ms.toFixed(2), emaMs: +emaMs.toFixed(2) };
          transitions.push(ev);
          return { changed: true, event: ev, state: getState() };
        }
        return { changed: false, state: getState() };
      }

      // Not slow -> reset slow streak
      slowStreak = 0;

      // Slow upgrade path (requires full cooldown elapsed and sustained fast frames + low EMA)
      if (!cooling && ms < cfg.upThresholdMs && emaMs < cfg.upEmaCeilingMs) {
        fastStreak++;
        if (fastStreak >= cfg.upFrames && idx < TIERS.length - 1) {
          const from = tierObj(idx).id;
          idx++;
          const to = tierObj(idx).id;
          fastStreak = 0;
          cooldown = cfg.cooldownFrames;
          const ev = { frame: frameCount, from, to, dir: 'up', ms: +ms.toFixed(2), emaMs: +emaMs.toFixed(2) };
          transitions.push(ev);
          return { changed: true, event: ev, state: getState() };
        }
      } else {
        fastStreak = 0;
      }

      return { changed: false, state: getState() };
    }

    function getState() {
      const t = tierObj(idx);
      return {
        mode: manual,
        tier: t.id,
        scale: t.scale,
        fast: t.fast,
        labelAr: t.labelAr,
        emaMs: emaMs === null ? 0 : +emaMs.toFixed(2),
        slowStreak,
        fastStreak,
        cooldown,
        frameCount,
        transitions: transitions.slice()
      };
    }

    return { pushFrame, setManual, reset, getState, TIERS };
  }

  return { TIERS, DEFAULTS, createAutoQuality };
});
