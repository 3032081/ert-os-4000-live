const { contextBridge } = require('electron');

contextBridge.exposeInMainWorld('ERT_DESKTOP', {
  platform: process.platform,
  isDesktopShell: true
});
