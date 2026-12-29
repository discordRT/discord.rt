# Examples

Each example is a complete program built with discord.rt and Rattle's standard library. The [Kickstart](KICKSTART.md) shows how to set up Rattle. You also need the token of a bot from the [Developer Portal][developer-portal]. When a program cannot go on, it prints the reason Discord gave.

## ping

Answers `pong` to every `!ping`. It shows `Client::auto_runtime`, automatic sharding and typed events. Enable the Message Content intent for your bot in the Developer Portal first.

```sh
DISCORD_TOKEN=your-token bazel run //examples/ping
```

## slash

Registers the global command `/ping` when the bot connects, and answers it with `pong`. It shows `sync_global_commands` and `api_create_interaction_response`. A new global command can take a while to appear.

```sh
DISCORD_TOKEN=your-token bazel run //examples/slash
```

## voice

Joins a voice channel and sends a frame of Opus silence every 20 ms. The call runs in its own thread:

- `VoiceJoin` pairs the two events Discord answers a join with, and gives a new connection each time the voice server changes.
- `can_send` says when the call is ready for audio, and `AudioClock` when the next frame is due.
- `privacy_code` gives the code to compare with the one in Discord when the call is end-to-end encrypted.

```sh
DISCORD_TOKEN=your-token DISCORD_GUILD_ID=your-server DISCORD_CHANNEL_ID=your-voice-channel bazel run //examples/voice
```

To play audio, send your own Opus frames with `send_opus_frame`. The [opus][opus] library reads them from a file.

## quickstart

Fetches the bot's user and sends one message, with the REST client alone. Put the id of your channel in `examples/quickstart/src/main.rt` before you run it.

```sh
DISCORD_TOKEN=your-token bazel run //examples/quickstart
```

[developer-portal]: https://discord.com/developers/applications
[opus]: https://github.com/discordRT/opus
