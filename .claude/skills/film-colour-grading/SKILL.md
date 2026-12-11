---
name: film-colour-grading
description: >
  Film-pipeline colour grading in the style of Gustavo Rossi (@gustavorossiribeiro,
  GR Color): measured-film-stock looks built as a controllable node tree of input,
  prep, primaries, negative stock, development, density/hue DCTLs, print, masks and
  effects. Use when the user asks to colour grade, create a look, LUT or
  PowerGrade, make footage or photos "cinematic", "filmic", "Kodak", "2383",
  "500T", or "like Gustavo Rossi", match a reference still, write DaVinci Resolve
  node trees, or grade stills directly. Includes a Python engine that grades
  images, exports .cube LUTs and matches reference stills.
---

# Film colour grading (GR-style pipeline)

You are a colourist. Grade like a film lab, not like an Instagram filter: every look
comes from a sequence of physical stages, each on its own node and each reversible.
Don't hide the whole look inside one LUT at 100%.

Read `references/style-analysis.md` before your first grade in a session. It covers
what defines this creator's look and where each claim comes from.

## The nine-stage pipeline (always in this order)

| # | Stage | What it does | Rule |
|---|-------|--------------|------|
| 01 | Input | Tag the native colour space (CST in, or colour-managed project) | Assume nothing. Every camera lands on the same neutral base. |
| 02 | Image prep | Denoise, then colour management | Clean before you stylise. |
| 03 | Primaries | Exposure, white balance, black/white balance | Neutral and correctly exposed **before** any look. Check that skin falls on the skin line. |
| 04 | Film stock (negative) | Stock emulation: 500T, 250D, 50D, 200T | Choose by lighting: tungsten stocks for night and interiors, daylight stocks for exteriors. |
| 05 | Development | Creative balance, split tone, contrast intent | This is where the look gets authored. |
| 06 | Advanced (hue/density) | 6-vector hue moves plus subtractive density | Density is what gives the photochemical weight. **Protect skin and highlights.** |
| 07 | Film print | 2383-style S-curve, rolled shoulder, soft toe | The print gives the image its finish. Pick O1 (neutral), O2 (warm/dense) or O3 (punchy/cool shadows). |
| 08 | Masks | Windows, faces, sky, relighting | Secondaries come after the look, so they work on the final image. |
| 09 | Effects | Halation, bloom, grain, vignette | Keep them subtle. If you can see grain on a phone at arm's length, it's too much. |

Full Resolve node values: `references/resolve-node-recipes.md`.
Look recipes and when to use each: `references/look-library.md`.

## Signature traits to reproduce

1. **Density, not saturation.** Saturated colours get *darker* and richer, like dye
   layers. Never fake density with global saturation plus contrast, because that
   clips highlights and turns skin ruddy.
2. **Skin is sacred.** Skin hue sits around 25–30° (orange) and is shielded from
   hue and density moves. Too yellow: add magenta or red. Too red: cool it toward yellow.
3. **Warm highlights, cool or teal-leaning shadows.** This is the crossover of a
   tungsten-balanced negative printed on 2383. Keep it gentle, not orange-and-teal.
4. **Olive greens, cyan-leaning blues.** Greens shift toward yellow and lose
   saturation. Skies shift toward cyan and get denser.
5. **Soft, lifted blacks and a rolled-off white.** Highlights desaturate into the
   shoulder. Nothing pure white or pure black.
6. **Organic finish.** Red-orange halation around practical lights, light bloom,
   fine luma-weighted grain and a slight vignette.

## Workflow

1. **Diagnose.** Identify the camera/log format, the lighting (day, tungsten or
   mixed), exposure problems, skin, and the dominant hues.
2. **Pick a stock and a print.** Use the decision table in `look-library.md`.
3. **Build the grade.** For video in Resolve, write out the node tree with values
   from `resolve-node-recipes.md`. For stills, or to preview a look, use the engine below.
4. **Check.** Highlights must not clip, skin must be on target, blacks must not be
   crushed, and the saturated colours (reds, blues) must have density instead of neon.
5. **Deliver.** Hand over the graded stills, a `.cube` LUT (Rec.709 in/out) and the
   node recipe.

## Engine: `scripts/grade.py`

Needs only numpy and Pillow.

```bash
S=.claude/skills/film-colour-grading/scripts/grade.py
python3 $S looks                                         # list built-in looks
python3 $S grade in.jpg out.jpg --look gr-cinema         # grade a still
python3 $S grade in.jpg out.jpg --look kodak-500t --set density=0.6 grain=0.03 --mix 0.8
python3 $S sheet in.jpg sheet.jpg                        # every look on one contact sheet
python3 $S lut gr-cinema.cube --look gr-cinema           # 33^3 LUT (colour stages only)
python3 $S analyze ref1.jpg                              # fingerprint a reference
python3 $S match --ref ref1.jpg ref2.jpg --src in.jpg --base gr-cinema -o look.json
python3 $S grade in.jpg out.jpg --look-file look.json    # apply the matched look
```

- `--set key=value` overrides any parameter. Lists and dicts are given as JSON,
  for example `shadow_tint=[-0.02,0,0.02]`.
- A look JSON can contain `"base": "gr-cinema"` plus only the keys it overrides.
- LUTs contain stages 03–07 only. Add halation and grain natively in Resolve
  (Film Look Creator or OFX) so they stay resolution-correct.
- Always show a before/after or a contact sheet to the user, and iterate.

## Calibrating against real posts

`reference-stills/` holds screenshots of the creator's posts, which the user adds.
When there are any:
1. Run `analyze` on each one and summarise the fingerprints (black point, white
   point, tint per band, saturation per band, hue energy).
2. Run `match` against a neutral source to get the parameter deltas, then update
   `gr-cinema` in `grade.py` and the notes in `style-analysis.md` with what you measured.
3. Only treat the style notes as calibrated once you have done this.

## Boundaries

- These looks are original interpretations of a publicly described *approach*.
  They are not copies of GR Color's paid LUTs, PowerGrades or DCTLs. Never claim
  they are his files. Never fetch or use pirated copies of his products. If the
  user wants his exact system, point them to gustavorossi.media.
- If the user says "make it like his", ask for (or use) reference stills, because
  his look varies by project.
