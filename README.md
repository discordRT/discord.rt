<div align="center">
  <br />
  <p>
    <a href="https://github.com/discordRT/discord.rt"><img src="assets/banner-rt.png" width="546" alt="discord.rt" /></a>
  </p>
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

discord.rt is a [Rattle][rattle] library for the [Discord API][discord-api]. A single crate, [`discord`][source], runs the whole stack from the TLS socket to the slash command. It covers every REST operation, the Gateway and Voice, and ships through [releases][github-releases].

> **Official repository:** [discordRT/discord.rt](https://github.com/discordRT/discord.rt) is the only official home of discord.rt, maintained by the `discordRT` organization. Other organizations, repositories, forks or packages using the discord.rt name are unofficial and not affiliated with this project.

## Modules

- `client` ([source][client-source]) - The entry point: connects, receives typed events and sends messages
- `rest` ([source][rest-source]) - REST client with rate limiting, retries, file uploads and binary responses
- `rest_generated` ([source][rest-generated-source]) - All 250 REST operations, generated from Discord's OpenAPI specification
- `gateway_runtime` ([source][gateway-runtime-source]) - Gateway connection with heartbeats, resume and automatic sharding
- `gateway_events` ([source][gateway-events-source]) - The 79 gateway events as typed values
- `cache` ([source][cache-source]) - Optional cache for guilds, channels, roles, members and messages
- `app_commands` ([source][app-commands-source]) - Slash command definitions and interaction option parsing
- `components_v2` ([source][components-source]) - Builders for message components and modals
- `voice_runtime` ([source][voice-runtime-source]) - Voice connection: gateway v8, UDP and packet encryption
- `dave` ([source][dave-source]) - DAVE protocol and MLS for end-to-end encrypted voice
- `tls` ([source][tls-source]) - TLS 1.3, HTTP and WebSocket, written in Rattle
- `codegen` ([source][codegen-source]) - The generator that produces the REST layer from the specification

## Kickstart

discord.rt builds on x86-64 Linux with AVX2. You need `gcc`, `curl` and [Bazelisk][bazelisk] installed as `bazel`. On Windows or macOS, work inside a Linux environment such as WSL2 or [GitHub Codespaces][codespaces].

Get Rattle with its prebuilt compiler, and clone discord.rt next to it:

```sh
git clone --depth 1 https://github.com/anthropics/rattle.git
mkdir -p rattle/rattle/build
curl -fsSL -o rattle-compiler.tar.gz https://github.com/discordRT/discord.rt/releases/download/rattle-compiler-0.1.0/rattle-compiler.tar.gz
echo "0d1ad47ebce24fcaeec300d4c5682cafdac55e09aa35e29ea3e259f042005df5  rattle-compiler.tar.gz" | sha256sum -c -
tar -xzf rattle-compiler.tar.gz -C rattle/rattle/build
mv rattle/rattle/build/rattle-bin rattle/rattle/build/rattle
chmod +x rattle/rattle/build/rattle
git clone https://github.com/discordRT/discord.rt.git
```

Enable the Message Content intent for your bot in the [Developer Portal][developer-portal], then run the ping bot with its token:

```sh
cd discord.rt
DISCORD_TOKEN=your-token bazel run //examples/ping
```

Send `!ping` in a channel the bot can read and it answers `pong`. The [examples][examples] also cover slash commands and voice.

## Links

- [Kickstart](#kickstart)
- [Examples][examples] ([source][examples-source])
- [Coverage][coverage]
- [discord.rt Discord server][discord]
- [Discord API documentation][discord-api]
- [Rattle][rattle]
- [GitHub][github]
- [Releases][github-releases]

## Contributing

Please read through our [contribution guidelines][contributing] and the [Code of Conduct][code-of-conduct] before starting a pull request. Bug reports, documentation and tests are as welcome as code. For a new feature or an API change, open an [issue][issues] first, and always check whether one already exists.

## Help

If something in the library is unclear or is not working for you, join our [Discord server][discord] or open an [issue][issues]. Report security problems through the [security policy][security], and never share a real bot token.

[rattle]: https://github.com/anthropics/rattle
[discord-api]: https://docs.discord.com/developers
[developer-portal]: https://discord.com/developers/applications
[bazelisk]: https://bazel.build/install/bazelisk
[codespaces]: https://github.com/features/codespaces
[github]: https://github.com/discordRT/discord.rt
[github-releases]: https://github.com/discordRT/discord.rt/releases
[issues]: https://github.com/discordRT/discord.rt/issues
[discord]: https://discord.gg/dnyfmZaqFa
[source]: src
[examples]: docs/EXAMPLES.md
[examples-source]: examples
[coverage]: COVERAGE.md
[contributing]: CONTRIBUTING.md
[code-of-conduct]: CODE_OF_CONDUCT.md
[security]: SECURITY.md
[client-source]: src/all/client.rt
[rest-source]: src/all/rest.rt
[rest-generated-source]: src/all/rest_generated.rt
[gateway-runtime-source]: src/all/gateway_runtime.rt
[gateway-events-source]: src/all/gateway_events.rt
[cache-source]: src/all/cache.rt
[app-commands-source]: src/all/app_commands.rt
[components-source]: src/all/components_v2.rt
[voice-runtime-source]: src/all/voice_runtime.rt
[dave-source]: src/all/dave.rt
[tls-source]: src/all/tls.rt
[codegen-source]: codegen