---
id: knowledge.platforms.browser-extensions
title: "Browser Extensions (Manifest V3): Ephemeral Service Workers, Least-Privilege Permissions, and Cross-Browser Portability"
kind: knowledge
domain: platforms
status: active
version: 0.1.0
aliases: [browser-extensions, manifest-v3, mv3, webextensions, chrome-extensions, declarative-net-request]
covers: [knowledge.platforms.browser-extensions]
tags: [platforms, browser-extensions, web, security]
depends_on: [core.security-policy, knowledge.security.output, knowledge.languages.typescript]
related: [knowledge.platforms.desktop, knowledge.security.sessions]
sources: ["https://developer.chrome.com/docs/extensions/develop/migrate/what-is-mv3", "https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json", "https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle"]
updated: 2026-12-21
---

# Browser Extensions (Manifest V3): Ephemeral Service Workers, Least-Privilege Permissions, and Cross-Browser Portability

## Problem, Applicability, and Counterexamples

Extends browser workflows (developer tools, password managers, accessibility helpers, productivity clippers) safely inside the Manifest V3 security sandbox—handling ephemeral service workers, strict Content Security Policies, isolated content-script worlds, and store review rules without losing state or leaking cross-origin data.

**When to use**: Tools that must augment third-party web pages, read active-tab context on user command, customize browser UI (Side Panel, DevTools panels, Omnibox), or filter network requests declaratively.

**When to avoid / Counterexamples**:
- Do not build a browser extension when a normal web app, bookmarklet, or OAuth integration accomplishes the task—extensions require multi-store review cycles (Chrome Web Store, Firefox AMO, Edge Add-ons, Safari App Extension bundled via Xcode) and ask users for high-trust browser permissions.

## Mechanism and Worked Example

### Manifest V3 Architecture, Security Boundaries, and Cross-Browser WebExtensions
**Manifest V3 (MV3)** is the enforced standard across Chromium browsers (Chrome, Edge, Brave, Opera) and supported across Firefox and Safari (with minor manifest/API differences):

#### Five Core MV3 Engineering Invariants
1. **Ephemeral Background Service Workers (No Persistent RAM State)**:
   - Persistent background pages are gone; browsers terminate idle extension service workers after ~30 seconds!
   - **Never store durable state in global `let` variables**—persist state in `chrome.storage.local` (device-only, ~10 MB default), `chrome.storage.session` (cleared on browser restart, suitable for unlocked in-memory session keys—never readable by untrusted content scripts unless explicitly opted in!), or `chrome.storage.sync` (<= 100 KB user preferences only).
   - Register **every** top-level event listener (`chrome.runtime.onMessage`, `chrome.alarms.onAlarm`, `chrome.action.onClicked`) **synchronously at the top level** of the service worker script—listeners registered inside `async` callbacks are missed when the browser wakes the worker!
   - Replace `setInterval` with **`chrome.alarms`** (minimum periodic granularity ~1 min in production); move DOM/Canvas/Audio work needing a document context to an **Offscreen Document** (`chrome.offscreen`, Chromium) rather than hacking service workers.
2. **Zero Remotely Hosted Executable Code**:
   - MV3 strictly bans loading external `<script src="https://...">`, `eval()`, or `new Function()` inside extension pages. Bundle 100% of executable JavaScript/TypeScript/Wasm inside the submitted archive using Vite/Rollup/WXT so store reviewers audit exact bytes.
3. **Least-Privilege Permissions & Faster Store Reviews**:
   - Prefer **`activeTab`** (grants temporary access *only* to the current tab when the user clicks the extension icon/shortcut—zero scary install warnings!) over broad `host_permissions: ["<all_urls>"]` or `"tabs"`.
   - Use **`optional_permissions` / `optional_host_permissions`** requested interactively right before a feature needs them.
4. **Isolated Worlds & Content-Script Trust Boundary**:
   - Content scripts share the page's DOM but execute in an **isolated JS world**. **Treat the host web page DOM and `window.postMessage` events as 100% untrusted attacker input!** Never inject untrusted DOM text via `innerHTML` (XSS inside privileged context!), and validate every message arriving in the background service worker from content scripts (a compromised renderer tab can forge arbitrary `runtime.sendMessage` payloads!).
   - Mount extension UI inside a **Closed/Open Shadow DOM** so host page CSS never corrupts your UI and your CSS never leaks onto the page.
5. **Declarative Network Filtering (`declarativeNetRequest`)**:
   - Blocking `webRequest` is replaced in Chromium MV3 by **`declarativeNetRequest`** (static JSON rulesets up to 30,000+ rules and dynamic rules evaluated natively in the browser without exposing raw browsing traffic to extension JS).
