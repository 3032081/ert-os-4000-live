import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { STATES, createCheckAndRunFSM } = require('./check-and-run.js');

test('happy path: all electrodes good -> CHECKING -> SCANNING -> DONE', async () => {
  let scans = 0;
  const fsm = createCheckAndRunFSM({
    poorThresholdKOhm: 10,
    runContactCheck: async () => ({
      stakes: [{ id: 1, kOhm: 2.1 }, { id: 2, kOhm: 4.5 }, { id: 3, kOhm: 8.9 }]
    }),
    startSurveyScan: async () => { scans++; }
  });
  const snap = await fsm.start();
  assert.equal(snap.state, STATES.DONE);
  assert.equal(scans, 1);
  assert.deepEqual(snap.history, [STATES.IDLE, STATES.CHECKING, STATES.SCANNING, STATES.DONE]);
});

test('stops at ASK_POOR_STAKES when any electrode is poor, and runs only after explicit user confirmation', async () => {
  let scans = 0;
  const fsm = createCheckAndRunFSM({
    poorThresholdKOhm: 10,
    runContactCheck: async () => ({
      stakes: [{ id: 1, kOhm: 2.0 }, { id: 5, kOhm: 24.7 }, { id: 9, kOhm: Infinity, open: true }]
    }),
    startSurveyScan: async () => { scans++; }
  });
  const ask = await fsm.start();
  assert.equal(ask.state, STATES.ASK_POOR_STAKES);
  assert.equal(ask.poorStakes.length, 2);
  assert.equal(scans, 0, 'scan must NOT start automatically with poor stakes');

  const done = await fsm.confirmContinueWithPoorStakes();
  assert.equal(done.state, STATES.DONE);
  assert.equal(scans, 1);
});

test('refuses to start or continue when FAULT_LATCHED is active and NEVER clears it', async () => {
  let faultLatched = true;
  let checks = 0;
  let scans = 0;
  const fsm = createCheckAndRunFSM({
    isFaultLatched: () => faultLatched,
    runContactCheck: async () => { checks++; return { stakes: [] }; },
    startSurveyScan: async () => { scans++; }
  });
  const blocked = await fsm.start();
  assert.equal(blocked.state, STATES.BLOCKED_FAULT);
  assert.equal(faultLatched, true, 'FSM must NEVER clear FAULT_LATCHED');
  assert.equal(checks, 0);
  assert.equal(scans, 0);

  // Fault latching while waiting at ASK_POOR_STAKES blocks confirmContinueWithPoorStakes too
  faultLatched = false;
  const fsm2 = createCheckAndRunFSM({
    isFaultLatched: () => faultLatched,
    runContactCheck: async () => ({ stakes: [{ id: 3, kOhm: 30 }] }),
    startSurveyScan: async () => { scans++; }
  });
  const ask = await fsm2.start();
  assert.equal(ask.state, STATES.ASK_POOR_STAKES);
  faultLatched = true;
  const blocked2 = await fsm2.confirmContinueWithPoorStakes();
  assert.equal(blocked2.state, STATES.BLOCKED_FAULT);
  assert.equal(scans, 0);
  assert.equal(faultLatched, true);
});

test('blocks when operational mode requires device and device is disconnected', async () => {
  let checks = 0;
  const fsm = createCheckAndRunFSM({
    isDeviceRequired: () => true,
    isDeviceConnected: () => false,
    runContactCheck: async () => { checks++; return { stakes: [] }; }
  });
  const snap = await fsm.start();
  assert.equal(snap.state, STATES.BLOCKED_NO_DEVICE);
  assert.equal(checks, 0);
});

test('abort() stops immediately during CHECKING, ASK_POOR_STAKES, and SCANNING', async () => {
  // 1. Abort during CHECKING (late promise resolution must NOT start scan)
  let resolveCheck;
  let scans = 0;
  const fsm1 = createCheckAndRunFSM({
    runContactCheck: () => new Promise(r => { resolveCheck = r; }),
    startSurveyScan: async () => { scans++; }
  });
  const p1 = fsm1.start();
  assert.equal(fsm1.getSnapshot().state, STATES.CHECKING);
  fsm1.abort('User clicked stop during check');
  assert.equal(fsm1.getSnapshot().state, STATES.ABORTED);
  resolveCheck({ stakes: [{ id: 1, kOhm: 1.0 }] });
  await p1;
  assert.equal(fsm1.getSnapshot().state, STATES.ABORTED);
  assert.equal(scans, 0);

  // 2. Abort during ASK_POOR_STAKES
  const fsm2 = createCheckAndRunFSM({
    runContactCheck: async () => ({ stakes: [{ id: 2, kOhm: 40 }] })
  });
  await fsm2.start();
  assert.equal(fsm2.getSnapshot().state, STATES.ASK_POOR_STAKES);
  fsm2.abort();
  assert.equal(fsm2.getSnapshot().state, STATES.ABORTED);

  // 3. Abort during SCANNING triggers stopSurveyScan and ignores late completion
  let resolveScan;
  let stopped = 0;
  const fsm3 = createCheckAndRunFSM({
    runContactCheck: async () => ({ stakes: [{ id: 1, kOhm: 2.0 }] }),
    startSurveyScan: () => new Promise(r => { resolveScan = r; }),
    stopSurveyScan: () => { stopped++; }
  });
  const p3 = fsm3.start();
  await new Promise(r => setTimeout(r, 10));
  assert.equal(fsm3.getSnapshot().state, STATES.SCANNING);
  fsm3.abort('Emergency stop');
  assert.equal(fsm3.getSnapshot().state, STATES.ABORTED);
  assert.equal(stopped, 1);
  resolveScan();
  await p3;
  assert.equal(fsm3.getSnapshot().state, STATES.ABORTED);
});
