import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { createAutoQuality } = require('./auto-quality.js');

test('fast frames stay high with zero transitions', () => {
  const q = createAutoQuality({ initialTier: 'high' });
  for (let i = 0; i < 60; i++) q.pushFrame(12);
  const st = q.getState();
  assert.equal(st.tier, 'high');
  assert.equal(st.transitions.length, 0);
});

test('slow frames (>55ms) downgrade rapidly in 2 frames per step', () => {
  const q = createAutoQuality({ initialTier: 'high' });
  // 1 slow frame does not drop yet
  q.pushFrame(70);
  assert.equal(q.getState().tier, 'high');
  // 2nd consecutive slow frame drops high -> med
  const r1 = q.pushFrame(72);
  assert.equal(r1.changed, true);
  assert.equal(r1.state.tier, 'med');
  // 2 more consecutive slow frames drop med -> light
  q.pushFrame(68);
  const r2 = q.pushFrame(65);
  assert.equal(r2.changed, true);
  assert.equal(r2.state.tier, 'light');
  assert.equal(q.getState().transitions.length, 2);
});

test('fast recovery upgrades slowly only after cooldown + 10 sustained fast frames', () => {
  const q = createAutoQuality({ initialTier: 'light', cooldownFrames: 8, upFrames: 10 });
  // Start with a fresh downgrade to trigger cooldown
  const q2 = createAutoQuality({ initialTier: 'med', cooldownFrames: 8, upFrames: 10 });
  q2.pushFrame(80);
  q2.pushFrame(80);
  assert.equal(q2.getState().tier, 'light');
  assert.equal(q2.getState().cooldown, 8);

  // Feed 17 fast frames: 8 consumed by cooldown + 9 fast streak -> still light!
  for (let i = 0; i < 17; i++) q2.pushFrame(10);
  assert.equal(q2.getState().tier, 'light');

  // 18th fast frame completes 10 consecutive fast frames after cooldown -> upgrades to med
  const up1 = q2.pushFrame(10);
  assert.equal(up1.changed, true);
  assert.equal(up1.state.tier, 'med');

  // Needs another cooldown + 10 frames to reach high
  for (let i = 0; i < 17; i++) q2.pushFrame(10);
  assert.equal(q2.getState().tier, 'med');
  const up2 = q2.pushFrame(10);
  assert.equal(up2.changed, true);
  assert.equal(up2.state.tier, 'high');
});

test('alternating jittery frame times do NOT oscillate quality', () => {
  const q = createAutoQuality({ initialTier: 'high' });
  // Alternating 14ms and 65ms: single slow spikes never reach 2 consecutive slow frames
  for (let i = 0; i < 100; i++) {
    q.pushFrame(i % 2 === 0 ? 14 : 65);
  }
  assert.equal(q.getState().tier, 'high');
  assert.equal(q.getState().transitions.length, 0);

  // Deadband oscillation (24ms..50ms) causes zero transitions
  const qMid = createAutoQuality({ initialTier: 'med' });
  for (let i = 0; i < 100; i++) {
    qMid.pushFrame(i % 2 === 0 ? 24 : 50);
  }
  assert.equal(qMid.getState().tier, 'med');
  assert.equal(qMid.getState().transitions.length, 0);

  // Bursty heavy workload then brief fast dips (5 frames fast, 2 frames slow) never ping-pongs upward
  const qBurst = createAutoQuality({ initialTier: 'high' });
  for (let cycle = 0; cycle < 15; cycle++) {
    qBurst.pushFrame(70);
    qBurst.pushFrame(70);
    for (let f = 0; f < 5; f++) qBurst.pushFrame(14);
  }
  const st = qBurst.getState();
  assert.equal(st.tier, 'light');
  assert.equal(st.transitions.filter(t => t.dir === 'up').length, 0, 'must not ping-pong upward during bursty load');
  assert.equal(st.transitions.length, 2, 'only high->med->light downward drops allowed');
});

test('manual override locks tier and ignores frame timing until returned to auto', () => {
  const q = createAutoQuality({ initialTier: 'high' });
  q.setManual('med');
  for (let i = 0; i < 20; i++) q.pushFrame(120);
  assert.equal(q.getState().tier, 'med');
  assert.equal(q.getState().mode, 'med');
  q.setManual('auto');
  q.pushFrame(80);
  q.pushFrame(80);
  assert.equal(q.getState().tier, 'light');
});