6. **Cross-Browser Portability**: Use **`webextension-polyfill`** (or WXT framework) so Promise-based `browser.*` APIs work identically across Chrome, Edge, Firefox (which still supports `background.scripts` alongside service workers and enforces strict `browser_specific_settings.gecko.id`), and Safari (`xcrun safari-web-extension-converter`).

**Worked Example (unexecuted least-privilege Manifest V3 `manifest.json` + synchronous service-worker listener):**

```json
{
  "_unexecuted_example": "Least-privilege Manifest V3 manifest (activeTab + storage, zero broad host_permissions)",
  "manifest_version": 3,
  "name": "Dev JSON Inspector",
  "version": "1.0.0",
  "description": "Inspect and format structured payloads on the active tab upon user click.",
  "permissions": ["activeTab", "storage", "scripting"],
  "action": { "default_title": "Inspect Active Tab" },
  "background": { "service_worker": "background.js", "type": "module" },
  "content_security_policy": {
    "extension_pages": "script-src 'self'; object-src 'none';"
  }
}
```

```typescript
// background.ts (unexecuted example — top-level synchronous listener + storage persistence)
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (sender.id !== chrome.runtime.id) return false; // Verify message origin
  if (msg?.type === "GET_PREFS") {
    chrome.storage.local.get(["theme"]).then((data) => sendResponse({ ok: true, data }));
    return true; // Required to keep async sendResponse channel open!
  }
  return false;
});
```

## Implementation Cost and Maintenance

- **Setup & maintenance**: Low for single-browser Chrome/Edge MV3 extensions with Vite/WXT; Medium when distributing simultaneously to Chrome Web Store, Firefox AMO, and Safari (requires Xcode macOS/iOS app container + Apple Developer signing).
- **Performance & scalability**: Ephemeral service workers consume zero RAM while idle; avoid registering broad `content_scripts` on `<all_urls>` (slows down every tab the user opens!).
- **Testing strategy**: Unit-test pure state/parsers outside the browser; run Playwright Chromium persistent-context E2E tests loading the built unpacked extension directory (`--load-extension`), including simulating service-worker termination/restart mid-flow!

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Keeping session/auth state in a global service-worker variable (wiped after 30s idle!); forgetting `return true` in async `onMessage` listeners (channel closes immediately with `undefined`!); requesting `<all_urls>` on install when `activeTab` works (triggers slow manual store review + low install conversion); trusting `window.postMessage` or DOM attributes from untrusted web pages; using `innerHTML` with scraped page content; omitting Shadow DOM isolation (page styles break extension overlay).
- **Multi-agent guidance**: Enforce zero `eval`/`new Function`, zero remote `<script>` URLs, minimal `manifest.json` permissions (`activeTab` first), synchronous top-level worker listeners, and strict sender/schema validation on every `onMessage` handler.
- **Compatible approaches**: Pair with [TypeScript](../languages/typescript.md), [CORS, Input, Output, and Uploads](../security/web-input-output-and-cors.md), and [Sessions and OAuth 2.0](../security/sessions-and-oauth.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: TypeScript + Vite/WXT MV3 bundle + `activeTab` + `chrome.storage.local` + Shadow DOM content script + Chrome Web Store + Firefox AMO.
- **Migration path**: Unpacked local MV3 dev tool -> add `webextension-polyfill` + Firefox/Edge builds -> add optional Safari Web Extension wrapper if Apple ecosystem users require it.
- **Validation checklist**:
  - [ ] `manifest_version: 3`, zero remote executable code, strict CSP (`script-src 'self'; object-src 'none'`).
  - [ ] Permissions follow strict least privilege (`activeTab` / `optional_permissions` over `<all_urls>`).
  - [ ] Service worker registers all listeners synchronously at top level and stores zero critical state in volatile RAM.
  - [ ] Content scripts isolate UI in Shadow DOM and treat page DOM/messages as untrusted input.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://developer.chrome.com/docs/extensions/develop/migrate/what-is-mv3 | Google Chrome for Developers | Chrome Extensions Manifest V3 Architecture Documentation (current) | 2026-12-21 | Ephemeral service workers, zero remotely hosted code, declarativeNetRequest, and security goals |
| https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/manifest.json | MDN Web Docs (Mozilla) | WebExtensions manifest.json & Cross-Browser Compatibility (current) | 2026-12-21 | Cross-browser Manifest V3 schema, storage, activeTab, and Firefox/Safari portability notes |
| https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle | Google Chrome for Developers | Extension Service Worker Lifecycle (current) | 2026-12-21 | Idle termination (~30s), top-level synchronous listener registration, and chrome.alarms |
