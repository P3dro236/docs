---
id: knowledge.backend.websockets
title: "Realtime Transport Protocols: WebSockets (RFC 6455), Server-Sent Events (SSE), and MQTT 5.0"
kind: knowledge
domain: backend
status: active
version: 0.1.0
aliases: [websockets, rfc-6455, sse, server-sent-events, eventsource, mqtt, mqtt-5, realtime, knowledge.backend.sse, knowledge.backend.mqtt]
covers: [knowledge.backend.websockets, knowledge.backend.sse, knowledge.backend.mqtt]
tags: [backend, websockets, sse, mqtt, realtime, streaming]
depends_on: [core.security-policy, knowledge.security.sessions, knowledge.operations.caddy]
related: [knowledge.ai.structured-output, knowledge.backend.queues, knowledge.backend.resilience]
sources: ["https://datatracker.ietf.org/doc/html/rfc6455", "https://html.spec.whatwg.org/multipage/server-sent-events.html", "https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html", "https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html"]
updated: 2026-12-21
---

# Realtime Transport Protocols: WebSockets (RFC 6455), Server-Sent Events (SSE), and MQTT 5.0

## Problem, Applicability, and Counterexamples

Selects and hardens the simplest realtime push protocol matching actual directionality, device constraints, and network reliability—avoiding stateful WebSocket operational complexity when HTTP SSE or short polling is cleaner and cheaper.

**When to use**: Live notifications, AI token streaming, dashboards, collaborative editing, multiplayer/chat, remote hardware/device control, and intermittent IoT telemetry.

**When to avoid / Counterexamples**:
- **Do NOT deploy WebSockets** when data flows exclusively server -> client (notifications, job progress, LLM streaming, live tickers)—**SSE** traverses corporate proxies/HTTP/2 transparently, reconnects automatically, and requires zero custom framing!
- **Do NOT use any persistent push channel** when 10–30 second freshness suffices—plain conditional HTTP `GET` polling with `ETag` (`304 Not Modified`) keeps servers 100% stateless and scales trivially behind CDNs.

## Mechanism and Worked Example

### WebSockets (RFC 6455): Bidirectional Persistent Channels
Upgrades an HTTP connection (`101 Switching Protocols`) to a full-duplex framed TCP/TLS stream (`wss://`):
- **Best fit**: Low-latency, high-frequency bidirectional messaging (chat, collaborative cursors/CRDT sync, live device remote control, multiplayer games).
- **Six mandatory production engineering controls**:
  1. **Handshake origin & auth validation**: Browser WebSocket handshakes automatically attach cookies and do **not** trigger CORS preflight—always validate the **`Origin` header strictly** against your exact allowlist to prevent **Cross-Site WebSocket Hijacking (CSWSH)**! Never pass long-lived bearer secrets in `?token=...` query strings (leaks in proxy/server access logs); use `HttpOnly` cookies or short-lived single-use ticket tokens minted over authenticated `POST /ws-ticket`.
  2. **Re-authorization on privilege revocation**: A live WebSocket bypasses HTTP middleware after handshake—periodically re-verify session/subscription permissions or forcibly close sockets upon logout/role change!
  3. **Heartbeats (`ping`/`pong`)**: TCP connections die silently behind NATs/load balancers; send server `ping` frames every 20–30s and terminate unresponsive zombie sockets cleanly.
  4. **Backpressure & frame size limits**: Enforce strict `maxPayload` (e.g., 64 KiB) and inspect `bufferedAmount`—disconnect slow consumers whose send buffers grow unbounded so one stalled client cannot OOM the server!
  5. **Horizontal fan-out**: Once running `> 1` backend replica, publish room/channel broadcasts through a lightweight pub/sub bus (**Valkey/Redis Pub/Sub**, **NATS**, or PostgreSQL `LISTEN/NOTIFY` at modest scale).
  6. **Graceful deploy drain**: On `SIGTERM`, notify clients to reconnect with randomized jitter (`0–5s`) so rolling deploys do not cause a synchronized reconnect thundering herd.

### Server-Sent Events (SSE): Unidirectional HTTP Streaming
Defined by the **WHATWG HTML Living Standard**: streams UTF-8 `text/event-stream` lines (`id:`, `event:`, `data:`, `retry:`) over plain HTTP/2 (multiplexes multiple streams over a single TCP connection, eliminating the legacy HTTP/1.1 6-connection-per-origin browser cap!).
- **Built-in resilience**: Browser `EventSource` automatically reconnects and sends **`Last-Event-ID`** so servers can replay missed events from a bounded short-lived ring buffer/log without client glue code.
- **Reverse-proxy & timeout checklist**: Set `Content-Type: text/event-stream`, `Cache-Control: no-cache, no-transform`, disable edge buffering (`flush_interval -1` in Caddy / `X-Accel-Buffering: no` in Nginx, see [Reverse Proxies](../operations/reverse-proxies-caddy-nginx-traefik.md)), send periodic comment heartbeats (a `: keepalive` comment line followed by a blank line, every 15–25s) to prevent idle proxy timeouts, and honor `req.on('close')` to free upstream resources/subscriptions immediately!
- **Auth caveat**: Native browser `EventSource` cannot set custom `Authorization` headers (uses cookies naturally on same-origin); when bearer headers or `POST` bodies (like LLM prompts) are required, consume SSE via standard `fetch()` `ReadableStream` parsing.

