# From 0.4 to 0.5

0.5 has a new API: one `Bot`, one function for each route with the name Discord gives it, and one type for each object with all its fields. This page gives the new name of each thing. The [guide](GUIDE.md) shows how they work together.

## The bot

```rust
let bot = Bot::new(token, Intents::DEFAULT | Intents::MESSAGE_CONTENT)?;
for event in bot.events() {
    match event? {
        Event::MessageCreate(message) if message.content == "!ping" => {
            bot.reply(&message, "pong")?;
        }
        _ => {}
    }
}
```

| 0.4 | 0.5 |
|---|---|
| `Client::new(token, intents)` and `client.auto_runtime()` | `Bot::new(token, intents)` |
| `loop { let events = runtime.poll(); }` | `for event in bot.events()` |
| `RuntimeEvent::Event(shard, TypedDispatch::MessageCreate(message))` | `Event::MessageCreate(message)` |
| `RuntimeEvent::Raw(shard, dispatch)` | `Event::Unknown(event)` |
| `RuntimeEvent::Reconnecting(shard, resumable, delay_ms)` | `Event::Reconnecting(change)` |
| `RuntimeEvent::Closed(shard, code)` and `gateway_close_reason(code)` | The loop gives an error that prints the reason |
| `client.rest()` | `bot` itself |
| `DiscordRest::new(token)` | `Rest::new(token)` |
| `runtime.update_voice_state(...)` | `bot.join(guild_id, channel_id)` |
| `runtime.send_raw(...)` | `bot.update_presence(...)`, `bot.request_guild_members(...)`, `bot.request_soundboard_sounds(...)` |
| `GatewayRuntime::new(...)`, `runtime.set_transport_compression(...)` | `bot.with_options(BotOptions::new())` |
| `Intents::NON_PRIVILEGED` | `Intents::DEFAULT` |

The connection has its own thread, so a command that takes a minute no longer delays the heartbeats.

## Reading objects

Fields are read directly and have the names of Discord's documentation. `type` is `kind`.

| 0.4 | 0.5 |
|---|---|
| `message.content()` | `message.content` |
| `message.author().bot()` | `message.author.bot` |
| `channel.kind() == 2` | `channel.kind == ChannelType::GuildVoice` |
| `guild.owner_id()` | `guild.owner_id` |

A field that may be missing is an `Option`. The large ones are boxed, and `as_deref()` borrows them: `message.member.as_deref()`.

## Values

The constants that ended in `Values` are enums, with the names of Discord's documentation:

| 0.4 | 0.5 |
|---|---|
| `ButtonStyleTypesValues::DANGER` | `ButtonStyle::Danger` |
| `AuditLogActionTypesValues::MEMBER_KICK` | `AuditLogEvent::MemberKick` |
| `ChannelType::DirectMessage`, `ChannelType::GroupDirectMessage` | `ChannelType::Dm`, `ChannelType::GroupDm` |
| `Intents::GUILD_EMOJIS_AND_STICKERS` | `Intents::GUILD_EXPRESSIONS` |
| `Intents::GUILD_AUTO_MODERATION_CONFIGURATION` | `Intents::AUTO_MODERATION_CONFIGURATION` |
| `Intents::GUILD_AUTO_MODERATION_EXECUTION` | `Intents::AUTO_MODERATION_EXECUTION` |

Most of them only lose the ending: `StickerTypesValues` is `StickerType`. These have another name:

