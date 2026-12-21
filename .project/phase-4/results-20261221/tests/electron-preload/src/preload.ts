import { contextBridge, ipcRenderer } from "electron";
import { channel } from "./channels";
import mitt from "mitt";
const bus = mitt();
contextBridge.exposeInMainWorld("desktopApi", { getAppVersion: () => ipcRenderer.invoke(channel), sandboxed: process.sandboxed, on: bus.on });
