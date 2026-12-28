# discord.rt — Parity status

Estado honesto de la cobertura frente a Discord API v10 (REST, Gateway, Voice, DAVE/MLS) y frente al alcance de una librería tipo discord.js. Se actualiza con cada bloque.

## REST v10

- Generado desde OpenAPI oficial (`discord/discord-api-spec`): 250 operaciones `api_*`, 250 helpers `api_*_typed`, 45 query builders, 230 structs de request con `to_json`/`from_json`, 22 uniones de request y 32 de response, 486 decoders y 93 namespaces de constantes.
- Codegen Rattle (`codegen/`): `gen_rest` portada y verificada (salida idéntica a `rest_generated.rt`); faltan portar `model_generated`, `typed_generated` y `enums_generated` para retirar `scripts/generate_rest.py`.
- Helpers hand-written por operación: 250/250 (`rest_api.rt`, `rest_resources*.rt`, `rest_api_extra.rt`, `guild_requests.rt`, `webhooks_layer.rt`, `interactions_layer.rt`), además de la capa generada.
- Transporte REST/Gateway/WebSocket: `ffi/rest_curl.c` y `ffi/gateway_ws.c` (libcurl). UDP de voz en Rattle puro (`voice_udp.rt`, `std::net::UdpSocket`). Buckets de rate limit y reintentos, `X-Audit-Log-Reason`, multipart real con `curl_mime` (`MultipartForm`, `MultipartFile`, `create_message_with_files`, `edit_message_with_files`).
- Cripto (SHA-256/512, HMAC, HKDF, AES-128/256-GCM, ChaCha20/XChaCha20-Poly1305, Salsa20/XSalsa20-Poly1305, X25519, Ed25519) 100% en Rattle puro (`crypto_hash.rt`, `crypto_aead.rt`, `crypto_curve.rt`, `voice_crypto.rt`), verificada contra vectores oficiales; `ffi/voice_crypto.c` eliminado.
- Capa hand-written: Guild core, Webhooks, Interactions, Messages create/edit, Components V2 y componentes de modal.

## Gateway v10

- Parser y estado de sesión, 79 eventos tipados (`TypedDispatch`), resume/reconnect, heartbeat zombie, opcodes 1/2/3/4/6/7/8/9/10/11/31/43.
- Sharding: `ShardSpec`, `ShardRuntime`, `ShardManager`, identify con `[id, count]`, `IdentifyLimiter` (max_concurrency / 5 s), backoff exponencial, close codes fatales/resumibles.
- Caché opcional con ingesta de dispatches (guilds, channels, roles, members, users, mensajes acotados).
- Cliente alto nivel: `Client`, `ClientEvent`, `poll` (tick + step), helpers REST de mensajes.

## Interacciones y comandos

- `InteractionResponse` (tipos 1–12), `InteractionCallbackData`, `AutocompleteChoice`, `FollowupMessageBody`, helpers REST.
- Verificación de firma HTTP Ed25519 (`verify_discord_signature`, `verify_and_parse`) con formato timestamp+cuerpo.
- Framework: `Command`, `CommandOption`, `CommandRegistry`, `CooldownTracker`, parseo de opciones de interacción y `help_text`.

## Componentes, embeds y helpers

- Builders tipados: Embed, ActionRow, Button, StringSelect, EntitySelect, TextInput, Modal.
- Components V2: Container, Section, TextDisplay, Thumbnail, MediaGallery, File, Separator, Collapsible, Label, ComponentV2/ComponentsV2.
- Modal: RadioGroup, CheckboxGroup, Checkbox, FileUpload, ColorPicker.
- Helpers de formato: markdown escapado, code blocks, menciones, timestamps, paginación.

## Permisos y collectors

- Cálculo de permisos base por roles/@everyone/owner/administrator y overwrites de canal (rol/@everyone/miembro).
- Collectors de mensajes, componentes y reacciones con filtros, límite y timeout.

## Voice y DAVE/MLS

- Voice gateway (handshake, UDP discovery, RTP, modos de cifrado), media session.
- DAVE: opcodes 21–31, ULEB128, transiciones, key schedule, ratchet de sender keys, frames E2EE.
- MLS runtime propio (`mls.rt`): HPKE base (DHKEM X25519 + HKDF-SHA256 + AES-128-GCM), primitivas RFC 9420 exactas verificadas contra vectores oficiales (`ExpandWithLabel`, `DeriveSecret`, `DeriveTreeSecret`, `RefHash`, `SignWithLabel`, `EncryptWithLabel`), key schedule verificado contra vector oficial (cipher suite 1), tree math verificado contra vectores oficiales, ratchet tree, key packages firmados, commits/welcomes y mensajes de aplicación.
- `VoiceE2eeBridge`: enruta opcodes 21–31 del gateway de voz entre `DaveSession` y `DaveMlsRuntime` y cifra/descifra frames de voz extremo a extremo.

## Pendiente (siguiente trabajo)

- [ ] Portar `scripts/generate_rest.py` (Python) a un codegen en Rattle y eliminar Python del repo.
- [ ] Sustituir el resto del FFI C (`ffi/rest_curl.c`, `gateway_ws.c`) por implementaciones en Rattle puro (TLS 1.3, HTTP, WebSocket).
- [ ] Voz completa: audio Opus/MP3, mezcla, escucha, reconexión de llamada.
- [ ] Mock de Discord para tests sin token, ejemplos y guías de uso.
- [ ] Interoperabilidad byte a byte MLS/DAVE con el cliente real de Discord (vectores `messages.json`/`welcome.json`).
- [ ] Pruebas formales (specs AnTT) de módulos puros.
