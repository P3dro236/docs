---
id: knowledge.platforms.desktop
title: "Desktop Application Engineering: Native Shells, Electron (45), and Tauri (2.13)"
kind: knowledge
domain: platforms
status: active
version: 0.1.0
aliases: [desktop, electron, electron-45, tauri, tauri-2, code-signing, notarization, auto-update, knowledge.platforms.electron, knowledge.platforms.tauri]
covers: [knowledge.platforms.desktop, knowledge.platforms.electron, knowledge.platforms.tauri]
tags: [platforms, desktop, electron, tauri, security, distribution]
depends_on: [core.security-policy, knowledge.backend.rpc]
related: [knowledge.languages.rust, knowledge.languages.typescript, knowledge.data.sqlite, knowledge.security.secrets]
sources: ["https://v2.tauri.app/release/", "https://v2.tauri.app/security/capabilities/", "https://releases.electronjs.org/schedule", "https://www.electronjs.org/blog/electron-45-0", "https://www.electronjs.org/docs/latest/tutorial/security"]
updated: 2026-12-21
---

# Desktop Application Engineering: Native Shells, Electron (45), and Tauri (2.13)

## Problem, Applicability, and Counterexamples

Ships reliable, secure cross-platform desktop applications across Windows, macOS, and Linux—handling OS code signing/notarization, auto-updates, OS keychain secrets, local filesystem/IPC safety, and the architectural trade-offs between **Electron**, **Tauri**, and native toolkits.

**When to use**: Local-first developer tools, creative/audio/hardware companion apps, offline-capable productivity apps, system-tray utilities, or apps requiring local filesystem, serial/USB/MIDI, or native OS process integration that browsers restrict.

**When to avoid / Counterexamples**:
- **Do NOT ship a desktop wrapper solely to load a remote SaaS website in a frameless window**—a standard web app / PWA updates instantaneously, requires zero installers or OS code-signing certificates, and eliminates desktop attack surface!
- Never ship an Electron or Tauri app that renders untrusted remote web content with privileged OS filesystem/shell APIs exposed to the renderer.

## Mechanism and Worked Example

### Desktop Platform Fundamentals: Distribution, Signing, Sandboxing, and OS Integration
Every production desktop app must engineer five cross-OS realities upfront:
1. **OS Code Signing & Notarization (Mandatory for real users!)**: Unsigned installers trigger scary **Windows SmartScreen** and **macOS Gatekeeper** blocks. Budget for Apple Developer ID signing + notarization (`.dmg`/`.pkg`), Windows Authenticode signing (EV/cloud HSM trusted signing for `.msi`/`.exe`), and Linux packaging (**Flatpak** / **AppImage** / `.deb`/`.rpm`).
2. **Signed Auto-Updates**: Deliver updates exclusively over HTTPS with **cryptographic signature verification** (Ed25519 / Authenticode / Sparkle / Tauri Updater)—an unsigned auto-updater turns any MITM or CDN compromise into universal remote code execution across every installed desktop!
3. **Standard OS Data & Config Paths**: Never write mutable state inside the application install directory (`Program Files` / `/Applications` are read-only!). Respect OS conventions: `XDG_CONFIG_HOME` / `XDG_DATA_HOME` (Linux), `~/Library/Application Support` (macOS), `%APPDATA%` / `%LOCALAPPDATA%` (Windows).
4. **OS Keychain & Single-Instance Locks**: Store credentials in OS Keychain / Windows Credential Manager / Linux Secret Service ([Secrets, Keys, and TLS](../security/secrets-keys-and-tls.md)), and enforce single-instance locking when managing local SQLite DBs or exclusive hardware handles (USB/Serial/MIDI).
5. **Offline/local-first responsiveness**: Back local state with embedded SQLite WAL ([SQLite and Embedded Databases](../data/sqlite-and-embedded.md)) and run heavy I/O or native operations off the UI thread.

