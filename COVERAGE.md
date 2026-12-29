# COVERAGE.md

Inventario de cobertura de `discord.rt` frente a la API oficial de Discord, contrastado con la especificación OpenAPI (`discord/discord-api-spec`, `specs/openapi.json`, commit `860a270`, 2026-12-22; 157 paths, 250 operaciones, 552 schemas). También cubre Gateway v10, Voice y DAVE/MLS, que no están descritos por ese OpenAPI.

Estado: `[gen]` operación cubierta por la capa generada desde OpenAPI (`api_*` raw + `api_*_typed` con request/query/response tipados cuando aplica). `[hand]` además existe helper hand-written de dominio. `[ ]` no hay wrapper específico (solo aplica fuera de REST/OpenAPI). Las filas REST se generan contra la spec, no a mano.

## Resumen
- OpenAPI oficial: 157 paths, 250 operaciones, 552 schemas.
- REST generado (`rest_generated.rt`): 250/250 `api_*` (cobertura raw completa de la spec).
- REST tipado generado (`typed_generated.rt`): 250/250 `api_*_typed`, 230 structs de request, 45 query builders, 22 uniones de request, 252 `to_json`/`from_json` de request.
- Modelos generados (`model_generated.rt`): 486 decoders `from_json` (454 structs + 32 enums de unión).
- Constantes generadas (`enums_generated.rt`): 93 namespaces de valores de uniones const.
- Helpers hand-written de dominio (rest_api/rest_resources/rest_resources_more/rest_api_extra/guild_requests/webhooks_layer/interactions_layer): 250/250 operaciones con wrapper adicional.
- Gateway: payloads, sesión, dispatch tipado, caché, sharding/reconnect (ver sección Gateway).
- Voice/DAVE/MLS: transporte UDP puro Rattle, crypto pura Rattle, sesión de voz, DAVE/MLS runtime propio (ver secciones Voice y DAVE/MLS).
- Tests: 349 pasando en `bazel test //:discord_test` (Codespace) al último bloque.

## REST (OpenAPI oficial)

Cada operación lista método, ruta, `operationId`, y capas disponibles. `gen` = `api_<operationId>` + `api_<operationId>_typed`.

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

## Gateway (2 ops, 2 con helper hand-written)
- [gen] [hand] `GET /gateway` — `get_gateway`
- [gen] [hand] `GET /gateway/bot` — `get_bot_gateway`

### Guilds (core) / Miembros / Bans / Roles / Canales / Búsqueda / Prune / Widget / Welcome / Onboarding / Integraciones / Preview / Vanity / Incidentes / Voz de guild (92 ops, 81 con helper hand-written)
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
- [gen] `GET /guilds/{guild_id}/new-member-welcome` — `get_guild_new_member_welcome`
- [gen] [hand] `GET /guilds/{guild_id}/onboarding` — `get_guilds_onboarding`
- [gen] [hand] `PUT /guilds/{guild_id}/onboarding` — `put_guilds_onboarding` body
- [gen] `GET /guilds/{guild_id}/permissions/member/{user_id}` — `get_guild_member_permissions`
- [gen] `GET /guilds/{guild_id}/permissions/role/{role_id}` — `get_guild_role_permissions`
- [gen] [hand] `GET /guilds/{guild_id}/preview` — `get_guild_preview`
- [gen] [hand] `GET /guilds/{guild_id}/prune` — `preview_prune_guild` query
- [gen] [hand] `POST /guilds/{guild_id}/prune` — `prune_guild` body
- [gen] [hand] `GET /guilds/{guild_id}/regions` — `list_guild_voice_regions`
- [gen] `GET /guilds/{guild_id}/requests` — `get_guild_join_requests` query
- [gen] `PATCH /guilds/{guild_id}/requests/{request_id}` — `action_guild_join_request` body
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
- [gen] `POST /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions` — `create_guild_scheduled_event_exception` body
- [gen] `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` — `update_guild_scheduled_event_exception` body
- [gen] `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` — `delete_guild_scheduled_event_exception`
- [gen] [hand] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users` — `list_guild_scheduled_event_users` query
- [gen] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users/counts` — `count_guild_scheduled_event_users` query
- [gen] `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/{guild_scheduled_event_exception_id}/users` — `list_guild_scheduled_event_exception_users` query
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
- [gen] `GET /guilds/{guild_id}/widget.png` — `get_guild_widget_png` query

