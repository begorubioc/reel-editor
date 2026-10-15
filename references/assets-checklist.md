# Recursos que la marca debe entregar

Pídelos en el setup (después de la entrevista de marca) o cuando el plan de un reel los necesite. Todo va en `~/reels/assets/`
(o en la carpeta del proyecto). Sin ellos el método funciona, pero los reels se ven genéricos.

## Indispensables

| Recurso | Formato | Para qué | Nota |
|---|---|---|---|
| **Logo en blanco** | PNG con fondo transparente (o SVG) | Cierre, créditos | Si solo hay brandbook en PDF: renderiza la página del logo (`pdftoppm`) y recórtalo; convierte el fondo en transparencia por luminancia |
| **Brandbook o colores + tipografías** | PDF o lista con hex y nombres de fuente | `brand.md` / `brand.json`, color `panel` de los gráficos | Archivos de fuente .otf/.ttf en `~/reels/fonts/` |
| **Foto real del producto, recortada** | PNG transparente, ≥ 1000 px | Ganchos, diagramas, cierre | Nunca dibujar el producto. Si no la hay, pídela: es lo que más reconoce el público |
| **Nombre y especialidad del invitado** | Texto | Créditos en pantalla | Confirmado por el cliente |
| **Nombre del producto (y cómo se pronuncia)** | Texto | Corregir la transcripción (`DISPLAY_FIXES`) | Ej. una marca que se escribe distinto de como suena |
| **Avisos legales / permisos de publicidad** | Texto | Cierre | Cuándo son obligatorios (¿al mencionar o al mostrar el producto?) |
| **CTA por objetivo** | Texto | Cierre | Ventas / awareness / descubrimiento |

## Muy recomendables

| Recurso | Para qué |
|---|---|
| Capturas reales de la app o del tablero del producto | Copiar su estilo exacto en las gráficas (y mostrarla en pantalla) |
| Fotos de uso del producto (persona usándolo) | Contexto, B-roll fijo |
| Fotografías de marca (comida, lugares, personas) | Tarjetas e ilustraciones con su estilo |
| Reel de referencia que les encante | Ritmo, subtítulos y tono |
| B-roll propio (clips cortos) | Momentos que se explican mejor con imagen real |

## Nunca en el repositorio

Videos de clientes, transcripciones, claves de API (ElevenLabs vive en `~/.config/reels/.env`), datos de pacientes o clientes.
