# COVERAGE.md

## discord.rt

Librería de Discord escrita en Rattle puro. Cada función sale de la API oficial de Discord: REST desde su especificación OpenAPI, y Gateway, Voz y DAVE desde su documentación. No envuelve ni traduce otra librería.

No hay código C ni dependencias nativas. TLS 1.3, HTTP, WebSocket, UDP, compresión y criptografía están escritos en Rattle dentro del mismo repositorio.

Este archivo dice qué cubre la librería, qué queda fuera y cómo se comprobó cada parte. El listado de las 250 operaciones REST está al final, como apéndice.

Estado al commit `b7a29c8`: 74 módulos, 380 tests pasando, 4 bots de ejemplo que compilan.

## Cómo se usa

Tu bot depende de `//:discord` en Bazel e importa desde `discord::`:

```rust
use discord::{Client, Intents, MessageCreate, RuntimeEvent, TypedDispatch};

let client = Client::new(token, Intents::DEFAULT | Intents::MESSAGE_CONTENT)?;
let mut runtime = client.auto_runtime()?;
loop {
    for event in runtime.poll(now) {
        // RuntimeEvent::Event(shard, TypedDispatch::MessageCreate(message)) => ...
        // client.send_message(message.channel_id(), &reply)
    }
}
```

El fragmento está resumido; los programas completos y ejecutables están en `examples/` (`ping`, `slash`, `voice`, `quickstart`) y se explican en `docs/EXAMPLES.md`. Se corren con `DISCORD_TOKEN=... bazel run //examples/ping`.

## Qué puede hacer hoy

| Área | Estado | En palabras simples |
|---|---|---|
| REST (la API HTTP) | Completo | Las 250 operaciones oficiales tienen función: mensajes, canales, guilds, roles, webhooks, comandos, etc. |
| Rate limits | Completo | Respeta los límites de Discord sola: buckets por ruta, 429, límite global y freno de 50 req/s. |
| Archivos | Completo | Sube adjuntos (multipart) y descarga respuestas binarias como el PNG del widget. |
| Gateway (eventos en vivo) | Completo | Se conecta, mantiene el heartbeat, reconecta y reanuda sola. Entrega los 79 eventos oficiales ya tipados. |
| Sharding | Completo | Reparte el bot en varias conexiones automáticamente según lo que pida Discord. |
| Compresión del gateway | Completo | Soporta compresión por mensaje y `zlib-stream`. |
| Slash commands e interacciones | Completo | Registra comandos, responde interacciones, verifica firmas de interacciones HTTP. |
| Componentes y modales | Completo | Botones, selects, Components V2 y componentes de modal, con validación de límites. |
| Caché | Completo | Guarda guilds, canales, roles, miembros y mensajes si la activas. |
| Voz | Completo sin códec | Se une a un canal, negocia el cifrado y envía audio. Tú le entregas tramas Opus ya codificadas. |
| Voz cifrada extremo a extremo (DAVE/MLS) | Implementado, sin probar en vivo | Los formatos y la criptografía pasan los vectores oficiales. Falta una llamada real contra un cliente de Discord. |
| Red y criptografía | Completo | TLS 1.3, HTTP, WebSocket, UDP y toda la criptografía están escritos en Rattle. No hay código C ni librerías externas. |

## Qué no hace

- **No codifica ni decodifica audio.** No trae Opus ni MP3. Para sonar en un canal de voz hay que darle tramas Opus hechas por otro lado. Es una decisión de alcance: un códec de audio no es parte de la API de Discord.
- **DAVE no se ha probado contra Discord real.** Está verificado contra los vectores oficiales del estándar MLS (RFC 9420), pero nadie lo ha corrido todavía en una llamada de voz con personas conectadas. Hasta entonces, trátalo como no confirmado.
- **Solo Linux x86_64, solo con Bazel.** No hay paquete publicado ni otro sistema de build.
- **Tres funciones devuelven JSON sin tipar.** `get_invite_target_users` y `update_webhook` devuelven `JsonValue` porque la especificación oficial no define la forma de su respuesta.
- **No soporta `permessage-deflate`.** Es una extensión de WebSocket que el gateway de Discord no exige.
- **Los ejemplos compilan en cada build, pero un bot corriendo con token real es una prueba que te toca a ti.** Los tests sí abren una conexión TLS real al gateway de Discord, sin autenticarse.

## Cómo se comprobó

