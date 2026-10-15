#!/bin/bash
# doc_front.sh <reel-folder>: puts the person back in front of the graphics.
# Person mask from master.mp4 (macOS Vision, cached as person_mask.mp4), composited over final.mp4.
# Captions stay on top: the mask fades out above the caption zone (y 1180–1260). Needs a render without punch-ins.
set -e
K="$(cd "$(dirname "$0")/.." && pwd)"; S="$K/scripts"
D="$1"; cd "$D"
if [ ! -s person_mask.mp4 ] || [ master.mp4 -nt person_mask.mp4 ]; then
  "$S/bin/personmask" master.mp4 540 960 2>personmask.log | \
    ffmpeg -y -v error -f rawvideo -pix_fmt gray -s 540x960 -r 30 -i - -c:v libx264 -crf 10 -pix_fmt yuv420p person_mask.mp4
fi
cp final.mp4 final_graphics.mp4
ffmpeg -y -v error -i final_graphics.mp4 -i master.mp4 -i person_mask.mp4 -filter_complex \
 "[2:v]scale=1080:1920:flags=bicubic,format=gray,lutyuv=y='clip((val-50)*1.35,0,255)',boxblur=2:1,geq=lum='lum(X,Y)*clip((1260-Y)/80,0,1)'[m];[1:v]format=rgba[mv];[mv][m]alphamerge[doc];[0:v][doc]overlay=format=auto:shortest=1,format=yuv420p[v]" \
 -map "[v]" -map 0:a -c:v libx264 -crf 17 -preset medium -c:a copy -movflags +faststart final.mp4
echo "person in front: $(ffprobe -v error -show_entries format=duration -of csv=p=0 final.mp4)s"