| 0.4 | 0.5 |
|---|---|
| `ActionTypesValues` | `WebhookEventType` |
| `ActivityActionTypesValues` | `MessageActivityType` |
| `ApplicationCommandHandlerValues` | `EntryPointCommandHandler` |
| `ApplicationIdentityProviderAuthTypeValues` | `ExternalAuthType` |
| `AuditLogActionTypesValues` | `AuditLogEvent` |
| `AuthorTypeValues` | `SearchAuthorType` |
| `AutomodActionTypeValues` | `AutoModerationActionType` |
| `AutomodEventTypeValues` | `AutoModerationEventType` |
| `AutomodKeywordPresetTypeValues` | `KeywordPreset` |
| `AutomodTriggerTypeValues` | `AutoModerationTriggerType` |
| `ChannelPermissionOverwritesValues` | `OverwriteType` |
| `ConnectedAccountProvidersValues` | `ConnectionService` |
| `ConnectedAccountVisibilityValues` | `ConnectionVisibility` |
| `EmbeddedActivityLocationKindValues` | `ActivityLocationKind` |
| `EntitlementTenantFulfillmentStatusResponseValues` | `EntitlementFulfillmentStatus` |
| `GuildExplicitContentFilterTypesValues` | `ExplicitContentFilter` |
| `GuildJoinRequestApplicationStatusValues` | `GuildJoinRequestStatus` |
| `GuildMemberVerificationFormFieldTypeValues` | `GuildJoinRequestFieldType` |
| `GuildMFALevelValues` | `MfaLevel` |
| `GuildNSFWContentLevelValues` | `GuildNsfwLevel` |
| `GuildOnboardingModeValues` | `OnboardingMode` |
| `HasOptionValues` | `SearchHasType` |
| `MessageComponentSeparatorSpacingSizeValues` | `SeparatorSpacing` |
| `MessageComponentTypesValues` | `ComponentType` |
| `MessageShareCustomUserThemeBaseThemeValues` | `BaseTheme` |
| `MetadataItemTypesValues` | `ApplicationRoleConnectionMetadataType` |
| `PremiumGuildTiersValues` | `PremiumTier` |
| `SearchableEmbedTypeValues` | `SearchEmbedType` |
| `SnowflakeSelectDefaultValueTypesValues` | `SelectDefaultValueType` |
| `SortingModeValues` | `SearchSortMode` |
| `SortingOrderValues` | `SortOrder` |
| `SubscriptionResponseStatusTypeValues` | `SubscriptionStatus` |
| `TeamMembershipStatesValues` | `MembershipState` |
| `ThreadSearchTagSettingValues` | `ThreadTagSetting` |
| `ThreadSortingModeValues` | `ThreadSortMode` |
| `ThreadSortOrderValues` | `ForumSortOrder` |
| `ThumbnailComponentSizesValues` | `ThumbnailSize` |
| `UserNotificationSettingsValues` | `DefaultMessageNotificationLevel` |
| `WidgetImageStylesValues` | `GuildWidgetStyle` |

And these values:

| 0.4 | 0.5 |
|---|---|
| `ApplicationCommandTypeValues::CHAT` | `ApplicationCommandType::ChatInput` |
| `AuditLogActionTypesValues::AUTO_MODERATION_USER_COMM_DISABLED` | `AuditLogEvent::AutoModerationUserCommunicationDisabled` |
| `AutomodActionTypeValues::FLAG_TO_CHANNEL` | `AutoModerationActionType::SendAlertMessage` |
| `AutomodActionTypeValues::USER_COMMUNICATION_DISABLED` | `AutoModerationActionType::Timeout` |
| `AutomodActionTypeValues::QUARANTINE_USER` | `AutoModerationActionType::BlockMemberInteraction` |
| `AutomodEventTypeValues::GUILD_MEMBER_JOIN_OR_UPDATE` | `AutoModerationEventType::MemberUpdate` |
| `AutomodTriggerTypeValues::ML_SPAM` | `AutoModerationTriggerType::Spam` |
| `AutomodTriggerTypeValues::DEFAULT_KEYWORD_LIST` | `AutoModerationTriggerType::KeywordPreset` |
| `AutomodTriggerTypeValues::USER_PROFILE` | `AutoModerationTriggerType::MemberProfile` |
| `ForumLayoutValues::DEFAULT`, `LIST`, `GRID` | `ForumLayout::NotSet`, `ListView`, `GalleryView` |
| `GuildOnboardingModeValues::ONBOARDING_DEFAULT`, `ONBOARDING_ADVANCED` | `OnboardingMode::Default`, `Advanced` |
| `MetadataItemTypesValues::INTEGER_LESS_THAN_EQUAL` and its pairs | `ApplicationRoleConnectionMetadataType::IntegerLessThanOrEqual` |
| `PremiumTypesValues::TIER_1`, `TIER_2`, `TIER_0` | `PremiumType::NitroClassic`, `Nitro`, `NitroBasic` |
| `SearchableEmbedTypeValues::GIFV` | `SearchEmbedType::Gif` |
| `WebhookTypesValues::GUILD_INCOMING`, `APPLICATION_INCOMING` | `WebhookType::Incoming`, `Application` |

