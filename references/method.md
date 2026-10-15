# El método — cómo se hace un reel que la marca ama

Este método salió de un proyecto real (una serie de reels educativos a partir de una entrevista larga con un especialista).
Cada regla de aquí existe porque romperla produjo un reel que el cliente rechazó. Léelo completo antes de editar.

## 1. Un reel a la vez

Nunca construyas varios reels de golpe. Para cada reel, en este orden, con revisión del cliente entre pasos:

1. **Entender el contenido**: transcripción completa del tramo, con tiempos y hablantes. ¿Qué pregunta responde?
   ¿Cuál es LA idea que el espectador se lleva? ¿Qué malentendido corrige? ¿Qué emoción (curiosidad, alivio, control)?
2. **Storytelling**: gancho (0–3 s) → tensión → explicación → revelación → cierre/CTA. El gancho más fuerte a veces está a
   la mitad de la respuesta, o es la pregunta del entrevistador: **reordenar tramos está permitido** (es una decisión editorial: pregúntala).
3. **Solución visual**: para cada momento, cómo se ENTIENDE mejor viéndolo. Una idea visual central que atraviese el reel
   (una metáfora del propio invitado es oro: es su voz, no una invención).
4. **Recursos**: qué fotos, capturas, datos o confirmaciones faltan y de dónde salen (ver `assets-checklist.md`).
5. Presentar el plan en una tabla (tiempo · lo que dice · cómo se ve · recursos), **esperar el visto bueno**, construir,
   revisar calidad con el cliente, y solo entonces pasar al siguiente.

Propón 2–3 ángulos cuando el enfoque no sea obvio (ej. "curiosidad / tranquilidad / empoderamiento") y recomienda uno.

## 2. El flujo técnico

1. **Clips de iPhone son HDR (BT.2020/HLG)**: conviértelos a SDR BT.709 al cortar (`scripts/cut_sdr.py` lo hace). Si no,
   el render se cae o se ve lavado.
2. **Voz con ElevenLabs Voice Isolator** (`scripts/isolate_voice.sh`), solo el rango que se usa. Queda alineada al timeline del
   original, así los tiempos del corte no cambian.
3. **Transcribir el ORIGINAL con Scribe y hablantes** (`scripts/scribe.sh … --diarize`): tiempo exacto de cada palabra y
   quién la dice. Whisper en inglés destroza el español; no lo uses para subtítulos.
4. **Corte por palabra** (`templates/make_edl.py`): tramos de (inicio de la primera palabra, inicio de la última);
   tartamudeos fuera partiendo el tramo; nunca frases a medias al inicio ni al final; escucha el arranque y el cierre.
5. **Subtítulos = palabras reales** (`scripts/captions.py`): sin muletillas ni repeticiones, frases cortas que no terminan en
   "de/la/que", que no cruzan oraciones ni saltos de corte, nada < 0.45 s. Nombres de marca que la transcripción oye mal se
   corrigen en `DISPLAY_FIXES`; palabras dudosas se confirman con el cliente por minuto y van en `TEXT_FIXES_AT`.
6. **Gráficos animados propios** (sección 3).
7. **Render + verificación** (`scripts/render_verify.sh`): construye, renderiza, pone a la persona delante de los gráficos,
   corre QA y **re-transcribe el video FINAL para comparar cada subtítulo contra la voz**. No se entrega sin eso.
8. **Mira los fotogramas tú mismo**, con cada gráfico ya asentado (no en su primer cuadro), y luego `scripts/deliver.sh`.

## 3. Gráficos

- **Analiza lo que se dice y explícalo visualmente.** Una tarjeta de bullets que repite la frase NO es un gráfico.
  Gráficas, diagramas, metáforas animadas, pictogramas, escaleras de pasos, antes/después.
- **El producto siempre es la foto real** del cliente (recortada, fondo transparente). Nunca lo dibujes.
- **Si el tema tiene una app o un tablero, copia su estilo** (colores, ejes, píldoras de lectura) a partir de una captura real.
- **La persona va DELANTE de los gráficos** (`scripts/doc_front.sh`, segmentación de macOS Vision). Por eso: **sin zooms
  de cámara** (desalinean el recorte). Los subtítulos siempre quedan encima de todo.
- **Cuida la zona de movimiento**: si la persona se inclina, su cabeza entra a los paneles. Ahí solo cosas no críticas;
  textos clave, créditos, cifras y barras a la izquierda o arriba.
- Layout probado para alguien sentado a la derecha: panel alto a la izquierda (box `[36,140,600,880]`), bandas arriba
  (`[0,50,1080,470]`). Mide dónde cae la cara antes de diseñar (fotogramas con rejilla).
