#!/usr/bin/env python3
"""Cut reel from edl.json, speed up, scale to 9:16, replace audio, convert HDR→SDR inline."""
import json, subprocess, sys
from pathlib import Path

reel = Path(sys.argv[1])
edl = json.load(open(reel / "edl.json"))
spans = edl["keep"]
# Support relative paths like ../raw.MOV
src_path = edl["source"]
if src_path.startswith(".."):
    src = (reel / src_path).resolve()
else:
    src = reel / src_path
audio_path = edl.get("audio", "voice.wav")
if audio_path.startswith(".."):
    audio = (reel / audio_path).resolve()
else:
    audio = reel / audio_path
out = reel / "master.mp4"

speed = 1.15
w, h = 1080, 1920
FADE = 0.012
n = len(spans)

vp, ap = [], []
for k, (a, b) in enumerate(spans):
    vp.append(f"[0:v]trim=start={a}:end={b},setpts=PTS-STARTPTS[v{k}]")
    dur = b - a
    ap.append(
        f"[1:a]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,"
        f"afade=t=in:d={FADE},"
        f"afade=t=out:st={max(dur - FADE, 0):.3f}:d={FADE}[a{k}]"
    )

vconcat_in = "".join(f"[v{k}]" for k in range(n))
aconcat_in = "".join(f"[a{k}]" for k in range(n))
# Include HDR→SDR colorspace conversion inline
post = (f"colorspace=all=bt709:iall=bt2020:fast=1,"
        f"setpts=PTS/{speed},"
        f"scale={w}:{h}:force_original_aspect_ratio=increase,"
        f"crop={w}:{h},fps=30[vout]")

fc = ";".join(vp + ap)
fc += f";{vconcat_in}concat=n={n}:v=1:a=0[vcat]"
fc += f";{aconcat_in}concat=n={n}:v=0:a=1[acat]"
fc += f";[vcat]{post}"
fc += f";[acat]atempo={speed},highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]"

dur = sum(b - a for a, b in spans)
print(f"Cutting {n} spans, {dur:.1f}s → {dur/speed:.1f}s at {speed}x", flush=True)
if dur / speed > 60:
    print(f"⚠️  {dur/speed:.0f}s — over 60s, consider trimming more")

cmd = [
    "ffmpeg", "-y", "-v", "error", "-stats",
    "-i", str(src),
    "-i", str(audio),
    "-filter_complex", fc,
    "-map", "[vout]", "-map", "[aout]",
    "-c:v", "h264_videotoolbox", "-b:v", "12M",
    "-pix_fmt", "yuv420p",
    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
    "-c:a", "aac", "-b:a", "256k",
    "-movflags", "+faststart",
    str(out)
]

subprocess.run(cmd, check=True)
print(f"✅ {out}")
