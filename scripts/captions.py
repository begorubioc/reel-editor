#!/usr/bin/env python3
"""Caption engine: Scribe word timings + an EDL → captions on the reel's own timeline.

Rules (learned the hard way, see references/method.md):
  - captions are the real spoken words, never summaries;
  - fillers, cut-off words ("glucom--") and stutters ("en el, en el") are dropped;
  - a caption breaks at punctuation, a pause > 0.3 s, a jump to another part of the source, or 4 words / 24 chars;
  - it never ends on a function word ("de", "la", "que"...), never joins two sentences or two distant cuts;
  - nothing stays on screen under 0.45 s.
Used by templates/build_edit.py — import it, don't copy it."""
import json, re
from pathlib import Path

FUNC_ES = {"de", "la", "el", "los", "las", "un", "una", "unos", "que", "y", "o", "en", "a", "con", "por", "tu", "su", "se",
           "te", "mi", "lo", "del", "al", "si", "cómo", "es", "está", "están", "más", "ya", "cuando", "porque", "ante", "ese", "esa"}
STOP_ES = FUNC_ES | {"no", "sí", "hay", "veces", "tú", "yo", "creo", "eso", "esto", "estos", "esas", "muy", "pues", "ahora",
                     "entonces", "bueno", "justamente", "tienen", "tiene", "tienes", "vez", "sea", "estás", "puedes", "nosotros"}
FILLERS_ES = {"eh", "este", "em", "mmm", "ehm"}


def n(s):
    return re.sub(r"[^\wáéíóúñü]", "", s.lower())


def to_reel(t, spans, speed):
    """Source time → reel time (EDL + speed). Words starting up to 0.08 s before a cut snap to its start."""
    cum = 0.0
    for a, b in spans:
        if a - 0.08 <= t <= b: return round((cum + max(t, a) - a) / speed, 3)
        cum += b - a
    return None


def load_words(raw_words, spans, speed, text_fixes_at=None):
    """Words inside the cut, in reel order. text_fixes_at = {source_start: "corrected word"} for words the client confirmed."""
    fixes = text_fixes_at or {}
    words = []
    for w in raw_words:
        s = to_reel(w["start"], spans, speed)
        if s is None: continue
        # a word that starts just before a cut only counts if some of its audio is inside the cut
        if not any(a - 0.08 <= w["start"] <= b and w["end"] > a + 0.03 for a, b in spans): continue
        k = next(i for i, (a, b) in enumerate(spans) if a - 0.08 <= w["start"] <= b)
        e = to_reel(min(w["end"], spans[k][1]), spans, speed)
        words.append({"text": fixes.get(w["start"], w["text"]), "start": s, "end": e, "raw": w["start"], "span": k})
    words.sort(key=lambda w: w["start"])
    jump = [0]
    for k in range(1, len(spans)):
        jump.append(jump[-1] + (1 if abs(spans[k][0] - spans[k - 1][1]) > 3.0 else 0))
    for w in words: w["seg"] = jump[w["span"]]
    return words


def write_master_transcript(words, path):
    """The template times card exits from master_transcript.json: give it the real words."""
    Path(path).write_text(json.dumps([{k: w[k] for k in ("text", "start", "end")} for w in words], ensure_ascii=False))


def make_at(words):
    def at(word, after=0.0):
        """Reel time of the spoken `word` closest after source time `after`."""
        hits = [w for w in words if w["raw"] >= after and n(w["text"]) == n(word)]
        if hits: return min(hits, key=lambda w: w["raw"])["start"]
        raise SystemExit(f"'{word}' after {after}s is not in the cut")
    return at