- **380 tests** en `bazel test //:discord_test`, más el test del generador de código. Corren en el Codespace y en GitHub Actions en cada push.
- **REST:** las funciones se generan desde la especificación OpenAPI oficial de Discord (`discord/discord-api-spec`, commit `860a270`: 157 rutas, 250 operaciones, 552 schemas). Un test comprueba que el código generado coincide byte a byte con el versionado.
- **Criptografía:** vectores oficiales de FIPS 180, RFC 4231, RFC 5869, NIST GCM, RFC 8439, RFC 7748 y RFC 8032.
- **MLS:** vectores oficiales del grupo de trabajo MLS (`crypto-basics`, `key-schedule`, `tree-math`, `messages.json`, `welcome.json`).
- **Compresión:** datos comprimidos con zlib real y con .NET, descomprimidos por la librería.
- **Red:** servidores locales de prueba para HTTP, WebSocket, UDP y voz, más una conexión real al gateway.

## Detalle por área

### REST
- `rest_generated.rt`: 250 funciones `api_*` que devuelven JSON crudo.
- `typed_generated.rt`: 250 funciones `api_*_typed` con 230 structs de request y 45 constructores de query.
- `model_generated.rt`: 486 decodificadores de respuesta. `enums_generated.rt`: 93 grupos de constantes.
- Helpers escritos a mano con nombres cortos (`rest_api.rt`, `rest_resources.rt`, `rest_resources_more.rt`, `rest_api_extra.rt`, `guild_requests.rt`, `webhooks_layer.rt`, `interactions_layer.rt`): cubren las 250 operaciones.
- `rest.rt`: cliente con rate limiting, reintentos de 429 y 5xx, multipart (`MultipartForm`, `MultipartFile`) y respuestas binarias (`get_binary`, `RestBinaryResponse`).

### Gateway
- `gateway.rt`, `gateway_session.rt`: identify, resume, heartbeat con detección de conexión muerta, Invalid Session, y envío de presence, voice state, request guild members y soundboard.
- `gateway_events.rt`: 79 eventos oficiales tipados (`TypedDispatch`).
- `gateway_shard.rt`, `gateway_runtime.rt`: sharding automático con sockets reales, límite de identify, reconexión con backoff.
- `gateway_ws.rt`, `websocket.rt`, `inflate.rt`: WebSocket (RFC 6455) y descompresión DEFLATE/zlib, incluido `zlib-stream`.
- `cache.rt`: caché opcional actualizada por los eventos.
- Pendiente menor: no todos los eventos tienen un modelo de dominio propio, y no se valida en tiempo de ejecución qué intents privilegiados exige cada evento.

### Voz
- `voice_gateway.rt`: handshake completo del gateway de voz v8, heartbeat y resume.
- `voice_udp.rt`, `voice_rtp.rt`: descubrimiento de IP, envío y recepción UDP, paquetes RTP.
- `voice_crypto.rt`: los cinco modos de cifrado de Discord (`aead_aes256_gcm_rtpsize`, `aead_xchacha20_poly1305_rtpsize` y los tres `xsalsa20`).
- `voice_runtime.rt`: `VoiceRuntime`, `VoiceJoin` y `AudioClock`, con un test que conecta y transmite contra un servidor local.
- Fuera de alcance: códec Opus/MP3, mezcla y decodificación del audio recibido.

### DAVE / MLS
- `dave.rt`: opcodes 21 a 31, transiciones de época, exporter y cifrado de tramas.
- `mls.rt`: grupo MLS propio (HPKE, ratchet tree, key schedule, commits, welcomes, mensajes de aplicación), probado con grupos de 2 a 4 miembros.
- `mls_wire.rt`: formato binario exacto del RFC 9420. Las 17 estructuras de `messages.json` se releen y reescriben idénticas, y `open_welcome` procesa el Welcome oficial de `welcome.json` verificando firma y confirmation tag.
- `voice_e2ee.rt`: conecta el gateway de voz con la sesión DAVE y el grupo MLS.
- Pendiente: el grupo MLS interno todavía usa su propio formato al intercambiar mensajes; el formato exacto está disponible en `mls_wire.rt` pero no está conectado al runtime. Eso, y la prueba en una llamada real, es lo que falta para confirmar DAVE.

### Capa de aplicación
- `client.rt`: `Client`, `auto_runtime`, `sync_global_commands`, `sync_guild_commands`, envío de mensajes.
- `app_commands.rt`, `interaction_http.rt`: definición de comandos y verificación Ed25519 de interacciones HTTP.
- `components_v2.rt`, `modal_components.rt`, `action_row.rt`, `button.rt`, `string_select.rt`, `entity_select.rt`, `text_input.rt`, `modal.rt`, `embed.rt`: constructores con validación de límites oficiales.
- `markdown.rt`, `permissions_calc.rt`: formato de mensajes y cálculo de permisos con overwrites.

### Infraestructura
- `tls.rt`, `http.rt`, `x509.rt` y los módulos `crypto_*`: TLS 1.3 y HTTP/1.1 propios.
- `codegen/`: generador en Rattle que produce los cuatro archivos `*_generated.rt` con `bazel run //codegen:generate`.
- CI: `rattle-build.yml` en GitHub Actions.

## Pendientes

