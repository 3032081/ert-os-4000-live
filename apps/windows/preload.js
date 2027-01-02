const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('ERT_DESKTOP', {
  platform: process.platform,
  isDesktopShell: true,
  getLocation: () => ipcRenderer.invoke('ert-get-location', { userInitiated: true }),
  quit: () => ipcRenderer.invoke('ert-quit-app'),
  getConfig: () => ipcRenderer.invoke('ert-get-config'),
  setConfig: (patch) => ipcRenderer.invoke('ert-set-config', patch || {}),
  getStatus: () => ipcRenderer.invoke('ert-get-status'),
  power: (action, opts) => ipcRenderer.invoke('ert-power', String(action || ''), opts || {})
});
