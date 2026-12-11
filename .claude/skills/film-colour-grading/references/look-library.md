# Look library

All looks are presets in `scripts/grade.py`. They are original interpretations, not GR
Color files.

## Decision table

| Scene / lighting | Stock | Print | Notes |
|------------------|-------|-------|-------|
| Night exterior, neon, streetlights | kodak-500t or kodak-200t | print-o3 | Push halation on practicals; 200T if you want cooler/crisper |
| Interiors, candles, tungsten, restaurants | kodak-500t | print-o2 | Warm, forgiving; keep skin protected from orange overload |
| Golden hour, outdoor portraits | kodak-250d | print-o2 | Warm highs, soft blacks |
| Bright daylight, travel, architecture | kodak-50d | print-o1 | Crisp, saturated, minimal grain |
| Overcast, moody exteriors | kodak-250d | print-o3 | Density on greens/blues, teal shadows |
| "His signature" all-rounder | gr-cinema | built in | Start here, then adjust |
| Real estate / property interiors | kodak-250d at --mix 0.6 | print-o1 | Keep whites clean (white ≥ 0.97), low grain, no heavy vignette |

## Look notes

- **gr-cinema**: warm, dense highlights; teal-leaning shadows; olive greens; cyan
  skies; density 0.45; soft black (0.035); halation 0.18; fine grain.
- **kodak-500t**: strongest crossover (0.5), lifted blacks, heavier grain and
  halation, desaturated shadows.
- **kodak-250d**: gentle crossover, natural, light grain.
- **kodak-50d**: highest saturation and contrast, near-neutral balance, cleanest.
- **kodak-200t**: cooler than 500T, strong cyan in shadows.
- **print-o1 / o2 / o3**: neutral / warm-dense / punchy-cool print curves. They can be
  layered after a stock: grade with the stock, then grade the result with
  `--look print-oX --set grain=0 halation=0`.

## Parameter cheat sheet
| Want | Change |
|------|--------|
| More "filmic weight" | `density` up (0.3–0.7), `hue.<colour>[2]` up |
| Cleaner whites | `white=0.98`, `high_tint=[0.006,0.002,-0.006]`, `sat_high_roll` up |
| Moodier shadows | `black=0.05`, `shadow_tint=[-0.02,0.006,0.026]`, `sat_shadow_roll=0.5` |
| Less orange skin | `skin_pull=0.5`, `temp` down, `hue.red=[6,0.95,0.2]` |
| Punchier | `contrast=1.35–1.45`, `pivot=0.45` |
| Softer, nostalgic | `contrast=1.1`, `black=0.06`, `white=0.94`, `grain=0.04` |

## Saved look files (`looks/`)
- **talking-head-interior.json**: dark studio with warm tungsten practicals, for
  Rec.709 talking heads. Built on gr-cinema with healthier orange skin (`skin_pull` 0.55),
  density 0.55, warm highs and teal-grey shadows. First tested on the Forever Strong
  7 Dec reel clips.
  Video: `grade.py lut th.cube --look-file looks/talking-head-interior.json --size 65`, then
  `ffmpeg -i in.mov -vf "lut3d=th.cube:interp=tetrahedral,vignette=angle=0.42,noise=c0s=5:c0f=t" ...`
