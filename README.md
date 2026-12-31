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
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-blue" alt="License"></a>
    <a href="https://github.com/sponsors/ry8h"><img src="https://img.shields.io/badge/sponsor-GitHub%20Sponsors-ea4aaa?logo=githubsponsors&logoColor=white" alt="GitHub Sponsors"></a>
    <a href="https://bliphost.com"><img src="https://bliphost.com/img/badges/partner-shields.svg" alt="Partnered with Blip Host" width="218" height="20"></a>
  </p>
</div>

## About

discord.rt is a [Rattle][rattle] library for the [Discord API][discord-api]. A single crate, [`discord`][source], runs the whole stack from the TLS socket to the slash command. It covers every REST operation, the Gateway and Voice, and ships through [releases][github-releases].

> **Official repository:** [discordRT/discord.rt](https://github.com/discordRT/discord.rt) is the only official home of discord.rt, maintained by the `discordRT` organization. Other organizations, repositories, forks or packages using the discord.rt name are unofficial and not affiliated with this project.

## Modules

- `bot` ([source][bot-source]) - The entry point: connects, receives typed events and sends messages
- `rest` ([source][rest-source]) - REST client with rate limiting, retries, file uploads and binary responses
- `resources` ([source][resources-source]) - Every REST operation, with one module for each topic of Discord's documentation
- `gateway` ([source][gateway-source]) - Gateway connection with heartbeats, resume and automatic sharding
- `events` ([source][events-source]) - The 79 gateway events as typed values
- `cache` ([source][cache-source]) - Optional cache for guilds, channels, roles, members and messages
- `command` ([source][command-source]) - Slash command definitions
- `interaction` ([source][interaction-source]) - Interaction options, form fields and answers
- `component` ([source][component-source]) - Builders for message components and modals
- `voice` ([source][voice-source]) - Voice connection: gateway v8, UDP and packet encryption
- `dave` ([source][dave-source]) - DAVE protocol and MLS for end-to-end encrypted voice
- `tls` ([source][tls-source]) - TLS 1.3, HTTP and WebSocket, written in Rattle

## Links

- [Kickstart][kickstart]
- [Bot template][bot-template]
- [Examples][examples] ([source][examples-source])
- [Coverage][coverage]
- [Opus audio][opus]
- [Changelog][changelog]
- [discord.rt Discord server][discord]
- [Discord API documentation][discord-api]
- [Rattle][rattle]
- [GitHub][github]
- [Releases][github-releases]

## Sponsor

<a href="https://bliphost.com"><img src="https://bliphost.com/img/crew-scene.svg" width="384" alt="Spike, Blippy and Collie, the crew of Blip Host" /></a>

[Blip Host][bliphost] sponsors discord.rt. It keeps Discord bots online: your own in Node.js, Bun, Python or Go, and open-source ones that start with one click.

## Contributing

Please read through our [contribution guidelines][contributing] and the [Code of Conduct][code-of-conduct] before starting a pull request. Bug reports, documentation and tests are as welcome as code. For a new feature or an API change, open an [issue][issues] first, and always check whether one already exists.

## Help

If something in the library is unclear or is not working for you, join our [Discord server][discord] or open an [issue][issues]. Report security problems through the [security policy][security], and never share a real bot token.

[rattle]: https://github.com/anthropics/rattle
[discord-api]: https://docs.discord.com/developers
[github]: https://github.com/discordRT/discord.rt
[github-releases]: https://github.com/discordRT/discord.rt/releases
[issues]: https://github.com/discordRT/discord.rt/issues
[discord]: https://discord.gg/dnyfmZaqFa
[source]: src
[kickstart]: docs/KICKSTART.md
[examples]: docs/EXAMPLES.md
[examples-source]: examples
[coverage]: COVERAGE.md
[changelog]: CHANGELOG.md
[bot-template]: https://github.com/discordRT/bot-template
[opus]: https://github.com/discordRT/opus
[bliphost]: https://bliphost.com
[contributing]: CONTRIBUTING.md
[code-of-conduct]: CODE_OF_CONDUCT.md
[security]: SECURITY.md
[bot-source]: src/all/bot.rt
[rest-source]: src/all/rest.rt
[resources-source]: src/all/resources
[gateway-source]: src/all/gateway.rt
[events-source]: src/all/events.rt
[cache-source]: src/all/cache.rt
[command-source]: src/all/resources/command.rt
[interaction-source]: src/all/resources/interaction.rt
[component-source]: src/all/resources/component.rt
[voice-source]: src/all/voice.rt
[dave-source]: src/all/dave.rt
[tls-source]: src/all/tls.rt