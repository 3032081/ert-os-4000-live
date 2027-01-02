const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('ERT_DESKTOP', {
  platform: process.platform,
  isDesktopShell: true,
  getLocation: () => ipcRenderer.invoke('ert-get-location', { userInitiated: true }),
  quit: () => ipcRenderer.invoke('ert-quit-app')
});
