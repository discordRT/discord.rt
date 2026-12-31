# Contributing to discord.rt

Thanks for helping. Bug reports, documentation, and code are all welcome.

## Before you start

- Search the [existing issues](https://github.com/discordRT/discord.rt/issues) and pull requests.
- For a new feature or an API change, open an issue first.
- By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

You need x86-64 Linux with AVX2, Bazel 9.3.1 and a Rattle checkout at `../rattle/rattle` (see `MODULE.bazel`). The [Kickstart](docs/KICKSTART.md) shows how to get Rattle with its compiler.

```sh
bazel build //...
bazel test //:discord_test
```

[Architecture](docs/ARCHITECTURE.md) says what each module does and where a new field, route or event goes.

## Pull requests

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one change.
3. Add a test that fails without your change.
4. Use the names of [Discord's documentation](https://docs.discord.com/developers) for routes, objects and fields.
5. Run the build and tests, and say in the pull request what you ran.
6. Update the [guide](docs/GUIDE.md) and the changelog if the public API changes.

Never commit bot tokens or other secrets. Contributions are licensed under the [Apache License 2.0](LICENSE).