Amounts of time are numbers, in the unit of Discord's documentation: `AfkTimeoutsValues`, `ThreadAutoArchiveDurationValues` and `IntegrationExpireGracePeriodTypesValues` are gone. So is `AvailableLocalesEnumValues`: a locale is a text, such as `"es-ES"`.

## Writing messages

| 0.4 | 0.5 |
|---|---|
| `MessageCreate::builder().content("pong").build()` | `"pong"`, or `CreateMessage::from("pong")` |
| `client.send_message(channel_id, &message)` | `bot.create_message(channel_id, message)` |
| `client.reply(&message, &answer)` | `bot.reply(&message, answer)` |
| `create_message_with_files(...)`, `MultipartFile` | `CreateMessage::from("Look").file("cat.png", bytes)` |
| `Embed::builder()` … `.build()` | `Embed::new()` |
| `Button::builder()` … `.build()` | `Button::new(ButtonStyle::Primary)` |
| `StringSelectMenu`, `StringSelectOption` | `StringSelect`, `SelectOption` |
| `EntitySelectMenu` | `UserSelect`, `RoleSelect`, `MentionableSelect`, `ChannelSelect` |
| `ComponentsV2` | `CreateMessage::new().component(container)` |
| `ChoiceOption` | `CheckboxGroupOption`, `RadioGroupOption` |
| `Modal::builder()` … `.build()` | `Modal::new("custom_id", "Title")` |
| `PollCreate` | `PollCreateRequest` |
| `WebhookExecuteBody`, `WebhookExecuteQuery` | `ExecuteWebhook` |

The builders take any value and Discord checks it. When it refuses one, the error names the field.

## Commands and interactions

| 0.4 | 0.5 |
|---|---|
| `AppCommand::new("ping", "Answers pong")` | `CreateApplicationCommand::new("ping").description("Answers pong")` |
| `string_option("text", "What to say", true)` | `ApplicationCommandOption::new(ApplicationCommandOptionType::String, "text", "What to say").required(true)` |
| `client.sync_global_commands(id, &commands)` | `bot.bulk_overwrite_global_application_commands(id, commands)` |
| `client.sync_guild_commands(id, guild_id, &commands)` | `bot.bulk_overwrite_guild_application_commands(id, guild_id, commands)` |
| `option_string(&data, "text")` | `interaction.string("text")` |
| `option_snowflake(&data, "user")` | `interaction.user("user")`, or `interaction.id("user")` |
| `focused_option_name(&data)` | `interaction.focused()` |
| `InteractionCallbackData`, `interaction_callback(...)` | `bot.respond(&interaction, "pong")`, or an `InteractionResponse` |
| `edit_original_interaction_response(...)` | `bot.edit_response(&interaction, "Done")` |
| `create_followup_message(...)` | `bot.follow_up(&interaction, "One more thing")` |
| `verify_and_parse(...)` gives a `JsonValue` | It gives an `Interaction`, and takes the body as bytes |
| `InteractionHttpError` | `SignedRequestError` |

## Text, colors, ids and permissions

