# Changelog

All notable changes to discord.rt are recorded here. Versions follow [Semantic Versioning](https://semver.org).

## [Unreleased]

### Added

- Audio queues: `AudioTrack`, `AudioQueue`, `Call::play_track` and `Call::play_queue` feed Opus packets through the existing timed voice sender.

## [0.5.1] - 2027-01-01

### Added

- Cache lookups for channels, threads, members and roles: `Cache::channel/channels/thread/threads/member/members/role/roles`.
- Moderation actions on `Guild`, `GuildMember` and `Role`, including edit, kick, ban, role add/remove, timeout and role delete.

- Object action helpers: `Message::reply/edit/delete/react/pin/unpin/crosspost` and `Channel::send/edit/delete`.
- Automatic pagination with `all_channel_messages`, `all_channel_messages_page` and `all_guild_members`.
- Typed event collectors: `watch_messages`, `watch_reactions`, `watch_components` and `watch_modals`.
- The legacy pin routes `GET/PUT/DELETE /channels/{channel_id}/pins`, alongside the current `/messages/pins` routes.

## [0.5.0] - 2026-12-31

A new API. A bot is a `Bot` and a loop over its events. Each route of Discord has one function, with the name of its documentation, and each object has all its fields.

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

Bots written for 0.4 need changes. [From 0.4 to 0.5](https://github.com/discordRT/discord.rt/blob/main/docs/MIGRATION.md) gives the new name of each thing, and the [guide](https://github.com/discordRT/discord.rt/blob/main/docs/GUIDE.md) has the code for each task.

### Added

- `Bot` joins the Gateway, REST and voice. Its copies share the connection and the limits, so a program can work in several threads.
- `bot.watch` and `bot.wait_for` pick what you are waiting for from the events, inside the loop of the bot.
- Objects with every field Discord documents. A message brings its attachments, embeds, components and the member who wrote it. A value this version has yet to learn is kept as `Unknown`.
- `.file(name, bytes)` in every request that takes files: messages, answers to interactions, webhooks, forum posts, stickers and application attachments.
- `.set(name, value)` in every request that has a body, for the fields Discord adds before the library does.
- `bot.respond`, `bot.edit_response` and `bot.follow_up` answer interactions. Options and form fields are read by their name, such as `interaction.string("text")`.
- `bot.with_reason("Spam")` writes the reason in the audit log for any function that takes one.
- `bot.join` enters a voice channel and gives a `Call`. It plays Opus packets in their time, says who is speaking and follows the bot when someone moves it. `call.listen_to` asks Discord only for the audio of the people you choose.
- The address of the images of users, members, servers, roles, emojis, stickers and applications, in every format, and `bot.download`.
- `HttpClient` calls other services, with JSON, redirects and limits of time and size. `public_only` refuses an address that leads inside your own network, such as one written in the chat.
- `HttpClient::perform_at` and `HttpRequest::connect_to_addresses` send to addresses the caller already checked, while the Host header and TLS check keep the original name. An idle connection is reused only when it reaches one of those addresses.
- `SSL_CERT_DIR` names one or more folders of trusted authorities, separated by `:`. The default Linux certificate folders are read as well as the default bundle.
- `verify_and_parse_event` checks and reads the events Discord sends over HTTP, such as someone adding the application or buying something.
- `OAuth2` and `AuthorizationUrl` log people in with Discord, with PKCE.
- `Rest::without_token` for programs that only use a webhook, and `Rest::bearer` for the token of a person.
- `Timestamp`, mentions and dates in text, and emojis in one form everywhere: `"🔥"`, `"<:name:id>"` or an `Emoji`.
- Permissions of a member in a channel, with the roles and the rules applied: `guild.permissions_in(...)`.
- The functions of application identity profiles, and `InteractionResponse::sku_purchase_eligibility`, which says whether someone can buy an item.
- A [guide](https://github.com/discordRT/discord.rt/blob/main/docs/GUIDE.md) that every build compiles, the [list of REST functions](https://github.com/discordRT/discord.rt/blob/main/docs/REST.md) with links to Discord's documentation, and the `form` and `moderation` examples.

### Changed

- The connection has its own thread. A command that takes a minute no longer leaves the bot without heartbeats.
- Everything the bot sends through the Gateway follows Discord's limit of 120 messages a minute, with room kept for the heartbeats.
- A field that Discord leaves out reads as empty, so one missing value no longer loses the whole answer.
- Discord checks lengths and amounts. When it refuses one, the error names the field.
- `Cache` learns from the events with `cache.update(&event)`, and keeps messages when you ask.
- Lists of values, such as `ButtonStyle` or `AuditLogEvent`, are enums with the names of Discord's documentation.
- The code follows the topics of Discord's documentation, one module for each, with its objects, its functions and their tests. The official cases of MLS are part of the test suite.
- The cryptography is new, takes the same time whatever the key and is faster. Checking the signature of an interaction takes 0.3 ms, where it took 180.
- TLS 1.3 answers a HelloRetryRequest, echoes its cookie and agrees on P-384, besides X25519 and P-256. It also answers a server that asks for a certificate.
- The HelloRetryRequest, P-384 and certificate-folder work follows the pull requests from Blip Host.
- `HttpError` tells apart a machine without root certificates, a certificate that fails its check and a server that stays on TLS 1.2.

### Removed

- `Client`, `GatewayRuntime`, `DiscordRest`, `RestClient`, the `api_*` functions and the builders that ended in `.build()`.
- The TLS, WebSocket, cryptography, MLS and DAVE modules are private.
- The functions of routes that Discord no longer documents. `bot.request` calls any route.

### Fixed

- Voice connects to the port Discord gives. It always used 443.
- Voice heartbeats send `seq_ack` as -1 until a numbered message arrives, as Discord asks. They used to send null.
- A certificate is accepted when any of its paths leads to an authority you trust. One certificate too many, or one the library cannot read, used to break the chain.
- An address such as `https://1.1.1.1` works. The certificate can name a server by its number.
- Ed25519 refuses a point written in a form that RFC 8032 rules out.
- Slack- and GitHub-compatible webhooks can answer with plain text. The client accepts that answer instead of trying to decode it as JSON when the route has no JSON body.

### Security

- A secure connection ends only with an encrypted goodbye. Versions up to 0.4.5 also believed one in the clear, so someone in the middle could cut an answer that does not say its length and make it look whole.

## [0.4.5] - 2026-12-30

For programs that open an address someone else wrote, such as a bot that downloads an image from a link in the chat.

Every function keeps its signature.

### Added

- `HttpClient::perform_at` sends a request to the addresses you give it. The name stays in the `Host` header and in the check of the certificate. A program that looks up a name and refuses the private addresses can now connect to the same address it checked. Until now the name was looked up again to connect, and its owner could answer with another address the second time.
- `tls::connect_at` does the same for a TLS connection, and `TlsConnection::peer_addr` tells which address it reached.

## [0.4.4] - 2026-12-30

Every bot that joins voice calls should move to this version. A damaged group message in an encrypted call could stop the whole program.

Every function keeps its signature.

### Security

- A ratchet tree that names a leaf outside itself is refused with `MlsError::TreeInvalid`. Checking the tree used to overflow on such a number, and an overflow stops a Rattle program.

### Added

- The readers of JSON, compressed streams, WebSocket answers, voice packets, DAVE frames, MLS messages, keys and signatures run in the test suite against thousands of damaged inputs.

## [0.4.3] - 2026-12-30

Every program that opens an address chosen by someone else should move to this version. A server could stop the whole program with one answer or one certificate.

Every function keeps its signature.

### Security

- A chunked answer that announces a chunk larger than memory is refused with `HttpError::ResponseTooLarge`. The sum used to overflow, and an overflow stops a Rattle program.
- A certificate signed with RSA-PSS and a giant salt is refused. It used to overflow in the same way, before the certificate was trusted.
- The time limit of a request covers the whole of it. A server that sent a byte or an empty record from time to time could hold the connection without end.
- Certificates follow more of RFC 5280. An unknown critical extension, a repeated extension, an authority that is not for servers, a name outside the names an authority may sign, a key that may not sign, a SHA-1 signature and an RSA key outside 2048 to 8192 bits are all refused.
- A server name has to be in the alternative names of the certificate. The common name no longer counts.

### Added

- `SSL_CERT_FILE` chooses the file of trusted authorities.
- The bundles of RHEL and openSUSE are found.

### Changed

- The trusted authorities stay in memory for an hour. Each connection used to read and decode the whole file.

### Fixed

- The client keeps up to 4 idle connections for each server, and 32 in all. It used to keep 4 in all, so a program that talked to several servers opened a new connection for almost every request.
- A domain made only of digits and the letters a to f, such as `1a.de`, sends its name to the server.

## [0.4.2] - 2026-12-29

This version comes out of the first run with a real bot on Discord. The gateway connects, receives events with and without compression, and resumes after a cut. REST creates channels, roles and commands and reads the audit log. The run and 1,066 sample answers built from Discord's specification found the decoding faults listed below.

### Added

- `RestClient` and `DiscordRest` can be cloned and shared between threads. Every copy follows the same limits.
- `with_reason` sends the reason Discord writes in the audit log: `client.rest().with_reason("spam")` gives a client that adds it to every call.
- `Snowflake::parse` reads an id from its text.

### Changed

- The first heartbeat of a connection leaves at a random moment of the interval, as Discord asks. Bots that restart together no longer answer together.

### Fixed

- Ids that Discord writes as text are read as text: `VoiceRegionResponse::id`, `VoiceStateResponse::session_id`, `MessageActivityResponse::party_id`, `ConnectedAccountResponse::id`, `WidgetMember::id` and those of activity instances now give `&str`. They used to be read as numbers, so voice regions and voice states always failed, and one invitation to listen on Spotify made a whole list of messages fail. `api_applications_get_activity_instance` takes the instance id as text for the same reason.
- A user whose flags go past 32 bits is read. `flags` and `public_flags` give the lower 32.
- Integrations, connections and sticker packs without a name or a description are read, and give an empty text. So are the stickers that come without `format_type`, which gives 0.
- Threads that share a client stay inside a limit that has just renewed. They used to send everything at once and run into 429 answers.

## [0.4.1] - 2026-12-29

Every bot should move to this version. Since 0.2.0, a shard drops its connection when Discord sends it a message larger than 4 KB, and the description of almost any server is larger than that. The bot connects again, identifies again and drops again. Discord allows 1000 identifies a day and resets the token of a bot that spends them.

Every function keeps its signature.

### Added

- A bot stops identifying when it has 10 identifies left, and waits until Discord renews them. `RuntimeEvent::Reconnecting` gives the wait.
- `GatewaySocket::close` ends the session with Discord. A socket that is dropped keeps the session open for a resume.
- `RestClient::post_form` sends a form without the bot's token, as Discord's OAuth2 token routes ask.
- `DiscordApiError::retry_after_ms` says how long to wait after a rate limit. The printed error says it too.

### Changed

- A connection that does not last waits longer each time before it comes back, up to a minute. A connection of a minute or more starts the count again.
- A rate limit that asks for more than a minute comes back as a 429 with the time left, and the route stays closed until then. The client used to wait one minute and ask again too early, and Discord counts those requests against the bot.
- `RestError` prints as words.

### Fixed

- A shard receives messages of any size Discord sends. The limit of 4 KB belongs to the messages a bot sends.
- A shard that reconnects resumes its session and receives the events it missed. It used to close the old connection with code 1000, which ends the session, so it had to identify again and lost those events. Voice reconnects the same way.
- A shard that cannot reach the address Discord gave it to resume tries the main one. It used to try the same address without end.
- The first request after a long silence works. It used to go out on a connection Discord had already closed.
- An empty answer is a success, and gives `JsonValue::Null`. `api_create_interaction_response`, `api_execute_webhook`, `api_trigger_typing_indicator`, `api_create_channel_invite`, `api_add_guild_member`, `api_update_guild_member`, `api_add_group_dm_user` and `api_get_guild_new_member_welcome` used to do their work and then return an error. Versions ending in `_typed` that return a model still expect one: use the ones above when Discord sends no content.
- A limit learned on one message holds for the whole channel. Each message used to count on its own, so editing or deleting many of them ran into 429 answers.
- Answers to interactions no longer wait for the global limit. Discord leaves them out of it.
- The generated reaction operations, such as `api_add_my_message_reaction`, take an emoji as it is written.
- `get_original_interaction_response`, `edit_original_interaction_response` and `delete_original_interaction_response` use the route Discord documents. Their first argument is the application id.
- `modify_guild_incident_actions` sends `PUT`, and `exchange_oauth2_token` and `revoke_oauth2_token` send a form.
- Audit log reasons can be written in any language.
- An answer without a length is read until the connection closes.

## [0.4.0] - 2026-12-29

Every bot on 0.3 should move to this version:

- A quiet bot on 0.3 sends its heartbeats about three times later than Discord asks, and Discord closes the connections that fall behind.
- Since March 2026 Discord only accepts end-to-end encrypted calls. This is the first version that speaks that protocol. It has passed a simulated call, and its first call with a Discord client comes next.

If your bot has its own loop, call `poll()` and delete the counter and the sleep:

```rust
loop {
    let events = runtime.poll();
}
```

### Added

- P-256 key agreement and ECDSA signing with deterministic nonces (RFC 6979), checked against the RFC 6979 and RFC 5903 vectors.
- HPKE base mode (RFC 9180) over P-256 and X25519 with HKDF-SHA256 and AES-128-GCM, checked against the RFC 9180 vectors.
- MLS cipher suite 2 (`MLS_128_DHKEMP256_AES128GCM_SHA256_P256`) in `mls_crypto`: labelled signing, labelled encryption and the key schedule, checked against the official interoperability vectors for suites 1 and 2.
- MLS ratchet tree in `mls_tree`: tree hashes, parent hashes, resolutions, validation, and adding, updating and removing members, checked against the official tree vectors.
- Key packages and leaf nodes can be built, signed and verified.
- MLS update paths in `mls_tree`: creating, sealing, merging and opening them, checked against the official TreeKEM vectors.
- MLS public messages can be signed, tagged and verified, and transcript hashes and confirmation tags are computed, checked against the official vectors.
- MLS groups in `mls_group`: creating a group, joining from a Welcome, external senders, proposals, pre-shared keys, and creating and processing commits, checked against the official passive client vectors.
- End-to-end encrypted voice (DAVE): `VoiceRuntime` negotiates key packages, proposals, commits, Welcomes and transitions over the voice gateway and encrypts every Opus frame. `VoiceEvent::Encryption` and `is_encrypted` report the state, and `privacy_code` returns the 30 digits to compare in the call.
- `VoiceRuntime::user_for_ssrc` maps an audio stream to the user who is speaking.
- `GatewaySocket::send_binary` and `recv_raw` for binary WebSocket messages.
- `VoiceEvent::EncryptionFailed` carries the reason when an encryption step from the call is refused.
- `close_code` on `GatewaySocket` and `WebSocketConnection` returns the code the server closed with.
- `VoiceRuntime::can_send` says whether a frame would leave now. It stays false while a call agrees on its keys, so music starts from its first note.
- `ApiFailure`, `RuntimeError`, `ModelError` and `DiscordApiError` can be printed, and `gateway_close_reason` puts a close code into words. The examples print the reason when they cannot go on.

### Changed

- `VoiceJoin::new`, `VoiceRuntime::new` and `VoiceRuntime::with_url` take the voice channel id after the guild id. It identifies the encrypted group.
- MLS lengths in a reserved form, or longer than they need to be, are refused as RFC 9420 asks. Checked against the official deserialization vectors.
- `GatewayRuntime::poll` and `VoiceRuntime::poll` take no argument. They follow the clock of the machine, so a loop needs no counter and no sleep. `poll_at` takes the time, for simulations and tests.
- `AudioClock::start` and `AudioClock::frames_due` follow the clock of the machine too. `start_at` and `frames_due_at` take the time.
- `VoiceJoin` takes the typed voice events, ignores the ones of other members and guilds, and follows the bot when someone moves it. `take_runtime` replaces `runtime`: it gives one `VoiceRuntime` per voice server, which connects on its first `poll`. `move_to` is no longer needed.

### Removed

- The `mls` and `voice_e2ee` modules and the first version of `dave`. The `mls_*` modules and the new `dave` take their place.
- `VoiceDaveMessage::apply_to`, and the SHA-256, HKDF and X25519 helpers in `voice_crypto`. `crypto_hash` and `crypto_curve` have the same functions.
- The `voice_connection` module. `VoiceRuntime` does that work.

### Fixed

- Voice packets with RTP header extensions, contributing sources or padding are decoded correctly.
- A shard whose connection goes silent reconnects. It used to postpone its own reconnect on every poll and stay offline.
- A shard stops with `RuntimeEvent::Closed` when Discord closes the connection for a reason that reconnecting cannot solve, such as an invalid token (4004) or intents that are not allowed (4014). It used to reconnect without end.
- Close codes 1000, 4007 and 4009 start a new session.
- A TLS record or WebSocket frame that arrives in pieces across a receive timeout is kept. It used to be lost, and the connection with it.
- A gateway that accepts the connection and never says Hello is given up on after 30 seconds, and after 15 for voice.
- `VoiceEvent::Closed` reports that the bot was disconnected from the voice channel, and close code 4015 resumes the call. A voice Hello that takes longer than one poll no longer restarts the connection, and IP discovery is repeated until it is answered.
- Heartbeats leave on time and audio plays at its speed. The loop in the examples and in the bot template counted 50 ms for a turn that took about 150, so a quiet bot sent its heartbeats three times later than Discord asks.
- A poll delivers every event that has arrived, up to 64 per shard. It used to deliver one per shard, so bursts piled up.
- Shards with nothing to read share the wait of a poll. Each one used to add 100 ms.
- A shard that is still reading its backlog no longer takes the connection for dead.
- An error answer that is not a Discord error object, such as a 502 page, is an `ApiFailure::Status` with its HTTP code and body. It used to be reported as invalid JSON.
- A rate limit answer that carries no `code` is a Discord error. It used to be reported as a missing field.

## [0.3.1] - 2026-12-29

### Fixed

- A `POST` or `PATCH` request answered with 500, 502, 503 or 504 is no longer sent again, so a message cannot be created twice. `GET`, `PUT` and `DELETE` are still retried, and every method is still retried after a rate limit.

### Removed

- The unused `rules_cc` dependency.

## [0.3.0] - 2026-12-29

### Added

- TLS 1.3, HTTP/1.1 and WebSocket clients written in Rattle. REST and the Gateway now run on them.
- `Client` runs its shards itself, delivers typed events and syncs application commands.
- Voice runtime: voice gateway, UDP media transport and an audio clock for frame pacing.
- Runnable `ping`, `slash` and `voice` example bots.
- Gateway payload compression and `zlib-stream` transport compression, with a DEFLATE inflater written in Rattle.
- A global request throttle shared by every shard, applied before Discord answers with a 429.
- Binary REST responses. `get_guild_widget_png` returns the image bytes.
- MLS wire format from RFC 9420, checked against the official interoperability vectors.
- The `@discord_rt` target, so a project can depend on the library from a Git tag.
- `OrderedMap`, message markdown helpers and application command modules.

### Changed

- The README is organized as About, Modules, Links, Contributing and Help. Setup moved to the [Kickstart](https://github.com/discordRT/discord.rt/blob/main/docs/KICKSTART.md).

### Removed

- The C transport. The library no longer links libcurl or any other C library.

## [0.2.0] - 2026-12-28

### Added

- An OpenAPI generator written in Rattle that produces the REST layer, models, enums and typed request builders from Discord's specification. All 250 REST operations have a function.
- Typed Gateway dispatch for every event, sharding, an identify limiter and reconnect backoff.
- A bounded cache fed by Gateway events.
- Client, command framework, collectors and permission calculation.
- Components V2 builders and multipart file uploads.
- Voice gateway, RTP framing, packet encryption for the official modes, and UDP transport with IP discovery.
- DAVE protocol surface and an MLS group runtime with HPKE, the ratchet tree and the key schedule.
- Cryptography and X.509 written in Rattle: Base64, big integers, ASN.1 DER, ECDSA P-256 and P-384, RSA PKCS#1 v1.5 and RSA-PSS, certificate chain verification, SHA-1, SHA-384, HMAC and ChaCha20-Poly1305.
- `examples/quickstart`, a minimal REST client.

### Changed

- CI pins the Discord API specification and fails when the generated files differ from the committed ones.
- Repository links, the REST User-Agent and the security policy point to `discordRT/discord.rt`.

### Fixed

- Snowflake ids in allowed mentions are serialized as strings.
- Fragmented WebSocket control frames are handled.

## [0.1.0] - 2026-12-22

### Added

- Snowflake, bitfield, intents, permissions and color primitives.
- Channel, message and component types.
- Builders for buttons, action rows, select menus, modals and text inputs.
- Message payloads and embeds as JSON.
- A catalog of Discord REST routes.
- A REST transport with rate-limit handling and retries.

[Unreleased]: https://github.com/discordRT/discord.rt/compare/v0.5.1...HEAD
[0.5.1]: https://github.com/discordRT/discord.rt/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/discordRT/discord.rt/compare/v0.4.5...v0.5.0
[0.4.5]: https://github.com/discordRT/discord.rt/compare/v0.4.4...v0.4.5
[0.4.4]: https://github.com/discordRT/discord.rt/compare/v0.4.3...v0.4.4
[0.4.3]: https://github.com/discordRT/discord.rt/compare/v0.4.2...v0.4.3
[0.4.2]: https://github.com/discordRT/discord.rt/compare/v0.4.1...v0.4.2
[0.4.1]: https://github.com/discordRT/discord.rt/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/discordRT/discord.rt/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/discordRT/discord.rt/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/discordRT/discord.rt/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/discordRT/discord.rt/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/discordRT/discord.rt/releases/tag/v0.1.0