1. Conectar `mls_wire.rt` al runtime de DAVE y probarlo en una llamada de voz real con un cliente de Discord.
2. Correr los ejemplos con un token real y dejar constancia.
3. Opcionales: `permessage-deflate`, modelos de dominio para los eventos que aún no lo tienen, un servidor falso de Discord para tests de integración.

## Apéndice: las 250 operaciones REST

Cómo leer cada fila: `[gen]` significa que existe la función generada desde la especificación (`api_<nombre>` y `api_<nombre>_typed`). `[hand]` significa que además hay un helper escrito a mano con nombre corto. `query` y `body` indican que la operación recibe parámetros de consulta o cuerpo.
### Aplicación / Emojis de app / Adjuntos (22 ops, 22 con helper hand-written)
- [gen] [hand] `GET /applications/@me` — `get_my_application`
- [gen] [hand] `PATCH /applications/@me` — `update_my_application` body
- [gen] [hand] `GET /applications/{application_id}` — `get_application`
- [gen] [hand] `PATCH /applications/{application_id}` — `update_application` body
- [gen] [hand] `GET /applications/{application_id}/activity-instances/{instance_id}` — `applications_get_activity_instance`
- [gen] [hand] `POST /applications/{application_id}/attachment` — `upload_application_attachment` body
- [gen] [hand] `GET /applications/{application_id}/commands` — `list_application_commands` query
- [gen] [hand] `POST /applications/{application_id}/commands` — `create_application_command` body
- [gen] [hand] `PUT /applications/{application_id}/commands` — `bulk_set_application_commands` body
- [gen] [hand] `GET /applications/{application_id}/commands/{command_id}` — `get_application_command`
- [gen] [hand] `PATCH /applications/{application_id}/commands/{command_id}` — `update_application_command` body
- [gen] [hand] `DELETE /applications/{application_id}/commands/{command_id}` — `delete_application_command`
- [gen] [hand] `GET /applications/{application_id}/emojis` — `list_application_emojis`
- [gen] [hand] `POST /applications/{application_id}/emojis` — `create_application_emoji` body
- [gen] [hand] `GET /applications/{application_id}/emojis/{emoji_id}` — `get_application_emoji`
- [gen] [hand] `PATCH /applications/{application_id}/emojis/{emoji_id}` — `update_application_emoji` body
- [gen] [hand] `DELETE /applications/{application_id}/emojis/{emoji_id}` — `delete_application_emoji`
- [gen] [hand] `GET /applications/{application_id}/entitlements` — `get_entitlements` query
- [gen] [hand] `POST /applications/{application_id}/entitlements` — `create_entitlement` body
- [gen] [hand] `GET /applications/{application_id}/entitlements/{entitlement_id}` — `get_entitlement`
- [gen] [hand] `DELETE /applications/{application_id}/entitlements/{entitlement_id}` — `delete_entitlement`
- [gen] [hand] `POST /applications/{application_id}/entitlements/{entitlement_id}/consume` — `consume_entitlement`

### Comandos de aplicación (guild) / Permisos (9 ops, 9 con helper hand-written)
- [gen] [hand] `GET /applications/{application_id}/guilds/{guild_id}/commands` — `list_guild_application_commands` query
- [gen] [hand] `POST /applications/{application_id}/guilds/{guild_id}/commands` — `create_guild_application_command` body
- [gen] [hand] `PUT /applications/{application_id}/guilds/{guild_id}/commands` — `bulk_set_guild_application_commands` body
- [gen] [hand] `GET /applications/{application_id}/guilds/{guild_id}/commands/permissions` — `list_guild_application_command_permissions`
- [gen] [hand] `GET /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` — `get_guild_application_command`
- [gen] [hand] `PATCH /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` — `update_guild_application_command` body
- [gen] [hand] `DELETE /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` — `delete_guild_application_command`
- [gen] [hand] `GET /applications/{application_id}/guilds/{guild_id}/commands/{command_id}/permissions` — `get_guild_application_command_permissions`
- [gen] [hand] `PUT /applications/{application_id}/guilds/{guild_id}/commands/{command_id}/permissions` — `set_guild_application_command_permissions` body

### Role Connections de aplicación (2 ops, 2 con helper hand-written)
- [gen] [hand] `GET /applications/{application_id}/role-connections/metadata` — `get_application_role_connections_metadata`
- [gen] [hand] `PUT /applications/{application_id}/role-connections/metadata` — `update_application_role_connections_metadata` body

