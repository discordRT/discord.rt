# discord.rt

**A Discord library for [Rattle](https://github.com/anthropics/rattle), inspired by [discord.js](https://github.com/discordjs/discord.js).**

> **Status: early development.** The API is not stable, and the current source is still being validated with the Rattle compiler. This is a library in progress, not a production-ready framework.

## What is here

The current source includes:

- **Snowflake** — Discord IDs and their timestamp, worker, process, and increment fields.
- **Bitfield** — shared operations for packed flags.
- **Intents** — Gateway intent flags, including privileged intents.
- **Permissions** — permission flags and administrator-aware checks.
- **Color** — RGB and hexadecimal color values.
- **ChannelType** and **MessageType** — typed API values that preserve unknown numeric values for forward compatibility.

Builders, the client, REST, and Gateway support are planned; they are not implemented yet.

## Design goals

- **Familiar API concepts.** Build toward the concepts developers know from discord.js: clients, managers, structures, builders, REST, and Gateway.
- **Clear boundaries.** Keep HTTP, WebSocket, and TLS concerns at the transport layer rather than spreading them across the library.
- **Room to grow.** Split concerns into separate crates or modules as the implementation takes shape. The repository currently contains one crate; the layout below is a roadmap, not an existing package set.

## Roadmap

- [x] Core value types and bitfields in source
- [x] Channel and message wire types in source
- [ ] Complete compiler verification and stabilize the core API
- [ ] Embed, component, modal, and command builders
- [ ] REST client, rate limits, and retries
- [ ] Gateway connection, heartbeat, shards, and resume
- [ ] Client, events, managers, and cache
- [ ] Voice support

## Build

The crate currently targets **x86_64 Linux** and requires **Bazel 9.3.1** plus a Rattle checkout at `../rattle/rattle` relative to this repository. The local module override is configured in `MODULE.bazel`.

```sh
bazel build //...
```

The build and tests are not yet confirmed to pass. Windows is not a supported build target for Rattle at this time.

## Contributing and support

Feedback, bug reports, documentation improvements, and contributions are welcome. For larger changes, please open an issue first so the API direction can be discussed.

If you want to help the project grow, you can star the repository, share it with Rattle or Discord developers, or open an issue with a use case. GitHub Sponsors is not enabled yet; a sponsorship link will be added here once it is available.

## License

MIT. See [LICENSE](LICENSE).
