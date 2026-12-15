# Rivals fight night poster grades

Each poster applies the five sports-poster traits from the charles.unemployed reel (instagram.com/reel/DgqLQuhxpeJ):

1. **A strong camera angle.** The picks favour low angles, high angles and backlit shots.
2. **Motion blur on the background.** An AI person mask keeps the fighter sharp. The background gets either a directional blur or a zoom blur.
3. **One colour over the whole photo.** Each photo's brightness is mapped onto a three-step colour scale (shadow, mid-tone, highlight). The grade also adds an S-curve, a vignette and grain.
4. **Micrographics.** Corner registration marks, a spec table, a barcode, a side ruler and a ticker.
5. **One giant title.** On some posters the fighter is layered in front of the title for depth.

Each set has three things:
- `posters/`: the full poster treatment, 2160×2700 (4:5).
- `grades/`: the colour grade and background blur only, with no type.
- `contact-sheet.jpg`: all of the set's posters on one image.

## bib11: Battle In Belhaven 11

These come from `/Rivals/Battle In Belhaven-11/Fight Night/pics`. I picked them from a sample of 60 of the 902 photos.

| # | Look | Source | Title |
|---|------|--------|-------|
| 01 | Crimson | dale pics81 | CHAMP |
| 02 | Electric blue, zoom blur | lew pics11 | RIVALS (vertical) |
| 03 | Acid green | lew pics162 | WAR |
| 04 | Gold amber | lew pics42 | 11 |
| 05 | Neon magenta | lew pics312 | WALKOUT (vertical) |
| 06 | Cobalt, zoom blur | lew pics297 | PRIDE |
| 07 | Burnt orange | lew pics57 | VICTORY |
| 08 | Teal | lew pics342 | FOCUS |
| 09 | Ultraviolet, zoom blur | lew pics192 | CLINCH |
| 10 | Black & white, red title | lew pics867 | SHOWTIME |

## bib12: Battle In Belhaven 12

These come from `/Rivals/battle in belhaven 12/fight photos`. I picked them from a sample of 67 photos spread across all 14 subfolders. I only used adult bouts, so the junior fights are left out.

| # | Look | Source | Title |
|---|------|--------|-------|
| 11 | Cyanotype, zoom blur | Main event Marc / 153 of 170 | MAIN EVENT |
| 12 | Black & white, yellow title | Main event Marc / 84 of 170 | 12 |
| 13 | Tobacco sepia | Main event Marc / 46 of 170 | CORNER |
| 14 | Toxic yellow, zoom blur | Fight 7 Nathan brown / 82 of 90 | BELIEVE |
| 15 | Lava heat map (red to yellow) | Fight 7 Nathan brown / 64 of 90 | GRIT |
| 16 | Ice | fight 8 / 41 of 81 | GUARD UP |
| 17 | Emerald | Kyle Armstrong / 22 of 215 | READY |
| 18 | Risograph halftone (navy, pink, blue) | Pre show / 2 of 6 | LIVE |
| 19 | Bordeaux, zoom blur | Nathan / 21 of 204 | ENTER |
| 20 | Indigo night | Main event Marc / 119 of 170 | THE RING |

## Re-running

The script needs `pillow numpy opencv-python-headless rembg`.

```
python3 grade.py <raw_dir> <out_dir> bib11
python3 grade.py <raw_dir> <out_dir> bib12
```

In `<raw_dir>`, the source photos must use the file names in the script's `SETS` table. The bib12 names are renamed locally, for example `Marc_153of170.jpg`.

## Rivals Open 2 (posters 21–30)

Source: `/Rivals/Rivals open2/Photos/3. Adults` (305 photos; every 5th sampled).

| # | Look | Title | Frame |
|---|------|-------|-------|
| 21 | Coral | KICK | Rivals open (327 of 688) |
| 22 | Cobalt + gold | WINNER | Rivals open (398 of 688) |
| 23 | Mint | GRIN | Rivals open (212 of 688) |
| 24 | Rust | RIVALS | Rivals open (163 of 688) |
| 25 | Electric lilac | IMPACT | Rivals open (510 of 688) |
| 26 | Silver mono | RESPECT | Rivals open (559 of 688) |
| 27 | Scarlet | CHAMPIONS | Rivals open (635 of 688) |
| 28 | Steel cyan | STRIKE | Rivals open (200 of 688) |
| 29 | Brass | PRESSURE | Rivals open (675 of 688) |
| 30 | Olive | STILL | Rivals open (382 of 688) |

Re-run: `python3 grade.py <raw_dir> ro2 ro2` (raw files named `RO_<n>.jpg`).

## Battle In Belhaven 12 — action set (posters 31–35)

| # | Look | Title | Frame |
|---|------|-------|-------|
| 31 | Blood orange | SWING | Nathan 143 of 204 |
| 32 | Pacific | LOCKED IN | Fight 8, 25 of 81 |
| 33 | Hot pink | WAR | Fight 7, 46 of 90 |
| 34 | Crimson noir | CLINCH | Fight 7, 28 of 90 |
| 35 | Acid lime | HOOK | Nathan 62 of 204 |

Re-run: `python3 grade.py <raw12_dir> bib12-action bib12_action`.
