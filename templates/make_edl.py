#!/usr/bin/env python3
"""Word-level cut for ONE reel. Copy to your project as make_edl_reelN.py and fill SPANS.

Each span is (start of its first word, start of its last word) in SOURCE seconds, read from the Scribe words file.
The cut opens 0.06 s before the first word and closes 0.10 s after the last, never biting into a neighbouring word.
Remove stutters by splitting a sentence into two spans. Spans may be reordered (strongest hook first).
`until=t` ends a span at the last word before source time t.

Usage: python3 make_edl_reelN.py   → writes <PROJECT>/<REEL>/edl.json and prints the text of every span to check."""
import json
from pathlib import Path

PROJECT = Path("~/reels/mi-proyecto").expanduser()     # folder with raw.MOV, voice_iso.wav and the words file
REEL = "reel1"
WORDS = PROJECT / "words.json"                          # from scripts/scribe.sh (source timeline)
SOURCE, AUDIO = "../raw.MOV", "../voice_iso.wav"        # relative to the reel folder
SPEED = 1.15
MAX_SECONDS = 57.5                                      # leave room for a closing card under 60 s

ws = json.load(open(WORDS))
starts = [w["start"] for w in ws]

def idx(t):
    k = min(range(len(ws)), key=lambda i: abs(starts[i] - t))
    if abs(starts[k] - t) > 0.02: raise SystemExit(f"no word starts at {t} — copy the exact start from the words file")
    return k

def last_before(t):
    return max(i for i, s in enumerate(starts) if s < t - 0.01)

def span(a, b=None, until=None):
    i = idx(a)
    j = idx(b) if b is not None else last_before(until)
    lo = ws[i]["start"] - 0.06
    if i > 0: lo = max(lo, ws[i - 1]["end"] + 0.02)
    hi = ws[j]["end"] + 0.10
    if j + 1 < len(ws): hi = min(hi, ws[j + 1]["start"] - 0.02)
    who = {w.get("speaker_id") for w in ws[i:j + 1]}
    return [round(lo, 3), round(hi, 3)], " ".join(w["text"] for w in ws[i:j + 1]), who

SPANS = [
    # span(12.34, 18.90),        # gancho: "..."
    # span(40.10, until=47.00),  # "..."
]

if not SPANS: raise SystemExit("fill SPANS with word start times from the words file")
keep = [s for s, _, _ in SPANS]
raw = sum(b - a for a, b in keep)
for (a, b), text, who in SPANS: print(f"[{a:7.2f}–{b:7.2f}] {sorted(x for x in who if x)} {text}")
print(f"{raw:.1f}s source → {raw / SPEED:.1f}s reel")
if raw / SPEED > MAX_SECONDS: raise SystemExit("too long: trim a span")
(PROJECT / REEL).mkdir(parents=True, exist_ok=True)
(PROJECT / REEL / "edl.json").write_text(json.dumps({"source": SOURCE, "audio": AUDIO, "keep": keep}, indent=1))