### Canales / Mensajes / Reacciones / Pins / Threads / Polls / Typing (50 ops, 50 con helper hand-written)
- [gen] [hand] `GET /channels/{channel_id}` — `get_channel`
- [gen] [hand] `PATCH /channels/{channel_id}` — `update_channel` body
- [gen] [hand] `DELETE /channels/{channel_id}` — `delete_channel`
- [gen] [hand] `POST /channels/{channel_id}/followers` — `follow_channel` body
- [gen] [hand] `GET /channels/{channel_id}/invites` — `list_channel_invites`
- [gen] [hand] `POST /channels/{channel_id}/invites` — `create_channel_invite` body
- [gen] [hand] `GET /channels/{channel_id}/messages` — `list_messages` query
- [gen] [hand] `POST /channels/{channel_id}/messages` — `create_message` body
- [gen] [hand] `POST /channels/{channel_id}/messages/bulk-delete` — `bulk_delete_messages` body
- [gen] [hand] `GET /channels/{channel_id}/messages/pins` — `list_pins` query
- [gen] [hand] `PUT /channels/{channel_id}/messages/pins/{message_id}` — `create_pin`
- [gen] [hand] `DELETE /channels/{channel_id}/messages/pins/{message_id}` — `delete_pin`
- [gen] [hand] `GET /channels/{channel_id}/messages/{message_id}` — `get_message`
- [gen] [hand] `PATCH /channels/{channel_id}/messages/{message_id}` — `update_message` body
- [gen] [hand] `DELETE /channels/{channel_id}/messages/{message_id}` — `delete_message`
- [gen] [hand] `POST /channels/{channel_id}/messages/{message_id}/crosspost` — `crosspost_message`
- [gen] [hand] `DELETE /channels/{channel_id}/messages/{message_id}/reactions` — `delete_all_message_reactions`
- [gen] [hand] `GET /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}` — `list_message_reactions_by_emoji` query
- [gen] [hand] `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}` — `delete_all_message_reactions_by_emoji`
- [gen] [hand] `PUT /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/@me` — `add_my_message_reaction`
- [gen] [hand] `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/@me` — `delete_my_message_reaction`
- [gen] [hand] `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/{user_id}` — `delete_user_message_reaction`
- [gen] [hand] `POST /channels/{channel_id}/messages/{message_id}/threads` — `create_thread_from_message` body
- [gen] [hand] `GET /channels/{channel_id}/permissions/member/{user_id}` — `get_channel_member_permissions` query
- [gen] [hand] `GET /channels/{channel_id}/permissions/role/{role_id}` — `get_channel_role_permissions` query
- [gen] [hand] `PUT /channels/{channel_id}/permissions/{overwrite_id}` — `set_channel_permission_overwrite` body
- [gen] [hand] `DELETE /channels/{channel_id}/permissions/{overwrite_id}` — `delete_channel_permission_overwrite`
- [gen] [hand] `GET /channels/{channel_id}/pins` — `deprecated_list_pins`
- [gen] [hand] `PUT /channels/{channel_id}/pins/{message_id}` — `deprecated_create_pin`
- [gen] [hand] `DELETE /channels/{channel_id}/pins/{message_id}` — `deprecated_delete_pin`
- [gen] [hand] `GET /channels/{channel_id}/polls/{message_id}/answers/{answer_id}` — `get_answer_voters` query
- [gen] [hand] `POST /channels/{channel_id}/polls/{message_id}/expire` — `poll_expire`
- [gen] [hand] `PUT /channels/{channel_id}/recipients/{user_id}` — `add_group_dm_user` body
- [gen] [hand] `DELETE /channels/{channel_id}/recipients/{user_id}` — `delete_group_dm_user`
- [gen] [hand] `POST /channels/{channel_id}/send-soundboard-sound` — `send_soundboard_sound` body
- [gen] [hand] `GET /channels/{channel_id}/thread-members` — `list_thread_members` query
- [gen] [hand] `PUT /channels/{channel_id}/thread-members/@me` — `join_thread`
- [gen] [hand] `DELETE /channels/{channel_id}/thread-members/@me` — `leave_thread`
- [gen] [hand] `GET /channels/{channel_id}/thread-members/{user_id}` — `get_thread_member` query
- [gen] [hand] `PUT /channels/{channel_id}/thread-members/{user_id}` — `add_thread_member`
- [gen] [hand] `DELETE /channels/{channel_id}/thread-members/{user_id}` — `delete_thread_member`
- [gen] [hand] `POST /channels/{channel_id}/threads` — `create_thread` body
- [gen] [hand] `GET /channels/{channel_id}/threads/archived/private` — `list_private_archived_threads` query
- [gen] [hand] `GET /channels/{channel_id}/threads/archived/public` — `list_public_archived_threads` query
- [gen] [hand] `GET /channels/{channel_id}/threads/search` — `thread_search` query
- [gen] [hand] `POST /channels/{channel_id}/typing` — `trigger_typing_indicator`
- [gen] [hand] `GET /channels/{channel_id}/users/@me/threads/archived/private` — `list_my_private_archived_threads` query
- [gen] [hand] `PUT /channels/{channel_id}/voice-status` — `update_voice_channel_status` body
- [gen] [hand] `GET /channels/{channel_id}/webhooks` — `list_channel_webhooks`
- [gen] [hand] `POST /channels/{channel_id}/webhooks` — `create_webhook` body

