#!/bin/bash
# "FX Breakdown" version: numbered list fills in as each effect appears (format from the stproductions_co reel).
set -e
cd "$(dirname "$0")"
B=/usr/share/fonts/opentype/inter/Inter-Bold.otf
XB=/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf
# name|reveal time
items=("Pixel Assemble|0.0" "Pixel Sort Melt|3.3" "Hotspot Flare|3.8" "Mosaic Hit|5.62" "Stretch Wipe|6.8" "Shake + Blur|7.29"
       "Speed Ramp|9.77" "Impact Frame + Dust|10.22" "Minimax Smear|11.44" "One Framers|13.0" "Freeze Outline|15.92" "Hyperspace Streaks|17.2")
F="drawtext=fontfile=$XB:text='FX Breakdown':fontsize=58:fontcolor=white:x=(w-tw)/2:y=60"
F="$F,drawbox=x=(iw-420)/2:y=136:w=420:h=4:c=white:t=fill"
for i in $(seq 0 11); do
  name="${items[$i]%%|*}"; at="${items[$i]##*|}"
  col=$((i/6)); row=$((i%6)); x=$((70+col*500)); y=$((180+row*62)); n=$((i+1))
  F="$F,drawtext=fontfile=$XB:text='$n.':fontsize=40:fontcolor=white:x=$x:y=$y"
  F="$F,drawtext=fontfile=$B:text='$name':fontsize=36:fontcolor=white:x=$((x+62)):y=$((y+3)):enable='gte(t,$at)'"
  # brief highlight bar when the effect lands
  F="$F,drawbox=x=$((x-12)):y=$((y-6)):w=470:h=56:c=white@0.18:t=fill:enable='between(t,$at,$at+0.5)'"
done
F="$F,drawtext=fontfile=$B:text='Rivals Fight Night  |  Bulletproof Studios':fontsize=34:fontcolor=white:x=(w-tw)/2:y=1840"
ffmpeg -v error -y -f lavfi -i "gradients=s=1080x1920:c0=0x0a0a0a:c1=0x2a2a2a:x0=0:y0=0:x1=0:y1=1920:d=20.4:r=25" \
  -i seg/graded.mp4 -i seg/sound.wav -filter_complex \
  "[0:v]$F[bg];[1:v]scale=688:1224,pad=696:1232:4:4:color=white[v];[bg][v]overlay=(W-w)/2:578:shortest=1,format=yuv420p[o];[2:a]loudnorm=I=-14:TP=-1:LRA=11[a]" \
  -map "[o]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest out/rivals_fx_breakdown.mp4
echo done