### Plantillas de guild (1 ops, 1 con helper hand-written)
- [gen] [hand] `GET /guilds/templates/{code}` — `get_guild_template`

### Invites (9 ops, 4 con helper hand-written)
- [gen] [hand] `GET /invites/{code}` — `invite_resolve` query
- [gen] [hand] `DELETE /invites/{code}` — `invite_revoke`
- [gen] `GET /invites/{code}/target-users` — `get_invite_target_users`
- [gen] [hand] `PUT /invites/{code}/target-users` — `update_invite_target_users` body
- [gen] `POST /invites/{code}/target-users/bulk-add` — `bulk_add_invite_target_users` body
- [gen] `POST /invites/{code}/target-users/bulk-delete` — `bulk_remove_invite_target_users` body
- [gen] [hand] `GET /invites/{code}/target-users/job-status` — `get_invite_target_users_job_status`
- [gen] `PUT /invites/{code}/target-users/{user_id}` — `add_invite_target_user`
- [gen] `DELETE /invites/{code}/target-users/{user_id}` — `remove_invite_target_user`

### Interacciones (1 ops, 1 con helper hand-written)
- [gen] [hand] `POST /interactions/{interaction_id}/{interaction_token}/callback` — `create_interaction_response` query body

### Lobbies (15 ops, 0 con helper hand-written)
- [gen] `POST /lobbies` — `create_lobby` body
- [gen] `PUT /lobbies` — `create_or_join_lobby` body
- [gen] `GET /lobbies/{lobby_id}` — `get_lobby`
- [gen] `PATCH /lobbies/{lobby_id}` — `edit_lobby` body
- [gen] `DELETE /lobbies/{lobby_id}` — `delete_lobby`
- [gen] `PATCH /lobbies/{lobby_id}/channel-linking` — `edit_lobby_channel_link` body
- [gen] `DELETE /lobbies/{lobby_id}/members/@me` — `leave_lobby`
- [gen] `POST /lobbies/{lobby_id}/members/@me/invites` — `create_linked_lobby_guild_invite_for_self`
- [gen] `POST /lobbies/{lobby_id}/members/bulk` — `bulk_update_lobby_members` body
- [gen] `PUT /lobbies/{lobby_id}/members/{user_id}` — `add_lobby_member` body
- [gen] `DELETE /lobbies/{lobby_id}/members/{user_id}` — `delete_lobby_member`
- [gen] `POST /lobbies/{lobby_id}/members/{user_id}/invites` — `create_linked_lobby_guild_invite_for_user`
- [gen] `GET /lobbies/{lobby_id}/messages` — `get_lobby_messages` query
- [gen] `POST /lobbies/{lobby_id}/messages` — `create_lobby_message` body
- [gen] `PUT /lobbies/{lobby_id}/messages/{message_id}/moderation-metadata` — `update_lobby_message_external_moderation_metadata` body

### OAuth2 / OpenID (4 ops, 2 con helper hand-written)
- [gen] [hand] `GET /oauth2/@me` — `get_my_oauth2_authorization`
- [gen] [hand] `GET /oauth2/applications/@me` — `get_my_oauth2_application`
- [gen] `GET /oauth2/keys` — `get_public_keys`
- [gen] `GET /oauth2/userinfo` — `get_openid_connect_userinfo`

