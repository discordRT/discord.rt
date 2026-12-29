# Kickstart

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

[bazelisk]: https://bazel.build/install/bazelisk
[codespaces]: https://github.com/features/codespaces
[developer-portal]: https://discord.com/developers/applications
[examples]: EXAMPLES.md
