# Fight Night FX build (ffmpeg + numpy)

This pipeline recreates the snowboard-breakdown effect stack on fight footage. It
renders a 1080x1920, 25 fps Reel with a B&W viewfinder look and frame-synced
sound design.

Put the source clips in `raw/` next to the scripts (`lew6.mp4`, `lew7.mp4`,
`lew13.mp4`, `lew14.mp4`, `dale300.mp4`, `dale307.mp4`, `dale321.mp4`,
`dale327.mp4`). These are from Dropbox `/rivals fight night raw/rivals fights/`
(`lew ringside (N).MP4`, `dale ring side (N).MP4`). Then run:

```
python3 build_video.py   # renders each effect segment to seg/
bash build_grade.sh      # concat + B&W grade, grain, vignette, viewfinder overlay
python3 build_audio.py   # synthesized SFX + ringside audio -> seg/sound.wav
mkdir -p out && ffmpeg -i seg/graded.mp4 -i seg/sound.wav -filter_complex "[1:a]loudnorm=I=-14:TP=-1[a]" \
  -map 0:v -map "[a]" -c:v libx264 -crf 20 -c:a aac -b:a 256k -movflags +faststart out/rivals_fight_night_fx.mp4
bash build_breakdown.sh  # "FX Breakdown" numbered-list version -> out/rivals_fx_breakdown.mp4
```

| # | Effect | ffmpeg technique |
|---|---|---|
| 1 | Pixel Assemble (CC Ball Action style) | stepped `pixelize` 120→6 px over 0.76 s |
| 2 | Pixel Sort Melt | frame squashed to 10 px tall and re-stretched (vertical streaks), overlaid as a falling curtain |
| 3 | Hotspot Flare | `geq` gaussian bloom + horizontal streak, `blend=screen` |
| 4 | Mosaic Hit | `pixelize` 48→20 for 5 frames on the punch + white flash |
| 5 | Stretch Wipe | a 6 px row `crop`ped and scaled to full frame |
| 6 | Shake + Blur | oversized `crop` with decaying sin/cos jitter + `dblur` on hits |
| 7 | Speed Ramp | `trim` 3 parts, middle `minterpolate` ×3 + `setpts=3*PTS` |
| 8 | Impact Frame + Dust | 2-frame `negate` + flash + noise→threshold→`lagfun` trails |
| 9 | Minimax Smear | 7× horizontal `dilation` + `erosion`, pulsed blend + reticle |
| 10 | One Framers | 2-frame inserts, some inverted |
| 11 | Freeze Outline | still + `edgedetect` screen blend + slow push-in |
| 12 | Hyperspace Streaks (Particular style) | polar-hash `geq` streak field + `lagfun` |

Sound design (`build_audio.py`): a drone bed with a heartbeat intro, then a
120 BPM pulse. Every effect has a synced SFX: glitches, whooshes, risers,
reverse swells, sub-drop impacts, punches, shutter clicks, a tinnitus ring and
a boxing bell. There is a smash cut to silence before the finale. The real
ringside audio sits under it at -9 dB. Edit the event times in the script to
re-sync after a re-cut.
