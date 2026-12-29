# discord.rt — Parity status

Estado honesto de la cobertura frente a Discord API v10 (REST, Gateway, Voice, DAVE/MLS) y frente al alcance de una librería tipo discord.js. Se actualiza con cada bloque.

## REST v10

- Generado desde OpenAPI oficial (`discord/discord-api-spec`): 250 operaciones `api_*`, 250 helpers `api_*_typed`, 45 query builders, 230 structs de request con `to_json`/`from_json`, 22 uniones de request y 32 de response, 486 decoders y 93 namespaces de constantes.
- Codegen Rattle (`codegen/`): genera los 4 archivos generados byte a byte desde la spec oficial con `bazel run //codegen:generate`; `scripts/generate_rest.py` eliminado (sin Python en el repo). El CI fija `discord/discord-api-spec` al commit `860a2708` y verifica que regenerar no deje diff.
- Helpers hand-written por operación: 250/250 (`rest_api.rt`, `rest_resources*.rt`, `rest_api_extra.rt`, `guild_requests.rt`, `webhooks_layer.rt`, `interactions_layer.rt`), además de la capa generada.
- Transporte REST/Gateway/WebSocket: 100% Rattle puro (`tls.rt`, `http.rt`, `websocket.rt`), sin libcurl ni FFI C. TLS 1.3 con verificación X.509, HTTP/1.1 con keep-alive/chunked/multipart y WebSocket RFC 6455 con masking, fragmentación y ping/pong. UDP de voz en Rattle puro (`voice_udp.rt`, `std::net::UdpSocket`). Buckets de rate limit y reintentos, `X-Audit-Log-Reason`, multipart real en Rattle puro (`MultipartForm`, `MultipartFile`, `create_message_with_files`, `edit_message_with_files`) y respuestas binarias (`RestClient::get_binary`/`RestBinaryResponse`, usado por `get_guild_widget_png`).
- Cripto (SHA-1/256/384/512, HMAC-SHA256/384, HKDF, AES-128/256-GCM, ChaCha20-Poly1305 RFC 8439, XChaCha20-Poly1305, Salsa20/XSalsa20-Poly1305, X25519, Ed25519) 100% en Rattle puro (`crypto_hash.rt`, `crypto_aead.rt`, `crypto_curve.rt`, `voice_crypto.rt`), verificada contra vectores oficiales; `ffi/voice_crypto.c` eliminado.
- Base para TLS 1.3 en Rattle puro (en `src/all/`, con tests): `base64.rt` (RFC 4648), `crypto_bigint.rt` (enteros de precisión arbitraria y modexp), `crypto_der.rt` (ASN.1 DER, OID, INTEGER, tiempo), `crypto_ecdsa.rt` (P-256/P-384, RFC 6979), `crypto_rsa.rt` (PKCS#1 v1.5 y RSA-PSS, MGF1), `x509.rt` (parseo de certificados, cadena y verificación de firma).
- Capa hand-written: Guild core, Webhooks, Interactions, Messages create/edit, Components V2 y componentes de modal.

## Gateway v10

- Parser y estado de sesión, 79 eventos tipados (`TypedDispatch`), resume/reconnect, heartbeat zombie, opcodes 1/2/3/4/6/7/8/9/10/11/31/43.
- Sharding: `ShardSpec`, `ShardRuntime`, `ShardManager`, identify con `[id, count]`, `IdentifyLimiter` (max_concurrency / 5 s), backoff exponencial, close codes fatales/resumibles.
- Caché opcional con ingesta de dispatches (guilds, channels, roles, members, users, mensajes acotados).
- Cliente alto nivel: `Client`, `ClientEvent`, `poll` (tick + step), helpers REST de mensajes.

## Interacciones y comandos

- `InteractionResponse` (tipos 1–12), `InteractionCallbackData`, `AutocompleteChoice`, `FollowupMessageBody`, helpers REST.
- Verificación de firma HTTP Ed25519 (`verify_discord_signature`, `verify_and_parse`) con formato timestamp+cuerpo.
- Comandos de aplicación: `AppCommand`, `AppCommandOption`, `AppCommandSet` (JSON oficial de registro), parseo de opciones de interacción y sincronización contra REST (`sync_global_commands`, `sync_guild_commands`).
- Runtime de Gateway: `GatewayRuntime` con sharding automático (`auto_runtime`/`connect_auto` desde GET /gateway/bot), identify limiter por `max_concurrency`, heartbeats, reconexión con backoff y eventos tipados por shard (`RuntimeEvent`, `TypedDispatch`).
- Rate limit REST: buckets por `X-RateLimit-Bucket` y major parameters, reintentos de 429 con `Retry-After` (por ruta y global, incluyendo `X-RateLimit-Scope`), backoff para 5xx y acelerador global proactivo (`with_global_throughput`, 50 req/s por defecto) compartido entre shards.
- Runtime de voz: `VoiceRuntime` sobre Voice Gateway v8 (HELLO/identify/resume, heartbeats con seq ack, READY → IP discovery UDP → SELECT_PROTOCOL → SESSION_DESCRIPTION), envío/recepción de Opus cifrado (`aead_aes256_gcm_rtpsize` y demás modos oficiales), `speaking`, tramas de silencio oficiales, reloj de audio a 20 ms (`AudioClock`) y `VoiceJoin` para emparejar VOICE_STATE_UPDATE + VOICE_SERVER_UPDATE.

## Componentes, embeds y helpers

- Builders tipados: Embed, ActionRow, Button, StringSelect, EntitySelect, TextInput, Modal.
- Components V2: Container, Section, TextDisplay, Thumbnail, MediaGallery, File, Separator, Collapsible, Label, ComponentV2/ComponentsV2.
- Modal: RadioGroup, CheckboxGroup, Checkbox, FileUpload, ColorPicker.
- Helpers de formato: markdown escapado, code blocks, menciones, timestamps, paginación.

## Permisos

- Cálculo de permisos base por roles/@everyone/owner/administrator y overwrites de canal (rol/@everyone/miembro).

## Voice y DAVE/MLS

- Voice gateway (handshake, UDP discovery, RTP, modos de cifrado), media session.
- DAVE: opcodes 21–31, ULEB128, transiciones, key schedule, ratchet de sender keys, frames E2EE.
- MLS runtime propio (`mls.rt`): HPKE base (DHKEM X25519 + HKDF-SHA256 + AES-128-GCM), primitivas RFC 9420 exactas verificadas contra vectores oficiales (`ExpandWithLabel`, `DeriveSecret`, `DeriveTreeSecret`, `RefHash`, `SignWithLabel`, `EncryptWithLabel`), key schedule verificado contra vector oficial (cipher suite 1), tree math verificado contra vectores oficiales, ratchet tree, key packages firmados, commits/welcomes y mensajes de aplicación.
- `VoiceE2eeBridge`: enruta opcodes 21–31 del gateway de voz entre `DaveSession` y `DaveMlsRuntime` y cifra/descifra frames de voz extremo a extremo.

## Pendiente (siguiente trabajo)

- [x] Sustituir el transporte C (`ffi/rest_curl.c`, `gateway_ws.c`) por implementaciones en Rattle puro (TLS 1.3, HTTP, WebSocket); FFI C eliminado por completo. Payload compression y `zlib-stream` transport compression soportadas con inflador DEFLATE/zlib en Rattle puro (`inflate.rt`, RFC 1951/1950 con adler32; `ZlibStream` con ventana compartida de 32 KB, `open_compressed`, `set_transport_compression`). Pendiente menor: `permessage-deflate` (extensión WS; no la exige el Gateway v10 JSON).
- [ ] Voz completa: audio Opus/MP3, mezcla, escucha, reconexión de llamada.
- [ ] Mock de Discord para tests sin token, ejemplos y guías de uso.
- [x] Interoperabilidad binaria RFC 9420 (`mls_wire.rt`): round-trip byte a byte de MLSMessage/Welcome/GroupInfo/KeyPackage/Commit/Proposals/GroupSecrets/ratchet tree contra `messages.json`, y `open_welcome` completo contra `welcome.json` suite 1 (HPKE + AEAD + firma + confirmation tag).
- [ ] Validación end-to-end contra el cliente real de Discord en una sesión de voz con DAVE activo.
- [ ] Pruebas formales (specs AnTT) de módulos puros.
