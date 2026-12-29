# Contributing to discord.rt

Thanks for helping. Bug reports, documentation, and code are all welcome.

## Before you start

- Search the [existing issues](https://github.com/discordRT/discord.rt/issues) and pull requests.
- For a new feature or an API change, open an issue first.
- By taking part you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

You need x86_64 Linux, Bazel 9.3.1, and a local Rattle checkout available at `../rattle/rattle` (see `MODULE.bazel`). The transport is pure Rattle; no libcurl or C transport library is required.

```sh
bazel build //...
bazel test //:discord_test //codegen:codegen_test
```

See [README.md](README.md#quickstart) for regenerating the OpenAPI layer; CI also checks that the generated files match the pinned spec.

## Pull requests

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one change.
3. Add tests for new behavior.
4. Run the build and tests, and say in the pull request what you ran.
5. Update docs if the public API changes.

Never commit bot tokens or other secrets. Contributions are licensed under the [MIT License](LICENSE).
