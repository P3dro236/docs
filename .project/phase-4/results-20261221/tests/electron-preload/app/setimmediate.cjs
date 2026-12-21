setImmediate(() => {});
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("desktopApi", { getAppVersion: () => ipcRenderer.invoke("app:get-version"), sandboxed: process.sandboxed });
