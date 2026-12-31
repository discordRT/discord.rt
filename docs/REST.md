# REST functions

Every function of `Rest`, which `Bot` has too, with the route it calls. The names are the ones in Discord's documentation, and each one links to its place there.

## Application

| Function | Route |
|---|---|
| [`get_current_application`](https://docs.discord.com/developers/resources/application#get-current-application) | `GET /applications/@me` |
| [`edit_current_application`](https://docs.discord.com/developers/resources/application#edit-current-application) | `PATCH /applications/@me` |
| [`get_application_activity_instance`](https://docs.discord.com/developers/resources/application#get-application-activity-instance) | `GET /applications/{application_id}/activity-instances/{instance_id}` |

## Application Identity Profile

| Function | Route |
|---|---|
| [`update_application_identity_profile`](https://docs.discord.com/developers/resources/application-identity-profile#update-application-identity-profile) | `PATCH /applications/{application_id}/users/{user_id}/identities/{provider_issued_user_id}/profile` |
| [`get_application_identity_profile`](https://docs.discord.com/developers/resources/application-identity-profile#get-application-identity-profile) | `GET /applications/{application_id}/users/{user_id}/identities/{provider_issued_user_id}/profile` |
| [`get_application_identities_by_user_id`](https://docs.discord.com/developers/resources/application-identity-profile#get-application-identities-by-user-id) | `GET /users/{user_id}/application-identities/{application_id}` |
| [`get_application_identities_by_external_id`](https://docs.discord.com/developers/resources/application-identity-profile#get-application-identities-by-external-id) | `GET /applications/{application_id}/application-identities/{provider_type}/{provider_issued_user_id}` |
| [`delete_application_identity`](https://docs.discord.com/developers/resources/application-identity-profile#delete-application-identity) | `POST /users/{user_id}/application-identities/{application_id}/{provider_type}/{provider_issued_user_id}/delete` |

## Application Commands

| Function | Route |
|---|---|
| [`get_global_application_commands`](https://docs.discord.com/developers/interactions/application-commands#get-global-application-commands) | `GET /applications/{application_id}/commands` |
| [`create_global_application_command`](https://docs.discord.com/developers/interactions/application-commands#create-global-application-command) | `POST /applications/{application_id}/commands` |
| [`bulk_overwrite_global_application_commands`](https://docs.discord.com/developers/interactions/application-commands#bulk-overwrite-global-application-commands) | `PUT /applications/{application_id}/commands` |
| [`get_global_application_command`](https://docs.discord.com/developers/interactions/application-commands#get-global-application-command) | `GET /applications/{application_id}/commands/{command_id}` |
| [`edit_global_application_command`](https://docs.discord.com/developers/interactions/application-commands#edit-global-application-command) | `PATCH /applications/{application_id}/commands/{command_id}` |
| [`delete_global_application_command`](https://docs.discord.com/developers/interactions/application-commands#delete-global-application-command) | `DELETE /applications/{application_id}/commands/{command_id}` |
| [`get_guild_application_commands`](https://docs.discord.com/developers/interactions/application-commands#get-guild-application-commands) | `GET /applications/{application_id}/guilds/{guild_id}/commands` |
| [`create_guild_application_command`](https://docs.discord.com/developers/interactions/application-commands#create-guild-application-command) | `POST /applications/{application_id}/guilds/{guild_id}/commands` |
| [`bulk_overwrite_guild_application_commands`](https://docs.discord.com/developers/interactions/application-commands#bulk-overwrite-guild-application-commands) | `PUT /applications/{application_id}/guilds/{guild_id}/commands` |
| [`get_guild_application_command_permissions`](https://docs.discord.com/developers/interactions/application-commands#get-guild-application-command-permissions) | `GET /applications/{application_id}/guilds/{guild_id}/commands/permissions` |
| [`get_guild_application_command`](https://docs.discord.com/developers/interactions/application-commands#get-guild-application-command) | `GET /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` |
| [`edit_guild_application_command`](https://docs.discord.com/developers/interactions/application-commands#edit-guild-application-command) | `PATCH /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` |
| [`delete_guild_application_command`](https://docs.discord.com/developers/interactions/application-commands#delete-guild-application-command) | `DELETE /applications/{application_id}/guilds/{guild_id}/commands/{command_id}` |
| [`get_application_command_permissions`](https://docs.discord.com/developers/interactions/application-commands#get-application-command-permissions) | `GET /applications/{application_id}/guilds/{guild_id}/commands/{command_id}/permissions` |
| [`edit_application_command_permissions`](https://docs.discord.com/developers/interactions/application-commands#edit-application-command-permissions) | `PUT /applications/{application_id}/guilds/{guild_id}/commands/{command_id}/permissions` |

## Emoji

| Function | Route |
|---|---|
| [`list_application_emojis`](https://docs.discord.com/developers/resources/emoji#list-application-emojis) | `GET /applications/{application_id}/emojis` |
| [`create_application_emoji`](https://docs.discord.com/developers/resources/emoji#create-application-emoji) | `POST /applications/{application_id}/emojis` |
| [`get_application_emoji`](https://docs.discord.com/developers/resources/emoji#get-application-emoji) | `GET /applications/{application_id}/emojis/{emoji_id}` |
| [`modify_application_emoji`](https://docs.discord.com/developers/resources/emoji#modify-application-emoji) | `PATCH /applications/{application_id}/emojis/{emoji_id}` |
| [`delete_application_emoji`](https://docs.discord.com/developers/resources/emoji#delete-application-emoji) | `DELETE /applications/{application_id}/emojis/{emoji_id}` |
| [`list_guild_emojis`](https://docs.discord.com/developers/resources/emoji#list-guild-emojis) | `GET /guilds/{guild_id}/emojis` |
| [`create_guild_emoji`](https://docs.discord.com/developers/resources/emoji#create-guild-emoji) | `POST /guilds/{guild_id}/emojis` |
| [`get_guild_emoji`](https://docs.discord.com/developers/resources/emoji#get-guild-emoji) | `GET /guilds/{guild_id}/emojis/{emoji_id}` |
| [`modify_guild_emoji`](https://docs.discord.com/developers/resources/emoji#modify-guild-emoji) | `PATCH /guilds/{guild_id}/emojis/{emoji_id}` |
| [`delete_guild_emoji`](https://docs.discord.com/developers/resources/emoji#delete-guild-emoji) | `DELETE /guilds/{guild_id}/emojis/{emoji_id}` |

## Entitlement

| Function | Route |
|---|---|
| [`list_entitlements`](https://docs.discord.com/developers/resources/entitlement#list-entitlements) | `GET /applications/{application_id}/entitlements` |
| [`create_test_entitlement`](https://docs.discord.com/developers/resources/entitlement#create-test-entitlement) | `POST /applications/{application_id}/entitlements` |
| [`get_entitlement`](https://docs.discord.com/developers/resources/entitlement#get-entitlement) | `GET /applications/{application_id}/entitlements/{entitlement_id}` |
| [`delete_test_entitlement`](https://docs.discord.com/developers/resources/entitlement#delete-test-entitlement) | `DELETE /applications/{application_id}/entitlements/{entitlement_id}` |
| [`consume_entitlement`](https://docs.discord.com/developers/resources/entitlement#consume-an-entitlement) | `POST /applications/{application_id}/entitlements/{entitlement_id}/consume` |

## Application Role Connection Metadata

| Function | Route |
|---|---|
| [`get_application_role_connection_metadata_records`](https://docs.discord.com/developers/resources/application-role-connection-metadata#get-application-role-connection-metadata-records) | `GET /applications/{application_id}/role-connections/metadata` |
| [`update_application_role_connection_metadata_records`](https://docs.discord.com/developers/resources/application-role-connection-metadata#update-application-role-connection-metadata-records) | `PUT /applications/{application_id}/role-connections/metadata` |

## Channel

| Function | Route |
|---|---|
| [`get_channel`](https://docs.discord.com/developers/resources/channel#get-channel) | `GET /channels/{channel_id}` |
| [`modify_channel`](https://docs.discord.com/developers/resources/channel#modify-channel) | `PATCH /channels/{channel_id}` |
| [`delete_channel`](https://docs.discord.com/developers/resources/channel#delete/close-channel) | `DELETE /channels/{channel_id}` |
| [`follow_announcement_channel`](https://docs.discord.com/developers/resources/channel#follow-announcement-channel) | `POST /channels/{channel_id}/followers` |
| [`get_channel_invites`](https://docs.discord.com/developers/resources/channel#get-channel-invites) | `GET /channels/{channel_id}/invites` |
| [`create_channel_invite`](https://docs.discord.com/developers/resources/channel#create-channel-invite) | `POST /channels/{channel_id}/invites` |
| [`start_thread_from_message`](https://docs.discord.com/developers/resources/channel#start-thread-from-message) | `POST /channels/{channel_id}/messages/{message_id}/threads` |
| [`get_channel_member_permissions`](https://docs.discord.com/developers/resources/channel#get-channel-member-permissions) | `GET /channels/{channel_id}/permissions/member/{user_id}` |
| [`get_channel_role_permissions`](https://docs.discord.com/developers/resources/channel#get-channel-role-permissions) | `GET /channels/{channel_id}/permissions/role/{role_id}` |
| [`edit_channel_permissions`](https://docs.discord.com/developers/resources/channel#edit-channel-permissions) | `PUT /channels/{channel_id}/permissions/{overwrite_id}` |
| [`delete_channel_permission`](https://docs.discord.com/developers/resources/channel#delete-channel-permission) | `DELETE /channels/{channel_id}/permissions/{overwrite_id}` |
| [`group_dm_add_recipient`](https://docs.discord.com/developers/resources/channel#group-dm-add-recipient) | `PUT /channels/{channel_id}/recipients/{user_id}` |
| [`group_dm_remove_recipient`](https://docs.discord.com/developers/resources/channel#group-dm-remove-recipient) | `DELETE /channels/{channel_id}/recipients/{user_id}` |
| [`list_thread_members`](https://docs.discord.com/developers/resources/channel#list-thread-members) | `GET /channels/{channel_id}/thread-members` |
| [`join_thread`](https://docs.discord.com/developers/resources/channel#join-thread) | `PUT /channels/{channel_id}/thread-members/@me` |
| [`leave_thread`](https://docs.discord.com/developers/resources/channel#leave-thread) | `DELETE /channels/{channel_id}/thread-members/@me` |
| [`get_thread_member`](https://docs.discord.com/developers/resources/channel#get-thread-member) | `GET /channels/{channel_id}/thread-members/{user_id}` |
| [`add_thread_member`](https://docs.discord.com/developers/resources/channel#add-thread-member) | `PUT /channels/{channel_id}/thread-members/{user_id}` |
| [`remove_thread_member`](https://docs.discord.com/developers/resources/channel#remove-thread-member) | `DELETE /channels/{channel_id}/thread-members/{user_id}` |
| [`start_thread`](https://docs.discord.com/developers/resources/channel#start-thread-without-message) | `POST /channels/{channel_id}/threads` |
| [`list_private_archived_threads`](https://docs.discord.com/developers/resources/channel#list-private-archived-threads) | `GET /channels/{channel_id}/threads/archived/private` |
| [`list_public_archived_threads`](https://docs.discord.com/developers/resources/channel#list-public-archived-threads) | `GET /channels/{channel_id}/threads/archived/public` |
| [`trigger_typing_indicator`](https://docs.discord.com/developers/resources/channel#trigger-typing-indicator) | `POST /channels/{channel_id}/typing` |
| [`list_joined_private_archived_threads`](https://docs.discord.com/developers/resources/channel#list-joined-private-archived-threads) | `GET /channels/{channel_id}/users/@me/threads/archived/private` |
| [`set_voice_channel_status`](https://docs.discord.com/developers/resources/channel#set-voice-channel-status) | `PUT /channels/{channel_id}/voice-status` |

## Message

| Function | Route |
|---|---|
| [`get_channel_messages`](https://docs.discord.com/developers/resources/message#get-channel-messages) | `GET /channels/{channel_id}/messages` |
| [`create_message`](https://docs.discord.com/developers/resources/message#create-message) | `POST /channels/{channel_id}/messages` |
| [`bulk_delete_messages`](https://docs.discord.com/developers/resources/message#bulk-delete-messages) | `POST /channels/{channel_id}/messages/bulk-delete` |
| [`get_channel_pins`](https://docs.discord.com/developers/resources/message#get-channel-pins) | `GET /channels/{channel_id}/messages/pins` |
| [`pin_message`](https://docs.discord.com/developers/resources/message#pin-message) | `PUT /channels/{channel_id}/messages/pins/{message_id}` |
| [`unpin_message`](https://docs.discord.com/developers/resources/message#unpin-message) | `DELETE /channels/{channel_id}/messages/pins/{message_id}` |
| [`get_pins_legacy`](https://docs.discord.com/developers/resources/message#list-pins) | `GET /channels/{channel_id}/pins` (legacy) |
| [`pin_message_legacy`](https://docs.discord.com/developers/resources/message#create-pin) | `PUT /channels/{channel_id}/pins/{message_id}` (legacy) |
| [`unpin_message_legacy`](https://docs.discord.com/developers/resources/message#delete-pin) | `DELETE /channels/{channel_id}/pins/{message_id}` (legacy) |
| [`get_channel_message`](https://docs.discord.com/developers/resources/message#get-channel-message) | `GET /channels/{channel_id}/messages/{message_id}` |
| [`edit_message`](https://docs.discord.com/developers/resources/message#edit-message) | `PATCH /channels/{channel_id}/messages/{message_id}` |
| [`delete_message`](https://docs.discord.com/developers/resources/message#delete-message) | `DELETE /channels/{channel_id}/messages/{message_id}` |
| [`crosspost_message`](https://docs.discord.com/developers/resources/message#crosspost-message) | `POST /channels/{channel_id}/messages/{message_id}/crosspost` |
| [`delete_all_reactions`](https://docs.discord.com/developers/resources/message#delete-all-reactions) | `DELETE /channels/{channel_id}/messages/{message_id}/reactions` |
| [`get_reactions`](https://docs.discord.com/developers/resources/message#get-reactions) | `GET /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}` |
| [`delete_all_reactions_for_emoji`](https://docs.discord.com/developers/resources/message#delete-all-reactions-for-emoji) | `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}` |
| [`create_reaction`](https://docs.discord.com/developers/resources/message#create-reaction) | `PUT /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/@me` |
| [`delete_own_reaction`](https://docs.discord.com/developers/resources/message#delete-own-reaction) | `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/@me` |
| [`delete_user_reaction`](https://docs.discord.com/developers/resources/message#delete-user-reaction) | `DELETE /channels/{channel_id}/messages/{message_id}/reactions/{emoji_name}/{user_id}` |
| [`search_guild_messages`](https://docs.discord.com/developers/resources/message#search-guild-messages) | `GET /guilds/{guild_id}/messages/search` |

## Poll

| Function | Route |
|---|---|
| [`get_answer_voters`](https://docs.discord.com/developers/resources/poll#get-answer-voters) | `GET /channels/{channel_id}/polls/{message_id}/answers/{answer_id}` |
| [`end_poll`](https://docs.discord.com/developers/resources/poll#end-poll) | `POST /channels/{channel_id}/polls/{message_id}/expire` |

## Soundboard

| Function | Route |
|---|---|
| [`send_soundboard_sound`](https://docs.discord.com/developers/resources/soundboard#send-soundboard-sound) | `POST /channels/{channel_id}/send-soundboard-sound` |
| [`list_guild_soundboard_sounds`](https://docs.discord.com/developers/resources/soundboard#list-guild-soundboard-sounds) | `GET /guilds/{guild_id}/soundboard-sounds` |
| [`create_guild_soundboard_sound`](https://docs.discord.com/developers/resources/soundboard#create-guild-soundboard-sound) | `POST /guilds/{guild_id}/soundboard-sounds` |
| [`get_guild_soundboard_sound`](https://docs.discord.com/developers/resources/soundboard#get-guild-soundboard-sound) | `GET /guilds/{guild_id}/soundboard-sounds/{sound_id}` |
| [`modify_guild_soundboard_sound`](https://docs.discord.com/developers/resources/soundboard#modify-guild-soundboard-sound) | `PATCH /guilds/{guild_id}/soundboard-sounds/{sound_id}` |
| [`delete_guild_soundboard_sound`](https://docs.discord.com/developers/resources/soundboard#delete-guild-soundboard-sound) | `DELETE /guilds/{guild_id}/soundboard-sounds/{sound_id}` |
| [`list_default_soundboard_sounds`](https://docs.discord.com/developers/resources/soundboard#list-default-soundboard-sounds) | `GET /soundboard-default-sounds` |

## Webhook

| Function | Route |
|---|---|
| [`get_channel_webhooks`](https://docs.discord.com/developers/resources/webhook#get-channel-webhooks) | `GET /channels/{channel_id}/webhooks` |
| [`create_webhook`](https://docs.discord.com/developers/resources/webhook#create-webhook) | `POST /channels/{channel_id}/webhooks` |
| [`get_guild_webhooks`](https://docs.discord.com/developers/resources/webhook#get-guild-webhooks) | `GET /guilds/{guild_id}/webhooks` |
| [`get_webhook`](https://docs.discord.com/developers/resources/webhook#get-webhook) | `GET /webhooks/{webhook_id}` |
| [`modify_webhook`](https://docs.discord.com/developers/resources/webhook#modify-webhook) | `PATCH /webhooks/{webhook_id}` |
| [`delete_webhook`](https://docs.discord.com/developers/resources/webhook#delete-webhook) | `DELETE /webhooks/{webhook_id}` |
| [`get_webhook_with_token`](https://docs.discord.com/developers/resources/webhook#get-webhook-with-token) | `GET /webhooks/{webhook_id}/{webhook_token}` |
| [`execute_webhook`](https://docs.discord.com/developers/resources/webhook#execute-webhook) | `POST /webhooks/{webhook_id}/{webhook_token}` |
| [`modify_webhook_with_token`](https://docs.discord.com/developers/resources/webhook#modify-webhook-with-token) | `PATCH /webhooks/{webhook_id}/{webhook_token}` |
| [`delete_webhook_with_token`](https://docs.discord.com/developers/resources/webhook#delete-webhook-with-token) | `DELETE /webhooks/{webhook_id}/{webhook_token}` |
| [`execute_github_compatible_webhook`](https://docs.discord.com/developers/resources/webhook#execute-github-compatible-webhook) | `POST /webhooks/{webhook_id}/{webhook_token}/github` |
| [`get_webhook_message`](https://docs.discord.com/developers/resources/webhook#get-webhook-message) | `GET /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` |
| [`edit_webhook_message`](https://docs.discord.com/developers/resources/webhook#edit-webhook-message) | `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` |
| [`delete_webhook_message`](https://docs.discord.com/developers/resources/webhook#delete-webhook-message) | `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` |
| [`execute_slack_compatible_webhook`](https://docs.discord.com/developers/resources/webhook#execute-slack-compatible-webhook) | `POST /webhooks/{webhook_id}/{webhook_token}/slack` |

## Gateway

| Function | Route |
|---|---|
| [`get_gateway`](https://docs.discord.com/developers/events/gateway#get-gateway) | `GET /gateway` |
| [`get_gateway_bot`](https://docs.discord.com/developers/events/gateway#get-gateway-bot) | `GET /gateway/bot` |

## Guild Template

| Function | Route |
|---|---|
| [`get_guild_template`](https://docs.discord.com/developers/resources/guild-template#get-guild-template) | `GET /guilds/templates/{code}` |
| [`get_guild_templates`](https://docs.discord.com/developers/resources/guild-template#get-guild-templates) | `GET /guilds/{guild_id}/templates` |
| [`create_guild_template`](https://docs.discord.com/developers/resources/guild-template#create-guild-template) | `POST /guilds/{guild_id}/templates` |
| [`sync_guild_template`](https://docs.discord.com/developers/resources/guild-template#sync-guild-template) | `PUT /guilds/{guild_id}/templates/{code}` |
| [`modify_guild_template`](https://docs.discord.com/developers/resources/guild-template#modify-guild-template) | `PATCH /guilds/{guild_id}/templates/{code}` |
| [`delete_guild_template`](https://docs.discord.com/developers/resources/guild-template#delete-guild-template) | `DELETE /guilds/{guild_id}/templates/{code}` |

## Guild

| Function | Route |
|---|---|
| [`get_guild`](https://docs.discord.com/developers/resources/guild#get-guild) | `GET /guilds/{guild_id}` |
| [`modify_guild`](https://docs.discord.com/developers/resources/guild#modify-guild) | `PATCH /guilds/{guild_id}` |
| [`get_guild_bans`](https://docs.discord.com/developers/resources/guild#get-guild-bans) | `GET /guilds/{guild_id}/bans` |
| [`get_guild_ban`](https://docs.discord.com/developers/resources/guild#get-guild-ban) | `GET /guilds/{guild_id}/bans/{user_id}` |
| [`create_guild_ban`](https://docs.discord.com/developers/resources/guild#create-guild-ban) | `PUT /guilds/{guild_id}/bans/{user_id}` |
| [`remove_guild_ban`](https://docs.discord.com/developers/resources/guild#remove-guild-ban) | `DELETE /guilds/{guild_id}/bans/{user_id}` |
| [`bulk_guild_ban`](https://docs.discord.com/developers/resources/guild#bulk-guild-ban) | `POST /guilds/{guild_id}/bulk-ban` |
| [`get_guild_channels`](https://docs.discord.com/developers/resources/guild#get-guild-channels) | `GET /guilds/{guild_id}/channels` |
| [`create_guild_channel`](https://docs.discord.com/developers/resources/guild#create-guild-channel) | `POST /guilds/{guild_id}/channels` |
| [`modify_guild_channel_positions`](https://docs.discord.com/developers/resources/guild#modify-guild-channel-positions) | `PATCH /guilds/{guild_id}/channels` |
| [`modify_guild_incident_actions`](https://docs.discord.com/developers/resources/guild#modify-guild-incident-actions) | `PUT /guilds/{guild_id}/incident-actions` |
| [`get_guild_integrations`](https://docs.discord.com/developers/resources/guild#get-guild-integrations) | `GET /guilds/{guild_id}/integrations` |
| [`delete_guild_integration`](https://docs.discord.com/developers/resources/guild#delete-guild-integration) | `DELETE /guilds/{guild_id}/integrations/{integration_id}` |
| [`get_guild_invites`](https://docs.discord.com/developers/resources/guild#get-guild-invites) | `GET /guilds/{guild_id}/invites` |
| [`list_guild_members`](https://docs.discord.com/developers/resources/guild#list-guild-members) | `GET /guilds/{guild_id}/members` |
| [`modify_current_member`](https://docs.discord.com/developers/resources/guild#modify-current-member) | `PATCH /guilds/{guild_id}/members/@me` |
| [`search_guild_members`](https://docs.discord.com/developers/resources/guild#search-guild-members) | `GET /guilds/{guild_id}/members/search` |
| [`get_guild_member`](https://docs.discord.com/developers/resources/guild#get-guild-member) | `GET /guilds/{guild_id}/members/{user_id}` |
| [`add_guild_member`](https://docs.discord.com/developers/resources/guild#add-guild-member) | `PUT /guilds/{guild_id}/members/{user_id}` |
| [`modify_guild_member`](https://docs.discord.com/developers/resources/guild#modify-guild-member) | `PATCH /guilds/{guild_id}/members/{user_id}` |
| [`remove_guild_member`](https://docs.discord.com/developers/resources/guild#remove-guild-member) | `DELETE /guilds/{guild_id}/members/{user_id}` |
| [`add_guild_member_role`](https://docs.discord.com/developers/resources/guild#add-guild-member-role) | `PUT /guilds/{guild_id}/members/{user_id}/roles/{role_id}` |
| [`remove_guild_member_role`](https://docs.discord.com/developers/resources/guild#remove-guild-member-role) | `DELETE /guilds/{guild_id}/members/{user_id}/roles/{role_id}` |
| [`get_guild_onboarding`](https://docs.discord.com/developers/resources/guild#get-guild-onboarding) | `GET /guilds/{guild_id}/onboarding` |
| [`modify_guild_onboarding`](https://docs.discord.com/developers/resources/guild#modify-guild-onboarding) | `PUT /guilds/{guild_id}/onboarding` |
| [`get_guild_member_permissions`](https://docs.discord.com/developers/resources/guild#get-guild-member-permissions) | `GET /guilds/{guild_id}/permissions/member/{user_id}` |
| [`get_guild_role_permissions`](https://docs.discord.com/developers/resources/guild#get-guild-role-permissions) | `GET /guilds/{guild_id}/permissions/role/{role_id}` |
| [`get_guild_preview`](https://docs.discord.com/developers/resources/guild#get-guild-preview) | `GET /guilds/{guild_id}/preview` |
| [`get_guild_prune_count`](https://docs.discord.com/developers/resources/guild#get-guild-prune-count) | `GET /guilds/{guild_id}/prune` |
| [`begin_guild_prune`](https://docs.discord.com/developers/resources/guild#begin-guild-prune) | `POST /guilds/{guild_id}/prune` |
| [`get_guild_voice_regions`](https://docs.discord.com/developers/resources/guild#get-guild-voice-regions) | `GET /guilds/{guild_id}/regions` |
| [`get_guild_roles`](https://docs.discord.com/developers/resources/guild#get-guild-roles) | `GET /guilds/{guild_id}/roles` |
| [`create_guild_role`](https://docs.discord.com/developers/resources/guild#create-guild-role) | `POST /guilds/{guild_id}/roles` |
| [`modify_guild_role_positions`](https://docs.discord.com/developers/resources/guild#modify-guild-role-positions) | `PATCH /guilds/{guild_id}/roles` |
| [`get_guild_role_member_counts`](https://docs.discord.com/developers/resources/guild#get-guild-role-member-counts) | `GET /guilds/{guild_id}/roles/member-counts` |
| [`get_guild_role`](https://docs.discord.com/developers/resources/guild#get-guild-role) | `GET /guilds/{guild_id}/roles/{role_id}` |
| [`modify_guild_role`](https://docs.discord.com/developers/resources/guild#modify-guild-role) | `PATCH /guilds/{guild_id}/roles/{role_id}` |
| [`delete_guild_role`](https://docs.discord.com/developers/resources/guild#delete-guild-role) | `DELETE /guilds/{guild_id}/roles/{role_id}` |
| [`list_active_guild_threads`](https://docs.discord.com/developers/resources/guild#list-active-guild-threads) | `GET /guilds/{guild_id}/threads/active` |
| [`get_guild_vanity_url`](https://docs.discord.com/developers/resources/guild#get-guild-vanity-url) | `GET /guilds/{guild_id}/vanity-url` |
| [`get_guild_welcome_screen`](https://docs.discord.com/developers/resources/guild#get-guild-welcome-screen) | `GET /guilds/{guild_id}/welcome-screen` |
| [`modify_guild_welcome_screen`](https://docs.discord.com/developers/resources/guild#modify-guild-welcome-screen) | `PATCH /guilds/{guild_id}/welcome-screen` |
| [`get_guild_widget_settings`](https://docs.discord.com/developers/resources/guild#get-guild-widget-settings) | `GET /guilds/{guild_id}/widget` |
| [`modify_guild_widget`](https://docs.discord.com/developers/resources/guild#modify-guild-widget) | `PATCH /guilds/{guild_id}/widget` |
| [`get_guild_widget`](https://docs.discord.com/developers/resources/guild#get-guild-widget) | `GET /guilds/{guild_id}/widget.json` |
| [`get_guild_widget_image`](https://docs.discord.com/developers/resources/guild#get-guild-widget-image) | `GET /guilds/{guild_id}/widget.png` |

## Audit Log

| Function | Route |
|---|---|
| [`get_guild_audit_log`](https://docs.discord.com/developers/resources/audit-log#get-guild-audit-log) | `GET /guilds/{guild_id}/audit-logs` |

## Auto Moderation

| Function | Route |
|---|---|
| [`list_auto_moderation_rules`](https://docs.discord.com/developers/resources/auto-moderation#list-auto-moderation-rules-for-guild) | `GET /guilds/{guild_id}/auto-moderation/rules` |
| [`create_auto_moderation_rule`](https://docs.discord.com/developers/resources/auto-moderation#create-auto-moderation-rule) | `POST /guilds/{guild_id}/auto-moderation/rules` |
| [`get_auto_moderation_rule`](https://docs.discord.com/developers/resources/auto-moderation#get-auto-moderation-rule) | `GET /guilds/{guild_id}/auto-moderation/rules/{rule_id}` |
| [`modify_auto_moderation_rule`](https://docs.discord.com/developers/resources/auto-moderation#modify-auto-moderation-rule) | `PATCH /guilds/{guild_id}/auto-moderation/rules/{rule_id}` |
| [`delete_auto_moderation_rule`](https://docs.discord.com/developers/resources/auto-moderation#delete-auto-moderation-rule) | `DELETE /guilds/{guild_id}/auto-moderation/rules/{rule_id}` |

## Guild Scheduled Event

| Function | Route |
|---|---|
| [`list_guild_scheduled_events`](https://docs.discord.com/developers/resources/guild-scheduled-event#list-scheduled-events-for-guild) | `GET /guilds/{guild_id}/scheduled-events` |
| [`create_guild_scheduled_event`](https://docs.discord.com/developers/resources/guild-scheduled-event#create-guild-scheduled-event) | `POST /guilds/{guild_id}/scheduled-events` |
| [`get_guild_scheduled_event`](https://docs.discord.com/developers/resources/guild-scheduled-event#get-guild-scheduled-event) | `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` |
| [`modify_guild_scheduled_event`](https://docs.discord.com/developers/resources/guild-scheduled-event#modify-guild-scheduled-event) | `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` |
| [`delete_guild_scheduled_event`](https://docs.discord.com/developers/resources/guild-scheduled-event#delete-guild-scheduled-event) | `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}` |
| [`get_guild_scheduled_event_users`](https://docs.discord.com/developers/resources/guild-scheduled-event#get-guild-scheduled-event-users) | `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users` |

## Sticker

| Function | Route |
|---|---|
| [`list_guild_stickers`](https://docs.discord.com/developers/resources/sticker#list-guild-stickers) | `GET /guilds/{guild_id}/stickers` |
| [`create_guild_sticker`](https://docs.discord.com/developers/resources/sticker#create-guild-sticker) | `POST /guilds/{guild_id}/stickers` |
| [`get_guild_sticker`](https://docs.discord.com/developers/resources/sticker#get-guild-sticker) | `GET /guilds/{guild_id}/stickers/{sticker_id}` |
| [`modify_guild_sticker`](https://docs.discord.com/developers/resources/sticker#modify-guild-sticker) | `PATCH /guilds/{guild_id}/stickers/{sticker_id}` |
| [`delete_guild_sticker`](https://docs.discord.com/developers/resources/sticker#delete-guild-sticker) | `DELETE /guilds/{guild_id}/stickers/{sticker_id}` |
| [`list_sticker_packs`](https://docs.discord.com/developers/resources/sticker#list-sticker-packs) | `GET /sticker-packs` |
| [`get_sticker_pack`](https://docs.discord.com/developers/resources/sticker#get-sticker-pack) | `GET /sticker-packs/{pack_id}` |
| [`get_sticker`](https://docs.discord.com/developers/resources/sticker#get-sticker) | `GET /stickers/{sticker_id}` |

## Voice

| Function | Route |
|---|---|
| [`get_current_user_voice_state`](https://docs.discord.com/developers/resources/voice#get-current-user-voice-state) | `GET /guilds/{guild_id}/voice-states/@me` |
| [`modify_current_user_voice_state`](https://docs.discord.com/developers/resources/voice#modify-current-user-voice-state) | `PATCH /guilds/{guild_id}/voice-states/@me` |
| [`get_user_voice_state`](https://docs.discord.com/developers/resources/voice#get-user-voice-state) | `GET /guilds/{guild_id}/voice-states/{user_id}` |
| [`modify_user_voice_state`](https://docs.discord.com/developers/resources/voice#modify-user-voice-state) | `PATCH /guilds/{guild_id}/voice-states/{user_id}` |
| [`list_voice_regions`](https://docs.discord.com/developers/resources/voice#list-voice-regions) | `GET /voice/regions` |

## Interactions

| Function | Route |
|---|---|
| [`create_interaction_response`](https://docs.discord.com/developers/interactions/receiving-and-responding#create-interaction-response) | `POST /interactions/{interaction_id}/{interaction_token}/callback` |
| [`create_followup_message`](https://docs.discord.com/developers/interactions/receiving-and-responding#create-followup-message) | `POST /webhooks/{webhook_id}/{webhook_token}` |
| [`get_original_interaction_response`](https://docs.discord.com/developers/interactions/receiving-and-responding#get-original-interaction-response) | `GET /webhooks/{webhook_id}/{webhook_token}/messages/@original` |
| [`edit_original_interaction_response`](https://docs.discord.com/developers/interactions/receiving-and-responding#edit-original-interaction-response) | `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/@original` |
| [`delete_original_interaction_response`](https://docs.discord.com/developers/interactions/receiving-and-responding#delete-original-interaction-response) | `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/@original` |
| [`get_followup_message`](https://docs.discord.com/developers/interactions/receiving-and-responding#get-followup-message) | `GET /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` |
| [`edit_followup_message`](https://docs.discord.com/developers/interactions/receiving-and-responding#edit-followup-message) | `PATCH /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` |
| [`delete_followup_message`](https://docs.discord.com/developers/interactions/receiving-and-responding#delete-followup-message) | `DELETE /webhooks/{webhook_id}/{webhook_token}/messages/{message_id}` |

## Invite

| Function | Route |
|---|---|
| [`get_invite`](https://docs.discord.com/developers/resources/invite#get-invite) | `GET /invites/{code}` |
| [`delete_invite`](https://docs.discord.com/developers/resources/invite#delete-invite) | `DELETE /invites/{code}` |
| [`get_target_users`](https://docs.discord.com/developers/resources/invite#get-target-users) | `GET /invites/{code}/target-users` |
| [`update_target_users`](https://docs.discord.com/developers/resources/invite#update-target-users) | `PUT /invites/{code}/target-users` |
| [`bulk_add_target_users`](https://docs.discord.com/developers/resources/invite#bulk-add-target-users) | `POST /invites/{code}/target-users/bulk-add` |
| [`bulk_delete_target_users`](https://docs.discord.com/developers/resources/invite#bulk-delete-target-users) | `POST /invites/{code}/target-users/bulk-delete` |
| [`get_target_users_job_status`](https://docs.discord.com/developers/resources/invite#get-target-users-job-status) | `GET /invites/{code}/target-users/job-status` |
| [`add_target_user`](https://docs.discord.com/developers/resources/invite#add-target-user) | `PUT /invites/{code}/target-users/{user_id}` |
| [`remove_target_user`](https://docs.discord.com/developers/resources/invite#remove-target-user) | `DELETE /invites/{code}/target-users/{user_id}` |

## Lobby

| Function | Route |
|---|---|
| [`create_lobby`](https://docs.discord.com/developers/resources/lobby#create-lobby) | `POST /lobbies` |
| [`create_or_join_lobby`](https://docs.discord.com/developers/resources/lobby#create-or-join-lobby) | `PUT /lobbies` |
| [`get_lobby`](https://docs.discord.com/developers/resources/lobby#get-lobby) | `GET /lobbies/{lobby_id}` |
| [`modify_lobby`](https://docs.discord.com/developers/resources/lobby#modify-lobby) | `PATCH /lobbies/{lobby_id}` |
| [`delete_lobby`](https://docs.discord.com/developers/resources/lobby#delete-lobby) | `DELETE /lobbies/{lobby_id}` |
| [`link_channel_to_lobby`](https://docs.discord.com/developers/resources/lobby#link-channel-to-lobby) | `PATCH /lobbies/{lobby_id}/channel-linking` |
| [`unlink_channel_from_lobby`](https://docs.discord.com/developers/resources/lobby#unlink-channel-from-lobby) | `PATCH /lobbies/{lobby_id}/channel-linking` |
| [`leave_lobby`](https://docs.discord.com/developers/resources/lobby#leave-lobby) | `DELETE /lobbies/{lobby_id}/members/@me` |
| [`create_lobby_channel_invite_for_self`](https://docs.discord.com/developers/resources/lobby#create-lobby-channel-invite-for-self) | `POST /lobbies/{lobby_id}/members/@me/invites` |
| [`bulk_update_lobby_members`](https://docs.discord.com/developers/resources/lobby#bulk-update-lobby-members) | `POST /lobbies/{lobby_id}/members/bulk` |
| [`add_lobby_member`](https://docs.discord.com/developers/resources/lobby#add-a-member-to-a-lobby) | `PUT /lobbies/{lobby_id}/members/{user_id}` |
| [`remove_lobby_member`](https://docs.discord.com/developers/resources/lobby#remove-a-member-from-a-lobby) | `DELETE /lobbies/{lobby_id}/members/{user_id}` |
| [`create_lobby_channel_invite_for_user`](https://docs.discord.com/developers/resources/lobby#create-lobby-channel-invite-for-user) | `POST /lobbies/{lobby_id}/members/{user_id}/invites` |
| [`get_lobby_messages`](https://docs.discord.com/developers/resources/lobby#get-lobby-messages) | `GET /lobbies/{lobby_id}/messages` |
| [`send_lobby_message`](https://docs.discord.com/developers/resources/lobby#send-lobby-message) | `POST /lobbies/{lobby_id}/messages` |
| [`update_lobby_message_moderation_metadata`](https://docs.discord.com/developers/resources/lobby#update-lobby-message-moderation-metadata) | `PUT /lobbies/{lobby_id}/messages/{message_id}/moderation-metadata` |

## OAuth2

| Function | Route |
|---|---|
| [`get_current_authorization_information`](https://docs.discord.com/developers/topics/oauth2#get-current-authorization-information) | `GET /oauth2/@me` |
| [`get_current_bot_application_information`](https://docs.discord.com/developers/topics/oauth2#get-current-bot-application-information) | `GET /oauth2/applications/@me` |

## SKU

| Function | Route |
|---|---|
| [`list_skus`](https://docs.discord.com/developers/resources/sku#list-skus) | `GET /applications/{application_id}/skus` |

## Subscription

| Function | Route |
|---|---|
| [`list_sku_subscriptions`](https://docs.discord.com/developers/resources/subscription#list-sku-subscriptions) | `GET /skus/{sku_id}/subscriptions` |
| [`get_sku_subscription`](https://docs.discord.com/developers/resources/subscription#get-sku-subscription) | `GET /skus/{sku_id}/subscriptions/{subscription_id}` |

## Stage Instance

| Function | Route |
|---|---|
| [`create_stage_instance`](https://docs.discord.com/developers/resources/stage-instance#create-stage-instance) | `POST /stage-instances` |
| [`get_stage_instance`](https://docs.discord.com/developers/resources/stage-instance#get-stage-instance) | `GET /stage-instances/{channel_id}` |
| [`modify_stage_instance`](https://docs.discord.com/developers/resources/stage-instance#modify-stage-instance) | `PATCH /stage-instances/{channel_id}` |
| [`delete_stage_instance`](https://docs.discord.com/developers/resources/stage-instance#delete-stage-instance) | `DELETE /stage-instances/{channel_id}` |

## User

| Function | Route |
|---|---|
| [`get_current_user`](https://docs.discord.com/developers/resources/user#get-current-user) | `GET /users/@me` |
| [`modify_current_user`](https://docs.discord.com/developers/resources/user#modify-current-user) | `PATCH /users/@me` |
| [`get_current_user_application_role_connection`](https://docs.discord.com/developers/resources/user#get-current-user-application-role-connection) | `GET /users/@me/applications/{application_id}/role-connection` |
| [`update_current_user_application_role_connection`](https://docs.discord.com/developers/resources/user#update-current-user-application-role-connection) | `PUT /users/@me/applications/{application_id}/role-connection` |
| [`delete_current_user_application_role_connection`](https://docs.discord.com/developers/resources/user#delete-current-user-application-role-connection) | `DELETE /users/@me/applications/{application_id}/role-connection` |
| [`create_dm`](https://docs.discord.com/developers/resources/user#create-dm) | `POST /users/@me/channels` |
| [`create_group_dm`](https://docs.discord.com/developers/resources/user#create-group-dm) | `POST /users/@me/channels` |
| [`get_current_user_connections`](https://docs.discord.com/developers/resources/user#get-current-user-connections) | `GET /users/@me/connections` |
| [`get_current_user_guilds`](https://docs.discord.com/developers/resources/user#get-current-user-guilds) | `GET /users/@me/guilds` |
| [`leave_guild`](https://docs.discord.com/developers/resources/user#leave-guild) | `DELETE /users/@me/guilds/{guild_id}` |
| [`get_current_user_guild_member`](https://docs.discord.com/developers/resources/user#get-current-user-guild-member) | `GET /users/@me/guilds/{guild_id}/member` |
| [`get_user`](https://docs.discord.com/developers/resources/user#get-user) | `GET /users/{user_id}` |

## Only in Discord's specification

| Function | Route |
|---|---|
| `get_application` | `GET /applications/{application_id}` |
| `update_application` | `PATCH /applications/{application_id}` |
| `upload_application_attachment` | `POST /applications/{application_id}/attachment` |
| `thread_search` | `GET /channels/{channel_id}/threads/search` |
| `get_guild_new_member_welcome` | `GET /guilds/{guild_id}/new-member-welcome` |
| `get_guild_join_requests` | `GET /guilds/{guild_id}/requests` |
| `action_guild_join_request` | `PATCH /guilds/{guild_id}/requests/{request_id}` |
| `create_guild_scheduled_event_exception` | `POST /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions` |
| `update_guild_scheduled_event_exception` | `PATCH /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` |
| `delete_guild_scheduled_event_exception` | `DELETE /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/exceptions/{exception_id}` |
| `count_guild_scheduled_event_users` | `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/users/counts` |
| `list_guild_scheduled_event_exception_users` | `GET /guilds/{guild_id}/scheduled-events/{guild_scheduled_event_id}/{guild_scheduled_event_exception_id}/users` |
| `get_public_keys` | `GET /oauth2/keys` |
| `get_openid_connect_userinfo` | `GET /oauth2/userinfo` |
| `update_user_message_external_moderation_metadata` | `PUT /partner-sdk/dms/{user_id_1}/{user_id_2}/messages/{message_id}/moderation-metadata` |
| `partner_sdk_unmerge_provisional_account` | `POST /partner-sdk/provisional-accounts/unmerge` |
| `bot_partner_sdk_unmerge_provisional_account` | `POST /partner-sdk/provisional-accounts/unmerge/bot` |
| `partner_sdk_token` | `POST /partner-sdk/token` |
| `bot_partner_sdk_token` | `POST /partner-sdk/token/bot` |
| `get_current_user_application_entitlements` | `GET /users/@me/applications/{application_id}/entitlements` |