### Gateway (2 ops, 2 con helper hand-written)
- [gen] [hand] `GET /gateway` — `get_gateway`
- [gen] [hand] `GET /gateway/bot` — `get_bot_gateway`

### Guilds (core) / Miembros / Bans / Roles / Canales / Búsqueda / Prune / Widget / Welcome / Onboarding / Integraciones / Preview / Vanity / Incidentes / Voz de guild (92 ops, 92 con helper hand-written)
- [gen] [hand] `GET /guilds/{guild_id}` — `get_guild` query
- [gen] [hand] `PATCH /guilds/{guild_id}` — `update_guild` body
- [gen] [hand] `GET /guilds/{guild_id}/audit-logs` — `list_guild_audit_log_entries` query
- [gen] [hand] `GET /guilds/{guild_id}/auto-moderation/rules` — `list_auto_moderation_rules`
- [gen] [hand] `POST /guilds/{guild_id}/auto-moderation/rules` — `create_auto_moderation_rule` body
- [gen] [hand] `GET /guilds/{guild_id}/auto-moderation/rules/{rule_id}` — `get_auto_moderation_rule`
- [gen] [hand] `PATCH /guilds/{guild_id}/auto-moderation/rules/{rule_id}` — `update_auto_moderation_rule` body
- [gen] [hand] `DELETE /guilds/{guild_id}/auto-moderation/rules/{rule_id}` — `delete_auto_moderation_rule`
- [gen] [hand] `GET /guilds/{guild_id}/bans` — `list_guild_bans` query
- [gen] [hand] `GET /guilds/{guild_id}/bans/{user_id}` — `get_guild_ban`
- [gen] [hand] `PUT /guilds/{guild_id}/bans/{user_id}` — `ban_user_from_guild` body
- [gen] [hand] `DELETE /guilds/{guild_id}/bans/{user_id}` — `unban_user_from_guild` body
- [gen] [hand] `POST /guilds/{guild_id}/bulk-ban` — `bulk_ban_users_from_guild` body
- [gen] [hand] `GET /guilds/{guild_id}/channels` — `list_guild_channels`
- [gen] [hand] `POST /guilds/{guild_id}/channels` — `create_guild_channel` body
- [gen] [hand] `PATCH /guilds/{guild_id}/channels` — `bulk_update_guild_channels` body
- [gen] [hand] `GET /guilds/{guild_id}/emojis` — `list_guild_emojis`
- [gen] [hand] `POST /guilds/{guild_id}/emojis` — `create_guild_emoji` body
- [gen] [hand] `GET /guilds/{guild_id}/emojis/{emoji_id}` — `get_guild_emoji`
- [gen] [hand] `PATCH /guilds/{guild_id}/emojis/{emoji_id}` — `update_guild_emoji` body
- [gen] [hand] `DELETE /guilds/{guild_id}/emojis/{emoji_id}` — `delete_guild_emoji`
- [gen] [hand] `PUT /guilds/{guild_id}/incident-actions` — `update_guild_incident_actions` body
- [gen] [hand] `GET /guilds/{guild_id}/integrations` — `list_guild_integrations`
- [gen] [hand] `DELETE /guilds/{guild_id}/integrations/{integration_id}` — `delete_guild_integration`
- [gen] [hand] `GET /guilds/{guild_id}/invites` — `list_guild_invites`
- [gen] [hand] `GET /guilds/{guild_id}/members` — `list_guild_members` query
- [gen] [hand] `PATCH /guilds/{guild_id}/members/@me` — `update_my_guild_member` body
- [gen] [hand] `GET /guilds/{guild_id}/members/search` — `search_guild_members` query
- [gen] [hand] `GET /guilds/{guild_id}/members/{user_id}` — `get_guild_member`
- [gen] [hand] `PUT /guilds/{guild_id}/members/{user_id}` — `add_guild_member` body
- [gen] [hand] `PATCH /guilds/{guild_id}/members/{user_id}` — `update_guild_member` body
- [gen] [hand] `DELETE /guilds/{guild_id}/members/{user_id}` — `delete_guild_member`
- [gen] [hand] `PUT /guilds/{guild_id}/members/{user_id}/roles/{role_id}` — `add_guild_member_role`
- [gen] [hand] `DELETE /guilds/{guild_id}/members/{user_id}/roles/{role_id}` — `delete_guild_member_role`
- [gen] [hand] `GET /guilds/{guild_id}/messages/search` — `guild_search` query
- [gen] [hand] `GET /guilds/{guild_id}/new-member-welcome` — `get_guild_new_member_welcome`
- [gen] [hand] `GET /guilds/{guild_id}/onboarding` — `get_guilds_onboarding`
- [gen] [hand] `PUT /guilds/{guild_id}/onboarding` — `put_guilds_onboarding` body
- [gen] [hand] `GET /guilds/{guild_id}/permissions/member/{user_id}` — `get_guild_member_permissions`
- [gen] [hand] `GET /guilds/{guild_id}/permissions/role/{role_id}` — `get_guild_role_permissions`
- [gen] [hand] `GET /guilds/{guild_id}/preview` — `get_guild_preview`
- [gen] [hand] `GET /guilds/{guild_id}/prune` — `preview_prune_guild` query
- [gen] [hand] `POST /guilds/{guild_id}/prune` — `prune_guild` body
- [gen] [hand] `GET /guilds/{guild_id}/regions` — `list_guild_voice_regions`
- [gen] [hand] `GET /guilds/{guild_id}/requests` — `get_guild_join_requests` query
- [gen] [hand] `PATCH /guilds/{guild_id}/requests/{request_id}` — `action_guild_join_request` body
- [gen] [hand] `GET /guilds/{guild_id}/roles` — `list_guild_roles`
- [gen] [hand] `POST /guilds/{guild_id}/roles` — `create_guild_role` body
- [gen] [hand] `PATCH /guilds/{guild_id}/roles` — `bulk_update_guild_roles` body
- [gen] [hand] `GET /guilds/{guild_id}/roles/member-counts` — `guild_role_member_counts`
- [gen] [hand] `GET /guilds/{guild_id}/roles/{role_id}` — `get_guild_role`
- [gen] [hand] `PATCH /guilds/{guild_id}/roles/{role_id}` — `update_guild_role` body
- [gen] [hand] `DELETE /guilds/{guild_id}/roles/{role_id}` — `delete_guild_role`
- [gen] [hand] `GET /guilds/{guild_id}/scheduled-events` — `list_guild_scheduled_events` query
- [gen] [hand] `POST /guilds/{guild_id}/scheduled-events` — `create_guild_scheduled_event` body
- [gen] [hand] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` — `get_guild_scheduled_event` query
- [gen] [hand] `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` — `update_guild_scheduled_event` body
- [gen] [hand] `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` — `delete_guild_scheduled_event`
- [gen] [hand] `POST /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions` — `create_guild_scheduled_event_exception` body
- [gen] [hand] `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` — `update_guild_scheduled_event_exception` body
- [gen] [hand] `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` — `delete_guild_scheduled_event_exception`
- [gen] [hand] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users` — `list_guild_scheduled_event_users` query
- [gen] [hand] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users/counts` — `count_guild_scheduled_event_users` query
- [gen] [hand] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/{guild_scheduled_event_exception_id}/users` — `list_guild_scheduled_event_exception_users` query
- [gen] [hand] `GET /guilds/{guild_id}/soundboard-sounds` — `list_guild_soundboard_sounds`
- [gen] [hand] `POST /guilds/{guild_id}/soundboard-sounds` — `create_guild_soundboard_sound` body
- [gen] [hand] `GET /guilds/{guild_id}/soundboard-sounds/{sound_id}` — `get_guild_soundboard_sound`
- [gen] [hand] `PATCH /guilds/{guild_id}/soundboard-sounds/{sound_id}` — `update_guild_soundboard_sound` body
- [gen] [hand] `DELETE /guilds/{guild_id}/soundboard-sounds/{sound_id}` — `delete_guild_soundboard_sound`
- [gen] [hand] `GET /guilds/{guild_id}/stickers` — `list_guild_stickers`
- [gen] [hand] `POST /guilds/{guild_id}/stickers` — `create_guild_sticker` body
- [gen] [hand] `GET /guilds/{guild_id}/stickers/{sticker_id}` — `get_guild_sticker`
- [gen] [hand] `PATCH /guilds/{guild_id}/stickers/{sticker_id}` — `update_guild_sticker` body
- [gen] [hand] `DELETE /guilds/{guild_id}/stickers/{sticker_id}` — `delete_guild_sticker`
- [gen] [hand] `GET /guilds/{guild_id}/templates` — `list_guild_templates`
- [gen] [hand] `POST /guilds/{guild_id}/templates` — `create_guild_template` body
- [gen] [hand] `PUT /guilds/{guild_id}/templates/{code}` — `sync_guild_template`
- [gen] [hand] `PATCH /guilds/{guild_id}/templates/{code}` — `update_guild_template` body
- [gen] [hand] `DELETE /guilds/{guild_id}/templates/{code}` — `delete_guild_template`
- [gen] [hand] `GET /guilds/{guild_id}/threads/active` — `get_active_guild_threads`
- [gen] [hand] `GET /guilds/{guild_id}/vanity-url` — `get_guild_vanity_url`
- [gen] [hand] `GET /guilds/{guild_id}/voice-states/@me` — `get_self_voice_state`
- [gen] [hand] `PATCH /guilds/{guild_id}/voice-states/@me` — `update_self_voice_state` body
- [gen] [hand] `GET /guilds/{guild_id}/voice-states/{user_id}` — `get_voice_state`
- [gen] [hand] `PATCH /guilds/{guild_id}/voice-states/{user_id}` — `update_voice_state` body
- [gen] [hand] `GET /guilds/{guild_id}/webhooks` — `get_guild_webhooks`
- [gen] [hand] `GET /guilds/{guild_id}/welcome-screen` — `get_guild_welcome_screen`
- [gen] [hand] `PATCH /guilds/{guild_id}/welcome-screen` — `update_guild_welcome_screen` body
- [gen] [hand] `GET /guilds/{guild_id}/widget` — `get_guild_widget_settings`
- [gen] [hand] `PATCH /guilds/{guild_id}/widget` — `update_guild_widget_settings` body
- [gen] [hand] `GET /guilds/{guild_id}/widget.json` — `get_guild_widget`
- [gen] [hand] `GET /guilds/{guild_id}/widget.png` — `get_guild_widget_png` query (binario: devuelve `Vec<u8>` vía `request_binary`/`RestClient::get_binary`, con rate limiting)

