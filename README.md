<div align="center">
  <br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" width="520" alt="discord.rt">
  </picture>
  <br />
  <p><b>A Discord library for <a href="https://github.com/anthropics/rattle">Rattle</a>, inspired by <a href="https://github.com/discordjs/discord.js">discord.js</a>.</b></p>
  <p>
    <img src="https://img.shields.io/badge/status-early%20development-F32C18" alt="Status: early development">
    <a href="LICENSE"><img src="https://img.shields.io/github/license/ry8h/discord%2Ert.svg" alt="License"></a>
    <a href="https://github.com/ry8h/discord.rt/commits/main"><img src="https://img.shields.io/github/last-commit/ry8h/discord%2Ert.svg" alt="Last commit"></a>
    <a href="https://github.com/ry8h/discord.rt/stargazers"><img src="https://img.shields.io/github/stars/ry8h/discord%2Ert.svg" alt="Stars"></a>
    <a href="https://github.com/sponsors/ry8h"><img src="https://img.shields.io/badge/Sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white" alt="Sponsor on GitHub"></a>
  </p>
</div>

> [!WARNING]
> The API is not stable and the source is still being validated with the Rattle compiler. `discord.rt` is not production-ready.

## Contents

[About](#about) · [Features](#features) · [Getting started](#getting-started) · [Example](#example) · [Roadmap](#roadmap) · [Contributing](#contributing) · [Community](#community) · [Support](#support-the-project)

## About

`discord.rt` aims to bring the concepts developers know from discord.js—clients, managers, structures, builders, REST, and Gateway—to Rattle. The long-term design keeps HTTP, WebSocket, and TLS concerns in the transport layer while building an ergonomic, typed Discord API on top.

This is an early-stage, community-driven project. The public API currently includes typed API values, payload builders, a REST v10 route catalog, and a blocking REST client with automatic rate-limit handling and retries over libcurl. The full Discord client and Gateway are not implemented yet.

## Features

| Type | What it does |
| --- | --- |
| `Snowflake` | Discord IDs with timestamp, worker, process, and increment fields |
| `Collection<Key, Value>` | Insertion-ordered map with transforms, set operations, reductions, sorting, and random selection |
| `Bitfield` | Shared operations for packed flags |
| `Intents` | Gateway intents, including privileged ones and default sets |
| `Permissions` | Permission flags with bitwise composition and administrator-aware checks |
| `Color` | RGB and hexadecimal colors, channel accessors, and standard constants |
| `ChannelType`, `MessageType` | Typed API values that preserve unknown numeric values for forward compatibility |
| `ComponentType` | Message and modal component codes, including newer components, with unknown-value preservation |
| `ButtonStyle`, `TextInputStyle` | Typed style codes for message buttons and modal text inputs |
| `Button`, `ButtonBuilder` | Validated message buttons with per-style field rules and Discord text limits |
| `StringSelectMenu`, `StringSelectMenuBuilder` | String menus with 1–25 validated options, selection bounds, and JSON serialization |
| `EntitySelectMenu`, `EntitySelectMenuBuilder` | User, role, mentionable, and channel selectors with type-safe defaults and channel filters |
| `ActionRow`, `ActionRowBuilder` | Message rows containing one to five buttons or one string/entity select menu; incompatible additions are rejected without mutation |
| `TextInput`, `TextInputBuilder` | Modal text fields with UTF-16 limits, typed styles, optional validation bounds, and JSON serialization |
| `Modal`, `ModalBuilder` | Modal callback data with one to five text inputs, title/custom ID validation, and action-row JSON serialization |
| `Embed`, `EmbedBuilder` | Rich embeds with typed colors, fields, author/footer metadata, and Discord text limits |
| `MessageCreate`, `MessageCreateBuilder` | Validated message content, embeds, buttons, and string/entity select rows; JSON encoding with correct escaping |
| `Routes` | 121 Discord REST API v10 route constructors aligned with `discord-api-types` 0.38.50; typed route alternatives and encoded dynamic segments |
| `RestClient`, `RestHeader`, `RestResponse`, `RestError` | Blocking libcurl REST client: bot-token auth, TLS verification, finite attempt timeout, bounded UTF-8 headers and bodies, case-insensitive header lookup, automatic bucket and global rate-limit waits, numeric `Retry-After` handling, bounded retries for 429 and 500/502/503/504, and `create_message` |

Text limits follow JavaScript's UTF-16 string length. Message payloads enforce the 2,000-unit content limit, 10-embed limit, 6,000-unit aggregate embed limit, and five-row limit; modal builders validate up to five text-input rows. `Collection` keeps a separate insertion-order index over its hash map so replacement, deletion, and ordered access match Map-like behavior; it also provides transforms, set operations, reductions, sorting, and random selection. Random selection uses system entropy and is marked unconfined in Rattle. The current serializers cover messages, embeds, components, and modal callback data. URLs and timestamps are not fully validated, and mentions, replies, attachments, polls, application commands, the Discord client, and Gateway remain unported. `RestClient` is a blocking libcurl client with per-client in-memory rate-limit state. It learns bucket hashes from `X-RateLimit-Bucket` responses, keeps major-parameter buckets separate, waits on `X-RateLimit-Remaining: 0` until the numeric `X-RateLimit-Reset-After`, honors global scope flags, and waits on numeric `Retry-After` or reset headers for 429 responses. It retries 429 and 500/502/503/504 responses up to the configured limit, using exponential backoff (default 500 ms base) for 5xx and delays capped at 60 seconds. Retries are not attempted for transport errors; exhausted or non-retryable statuses return the final raw response with headers and body. Rate-limit tracking has no cross-process coordination or request queue, numeric delays above the 60-second cap are shortened, HTTP-date `Retry-After` values are not parsed, and concurrent requests can still receive 429 responses that are then retried. Redirects, connection reuse, response deserialization, the Discord client, and Gateway are not implemented. The route catalog builds paths only; HTTP requests happen only when `RestClient` methods are called. Transport tests use local loopback mock servers rather than live Discord endpoints, and these checks do not replace end-to-end tests against Discord.

## Getting started

Requirements: **x86_64 Linux**, **Bazel 9.3.1**, **libcurl 7.85 or newer** development headers and library for the system C compiler (`-lcurl`), and a Rattle checkout whose module is available at `../rattle/rattle` relative to this repository. Windows is not a supported Rattle compilation target.

```sh
git clone https://github.com/ry8h/discord.rt
cd discord.rt
git clone https://github.com/anthropics/rattle ../rattle
bazel build //...
bazel test //:discord_test
```

The local dependency override is defined in `MODULE.bazel`. A full Bazel build, incremental theorem trial, and `bazel test //:discord_test` have passed in the current Codespace. There is no published package or stable installation workflow, and no live Discord REST or Gateway integration is tested. Treat the API as experimental and expect breaking changes.

## Example

A sketch of the current API in Rattle's Rust dialect:

```rust
use discord::{
    ActionRowBuilder, ButtonBuilder, ButtonStyle, Color, ComponentType, EmbedBuilder, Intents,
    MessageCreateBuilder, Permissions, Snowflake, TextInputStyle,
};

let intents = Intents::GUILDS | Intents::GUILD_MESSAGES | Intents::MESSAGE_CONTENT;
assert!(intents.intersects(Intents::PRIVILEGED));

let admin = Permissions::ADMINISTRATOR;
let button = ComponentType::Button;
assert_eq!(button.raw(), 2);
let button_style = ButtonStyle::Primary;
assert_eq!(button_style.raw(), 1);

let confirm = ButtonBuilder::new(ButtonStyle::Success)
    .label("Confirm")
    .custom_id("confirm")
    .build()
    .unwrap();
let mut row = ActionRowBuilder::new();
row.add_button(confirm).unwrap();
let row = row.build().unwrap();
assert_eq!(row.buttons().len(), 1);

let mut embed_builder = EmbedBuilder::new()
    .title("Release notes")
    .description("Version 1.0 is available.")
    .color(Color::BLURPLE)
    .footer("VYRRON");
embed_builder.add_field("Status", "Released", false).unwrap();
let embed = embed_builder.build().unwrap();
assert_eq!(embed.fields().len(), 1);

let mut message = MessageCreateBuilder::new().content("Release notes are ready.");
message.add_embed(embed).unwrap();
message.add_action_row(row).unwrap();
let message = message.build().unwrap();
println!("{}", message.to_json());

let modal_style = TextInputStyle::Paragraph;
assert_eq!(modal_style.raw(), 2);
assert!(admin.has(Permissions::BAN_MEMBERS));

let id = Snowflake::new(175928847299117063);
println!("created at {} ms", id.timestamp());
println!("{}", Color::BLURPLE); // #5865F2
```

## Roadmap

- [x] Core value types and bitfields in source
- [x] Channel and message wire types in source
- [x] Component type and style wire values in source
- [ ] Complete compiler verification and stabilize the core API
- [x] Button and action-row builders in source (compiler verification pending)
- [x] Embed model and builder in source (compiler verification pending)
- [x] Basic message-create payload and JSON serialization for content, embeds, and button rows
- [x] String and entity select-menu builders
- [x] Modal and text-input builders
- [ ] Remaining message fields and application command builders
- [x] Blocking REST transport (bot-token auth, TLS verification, timeout, bounded headers and body, message creation)
- [x] Automatic REST rate-limit tracking, retry waits, and bounded retries
- [ ] Remaining REST methods and typed JSON response models
- [ ] Gateway connection, heartbeat, shards, and resume
- [ ] Client, events, managers, and cache
- [ ] Voice support

Roadmap items are directional, not release promises. Feedback on priorities is welcome.

## Contributing

Feedback, bug reports, documentation, and code contributions are welcome. For larger changes or API changes, please [open an issue](https://github.com/ry8h/discord.rt/issues) first so the API direction can be discussed. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

- [Browse the source](https://github.com/ry8h/discord.rt/tree/main/src)
- [Read the Discord API documentation](https://discord.com/developers/docs/intro)
- [Explore Rattle](https://github.com/anthropics/rattle)

## Community

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). Use the [bug report](.github/ISSUE_TEMPLATE/bug_report.yml) and [feature request](.github/ISSUE_TEMPLATE/feature_request.yml) forms. Report vulnerabilities privately according to [SECURITY.md](SECURITY.md), and never include a real bot token in an issue or pull request.


## Support the project

If you like the idea, please **star the repository**, share it with Rattle or Discord developers, or open an issue with a use case. If you would like to help fund development, [sponsor the maintainer on GitHub](https://github.com/sponsors/ry8h).

## License

[MIT](LICENSE)
