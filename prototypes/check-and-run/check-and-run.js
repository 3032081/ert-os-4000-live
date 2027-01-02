// Standalone zero-dependency FSM for ERT OS 4000 one-click "Check Electrodes then Run Scan" (Item 12).
// Safety invariants:
// - NEVER clears FAULT_LATCHED. Refuses to start or continue whenever isFaultLatched() is true.
// - Stops at ASK_POOR_STAKES and asks the operator when any electrode exceeds poorThresholdKOhm.
// - Can be aborted immediately at any moment (CHECKING, ASK_POOR_STAKES, SCANNING) with stale-promise guards.

(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.ERTCheckAndRun = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const STATES = Object.freeze({
    IDLE: 'IDLE',
    CHECKING: 'CHECKING',
    ASK_POOR_STAKES: 'ASK_POOR_STAKES',
    SCANNING: 'SCANNING',
    DONE: 'DONE',
    ABORTED: 'ABORTED',
    BLOCKED_FAULT: 'BLOCKED_FAULT',
    BLOCKED_NO_DEVICE: 'BLOCKED_NO_DEVICE'
  });

  function createCheckAndRunFSM(deps) {
    const d = deps || {};
    const poorThresholdKOhm = Number.isFinite(d.poorThresholdKOhm) ? d.poorThresholdKOhm : 10;
    const isFaultLatched = typeof d.isFaultLatched === 'function' ? d.isFaultLatched : () => false;
    const isDeviceRequired = typeof d.isDeviceRequired === 'function' ? d.isDeviceRequired : () => false;
    const isDeviceConnected = typeof d.isDeviceConnected === 'function' ? d.isDeviceConnected : () => true;
    const runContactCheck = typeof d.runContactCheck === 'function'
      ? d.runContactCheck
      : async () => ({ stakes: [] });
    const startSurveyScan = typeof d.startSurveyScan === 'function'
      ? d.startSurveyScan
      : async () => ({ ok: true });
    const stopSurveyScan = typeof d.stopSurveyScan === 'function' ? d.stopSurveyScan : () => {};
    const onStateChange = typeof d.onStateChange === 'function' ? d.onStateChange : () => {};

    let state = STATES.IDLE;
    let poorStakes = [];
    let lastReason = '';
    let gen = 0;
    let ac = null;
    const history = [STATES.IDLE];

    function transition(next, reason = '') {
      state = next;
      lastReason = reason;
      history.push(next);
      onStateChange(getSnapshot());
      return getSnapshot();
    }

    function getSnapshot() {
      return {
        state,
        poorStakes: poorStakes.slice(),
        reason: lastReason,
        history: history.slice()
      };
    }

    function checkGuards() {
      if (isFaultLatched()) {
        poorStakes = [];
        return transition(STATES.BLOCKED_FAULT, 'FAULT_LATCHED active; manual clearance required');
      }
      if (isDeviceRequired() && !isDeviceConnected()) {
        poorStakes = [];
        return transition(STATES.BLOCKED_NO_DEVICE, 'Device not connected in operational mode');
      }
      return null;
    }

    async function beginScan(myGen) {
      if (myGen !== gen) return getSnapshot();
      const blocked = checkGuards();
      if (blocked) return blocked;
      transition(STATES.SCANNING, 'Starting survey scan');
      try {
        await startSurveyScan(ac ? ac.signal : undefined);
      } catch (err) {
        if (myGen !== gen) return getSnapshot();
        if (isFaultLatched()) return transition(STATES.BLOCKED_FAULT, 'FAULT_LATCHED during scan');
        return transition(STATES.ABORTED, String((err && err.message) || err || 'Scan error'));
      }
      if (myGen !== gen) return getSnapshot();
      if (isFaultLatched()) return transition(STATES.BLOCKED_FAULT, 'FAULT_LATCHED after scan');
      return transition(STATES.DONE, 'Scan completed');
    }

    async function start() {
      if (state === STATES.CHECKING || state === STATES.SCANNING) {
        return getSnapshot();
      }
      const blocked = checkGuards();
      if (blocked) return blocked;

      gen++;
      const myGen = gen;
      ac = typeof AbortController === 'function' ? new AbortController() : null;
      poorStakes = [];
      transition(STATES.CHECKING, 'Running electrode contact check');

      let res;
      try {
        res = await runContactCheck(ac ? ac.signal : undefined);
      } catch (err) {
        if (myGen !== gen) return getSnapshot();
        if (isFaultLatched()) return transition(STATES.BLOCKED_FAULT, 'FAULT_LATCHED during check');
        return transition(STATES.ABORTED, String((err && err.message) || err || 'Contact check failed'));
      }
      if (myGen !== gen) return getSnapshot();
      if (isFaultLatched()) return transition(STATES.BLOCKED_FAULT, 'FAULT_LATCHED after check');

      const stakes = Array.isArray(res && res.stakes) ? res.stakes : [];
      const limit = Number.isFinite(res && res.thresholdKOhm) ? res.thresholdKOhm : poorThresholdKOhm;
      const bad = stakes.filter((s) => !s || !Number.isFinite(s.kOhm) || s.kOhm > limit || s.open === true);
      if (bad.length > 0) {
        poorStakes = bad;
        return transition(STATES.ASK_POOR_STAKES, `${bad.length} poor electrode(s) detected`);
      }

      return await beginScan(myGen);
    }

    async function confirmContinueWithPoorStakes() {
      if (state !== STATES.ASK_POOR_STAKES) return getSnapshot();
      const myGen = gen;
      return await beginScan(myGen);
    }

    async function recheck() {
      if (state !== STATES.ASK_POOR_STAKES) return getSnapshot();
      return await start();
    }

    function abort(reason = 'Aborted by operator') {
      if (state !== STATES.CHECKING && state !== STATES.ASK_POOR_STAKES && state !== STATES.SCANNING) {
        return getSnapshot();
      }
      gen++;
      const wasScanning = state === STATES.SCANNING;
      if (ac) {
        try { ac.abort(); } catch (_) {}
        ac = null;
      }
      if (wasScanning) {
        try { stopSurveyScan(); } catch (_) {}
      }
      return transition(STATES.ABORTED, reason);
    }

    function reset() {
      if (state === STATES.CHECKING || state === STATES.SCANNING) abort('Reset requested');
      poorStakes = [];
      return transition(STATES.IDLE, 'Reset to idle');
    }

    return {
      STATES,
      start,
      confirmContinueWithPoorStakes,
      recheck,
      abort,
      reset,
      getSnapshot
    };
  }

  return { STATES, createCheckAndRunFSM };
});
