# COVERAGE.md

Inventario de cobertura de `discord.rt` frente a la especificación oficial de Discord (REST v10, Gateway v10, Voice, DAVE).

Estado: `hecho` = implementado y con test/selftest en `src/all/` o cubierto por CI; `parcial` = existe pero incompleto; `falta` = no implementado.

Generado/revisado manualmente a partir del código en `src/all/` (commit de referencia: rama `main`).

## Resumen
- REST: 224 métodos raw públicos + 39 helpers tipados (`*_typed`).
- Modelos/decoders: 628 funciones/métodos públicos en `model.rt`.
- Gateway: parser de payloads, dispatch/session/state, constantes de eventos, WS.
- Voice: gateway voice, UDP, RTP, crypto/modos, sesión media; DAVE protocolo/sesión + key schedule/ratchet/E2EE frame crypto (runtime MLS de grupo interno añadido en `mls.rt`; interoperabilidad byte a byte con RFC 9420/vectores oficiales pendiente).

## REST por recurso

### Application / OAuth2
- Total métodos: 28
- [parcial] `consume_entitlement`
- [parcial] `create_application_emoji`
- [parcial] `create_test_entitlement`
- [parcial] `delete_application_emoji`
- [parcial] `delete_test_entitlement`
- [parcial] `edit_application_command_permissions`
- [parcial] `edit_current_application`
- [parcial] `exchange_oauth2_token`
- [parcial] `get_application_activity_instance`
- [parcial] `get_application_command_permissions`
- [parcial] `get_application_emoji`
- [parcial] `get_current_application`
- [parcial] `get_current_oauth2_application`
- [parcial] `get_current_oauth2_authorization`
- [parcial] `get_current_user_application_role_connection`
- [parcial] `get_entitlement`
- [parcial] `get_oauth2_authorization`
- [parcial] `get_sku_subscription`
- [parcial] `list_application_emojis`
- [parcial] `list_application_role_connection_metadata`
- [parcial] `list_entitlements`
- [parcial] `list_guild_application_command_permissions`
- [parcial] `list_sku_subscriptions`
- [parcial] `list_skus`
- [parcial] `modify_application_emoji`
- [parcial] `revoke_oauth2_token`
- [parcial] `update_application_role_connection_metadata`
- [parcial] `update_current_user_application_role_connection`

### Audit Log
- Total métodos: 4
- [hecho] `get_audit_log` (con filtros de query)
- [parcial] `get_audit_log_limit`
- [hecho] `list_audit_log_entries`
- [parcial] `list_audit_log_entries_limit`

### Auto Moderation
- Total métodos: 5
- [hecho] `create_auto_moderation_rule` (+ typed helper)
- [hecho] `delete_auto_moderation_rule`
- [hecho] `get_auto_moderation_rule`
- [hecho] `list_auto_moderation_rules`
- [hecho] `modify_auto_moderation_rule` (+ typed helper)

### Channel / Messages / Threads / Invites / Pins / Reactions / Polls
- Total métodos: 36
- [hecho] `bulk_delete_messages` (+ typed body/helper)
- [hecho] `create_message` (payload tipado completo: content/tts/embeds/allowed_mentions/message_reference/components/sticker_ids/attachments metadata/flags/enforce_nonce/nonce/poll + builder + helper tipado + tests)
- [hecho] `create_own_reaction` (typed helper)
- [hecho] `crosspost_message` (typed)
- [hecho] `delete_all_reactions` (typed helper)
- [hecho] `delete_channel` (typed helper)
- [hecho] `delete_channel_permission` (typed helper)
- [hecho] `delete_message` (typed)
- [hecho] `delete_own_reaction` (typed helper)
- [hecho] `edit_channel_permissions` (+ typed helper)
- [hecho] `edit_message` (+ typed helper)
- [hecho] `expire_poll` (+ typed helper)
- [hecho] `follow_announcement_channel` (+ typed helper)
- [parcial] `get_channel`
- [hecho] `get_channel_message` (typed alias)
- [parcial] `get_message`
- [hecho] `get_poll_answer_voters` (+ typed query/helper)
- [hecho] `get_reactions` (+ typed query/helper)
- [hecho] `get_reactions` limit/query cubierto por `GetReactionsQuery`
- [hecho] `join_thread` (typed)
- [hecho] `leave_thread` (typed)
- [hecho] `list_active_threads` (typed helper)
- [hecho] `list_channel_message_pins` (+ typed query/helper)
- [parcial] `list_channel_messages`
- [parcial] `list_channel_messages_limit`
- [hecho] `list_joined_private_archived_threads` (+ typed query/helper)
- [hecho] `list_pinned_messages`/pins nuevos (typed response)
- [hecho] `list_private_archived_threads` (+ typed query/helper)
- [hecho] `list_public_archived_threads` (+ typed query/helper)
- [hecho] `modify_channel` (+ typed helper)
- [hecho] `pin_channel_message`/`pin_message` (typed helper)
- [hecho] `pin_message` (typed helper, endpoint nuevo)
- [hecho] `start_thread` (+ typed helper)
- [hecho] `trigger_typing` (typed helper)
- [hecho] `unpin_channel_message`/`unpin_message` (typed helper)
- [hecho] `unpin_message` (typed helper, endpoint nuevo)

