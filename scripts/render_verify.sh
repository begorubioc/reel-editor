#!/bin/bash
# render_verify.sh reel2 reel3 ... — build, render, QA, Scribe-check captions against final audio, contact sheet.
K="$(cd "$(dirname "$0")/.." && pwd)"; S="$K/scripts"
SKILL=$S
KEY=$(grep '^ELEVENLABS_API_KEY=' ~/.config/reels/.env | cut -d= -f2-)
for r in "$@"; do
  D="${REELS_PROJECT:?set REELS_PROJECT to the project folder}/$r"
  echo "=================== $r"
  if [ -z "$VERIFY_ONLY" ]; then
  python3 "${BUILD_EDIT:?set BUILD_EDIT to the project edit builder}" $r | head -1
  python3 $SKILL/build_reel.py $D 2>&1 | tail -1
  (cd $D && PRODUCER_ENABLE_CHUNKED_ENCODE=true FFMPEG_ENCODE_TIMEOUT_MS=3600000 REEL_PREVIEW=1 bash $SKILL/render.sh . > render.log 2>&1) || { echo "RENDER FAILED"; tail -5 $D/render.log; continue; }
  bash "$S/doc_front.sh" $D || { echo "DOC FRONT FAILED"; continue; }
  fi
  (cd $D && python3 $SKILL/qa.py . 2>&1 | grep -E "length|loudness|PASS|FAIL")
  echo "decode errors: $(ffmpeg -v error -i $D/final.mp4 -f null - 2>&1 | wc -l | tr -d ' ')"
  ffmpeg -y -v error -i $D/final.mp4 -vn -ac 1 -ar 16000 -b:a 64k $D/scribe_final.mp3
  curl -sS --max-time 240 --retry 3 --retry-all-errors -o $D/scribe_final.json -w "scribe HTTP %{http_code}\n" -X POST https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: $KEY" \
    -F model_id=scribe_v1 -F language_code=spa -F timestamps_granularity=word -F tag_audio_events=false -F "file=@$D/scribe_final.mp3;type=audio/mpeg"
  (cd $D && python3 - <<'EOF'
import json, re
def n(s): return re.sub(r"[^\wáéíóúñü]", "", s.lower())
# Spoken forms of brand words the transcription writes differently, e.g. {"google": {"gugel", "gúgel"}}.
ALIAS = {}
fw = [w for w in json.load(open("scribe_final.json"))["words"] if w.get("type") == "word"]
caps = json.load(open("edit.json"))["captions"]
shown = set(int(x) for x in re.findall(r'id="c(\d+)" class="cap"', open("proj/index.html").read()))
heard_all = lambda c: [n(h["text"]) for h in fw if c["start"] - 0.1 <= h["start"] < c["end"] + 0.05]
bad = []
for c in caps:
    heard = heard_all(c)
    miss = [w["text"] for w in c["words"]
            if n(w["text"]) not in heard and not any(n(w["text"]) in v and any(h in v or "tracks" in h for h in heard) for v in ALIAS.values())]
    if miss: bad.append((c, miss, heard))
print(f"subtítulos en pantalla: {len(shown)}/{len(caps)}; no coinciden con la voz: {len(bad)}")
for c, miss, heard in bad: print(f"   {c['start']:.2f} '{' '.join(w['text'] for w in c['words'])}' falta {miss} | se oye {heard}")
EOF
  )
  for t in 1.5 12 25 38 50; do ffmpeg -v error -y -ss $t -i $D/final.mp4 -frames:v 1 -vf scale=216:384 /tmp/reel_${r}_$t.png; done
  ffmpeg -v error -y -i /tmp/reel_${r}_1.5.png -i /tmp/reel_${r}_12.png -i /tmp/reel_${r}_25.png -i /tmp/reel_${r}_38.png -i /tmp/reel_${r}_50.png -filter_complex hstack=5 /tmp/reel_${r}_sheet.png
  echo "sheet: /tmp/reel_${r}_sheet.png"
done
