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

To regenerate the OpenAPI layer and verify that it matches the committed files:

```sh
git clone https://github.com/discord/discord-api-spec.git ../discord-api-spec
git -C ../discord-api-spec checkout 860a27080be053cf05dc1a7f810eec5e0631ef43
bazel run //codegen:generate -- "$PWD/../discord-api-spec/specs/openapi.json"
git diff --exit-code -- src/all/model_generated.rt src/all/rest_generated.rt src/all/typed_generated.rt src/all/enums_generated.rt
```

CI also checks that the generated files match the pinned spec. The [Kickstart](docs/KICKSTART.md) shows how to get the Rattle compiler.

## Pull requests

1. Fork the repository and create a branch from `main`.
2. Keep each pull request to one change.
3. Add tests for new behavior.
4. Run the build and tests, and say in the pull request what you ran.
5. Update docs if the public API changes.

Never commit bot tokens or other secrets. Contributions are licensed under the [Apache License 2.0](LICENSE).