### Partner SDK (5 ops, 0 con helper hand-written)
- [gen] `PUT /partner-sdk/dms/{user_id_1}/{user_id_2}/messages/{message_id}/moderation-metadata` — `update_user_message_external_moderation_metadata` body
- [gen] `POST /partner-sdk/provisional-accounts/unmerge` — `partner_sdk_unmerge_provisional_account` body
- [gen] `POST /partner-sdk/provisional-accounts/unmerge/bot` — `bot_partner_sdk_unmerge_provisional_account` body
- [gen] `POST /partner-sdk/token` — `partner_sdk_token` body
- [gen] `POST /partner-sdk/token/bot` — `bot_partner_sdk_token` body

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

### Usuarios / @me / DM / Conexiones / Guilds del usuario / Role Connection / Entitlements (12 ops, 10 con helper hand-written)
- [gen] [hand] `GET /users/@me` — `get_my_user`
- [gen] [hand] `PATCH /users/@me` — `update_my_user` body
- [gen] `GET /users/@me/applications/{application_id}/entitlements` — `get_current_user_application_entitlements` query
- [gen] [hand] `GET /users/@me/applications/{application_id}/role-connection` — `get_application_user_role_connection`
- [gen] [hand] `PUT /users/@me/applications/{application_id}/role-connection` — `update_application_user_role_connection` body
- [gen] `DELETE /users/@me/applications/{application_id}/role-connection` — `delete_application_user_role_connection`
- [gen] [hand] `POST /users/@me/channels` — `create_dm` body
- [gen] [hand] `GET /users/@me/connections` — `list_my_connections`
- [gen] [hand] `GET /users/@me/guilds` — `list_my_guilds` query
- [gen] [hand] `DELETE /users/@me/guilds/{guild_id}` — `leave_guild`
- [gen] [hand] `GET /users/@me/guilds/{guild_id}/member` — `get_my_guild_member`
- [gen] [hand] `GET /users/{user_id}` — `get_user`

### Regiones de voz (1 ops, 1 con helper hand-written)
- [gen] [hand] `GET /voice/regions` — `list_voice_regions`

### Webhooks (15 ops, 12 con helper hand-written)
- [gen] `GET /webhooks/{webhook_id}` — `get_webhook`
- [gen] `PATCH /webhooks/{webhook_id}` — `update_webhook` body
- [gen] `DELETE /webhooks/{webhook_id}` — `delete_webhook`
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

## Gateway
- [hecho] Payload base (op/d/t/s) y helpers de parseo (`gateway.rt`).
- [hecho] Sesión completa: identify (`IdentifyOptions`/`identify_json_ex`), resume, heartbeat con detección zombie, reconnect, Invalid Session, builders OP 3/4/8/31/43 (presence, voice state, chunking, soundboard, channel info) y envíos desde `GatewaySession` (`gateway_session.rt`, `gateway.rt`) con tests.
- [hecho] WS cliente (`websocket.rt`, `gateway_ws.rt`) 100% Rattle puro (RFC 6455, masking, fragmentación, ping/pong/close), sobre TLS 1.3 puro.
- [hecho] Dispatch tipado exhaustivo: `TypedDispatch::parse_typed` (79 eventos oficiales) + constantes `EVENT_*` completas (`gateway.rt`, `gateway_events.rt`) con tests.
- [hecho] Caché opcional (`cache.rt`): guilds, channels (índice por guild), roles, members, users y mensajes con límite configurable por canal (`DEFAULT_MESSAGE_CACHE_LIMIT` = 200), cascadas al eliminar guild/canal y `apply_dispatch` para GUILD_*, CHANNEL_*, THREAD_*, GUILD_ROLE_*, GUILD_MEMBER*, GUILD_MEMBERS_CHUNK, MESSAGE_*, USER_UPDATE con tests.
- [hecho] Sharding y reconexión: `ShardSpec`, `ShardRuntime` y `ShardManager` (identify con `shard:[id,count]`, `IdentifyLimiter` de `max_concurrency` por ventana de 5s, `ReconnectBackoff` exponencial con tope, códigos de cierre fatales vs resumibles vs 1000, op 7/9, heartbeat zombie sin ACK, resume/fresh, `from_gateway_bot`) con tests (`gateway_shard.rt`).
- [parcial] Modelos de payload por dispatch: cobertura amplia pero no todos los payloads tienen modelo de dominio dedicado; intents en `intents.rt`.
- [faltante] Validación runtime de límites de intents privilegiados por evento y cobertura de ejemplos/fixtures de Gateway más allá de tests unitarios.

