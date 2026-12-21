// src/preload.ts
var import_electron = require("electron");

// src/channels.ts
var channel = "app:get-version";

// node_modules/mitt/dist/mitt.mjs
function mitt_default(n) {
  return { all: n = n || /* @__PURE__ */ new Map(), on: function(t, e) {
    var i = n.get(t);
    i ? i.push(e) : n.set(t, [e]);
  }, off: function(t, e) {
    var i = n.get(t);
    i && (e ? i.splice(i.indexOf(e) >>> 0, 1) : n.set(t, []));
  }, emit: function(t, e) {
    var i = n.get(t);
    i && i.slice().map(function(n2) {
      n2(e);
    }), (i = n.get("*")) && i.slice().map(function(n2) {
      n2(t, e);
    });
  } };
}

// src/preload.ts
var bus = mitt_default();
import_electron.contextBridge.exposeInMainWorld("desktopApi", { getAppVersion: () => import_electron.ipcRenderer.invoke(channel), sandboxed: process.sandboxed, on: bus.on });
