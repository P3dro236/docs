<!-- Additive fragment for GAP-032 (A096: knowledge/platforms/desktop-electron-and-tauri.md) -->
<!-- Target heading: ### Electron (45.x): Bundled Chromium + Node.js Security and Lifecycle -->

#### Sandboxed Preload ESM Constraint (Verified Against Electron 43–45 Documentation)

- **Realistic constraint**: A modern TypeScript desktop app using `"type": "module"` in `package.json` runs on Electron (`43.x`–`45.x` supported lines) with hardened `BrowserWindow` settings (`sandbox: true`, `contextIsolation: true`, `nodeIntegration: false`) and needs a typed `contextBridge` preload script exposing narrow IPC channels to the renderer.
- **Verified upstream constraint (Electron Official Docs — *ES Modules (ESM) in Electron*)**:
  - **Sandboxed preload scripts cannot use ESM `import` statements.** Under `sandbox: true` (default since Electron 20, still enforced through Electron 43–45), Electron executes preload scripts as plain JavaScript without an ESM context; loading the Electron API inside a sandboxed preload must use `require('electron')` (alongside the narrow polyfilled sandbox subset: `events`, `timers`, `url`), and static/dynamic `import` statements throw `SyntaxError: Cannot use import statement outside a module`, leaving `window.<bridge>` `undefined` at runtime.
  - Naming a sandboxed preload `preload.mjs` when it uses ESM syntax fails to load—and putting `require('electron')` inside a `.mjs` file breaks Node/Vitest tooling that strictly parses `.mjs` as ESM.
- **Two viable choices (starting with the simplest adequate option)**:
  1. **Keep `sandbox: true` and emit a single self-contained CommonJS preload (`preload.cjs`) (simplest adequate option)**: Author preload code in TypeScript/ESM source if desired, but compile/bundle it to a single CommonJS `.cjs` file with `electron` marked external (e.g., esbuild/Rollup `format: "cjs", external: ["electron"]`), or author a minimal zero-build `.cjs` shim calling `const { contextBridge, ipcRenderer } = require("electron")`. Preserves OS-level renderer process sandboxing.
  2. **Unsandboxed ESM preload (`sandbox: false` with `.mjs` extension)**: Electron supports Node.js ESM loading in preloads *only* when `sandbox: false` and the file uses `.mjs` (note also the upstream caveat that unsandboxed ESM preloads execute after page load on empty-body pages). **Contraindicated** for any window handling remote content, user HTML, or credential/IPC boundaries because it weakens OS-level Chromium sandboxing merely for module-syntax convenience.
- **Failure that changes the answer**:
  - Shipping `preload.mjs` containing `import { contextBridge } from "electron"` under `sandbox: true` causes silent bridge loss (`window.api === undefined`) and startup failure across all platforms. Conversely, flipping `sandbox: false` to silence the syntax error turns a renderer compromise into a far larger local OS/Node.js attack surface.
- **Cost of changing course**:
  - Configuring a dedicated `preload.cjs` Rollup/esbuild entry takes < 30 minutes and keeps `sandbox: true` intact. If a future Electron release adds native ESM support for sandboxed preloads, migrating from `preload.cjs` to `preload.mjs` is a localized 1-file rename + bundler output swap.

The following unexecuted Rollup/esbuild build snippet and CommonJS preload shim demonstrate keeping `sandbox: true` with an honest `.cjs` output while externalizing `electron`.

```javascript
// preload.cjs — runs inside Electron sandbox: true (CommonJS required)
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("desktopApi", {
  getAppVersion: () => ipcRenderer.invoke("app:get-version"),
});
```

- **Observable acceptance test (self-notifying runtime probe)**: In Electron CI smoke tests running the pinned Electron version (`45.x`) with `sandbox: true, contextIsolation: true, nodeIntegration: false`: (1) assert the shipped `preload.cjs` loads with `0` preload errors and `typeof window.desktopApi.getAppVersion === "function"` inside the renderer; (2) run a negative probe attempting to load a synthetic ESM `import` preload under `sandbox: true` and assert it reproduces the preload load error (serving as an executable revalidation trigger if a future Electron release ever adds sandboxed ESM preload support).
