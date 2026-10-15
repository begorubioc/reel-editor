# reel-editor · el método

Skill de **Claude Code** para convertir entrevistas y videos de cámara en **reels verticales profesionales** para
Instagram, TikTok y Shorts, con la identidad de **tu** marca:

- subtítulos con las **palabras reales**, sincronizados palabra por palabra y **verificados contra la voz del video final**;
- voz limpia (ElevenLabs Voice Isolator);
- **gráficos animados que explican** lo que se dice (no tarjetas de bullets), con la foto real de tu producto;
- **la persona delante de los gráficos**, recortada cuadro por cuadro;
- cierre con logo, llamada a la acción y aviso legal.

Esta es la versión **neutral**: el método, el setup y las herramientas, sin los recursos de ninguna marca.
Tú (o Claude, en la entrevista de setup) pones tu marca y tus recursos.

> **Lee [`references/method.md`](references/method.md) antes de editar.** Es el proceso completo y la tabla de errores que ya
> se cometieron, con su solución.

---

## Requisitos

| Qué | Para qué | Cómo |
|---|---|---|
| macOS + Xcode Command Line Tools | Recorte de la persona (Vision) | `xcode-select --install` |
| [Claude Code](https://claude.com/claude-code) | Ejecuta la skill | — |
| ffmpeg | Cortes, audio, verificación | `brew install ffmpeg` |
| Node.js | Render con HyperFrames | `brew install node` |
| Python 3 | Scripts | viene con macOS / python.org |
| Cuenta de **ElevenLabs** | Voice Isolator + Scribe (transcripción palabra por palabra) | API key con *Speech to Text* y *Audio Isolation* |

Guarda la clave de ElevenLabs así (no se ve al pegarla y nunca va en el repositorio):

```bash
read -s "k?Pega tu API key de ElevenLabs: " && mkdir -p ~/.config/reels && echo "ELEVENLABS_API_KEY=$k" > ~/.config/reels/.env && chmod 600 ~/.config/reels/.env
```

## Instalación

```bash
git clone <url-de-este-repo> ~/.agents/skills/reel-editor && mkdir -p ~/.claude/skills && ln -s ../../.agents/skills/reel-editor ~/.claude/skills/reel-editor
```

```bash
cd ~/.agents/skills/reel-editor && bash scripts/setup_engine.sh && mkdir -p scripts/bin && swiftc -O scripts/personmask.swift -o scripts/bin/personmask && bash scripts/doctor.sh
```

## Setup de tu marca (una sola vez)

Abre Claude Code y di **"set up my brand"**. Claude te entrevista una pregunta a la vez
([`references/setup-interview.md`](references/setup-interview.md)) y escribe `~/reels/brand.md` y `~/reels/brand.json`.

Después te pide los recursos de [`references/assets-checklist.md`](references/assets-checklist.md):

- logo en blanco (PNG transparente) y brandbook;
- **foto real del producto, recortada**;
- capturas de tu app o tablero, si aplica;
- nombre y especialidad de quien habla, nombre del producto (y cómo suena), avisos legales y CTAs.

Van en `~/reels/assets/`; las fuentes en `~/reels/fonts/`.

## El flujo

**Regla de oro: un reel a la vez.** Entender → storytelling → plan visual → recursos → **aprobación** → construir → revisar → siguiente.

Variables de los ejemplos: `K=~/.agents/skills/reel-editor`, `P=~/reels/mi-proyecto` (con tu `raw.MOV`).

### 1. Entender el contenido

```bash
bash $K/scripts/isolate_voice.sh $P/raw.MOV $P/voice_iso.wav 0 300
```

```bash
ffmpeg -to 300 -i $P/raw.MOV -vn -ac 1 $P/rango.wav && bash $K/scripts/scribe.sh $P/rango.wav $P/words.json 0 --diarize
```

Con la transcripción (y quién habla), Claude responde: ¿qué pregunta responde el reel? ¿cuál es la idea central? ¿qué emoción?
¿dónde está el gancho más fuerte?

### 2. Storytelling y plan visual

Una tabla por momentos (tiempo · lo que dice · cómo se ve · recursos que faltan), 2–3 ángulos si no es obvio.
**Se aprueba antes de construir.** Nada de cifras que la persona no dice; los datos de ejemplo se marcan "Ejemplo ilustrativo".

### 3. Corte a nivel palabra

Copia [`templates/make_edl.py`](templates/make_edl.py) al proyecto, llena los tramos con tiempos de `words.json` y córrelo.
Después:

```bash
python3 $K/scripts/cut_sdr.py $P/reel1
```

(corta, 1.15×, 9:16, HDR→SDR y voz a -14 LUFS). **Un corte a la vez.** Si la persona habla hasta el último cuadro,
agrega ~2 s congelados para el cierre (comando en `references/method.md`).

### 4. Edición: subtítulos + gráficos

Copia [`templates/build_edit.py`](templates/build_edit.py) al proyecto. Los subtítulos salen solos de
[`scripts/captions.py`](scripts/captions.py); tú (o Claude) defines las animaciones atadas a palabras:
`at("palabra", tiempo_fuente)` da el segundo exacto en el reel.

### 5. Render + verificación + persona al frente

```bash
REELS_PROJECT=$P BUILD_EDIT=$P/build_edit.py bash $K/scripts/render_verify.sh reel1
```

Renderiza, recorta a la persona y la pone delante de los gráficos, corre QA y **compara cada subtítulo con la voz del video
final**. Luego se revisan fotogramas (cada gráfico ya asentado) y:

```bash
bash $K/scripts/deliver.sh $P/reel1/final.mp4 "nombre-del-reel"
```

## Herramientas

| Archivo | Qué hace |
|---|---|
| `scripts/isolate_voice.sh` | ElevenLabs Voice Isolator sobre un rango, alineado al original |
| `scripts/scribe.sh` | ElevenLabs Scribe palabra por palabra (`--diarize` separa hablantes) |
| `templates/make_edl.py` | Corte a nivel palabra, reordenable |
| `scripts/cut_sdr.py` | Corte + velocidad + 9:16 + HDR→SDR + voz normalizada |
| `scripts/captions.py` | Motor de subtítulos con todas las reglas |
| `templates/build_edit.py` | Edición de un reel: subtítulos + animaciones |
| `scripts/build_reel.py`, `render.sh` | Plantilla HyperFrames y render |
| `scripts/render_verify.sh` | Build + render + persona al frente + QA + verificación con Scribe |
| `scripts/doc_front.sh`, `personmask.swift` | Recorte de la persona con macOS Vision |
| `scripts/qa.py`, `deliver.sh` | Control de calidad y entrega a `~/Movies/Reels/` |

## Animaciones incluidas

Toman colores y tipografías de tu brand file automáticamente. Catálogo completo en
[`references/motions.md`](references/motions.md).

| Motion | Uso |
|---|---|
| `gen-question` | Gancho con la pregunta del público, "Sí / No" hasta que llega la respuesta |
| `gen-steps` | Guía que se arma paso a paso mientras la persona habla |
| `gen-outro` | Cierre: foto del producto, logo, CTA y aviso legal |
| `gen-template` | Punto de partida (y contrato) para crear las tuyas: gráficas, diagramas, metáforas |

Lo que hace especial a un reel son las animaciones **específicas de su tema**: una gráfica con el estilo de tu app,
un diagrama de cómo funciona tu producto, la metáfora que usó el invitado. Créalas a partir de `gen-template.html`
siguiendo [`references/method.md`](references/method.md), y pruébalas en un clip corto antes del render completo.

## Estructura

```
SKILL.md                 instrucciones que Claude carga
README.md                este archivo
references/
  method.md              el método + errores y soluciones   ← leer primero
  assets-checklist.md    qué recursos pedir a la marca
  setup-interview.md     entrevista de marca
  motions.md             catálogo de animaciones
templates/               make_edl.py, build_edit.py (se copian a cada proyecto)
scripts/                 herramientas
engine/                  plantilla HyperFrames, GSAP, sonidos, animaciones gen-*
```

No se guardan aquí videos, transcripciones, recursos de marcas ni claves.

`setup_engine.sh` descarga lo que no es nuestro: las animaciones del catálogo de HyperFrames, GSAP y los sonidos. Por eso
no van en este repositorio.

## Créditos

Basado en **[claude-reel-editor](https://github.com/nicolapocock/claude-reel-editor)** de Nicola Pocock (MIT; aviso en
[`LICENSE-claude-reel-editor`](LICENSE-claude-reel-editor)). Usa [HyperFrames](https://github.com/heygen-com/hyperframes)
(Apache-2.0), [GSAP](https://gsap.com) y ElevenLabs. Detalle en [`THIRD_PARTY.md`](THIRD_PARTY.md).

## Licencia

MIT — ver [`LICENSE`](LICENSE). Úsalo, modifícalo y compártelo, incluso comercialmente, conservando los avisos de licencia
(el de este repositorio y el de la base, [`LICENSE-claude-reel-editor`](LICENSE-claude-reel-editor)).