### MQTT 5.0: Lightweight Pub/Sub for Constrained & IoT Devices
**OASIS MQTT v5.0** runs minimal binary-framed topic pub/sub (`devices/{tenant}/{id}/telemetry`) over TLS TCP (port `8883`) or MQTT-over-WebSockets:
- **Best fit**: Embedded/IoT hardware, unreliable cellular/Wi-Fi links, battery-constrained sensors, and local hardware/audio controller telemetry.
- **Key MQTT 5.0 primitives**:
  - **QoS levels**: `QoS 0` (at-most-once, high-rate disposable telemetry), `QoS 1` (at-least-once, commands/alerts—requires idempotent receivers), `QoS 2` (exactly-once 4-way handshake—high latency, use rarely).
  - **Retained messages**: Broker stores the last known status message on a topic so newly connecting dashboards receive immediate device state.
  - **Last Will and Testament (LWT)**: Broker automatically publishes an `"offline"` status message if a device drops uncleanly without `DISCONNECT`.
  - **MQTT 5.0 improvements over 3.1.1**: Shared Subscriptions (load-balance topic ingestion across backend worker pools!), Message Expiry Interval, Session Expiry, Reason Codes, and User Properties (enables W3C `traceparent` propagation!).
- **Security invariant**: Enforce **TLS 1.3**, per-device credentials or **mTLS client certificates**, and strict **broker topic ACLs** (`device X` may publish ONLY to `devices/{tenant}/X/#`, never subscribe to `#` wildcard!).

### Objective Protocol Decision Matrix
| Requirement | Best Protocol | Why |
|---|---|---|
| Infrequent updates (>= 10–30s lag OK) | **Conditional HTTP Polling (`ETag`)** | 100% stateless, CDN-cacheable, zero open sockets |
| Server -> Client push, LLM streams, live feeds | **SSE (`text/event-stream`)** | Plain HTTP/2, auto-reconnect + `Last-Event-ID`, easy proxies |
| Low-latency bidirectional web/app interaction | **WebSockets (`wss://`)** | Full-duplex minimal framing after upgrade |
| Embedded hardware / flaky wireless / fan-out telemetry | **MQTT 5.0 (over TLS)** | Tiny wire footprint, LWT, retained state, QoS 0/1, shared subscriptions |

**Worked Example (SSE endpoint with keepalive, `Last-Event-ID`, and disconnect cleanup in TypeScript):**