- Texto legible en celular: títulos 50–56 px, etiquetas ≥ 21 px; etiquetas largas no deben salirse del panel.
- **Nunca inventes cifras** que el invitado no dice. Datos de ejemplo → "Ejemplo ilustrativo". Si un número podría
  malinterpretarse (ej. "siempre salen distintos"), no lo pongas.
- Acredita al invitado con nombre y especialidad confirmados por el cliente.
- Cierre con logo + CTA (+ aviso legal / permiso de publicidad cuando se muestra o nombra el producto). Si el invitado
  habla hasta el último cuadro, agrega ~2 s de cuadro congelado para el cierre en vez de taparle las últimas palabras.
- Prueba cada animación nueva en un clip de 10–25 s antes del render completo (1–4 min vs. 15 min).
- Formato de animación y contrato: `engine/hf/compositions/components/gen-template.html`.

## 4. Errores que ya cometimos (no los repitas)

| Error | Causa | Solución |
|---|---|---|
| Subtítulos que no coincidían con la voz | Texto escrito a mano y tiempos repartidos parejo | Scribe palabra por palabra + verificación del final |
| Subtítulos que eran resúmenes (0/16 coincidían) | No se verificó antes de entregar | Nunca entregar sin la comparación automática |
| Whisper en inglés destrozó el español | Modelo solo inglés | Scribe (o Whisper multilingüe con `-l es` como respaldo) |
| Cortes con el entrevistador y frases a medias | Tiempos de Whisper inexactos | Corte por palabra con `--diarize` |
| Se cortaba la última palabra del gancho | Fin del tramo 0.5 s antes | Snap a palabras + escuchar inicio y final |
| Primeros segundos sin subtítulos | El título "silencia" subtítulos | `"quiet": false` en el título; CTA como motion, no `cta` |
| Tarjetas que se iban muy rápido | La plantilla ignora `duration` | Usar `end`; `master_transcript.json` con las palabras reales |
| Animación que desaparecía antes de tiempo | La plantilla no pasa la duración a la composición | `motion()` manda `vars.dur`; las composiciones la leen |
| Zooms que nunca se aplicaban | El campo es `punch`, no `punch_ins` | `punch` (y vacío si la persona va al frente) |
| Título diminuto en una línea | Líneas con "\n" | Separar con " / " |
| Subtítulos en desorden al reordenar tramos | Palabras en orden del original | `captions.py` ordena por tiempo del reel |
| Una palabra de fuera del corte en el subtítulo | Tolerancia de bordes | Solo cuenta si su audio entra en el tramo |
| Master corrupto (moov atom / errores NAL) | Dos ffmpeg escribiendo el mismo archivo | Un corte a la vez; verificar con `ffmpeg -v error -i x -f null -` |
| Cortes en 0 bytes, renders lentísimos | Cortes en paralelo compitiendo por VideoToolbox | Secuencial |
| Render atascado / timeout | Encoder de un solo proceso | `PRODUCER_ENABLE_CHUNKED_ENCODE=true` (ya en render_verify) |
| `uv_os_setpriority EACCES` | Render lanzado con `nohup` | Lanzarlo en segundo plano normal |
| Tanda que falla a la mitad | Script editado mientras corría | No editar scripts en ejecución |
| `CERTIFICATE_VERIFY_FAILED` | Python sin certificados | `curl` (scripts/isolate_voice.sh, scribe.sh) |
| Imagen incrustada rota | Reemplazo global de un número tocó el base64 | Cambios puntuales, nunca globales, en archivos con imágenes |
| Producto dibujado ≠ producto real | Ilustración propia | Foto real recortada del cliente |
| Gráficos tapando a la persona / persona tapando datos | Capas y layout | Persona al frente + datos fuera de su zona de movimiento |
| Gancho con cifras que el invitado no dijo | Afán de dramatizar | Solo cifras dichas; las de ejemplo, marcadas |
| Construir 3 reels a la vez | Prisa | Un reel a la vez, con plan aprobado |

## 5. Preguntas que siempre hay que hacer al cliente

- Nombre y especialidad del invitado, tal como deben aparecer.
- Nombres de producto y cómo se escriben (y cómo se pronuncian, para reconocerlos en la transcripción).
- Palabras dudosas que dos transcripciones oyen distinto: pregunta el minuto exacto.
- Si se puede reordenar el discurso para el gancho.
- Origen del B-roll: material propio, IA solo para escenas genéricas, o solo gráficos.
- Avisos legales o permisos de publicidad obligatorios.