### Electron (45.x): Bundled Chromium + Node.js Security and Lifecycle
**Verified baseline (Dec 2026)**: **Electron 45** (`45.8.2`, Dec 17, 2026; Chromium M156 + Node.js 24.24.0; EOL Apr 27, 2027), alongside supported 44 and 43 (EOL Jan 5, 2027), with Electron 46 beta moving to Node 26.
- **Trade-off**: Bundles an identical Chromium + Node.js runtime everywhere -> **100% deterministic CSS/WebGL/WebAudio rendering across Windows/macOS/Linux** and effortless Node ecosystem reuse, at the cost of **~90–150 MB** installer size, higher idle RAM (~100–250 MB+), and a **fast ~2-month major upgrade cadence** (~6-month security support window—running an EOL Electron embeds an unpatched Chromium browser with known RCE CVEs!).
- **Mandatory Electron Security Checklist (non-negotiable!)**:
  1. `nodeIntegration: false`, `contextIsolation: true`, and `sandbox: true` on **every** `BrowserWindow` / `WebView`.
  2. Expose only narrow, typed, schema-validated IPC functions via a preload script (`contextBridge.exposeInMainWorld`)—**never** expose raw `ipcRenderer` or arbitrary `fs`/`child_process` wrappers to the renderer!
  3. Enforce strict CSP (zero `'unsafe-inline'`/`eval`), block arbitrary external `will-navigate` / `setWindowOpenHandler` redirects, and enable Electron **Fuses** at build time (`RunAsNode: false`, `EnableNodeCliInspectArguments: false`, `OnlyLoadAppFromAsar: true`).

#### Sandboxed preload scripts must be CommonJS and self-contained

With `sandbox: true`, a preload script cannot use ESM `import`, whatever its file extension. It also cannot `require` your own files or npm packages. Write it in TypeScript if you like, then bundle it into one CommonJS file with only `electron` left external:

```bash
npx esbuild src/preload.ts --bundle --format=cjs --platform=browser --external:electron --outfile=dist/preload.cjs
```

What a sandboxed preload can use, tested on Linux with the OS sandbox active:

| Preload content | 43.10.1 | 44.13.3 | 45.8.2 |
|---|---|---|---|
| CommonJS with `require("electron")`, or a bundle as above | Loads | Loads | Loads |
| ESM `import` in `preload.mjs` | Fails | Fails | Fails |
| `require("events")`, `require("timers")` or `require("url")` | Loads | Loads | **Fails** |
| `Buffer` or `setImmediate` globals | Loads | Loads | **Fails** |
| `require("fs")` | Fails | Fails | Fails |