### Emoji
- Total métodos: 5
- [hecho] `create_guild_emoji` (+ typed helper)
- [parcial] `delete_guild_emoji`
- [parcial] `get_guild_emoji`
- [parcial] `list_guild_emojis`
- [hecho] `modify_guild_emoji` (+ typed helper)

### Entitlement / SKU / Subscription
- Total métodos: 0

### Guild (core, roles, members, bans, prune, widget, welcome, onboarding, templates, integrations, vanity, incidents)
- Total métodos: 62
- [hecho] `add_guild_member` (+ typed helper)
- [parcial] `add_guild_member_role`
- [hecho] `add_thread_member` (typed)
- [hecho] `begin_guild_prune` (+ typed helper)
- [parcial] `bulk_ban`
- [parcial] `create_guild`
- [hecho] `create_guild_ban` (+ typed helper)
- [hecho] `create_guild_channel` (+ typed helper)
- [parcial] `create_guild_from_template`
- [hecho] `create_guild_role` (+ typed helper)
- [hecho] `create_guild_template` (+ typed helper)
- [parcial] `delete_guild`
- [parcial] `delete_guild_integration`
- [parcial] `delete_guild_role`
- [parcial] `delete_guild_template`
- [parcial] `get_current_guild_member`
- [parcial] `get_current_user_guild_member`
- [parcial] `get_guild`
- [parcial] `get_guild_ban`
- [parcial] `get_guild_member`
- [parcial] `get_guild_member_verification`
- [parcial] `get_guild_onboarding`
- [parcial] `get_guild_preview`
- [parcial] `get_guild_prune_count`
- [parcial] `get_guild_role`
- [parcial] `get_guild_role_member_counts`
- [parcial] `get_guild_template`
- [parcial] `get_guild_vanity_url`
- [parcial] `get_guild_welcome_screen`
- [parcial] `get_guild_widget`
- [parcial] `get_guild_widget_settings`
- [parcial] `leave_guild`
- [parcial] `list_guild_bans`
- [parcial] `list_guild_channels`
- [parcial] `list_guild_integrations`
- [parcial] `list_guild_members`
- [parcial] `list_guild_members_limit`
- [parcial] `list_guild_roles`
- [parcial] `list_guild_templates`
- [hecho] `list_thread_members` (+ typed query/helper)
- [parcial] `modify_current_member_nickname`
- [parcial] `modify_guild`
- [hecho] `modify_guild_channel_positions` (+ typed helper)
- [hecho] `modify_guild_incident_actions` (+ typed helper)
- [hecho] `modify_guild_member` (+ typed helper)
- [parcial] `modify_guild_member_verification`
- [parcial] `modify_guild_mfa`
- [hecho] `modify_guild_onboarding` (+ typed helper)
- [hecho] `modify_guild_role` (+ typed helper)
- [hecho] `modify_guild_role_positions` (+ typed helper)
- [hecho] `modify_guild_template` (+ typed helper)
- [hecho] `modify_guild_welcome_screen` (+ typed helper)
- [hecho] `modify_guild_widget_settings` (+ typed helper)
- [parcial] `remove_guild_ban`
- [parcial] `remove_guild_member`
- [parcial] `remove_guild_member_role`
- [hecho] `remove_thread_member` (typed)
- [parcial] `search_guild_members`
- [parcial] `search_guild_members_query`
- [parcial] `search_guild_messages`
- [parcial] `search_guild_messages_query`
- [parcial] `sync_guild_template`

