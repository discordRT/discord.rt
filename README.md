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

[About](#about) · [Features](#features) · [Getting started](#getting-started) · [Example](#example) · [Roadmap](#roadmap) · [Contributing](#contributing) · [Support](#support-the-project)

## About

`discord.rt` aims to bring the concepts developers know from discord.js—clients, managers, structures, builders, REST, and Gateway—to Rattle. The long-term design keeps HTTP, WebSocket, and TLS concerns in the transport layer while building an ergonomic, typed Discord API on top.

This is an early-stage, community-driven project. The current work focuses on typed API values and payload builders. The client, REST layer, and Gateway are not implemented yet.

## Features

| Type | What it does |
| --- | --- |
| `Snowflake` | Discord IDs with timestamp, worker, process, and increment fields |
| `Bitfield` | Shared operations for packed flags |
| `Intents` | Gateway intents, including privileged ones and default sets |
| `Permissions` | Permission flags with bitwise composition and administrator-aware checks |
| `Color` | RGB and hexadecimal colors, channel accessors, and standard constants |
| `ChannelType`, `MessageType` | Typed API values that preserve unknown numeric values for forward compatibility |
| `ComponentType` | Message and modal component codes, including newer components, with unknown-value preservation |
| `ButtonStyle`, `TextInputStyle` | Typed style codes for message buttons and modal text inputs |
| `Button`, `ButtonBuilder` | Validated message buttons with per-style field rules and Discord text limits |
| `ActionRow`, `ActionRowBuilder` | Rows containing one to five buttons; a rejected sixth button leaves the row unchanged |

These types and builders are present in source. The incremental compiler trial passes, but **a complete build has not yet been confirmed** and the unit tests have not yet been executed. Button builders validate style-specific fields and enforce 80-character labels, 1–100-character custom IDs, and 1–512-character URLs (Unicode scalar values). They do not serialize payloads or validate URL syntax.

## Getting started

Requirements: **x86_64 Linux**, **Bazel 9.3.1**, and a Rattle checkout whose module is available at `../rattle/rattle` relative to this repository. Windows is not a supported Rattle compilation target.

```sh
git clone https://github.com/ry8h/discord.rt
cd discord.rt
git clone https://github.com/anthropics/rattle ../rattle
bazel build //...
```

The local dependency override is defined in `MODULE.bazel`. The build and tests are not yet confirmed to pass, and there is no published package or stable installation workflow. Treat the API as experimental and expect breaking changes.

## Example

A sketch of the current value types (Rust dialect; not yet compiler-verified):

```rust
use discord::{
    ActionRowBuilder, ButtonBuilder, ButtonStyle, Color, ComponentType, Intents, Permissions,
    Snowflake, TextInputStyle,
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
- [ ] Embed, select-menu, modal, and command builders
- [ ] REST client, rate limits, and retries
- [ ] Gateway connection, heartbeat, shards, and resume
- [ ] Client, events, managers, and cache
- [ ] Voice support

Roadmap items are directional, not release promises. Feedback on priorities is welcome.

## Contributing

Feedback, bug reports, documentation, and code contributions are welcome. For larger changes, please [open an issue](https://github.com/ry8h/discord.rt/issues) first so the API direction can be discussed.

- [Browse the source](https://github.com/ry8h/discord.rt/tree/main/src)
- [Read the Discord API documentation](https://discord.com/developers/docs/intro)
- [Explore Rattle](https://github.com/anthropics/rattle)

## Support the project

If you like the idea, please **star the repository**, share it with Rattle or Discord developers, or open an issue with a use case. If you would like to help fund development, [sponsor the maintainer on GitHub](https://github.com/sponsors/ry8h).

## License

[MIT](LICENSE)