### Plantillas de guild (1 ops, 1 con helper hand-written)
- [gen] [hand] `GET /guilds/templates/{code}` — `get_guild_template`

### Invites (9 ops, 9 con helper hand-written)
- [gen] [hand] `GET /invites/{code}` — `invite_resolve` query
- [gen] [hand] `DELETE /invites/{code}` — `invite_revoke`
- [gen] [hand] `GET /invites/{code}/target-users` — `get_invite_target_users`
- [gen] [hand] `PUT /invites/{code}/target-users` — `update_invite_target_users` body
- [gen] [hand] `POST /invites/{code}/target-users/bulk-add` — `bulk_add_invite_target_users` body
- [gen] [hand] `POST /invites/{code}/target-users/bulk-delete` — `bulk_remove_invite_target_users` body
- [gen] [hand] `GET /invites/{code}/target-users/job-status` — `get_invite_target_users_job_status`
- [gen] [hand] `PUT /invites/{code}/target-users/{user_id}` — `add_invite_target_user`
- [gen] [hand] `DELETE /invites/{code}/target-users/{user_id}` — `remove_invite_target_user`

### Interacciones (1 ops, 1 con helper hand-written)
- [gen] [hand] `POST /interactions/{interaction_id}/{interaction_token}/callback` — `create_interaction_response` query body