### Guild Scheduled Event
- Total métodos: 6
- [hecho] `create_guild_scheduled_event` (+ typed helper)
- [hecho] `delete_guild_scheduled_event`
- [hecho] `get_guild_scheduled_event`
- [hecho] `list_guild_scheduled_event_users`
- [hecho] `list_guild_scheduled_events`
- [hecho] `modify_guild_scheduled_event` (+ typed helper)

### Invite
- Total métodos: 7
- [hecho] `create_channel_invite` (+ typed helper)
- [hecho] `delete_invite`
- [hecho] `get_invite` (con query params)
- [parcial] `get_invite_target_users_job_status`
- [hecho] `list_channel_invites`
- [hecho] `list_guild_invites`
- [parcial] `modify_invite_target_users`

### Soundboard
- Total métodos: 7
- [hecho] `create_guild_soundboard_sound` (+ typed helper)
- [parcial] `delete_guild_soundboard_sound`
- [parcial] `get_guild_soundboard_sound`
- [parcial] `list_default_soundboard_sounds`
- [parcial] `list_guild_soundboard_sounds`
- [hecho] `modify_guild_soundboard_sound` (+ typed helper)
- [hecho] `send_soundboard_sound` (+ typed helper)

### Stage Instance
- Total métodos: 5
- [hecho] `create_stage_instance` (+ typed helper)
- [hecho] `delete_stage_instance`
- [hecho] `get_stage_instance`
- [parcial] `list_stage_instances`
- [hecho] `modify_stage_instance` (+ typed helper)

### Sticker
- Total métodos: 9
- [parcial] `create_guild_sticker`
- [parcial] `delete_guild_sticker`
- [parcial] `get_guild_sticker`
- [parcial] `get_sticker`
- [parcial] `get_sticker_pack`
- [parcial] `list_guild_stickers`
- [parcial] `list_nitro_sticker_packs`
- [parcial] `list_sticker_packs`
- [hecho] `modify_guild_sticker` (+ typed helper)

### User / DM / Connections
- Total métodos: 15
- [hecho] `add_group_dm_recipient` (+ typed helper)
- [parcial] `bulk_ban_users`
- [hecho] `create_dm` (+ typed helper)
- [hecho] `delete_user_reaction` (typed helper)
- [parcial] `get_current_user`
- [parcial] `get_current_user_voice_state`
- [parcial] `get_user`
- [parcial] `get_user_voice_state`
- [parcial] `list_current_user_connections`
- [parcial] `list_current_user_guilds`
- [parcial] `list_current_user_guilds_limit`
- [hecho] `modify_current_user` (+ typed helper)
- [hecho] `modify_current_user_voice_state` (+ typed helper)
- [hecho] `modify_user_voice_state` (+ typed helper)
- [parcial] `remove_group_dm_recipient`

### Voice (REST)
- Total métodos: 3
- [parcial] `list_guild_voice_regions`
- [hecho] `list_voice_regions`
- [parcial] `update_voice_channel_status`

### Webhook
- Total métodos: 15
- [hecho] `create_webhook` (+ typed helper)
- [parcial] `delete_webhook`
- [parcial] `delete_webhook_message`
- [parcial] `delete_webhook_with_token`
- [parcial] `edit_webhook_message`
- [parcial] `execute_webhook`
- [parcial] `execute_webhook_github`
- [parcial] `execute_webhook_slack`
- [parcial] `get_webhook`
- [parcial] `get_webhook_message`
- [parcial] `get_webhook_with_token`
- [parcial] `list_channel_webhooks`
- [parcial] `list_guild_webhooks`
- [hecho] `modify_webhook` (+ typed helper)
- [hecho] `modify_webhook_with_token` (+ typed helper)

### Gateway (REST/bootstrap)
- Total métodos: 2
- [parcial] `get_gateway`
- [parcial] `get_gateway_bot`

### Application Commands / Interactions
- Total métodos: 15
- [hecho] `bulk_overwrite_global_commands` (+ typed helper)
- [hecho] `bulk_overwrite_guild_commands` (+ typed helper)
- [hecho] `create_global_command` (+ typed helper)
- [parcial] `create_interaction_response`
- [hecho] `delete_global_command`
- [hecho] `delete_guild_command`
- [parcial] `delete_original_interaction_response`
- [hecho] `edit_global_command` (+ typed helper)
- [hecho] `edit_guild_command` (+ typed helper)
- [parcial] `edit_original_interaction_response`
- [hecho] `get_global_command`
- [hecho] `get_guild_command`
- [parcial] `get_original_interaction_response`
- [hecho] `list_global_commands` (con `with_localizations`)
- [hecho] `list_guild_commands` (con `with_localizations`)