def build_captions(words, dur, display_fixes=None, fillers=FILLERS_ES, func=FUNC_ES, stop=STOP_ES):
    """display_fixes = {"Gúgel": "Google"}: brand names the transcription hears wrong."""
    fx = display_fixes or {}

    def display(t):
        core = t.rstrip(".,?!»")
        return fx[core] + t[len(core):] if core in fx else t

    toks = [w for w in words if n(w["text"]) not in fillers and not w["text"].rstrip(",").endswith("-")]
    changed = True
    while changed:
        changed = False
        for i in range(len(toks) - 1):
            if i + 3 < len(toks) and n(toks[i]["text"]) == n(toks[i + 2]["text"]) and n(toks[i + 1]["text"]) == n(toks[i + 3]["text"]):
                del toks[i:i + 2]; changed = True; break
            if n(toks[i]["text"]) == n(toks[i + 1]["text"]):
                del toks[i]; changed = True; break

    phrases, cur = [], []
    for i, w in enumerate(toks):
        cur.append(w)
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if not nxt: phrases.append(cur); break
        chars = sum(len(display(x["text"])) + 1 for x in cur)
        punct = re.search(r"[.?!,;»]$", w["text"])
        pause = (nxt["start"] - w["end"] > 0.3 or nxt["seg"] != w["seg"]
                 or (nxt["span"] != w["span"] and nxt["text"][:1].isupper()))
        full = len(cur) >= 4 or chars + len(display(nxt["text"])) > 24
        if punct or pause or full:
            if not punct and len(cur) > 1 and n(cur[-1]["text"]) in func:
                carry = cur.pop(); phrases.append(cur); cur = [carry]
            else:
                phrases.append(cur); cur = []

    def joinable(a, b, words_max, chars_max):
        if a[-1]["seg"] != b[0]["seg"]: return False
        if a[-1]["span"] != b[0]["span"] and b[0]["text"][:1].isupper(): return False
        return len(a) + len(b) <= words_max and sum(len(display(x["text"])) + 1 for x in a + b) <= chars_max
    sent_end = lambda ph: bool(re.search(r"[.?!»]$", ph[-1]["text"]))

    merged, i = [], 0
    while i < len(phrases):
        ph = phrases[i]
        if len(ph) == 1:
            back = merged and not sent_end(merged[-1]) and joinable(merged[-1], ph, 5, 28)
            fwd = i + 1 < len(phrases) and not sent_end(ph) and joinable(ph, phrases[i + 1], 5, 28)
            if re.search(r"[.?!,»]$", ph[0]["text"]) and back: merged[-1] += ph; i += 1; continue
            if fwd: phrases[i + 1] = ph + phrases[i + 1]; i += 1; continue
            if back: merged[-1] += ph; i += 1; continue
        merged.append(ph); i += 1

    for k in range(len(merged) - 1):
        while len(merged[k]) > 1 and n(merged[k][-1]["text"]) in func and not re.search(r"[.?!]$", merged[k][-1]["text"]):
            merged[k + 1].insert(0, merged[k].pop())

    def on_screen(k):
        nxt = merged[k + 1][0]["start"] if k + 1 < len(merged) else dur
        return nxt - merged[k][0]["start"]
    k = 0
    while k < len(merged):
        if on_screen(k) < 0.45 and len(merged) > 1:
            if k + 1 < len(merged) and not sent_end(merged[k]) and joinable(merged[k], merged[k + 1], 7, 32):
                merged[k + 1] = merged[k] + merged[k + 1]; del merged[k]; continue
            if k > 0 and not sent_end(merged[k - 1]) and joinable(merged[k - 1], merged[k], 7, 32):
                merged[k - 1] += merged[k]; del merged[k]; k -= 1; continue
        k += 1

    captions = []
    for k, ph in enumerate(merged):
        nxt = merged[k + 1][0]["start"] if k + 1 < len(merged) else dur
        end = nxt if nxt - ph[-1]["end"] < 0.6 else ph[-1]["end"] + 0.25
        shown = [re.sub(r"[.,;:«»]+", "", display(w["text"])).replace("--", "") for w in ph]
        content = [(len(t.strip("¿?")), j) for j, t in enumerate(shown) if n(t) not in stop and len(t.strip("¿?")) >= 6]
        acc = max(content)[1] if content and len(ph) >= 2 else -1
        captions.append({"start": round(ph[0]["start"], 3), "end": round(min(end, dur), 3),
                         "words": [{"text": t, "t": w["start"], "accent": j == acc} for j, (t, w) in enumerate(zip(shown, ph))]})
    return captions


def motion(name, a, b, box, dur_total, images=None, **vars_):
    """A HyperFrames motion card. Passes the real card length as `dur` (the template doesn't tell compositions)."""
    b = min(b, dur_total)
    vars_["dur"] = b - a
    card = {"type": "motion", "name": name, "start": round(a, 2), "end": round(b, 2), "box": box,
            "vars": {k: round(v, 2) if isinstance(v, float) else v for k, v in vars_.items()}}
    if images: card["images"] = images
    return card
