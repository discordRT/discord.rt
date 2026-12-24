# Roadmap

Status checklist based on what is currently implemented in `main`. This is directional, not a release promise.

## REST v10

- [x] Blocking libcurl REST transport (`ffi/rest_curl.c`, `src/all/rest.rt`) with bot-token auth, TLS verification, bounded headers/body, and timeout.
- [x] Per-client in-memory rate-limit state, bucket/global waits, numeric `Retry-After`/reset handling, and bounded retries for 429/500/502/503/504.
- [x] REST v10 route catalog (`src/all/routes.rt`).
- [x] Typed REST API wrappers and error mapping (`src/all/rest_api.rt`, `src/all/model.rt`) for a small initial resource set.
- [ ] Remaining REST v10 resources, endpoints, request bodies, and typed response models.
- [ ] File uploads, multipart bodies, and richer query/response handling.
- [ ] Cross-process rate-limit coordination / shared request queue (if needed).

## Gateway v10

- [x] Gateway payload parsing and state machine (`src/all/gateway.rt`): Hello/Identify/Resume/Heartbeat/Dispatch/Invalid Session/Reconnect/close-code handling.
- [x] Gateway payload builders and limits.
- [x] libcurl WebSocket transport wrapper (`ffi/gateway_ws.c`, `src/all/gateway_ws.rt`) with WSS validation and bounded message reassembly.
- [ ] Real Gateway session loop (connect, identify/resume, heartbeat timing, receive loop, reconnect strategy).
- [ ] Full Gateway event coverage and typed event models (`developers/events/*`).
- [ ] Sharding, presence/update commands, and higher-level client abstractions.

## Voice v8 + DAVE

- [ ] Voice gateway connection and session lifecycle (official Voice spec).
- [ ] UDP/RTP transport, encryption, and speaking.
- [ ] DAVE support per official specification.
- [ ] Audio send/receive abstractions.

## Cross-cutting

- [ ] Broader typed models for Discord objects.
- [ ] More payload builders and validation coverage.
- [ ] End-to-end integration tests against Discord (manual/opt-in, never with committed tokens).
- [ ] Stable public API and packaging/release workflow.