| 0.4 | 0.5 |
|---|---|
| `unix_timestamp(seconds, TIMESTAMP_STYLE_RELATIVE)` | `Timestamp::from_unix(seconds).styled(TimestampStyle::RelativeTime)` |
| `custom_emoji("party", id, false)` | `PartialEmoji::new("party").id(id)`, printed |
| `truncate_utf16(text, 2000)` | `truncate(text, 2000)`, which ends in `…` when it cuts |
| `Color::from_hex(0x5865F2)`, `Color::from_rgb(88, 101, 242)` | `Color::new(0x5865F2)`, `Color::rgb(88, 101, 242)` |
| `color.into_inner()`, `color.r()` | `color.get()`, `color.red()` |
| `permissions.has(...)` | `permissions.allows(...)` |
| `PermissionOverwrite` | `Overwrite` |
| `compute_base_permissions(...)` | `guild.permissions_of(user_id, &member)` |
| `channel_permissions(...)` | `guild.permissions_in(&channel, user_id, &member)` |

## Cache

| 0.4 | 0.5 |
|---|---|
| `cache.apply_dispatch(&dispatch)` | `cache.update(&event)` |
| `cache.guild(guild_id)`, `cache.channel(channel_id)`, `cache.member(guild_id, user_id)` | `cache.guild(guild_id)`, with its `channels`, `roles`, `members` and `threads` |
| `Cache::with_message_limit(200)` | `Cache::new().with_messages(200)`, for each channel |

`Cache::new()` keeps no messages.

## Voice

| 0.4 | 0.5 |
|---|---|
| `VoiceJoin`, `VoiceRuntime` | `bot.join(guild_id, channel_id)` gives a `Call` |
| `AudioClock`, `voice.set_speaking(...)`, `voice.send_opus_frame(...)` | `call.send(packet)`, which plays each packet in its time |
| `voice.recv_audio(...)` | `CallEvent::Audio(audio)` in `call.events()` |
| `voice.privacy_code()` | `call.privacy_code()` |
| `voice.disconnect()` | `call.leave()` |

## Errors and options

| 0.4 | 0.5 |
|---|---|
| `ApiFailure`, `RuntimeError`, `VoiceRuntimeError` | `Error` |
| `RestError`, `HttpError` | `HttpError`, inside `Error::Http` |
| `ApiFailure::Discord(error)` | `Error::Discord(error)`, or `error.code()` |
| `RestClient::with_timeout(...)`, `RestClient::with_retry_policy(...)` | `rest.with_options(RestOptions::new().timeout(Duration::from_secs(10)).retries(1))` |
| `RestClient::post_json(route, body)` and its helpers | `bot.request("POST", route, Some(body))` |

## Other services

| 0.4 | 0.5 |
|---|---|
| `HttpClient::perform("GET", url, headers, body, ...)` | `http.send(HttpRequest::get(url))` |
| `HttpClient::perform_at(addresses, ...)` | `http.send(HttpRequest::get(url).public_only())` |
| `HttpHeader::new(name, value)` | `request.header(name, value)` |
| `response.status()`, `response.body()`, `response.headers()` | `response.status`, `response.body`, `response.headers` |

## REST functions

Each route has one function. The `api_*` functions, their `_typed` versions and the helpers that ended in `_limit`, `_query` or `_typed` became that one, which takes one request with everything optional in it:

```rust
bot.get_channel_messages(channel_id, GetChannelMessages::new().limit(50))?;
```

Look for it by its route in [REST functions](REST.md). These helpers changed their name:

