# Guide

One task per section, with the code that solves it. Each piece goes inside a function that returns `Result<(), Error>`, in a file that starts with `use discord::*;` and `use std::time::Duration;`. Every build of the library compiles them all.

The names are the ones in [Discord's documentation][docs]: a route, an event or a field you read about there is called the same here. [REST functions](REST.md) lists every route with its function.

## Connect

```rust
let token = std::env::var("DISCORD_TOKEN").unwrap_or_default();
let bot = Bot::new(token.as_str(), Intents::DEFAULT | Intents::MESSAGE_CONTENT)?;
for event in bot.events() {
    match event? {
        Event::Ready(ready) => println!("logged in as {}", ready.user.username),
        Event::MessageCreate(message) => println!("{}: {}", message.author.display_name(), message.content),
        _ => {}
    }
}
```

The loop gives every event in the order it arrives. The library keeps the connection alive, resumes it after a cut and splits it into the shards Discord asks for. The loop ends after `bot.stop()`, or with an error when coming back cannot help, such as a token Discord refuses.

The intents choose which events Discord sends. `Intents::DEFAULT` has all of them except three that you turn on first in the [Developer Portal][portal]: `GUILD_MEMBERS`, `GUILD_PRESENCES` and `MESSAGE_CONTENT`. A bot that only answers commands connects with `Intents::NONE`.

## Send a message

```rust
bot.create_message(channel_id, "Hello")?;
bot.reply(message, "pong")?;
```

A text is enough. `CreateMessage` carries everything else:

```rust
let embed = Embed::new()
    .title("Weekly report")
    .color(Color::BLURPLE)
    .thumbnail(message.author.avatar_url())
    .field(EmbedField::new("Messages", "1,204").inline(true))
    .image("attachment://chart.png")
    .timestamp(Timestamp::now());
let chart = std::fs::read("chart.png").unwrap_or_default();
bot.create_message(channel_id, CreateMessage::from("It is ready").embed(embed).file("chart.png", chart))?;
```

An embed shows a file of its own message with `attachment://` and the name of the file.

Discord notifies everyone a message mentions. `allowed_mentions` narrows that down, and an empty one notifies nobody. Use it when the text comes from someone else:

```rust
let quote = CreateMessage::from(message.content.as_str()).allowed_mentions(AllowedMentions::new());
bot.create_message(channel_id, quote)?;
```

## Edit, react and delete

```rust
let sent = bot.create_message(channel_id, "Working on it")?;
bot.edit_message(channel_id, sent.id, "Done")?;
bot.create_reaction(channel_id, sent.id, "🔥")?;
bot.create_reaction(channel_id, sent.id, "<:rattle:1539025091352993832>")?;
bot.delete_message(channel_id, sent.id)?;
```

An emoji is its character, or `<:name:id>` when it belongs to a server. Reactions, buttons and menus take both.

## Threads and forums

```rust
let thread = bot.start_thread_from_message(channel_id, message_id, "Details")?;
bot.create_message(thread.id, "Let us talk here")?;
let post = StartThread::new("The button does nothing").message("It happens on my phone");
bot.start_thread(channel_id, post)?;
```

A thread is a channel, and every function that takes a channel takes a thread. In a forum, `start_thread` opens a post with its first message.

## Ask with a poll

```rust
let poll = PollCreateRequest::new("When do we play?").answer("Friday").answer("Saturday").duration(24);
let question = bot.create_message(channel_id, CreateMessage::new().poll(poll))?;
bot.end_poll(channel_id, question.id)?;
```

A poll stays open for the hours in `duration`, and `end_poll` closes it before. Each vote arrives as an `Event::MessagePollVoteAdd`.

## Buttons and menus

```rust
let yes = Button::new(ButtonStyle::Success).label("Yes").custom_id("yes");
let no = Button::new(ButtonStyle::Danger).label("No").custom_id("no");
let colors = StringSelect::new("color")
    .placeholder("Choose a color")
    .option(SelectOption::new("Red", "red"))
    .option(SelectOption::new("Blue", "blue"));
let question = CreateMessage::from("Do we play tonight?")
    .component(ActionRow::new().component(yes).component(no))
    .component(ActionRow::new().component(colors));
bot.create_message(channel_id, question)?;
```

Using one sends an `Event::InteractionCreate` with its `custom_id`:

```rust
match interaction.custom_id() {
    Some("yes") => {
        let answer = CreateMessage::from("See you tonight").clear_components();
        bot.respond(interaction, InteractionResponse::update(answer))?;
    }
    Some("color") => {
        let colors = interaction.values("color").join(" and ");
        bot.respond(interaction, InteractionResponse::message(format!("You chose {}", colors)).ephemeral())?;
    }
    _ => {}
}
```

`message` sends a new message and `update` changes the one that holds the button. With `ephemeral`, only the person who used it sees the answer.

## Lay out a message with components

`Container`, `Section`, `TextDisplay`, `MediaGallery`, `File` and `Separator` build the whole message:

```rust
let status = Button::new(ButtonStyle::Link).label("Open").url("https://discordstatus.com");
let card = Container::new()
    .accent_color(Color::GREEN)
    .component(TextDisplay::new("# Server status\nEverything works"))
    .component(Separator::new())
    .component(Section::new(status).component("The full history is on the status page."));
bot.create_message(channel_id, CreateMessage::new().component(card))?;
```

These messages take their text from the components, and leave `content` and `embeds` empty.

## Commands

Register the commands of the bot when it starts. The list replaces the one Discord had:

```rust
let user = ApplicationCommandOption::new(ApplicationCommandOptionType::User, "user", "Whose profile to show").required(true);
let profile = CreateApplicationCommand::new("profile").description("Shows a profile").option(user);
let application = bot.get_current_application()?;
bot.bulk_overwrite_global_application_commands(application.id, [profile])?;
```

`bulk_overwrite_guild_application_commands` registers them in one server, which is handy while you develop.

Each use arrives as an `Event::InteractionCreate`:

```rust
if interaction.command_name() == Some("profile") {
    if let Some(user) = interaction.user("user") {
        let embed = Embed::new().title(user.display_name()).image(user.avatar_url().size(512));
        bot.respond(interaction, embed)?;
    }
}
```

`string`, `integer`, `number`, `boolean`, `user`, `member`, `role`, `channel` and `attachment` read an option by its name, inside a subcommand too. `subcommand` says which one was used.

## Take more time to answer

Discord waits three seconds for the first answer. `defer` shows that the bot is working and gives it fifteen minutes:

```rust
bot.respond(interaction, InteractionResponse::defer())?;
let guild = bot.get_guild(guild_id, GetGuild::new().with_counts(true))?;
bot.edit_response(interaction, format!("{} members", guild.approximate_member_count.unwrap_or(0)))?;
bot.follow_up(interaction, "That is everyone")?;
```

## Suggest while they type

An option with `autocomplete(true)` asks the bot for choices at every key:

```rust
if interaction.kind == InteractionType::ApplicationCommandAutocomplete {
    let typed = interaction.focused().and_then(|option| option.value.as_ref()).and_then(|value| value.as_str()).unwrap_or("");
    let colors = ["blue", "green", "red"].into_iter().filter(|color| color.starts_with(typed));
    let choices = colors.map(|color| ApplicationCommandOptionChoice::new(color, color));
    bot.respond(interaction, InteractionResponse::choices(choices))?;
}
```

## Ask with a form

```rust
let comment = TextInput::new("comment", TextInputStyle::Paragraph).max_length(400);
let form = Modal::new("feedback", "Your opinion").component(Label::new("Tell us more", comment));
bot.respond(interaction, form)?;
```

What the person writes arrives as an interaction of kind `InteractionType::ModalSubmit`. Its fields read like options: `interaction.string("comment")`.

## Wait for someone

```rust
let author_id = message.author.id;
let answers = bot.watch(move |event| match event {
    Event::MessageCreate(message) if message.channel_id == channel_id && message.author.id == author_id => Some(message.content.clone()),
    _ => None,
});
bot.reply(message, "What is your favorite color?")?;
match answers.next_within(Duration::from_secs(30)) {
    Some(color) => bot.create_message(channel_id, format!("{} it is", color))?,
    None => bot.create_message(channel_id, "Maybe another day")?,
};
```

`watch` gives what you pick from the events that arrive after it, so create it before you ask. It works inside the loop of the bot, and the loop receives those events too.

## Act on an object

Messages and channels carry the actions that belong to them. Pass the bot as the client; its connection, limits and token are shared:

```rust
message.reply(&bot, "pong")?;
message.react(&bot, "🔥")?;
message.pin(&bot)?;
message.edit(&bot, EditMessage::new().content("edited"))?;
message.delete(&bot)?;

let channel = bot.get_channel(channel_id)?;
channel.send(&bot, "Hello")?;
channel.edit(&bot, ModifyChannel::new().topic("new topic"))?;
```

## Page through lists

The list routes take `before`, `after` and `limit`. These helpers follow the cursors for you and return every item:

```rust
let messages = bot.all_channel_messages(channel_id)?;
let members = bot.all_guild_members(guild_id)?;
```

Use `all_channel_messages_page(channel_id, 50)` when you want a smaller page size; the library clamps it to Discord's limit.

## Typed collectors

The generic `watch` is enough for any event. These helpers filter the common ones:

```rust
let answers = bot.watch_messages(channel_id);
let reactions = bot.watch_reactions(message_id);
let clicks = bot.watch_components(Some(message_id));
let forms = bot.watch_modals(Some("feedback"));

if let Some(click) = clicks.next_within(Duration::from_secs(60)) {
    println!("component: {}", click.custom_id().unwrap_or_default());
}
```

Each returned watcher is still a `Watch<T>`, so `next_within` and the normal iterator methods work.

## Manage a server

```rust
bot.add_guild_member_role(guild_id, user_id, role_id)?;
let pause = ModifyGuildMember::new().communication_disabled_until(Timestamp::now() + Duration::from_secs(600));
bot.with_reason("Spam").modify_guild_member(guild_id, user_id, pause)?;
bot.with_reason("Spam").create_guild_ban(guild_id, user_id, CreateGuildBan::new().delete_message_seconds(3600))?;
bot.create_guild_channel(guild_id, CreateGuildChannel::new("news").kind(ChannelType::GuildAnnouncement).topic("What is new"))?;
```

`with_reason` writes the reason in the audit log of the server.

## Check permissions

A `Cache` remembers what the events say about each server:

```rust
let mut cache = Cache::new();
for event in bot.events() {
    let event = event?;
    cache.update(&event);
    if let Event::MessageCreate(message) = &event {
        let guild = message.guild_id.and_then(|guild_id| cache.guild(guild_id));
        if let (Some(guild), Some(member)) = (guild, message.member.as_deref()) {
            let permissions = guild.permissions_in(message.channel_id, message.author.id, member).unwrap_or_default();
            println!("{} can ban: {}", message.author.username, permissions.allows(Permissions::BAN_MEMBERS));
        }
    }
}
```

`permissions_in` applies the roles, the owner and the rules of the channel, and `allows` counts administrators in. The cache needs `Intents::GUILDS`, and `Intents::GUILD_MEMBERS` to follow the members. `with_messages(100)` also keeps the last hundred messages of each channel.

Interactions already bring them: `interaction.app_permissions` has the ones of the bot, and `permissions` in `interaction.member` the ones of the person.

## Images and files

```rust
let avatar = message.author.avatar_url().size(512);
bot.create_message(channel_id, Embed::new().title(message.author.display_name()).image(avatar))?;
```

Users, members, servers, roles, emojis and stickers give the address of their images. The ones that move keep moving, and `format` chooses between PNG, JPEG, WebP, AVIF and GIF.

`download` brings a file from its address:

```rust
if let Some(attachment) = message.attachments.first() {
    let image = bot.download(attachment.url.as_str())?;
    let emoji = bot.create_guild_emoji(guild_id, CreateGuildEmoji::new("party", image))?;
    bot.create_message(channel_id, format!("{} is ready", emoji))?;
}
```

## Call another service

`HttpClient` asks any service on the web, over HTTPS or plain HTTP:

```rust
let http = HttpClient::new();
let city = interaction.string("city").unwrap_or_default();
let weather = http.send(HttpRequest::get("https://example.com/weather").query("city", city))?.json()?;
let summary = weather.get("summary").and_then(|summary| summary.as_str()).unwrap_or("Nobody knows");
bot.respond(interaction, summary)?;
```

`query` writes any text inside the address. `post`, `put`, `patch` and `delete` work the same way, and `json` writes the body:

```rust
let note = JsonValue::from([("text", message.content.as_str())]);
let request = HttpRequest::post("https://example.com/notes").header("Authorization", format!("Bearer {}", token)).json(note);
let answer = HttpClient::new().send(request.timeout(Duration::from_secs(5)))?;
if !answer.is_success() {
    println!("the notes answered {}: {}", answer.status, answer.text()?);
}
```

One client is enough for the whole program: its copies share the open connections. A `get` follows up to five redirects, and your headers stay behind when one leads to another server.

An address that someone writes in the chat can lead inside your own network. `public_only` refuses it:

```rust
let page = HttpRequest::get(message.content.as_str()).public_only().max_response_bytes(1_000_000);
match HttpClient::new().send(page) {
    Ok(answer) => println!("{} bytes", answer.body.len()),
    Err(HttpError::PrivateAddress) => println!("that address is not on the Internet"),
    Err(error) => println!("{}", error),
}
```

`bot.download` always refuses them.

## Mentions, dates and text

```rust
let starts = Timestamp::now() + Duration::from_secs(3600);
let text = format!("{}, it starts {} in {}", message.author.mention(), starts.styled(TimestampStyle::RelativeTime), mention_channel(channel_id));
bot.create_message(channel_id, text)?;
```

Everyone reads a styled date in their own language and time zone.

`escape_markdown` shows a text just as it was written, and `truncate` cuts it to the length Discord accepts:

```rust
let name = escape_markdown(message.author.display_name());
let field = EmbedField::new(truncate(name.as_str(), 256), truncate(message.content.as_str(), 1024));
bot.create_message(channel_id, Embed::new().title("Deleted message").field(field))?;
```

## Show a status

```rust
bot.update_presence(Activity::new("Rattle", ActivityType::Playing))?;
bot.update_presence(UpdatePresence::new().status(Status::Idle).activity(Activity::new("the logs", ActivityType::Watching)))?;
```

It can go before the loop, and it stays through reconnections.

## Work in several threads

Copies of a `Bot` share its connection and its limits. With several loops, each event goes to one of them:

```rust
for _ in 0..3 {
    let bot = bot.clone();
    std::thread::spawn(move || {
        for event in bot.events() {
            if let Ok(Event::MessageCreate(message)) = event {
                let _ = bot.reply(&message, "pong");
            }
        }
    });
}
```

## Send with a webhook

The address of a webhook ends in its id and its token, and those two are all a program needs:

```rust
let webhook_id = Snowflake::parse("1234567890").unwrap_or_default();
let news = ExecuteWebhook::from("Version 2 is out").username("Deploys");
Rest::without_token().execute_webhook(webhook_id, token, news)?;
```

With `wait(true)`, `execute_webhook` returns the message it sent.

## Log people in with Discord

Send them to an address, and keep `state` and `verifier` until they come back:

```rust
let state = OAuth2::random_token();
let verifier = OAuth2::random_token();
let url = AuthorizationUrl::new(application_id)
    .scopes([OAuth2Scope::Identify, OAuth2Scope::Guilds])
    .redirect_uri("https://example.com/login")
    .state(state.as_str())
    .code_verifier(verifier.as_str());
println!("open {}", url);
```

They return to your page with that same `state` and a `code`:

```rust
let oauth2 = OAuth2::new(application_id, client_secret)?;
let access = oauth2.exchange_code_with_verifier(code, "https://example.com/login", verifier)?;
let user = Rest::bearer(access.access_token.as_str())?.get_current_user()?;
println!("hello, {}", user.display_name());
```

## Receive interactions over HTTP

An application with an interactions endpoint gets a request for each interaction. `verify_and_parse` checks that Discord signed it, and reads it:

```rust
match verify_and_parse(public_key, signature, timestamp, body) {
    Ok(interaction) if interaction.kind == InteractionType::Ping => println!("200 {}", InteractionResponse::pong().to_json()),
    Ok(_) => println!("200 {}", InteractionResponse::message("Hello").to_json()),
    Err(error) => println!("401 {}", error),
}
```

## Receive events over HTTP

Discord sends a few events to an address of yours: someone adds the application, buys something or writes in a game. The address and the events are chosen in the [Developer Portal][portal]. `verify_and_parse_event` checks that Discord signed the request, and reads it:

```rust
match verify_and_parse_event(public_key, signature, timestamp, body) {
    Ok(payload) => match payload.event.map(|event| event.data) {
        Some(WebhookEvent::ApplicationAuthorized(added)) => println!("204, {} added the application", added.user.username),
        Some(WebhookEvent::EntitlementCreate(bought)) => println!("204, someone bought {}", bought.sku_id),
        _ => println!("204"),
    },
    Err(error) => println!("401 {}", error),
}
```

The answer is a 204 within three seconds, also for the ping that arrives when you save the address, which has no event. Discord sends again what gets no answer, for up to ten minutes.

## Play audio in a voice channel

```rust
let call = bot.join(guild_id, channel_id)?;
for packet in packets {
    call.send(packet)?;
}
call.flush()?;
call.leave();
```

The bot connects with `Intents::GUILD_VOICE_STATES`. `send` takes Opus packets and plays each one in its time, and `flush` waits for the last. The [opus][opus] library reads them from a file.

## Listen in a voice channel

```rust
let call = bot.join(guild_id, channel_id)?;
call.listen_to([user_id]);
for event in call.events() {
    match event? {
        CallEvent::Audio(audio) => println!("{} bytes of Opus from {}", audio.opus.len(), audio.user_id),
        CallEvent::UserDisconnect(gone) if gone == user_id => call.leave(),
        _ => {}
    }
}
```

`listen_to` asks Discord for the audio of those people and nobody else. Without it the audio of everyone arrives, each packet with the person who said it. The [voice example](EXAMPLES.md#voice) repeats what someone says.

## When something fails

```rust
match bot.delete_message(channel_id, message_id) {
    Err(error) if error.code() == Some(10008) => println!("someone deleted it first"),
    result => result?,
}
```

An `Error` prints as a sentence, such as `Discord answered 403: Missing Permissions (code 50013)`. `code` is [the one Discord documents][codes] and `status` the one of HTTP. `Error::Discord` also has `errors`, with the path of every field Discord refused.

Rate limits take care of themselves: each call waits for its turn. When the wait is longer than a minute the call returns an error, with the time left in `retry_after`.

## Options

```rust
let rest = RestOptions::new().timeout(Duration::from_secs(10)).retries(1);
let bot = Bot::new(token, Intents::DEFAULT)?.with_options(BotOptions::new().shards(4).rest(rest));
```

Each one starts at a good value: Discord chooses the number of shards, and a call waits 30 seconds and tries three more times when Discord is down.

## Use something new in Discord

```rust
let answer = bot.request("GET", "/gateway", None)?;
println!("{}", answer);
bot.create_message(channel_id, CreateMessage::from("Hello").set("new_field", true))?;
```

`request` calls any route and `set` adds any field. `Event::Unknown` brings the events that this version has yet to learn, with their JSON.

[docs]: https://docs.discord.com/developers
[portal]: https://discord.com/developers/applications
[codes]: https://docs.discord.com/developers/topics/opcodes-and-status-codes#json
[opus]: https://github.com/discordRT/opus