[Electron 45 removed](https://www.electronjs.org/blog/electron-45-0) the small set of Node.js shims that earlier versions provided. Before upgrading, search the bundled preload for them, including inside dependencies. Bundling with `--platform=browser` makes esbuild report Node.js imports at build time, but it does not detect the globals.

A failed preload does not stop the window from opening. The page loads and `window.<yourApi>` is simply `undefined`. Listen for `preload-error` on `webContents`, and add a smoke test that calls one exposed function. Do not set `sandbox: false` to make a syntax error go away, because that removes OS isolation from the renderer.

### Tauri (2.13.x): Rust Core, System WebView, and Capability ACLs
**Verified baseline (Dec 2026)**: **Tauri `2.13.1`** (Dec 12, 2026; `@tauri-apps/api 2.13.0`, `wry 0.58.2`, `tao 0.38.0`; supports Windows, macOS, Linux + iOS/Android mobile targets).
- **Trade-off**: Pairs a compiled **Rust** backend core with the **OS native WebView** (WebView2 on Windows, WKWebView on macOS, WebKitGTK on Linux) -> **tiny binaries (~3–15 MB)**, low idle RAM (~30–60 MB), memory-safe Rust system/hardware/SQLite backend, and fine-grained **Capabilities & Scoped Permissions ACLs** (e.g., granting filesystem access strictly to `$APPDATA/presets/**` rather than the entire disk!).
- **Real-world caveats**: You must test UI rendering and CSS/media/WebGL quirks across **three distinct browser engines** (Edge WebView2, Safari WKWebView, Linux WebKitGTK — especially Linux Wayland/WebKitGTK GPU quirks!), and native Rust toolchain fluency is required for backend commands and plugins.

### Objective Desktop Stack Decision Matrix
| Criterion | Tauri 2.13 (Rust + System WebView) | Electron 45 (Node + Chromium) | Native / Native-Cross (Swift/C# Avalonia/Rust/Qt) |
|---|---|---|---|
| Binary size & idle RAM | **Tiny (3–15 MB / 30–60 MB RAM)** | Heavy (90–150 MB / 100–250+ MB RAM) | Small–Medium; best battery & startup |
| Cross-OS Web UI consistency | Varies across WebView2 / WKWebView / WebKitGTK | **Identical Chromium M156 everywhere** | Platform-native or Skia-drawn |
| Native hardware / CPU core | **First-class Rust (zero GC, C FFI)** | Node N-API native addons (rebuilds per ABI) | **First-class direct OS/GPU/audio APIs** |
| Security upgrade burden | Tracks OS WebView security updates automatically | Must upgrade Electron major version every 2–4 months! | Tracks OS / runtime patches |

**Worked example: hardened Electron `BrowserWindow` (these `webPreferences` were tested on Electron 43 to 45) and a Tauri 2 capability file (unexecuted).**

```typescript
const win = new BrowserWindow({
  width: 1200,
  height: 800,
  webPreferences: {
    preload: path.join(__dirname, "preload.cjs"),
    contextIsolation: true,
    nodeIntegration: false,
    sandbox: true,
    webSecurity: true,
  },
});
```

```json
{
  "identifier": "main-window-default",
  "windows": ["main"],
  "permissions": [
    "core:default",
    { "identifier": "fs:allow-read-text-file", "allow": [{ "path": "$APPDATA/presets/*.json" }] }
  ]
}
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Medium (cross-OS CI matrix on Windows/macOS/Linux runners, Apple notarization + Windows Authenticode certificate management, signed auto-updater server/GitHub Releases).
- **Performance & scalability**: Tauri excels for lightweight companion apps, trays, and Rust-backed developer/hardware tools; Electron excels for heavy IDE-class apps (VS Code, Figma desktop, Discord) needing guaranteed identical Chromium features and Node tooling.
- **Testing strategy**: Unit-test Rust/Node backend IPC commands directly; run E2E UI tests on all three OSes via Playwright (Electron) or WebDriver/`tauri-driver` (Tauri); verify fresh-machine install & signed auto-update upgrade paths before every release.

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Enabling `nodeIntegration: true` or disabling `contextIsolation`/`sandbox` in Electron (any XSS becomes full OS RCE!); running an EOL Electron release with unpatched Chromium CVEs; shipping unsigned installers or unsigned auto-updaters; granting Tauri `fs:allow-read-file` on `**/*` (defeats Tauri's capability scoping!); assuming Linux WebKitGTK renders CSS identically to Windows WebView2 without testing on Linux; writing user data inside installation directories.
- **Multi-agent guidance**: Keep IPC boundaries narrow and typed (explicit allowlisted command names + Zod/Serde argument validation), enforce Tauri capability scopes or Electron sandbox/fuses in CI config checks, and never expose arbitrary `exec`/`shell` IPC commands to renderers.
- **Compatible approaches**: Pair with [Local IPC](../backend/rpc-grpc-and-ipc.md), [Rust](../languages/rust.md), [Audio, DSP, and MIDI](./audio-dsp-and-midi.md), and [Embedded, Hardware, Serial, and USB](./embedded-hardware-serial-and-usb.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: **Web app / PWA** if no OS/hardware/local-filesystem access is needed; **Tauri 2.13** for lean local-first/hardware/developer desktop apps; **Electron 45** when guaranteed Chromium parity or deep Node.js ecosystem reuse outweighs bundle size and 2–4 month Electron upgrade cadence.
- **Migration path**: Web app -> Tauri 2 / Electron thin shell with narrow typed IPC -> move heavy native/hardware work into Rust crates (Tauri) or N-API native modules / sidecar daemons.
- **Validation checklist**:
  - [ ] Electron enforces `sandbox: true`, `contextIsolation: true`, `nodeIntegration: false`, strict CSP, and hardened Fuses on a supported Electron line (`43`–`45`+).
  - [ ] Tauri scopes capabilities/filesystem permissions strictly to app directories (`$APPDATA`).
  - [ ] Installers are OS-signed/notarized and auto-updates verify cryptographic signatures over HTTPS.
  - [ ] App tested on Windows, macOS, and Linux (including Wayland/X11) with clean fresh-install & update paths.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://v2.tauri.app/release/ | Tauri Programme (Commons Conservancy) | Tauri v2 Ecosystem Releases — tauri 2.13.1 (Dec 12, 2026) | 2026-12-21 | Current Tauri 2.13.x runtime, wry/tao versions, plugins, and security capabilities model |
| https://v2.tauri.app/security/capabilities/ | Tauri Programme | Tauri v2 Security: Capabilities & Scoped Permissions (current) | 2026-12-21 | Least-privilege per-window ACL capabilities and filesystem scope restrictions |
| https://releases.electronjs.org/schedule | OpenJS Foundation / Electron | Electron Release Schedule — Electron 45.8.2 (Dec 17, 2026; Chromium M156) | 2026-12-21 | Electron 45/44/43 support windows, 2-month major cadence, and Chromium/Node alignment |
| https://www.electronjs.org/blog/electron-45-0 | OpenJS Foundation / Electron | Electron 45.0.0 release notes (Oct 2026) | 2026-12-21 | Removal of Node.js shims from sandboxed preload scripts |
| https://www.electronjs.org/docs/latest/tutorial/security | OpenJS Foundation / Electron | Electron Security Checklist & Fuses Documentation (current) | 2026-12-21 | Mandatory contextIsolation, sandbox, nodeIntegration: false, CSP, and build-time Fuses |
