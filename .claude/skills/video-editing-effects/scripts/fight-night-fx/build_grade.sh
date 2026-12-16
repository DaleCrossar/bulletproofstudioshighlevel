#!/bin/bash
# Concatenate segments and apply the global B&W + viewfinder look.
set -e
cd "$(dirname "$0")"
ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy seg/concat.mp4

MONO=/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf
W=1080; H=1920; L=60; T=3; C="white@0.85"
# corner brackets (inset 60 px, 90 px arms)
HUD="drawbox=x=60:y=160:w=90:h=$T:c=$C:t=fill,drawbox=x=60:y=160:w=$T:h=90:c=$C:t=fill"
HUD="$HUD,drawbox=x=930:y=160:w=90:h=$T:c=$C:t=fill,drawbox=x=1017:y=160:w=$T:h=90:c=$C:t=fill"
HUD="$HUD,drawbox=x=60:y=1757:w=90:h=$T:c=$C:t=fill,drawbox=x=60:y=1670:w=$T:h=90:c=$C:t=fill"
HUD="$HUD,drawbox=x=930:y=1757:w=90:h=$T:c=$C:t=fill,drawbox=x=1017:y=1670:w=$T:h=90:c=$C:t=fill"
# crosshairs
for p in "300 520" "780 520"; do set -- $p
  HUD="$HUD,drawbox=x=$(($1-22)):y=$2:w=44:h=2:c=white@0.6:t=fill,drawbox=x=$1:y=$(($2-22)):w=2:h=44:c=white@0.6:t=fill"
done
# edge tick rulers
for i in $(seq 0 9); do y=$((760+i*40)); w=$(( i%5==0 ? 34 : 18 ))
  HUD="$HUD,drawbox=x=72:y=$y:w=$w:h=3:c=white@0.6:t=fill,drawbox=x=$((1008-w)):y=$y:w=$w:h=3:c=white@0.6:t=fill"
done
# data text
HUD="$HUD,drawtext=fontfile=$MONO:text='REC':fontsize=30:fontcolor=white@0.9:x=170:y=176"
HUD="$HUD,drawbox=x=140:y=184:w=18:h=18:c=white@0.9:t=fill:enable='lt(mod(t,1),0.5)'"
HUD="$HUD,drawtext=fontfile=$MONO:text='RIVALS // FN-11':fontsize=26:fontcolor=white@0.8:x=(w-tw)/2:y=180"
HUD="$HUD,drawtext=fontfile=$MONO:text='%{pts\\:hms}':fontsize=26:fontcolor=white@0.8:x=760:y=1716"
HUD="$HUD,drawtext=fontfile=$MONO:text='ISO 3200  1/500  F2.8':fontsize=24:fontcolor=white@0.7:x=110:y=1716"
HUD="$HUD,drawtext=fontfile=$MONO:text='TRK %{eif\\:mod(n*7919,9973)\\:d\\:4}':fontsize=24:fontcolor=white@0.7:x=1000-tw:y=1640"

ffmpeg -v error -y -i seg/concat.mp4 -vf \
 "hue=s=0,curves=master='0/0 0.18/0.04 0.5/0.5 0.82/0.96 1/1',eq=contrast=1.12,noise=alls=14:allf=t,vignette=PI/5,$HUD" \
 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -an seg/graded.mp4
echo done
