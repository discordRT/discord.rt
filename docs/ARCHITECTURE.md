# Architecture

`src/lib.rt` is the entry point, and `src/all.rt` declares the modules and the public API. The modules below live in `src/all/`.

## Application

- `client.rt` - The entry point of a bot: starts its shards, syncs its commands and sends messages
- `app_commands.rt`, `interactions_layer.rt`, `interaction_http.rt` - Command definitions, answers to interactions and signatures of HTTP interactions
- `message_create.rt`, `embed.rt` - Messages and embeds
- `components_v2.rt`, `modal_components.rt`, `action_row.rt`, `button.rt`, `string_select.rt`, `entity_select.rt`, `text_input.rt`, `modal.rt` - Builders for components and modals, checked against Discord's limits
- `markdown.rt`, `permissions_calc.rt` - Message formatting and permission calculation
- `snowflake.rt`, `intents.rt`, `permissions.rt`, `color.rt`, `json.rt` and the small enums, such as `channel_type.rt` - The values everything else is built from

## REST

- `rest.rt` - The client: retries, file uploads and binary answers
- `rate_limits.rt` - The limits Discord sets for each route, and the global one
- `rest_generated.rt`, `typed_generated.rt`, `model_generated.rt`, `enums_generated.rt` - Written by the code generator
- `rest_api.rt`, `rest_api_extra.rt`, `rest_resources.rt`, `rest_resources_more.rt`, `guild_requests.rt`, `webhooks_layer.rt` - Shorter helpers for everyday calls
- `model.rt` - Domain models such as messages, channels, guilds and members

## Gateway

- `gateway_runtime.rt` - The loop of a bot: opens the shards, keeps them alive and delivers their events
- `gateway_shard.rt` - One shard: identify, resume, backoff and the identify limit
- `gateway.rt` - Payloads, session state and close codes
- `gateway_events.rt` - The 79 events as typed values
- `gateway_ws.rt` - The socket of a shard and its compression
- `gateway_session.rt` - A single connection, driven by hand
- `cache.rt` - Optional cache fed by the events

## Voice

- `voice_runtime.rt` - The loop of a call. `VoiceJoin` pairs the two events Discord answers a join with, and `AudioClock` says when the next frame is due
- `voice_gateway.rt` - Voice gateway v8: handshake, heartbeat, resume and DAVE messages
- `voice_udp.rt`, `voice_rtp.rt`, `voice_media.rt`, `voice_crypto.rt` - UDP, RTP packets and their encryption
- `dave.rt`, `dave_frame.rt` - The DAVE session, the key ratchet and frame encryption
- `mls_group.rt`, `mls_tree.rt`, `mls_wire.rt`, `mls_crypto.rt`, `mls_codec.rt` - MLS (RFC 9420): groups, the ratchet tree, messages, the key schedule and encoding
- `hpke.rt` - HPKE (RFC 9180)

## Network and cryptography

- `tls.rt`, `x509.rt` - TLS 1.3 and certificate chains
- `http.rt` - HTTP/1.1 with connections kept open per origin
- `websocket.rt`, `inflate.rt` - WebSocket (RFC 6455) and zlib
- `crypto_hash.rt`, `crypto_aead.rt`, `crypto_curve.rt`, `crypto_ecdsa.rt`, `crypto_rsa.rt` - Hashes, authenticated encryption, X25519, Ed25519, P-256, P-384 and RSA
- `crypto_bigint.rt`, `crypto_der.rt`, `base64.rt` - Big integers, ASN.1 DER and Base64

## Code generator

`codegen/` reads Discord's OpenAPI specification and writes the four `*_generated.rt` files. Run it with `bazel run //codegen:generate`. CI runs it on every push and fails when the result differs from the committed files.
