# Coverage

Discord end to end, in Rattle.

From the socket to the slash command, everything lives in this repository: TLS 1.3, HTTP, WebSocket, UDP, compression and cryptography are written in Rattle. The functions, the objects and the events follow Discord's documentation, one module for each of its topics.

This page says what the library covers, where its limits are and how each part was checked.

Status at version 0.5.1: 79 modules, 446 tests, 6 example programs.

To start a bot, follow the [Kickstart](docs/KICKSTART.md). The [guide](docs/GUIDE.md) has the code for each task and the [examples](docs/EXAMPLES.md) are complete programs; every build compiles both. [Architecture](docs/ARCHITECTURE.md) maps the modules.

## What works today

| Area | Status | What it does |
|---|---|---|
| REST | Complete | 262 functions for Discord's documented routes, including the legacy pin endpoints. [REST functions](docs/REST.md) lists them. |
| Objects | Complete | Messages, servers, members and the rest, with every field Discord documents. |
| Files | Complete | Every route that takes a file: messages, answers to interactions, webhooks, forum posts, stickers and the others. |
| Rate limits | Complete | Follows Discord's limits by itself: the bucket of each channel, guild and webhook, the global limit and a ceiling of 50 requests per second. A limit longer than a minute comes back as an error with the time left. |
| Gateway | Checked on Discord | Connects, keeps the heartbeat, reconnects and resumes by itself, in its own thread. Delivers the 79 official events already typed. |
| Sharding | Complete | Splits the bot into as many connections as Discord asks for. |
| Commands and interactions | Checked on Discord | Registers commands, reads their options, answers them and verifies the signature of the ones that arrive over HTTP. A person used autocomplete, buttons, a form and deferred answers. |
| Webhook events | Complete | Reads the events Discord sends over HTTP, already typed, and verifies their signature. |
| Components and forms | Complete | Buttons, menus, Components V2 and every field of a form. |
| Cache and permissions | Complete | Keeps servers, channels, threads, roles and members, and messages when you ask. Works out what someone can do in a channel. |
| Images | Checked on Discord | The address of the images of users, members, servers, roles, emojis, stickers and applications, in every format, and their download. |
| Other services | Complete | `HttpClient` calls any HTTP service, with JSON, redirects and limits of time and size. It can refuse the addresses that lead inside your own network. |
| Log in with Discord | Complete | The address to send people to, with PKCE, and the tokens that come back. |
| Voice | Checked on Discord | Joins, moves and leaves, plays Opus packets in time and gives the audio of each person, or only of the ones you choose. A real call sent and received audio and recovered from movement and cuts. |
| End-to-end encryption (DAVE) | Checked on Discord | Agrees on keys as people come and go, encrypts every frame and gives the privacy code to compare in the call. A real Discord call and a call with another implementation both passed. |
| Network and cryptography | Complete | TLS 1.3 with HelloRetryRequest, cookies and X25519/P-256/P-384, HTTP, WebSocket, UDP, compression, certificate folders and every primitive are written in Rattle. |

## Limits