## Gateway
- [hecho] Payload base (op/d/t/s) y helpers de parseo (`gateway.rt`).
- [hecho] Sesión completa: identify (`IdentifyOptions`/`identify_json_ex`), resume, heartbeat con detección zombie, reconnect, Invalid Session, builders OP 3/4/8/31/43 (presence, voice state, chunking, soundboard, channel info) y envíos desde `GatewaySession` (`gateway_session.rt`, `gateway.rt`) con tests.
- [hecho] WS cliente (`gateway_ws.rt`, `ffi/gateway_ws.c`).
- [hecho] Dispatch tipado exhaustivo: `TypedDispatch::parse_typed` (79 eventos oficiales) + constantes `EVENT_*` completas (`gateway.rt`, `gateway_events.rt`) con tests.
- [hecho] Caché opcional (`cache.rt`): guilds, channels (índice por guild), roles, members, users y mensajes con límite configurable por canal (`DEFAULT_MESSAGE_CACHE_LIMIT` = 200), cascadas al eliminar guild/canal y `apply_dispatch` para GUILD_*, CHANNEL_*, THREAD_*, GUILD_ROLE_*, GUILD_MEMBER*, GUILD_MEMBERS_CHUNK, MESSAGE_*, USER_UPDATE con tests.
- [hecho] Sharding y reconexión: `ShardSpec`, `ShardRuntime` y `ShardManager` (identify con `shard:[id,count]`, `IdentifyLimiter` de `max_concurrency` por ventana de 5s, `ReconnectBackoff` exponencial con tope, códigos de cierre fatales vs resumibles vs 1000, op 7/9, heartbeat zombie sin ACK, resume/fresh, `from_gateway_bot`) con tests (`gateway_shard.rt`).
- [hecho/parcial] Modelos de payload por dispatch cubiertos (completos y parciales); intents en `intents.rt`.

## Voice
- [hecho] Voice gateway handshake completo: Hello/Identify/Ready (modos negociados), discovery UDP, Select Protocol una sola vez, Session Description con `secret_key()` tipada, Speaking, Heartbeat con detección zombie y Resume (`voice_gateway.rt`) con tests.
- [hecho] UDP discovery/send/recv en Rattle puro con `std::net::UdpSocket` (`voice_udp.rt`), test loopback incluido; `ffi/voice_udp.c` eliminado.
- [hecho/parcial] RTP packet build/parse (`voice_rtp.rt`).
- [hecho] Cifrado/modos: xsalsa20_poly1305, xsalsa20_poly1305_suffix, xsalsa20_poly1305_lite_rtpsize, aead_aes256_gcm_rtpsize, aead_xchacha20_poly1305_rtpsize en Rattle puro (`voice_crypto.rt`, `crypto_aead.rt`, `crypto_hash.rt`, `crypto_curve.rt`); sin FFI C ni OpenSSL/libsodium.
- [hecho] Voice media session: construcción desde Session Description y renegociación con reset de contadores (`voice_media.rt`) con tests.
- [hecho/parcial] Flujo extremo a extremo (sin socket en tests) Hello→Identify→Ready→discovery→Select Protocol→Session Description→media; socket UDP real vía `voice_udp` (Rattle puro) y WS vía `gateway_ws` (FFI libcurl). Falta runtime MLS (abajo).

