import test from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { createFakeMcu } = require('./fake_ert_mcu.js');

test('normal protocol handshake, HV blocking, and full Wenner scan', () => {
  const lines = [];
  const mcu = createFakeMcu({ array: 'wenner', numElec: 8, spacingM: 2, onEmit: l => lines.push(l.trim()) });
  mcu.bootBanner();
  assert.match(lines.at(-1), /^READY,ERT4000-MCU,FW=1\.1\.0,SN=/);

  mcu.handleCommand('IDENT?');
  assert.match(lines.at(-1), /ERT4000-MCU FW=1\.1\.0.*MODE=READ_ONLY_BENCH/);

  mcu.handleCommand('PING');
  assert.equal(lines.at(-1), 'PONG');

  // HV / unknown command must be strictly blocked
  mcu.handleCommand('HV_ON=1200');
  assert.equal(lines.at(-1), 'ERR,BLOCKED_READ_ONLY_OR_UNKNOWN');

  // 8-electrode Wenner has 7 readings (n=1 -> 5, n=2 -> 2)
  const dataLines = [];
  for (let i = 0; i < 8; i++) {
    mcu.handleCommand('READ?');
    if (lines.at(-1).startsWith('DATA,')) dataLines.push(lines.at(-1));
  }
  assert.equal(dataLines.length, 7);
  assert.equal(lines.at(-1), 'DONE');
});

test('incomplete, corrupt, delayed, disconnect_reconnect, and fault_latch modes', async () => {
  // 1. incomplete
  const incLines = [];
  const inc = createFakeMcu({ mode: 'incomplete', numElec: 8, onEmit: l => incLines.push(l.trim()) });
  inc.handleCommand('READ?');
  inc.handleCommand('READ?');
  inc.handleCommand('READ?'); // 3rd call emits truncated line
  assert.equal(incLines.at(-1).split(',').length, 5);

  // 2. corrupt
  const corLines = [];
  const cor = createFakeMcu({ mode: 'corrupt', numElec: 8, onEmit: l => corLines.push(l.trim()) });
  cor.handleCommand('READ?');
  cor.handleCommand('READ?'); // 2nd call emits corrupt NaN line
  assert.match(corLines.at(-1), /CORRUPT/);

  // 3. delayed
  const delLines = [];
  const del = createFakeMcu({ mode: 'delayed', delayMs: 35, numElec: 8, onEmit: l => delLines.push(l.trim()) });
  del.handleCommand('READ?');
  assert.equal(delLines.length, 0);
  await new Promise(r => setTimeout(r, 60));
  assert.equal(delLines.length, 1);
  assert.match(delLines[0], /^DATA,wenner,0,/);

  // 4. disconnect_reconnect trigger
  let drops = 0;
  const dr = createFakeMcu({ mode: 'disconnect_reconnect', numElec: 8, onDisconnect: () => { drops++; } });
  dr.handleCommand('READ?');
  dr.handleCommand('READ?');
  assert.equal(drops, 1);

  // 5. fault_latch persists until explicit manual clear
  const flLines = [];
  const fl = createFakeMcu({ mode: 'fault_latch', numElec: 8, onEmit: l => flLines.push(l.trim()) });
  fl.handleCommand('READ?');
  fl.handleCommand('READ?');
  assert.equal(flLines.at(-1), 'ALARM,FAULT_LATCHED');
  fl.handleCommand('READ?');
  assert.equal(flLines.at(-1), 'ERR,FAULT_LATCHED');
  fl.handleCommand('CLEAR_FAULT=MANUAL_OK');
  assert.equal(flLines.at(-1), 'OK,FAULT_CLEARED_MANUAL');
});
