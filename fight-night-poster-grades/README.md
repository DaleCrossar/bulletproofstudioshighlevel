# Fight Night poster grades: Rivals, Battle In Belhaven 11

These 10 photos come from `/Rivals/Battle In Belhaven-11/Fight Night/pics` on Dropbox. I looked through a sample of 60 of the 902 photos and picked these. Each one is graded with the five sports-poster traits from the reel by charles.unemployed (instagram.com/reel/DgqLQuhxpeJ):

1. **A strong camera angle.** The picks favour low and high angles: overhead light, the hand raise, a back shot.
2. **Motion blur on the background.** An AI person mask keeps the fighter sharp. The background gets either a directional blur or a zoom blur.
3. **One colour over the whole photo.** Each photo's brightness is mapped onto a three-step colour scale (shadow, mid-tone, highlight). The grade also adds an S-curve, a vignette and grain.
4. **Micrographics.** Corner registration marks, a spec table, a barcode, a side ruler and a ticker.
5. **One giant title.** On several posters the fighter is layered in front of the title for depth.

| # | Look | Source | Title |
|---|------|--------|-------|
| 01 | Crimson | dale pics81 | CHAMP |
| 02 | Electric blue (zoom blur) | lew pics11 | RIVALS (vertical) |
| 03 | Acid green | lew pics162 | WAR |
| 04 | Gold amber | lew pics42 | 11 |
| 05 | Neon magenta | lew pics312 | WALKOUT (vertical) |
| 06 | Cobalt (zoom blur) | lew pics297 | PRIDE |
| 07 | Burnt orange | lew pics57 | VICTORY |
| 08 | Teal | lew pics342 | FOCUS |
| 09 | Ultraviolet (zoom blur) | lew pics192 | CLINCH |
| 10 | Black & white, red title | lew pics867 | SHOWTIME |

- `grades/`: the colour grade and background blur only, with no type. Use these as clean social posts.
- `posters/`: the full poster treatment, 2160×2700 (4:5).
- `grade.py`: the script that makes both. Run `python3 grade.py <raw_dir> <out_dir>`. It needs `pillow numpy opencv-python-headless rembg`.
