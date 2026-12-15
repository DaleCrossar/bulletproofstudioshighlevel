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
Masks, relighting, Magic Mask and tracking moving shots (whip pans, handheld): `references/masking-and-tracking.md`.
Finishing effects (Contrast Pop, Halation, Radial Blur): settings, when to use each and how not to overdo it are in `references/effects.md`.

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

## Masks & secondaries (stage 08): this is what makes it cinematic

A global LUT alone barely shows up on a phone. The cinematic shift comes from
**shaping light with masks**, after the look:
1. **Background down** (inverted soft windows around the subjects): about -0.9 stop, sat 0.75, slightly cool.
2. **Ceiling and floor gradients**: -1 stop, so the frame closes in on the subjects.
3. **Subjects**: hold or slightly lift them so they separate from the background.
4. **Faces** (tight window plus skin qualifier): set skin exposure first. Talking-head
   skin should sit around 0.55–0.7 display luma. **Measure it.** If the source is hot, bring
   it *down* and restore saturation. Never just lift.
   **Skin check (mandatory). Match the person's OWN skin, not a textbook target.**
   - Measure source vs graded skin (`scripts/skin_check.py src.png graded.png`): vectorscope
     angle, chroma and luma for the lit face, the shadow side (jaw, beard, neck) and the arms.
   - Keep the hue within ±3° of the person's **own** source angle. The 123° skin line is an
     average. Fair skin naturally sits pinker (about 116–121°), and pushing it onto the line
     reads as orange.
   - Keep luma within about 0.05 of the source. **Darker plus warmer = fake tan.** Don't pull
     faces down to "add colour"; if the source is hot, fix it with gentle highlight roll-off.
   - Keep chroma at about 80–100% of the source, and never above it on the shadow side.
   - Warm highlight tints and cool, dark surrounds both make skin look warmer (simultaneous
     contrast). Keep `high_tint` small (about 0.015 R) on talking heads, and use `skin_pull=0`
     unless skin is genuinely off.
   - Fix tools on skin-keyed masks: `hue_rot` (+ = toward red/pink), `sat_shadows` (<1),
     `contrast` <1 with a high pivot to soften a heavy shadow side.
   - Then look at it zoomed in, side by side with the original. The numbers alone aren't enough.
5. **Practicals** (window plus highlight key): warm glow only on the lamp. If the glow
   is unwindowed, it catches warm-lit walls and haloes heads.
6. **Effects** (`references/effects.md`): `contrast_pop` 0.3–0.4 with skin protected,
   then `halation` (threshold 0.8 or higher on talking heads), and `radial_blur` with `keys` only for
   transitions and impact moments.
7. **Vignette** 0.3 and fine grain, applied last.

Tools (`scripts/secondaries.py`):
```bash
python3 scripts/secondaries.py still base.png overlay.jpg --masks m.json --overlay   # check placement
python3 scripts/secondaries.py still base.png key.png --masks m.json --show-mask "faces ..."  # check key
python3 scripts/secondaries.py still base.png final.png --masks m.json
scripts/render_video.sh in.mov look.cube m.json out.mp4 1080 1920   # full video, frame-exact, keeps audio
```
Always check the overlay and the key image before rendering. Mask coordinates are
normalised, so measure the frame (face luma/hue vs background) with numpy first.
For a locked-off camera, static windows are fine. If the subjects move a lot,
widen the feathers and let the qualifiers do the tracking.
Presets: `looks/talking-head-cinematic.json` and `masks/two-seat-studio-vertical.json`.

## Video workflow
1. Extract frames from the start, middle and end (`ffmpeg -ss T -i in -frames:v 1 -vf scale=W:H f.png`).
2. Tune the look on a still, then bake it: `grade.py lut look.cube --look-file look.json --size 65`
   (verify: the LUT and the engine should differ by under 1/255).
3. Tune the masks on the LUT'd still, checking the overlay and the key.
4. `render_video.sh`, then deliver a **split-screen** (before on the left half, after on
   the right half of the same frame) and a side-by-side. Check the frame count matches the source.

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
