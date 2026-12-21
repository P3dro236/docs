// Loads each preload in a sandboxed window and reports what the renderer and main process observe.
const { app, BrowserWindow, ipcMain } = require("electron"); const path = require("path");
const cases = ["good.cjs", "bundled.cjs", "esm.mjs", "events.cjs", "timers.cjs", "url.cjs", "buffer.cjs", "setimmediate.cjs", "fs.cjs", "local.cjs"];
ipcMain.handle("app:get-version", () => "1.2.3");
app.on("window-all-closed", () => {});
app.whenReady().then(async () => {
  const out = { electron: process.versions.electron };
  for (const file of cases) {
    const win = new BrowserWindow({ show: false, webPreferences: { preload: path.join(__dirname, file), contextIsolation: true, nodeIntegration: false, sandbox: true } });
    let error = null; win.webContents.on("preload-error", (_e, _p, err) => { error = err.message.split("\n")[0]; });
    await win.loadFile(path.join(__dirname, "index.html"));
    const js = `(async()=>({api: typeof window.desktopApi, node: typeof require, value: window.desktopApi ? await window.desktopApi.getAppVersion() : null, sandboxed: window.desktopApi ? window.desktopApi.sandboxed : null}))()`;
    out[file] = { ...(await win.webContents.executeJavaScript(js)), error }; win.destroy();
  }
  console.log("RESULT " + JSON.stringify(out)); app.exit(0);
});