## Voice
- [hecho] Voice gateway handshake completo: Hello/Identify/Ready (modos negociados), discovery UDP, Select Protocol una sola vez, Session Description con `secret_key()` tipada, Speaking, Heartbeat con detección zombie y Resume (`voice_gateway.rt`) con tests.
- [hecho] UDP discovery/send/recv en Rattle puro con `std::net::UdpSocket` (`voice_udp.rt`), test loopback incluido; `ffi/voice_udp.c` eliminado.
- [hecho/parcial] RTP packet build/parse (`voice_rtp.rt`).
- [hecho] Cifrado/modos: xsalsa20_poly1305, xsalsa20_poly1305_suffix, xsalsa20_poly1305_lite_rtpsize, aead_aes256_gcm_rtpsize, aead_xchacha20_poly1305_rtpsize en Rattle puro (`voice_crypto.rt`, `crypto_aead.rt`, `crypto_hash.rt`, `crypto_curve.rt`); sin FFI C ni OpenSSL/libsodium.
- [hecho] Voice media session: construcción desde Session Description y renegociación con reset de contadores (`voice_media.rt`) con tests.
- [hecho/parcial] Flujo extremo a extremo (sin socket en tests) Hello→Identify→Ready→discovery→Select Protocol→Session Description→media; socket UDP real vía `voice_udp` (Rattle puro) y WS vía `gateway_ws`/`websocket` (Rattle puro). Falta runtime de voz completo (abajo).
- [faltante] Audio Opus/MP3, mezcla, recepción/decodificación, reconexión de llamada, speaking por SSRC real, control de bitrate/calidad y API de alto nivel de reproducción/captura.

## DAVE / MLS (E2EE Voice)
- [hecho/parcial] Protocolo DAVE: opcodes oficiales 21-31 corregidos, framing ULEB128 (`encode/decode_uleb128`, frames de transición), sesión de transiciones con `SendTransitionReady`, prepare epoch y downgrade (`dave.rt`, `voice_gateway.rt`) con tests.
- [hecho] Primitivas criptográficas en Rattle puro verificadas contra vectores oficiales (FIPS 180, RFC 4231, RFC 5869, NIST GCM, RFC 8439, draft XChaCha20-Poly1305, RFC 7748, RFC 8032) y vectores oficiales MLS (crypto-basics, key-schedule, tree-math).
- [hecho/parcial] Runtime MLS de grupo propio (`mls.rt`): HPKE base mode DHKEM(X25519, HKDF-SHA256)+HKDF-SHA256+AES-128-GCM, credenciales Basic, LeafNode/KeyPackage con firma Ed25519, ratchet tree (resolución, direct path, copath, tree hash, parent hashes, unmerged leaves, update path), key schedule RFC 9420, `MlsGroup` (create, propose/add/remove, commit+welcome, join_from_welcome, process_commit, mensajes de aplicación con sender ratchet) y `DaveMlsRuntime` para opcodes 25–31; tests de grupo de 2–4 miembros.
- [hecho/parcial] Exporter DAVE (`Discord Secure Frames v0`, user id LE64, 16 bytes) y ratchet de sender keys con cache por generación + frames E2EE (ciphertext||tag8||ULEB128 nonce||supplemental_size||0xFAFA) en `dave.rt`.
- [hecho] Wire format RFC 9420 exacto (`mls_wire.rt`): MLSMessage/PublicMessage/PrivateMessage/Welcome/GroupInfo/KeyPackage/LeafNode/Commit/UpdatePath/Proposals/GroupSecrets/ratchet tree con encode/decode byte a byte, verificado contra los vectores oficiales `messages.json` (round-trip exacto de las 17 estructuras, 2 sets) y `welcome.json` suite 1 (`open_welcome`: KeyPackageRef por RefHash, HPKE `Welcome`, descifrado AEAD del GroupInfo, firma `GroupInfoTBS` y confirmation tag del key schedule).
- [faltante] Protocolo de grupo MLS completo interoperable con cliente Discord (procesamiento real de mensajes DAVE en sesión de voz real, external sender/commit/welcome del gateway de Discord).

