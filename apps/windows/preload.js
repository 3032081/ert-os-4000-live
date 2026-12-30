const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('ERT_DESKTOP', {
  platform: process.platform,
  isDesktopShell: true,
  quit: () => ipcRenderer.send('ert-quit-app'),
  power: (action) => ipcRenderer.invoke('ert-power', String(action || '')),
  getConfig: () => ipcRenderer.invoke('ert-get-config'),
  setConfig: (patch) => ipcRenderer.invoke('ert-set-config', patch || {}),
  getStatus: () => ipcRenderer.invoke('ert-get-status'),
  getLocation: () => ipcRenderer.invoke('ert-get-location')
});