### Lobbies (15 ops, 15 con helper hand-written)
- [gen] [hand] `POST /lobbies` — `create_lobby` body
- [gen] [hand] `PUT /lobbies` — `create_or_join_lobby` body
- [gen] [hand] `GET /lobbies/{lobby_id}` — `get_lobby`
- [gen] [hand] `PATCH /lobbies/{lobby_id}` — `edit_lobby` body
- [gen] [hand] `DELETE /lobbies/{lobby_id}` — `delete_lobby`
- [gen] [hand] `PATCH /lobbies/{lobby_id}/channel-linking` — `edit_lobby_channel_link` body
- [gen] [hand] `DELETE /lobbies/{lobby_id}/members/@me` — `leave_lobby`
- [gen] [hand] `POST /lobbies/{lobby_id}/members/@me/invites` — `create_linked_lobby_guild_invite_for_self`
- [gen] [hand] `POST /lobbies/{lobby_id}/members/bulk` — `bulk_update_lobby_members` body
- [gen] [hand] `PUT /lobbies/{lobby_id}/members/{user_id}` — `add_lobby_member` body
- [gen] [hand] `DELETE /lobbies/{lobby_id}/members/{user_id}` — `delete_lobby_member`
- [gen] [hand] `POST /lobbies/{lobby_id}/members/{user_id}/invites` — `create_linked_lobby_guild_invite_for_user`
- [gen] [hand] `GET /lobbies/{lobby_id}/messages` — `get_lobby_messages` query
- [gen] [hand] `POST /lobbies/{lobby_id}/messages` — `create_lobby_message` body
- [gen] [hand] `PUT /lobbies/{lobby_id}/messages/{message_id}/moderation-metadata` — `update_lobby_message_external_moderation_metadata` body

### OAuth2 / OpenID (4 ops, 4 con helper hand-written)
- [gen] [hand] `GET /oauth2/@me` — `get_my_oauth2_authorization`
- [gen] [hand] `GET /oauth2/applications/@me` — `get_my_oauth2_application`
- [gen] [hand] `GET /oauth2/keys` — `get_public_keys`
- [gen] [hand] `GET /oauth2/userinfo` — `get_openid_connect_userinfo`

