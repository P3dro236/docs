import { contextBridge, ipcRenderer } from "electron";
contextBridge.exposeInMainWorld("desktopApi", { getAppVersion: () => ipcRenderer.invoke("app:get-version") });
