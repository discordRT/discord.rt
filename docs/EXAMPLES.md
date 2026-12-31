# Examples

Each example is a complete program in one file. The [Kickstart](KICKSTART.md) shows how to set up Rattle, and the token comes from your bot in the [Developer Portal][portal]. A program that cannot go on prints the reason.

## quickstart

Sends one message and ends. It uses `Rest` alone, the part of the library that calls the routes of Discord.

```sh
DISCORD_TOKEN=your-token DISCORD_CHANNEL_ID=your-channel bazel run //examples/quickstart
```

## ping

Answers `pong` to every `!ping`. Turn on the Message Content intent of your bot in the Developer Portal first.

```sh
DISCORD_TOKEN=your-token bazel run //examples/ping
```

## slash

Registers the command `/say`, with a text option, and answers with that text.

```sh
DISCORD_TOKEN=your-token bazel run //examples/slash
```

## form

`/feedback` opens a form with a menu and a text field. The answers come back in an embed with a button, and pressing it answers only the person who did.

```sh
DISCORD_TOKEN=your-token bazel run //examples/form
```

## moderation

`!clean` deletes the last messages of the channel for whoever has the Manage Messages permission. It shows the cache, the permissions of a member in a channel and the reason in the audit log. It needs the Message Content intent too.

```sh
DISCORD_TOKEN=your-token bazel run //examples/moderation
```

## voice

Joins a voice channel, repeats what one person says and prints the privacy code of the call, which Discord shows in the call too.

```sh
DISCORD_TOKEN=your-token DISCORD_GUILD_ID=your-server DISCORD_CHANNEL_ID=your-voice-channel DISCORD_USER_ID=your-id bazel run //examples/voice
```

The [guide](GUIDE.md) goes on from here, one task at a time.

[portal]: https://discord.com/developers/applications
