# Ejemplos ejecutables

Cada ejemplo es un binario Bazel independiente construido solo con la librería (`//:discord`) y la biblioteca estándar de Rattle. Ninguno usa dependencias externas.

## Requisitos

- Un bot creado en el [portal de desarrolladores de Discord](https://discord.com/developers/applications) con su token.
- Para `ping`: el intent privilegiado **Message Content** habilitado en el portal.
- Para `voice`: el bot con permiso de conectarse al canal de voz.

## ping

Responde `pong` a todo mensaje `!ping`. Demuestra `Client::auto_runtime`, el sharding automático y los eventos tipados.

```sh
DISCORD_TOKEN=... bazel run //examples/ping
```

## slash

Registra el comando global `/ping` al recibir READY (usando el `application_id` de la sesión) y responde a las interacciones con `pong`. Demuestra `sync_global_commands` y `api_create_interaction_response`.

```sh
DISCORD_TOKEN=... bazel run //examples/slash
```

El registro global puede tardar en propagarse la primera vez.

## voice

Se une a un canal de voz y transmite tramas de silencio Opus a 20 ms. Demuestra el flujo completo de voz: `update_voice_state` por el shard correcto, emparejado de `VOICE_STATE_UPDATE` + `VOICE_SERVER_UPDATE` con `VoiceJoin`, conexión del `VoiceRuntime` (gateway de voz v8, descubrimiento de IP por UDP y cifrado) y ritmo de envío con `AudioClock`.

```sh
DISCORD_TOKEN=... DISCORD_GUILD_ID=... DISCORD_CHANNEL_ID=... bazel run //examples/voice
```

Para transmitir audio real, reemplazar las tramas de silencio por tramas Opus propias (el runtime acepta cualquier payload Opus de 20 ms vía `send_opus_frame`).