#!/usr/bin/env python3
"""edit.json for ONE reel: real-word captions + motion cards tied to spoken words.
Copy to your project as build_edit.py (one branch per reel) and pass it to render_verify.sh as BUILD_EDIT.

Usage: python3 build_edit.py reel1"""
import json, sys
from pathlib import Path

SKILL = Path("~/.agents/skills/reel-editor").expanduser()
sys.path.insert(0, str(SKILL / "scripts"))
from captions import load_words, build_captions, write_master_transcript, make_at, motion

PROJECT = Path("~/reels/mi-proyecto").expanduser()
NAME = sys.argv[1]
REEL = PROJECT / NAME
SPEED = 1.15
spans = json.load(open(REEL / "edl.json"))["keep"]
raw_words = json.load(open(PROJECT / "words.json"))
SPEECH = round(sum(b - a for a, b in spans) / SPEED, 2)
TAIL = {"reel1": 2.2}.get(NAME, 0.0)    # seconds of frozen last frame added after the cut (room for the closing card)
DUR = round(SPEECH + TAIL, 2)

# Words the client confirmed by ear (source start time → text), and brand names the transcription hears wrong.
TEXT_FIXES_AT = {}                      # e.g. {225.26: "año."}
DISPLAY_FIXES = {}                      # e.g. {"Gúgel": "Google"}

words = load_words(raw_words, spans, SPEED, TEXT_FIXES_AT)
write_master_transcript(words, REEL / "master_transcript.json")
captions = build_captions(words, DUR, DISPLAY_FIXES)
at = make_at(words)                     # at("palabra", tiempo_fuente) → second in the reel when it is said

# Layout for a person sitting on the right: tall panel on the left, bands on top. Keep key content out of the
# zone the person leans into (panel x > ~440 px, y > ~560 px) — they are composited in front of the graphics.
PANEL = [36, 140, 600, 880]
BAND = [0, 50, 1080, 470]
M = lambda name, a, b, box, images=None, **v: motion(name, a, b, box, DUR, images, **v)

if NAME == "reel1":
    cards = [
        # Hook: the audience's question, resolved when the guest answers.
        # M("gen-question", 0.0, at("palabra_que_cierra_el_gancho") - 0.05, BAND,
        #   line1="¿Pregunta del público,", line2="parte resaltada?", answer="Sí, todos", answerAt=at("todos")),
        # A guide built step by step as the guest says each case.
        # M("gen-steps", at("primer_caso"), SPEECH + 0.15, PANEL, kicker="¿Cada cuánto?", title="Según tu caso",
        #   sub="Dr. Nombre · Especialidad", rows="Caso 1|Frecuencia 1|1;Caso 2|Frecuencia 2|3",
        #   r1=0.3, r2=at("segundo_caso") - at("primer_caso")),
        # Closing card over the frozen tail: logo + CTA (+ legal line when the product is shown or named).
        # M("gen-outro", SPEECH + 0.15, DUR, [0, 60, 1080, 470], images=["logo-white.png", "producto.png"],
        #   cta="Conoce la marca", note="Permiso de publicidad ..."),
    ]
else:
    raise SystemExit(f"no branch for {NAME}")

(REEL / "edit.json").write_text(json.dumps({"captions": captions, "cards": cards, "punch": []}, ensure_ascii=False, indent=1))
print(f"{NAME}: {DUR}s, {len(captions)} captions, {len(cards)} cards")
for c in captions:
    print(f"  {c['start']:6.2f}–{c['end']:6.2f} ({c['end'] - c['start']:.2f})  " + " ".join(("*" + w["text"] + "*") if w["accent"] else w["text"] for w in c["words"]))