- **The live check covers the paths a bot uses.** On Discord, this version stays connected, resumes after a cut, reads a large server and its audit log, creates and configures a server, sends messages, files and webhooks, completes interactions with a person and holds encrypted voice calls. A second pass exercised 39 more route groups with temporary `mchk*` objects, all removed afterwards. Across the live programs, 164 of the 262 REST functions have run against Discord. The rest are user/OAuth routes, monetization and lobby routes, destructive moderation, soundboard audio or application administration that a bot should not exercise on a shared server.
- **Voice takes Opus packets.** The [opus](https://github.com/discordRT/opus) library reads them from Ogg Opus files. Encoding and decoding audio are its next steps.
- **Calls carry audio.** Video and screen sharing are out, and so are the DAVE fingerprints that two people compare with each other. The privacy code of the whole call is in.
- **The cryptography has yet to meet an outside review.** It is new code, checked as the next section tells.
- **A certificate that its authority withdrew is accepted until it expires.** The library does not consult revocation lists.
- **It runs on x86-64 Linux with AVX2 and builds with Bazel.** The [Kickstart](docs/KICKSTART.md) shows how to work from Windows and macOS.
- **Secure connections use TLS 1.3**, the version Discord speaks. A service that stays on TLS 1.2, such as imgur, is out of reach, and the error says so.
- **The examples need a real token to run.** CI compiles them. The tests reach Discord over TLS without logging in.

## How it was checked

- **Every push** compiles the library, the examples and the code of the guide, and runs the 446 tests in GitHub Actions.
- **Names and fields:** a script compared them with the tables of Discord's documentation: 1,464 fields and 511 parameters. Only the deprecated ones are out.
- **Reading:** 64 functions with a real bot on a real server. No answer failed to decode, and no documented field was missing from the objects.
- **Writing and interactions:** 68 live checks sent messages, files, embeds, components and webhooks. A person completed six interaction checks: autocomplete, a deferred answer, a second message, a button, a form opened from that button and reading the form.
- **Voice and DAVE:** a real Discord call with a person sent music and voice, received 431 voice packets without an undecryptable frame and got RTCP reports of 1,005 packets received and none lost. It also shared an encrypted group with another implementation of DAVE.
- **Second live pass:** 39 checks, 0 failures, over channel overwrites, thread members and search, reactions, crosspost and follows, voice status, stage instances, webhook tokens and Slack/GitHub forms, templates, the bot nickname, role order, the welcome screen, the widget, AutoMod edits, scheduled-event counts, application emoji, guild commands, command permissions and global BotDm commands. Discord answered 20001 for routes that need a user/Bearer token rather than a bot token, 10066 for a command with no permission override, and 30008 because the test guild already has its 50 emoji slots used. Those are product limits, not decoding failures.
- **Connections:** a real bot on Discord, half an hour without a cut and then one on purpose. Simulated servers go silent, refuse the token, split their messages, answer late or close with each kind of code.
- **HTTP:** the examples of RFC 3986 for addresses, answers of every kind, and real servers: redirects and names that lead inside.
- **Secure connections:** the connections recorded in RFC 8448, step by step. Against OpenSSL, every combination of cipher, key exchange and kind of key. On 310 addresses of the Internet, among them the ones certificate authorities keep to test expired certificates, the library accepted and refused the same ones as OpenSSL.
- **Damaged inputs:** the readers of JSON, dates, events, HTTP answers, compressed data, certificates, voice packets, DAVE frames and MLS messages meet thousands of broken inputs in every run. They refuse them and go on.
- **Cryptography:** official vectors from FIPS 180, FIPS 197, NIST GCM and RFC 4231, 5869, 5903, 6979, 7748, 8032, 8439 and 9180, and the 9,380 cases of [Project Wycheproof](https://github.com/C2SP/wycheproof) for what the library uses. Signing, agreeing on keys and encrypting take the same time whatever the key, measured on the compiled program.
- **MLS:** the [official cases](src/all/vectors) of the working group, as published. Every one of cipher suite 2, the one DAVE uses: encryption, key schedule, ratchet tree, signed messages, and clients that join a group and follow each of its commits. Also the basic ones of suite 1, and 25 of the 300 about how messages are written. Encrypted group messages are out: DAVE sends its own in the open, signed.
- **DAVE:** published answers for the key ratchet and the privacy code, a call negotiated over a simulated voice gateway, and 14 calls of up to 40 people shared with another implementation of the protocol. Through 564 changes of group, each side read every frame of the other, 20,434 in all.
- **Compression:** data compressed with zlib and with .NET.

## Next

1. Audio player and queue over the Opus packets accepted by `Call.send`.
2. Encoding and decoding audio, in the [opus](https://github.com/discordRT/opus) library.
3. `permessage-deflate`, a WebSocket extension the Gateway leaves optional.
