# Getting Started

`discord.rt` is a direct Rattle implementation of the official Discord API (REST v10, Gateway v10, Voice v8).

## Requirements

- **x86_64 Linux** (Windows is not a supported Rattle compilation target)
- **Bazel 9.3.1** (Bazelisk recommended)
- **libcurl >= 7.85** development headers and library available to the system C compiler (`-lcurl`)
- A local Rattle checkout available at `../rattle/rattle` relative to this repository (configured by `MODULE.bazel`)

## Build and test

```sh
git clone https://github.com/ry8h/discord.rt
cd discord.rt
git clone https://github.com/anthropics/rattle ../rattle
bazel build //...
bazel test //:discord_test
```

`bazel build //...` builds the library. `bazel test //:discord_test` runs the Rattle test target.

## Example

A small example using types exported by `src/lib.rt` / `src/all.rt` (Rattle Rust dialect):

```rust
use discord::{
    ActionRowBuilder, ButtonBuilder, ButtonStyle, Color, ComponentType, EmbedBuilder, Intents,
    MessageCreateBuilder, Permissions, Snowflake, TextInputStyle,
};

let intents = Intents::GUILDS | Intents::GUILD_MESSAGES | Intents::MESSAGE_CONTENT;
assert!(intents.intersects(Intents::PRIVILEGED));

let admin = Permissions::ADMINISTRATOR;
let button = ComponentType::Button;
assert_eq!(button.raw(), 2);
let button_style = ButtonStyle::Primary;
assert_eq!(button_style.raw(), 1);

let confirm = ButtonBuilder::new(ButtonStyle::Success)
    .label("Confirm")
    .custom_id("confirm")
    .build()
    .unwrap();
let mut row = ActionRowBuilder::new();
row.add_button(confirm).unwrap();
let row = row.build().unwrap();
assert_eq!(row.buttons().len(), 1);

let mut embed_builder = EmbedBuilder::new()
    .title("Release notes")
    .description("Version 1.0 is available.")
    .color(Color::BLURPLE)
    .footer("VYRRON");
embed_builder.add_field("Status", "Released", false).unwrap();
let embed = embed_builder.build().unwrap();
assert_eq!(embed.fields().len(), 1);

let mut message = MessageCreateBuilder::new().content("Release notes are ready.");
message.add_embed(embed).unwrap();
message.add_action_row(row).unwrap();
let message = message.build().unwrap();
println!("{}", message.to_json());

let modal_style = TextInputStyle::Paragraph;
assert_eq!(modal_style.raw(), 2);
assert!(admin.has(Permissions::BAN_MEMBERS));

let id = Snowflake::new(175928847299117063);
println!("created at {} ms", id.timestamp());
println!("{}", Color::BLURPLE); // #5865F2
```

## Notes

- The API is pre-1.0 and may change.
- REST transport tests use local loopback mock servers, not live Discord endpoints.
- Never put real bot tokens in source, logs, or tests.