```typescript
// Tested with a stub bus — SSE stream with proxy flush, replay without a gap, heartbeat, and cleanup
export async function handleInvoiceStream(req: HttpReq, res: HttpRes, bus: EventBus, tenantId: string) {
  res.writeHead(200, {
    "Content-Type": "text/event-stream; charset=utf-8",
    "Cache-Control": "no-cache, no-transform",
    "X-Accel-Buffering": "no", // Disables Nginx proxy buffering
  });
  const send = (id: string, event: string, data: unknown) => {
    if (!res.writableEnded) res.write(`id: ${id}\nevent: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
  };

  // Subscribe before replaying. In the opposite order, an event published between the two calls is lost.
  let pending: [string, string, unknown][] | null = [];
  const unsubscribe = bus.subscribe(tenantId, (id, event, data) => {
    if (pending) pending.push([id, event, data]);
    else send(id, event, data);
  });
  const heartbeat = setInterval(() => res.write(": keepalive\n\n"), 20_000);
  const cleanup = () => {
    clearInterval(heartbeat);
    unsubscribe();
    res.end();
  };
  req.on("close", cleanup);

  const replayed = new Set<string>();
  const lastEventId = req.headers["last-event-id"];
  try {
    if (typeof lastEventId === "string") {
      const complete = await bus.replaySince(tenantId, lastEventId, (id, event, data) => { replayed.add(id); send(id, event, data); });
      // The buffer no longer holds that ID: events are missing. Tell the client to reload its data.
      if (!complete) res.write("event: resync\ndata: {}\n\n");
    }
  } catch {
    return cleanup(); // the browser reconnects with the same Last-Event-ID
  }
  for (const [id, event, data] of pending) if (!replayed.has(id)) send(id, event, data);
  pending = null;
}
```

**Decision: who detects a lost event?** `Last-Event-ID` only reports where the client stopped. If the client returns after the replay buffer has dropped that ID, continuing silently from "now" loses events. The server must detect the gap and say so, as `resync` does above; the client then loads the current state over HTTP and continues. WebSocket has neither reconnection nor replay: add a sequence number to each message, send the last one seen after reconnecting, and apply the same rule. Redis Pub/Sub and `LISTEN/NOTIFY` keep no history, so replay needs a stream, a table, or a log. Prefer SSE when only the server sends events, and WebSocket when the client also sends often.

## Implementation Cost and Maintenance

- **Setup & maintenance**: Lowest for Polling and SSE; Medium for multi-replica WebSockets (pub/sub fan-out + sticky/stateless session tickets + connection-count monitoring); Medium for managed/self-hosted MQTT brokers (`EMQX`, `Mosquitto`, `HiveMQ`, AWS IoT Core).
- **Performance & scalability**: Persistent connections consume file descriptors and memory (`~10–50 KiB` per idle socket in Node/Go); raise OS `ulimit -n` / `somaxconn`, monitor active connection counts and send-buffer memory, and use randomized reconnect jitter to survive fleet restarts.
- **Testing strategy**: Test CSWSH cross-origin rejection on WebSocket handshakes, slow-consumer backpressure disconnection, SSE `Last-Event-ID` gap replay, reverse-proxy immediate chunk flush, and MQTT topic ACL isolation (device A cannot publish/subscribe to device B's topic).

## Risks, Anti-Patterns, and Compatible Approaches

- **Anti-patterns & recurring mistakes**: Skipping `Origin` verification on cookie-authenticated WebSockets (CSWSH vulnerability!); putting bearer JWTs in WebSocket/SSE URL query strings (logged in plaintext!); leaving idle WebSockets without heartbeats (silent memory/FD leaks); forgetting to unsubscribe listeners on `req.on('close')` (classic server memory leak); broadcasting unthrottled bursts without backpressure; allowing wildcard `#` topic subscriptions on multi-tenant MQTT brokers; running SSE behind buffering proxies without `flush_interval -1` / `X-Accel-Buffering: no`.
- **Multi-agent guidance**: Always default to **Polling -> SSE -> WebSockets -> MQTT** in order of increasing stateful complexity; require every WebSocket handler diff to include `Origin` check, auth ticket/cookie, heartbeat, max payload limit, and cleanup on `close`.
- **Compatible approaches**: Pair with [Structured Output and Streaming](../ai/structured-output-and-streaming.md), [Reverse Proxies](../operations/reverse-proxies-caddy-nginx-traefik.md), and [Secrets, Keys, and TLS](../security/secrets-keys-and-tls.md).

## Simpler Alternatives and Migration Path

- **Minimal default**: Conditional HTTP `GET` polling with `ETag` when sub-second push is unneeded; **SSE over HTTP/2** for server push & AI streaming; WebSockets strictly for true bidirectional interactivity.
- **Migration path**: Conditional polling -> SSE with `Last-Event-ID` -> WebSockets + Valkey/NATS pub/sub fan-out when bidirectional state demands it; MQTT 5.0 broker for constrained hardware fleets.
- **Validation checklist**:
  - [ ] Protocol choice matches directionality and freshness requirements (no WebSockets for simple one-way push).
  - [ ] WebSocket handshakes enforce exact `Origin` allowlists, non-URL auth, heartbeats, `maxPayload`, and backpressure disconnect.
  - [ ] SSE responses disable proxy buffering, emit periodic keepalives, and clean up subscriptions on client disconnect.
  - [ ] MQTT brokers enforce TLS 1.3, per-device identity, and strict tenant/device topic ACLs.

## Versioned Primary References

| URL | Author / Organization | Version / Edition | Retrieved | Claim Supported |
|---|---|---|---|---|
| https://datatracker.ietf.org/doc/html/rfc6455 | IETF HyBi Working Group | RFC 6455: The WebSocket Protocol | 2026-12-21 | WebSocket handshake, framing, ping/pong heartbeats, and close semantics |
| https://html.spec.whatwg.org/multipage/server-sent-events.html | WHATWG | HTML Living Standard — Server-Sent Events | 2026-12-21 | text/event-stream format, EventSource automatic reconnection, and Last-Event-ID resume |
| https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html | OASIS | MQTT Version 5.0 Standard | 2026-12-21 | QoS 0/1/2, retained messages, LWT, shared subscriptions, and message expiry |
| https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html | OWASP Foundation | OWASP WebSocket Security Cheat Sheet (current) | 2026-12-21 | CSWSH Origin header verification, ticket-based auth, and message size/rate defenses |
