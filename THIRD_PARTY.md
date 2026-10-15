# Créditos y licencias de terceros

## Base de la skill — claude-reel-editor (MIT)

Esta skill parte de **[claude-reel-editor](https://github.com/nicolapocock/claude-reel-editor)** de Nicola Pocock (getgitgirl),
publicada bajo licencia MIT. Su aviso de copyright y licencia están en [`LICENSE-claude-reel-editor`](LICENSE-claude-reel-editor)
y se conservan en cualquier copia, como pide la licencia.

Sobre esa base se agregó el método (`references/method.md`, `references/assets-checklist.md`), el motor de subtítulos
(`scripts/captions.py`), las plantillas (`templates/`), la voz y la transcripción con ElevenLabs (`scripts/isolate_voice.sh`,
`scripts/scribe.sh`), el corte HDR→SDR (`scripts/cut_sdr.py`), la verificación contra la voz y la persona al frente de los gráficos
(`scripts/render_verify.sh`, `scripts/doc_front.sh`, `scripts/personmask.swift`) y las animaciones `gen-*`.

## Se descargan al instalar (no van en este repositorio)

| Pieza | Licencia | Cómo llega |
|---|---|---|
| Animaciones del catálogo de [HyperFrames](https://github.com/heygen-com/hyperframes) (carruseles, contadores, gráficas…) y sus imágenes de ejemplo | Apache-2.0 | `scripts/setup_engine.sh` (`npx hyperframes add`) |
| [GSAP](https://gsap.com) | GreenSock Standard License | `scripts/setup_engine.sh` (descarga con verificación de checksum) |
| HyperFrames (motor de render) | Apache-2.0 | `npx hyperframes` |

## Servicios externos

- **ElevenLabs** (Voice Isolator, Speech to Text / Scribe): cuenta y API key propias de cada usuario; consume sus créditos.