## DAVE / MLS (E2EE Voice)
- [hecho/parcial] Protocolo DAVE: opcodes oficiales 21-31 corregidos, framing ULEB128 (`encode/decode_uleb128`, frames de transición), sesión de transiciones con `SendTransitionReady`, prepare epoch y downgrade (`dave.rt`, `voice_gateway.rt`) con tests.
- [hecho/parcial] Runtime MLS de grupo (`src/all/mls.rt`): HPKE base mode DHKEM(X25519, HKDF-SHA256)+HKDF-SHA256+AES-128-GCM (sellado/opens, tamper), credenciales Basic, LeafNode/KeyPackage con firma Ed25519 y verificación, ratchet tree (resolución, direct path, copath, tree hash, parent hashes, unmerged leaves, update path con path secrets cifrados por HPKE), key schedule RFC 9420 (`joiner`/`welcome`/`epoch` + sender data/encryption/exporter/external/confirm/membership/resumption/init y exporter), `MlsGroup` (create, propose/add/remove, commit+welcome, join_from_welcome, process_commit con verificación de firma/confirmation tag, mensajes de aplicación con sender ratchet) y `DaveMlsRuntime` para opcodes 25–31 (external sender, key package, proposals, commit+welcome, announce, welcome, invalid) con tests de grupo de 2–4 miembros. Limitación honesta: es un runtime MLS propio autoconsistente (codificación TLS simplificada en algunos structs); falta validarlo contra vectores oficiales RFC 9420 y el formato binario exacto de DAVE para interoperar con el cliente de Discord. `voice_crypto` añade `x25519_public` sobre la implementación pura de `crypto_curve.rt`.
- [hecho] Runtime MLS/DAVE (RFC 9420): primitivas reales en Rattle puro (`crypto_hash.rt`: SHA-256/SHA-512/HMAC-SHA256/HKDF-SHA256; `crypto_aead.rt`: AES-128-GCM, AES-256-GCM, ChaCha20, HChaCha20, Poly1305, XChaCha20-Poly1305, Salsa20, HSalsa20, XSalsa20-Poly1305; `crypto_curve.rt`: X25519 y Ed25519 con aritmética de campo y escalares propios) verificadas contra vectores oficiales (FIPS 180, RFC 4231, RFC 5869, NIST GCM, RFC 8439, draft XChaCha20-Poly1305, RFC 7748, RFC 8032); key schedule por época (`expand_with_label`/`derive_secret`, secretos confirm/membership/init/exporter/external/resumption, `epoch_secret_from_commit`), exporter DAVE (`Discord Secure Frames v0`, user id LE64, 16 bytes) y ratchet de sender keys con cache por generación + frames E2EE (ciphertext||tag8||ULEB128 nonce||supplemental_size||0xFAFA) en `dave.rt`. Falta protocolo de grupo MLS completo (árbol de ratchet, propuestas/commit/welcome, HPKE, procesamiento real de opcodes 25-31).

## Components V2, modales y multipart
- [hecho] Builders hand-written de Components V2 (`components_v2.rt`): `MediaItem`, `TextDisplay`, `Thumbnail` (`ThumbnailSize`), `MediaGallery`/`MediaGalleryItem`, `File`, `Separator` (`SeparatorSpacing`), `Section` (`SectionAccessory` Button/Thumbnail), `Container` (`ContainerChild`), `Collapsible`/`CollapsibleItem`, `Label` (`LabelComponent`) y `ComponentV2`/`ComponentsV2`; validación con longitudes UTF-16 y límites oficiales, `to_json` y tests.
- [hecho] Componentes de modal (`modal_components.rt`): `ChoiceOption`, `RadioGroup` (21), `CheckboxGroup` (22), `Checkbox` (23), `FileUpload` (19) y `ColorPicker` (28) con builders, validación, `to_json` y tests; integrados en `Label`.
- [hecho] Multipart real de adjuntos: `ffi/rest_curl.c` arma `multipart/form-data` con `curl_mime` (formulario incremental, hasta 64 partes, validación de nombre/filename/content-type, POST/PATCH/PUT, `X-Audit-Log-Reason`); `rest.rt` expone `MultipartForm`, `MultipartFile`, `post/patch/put_multipart[_with_reason]`, `create_message_files` y `edit_message_files`; `rest_api.rt` agrega `create_message_with_files` y `edit_message_with_files`; tests loopback (`payload_json` + `files[0]`, PATCH con reason, validaciones y límites).

