# Arquitectura de discord.rt

- `src/lib.rt`: punto de entrada de la librería; reexporta `all`.
- `src/all.rt`: declara módulos y la API pública.
- `src/all/rest.rt`: transporte REST bloqueante (rate limits, reintentos, multipart).
- `src/all/rest_api.rt`, `rest_resources*.rt`, `rest_api_extra.rt`: endpoints tipados escritos a mano (incluye delegación a la capa generada para cubrir 250/250 operaciones).
- `src/all/rest_generated.rt`, `model_generated.rt`, `typed_generated.rt`, `enums_generated.rt`: capa generada desde el OpenAPI oficial (no editar a mano).
- `codegen/`: generador OpenAPI en Rattle (en progreso; `gen_rest` verificada).
- `src/all/model.rt`: modelos de dominio con `from_json`.
- `src/all/gateway*.rt`: protocolo Gateway v10, sesión, shards, WebSocket.
- `src/all/client.rt`: cliente de alto nivel y eventos.
- `src/all/cache.rt`: caché opcional alimentada por dispatches.
- `src/all/framework.rt`, `interaction_http.rt`, `format.rt`, `collectors.rt`, `permissions_calc.rt`: capa de aplicación.
- `src/all/components_v2.rt`, `modal_components.rt`, `embed.rt`, `action_row.rt`, `button.rt`, `string_select.rt`, `entity_select.rt`, `text_input.rt`, `modal.rt`: builders de componentes.
- `src/all/dave.rt`, `mls.rt`, `voice_*.rt`: voz, cifrado y E2EE.
- `src/all/voice_e2ee.rt`: puente entre opcodes de voz DAVE y el runtime MLS.
- `src/all/crypto_hash.rt`, `crypto_aead.rt`, `crypto_curve.rt`: criptografía en Rattle puro (hash, AEAD, curvas) sin FFI.
- `ffi/`: transporte pendiente de portar a Rattle puro (`rest_curl.c`, `gateway_ws.c`). `voice_udp.rt` ya usa `std::net::UdpSocket`.
- `scripts/generate_rest.py`: generador OpenAPI (objetivo a portar a Rattle).
- `COVERAGE.md`: inventario de cobertura; `docs/PARITY.md`: estado de paridad.
