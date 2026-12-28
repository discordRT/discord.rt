# Arquitectura de discord.rt

- `src/lib.rt`: punto de entrada de la librería; reexporta `all`.
- `src/all.rt`: declara módulos y la API pública.
- `src/all/rest.rt`: transporte REST bloqueante (rate limits, reintentos, multipart).
- `src/all/rest_api.rt`, `rest_resources*.rt`, `rest_api_extra.rt`: endpoints tipados escritos a mano (incluye delegación a la capa generada para cubrir 250/250 operaciones).
- `src/all/rest_generated.rt`, `model_generated.rt`, `typed_generated.rt`, `enums_generated.rt`: capa generada desde el OpenAPI oficial (no editar a mano).
- `codegen/`: generador OpenAPI en Rattle (`gen_rest`, `gen_models`, `gen_enums`, `gen_typed`); regenerar con `bazel run //codegen:generate`.
- `src/all/model.rt`: modelos de dominio con `from_json`.
- `src/all/gateway*.rt`: protocolo Gateway v10, sesión, shards, WebSocket.
- `src/all/client.rt`: cliente de alto nivel y eventos.
- `src/all/cache.rt`: caché opcional alimentada por dispatches.
- `src/all/framework.rt`, `interaction_http.rt`, `format.rt`, `collectors.rt`, `permissions_calc.rt`: capa de aplicación.
- `src/all/components_v2.rt`, `modal_components.rt`, `embed.rt`, `action_row.rt`, `button.rt`, `string_select.rt`, `entity_select.rt`, `text_input.rt`, `modal.rt`: builders de componentes.
- `src/all/dave.rt`, `mls.rt`, `voice_*.rt`: voz, cifrado y E2EE.
- `src/all/voice_e2ee.rt`: puente entre opcodes de voz DAVE y el runtime MLS.
- `src/all/crypto_hash.rt`, `crypto_aead.rt`, `crypto_curve.rt`, `base64.rt`, `crypto_bigint.rt`, `crypto_der.rt`, `crypto_ecdsa.rt`, `crypto_rsa.rt`, `x509.rt`: criptografía y X.509 en Rattle puro (hash, HMAC, HKDF, AEAD, curvas, RSA/ECDSA, certificados) sin FFI.
- `ffi/`: transporte pendiente de portar a Rattle puro (`rest_curl.c`, `gateway_ws.c`). `voice_udp.rt` ya usa `std::net::UdpSocket`.
- `COVERAGE.md`: inventario de cobertura; `docs/PARITY.md`: estado de paridad.
