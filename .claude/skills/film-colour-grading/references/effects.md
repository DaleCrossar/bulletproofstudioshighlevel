# Finishing effects (stage 09)

Sources:
- Yannik Tewesmeier (@yannikframes), Instagram post `DgnuZyZgKu5`
  (6 Dec 2026, "Day 6/24"). It covers three DaVinci Resolve effects: **Radial Blur**,
  **Halation** and **Contrast Pop**. The post is a short video. Only the caption was
  readable, so the descriptions below paraphrase it, and the settings were worked out
  and tested on our own footage. His free "Effects Cheat Sheet" (8 effects, including
  Halation, Light Rays, Glow and Film Grain) is offered by commenting "EFFECTS". Get it
  through his post if you want his exact numbers; it isn't reproduced here.
- Same principle as GR Color: effects are the last node and must stay subtle.

Order in the tree: `... print → masks → CONTRAST POP → HALATION → (glow/bloom) →
RADIAL BLUR (shot-specific) → VIGNETTE → GRAIN (always last)`.

## 1. Contrast Pop: punch and midtone detail without crushing
**What:** local contrast on the luma channel, weighted to the midtones, so texture
(fabric, hair, walls, skin pores) gets crisper while blacks and whites don't move.
In Resolve this is the *Contrast Pop* OFX (or Midtone Detail in the Color Wheels). Use
about 0.2–0.4 on a dedicated node.

**Engine:** `"contrast_pop": {"amount": 0.4, "radius": 0.006, "skin_protect": 0.75}`
- `amount` 0.2 is subtle, 0.4 is the talking-head sweet spot, above 0.6 looks HDR or crunchy.
- `radius` is a fraction of the frame diagonal. Larger means broader, more "clarity"-like.
- `skin_protect` keys skin out. Contrast pop on faces makes skin look older and
  texture-heavy, so on talking heads keep it at 0.7 or more, or put the node outside the face window.

**Overdoing it:** halo lines along edges, crunchy skin, a gritty look. Verified on the
7 Dec Forever Strong clip: at amount 0.4 with skin protected, skin hue, chroma and luma
changed by less than 1° and 0.02.

## 2. Halation: red-orange glow around bright lights
**What:** in film, bright light passes through the emulsion, reflects off the base and
re-exposes the red layer, so a red-orange fringe appears *around* highlights. This is the
quickest "shot on film" cue. Best for night shots, practicals, Christmas lights, neon
and specular highlights.

**Engine:** `"halation": {"amount": 0.22, "threshold": 0.82, "radius": 0.004}`
(a bare number also works as the amount). It builds a tight red core plus a wider orange
spread, subtracted from the source, so the glow sits around the highlight, not on it.
- Night and practical-heavy scenes: threshold 0.6–0.7, amount 0.3–0.5.
- Talking heads and daylight: threshold about 0.8 or higher, amount 0.15–0.25, so it only touches lamps
  and the brightest whites.

**Overdoing it:** an orange outline on every white object (shoes, logos, shirts). That
looks like a chromatic error, not film. Tested: threshold 0.62 / amount 0.35 put a visible
orange rim on white trainers and a printed logo, while 0.82 / 0.22 looked right. Use a
windowed `glow` mask (see `secondaries.py`) for a stronger bloom on one practical.

## 3. Radial Blur: sharp centre, blurred around it
**What:** a zoom blur from a centre point, so the subject stays sharp and the edges streak
outward. It's a *moment* effect for transitions, impacts, beat drops, a hook's first
frame or a punch-in. It isn't a grade, so never leave it on a whole shot.

**Engine:** `"radial_blur": {"amount": 0.06, "cx": 0.5, "cy": 0.42, "inner": 0.22,
"keys": [[0, 0.12], [4, 0.07], [12, 0]]}`
- `cx/cy` is the centre, on the subject's face or the point of interest.
- `inner` is the radius of the sharp zone.
- `keys` animates the amount per frame (linear). A strong start that decays to 0 over
  8–15 frames gives an "impact" open. Mirror it (0 → peak at the cut → 0) for a whip transition.
- The amount sets the length of the streaks: 0.03 is subtle, 0.06–0.08 is obvious, above 0.12 is an extreme punch.

**Overdoing it:** blurring faces (keep `inner` large enough to contain them), using it on
every cut, or holding it longer than half a second.

## Not covered yet (in his 8-effect sheet)
Light Rays, Glow and Film Grain are mentioned. Grain is already in the engine
(`"grain"`), and glow/bloom is covered by `glow` masks and `bloom` in `grade.py`. Light rays are
not implemented.
