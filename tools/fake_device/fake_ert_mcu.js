// ERT OS 4000 Fake Serial Microcontroller (Item 16 — tools/fake_device/fake_ert_mcu.js)
// Faithfully emulates firmware/arduino_ert4000/arduino_ert4000.ino v1.1.0 (READ_ONLY_BENCH)
// Supports modes: normal | incomplete | delayed | corrupt | disconnect_reconnect | fault_latch

(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.ERTFakeMcu = factory();
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  const FW_VERSION = '1.1.0';
  const DEVICE_SN = 'ERT-FAKE-4000';
  const ARRAYS = [
    'full_matrix', 'wenner', 'wenner_beta', 'wenner_gamma', 'schlumberger',
    'dipole', 'pole_dipole', 'pole_pole', 'gradient', 'reciprocal', 'square'
  ];

  function normalizeArray(raw) {
    const s = String(raw || '').trim().toLowerCase();
    if (s === 'schlum') return 'schlumberger';
    return ARRAYS.includes(s) ? s : null;
  }

  function invDist(e1, e2, aM) {
    if (!e1 || !e2) return 0;
    const d = Math.abs(e1 - e2);
    return d === 0 ? 0 : 1 / (d * aM);
  }

  function computeK(q, aM) {
    const denom = invDist(q.a, q.m, aM) - invDist(q.b, q.m, aM) - invDist(q.a, q.n, aM) + invDist(q.b, q.n, aM);
    const g = Math.abs(denom);
    return g < 1e-9 ? 1e9 : (2 * Math.PI) / g;
  }

  function buildQuads(arr, N) {
    const out = [];
    const seen = new Set();
    const L = Math.max(0, N - 1);
    const push = (a, b, m, n, dedup) => {
      if (a > N || b > N || m > N || n > N) return;
      const k = `${a},${b},${m},${n}`;
      if (dedup && seen.has(k)) return;
      seen.add(k);
      out.push({ a, b, m, n });
    };
    const genWenner = (dedup) => {
      for (let n = 1; 3 * n <= L; n++)
        for (let a = 1; a + 3 * n <= N; a++) push(a, a + 3 * n, a + n, a + 2 * n, dedup);
    };
    const genWennerBeta = () => {
      for (let n = 1; 3 * n <= L; n++)
        for (let b = 1; b + 3 * n <= N; b++) push(b + n, b, b + 2 * n, b + 3 * n, false);
    };
    const genWennerGamma = () => {
      for (let n = 1; 3 * n <= L; n++)
        for (let a = 1; a + 3 * n <= N; a++) push(a, a + 2 * n, a + n, a + 3 * n, false);
    };
    const genDipole = (dedup, maxN1, maxNS) => {
      for (let s = 1; 3 * s <= L; s *= 2) {
        const lim = s === 1 ? maxN1 : maxNS;
        for (let b = 1; b + 3 * s <= N; b += s)
          for (let n = 1; n <= lim && b + (n + 2) * s <= N; n++)
            push(b + s, b, b + (n + 1) * s, b + (n + 2) * s, dedup);
      }
    };
    const genSchlum = (dedup) => {
      for (let s = 1; 3 * s <= L; s *= 2)
        for (let m = 1 + s; m + 2 * s <= N; m += s)
          for (let n = 1; n <= 10 && n * s < m && m + (n + 1) * s <= N; n++)
            push(m - n * s, m + (n + 1) * s, m, m + s, dedup);
    };
    const genGradient = (dedup) => {
      const spans = [...new Set([Math.min(L, 12), Math.min(L, 18), L])];
      for (const sp of spans) {
        if (sp < 4) continue;
        const step = Math.max(2, Math.floor(sp / 3));
        for (let a = 1; a + sp <= N; a += step)
          for (let m = a + 1; m + 1 < a + sp; m++) push(a, a + sp, m, m + 1, dedup);
      }
    };
    const genPoleDipole = () => {
      for (let s = 1; 2 * s <= L; s *= 2) {
        const lim = s === 1 ? 10 : 6;
        for (let p = 1; p + 2 * s <= N; p += s)
          for (let n = 1; n <= lim && p + (n + 1) * s <= N; n++)
            push(p, 0, p + n * s, p + (n + 1) * s, false);
        for (let q = 1 + Math.floor(L / s) * s; q - 2 * s >= 1; q -= s)
          for (let n = 1; n <= lim && q - (n + 1) * s >= 1; n++)
            push(q, 0, q - n * s, q - (n + 1) * s, false);
      }
    };
    const genPolePole = () => {
      for (let a = 1; a < N; a++)
        for (let m = a + 1; m <= N; m++) push(a, 0, m, 0, false);
    };
    const genReciprocal = () => {
      for (let n = 1; 3 * n <= L; n++)
        for (let a = 1; a + 3 * n <= N; a++) {
          const b = a + 3 * n, m = a + n, nn = a + 2 * n;
          push(a, b, m, nn, false);
          push(m, nn, a, b, false);
        }
      for (let s = 1; 3 * s <= L; s *= 2)
        for (let n = 1; n <= 6 && (n + 2) * s <= L; n++)
          for (let b = 1; b + (n + 2) * s <= N; b += s) {
            const a = b + s, m = b + (n + 1) * s, nn = b + (n + 2) * s;
            push(a, b, m, nn, false);
            push(m, nn, a, b, false);
          }
    };
    const genSquare = () => {
      for (let i = 1; i + 3 <= N; i += 2) {
        push(i, i + 1, i + 2, i + 3, false);
        push(i, i + 2, i + 1, i + 3, false);
        push(i, i + 3, i + 1, i + 2, false);
      }
    };

    switch (arr) {
      case 'wenner': genWenner(false); break;
      case 'wenner_beta': genWennerBeta(); break;
      case 'wenner_gamma': genWennerGamma(); break;
      case 'schlumberger': genSchlum(false); break;
      case 'dipole': genDipole(false, 10, 6); break;
      case 'pole_dipole': genPoleDipole(); break;
      case 'pole_pole': genPolePole(); break;
      case 'gradient': genGradient(false); break;
      case 'reciprocal': genReciprocal(); break;
      case 'square': genSquare(); break;
      case 'full_matrix':
        genWenner(true);
        genDipole(true, 10, 6);
        genSchlum(true);
        genGradient(true);
        break;
    }
    if (!out.length && N >= 4) out.push({ a: 1, b: N, m: 2, n: 3 });
    return out;
  }

  function createFakeMcu(opts = {}) {
    let arr = normalizeArray(opts.array) || 'wenner';
    let numElec = Number.isInteger(opts.numElec) ? opts.numElec : 16;
    let spacingM = typeof opts.spacingM === 'number' ? opts.spacingM : 2.0;
    let stepIdx = 0;
    let running = false;
    let faultLatched = Boolean(opts.faultLatched);
    let faultPinActive = Boolean(opts.faultPinActive);
    let mode = opts.mode || 'normal'; // normal | incomplete | delayed | corrupt | disconnect_reconnect | fault_latch
    let delayMs = typeof opts.delayMs === 'number' ? opts.delayMs : 120;
    let readCalls = 0;
    let rxCount = 0;
    let txCount = 0;
    let quads = buildQuads(arr, numElec);
    const onEmit = typeof opts.onEmit === 'function' ? opts.onEmit : () => {};
    const onDisconnect = typeof opts.onDisconnect === 'function' ? opts.onDisconnect : () => {};

    function emitLine(line, customDelayMs) {
      const text = `${line}\r\n`;
      txCount++;
      const d = typeof customDelayMs === 'number' ? customDelayMs : 0;
      if (d > 0) setTimeout(() => onEmit(text), d);
      else onEmit(text);
      return text;
    }

    function bootBanner() {
      return emitLine(`READY,ERT4000-MCU,FW=${FW_VERSION},SN=${DEVICE_SN}`);
    }

    function formatDataLine(q, step) {
      const K = computeK(q, spacingM);
      const I_mA = 30.0;
      // Synthetic realistic variation: slight anomaly in middle of line
      const mid = (q.a + q.b) / (2 * numElec);
      const rhoA = +(95 + 140 * Math.exp(-Math.pow((mid - 0.55) / 0.16, 2))).toFixed(2);
      const dV_mV = Math.abs(K) > 0.01 ? +((rhoA * I_mA) / Math.abs(K)).toFixed(2) : 0;
      return `DATA,${arr},${step},${q.a},${q.b},${q.m},${q.n},${K.toFixed(2)},${I_mA.toFixed(2)},${dV_mV.toFixed(2)},${rhoA.toFixed(2)},BENCH_SIM`;
    }

    function triggerHardwareFault() {
      faultLatched = true;
      running = false;
      return emitLine('ALARM,FAULT_LATCHED');
    }

    function setMode(nextMode, extra = {}) {
      mode = nextMode || 'normal';
      if (typeof extra.delayMs === 'number') delayMs = extra.delayMs;
      if (mode === 'fault_latch') {
        faultPinActive = Boolean(extra.faultPinActive);
      }
      return getState();
    }

    function handleCommand(rawLine) {
      const line = String(rawLine || '').trim();
      if (!line) return null;
      rxCount++;
      const up = line.toUpperCase();

      if (up === 'IDENT?' || up === 'IDENT') {
        return emitLine(`ERT4000-MCU FW=${FW_VERSION} SN=${DEVICE_SN} MODE=READ_ONLY_BENCH ALL10=OK`);
      }
      if (up === 'PING') {
        return emitLine('PONG');
      }
      if (up === 'STATUS?') {
        return emitLine(`STATUS,ARR=${arr},N=${numElec},A=${spacingM.toFixed(2)},STEP=${stepIdx},RUN=${running ? 1 : 0},FAULT=${faultLatched ? 'FAULT_LATCHED' : 'OK'},MODE=READ_ONLY_BENCH_SIM`);
      }
      if (up === 'ARRAYS?') {
        return emitLine('ARRAYS,full_matrix,wenner,wenner_beta,wenner_gamma,schlum,dipole,pole_dipole,pole_pole,gradient,reciprocal,square');
      }
      if (up.startsWith('ARRAY=')) {
        const parsed = normalizeArray(line.slice(6));
        if (parsed) {
          arr = parsed;
          stepIdx = 0;
          running = false;
          quads = buildQuads(arr, numElec);
          return emitLine(`OK,ARRAY=${arr}`);
        }
        return emitLine('ERR,UNKNOWN_ARRAY');
      }
      if (up.startsWith('SET_N=')) {
        const v = parseInt(line.slice(6), 10);
        if (v >= 4 && v <= 64) {
          numElec = v;
          stepIdx = 0;
          quads = buildQuads(arr, numElec);
          return emitLine(`OK,N=${numElec}`);
        }
        return emitLine(v > 64 ? 'ERR,N_EXCEEDS_MAX_64: maximum supported electrode count is 64 (valid range 4..64)' : 'ERR,N_BELOW_MIN_4: minimum supported electrode count is 4 (valid range 4..64)');
      }
      if (up.startsWith('SET_A=')) {
        const v = parseFloat(line.slice(6));
        if (Number.isFinite(v) && v >= 0.1 && v <= 100.0) {
          spacingM = v;
          return emitLine(`OK,A=${spacingM.toFixed(2)}`);
        }
        return emitLine('ERR,A_RANGE');
      }
      if (line === 'CLEAR_FAULT=MANUAL_OK') {
        if (faultPinActive) return emitLine('ERR,FAULT_INPUT_STILL_ACTIVE');
        faultLatched = false;
        return emitLine('OK,FAULT_CLEARED_MANUAL');
      }
      if (faultLatched) {
        return emitLine('ERR,FAULT_LATCHED');
      }
      if (up === 'STEP' || up === 'READ?') {
        readCalls++;
        if (mode === 'fault_latch' && readCalls >= 2) {
          return triggerHardwareFault();
        }
        if (mode === 'disconnect_reconnect' && readCalls === 2) {
          onDisconnect('Simulated cable drop on read #2');
          return null;
        }
        if (stepIdx >= quads.length) {
          running = false;
          return emitLine('DONE');
        }
        const q = quads[stepIdx];
        const fullLine = formatDataLine(q, stepIdx);

        if (mode === 'incomplete' && readCalls % 3 === 0) {
          // Truncated frame (missing columns, no step advance so next poll can recover)
          return emitLine(`DATA,${arr},${stepIdx},${q.a},${q.b}`);
        }
        if (mode === 'corrupt' && readCalls % 2 === 0) {
          // Corrupted non-numeric payload
          return emitLine(`DATA,${arr},${stepIdx},NaN,BAD,##,ERR,999,NaN,NaN,CORRUPT`);
        }

        stepIdx++;
        if (mode === 'delayed') {
          return emitLine(fullLine, delayMs);
        }
        return emitLine(fullLine);
      }
      if (up === 'START') {
        running = true;
        return emitLine('OK,STARTED');
      }
      if (up === 'PAUSE' || up === 'STOP') {
        running = false;
        return emitLine('OK,PAUSED');
      }
      if (up === 'RESET_SCAN') {
        running = false;
        stepIdx = 0;
        return emitLine('OK,RESET');
      }
      // Strictly block HV / unknown commands
      return emitLine('ERR,BLOCKED_READ_ONLY_OR_UNKNOWN');
    }

    function getState() {
      return {
        fw: FW_VERSION,
        sn: DEVICE_SN,
        arr,
        numElec,
        spacingM,
        stepIdx,
        totalQuads: quads.length,
        running,
        faultLatched,
        mode,
        readCalls,
        rxCount,
        txCount
      };
    }

    return {
      bootBanner,
      handleCommand,
      setMode,
      triggerHardwareFault,
      getState
    };
  }

  return { FW_VERSION, DEVICE_SN, ARRAYS, buildQuads, computeK, createFakeMcu };
});
