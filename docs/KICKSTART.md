# Kickstart

discord.rt builds on x86-64 Linux with AVX2. There are two ways to start a bot: from the template, which brings its own environment, or by hand on a Linux machine.

## Start from the template

The [bot template][bot-template] is a bot project with a container that installs Rattle, its compiler and Bazel. The build happens inside a [Codespace][codespaces], so it works from Windows, macOS and Linux.

1. Open the [bot template][bot-template], press **Use this template** and create your repository.
2. In your repository, press **Code**, open the **Codespaces** tab and create a codespace on a machine with 4 cores.
3. Follow the steps in the template's README to add your token and run the bot.

## Start by hand

You need `gcc`, `curl` and [Bazelisk][bazelisk] installed as `bazel`. Get Rattle with its prebuilt compiler:

```sh
git clone --depth 1 https://github.com/anthropics/rattle.git
mkdir -p rattle/rattle/build
curl -fsSL -o rattle-compiler.tar.gz https://github.com/discordRT/discord.rt/releases/download/rattle-compiler-0.1.0/rattle-compiler.tar.gz
echo "0d1ad47ebce24fcaeec300d4c5682cafdac55e09aa35e29ea3e259f042005df5  rattle-compiler.tar.gz" | sha256sum -c -
tar -xzf rattle-compiler.tar.gz -C rattle/rattle/build
mv rattle/rattle/build/rattle-bin rattle/rattle/build/rattle
chmod +x rattle/rattle/build/rattle
```

Create the project next to the `rattle` folder, starting from the ping bot:

```sh
mkdir -p my_bot/src
cd my_bot
echo 9.3.1 > .bazelversion
curl -fsSL -o src/main.rt https://raw.githubusercontent.com/discordRT/discord.rt/v0.5.0/examples/ping/src/main.rt
```

`MODULE.bazel` names discord.rt and the version to use. Bazel downloads it from GitHub:

```starlark
module(name = "my_bot")

bazel_dep(name = "discord_rt")
git_override(
    module_name = "discord_rt",
    remote = "https://github.com/discordRT/discord.rt.git",
    tag = "v0.5.0",
)

bazel_dep(name = "rattle")
local_path_override(
    module_name = "rattle",
    path = "../rattle/rattle",
)
```

`BUILD.bazel` builds the bot:

```starlark
load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "bot",
    proved = False,
    deps = [
        "@discord_rt",
        "@rattle//library/std",
    ],
)
```

Enable the Message Content intent for your bot in the [Developer Portal][developer-portal], then run it with its token:

```sh
DISCORD_TOKEN=your-token bazel run //:bot
```

Send `!ping` in a channel the bot can read and it answers `pong`. When the bot cannot go on it prints the reason: `Discord answered 401: Unauthorized` means that the token is wrong, and an intent that is off is turned on in the Developer Portal.

The [guide][guide] shows the next steps: commands, buttons, forms, files, permissions and more.

To move to a newer discord.rt, change the `tag` to another [release][releases].

## Leave it running

Add `o3 = True` to `rattle_binary` for the bot that stays running. Each build takes a few seconds more, and the bot reads and encrypts about twice as fast.

```sh
bazel build //:bot
```

The bot is now one file, `bazel-bin/bot`. It runs by itself on any x86-64 Linux with AVX2 and the `ca-certificates` package, so you can copy it to your server.

### Certificate authorities

The bot reads the trusted authorities from the system bundle and folders. Set `SSL_CERT_FILE` to a PEM bundle to replace the default bundle, or `SSL_CERT_DIR` to a colon-separated list of PEM folders to replace the default folders. When only one variable is set, the default locations of the other kind stay in use. Every file in a named folder is read; file names do not need an OpenSSL hash.

### With systemd

Save the token in `/etc/my_bot.env`, as `DISCORD_TOKEN=your-token`, and this in `/etc/systemd/system/my_bot.service`:

```ini
[Unit]
Description=My Discord bot
Wants=network-online.target
After=network-online.target

[Service]
ExecStart=/usr/local/bin/my_bot
EnvironmentFile=/etc/my_bot.env
DynamicUser=yes
StateDirectory=my_bot
WorkingDirectory=/var/lib/my_bot
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Then start it. It comes back by itself when it stops and when the machine restarts:

```sh
sudo chmod 600 /etc/my_bot.env
sudo install bazel-bin/bot /usr/local/bin/my_bot
sudo systemctl enable --now my_bot
```

`journalctl -u my_bot` shows what it prints, and the files it writes stay in `/var/lib/my_bot`.

### In a container

An empty image is enough. Copy `bazel-bin/bot` next to this `Dockerfile`:

```dockerfile
FROM scratch
COPY --from=alpine:3 /etc/ssl/certs/ca-certificates.crt /etc/ssl/certs/
COPY bot /
CMD ["/bot"]
```

```sh
docker build -t my_bot .
docker run -d --init --restart unless-stopped -e DISCORD_TOKEN=your-token my_bot
```

## Run the examples

Clone discord.rt next to the `rattle` folder to run the [examples][examples]: commands, a form, moderation and voice.

```sh
git clone https://github.com/discordRT/discord.rt.git
cd discord.rt
DISCORD_TOKEN=your-token bazel run //examples/ping
```

[bot-template]: https://github.com/discordRT/bot-template
[bazelisk]: https://bazel.build/install/bazelisk
[codespaces]: https://github.com/features/codespaces
[developer-portal]: https://discord.com/developers/applications
[releases]: https://github.com/discordRT/discord.rt/releases
[examples]: EXAMPLES.md
[guide]: GUIDE.md