## Components V2, modales y multipart
- [hecho] Builders hand-written de Components V2 (`components_v2.rt`): `MediaItem`, `TextDisplay`, `Thumbnail` (`ThumbnailSize`), `MediaGallery`/`MediaGalleryItem`, `File`, `Separator` (`SeparatorSpacing`), `Section` (`SectionAccessory` Button/Thumbnail), `Container` (`ContainerChild`), `Collapsible`/`CollapsibleItem`, `Label` (`LabelComponent`) y `ComponentV2`/`ComponentsV2`; validación con longitudes UTF-16 y límites oficiales, `to_json` y tests.
- [hecho] Componentes de modal (`modal_components.rt`): `ChoiceOption`, `RadioGroup` (21), `CheckboxGroup` (22), `Checkbox` (23), `FileUpload` (19) y `ColorPicker` (28) con builders, validación, `to_json` y tests; integrados en `Label`.
- [hecho] Multipart real de adjuntos: `http.rt` arma `multipart/form-data` en Rattle puro (hasta 64 partes, validación de nombre/filename/content-type, POST/PATCH/PUT, `X-Audit-Log-Reason`); `rest.rt` expone `MultipartForm`, `MultipartFile`, `post/patch/put_multipart[_with_reason]`, `create_message_files` y `edit_message_files`; `rest_api.rt` agrega `create_message_with_files` y `edit_message_with_files`; tests loopback.
- [parcial] Los endpoints multipart del OpenAPI están cubiertos por `api_*_typed` con structs de request, pero el envío de archivos reales usa la ruta multipart de `rest.rt`/helpers dedicados; falta unificar ergonomía (subida de archivos binarios) en la capa generada.

## Paridad de librería (capa de aplicación)
- [hecho] `markdown.rt`: sintaxis oficial de formato de mensajes (markdown escapado, code blocks, menciones, emojis, timestamps) y truncado UTF-16, con tests.
- [hecho] `permissions_calc.rt`: permisos base (owner/admin/@everyone/roles) y overwrites de canal (rol/miembro) con tests.
- [hecho] `app_commands.rt`: `AppCommand`, `AppCommandOption`, `AppCommandSet` (JSON oficial de registro) y parseo de opciones de interacción, con tests.
- [hecho] `interaction_http.rt`: verificación de firmas Ed25519 de interacciones HTTP (timestamp + body) y parseo, con tests.
- [hecho] `client.rt`: `Client`, `ClientEvent` (decode de `MESSAGE_CREATE`/interacciones), `poll` con tick de heartbeat y helpers REST de mensajes; `GatewaySession::tick`.
- [hecho] `voice_e2ee.rt`: puente de opcodes 21–31 entre gateway de voz, `DaveSession` y `DaveMlsRuntime`, con cifrado/descifrado de frames E2EE entre pares y tests.
- [hecho/parcial] Capa de alto nivel: `gateway_runtime.rt` con sharding automático integrado (sockets reales por shard, identify limiter oficial, heartbeats, reconexión con backoff, eventos tipados por shard vía `TypedDispatch`), `ClientEvent::typed()` y registro de comandos contra REST (`sync_global_commands`, `sync_guild_commands`, `auto_runtime`). Rate limit REST completo: buckets oficiales por `X-RateLimit-Bucket` con major parameters, 429 por ruta y global, y acelerador global proactivo configurable (50 req/s por defecto) compartido entre shards al reusar un solo `DiscordRest`. Ejemplos ejecutables en `examples/` (ping, slash, voice) con `update_voice_state`/`shard_for_guild` en el runtime.

