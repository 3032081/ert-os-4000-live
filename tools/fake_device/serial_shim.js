// Drop-in navigator.serial shim backed by ERTFakeMcu (Item 16 — tools/fake_device/serial_shim.js)
// Works inside Chromium / Playwright add_init_script so ERT OS 4000 completes a full Operational-mode scan with no physical hardware.

(function () {
  'use strict';

  function installFakeSerial(opts = {}) {
    if (typeof window === 'undefined' || !window.ERTFakeMcu) {
      throw new Error('ERTFakeMcu must be loaded before serial_shim.js');
    }
    const enc = new TextEncoder();
    const dec = new TextDecoder();
    const serialListeners = { connect: new Set(), disconnect: new Set() };

    let queue = [];
    let pendingResolve = null;
    let isOpen = false;
    let connected = true;
    let cmdBuf = '';

    function pushBytes(str) {
      if (!connected || !isOpen) return;
      const bytes = enc.encode(str);
      if (pendingResolve) {
        const res = pendingResolve;
        pendingResolve = null;
        res({ value: bytes, done: false });
      } else {
        queue.push(bytes);
      }
    }

    const mcu = window.ERTFakeMcu.createFakeMcu({
      ...opts,
      onEmit: (text) => pushBytes(text),
      onDisconnect: () => simulateDisconnect()
    });

    function dispatchSerialEvent(type, portObj) {
      const set = serialListeners[type];
      if (!set) return;
      const ev = { type, target: portObj, port: portObj };
      for (const fn of set) {
        try { fn(ev); } catch (_) {}
      }
    }

    const port = {
      readable: null,
      writable: null,
      getInfo() {
        // WCH CH340 USB-UART VID/PID (same as standard Arduino Uno/Mega CH340)
        return { usbVendorId: 0x1A86, usbProductId: 0x7523 };
      },
      async setSignals(sig) {
        // Emulate DTR pulse boot banner like real Arduino auto-reset
        if (sig && sig.dataTerminalReady === true && isOpen && connected) {
          setTimeout(() => mcu.bootBanner(), 15);
        }
      },
      async open() {
        if (!connected) throw new Error('Fake serial port is currently disconnected');
        if (isOpen) {
          const err = new Error('Port is already open');
          err.name = 'InvalidStateError';
          throw err;
        }
        isOpen = true;
        queue = [];
        cmdBuf = '';
        port.readable = {
          getReader() {
            return {
              read() {
                if (!isOpen || !connected) return Promise.resolve({ value: undefined, done: true });
                if (queue.length) return Promise.resolve({ value: queue.shift(), done: false });
                return new Promise((resolve) => { pendingResolve = resolve; });
              },
              async cancel() {
                if (pendingResolve) {
                  const res = pendingResolve;
                  pendingResolve = null;
                  res({ value: undefined, done: true });
                }
              },
              releaseLock() {}
            };
          }
        };
        port.writable = {
          getWriter() {
            return {
              async write(chunk) {
                if (!isOpen || !connected) throw new Error('Port closed or disconnected');
                const txt = typeof chunk === 'string' ? chunk : dec.decode(chunk, { stream: true });
                cmdBuf += txt;
                const lines = cmdBuf.split(/\r?\n/);
                cmdBuf = lines.pop() || '';
                for (const ln of lines) {
                  if (ln.trim()) mcu.handleCommand(ln);
                }
              },
              releaseLock() {}
            };
          }
        };
        // Emit initial READY banner shortly after open
        setTimeout(() => mcu.bootBanner(), 20);
      },
      async close() {
        isOpen = false;
        port.readable = null;
        port.writable = null;
        if (pendingResolve) {
          const res = pendingResolve;
          pendingResolve = null;
          res({ value: undefined, done: true });
        }
      }
    };

    function simulateDisconnect() {
      if (!connected) return;
      connected = false;
      isOpen = false;
      port.readable = null;
      port.writable = null;
      if (pendingResolve) {
        const res = pendingResolve;
        pendingResolve = null;
        res({ value: undefined, done: true });
      }
      dispatchSerialEvent('disconnect', port);
    }

    function simulateReconnect() {
      if (connected) return;
      connected = true;
      dispatchSerialEvent('connect', port);
    }

    const serialShim = {
      async getPorts() { return connected ? [port] : []; },
      async requestPort() {
        if (!connected) throw new Error('No fake serial port attached');
        return port;
      },
      addEventListener(type, fn) {
        if (serialListeners[type]) serialListeners[type].add(fn);
      },
      removeEventListener(type, fn) {
        if (serialListeners[type]) serialListeners[type].delete(fn);
      }
    };

    Object.defineProperty(navigator, 'serial', {
      configurable: true,
      value: serialShim
    });

    window.__FAKE_ERT_SERIAL__ = {
      mcu,
      port,
      setMode: (m, extra) => mcu.setMode(m, extra),
      triggerFault: () => mcu.triggerHardwareFault(),
      disconnect: simulateDisconnect,
      reconnect: simulateReconnect,
      isConnected: () => connected,
      getState: () => ({ ...mcu.getState(), portConnected: connected, portOpen: isOpen })
    };
    return window.__FAKE_ERT_SERIAL__;
  }

  window.installFakeErtSerial = installFakeSerial;
  if (typeof window !== 'undefined' && window.ERTFakeMcu) {
    installFakeSerial();
  }
})();
