<div align="center">
  <br />
  <img src="assets/banner-rt.png" width="546" alt="discord.rt banner">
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

discord.rt is a [Rattle](https://github.com/anthropics/rattle) library for the [Discord API](https://docs.discord.com/developers). A single crate, [`discord`](https://github.com/discordRT/discord.rt/tree/main/src), runs the whole stack from the TLS socket to the slash command. It covers every REST operation, the Gateway and Voice, and ships through [releases](https://github.com/discordRT/discord.rt/releases).

> **Official repository:** [discordRT/discord.rt](https://github.com/discordRT/discord.rt) is the only official home of discord.rt, maintained by the `discordRT` organization. Other organizations, repositories, forks or packages using the discord.rt name are unofficial and not affiliated with this project.

## Modules

Everything ships in one crate, `discord`. These are its parts:

- [`client`](src/all/client.rt) - The entry point: connects, receives typed events and sends messages
- [`rest`](src/all/rest.rt) - REST client with rate limiting, retries, file uploads and binary responses
- [`rest_generated`](src/all/rest_generated.rt) - All 250 REST operations, generated from Discord's OpenAPI specification
- [`gateway_runtime`](src/all/gateway_runtime.rt) - Gateway connection with heartbeats, resume and automatic sharding
- [`gateway_events`](src/all/gateway_events.rt) - The 79 gateway events as typed values
- [`cache`](src/all/cache.rt) - Optional cache for guilds, channels, roles, members and messages
- [`app_commands`](src/all/app_commands.rt) - Slash command definitions and interaction option parsing
- [`components_v2`](src/all/components_v2.rt) - Builders for message components and modals
- [`voice_runtime`](src/all/voice_runtime.rt) - Voice connection: gateway v8, UDP and packet encryption
- [`dave`](src/all/dave.rt) - DAVE protocol and MLS for end-to-end encrypted voice
- [`tls`](src/all/tls.rt) - TLS 1.3, HTTP and WebSocket, written in Rattle
- [`codegen`](codegen) - The generator that produces the REST layer from the specification

## Links

- [Discord Server](https://discord.gg/dnyfmZaqFa)
- [Discord API Docs](https://docs.discord.com/developers)
- [GitHub](https://github.com/discordRT/discord.rt)
- [Releases](https://github.com/discordRT/discord.rt/releases)

## Quickstart

Requirements: x86-64 Linux with AVX2, `bazel` (Bazelisk 9.3.1), `gcc`, `curl`, `libcurl`, `libsodium`, and a Rattle checkout at `../rattle/rattle` with the prebuilt compiler at `../rattle/rattle/build/rattle` (the exact setup is in [`.github/workflows/rattle-build.yml`](.github/workflows/rattle-build.yml)).

```sh
git clone https://github.com/discordRT/discord.rt.git
cd discord.rt
bazel build //...
bazel test //:discord_test //codegen:codegen_test --test_output=errors
```

Regenerate the typed OpenAPI layer and verify that it matches the committed files:

```sh
git clone https://github.com/discord/discord-api-spec.git ../discord-api-spec
git -C ../discord-api-spec checkout 860a27080be053cf05dc1a7f810eec5e0631ef43
bazel run //codegen:generate -- "$PWD/../discord-api-spec/specs/openapi.json"
git diff --exit-code -- src/all/model_generated.rt src/all/rest_generated.rt src/all/typed_generated.rt src/all/enums_generated.rt
```

Minimal REST client (full build file in [`examples/quickstart`](examples/quickstart)):

```rattle
use discord::*;

fn main() {
    let token = match std::env::var("DISCORD_TOKEN") {
        Ok(value) => value,
        Err(_) => {
            println!("set DISCORD_TOKEN");
            return;
        }
    };
    let rest = DiscordRest::new(token.as_str()).unwrap();
    let me = rest.get_current_user().unwrap();
    println!("logged in as {}", me.username());

    let channel = Snowflake::new(123456789012345678);
    let message = MessageCreate::builder()
        .content("hello from discord.rt")
        .build()
        .unwrap();
    let sent = rest.create_message(channel, &message).unwrap();
    println!("sent message {}", sent.id());
}
```

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request.
For API changes, please [open an issue](https://github.com/discordRT/discord.rt/issues) first.

## Help

Use [GitHub Issues](https://github.com/discordRT/discord.rt/issues) or join our [Discord Server](https://discord.gg/dnyfmZaqFa).
For security reports, see [SECURITY.md](SECURITY.md). Never share a real bot token.
