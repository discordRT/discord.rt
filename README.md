# discord.rt

A Discord library for [Rattle](https://github.com/anthropics/rattle), modeled after [discord.js](https://github.com/discordjs/discord.js).

## Status

Early. The first primitives are in `src/`: `Snowflake`, `Bitfield`, `Intents`, `Permissions` and `Color`. The client, REST and gateway crates come next.

## Design

- **discord.js architecture in Rattle.** Public concepts mirror discord.js: `Client`, managers, structures, builders, REST, gateway, voice.
- **Crates per concern.** Each layer is its own Rattle crate, the way discord.js splits `@discordjs/*` packages.
- **Transport at the edge.** HTTP, WebSocket and TLS stay behind `rest` / `ws`; the rest of the library is pure Rattle.

## Planned crates

| Crate | discord.js counterpart | Responsibility |
| --- | --- | --- |
| `discord` | `discord.js` | `Client`, events, managers, cache |
| `builders` | `@discordjs/builders` | embeds, components, modals, command builders |
| `rest` | `@discordjs/rest` | REST client, rate limits, retries |
| `ws` | `@discordjs/ws` | gateway, shards, heartbeat, resume |
| `voice` | `@discordjs/voice` | voice connections |
| `collection` | `@discordjs/collection` | collection type |
| `formatters` | `@discordjs/formatters` | markdown, timestamps, mentions |
| `util` | `@discordjs/util` | shared helpers |

## Building

Requires Bazel 9.3.1 and a checkout of Rattle (the `rattle/` folder of the Rattle repository). `MODULE.bazel` expects it at `../rattle/rattle`; adjust the `local_path_override` to your checkout.

```sh
bazel build //...
```

## License

MIT