| 0.4 | 0.5 |
|---|---|
| `add_group_dm_recipient` | `group_dm_add_recipient` |
| `add_invite_target_user` | `add_target_user` |
| `bulk_add_invite_target_users` | `bulk_add_target_users` |
| `bulk_ban_users`, `bulk_ban` | `bulk_guild_ban` |
| `bulk_overwrite_global_commands` | `bulk_overwrite_global_application_commands` |
| `bulk_overwrite_guild_commands` | `bulk_overwrite_guild_application_commands` |
| `bulk_remove_invite_target_users` | `bulk_delete_target_users` |
| `create_global_command` | `create_global_application_command` |
| `create_guild_command` | `create_guild_application_command` |
| `create_linked_lobby_guild_invite_for_self` | `create_lobby_channel_invite_for_self` |
| `create_linked_lobby_guild_invite_for_user` | `create_lobby_channel_invite_for_user` |
| `create_lobby_message` | `send_lobby_message` |
| `create_own_reaction` | `create_reaction` |
| `create_thread` | `start_thread` |
| `delete_application_user_role_connection` | `delete_current_user_application_role_connection` |
| `delete_global_command` | `delete_global_application_command` |
| `delete_guild_command` | `delete_guild_application_command` |
| `delete_lobby_member` | `remove_lobby_member` |
| `edit_global_command` | `edit_global_application_command` |
| `edit_lobby` | `modify_lobby` |
| `edit_lobby_channel_link` | `link_channel_to_lobby`, `unlink_channel_from_lobby` |
| `exchange_oauth2_token` | `OAuth2::exchange_code` |
| `execute_webhook_github` | `execute_github_compatible_webhook` |
| `execute_webhook_slack` | `execute_slack_compatible_webhook` |
| `expire_poll` | `end_poll` |
| `get_audit_log`, `list_audit_log_entries` | `get_guild_audit_log` |
| `get_current_oauth2_application` | `get_current_bot_application_information` |
| `get_current_oauth2_authorization` | `get_current_authorization_information` |
| `get_global_command` | `get_global_application_command` |
| `get_guild_command` | `get_guild_application_command` |
| `get_guild_widget_png` | `get_guild_widget_image` |
| `get_invite_target_users` | `get_target_users` |
| `get_invite_target_users_job_status` | `get_target_users_job_status` |
| `get_message` | `get_channel_message` |
| `get_poll_answer_voters` | `get_answer_voters` |
| `list_active_threads` | `list_active_guild_threads` |
| `list_application_role_connection_metadata` | `get_application_role_connection_metadata_records` |
| `list_channel_invites` | `get_channel_invites` |
| `list_channel_message_pins`, `list_pinned_messages` | `get_channel_pins` |
| `list_channel_messages` | `get_channel_messages` |
| `list_channel_webhooks` | `get_channel_webhooks` |
| `list_current_user_connections` | `get_current_user_connections` |
| `list_current_user_guilds` | `get_current_user_guilds` |
| `list_global_commands` | `get_global_application_commands` |
| `list_guild_application_command_permissions` | `get_guild_application_command_permissions` |
| `list_guild_bans` | `get_guild_bans` |
| `list_guild_channels` | `get_guild_channels` |
| `list_guild_commands` | `get_guild_application_commands` |
| `list_guild_integrations` | `get_guild_integrations` |
| `list_guild_invites` | `get_guild_invites` |
| `list_guild_roles` | `get_guild_roles` |
| `list_guild_scheduled_event_users` | `get_guild_scheduled_event_users` |
| `list_guild_templates` | `get_guild_templates` |
| `list_guild_voice_regions` | `get_guild_voice_regions` |
| `list_guild_webhooks` | `get_guild_webhooks` |
| `list_nitro_sticker_packs` | `list_sticker_packs` |
| `modify_current_member_nickname` | `modify_current_member` |
| `modify_guild_widget_settings` | `modify_guild_widget` |
| `modify_invite_target_users` | `update_target_users` |
| `pin_channel_message` | `pin_message` |
| `remove_group_dm_recipient` | `group_dm_remove_recipient` |
| `remove_invite_target_user` | `remove_target_user` |
| `revoke_oauth2_token` | `OAuth2::revoke_token` |
| `trigger_typing` | `trigger_typing_indicator` |
| `unpin_channel_message` | `unpin_message` |
| `update_application_role_connection_metadata` | `update_application_role_connection_metadata_records` |
| `update_lobby_message_external_moderation_metadata` | `update_lobby_message_moderation_metadata` |
| `update_voice_channel_status` | `set_voice_channel_status` |
| `update_webhook` | `modify_webhook` |

Discord's documentation no longer has these routes, so they have no function: `create_guild`, `delete_guild`, `create_guild_from_template`, `modify_guild_mfa`, `list_stage_instances`, `get_oauth2_authorization`, `get_current_guild_member`, and the two of member verification. `bot.request` still calls any route.

## Modules

Everything comes from `use discord::...`. The TLS, WebSocket, cryptography, MLS and DAVE modules are private now.