## Paridad de librería (capa de aplicación)
- [hecho] `format.rt`: helpers de markdown escapado, code blocks, menciones, timestamps, truncado UTF-16 y `Paginator` con tests.
- [hecho] `permissions_calc.rt`: permisos base (owner/admin/@everyone/roles) y overwrites de canal (rol/miembro) con tests.
- [hecho] `collectors.rt`: collectors de mensajes, componentes y reacciones con filtros, límite y timeout, con tests.
- [hecho] `framework.rt`: `Command`, `CommandOption`, `CommandRegistry` (JSON de registro y help), `CooldownTracker` y parseo de opciones de interacción, con tests.
- [hecho] `interaction_http.rt`: verificación de firmas Ed25519 de interacciones HTTP (timestamp + body) y parseo, con tests.
- [hecho] `client.rt`: `Client`, `ClientEvent` (decode de `MESSAGE_CREATE`/interacciones), `poll` con tick de heartbeat y helpers REST de mensajes; `GatewaySession::tick`.
- [hecho] `voice_e2ee.rt`: puente de opcodes 21–31 entre gateway de voz, `DaveSession` y `DaveMlsRuntime`, con cifrado/descifrado de frames E2EE entre pares y tests.
- [hecho] MLS endurecido contra vectores oficiales RFC 9420/9180 (cipher suite 1): `ExpandWithLabel`, `DeriveSecret`, `DeriveTreeSecret`, `RefHash`, `SignWithLabel`/`VerifyWithLabel`, `EncryptWithLabel`, key schedule y tree math verificados.
- [hecho] `.gitattributes`: Rattle marcado como Rust para GitHub Linguist, generados marcados y Python oculto de estadísticas; docs `docs/PARITY.md` y `docs/ARCHITECTURE.md`.

- [hecho] Crypto en Rattle puro: se eliminó `ffi/voice_crypto.c` y las dependencias OpenSSL/libsodium del build; random vía /dev/urandom, AES-GCM, XSalsa20-Poly1305, XChaCha20-Poly1305, X25519 y Ed25519 con tests de vectores oficiales.
- [hecho] UDP de voz en Rattle puro: `voice_udp.rt` usa `std::net::UdpSocket` con timeouts, cierre y test loopback; `ffi/voice_udp.c` eliminado.

## Pendientes principales (siguiente trabajo)
- Completar modelos/request/response tipados para endpoints marcados [parcial] (sin typed helper) por recurso completo.
- Completar eventos Gateway v10 faltantes y payloads tipados.
- Completar interoperabilidad byte a byte MLS/DAVE (GroupInfo/Welcome/Commit exactos contra vectores `welcome.json`/`messages.json`).
- Portar `scripts/generate_rest.py` a codegen Rattle y sustituir el resto del FFI C (`rest_curl.c`, `gateway_ws.c`).
- Voz completa: audio Opus/MP3, mezcla, escucha, reconexión de llamada; mock de Discord, ejemplos y pruebas formales.
- Añadir tests por cada recurso completado.

## Capa generada desde OpenAPI (discord-api-spec)
- [hecho] `api_*` en `src/all/rest_generated.rt`: 250 operaciones generadas desde `openapi.json` (rutas v10, params tipados, query/body opcionales, respuesta `JsonValue` decodificada o vacía) — lote commands+generated.
- [hecho] `model_generated.rt`: 486 decodificadores `from_json` desde OpenAPI, incluidos 32 enums de unión `ModelUnion*` con `from_json`/variantes, mapas tipados `Vec<(String, T)>`, `Snowflake` en refs `SnowflakeType`/`*_id` (excepto `custom_id`) y uniones const resueltas a primitivos (regenerar con `scripts/generate_rest.py`).
- [hecho] `typed_generated.rt`: 230 structs de request tipados con setters, getters, `to_json` y `from_json` (1149 propiedades), 22 enums de unión `ReqUnion*` con `to_json`/`from_json`/constructores/`as_*`, 45 query builders con URL encoding y 250 helpers `api_*_typed` con respuesta tipada + tests en `typed_checks.rt`.
- [hecho] `enums_generated.rt`: 93 namespaces de constantes para uniones const del OpenAPI (`*Values`, constantes, `is_known`, `count`).
- [hecho] Capa hand-written Guild/Webhook/Interactions: `guild_requests.rt` (`CreateGuildRequest`, `ModifyGuildRequest`, `GuildMemberListQuery`, `GuildMemberSearchQuery`, `GuildBanListQuery`, `GuildPruneCountQuery`, `GuildWidgetImageQuery` y helpers `guild_*`), `webhooks_layer.rt` (`WebhookExecuteBody`, `WebhookExecuteQuery`, `WebhookMessageEditBody`, `WebhookMessageQuery` y helpers `webhook_*`) e `interactions_layer.rt` (`InteractionResponse`, `InteractionCallbackData`, `AutocompleteChoice`, `FollowupMessageBody` y helpers `interaction_*`) con tests.
- Los helpers tipados a mano (`*_typed`) siguen siendo la vía principal por dominio; la capa generada garantiza cobertura completa de la spec.
