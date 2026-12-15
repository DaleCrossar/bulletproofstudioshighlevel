#!/bin/bash
# Grade a video: look LUT (stages 03-07) -> masks/secondaries + finishing (08-09), frame-exact
# parallel chunks, original audio.
# usage: render_video.sh SRC LOOK.cube MASKS.json OUT.mp4 [W=1080] [H=1920] [CHUNKS=nproc]
set -e
SRC=$1; CUBE=$2; MASKS=$3; OUT=$4; W=${5:-1080}; H=${6:-1920}; N=${7:-$(nproc)}
SEC="$(cd "$(dirname "$0")" && pwd)/secondaries.py"
TMP=$(mktemp -d)
TOT=$(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of default=nw=1:nk=1 "$SRC")
FPS=$(ffprobe -v error -select_streams v -show_entries stream=r_frame_rate -of default=nw=1:nk=1 "$SRC")
for i in $(seq 0 $((N-1))); do
  ( ffmpeg -v error -i "$SRC" -vf "trim=start_frame=$((i*TOT/N)):end_frame=$(((i+1)*TOT/N)),setpts=PTS-STARTPTS,lut3d=$CUBE:interp=tetrahedral,scale=$W:$H:flags=lanczos" -f rawvideo -pix_fmt rgb24 - \
    | python3 "$SEC" stream $W $H --masks "$MASKS" \
    | ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s ${W}x$H -r $FPS -i - -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p "$TMP/seg_$i.mp4" ) &
done
wait
for i in $(seq 0 $((N-1))); do echo "file '$TMP/seg_$i.mp4'"; done > "$TMP/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/list.txt" -i "$SRC" -map 0:v -map 1:a:0? -c:v copy -c:a aac -b:a 192k "$OUT"
rm -rf "$TMP"; echo "wrote $OUT"
