# Architecture

`src/lib.rt` is the entry point. `src/all.rt` declares the modules and names the public API: everything a bot uses comes from `use discord::...`. The modules live in `src/all/`.

## Bot

- `bot.rt` - `Bot`: starts the connection, hands out the events, runs the watchers and opens the calls
- `cache.rt` - `Cache`: what the events say about each server
- `formatting.rt`, `images.rt` - Mentions, dates and Markdown, and the address of every image
- `signature.rt` - The signature of what Discord sends over HTTP: interactions and webhook events
- `oauth2.rt` - Logging people in with Discord
- `permissions.rt`, `intents.rt`, `color.rt`, `snowflake.rt`, `timestamp.rt` - The small values of Discord

One thread moves all the shards of a bot. It sleeps until a socket has something to read or a heartbeat is due, and puts each event in a queue that the loops of the program share.

## Discord, one topic at a time

`resources/` has one module for each topic of Discord's documentation: `message.rt`, `channel.rt`, `guild.rt`, `interaction.rt` and so on. A module holds everything about its topic, in this order: what Discord sends, what a bot sends, the functions of its routes and their tests. `events.rt` does the same for the events of the Gateway, and `webhook_events.rt` for the ones that arrive over HTTP.

`declare.rt` has the macros they are written with:

- `Object` - An object that Discord sends, read field by field
- `build!` - An object that a bot writes, such as an `Embed` or a `Button`
- `request!` - What a function sends: its body, its query and its files
- `codes!`, `names!`, `flags!` - Lists of numbers, lists of texts and sets of bits, which keep the values they have yet to learn

A new field is one line in its object. A new route is one function, one line in the test of its module and one line in [REST functions](REST.md).

## REST

- `api.rt` - `Rest` and `Error`: sends a request and reads its answer or its refusal
- `rest.rt` - Headers, retries and downloads
- `rate_limits.rt` - The limits Discord sets for each route, and the global one
- `request.rt` - Queries, JSON bodies and forms with files
- `value.rt`, `json.rt` - From JSON to objects and back

## Gateway

- `gateway_loop.rt` - The turn of the thread: opens each shard, reads it and sends what is waiting
- `gateway.rt` - The state of a shard: payloads, heartbeats, sessions, close codes and the limit of identifies
- `gateway_ws.rt` - The socket of a shard and its compression
- `waker.rt` - Waiting for several sockets, and waking the thread from another

## Voice

- `call.rt` - `Call`: one thread follows the call and another plays the audio in time
- `voice.rt` - Voice gateway v8: handshake, heartbeat, resume and IP discovery
- `media.rt` - RTP packets and their encryption
- `dave.rt`, `dave_frame.rt` - The DAVE session, the key ratchet and frame encryption
- `mls_group.rt`, `mls_tree.rt`, `mls_wire.rt`, `mls_crypto.rt`, `mls_codec.rt` - MLS (RFC 9420): groups, the ratchet tree, messages, the key schedule and encoding
- `hpke.rt` - HPKE (RFC 9180)

## Network and cryptography

- `http.rt` - `HttpClient`: addresses, requests, answers, redirects and the connections that stay open
- `dial.rt` - Looks up a name and connects to it, and tells public addresses from private ones
- `tls.rt`, `x509.rt` - TLS 1.3 and certificate chains
- `websocket.rt`, `inflate.rt` - WebSocket (RFC 6455) and zlib
- `crypto_aead.rt` - `Cipher`: the authenticated encryption that TLS, voice, DAVE and MLS share
- `crypto_curve.rt`, `crypto_ecdsa.rt`, `crypto_rsa.rt` - X25519 and Ed25519, P-256 and P-384, and RSA
- `crypto_modular.rt` - The arithmetic below them, which takes the same steps whatever the key
- `crypto_hash.rt`, `crypto_der.rt`, `base64.rt`, `random.rt` - Hashes, ASN.1 DER, Base64 and random bytes

## Tests

Each module tests itself at the end of its file. Four more modules exist only for the tests:

- `test_server.rt` - A small server, for the ones that need HTTP or WebSocket on the other side
- `samples.rt` - Whole events, shaped like the ones Discord sends
- `damage.rt` - Breaks an input in thousands of ways, to see that a reader refuses it and goes on
- `vectors.rt` - Reads the cases in `vectors/`: the official ones of MLS, taken from the [working group](https://github.com/mlswg/mls-implementations/tree/main/test-vectors) as they are, and the TLS connections of [RFC 8448](https://www.rfc-editor.org/rfc/rfc8448)

`docs/BUILD.bazel` turns the code of the [guide](GUIDE.md) into a program, so every build compiles it.