## Infraestructura / FFI / Codegen
- [hecho] Capa generada desde OpenAPI: `rest_generated.rt` (250), `typed_generated.rt` (250 typed + 230 requests + 45 query builders + 22 uniones), `model_generated.rt` (486 decoders), `enums_generated.rt` (93 namespaces) desde `discord/discord-api-spec`.
- [hecho] Codegen Rattle en `codegen/`: genera los 4 archivos (`rest_generated.rt`, `model_generated.rt`, `typed_generated.rt`, `enums_generated.rt`) desde la spec oficial con `bazel run //codegen:generate`; tests verifican salida byte a byte contra los archivos versionados. `scripts/generate_rest.py` eliminado (repo 100% Rattle).
- [hecho] Crypto en Rattle puro: se eliminó `ffi/voice_crypto.c` y las dependencias OpenSSL/libsodium; random vía /dev/urandom, AES-GCM, XSalsa20-Poly1305, XChaCha20-Poly1305, X25519 y Ed25519 con tests de vectores oficiales.
- [hecho] UDP de voz en Rattle puro: `voice_udp.rt` usa `std::net::UdpSocket` con timeouts, cierre y test loopback; `ffi/voice_udp.c` eliminado.
- [hecho] Transporte TLS 1.3/HTTP/WebSocket en Rattle puro (`tls.rt`, `http.rt`, `websocket.rt`); FFI C (`ffi/rest_curl.c`, `ffi/gateway_ws.c`) eliminado.
- [hecho] Inflador DEFLATE/zlib en Rattle puro (`inflate.rt`): RFC 1951 completo (bloques almacenados, Huffman fijo y dinámico, LZ77), RFC 1950 con adler32, verificado contra vectores de una implementación de referencia; `GatewaySocket` descomprime automáticamente los frames binarios del gateway (payload compression con `IdentifyOptions::set_compress(true)`). `zlib-stream` transport compression soportada: `ZlibStream` streaming con ventana LZ77 compartida de 32 KB entre mensajes (validada contra chunks reales de zlib con Z_SYNC_FLUSH), `GatewaySocket::open_compressed` con rearmado por sufijo `00 00 FF FF` y `GatewayRuntime::set_transport_compression`. Pendiente menor: `permessage-deflate` (extensión WS; no la exige el gateway).
- [hecho] CI GitHub Actions `rattle-build.yml` construye y testea con Rattle.
- [hecho] `.gitattributes` marca `*.rt` como Rust para Linguist y marca generados.

## Pendientes principales (siguiente trabajo)
- [hecho] Sustituir `ffi/rest_curl.c` y `ffi/gateway_ws.c` por implementaciones en Rattle puro (TLS 1.3, HTTP/1.1, WebSocket).
- Probar el runtime DAVE end-to-end contra un cliente Discord real en sesión de voz (los formatos binarios RFC 9420 ya están verificados contra los vectores oficiales).
- Voz completa: Opus/MP3, mezcla, recepción/decodificación, speaking real, reconexión de llamada, API de alto nivel.
- Capa de alto nivel: cliente con sharding integrado, eventos tipados de dominio, registro de comandos, voz integrada.
- Mock de Discord en Rattle para tests de integración sin red; ejemplos ejecutables; pruebas formales AnTT donde aplique.
- Refinar helpers hand-written delegados (`rest_api_extra.rt`) con modelos/request de dominio más ergonómicos donde haga falta (lobbies, partner-sdk, OAuth2 avanzadas, búsquedas, thread search, target-users de invites).
