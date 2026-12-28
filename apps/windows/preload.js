const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('ERT_DESKTOP', {
  platform: process.platform,
  isDesktopShell: true,
  quit: () => ipcRenderer.send('ert-quit-app')
});
