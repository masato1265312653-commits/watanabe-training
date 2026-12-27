#!/bin/bash
# usage: segment.sh SRC CARD.png START DURATION OUT.mp4 [nofade] [blur]
set -euo pipefail
src=$1 card=$2 start=$3 dur=$4 out=$5; shift 5
hdr="" blur="" fade=",fade=in:st=0:d=0.2:alpha=1"
for o in "$@"; do case $o in nofade) fade="";; blur) blur=",gblur=sigma=18";; esac; done
if ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$src" | grep -q arib-std-b67; then
  hdr="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
fi
ffmpeg -v error -y -threads 2 -ss "$start" -t "$dur" -i "$src" -loop 1 -t "$dur" -framerate 30 -i "$card" \
  -f lavfi -t "$dur" -i anullsrc=r=48000:cl=stereo -filter_complex \
  "[0:v]${hdr}scale=1080:1920:flags=lanczos,fps=30,setsar=1,eq=saturation=1.08:contrast=1.03${blur}[v];[1:v]format=rgba${fade}[o];[v][o]overlay=shortest=1,format=yuv420p[x]" \
  -map "[x]" -map 2:a -c:v libx264 -preset veryfast -crf 18 -r 30 -video_track_timescale 30000 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 128k -shortest "$out"
