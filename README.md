<div align="center">
  <br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" width="520" alt="discord.rt">
  </picture>
  <br />
  <br />
  <p>
    <a href="https://github.com/discordRT/discord.rt/actions/workflows/rattle-build.yml"><img src="https://img.shields.io/github/actions/workflow/status/discordRT/discord.rt/rattle-build.yml?branch=main&label=build" alt="Build status"></a>
    <a href="https://github.com/discordRT/discord.rt/releases"><img src="https://img.shields.io/github/v/release/discordRT/discord.rt?include_prereleases&sort=semver&label=release" alt="Latest release"></a>
    <a href="https://github.com/discordRT/discord.rt/releases"><img src="https://img.shields.io/github/downloads/discordRT/discord.rt/total?label=downloads" alt="Downloads"></a>
    <a href="https://github.com/discordRT/discord.rt/commits/main"><img src="https://img.shields.io/github/last-commit/discordRT/discord.rt" alt="Last commit"></a>
    <a href="https://github.com/discordRT/discord.rt/graphs/contributors"><img src="https://img.shields.io/github/contributors/discordRT/discord.rt" alt="Contributors"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/discordRT/discord.rt" alt="License"></a>
    <a href="https://github.com/sponsors/ry8h"><img src="https://img.shields.io/badge/sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white" alt="GitHub Sponsors"></a>
  </p>
</div>

## About

Direct Rattle implementation of the official Discord API (REST v10, Gateway v10, Voice v8), specified exclusively by the Discord API docs.
Pre-1.0 and under active development; the public API may change.

## Modules

- **REST v10** (`src/all/rest.rt`, `src/all/rest_api.rt`, `src/all/rest_resources.rt`, `src/all/rest_resources_more.rt`, `src/all/routes.rt`, `ffi/rest_curl.c`) — blocking libcurl HTTP client with rate limits, retries, a v10 route catalog, generic request dispatch, and typed endpoints/resources (users, channels, messages, guilds, members, roles, webhooks, voice, gateway, invites, emojis, stickers, audit log, commands/interactions, templates, scheduled events, auto-mod, stage instances, OAuth2, applications/entitlements/SKUs, soundboard).
- **Gateway v10** (`src/all/gateway.rt`, `src/all/gateway_ws.rt`, `src/all/gateway_session.rt`, `ffi/gateway_ws.c`) — protocol, state machine, payload builders, session driver, and libcurl WebSocket transport.
- **Voice v8** (`src/all/voice_gateway.rt`, `src/all/model.rt`, REST voice endpoints) — Voice Gateway v8 protocol state/payloads (identify/resume/heartbeat/select protocol/speaking/session description/close codes) and voice REST models/endpoints. UDP/media transport and DAVE E2EE are pending.
- **Payloads & Builders** (`embed.rt`, `message_create.rt`, `action_row.rt`, `button.rt`, `string_select.rt`, `entity_select.rt`, `modal.rt`, `text_input.rt`, etc.) — validated builders and JSON serialization.
- **Core Types** (`snowflake.rt`, `bitfield.rt`, `intents.rt`, `permissions.rt`, `color.rt`, `collection.rt`, `channel_type.rt`, `message_type.rt`, `component_type.rt`, `json.rt`, etc.).

## Getting Started

Requirements: x86_64 Linux, Bazel 9.3.1, libcurl >= 7.85, and a local Rattle checkout at `../rattle/rattle` (see `MODULE.bazel`).

```sh
git clone https://github.com/discordRT/discord.rt
cd discord.rt
git clone https://github.com/anthropics/rattle ../rattle
bazel build //...
bazel test //:discord_test
```

## Links

- [Discord Server](https://discord.gg/dnyfmZaqFa)
- [Discord API Docs](https://docs.discord.com/developers)
- [GitHub](https://github.com/discordRT/discord.rt)
- [Releases](https://github.com/discordRT/discord.rt/releases)

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request.
For larger changes or API changes, please [open an issue](https://github.com/discordRT/discord.rt/issues) first.

## Help

Use [GitHub Issues](https://github.com/discordRT/discord.rt/issues) for bugs and feature requests. For security reports, see [SECURITY.md](SECURITY.md).
Never include a real bot token in issues, logs, or pull requests.
