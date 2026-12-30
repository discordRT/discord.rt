# Coverage

Discord end to end, in Rattle.

From the socket to the slash command, everything lives in this repository: TLS 1.3, HTTP, WebSocket, UDP, compression and cryptography are written in Rattle. The 250 REST operations are generated from Discord's OpenAPI specification. The Gateway, Voice and DAVE follow Discord's documentation.

This page says what the library covers, where its limits are and how each part was checked. The 250 REST operations are listed at the end.

Status at version 0.4.3: 78 modules, 541 tests, 4 example programs.

To start a bot, follow the [Kickstart](docs/KICKSTART.md). The [examples](docs/EXAMPLES.md) are complete programs, and every build compiles them. [Architecture](docs/ARCHITECTURE.md) maps the modules.

## What works today

| Area | Status | What it does |
|---|---|---|
| REST | 247 of 250 operations | Messages, channels, guilds, roles, webhooks, commands and the rest, with the reason Discord writes in the audit log. The other three take a file, see [Limits](#limits). |
| Rate limits | Complete | Follows Discord's limits by itself: the bucket of each channel, guild and webhook, the global limit and a ceiling of 50 requests per second. A limit longer than a minute comes back as an error with the time left. |
| Files | Messages in channels | Sends attachments when a message is created or edited, and downloads binary answers. |
| Gateway | Checked on Discord | Connects, keeps the heartbeat, reconnects and resumes by itself. Delivers the 79 official events already typed. |
| Sharding | Complete | Splits the bot into as many connections as Discord asks for. |
| Gateway compression | Complete | Payload compression and `zlib-stream`. |
| Commands and interactions | Complete | Registers commands, answers interactions and verifies the signature of HTTP interactions. |
| Components and modals | Complete | Buttons, selects, Components V2 and modal components, checked against Discord's limits. |
| Cache | Complete | Keeps guilds, channels, roles, members and messages when you turn it on. |
| Voice | Waiting for its first live call | Joins a channel, negotiates encryption, sends and receives Opus frames. |
| End-to-end encryption (DAVE) | Waiting for its first live call | Agrees on keys as people come and go, encrypts every frame and gives the privacy code to compare in the call. Discord has asked for it in every call since March 2026. |
| Network and cryptography | Complete | TLS 1.3, HTTP, WebSocket, UDP, certificates and every primitive are written in Rattle. |

## Limits

- **Half of the live check is done.** With a real bot on Discord, the gateway connects, receives events with and without compression and resumes after a cut. REST creates and changes channels and roles, registers and deletes commands and reads the audit log. Messages, files, webhooks and answers to interactions come next.
- **Voice has yet to meet a real call.** Since March 2026 Discord only accepts calls with end-to-end encryption (DAVE). The library passes the MLS vectors and a whole call against a simulated voice gateway, and a call with a Discord client comes next. Until then, treat voice as unconfirmed.
- **Files travel with channel messages.** Answers to interactions, webhooks and forum posts send theirs through `RestClient::post_multipart`. So do `create_guild_sticker`, `upload_application_attachment` and `update_invite_target_users`, which Discord only accepts as a form.
- **Voice takes Opus frames.** The [opus](https://github.com/discordRT/opus) library reads them from Ogg Opus files. Encoding and decoding audio are its next steps.
- **It builds on x86-64 Linux with AVX2, with Bazel.** The [Kickstart](docs/KICKSTART.md) shows how to work from Windows and macOS.
- **31 typed functions return `JsonValue`.** Discord's specification gives their answer several shapes or leaves it open. Channels, webhooks, invites and scheduled events have a helper that returns a model, such as `get_channel`.
- **The examples need a real token to run.** CI compiles them. The tests reach Discord over TLS without logging in.

## How it was checked

- **Every push** runs the 524 tests and the test of the code generator in GitHub Actions.
- **REST:** generated from Discord's specification (`discord/discord-api-spec`, commit `860a2708`: 157 routes, 250 operations, 552 schemas). CI generates the files again and fails when they differ from the committed ones.
- **Models:** 1,066 answers built from Discord's specification, with the fewest and the most fields each one allows.
- **Connections:** a real bot on Discord, and simulated servers that go silent, refuse the token, split their messages, answer late or close with each kind of code.
- **Cryptography:** official vectors from FIPS 180, NIST GCM and RFC 4231, 5869, 5903, 6979, 7748, 8032, 8439 and 9180.
- **MLS:** the working group's interoperability vectors for cipher suites 1 and 2, from the primitives to clients that join a group and follow every commit.
- **DAVE:** published answers for the key ratchet and the privacy code, and a call negotiated over a simulated voice gateway.
- **Compression:** data compressed with zlib and with .NET.

## Next

1. The rest of the live check, and a live call with a Discord client.
2. Files in every operation that takes them.
3. A model for each function that returns `JsonValue`.
4. `permessage-deflate`, a WebSocket extension the Gateway leaves optional.

## The 250 REST operations

Each row gives an operation and its name in Discord's specification. On `DiscordRest`, `api_<name>` returns the raw JSON and `api_<name>_typed` decodes it. `query` and `body` mark the operations that take query parameters or a body. Everyday calls also have shorter helpers, such as `create_message` and `get_channel`.

### Applications (22)

- `GET /applications/@me` - `get_my_application`
- `PATCH /applications/@me` - `update_my_application` (body)
- `GET /applications/{application_id}` - `get_application`
- `PATCH /applications/{application_id}` - `update_application` (body)
- `GET /applications/{application_id}/activity-instances/{instance_id}` - `applications_get_activity_instance`
- `POST /applications/{application_id}/attachment` - `upload_application_attachment` (body)
- `GET /applications/{application_id}/commands` - `list_application_commands` (query)
- `POST /applications/{application_id}/commands` - `create_application_command` (body)
- `PUT /applications/{application_id}/commands` - `bulk_set_application_commands` (body)
- `GET /applications/{application_id}/commands/{command_id}` - `get_application_command`
- `PATCH /applications/{application_id}/commands/{command_id}` - `update_application_command` (body)
- `DELETE /applications/{application_id}/commands/{command_id}` - `delete_application_command`
- `GET /applications/{application_id}/emojis` - `list_application_emojis`
- `POST /applications/{application_id}/emojis` - `create_application_emoji` (body)
- `GET /applications/{application_id}/emojis/{emoji_id}` - `get_application_emoji`
- `PATCH /applications/{application_id}/emojis/{emoji_id}` - `update_application_emoji` (body)
- `DELETE /applications/{application_id}/emojis/{emoji_id}` - `delete_application_emoji`
- `GET /applications/{application_id}/entitlements` - `get_entitlements` (query)
- `POST /applications/{application_id}/entitlements` - `create_entitlement` (body)
- `GET /applications/{application_id}/entitlements/{entitlement_id}` - `get_entitlement`
- `DELETE /applications/{application_id}/entitlements/{entitlement_id}` - `delete_entitlement`
- `POST /applications/{application_id}/entitlements/{entitlement_id}/consume` - `consume_entitlement`

### Guild application commands (9)

- `GET /applications/{application_id}/guilds/{guild_id}/commands` - `list_guild_application_commands` (query)
- `POST /applications/{application_id}/guilds/{guild_id}/commands` - `create_guild_application_command` (body)
- `PUT /applications/{application_id}/guilds/{guild_id}/commands` - `bulk_set_guild_application_commands` (body)
- `GET /applications/{application_id}/guilds/{guild_id}/commands/permissions` - `list_guild_application_command_permissions`
- `GET /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` - `get_guild_application_command`
- `PATCH /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` - `update_guild_application_command` (body)
- `DELETE /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` - `delete_guild_application_command`
- `GET /applications/{application_id}/guilds/{guild_id}/commands/{command_id}/permissions` - `get_guild_application_command_permissions`
- `PUT /applications/{application_id}/guilds/{guild_id}/commands/{command_id}/permissions` - `set_guild_application_command_permissions` (body)

### Role connection metadata (2)

- `GET /applications/{application_id}/role-connections/metadata` - `get_application_role_connections_metadata`
- `PUT /applications/{application_id}/role-connections/metadata` - `update_application_role_connections_metadata` (body)

### Channels, messages, reactions, pins, threads and polls (50)

- `GET /channels/{channel_id}` - `get_channel`
- `PATCH /channels/{channel_id}` - `update_channel` (body)
- `DELETE /channels/{channel_id}` - `delete_channel`
- `POST /channels/{channel_id}/followers` - `follow_channel` (body)
- `GET /channels/{channel_id}/invites` - `list_channel_invites`
- `POST /channels/{channel_id}/invites` - `create_channel_invite` (body)
- `GET /channels/{channel_id}/messages` - `list_messages` (query)
- `POST /channels/{channel_id}/messages` - `create_message` (body)
- `POST /channels/{channel_id}/messages/bulk-delete` - `bulk_delete_messages` (body)
- `GET /channels/{channel_id}/messages/pins` - `list_pins` (query)
- `PUT /channels/{channel_id}/messages/pins/{message_id}` - `create_pin`
- `DELETE /channels/{channel_id}/messages/pins/{message_id}` - `delete_pin`
- `GET /channels/{channel_id}/messages/{message_id}` - `get_message`
- `PATCH /channels/{channel_id}/messages/{message_id}` - `update_message` (body)
- `DELETE /channels/{channel_id}/messages/{message_id}` - `delete_message`
- `POST /channels/{channel_id}/messages/{message_id}/crosspost` - `crosspost_message`
- `DELETE /channels/{channel_id}/messages/{message_id}/reactions` - `delete_all_message_reactions`
- `GET /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}` - `list_message_reactions_by_emoji` (query)
- `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}` - `delete_all_message_reactions_by_emoji`
- `PUT /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/@me` - `add_my_message_reaction`
- `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/@me` - `delete_my_message_reaction`
- `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/{user_id}` - `delete_user_message_reaction`
- `POST /channels/{channel_id}/messages/{message_id}/threads` - `create_thread_from_message` (body)
- `GET /channels/{channel_id}/permissions/member/{user_id}` - `get_channel_member_permissions` (query)
- `GET /channels/{channel_id}/permissions/role/{role_id}` - `get_channel_role_permissions` (query)
- `PUT /channels/{channel_id}/permissions/{overwrite_id}` - `set_channel_permission_overwrite` (body)
- `DELETE /channels/{channel_id}/permissions/{overwrite_id}` - `delete_channel_permission_overwrite`
- `GET /channels/{channel_id}/pins` - `deprecated_list_pins`
- `PUT /channels/{channel_id}/pins/{message_id}` - `deprecated_create_pin`
- `DELETE /channels/{channel_id}/pins/{message_id}` - `deprecated_delete_pin`
- `GET /channels/{channel_id}/polls/{message_id}/answers/{answer_id}` - `get_answer_voters` (query)
- `POST /channels/{channel_id}/polls/{message_id}/expire` - `poll_expire`
- `PUT /channels/{channel_id}/recipients/{user_id}` - `add_group_dm_user` (body)
- `DELETE /channels/{channel_id}/recipients/{user_id}` - `delete_group_dm_user`
- `POST /channels/{channel_id}/send-soundboard-sound` - `send_soundboard_sound` (body)
- `GET /channels/{channel_id}/thread-members` - `list_thread_members` (query)
- `PUT /channels/{channel_id}/thread-members/@me` - `join_thread`
- `DELETE /channels/{channel_id}/thread-members/@me` - `leave_thread`
- `GET /channels/{channel_id}/thread-members/{user_id}` - `get_thread_member` (query)
- `PUT /channels/{channel_id}/thread-members/{user_id}` - `add_thread_member`
- `DELETE /channels/{channel_id}/thread-members/{user_id}` - `delete_thread_member`
- `POST /channels/{channel_id}/threads` - `create_thread` (body)
- `GET /channels/{channel_id}/threads/archived/private` - `list_private_archived_threads` (query)
- `GET /channels/{channel_id}/threads/archived/public` - `list_public_archived_threads` (query)
- `GET /channels/{channel_id}/threads/search` - `thread_search` (query)
- `POST /channels/{channel_id}/typing` - `trigger_typing_indicator`
- `GET /channels/{channel_id}/users/@me/threads/archived/private` - `list_my_private_archived_threads` (query)
- `PUT /channels/{channel_id}/voice-status` - `update_voice_channel_status` (body)
- `GET /channels/{channel_id}/webhooks` - `list_channel_webhooks`
- `POST /channels/{channel_id}/webhooks` - `create_webhook` (body)

### Gateway (2)

- `GET /gateway` - `get_gateway`
- `GET /gateway/bot` - `get_bot_gateway`

### Guilds (92)

- `GET /guilds/{guild_id}` - `get_guild` (query)
- `PATCH /guilds/{guild_id}` - `update_guild` (body)
- `GET /guilds/{guild_id}/audit-logs` - `list_guild_audit_log_entries` (query)
- `GET /guilds/{guild_id}/auto-moderation/rules` - `list_auto_moderation_rules`
- `POST /guilds/{guild_id}/auto-moderation/rules` - `create_auto_moderation_rule` (body)
- `GET /guilds/{guild_id}/auto-moderation/rules/{rule_id}` - `get_auto_moderation_rule`
- `PATCH /guilds/{guild_id}/auto-moderation/rules/{rule_id}` - `update_auto_moderation_rule` (body)
- `DELETE /guilds/{guild_id}/auto-moderation/rules/{rule_id}` - `delete_auto_moderation_rule`
- `GET /guilds/{guild_id}/bans` - `list_guild_bans` (query)
- `GET /guilds/{guild_id}/bans/{user_id}` - `get_guild_ban`
- `PUT /guilds/{guild_id}/bans/{user_id}` - `ban_user_from_guild` (body)
- `DELETE /guilds/{guild_id}/bans/{user_id}` - `unban_user_from_guild` (body)
- `POST /guilds/{guild_id}/bulk-ban` - `bulk_ban_users_from_guild` (body)
- `GET /guilds/{guild_id}/channels` - `list_guild_channels`
- `POST /guilds/{guild_id}/channels` - `create_guild_channel` (body)
- `PATCH /guilds/{guild_id}/channels` - `bulk_update_guild_channels` (body)
- `GET /guilds/{guild_id}/emojis` - `list_guild_emojis`
- `POST /guilds/{guild_id}/emojis` - `create_guild_emoji` (body)
- `GET /guilds/{guild_id}/emojis/{emoji_id}` - `get_guild_emoji`
- `PATCH /guilds/{guild_id}/emojis/{emoji_id}` - `update_guild_emoji` (body)
- `DELETE /guilds/{guild_id}/emojis/{emoji_id}` - `delete_guild_emoji`
- `PUT /guilds/{guild_id}/incident-actions` - `update_guild_incident_actions` (body)
- `GET /guilds/{guild_id}/integrations` - `list_guild_integrations`
- `DELETE /guilds/{guild_id}/integrations/{integration_id}` - `delete_guild_integration`
- `GET /guilds/{guild_id}/invites` - `list_guild_invites`
- `GET /guilds/{guild_id}/members` - `list_guild_members` (query)
- `PATCH /guilds/{guild_id}/members/@me` - `update_my_guild_member` (body)
- `GET /guilds/{guild_id}/members/search` - `search_guild_members` (query)
- `GET /guilds/{guild_id}/members/{user_id}` - `get_guild_member`
- `PUT /guilds/{guild_id}/members/{user_id}` - `add_guild_member` (body)
- `PATCH /guilds/{guild_id}/members/{user_id}` - `update_guild_member` (body)
- `DELETE /guilds/{guild_id}/members/{user_id}` - `delete_guild_member`
- `PUT /guilds/{guild_id}/members/{user_id}/roles/{role_id}` - `add_guild_member_role`
- `DELETE /guilds/{guild_id}/members/{user_id}/roles/{role_id}` - `delete_guild_member_role`
- `GET /guilds/{guild_id}/messages/search` - `guild_search` (query)
- `GET /guilds/{guild_id}/new-member-welcome` - `get_guild_new_member_welcome`
- `GET /guilds/{guild_id}/onboarding` - `get_guilds_onboarding`
- `PUT /guilds/{guild_id}/onboarding` - `put_guilds_onboarding` (body)
- `GET /guilds/{guild_id}/permissions/member/{user_id}` - `get_guild_member_permissions`
- `GET /guilds/{guild_id}/permissions/role/{role_id}` - `get_guild_role_permissions`
- `GET /guilds/{guild_id}/preview` - `get_guild_preview`
- `GET /guilds/{guild_id}/prune` - `preview_prune_guild` (query)
- `POST /guilds/{guild_id}/prune` - `prune_guild` (body)
- `GET /guilds/{guild_id}/regions` - `list_guild_voice_regions`
- `GET /guilds/{guild_id}/requests` - `get_guild_join_requests` (query)
- `PATCH /guilds/{guild_id}/requests/{request_id}` - `action_guild_join_request` (body)
- `GET /guilds/{guild_id}/roles` - `list_guild_roles`
- `POST /guilds/{guild_id}/roles` - `create_guild_role` (body)
- `PATCH /guilds/{guild_id}/roles` - `bulk_update_guild_roles` (body)
- `GET /guilds/{guild_id}/roles/member-counts` - `guild_role_member_counts`
- `GET /guilds/{guild_id}/roles/{role_id}` - `get_guild_role`
- `PATCH /guilds/{guild_id}/roles/{role_id}` - `update_guild_role` (body)
- `DELETE /guilds/{guild_id}/roles/{role_id}` - `delete_guild_role`
- `GET /guilds/{guild_id}/scheduled-events` - `list_guild_scheduled_events` (query)
- `POST /guilds/{guild_id}/scheduled-events` - `create_guild_scheduled_event` (body)
- `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` - `get_guild_scheduled_event` (query)
- `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` - `update_guild_scheduled_event` (body)
- `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` - `delete_guild_scheduled_event`
- `POST /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions` - `create_guild_scheduled_event_exception` (body)
- `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` - `update_guild_scheduled_event_exception` (body)
- `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` - `delete_guild_scheduled_event_exception`
- `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users` - `list_guild_scheduled_event_users` (query)
- `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users/counts` - `count_guild_scheduled_event_users` (query)
- `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/{guild_scheduled_event_exception_id}/users` - `list_guild_scheduled_event_exception_users` (query)
- `GET /guilds/{guild_id}/soundboard-sounds` - `list_guild_soundboard_sounds`
- `POST /guilds/{guild_id}/soundboard-sounds` - `create_guild_soundboard_sound` (body)
- `GET /guilds/{guild_id}/soundboard-sounds/{sound_id}` - `get_guild_soundboard_sound`
- `PATCH /guilds/{guild_id}/soundboard-sounds/{sound_id}` - `update_guild_soundboard_sound` (body)
- `DELETE /guilds/{guild_id}/soundboard-sounds/{sound_id}` - `delete_guild_soundboard_sound`
- `GET /guilds/{guild_id}/stickers` - `list_guild_stickers`
- `POST /guilds/{guild_id}/stickers` - `create_guild_sticker` (body)
- `GET /guilds/{guild_id}/stickers/{sticker_id}` - `get_guild_sticker`
- `PATCH /guilds/{guild_id}/stickers/{sticker_id}` - `update_guild_sticker` (body)
- `DELETE /guilds/{guild_id}/stickers/{sticker_id}` - `delete_guild_sticker`
- `GET /guilds/{guild_id}/templates` - `list_guild_templates`
- `POST /guilds/{guild_id}/templates` - `create_guild_template` (body)
- `PUT /guilds/{guild_id}/templates/{code}` - `sync_guild_template`
- `PATCH /guilds/{guild_id}/templates/{code}` - `update_guild_template` (body)
- `DELETE /guilds/{guild_id}/templates/{code}` - `delete_guild_template`
- `GET /guilds/{guild_id}/threads/active` - `get_active_guild_threads`
- `GET /guilds/{guild_id}/vanity-url` - `get_guild_vanity_url`
- `GET /guilds/{guild_id}/voice-states/@me` - `get_self_voice_state`
- `PATCH /guilds/{guild_id}/voice-states/@me` - `update_self_voice_state` (body)
- `GET /guilds/{guild_id}/voice-states/{user_id}` - `get_voice_state`
- `PATCH /guilds/{guild_id}/voice-states/{user_id}` - `update_voice_state` (body)
- `GET /guilds/{guild_id}/webhooks` - `get_guild_webhooks`
- `GET /guilds/{guild_id}/welcome-screen` - `get_guild_welcome_screen`
- `PATCH /guilds/{guild_id}/welcome-screen` - `update_guild_welcome_screen` (body)
- `GET /guilds/{guild_id}/widget` - `get_guild_widget_settings`
- `PATCH /guilds/{guild_id}/widget` - `update_guild_widget_settings` (body)
- `GET /guilds/{guild_id}/widget.json` - `get_guild_widget`
- `GET /guilds/{guild_id}/widget.png` - `get_guild_widget_png` (query)

### Guild templates (1)

- `GET /guilds/templates/{code}` - `get_guild_template`

### Invites (9)

- `GET /invites/{code}` - `invite_resolve` (query)
- `DELETE /invites/{code}` - `invite_revoke`
- `GET /invites/{code}/target-users` - `get_invite_target_users`
- `PUT /invites/{code}/target-users` - `update_invite_target_users` (body)
- `POST /invites/{code}/target-users/bulk-add` - `bulk_add_invite_target_users` (body)
- `POST /invites/{code}/target-users/bulk-delete` - `bulk_remove_invite_target_users` (body)
- `GET /invites/{code}/target-users/job-status` - `get_invite_target_users_job_status`
- `PUT /invites/{code}/target-users/{user_id}` - `add_invite_target_user`
- `DELETE /invites/{code}/target-users/{user_id}` - `remove_invite_target_user`

### Interactions (1)

- `POST /interactions/{interaction_id}/{interaction_token}/callback` - `create_interaction_response` (query, body)

### Lobbies (15)

- `POST /lobbies` - `create_lobby` (body)
- `PUT /lobbies` - `create_or_join_lobby` (body)
- `GET /lobbies/{lobby_id}` - `get_lobby`
- `PATCH /lobbies/{lobby_id}` - `edit_lobby` (body)
- `DELETE /lobbies/{lobby_id}` - `delete_lobby`
- `PATCH /lobbies/{lobby_id}/channel-linking` - `edit_lobby_channel_link` (body)
- `DELETE /lobbies/{lobby_id}/members/@me` - `leave_lobby`
- `POST /lobbies/{lobby_id}/members/@me/invites` - `create_linked_lobby_guild_invite_for_self`
- `POST /lobbies/{lobby_id}/members/bulk` - `bulk_update_lobby_members` (body)
- `PUT /lobbies/{lobby_id}/members/{user_id}` - `add_lobby_member` (body)
- `DELETE /lobbies/{lobby_id}/members/{user_id}` - `delete_lobby_member`
- `POST /lobbies/{lobby_id}/members/{user_id}/invites` - `create_linked_lobby_guild_invite_for_user`
- `GET /lobbies/{lobby_id}/messages` - `get_lobby_messages` (query)
- `POST /lobbies/{lobby_id}/messages` - `create_lobby_message` (body)
- `PUT /lobbies/{lobby_id}/messages/{message_id}/moderation-metadata` - `update_lobby_message_external_moderation_metadata` (body)

### OAuth2 (4)

- `GET /oauth2/@me` - `get_my_oauth2_authorization`
- `GET /oauth2/applications/@me` - `get_my_oauth2_application`
- `GET /oauth2/keys` - `get_public_keys`
- `GET /oauth2/userinfo` - `get_openid_connect_userinfo`

### Partner SDK (5)

- `PUT /partner-sdk/dms/{user_id_1}/{user_id_2}/messages/{message_id}/moderation-metadata` - `update_user_message_external_moderation_metadata` (body)
- `POST /partner-sdk/provisional-accounts/unmerge` - `partner_sdk_unmerge_provisional_account` (body)
- `POST /partner-sdk/provisional-accounts/unmerge/bot` - `bot_partner_sdk_unmerge_provisional_account` (body)
- `POST /partner-sdk/token` - `partner_sdk_token` (body)
- `POST /partner-sdk/token/bot` - `bot_partner_sdk_token` (body)

### SKUs and subscriptions (2)

- `GET /skus/{sku_id}/subscriptions` - `get_sku_subscriptions` (query)
- `GET /skus/{sku_id}/subscriptions/{subscription_id}` - `get_sku_subscription` (query)

### Soundboard (1)

- `GET /soundboard-default-sounds` - `get_soundboard_default_sounds`

### Stage instances (4)

- `POST /stage-instances` - `create_stage_instance` (body)
- `GET /stage-instances/{channel_id}` - `get_stage_instance`
- `PATCH /stage-instances/{channel_id}` - `update_stage_instance` (body)
- `DELETE /stage-instances/{channel_id}` - `delete_stage_instance`

### Stickers (3)

- `GET /sticker-packs` - `list_sticker_packs`
- `GET /sticker-packs/{pack_id}` - `get_sticker_pack`
- `GET /stickers/{sticker_id}` - `get_sticker`

### Users (12)

- `GET /users/@me` - `get_my_user`
- `PATCH /users/@me` - `update_my_user` (body)
- `GET /users/@me/applications/{application_id}/entitlements` - `get_current_user_application_entitlements` (query)
- `GET /users/@me/applications/{application_id}/role-connection` - `get_application_user_role_connection`
- `PUT /users/@me/applications/{application_id}/role-connection` - `update_application_user_role_connection` (body)
- `DELETE /users/@me/applications/{application_id}/role-connection` - `delete_application_user_role_connection`
- `POST /users/@me/channels` - `create_dm` (body)
- `GET /users/@me/connections` - `list_my_connections`
- `GET /users/@me/guilds` - `list_my_guilds` (query)
- `DELETE /users/@me/guilds/{guild_id}` - `leave_guild`
- `GET /users/@me/guilds/{guild_id}/member` - `get_my_guild_member`
- `GET /users/{user_id}` - `get_user`

### Voice regions (1)

- `GET /voice/regions` - `list_voice_regions`

### Webhooks (15)

- `GET /webhooks/{webhook_id}` - `get_webhook`
- `PATCH /webhooks/{webhook_id}` - `update_webhook` (body)
- `DELETE /webhooks/{webhook_id}` - `delete_webhook`
- `GET /webhooks/{webhook_id}/{webhook_token}` - `get_webhook_by_token`
- `POST /webhooks/{webhook_id}/{webhook_token}` - `execute_webhook` (query, body)
- `PATCH /webhooks/{webhook_id}/{webhook_token}` - `update_webhook_by_token` (body)
- `DELETE /webhooks/{webhook_id}/{webhook_token}` - `delete_webhook_by_token`
- `POST /webhooks/{webhook_id}/{webhook_token}/github` - `execute_github_compatible_webhook` (query, body)
- `GET /webhooks/{webhook_id}/{webhook_token}/messages/@original` - `get_original_webhook_message` (query)
- `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/@original` - `update_original_webhook_message` (query, body)
- `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/@original` - `delete_original_webhook_message` (query)
- `GET /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` - `get_webhook_message` (query)
- `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` - `update_webhook_message` (query, body)
- `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` - `delete_webhook_message` (query)
- `POST /webhooks/{webhook_id}/{webhook_token}/slack` - `execute_slack_compatible_webhook` (query, body)
