#!/bin/bash
# scribe.sh <video-or-audio> <out_words.json> [offset_s] [--diarize]
# ElevenLabs Scribe, word timings, Spanish. Writes [{text,start,end,speaker_id}] shifted by offset_s
# (pass the start of the range you cut, so times match the source). --diarize separates interviewer from guest.
set -e
SRC="$1"; OUT="$2"; OFF="${3:-0}"; DIA=false; [ "$4" = "--diarize" ] && DIA=true
KEY=$(grep '^ELEVENLABS_API_KEY=' ~/.config/reels/.env | cut -d= -f2-)
TMP=$(mktemp -d)
ffmpeg -y -v error -i "$SRC" -vn -ac 1 -ar 16000 -b:a 64k "$TMP/a.mp3"
curl -sS --max-time 300 --retry 3 --retry-all-errors -o "$TMP/r.json" -w "scribe HTTP %{http_code}\n" \
  -X POST https://api.elevenlabs.io/v1/speech-to-text -H "xi-api-key: $KEY" \
  -F model_id=scribe_v1 -F language_code=spa -F timestamps_granularity=word -F tag_audio_events=false \
  -F diarize=$DIA $( $DIA && echo "-F num_speakers=2" ) -F "file=@$TMP/a.mp3;type=audio/mpeg"
python3 - "$TMP/r.json" "$OUT" "$OFF" <<'EOF'
import json, sys
r = json.load(open(sys.argv[1])); off = float(sys.argv[3])
if "words" not in r: sys.exit(f"Scribe error: {r}")
ws = [{"text": w["text"], "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3),
       **({"speaker_id": w["speaker_id"]} if "speaker_id" in w else {})} for w in r["words"] if w.get("type") == "word"]
json.dump(ws, open(sys.argv[2], "w"), ensure_ascii=False)
print(f"{len(ws)} words → {sys.argv[2]}")
EOF
rm -rf "$TMP"