### Partner SDK (5 ops, 5 con helper hand-written)
- [gen] [hand] `PUT /partner-sdk/dms/{user_id_1}/{user_id_2}/messages/{message_id}/moderation-metadata` — `update_user_message_external_moderation_metadata` body
- [gen] [hand] `POST /partner-sdk/provisional-accounts/unmerge` — `partner_sdk_unmerge_provisional_account` body
- [gen] [hand] `POST /partner-sdk/provisional-accounts/unmerge/bot` — `bot_partner_sdk_unmerge_provisional_account` body
- [gen] [hand] `POST /partner-sdk/token` — `partner_sdk_token` body
- [gen] [hand] `POST /partner-sdk/token/bot` — `bot_partner_sdk_token` body

### SKUs / Suscripciones (2 ops, 2 con helper hand-written)
- [gen] [hand] `GET /skus/{sku_id}/subscriptions` — `get_sku_subscriptions` query
- [gen] [hand] `GET /skus/{sku_id}/subscriptions/{subscription_id}` — `get_sku_subscription` query

### Soundboard (1 ops, 1 con helper hand-written)
- [gen] [hand] `GET /soundboard-default-sounds` — `get_soundboard_default_sounds`

### Stage Instances (4 ops, 4 con helper hand-written)
- [gen] [hand] `POST /stage-instances` — `create_stage_instance` body
- [gen] [hand] `GET /stage-instances/{channel_id}` — `get_stage_instance`
- [gen] [hand] `PATCH /stage-instances/{channel_id}` — `update_stage_instance` body
- [gen] [hand] `DELETE /stage-instances/{channel_id}` — `delete_stage_instance`

### Stickers / Sticker Packs (3 ops, 3 con helper hand-written)
- [gen] [hand] `GET /sticker-packs` — `list_sticker_packs`
- [gen] [hand] `GET /sticker-packs/{pack_id}` — `get_sticker_pack`
- [gen] [hand] `GET /stickers/{sticker_id}` — `get_sticker`

### Usuarios / @me / DM / Conexiones / Guilds del usuario / Role Connection / Entitlements (12 ops, 12 con helper hand-written)
- [gen] [hand] `GET /users/@me` — `get_my_user`
- [gen] [hand] `PATCH /users/@me` — `update_my_user` body
- [gen] [hand] `GET /users/@me/applications/{application_id}/entitlements` — `get_current_user_application_entitlements` query
- [gen] [hand] `GET /users/@me/applications/{application_id}/role-connection` — `get_application_user_role_connection`
- [gen] [hand] `PUT /users/@me/applications/{application_id}/role-connection` — `update_application_user_role_connection` body
- [gen] [hand] `DELETE /users/@me/applications/{application_id}/role-connection` — `delete_application_user_role_connection`
- [gen] [hand] `POST /users/@me/channels` — `create_dm` body
- [gen] [hand] `GET /users/@me/connections` — `list_my_connections`
- [gen] [hand] `GET /users/@me/guilds` — `list_my_guilds` query
- [gen] [hand] `DELETE /users/@me/guilds/{guild_id}` — `leave_guild`
- [gen] [hand] `GET /users/@me/guilds/{guild_id}/member` — `get_my_guild_member`
- [gen] [hand] `GET /users/{user_id}` — `get_user`

### Regiones de voz (1 ops, 1 con helper hand-written)
- [gen] [hand] `GET /voice/regions` — `list_voice_regions`

### Webhooks (15 ops, 15 con helper hand-written)
- [gen] [hand] `GET /webhooks/{webhook_id}` — `get_webhook`
- [gen] [hand] `PATCH /webhooks/{webhook_id}` — `update_webhook` body
- [gen] [hand] `DELETE /webhooks/{webhook_id}` — `delete_webhook`
- [gen] [hand] `GET /webhooks/{webhook_id}/{webhook_token}` — `get_webhook_by_token`
- [gen] [hand] `POST /webhooks/{webhook_id}/{webhook_token}` — `execute_webhook` query body
- [gen] [hand] `PATCH /webhooks/{webhook_id}/{webhook_token}` — `update_webhook_by_token` body
- [gen] [hand] `DELETE /webhooks/{webhook_id}/{webhook_token}` — `delete_webhook_by_token`
- [gen] [hand] `POST /webhooks/{webhook_id}/{webhook_token}/github` — `execute_github_compatible_webhook` query body
- [gen] [hand] `GET /webhooks/{webhook_id}/{webhook_token}/messages/@original` — `get_original_webhook_message` query
- [gen] [hand] `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/@original` — `update_original_webhook_message` query body
- [gen] [hand] `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/@original` — `delete_original_webhook_message` query
- [gen] [hand] `GET /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` — `get_webhook_message` query
- [gen] [hand] `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` — `update_webhook_message` query body
- [gen] [hand] `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` — `delete_webhook_message` query
- [gen] [hand] `POST /webhooks/{webhook_id}/{webhook_token}/slack` — `execute_slack_compatible_webhook` query body

Total REST listado: 250 operaciones.
