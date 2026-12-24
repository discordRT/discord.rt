# GitHub Organization Setup

This document describes the exact manual steps to create the future GitHub organization for `discord.rt`.

## 1. Create the organization

- Suggested org handle: `discord-rt` (or another available handle you control).
- Display name: `discord.rt`
- Description: `Direct Discord API (REST v10, Gateway v10, Voice v8) implementation for Rattle.`
- URL: `https://github.com/ry8h/discord.rt` initially (update to the org site/docs URL when available).
- Email/contact: use the maintainer's public contact address.

## 2. Avatar / logo

- When the final logo is ready, upload it as the organization avatar.
- Source assets currently live in `ry8h/discord.rt/assets/` (`logo-dark.svg`, `logo-light.svg`).
- If GitHub needs a raster avatar, export a square PNG from the final logo with padding and transparent/dark-safe background.

## 3. Repositories

Recommended repositories:

- `discord.rt` — main Rattle library (transfer from `ry8h/discord.rt` when ready).
- `.github` — org profile and shared community health files (copy from `docs/org-github-template/` in this repo).
- `docs` — documentation site/source (optional, create when docs become substantial).
- `examples` — runnable examples/bots (optional, create when there is a stable public API).

Pin these repositories on the org profile (in order): `discord.rt`, `docs`, `examples`, `.github`.

## 4. Profile / community health

- Create the special `<org>/.github` repository.
- Copy the contents of `docs/org-github-template/` into it.
- Review `profile/README.md` links after the repo transfer (update `ry8h/discord.rt` URLs to the org-owned repo URL).

## 5. Sponsors / funding

- Enable GitHub Sponsors for the org or maintainer account (as appropriate).
- Keep `.github/FUNDING.yml` aligned with the active sponsorship platform.
- Add Open Collective only when an Open Collective is actually created; then add its URL to `FUNDING.yml`.

## 6. Discord server

- Only publish a Discord server invite after the server exists and moderation/ownership are set up.
- When the invite is real, add it to:
  - `README.md` (Links section and optionally a badge)
  - `docs/org-github-template/profile/README.md`
  - Repository/organization social links

## 7. npm package

- Do **not** create an npm package for the Rattle library. `discord.rt` is built with Bazel/Rattle, not Node.js.
- Only create an npm package in the future if there is a real JavaScript/TypeScript artifact to publish (for example a docs-site tool or CLI). Keep its name/scope separate and documented.

## 8. After transferring `discord.rt`

- Transfer `ry8h/discord.rt` to the organization.
- Update repository description and topics (see commands below).
- Verify GitHub Actions permissions/secrets (there should be no Discord tokens in secrets for CI).
- Update links in README/docs/profile if the repository URL changes.
- Enable private vulnerability reporting / security policy settings as desired.

## 9. Repo metadata commands (manual fallback)

```sh
gh repo edit ry8h/discord.rt \
  --description "Direct Discord API (REST v10, Gateway v10, Voice v8) implementation for Rattle."

gh repo edit ry8h/discord.rt \
  --add-topic discord \
  --add-topic discord-api \
  --add-topic discord-library \
  --add-topic rattle \
  --add-topic rest-v10 \
  --add-topic gateway \
  --add-topic voice
```

Also remove the legacy Node.js-library repository topic from the old repo metadata in the GitHub UI (Settings → Topics).

 `gh` session that has admin/write access to the repository.
