<div align="center">
  <br />
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo-dark.svg">
    <img src="assets/logo-light.svg" width="520" alt="discord.rt">
  </picture>
  <br />
  <br />
  <p>
    <a href="https://discord.gg/dnyfmZaqFa"><img src="https://img.shields.io/discord/1233782230858465371?color=5865F2&logo=discord&logoColor=white&label=discord" alt="Discord server"></a>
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

**discord.rt** is a native **Rattle** library built directly on the official Discord API (`REST v10`, `Gateway v10`, `Voice v8`).
Pre-1.0, active development.

## Modules

- **REST v10** — `libcurl` HTTP client, rate limits, retries, route catalog, and typed endpoints.
- **Gateway v10** — protocol state machine, payload builders, session driver, and WebSocket transport.
- **Voice v8** — Voice Gateway protocol and REST voice endpoints *(UDP/media and DAVE pending)*.
- **Builders** — validated embeds, messages, components, and modals with JSON serialization.
- **Core** — snowflakes, bitfields, intents, permissions, colors, and collections.

## Links

- [Discord Server](https://discord.gg/dnyfmZaqFa)
- [Discord API Docs](https://docs.discord.com/developers)
- [GitHub](https://github.com/discordRT/discord.rt)
- [Releases](https://github.com/discordRT/discord.rt/releases)

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request.
For API changes, please [open an issue](https://github.com/discordRT/discord.rt/issues) first.

## Help

Use [GitHub Issues](https://github.com/discordRT/discord.rt/issues) or join our [Discord Server](https://discord.gg/dnyfmZaqFa).
For security reports, see [SECURITY.md](SECURITY.md). Never share a real bot token.
