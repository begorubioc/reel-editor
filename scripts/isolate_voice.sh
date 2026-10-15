#!/bin/bash
# isolate_voice.sh <video-or-audio> <out.wav> [start_s] [end_s]
# ElevenLabs Voice Isolator on (a range of) the source, padded back onto the source timeline so EDL times still match.
# Uses curl, not Python: python.org Python on this Mac has no SSL certificates (CERTIFICATE_VERIFY_FAILED).
set -e
SRC="$1"; OUT="$2"; A="${3:-0}"; B="$4"
KEY=$(grep '^ELEVENLABS_API_KEY=' ~/.config/reels/.env | cut -d= -f2-)
TMP=$(mktemp -d)
ffmpeg -y -v error -ss "$A" ${B:+-to "$B"} -i "$SRC" -vn -ac 1 -ar 44100 -c:a pcm_s16le "$TMP/in.wav"
code=$(curl -sS --max-time 600 --retry 2 -o "$TMP/iso.mp3" -w "%{http_code}" -X POST https://api.elevenlabs.io/v1/audio-isolation \
  -H "xi-api-key: $KEY" -F "audio=@$TMP/in.wav;type=audio/wav")
[ "$code" = "200" ] || { echo "Voice Isolator HTTP $code: $(head -c 300 "$TMP/iso.mp3")"; exit 1; }
MS=$(python3 -c "print(int(float('$A')*1000))")
ffmpeg -y -v error -i "$TMP/iso.mp3" -af "adelay=${MS}:all=1,aresample=48000" -ac 1 -c:a pcm_s16le "$OUT"
rm -rf "$TMP"
echo "isolated voice → $OUT (aligned to the source timeline from ${A}s)"
