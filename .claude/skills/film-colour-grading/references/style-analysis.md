# Style analysis: Gustavo Rossi / GR Color

Researched 2026-12-11.

## Who
Gustavo Rossi (@gustavorossiribeiro) is a Brazilian-Italian videographer, remote
colourist and photographer. His Threads bio places him in Sydney. He sells **GR Color**,
a grading system for DaVinci Resolve.

## Evidence quality
- **Instagram posts were not viewable from the build environment.** Automated access
  was blocked, so nothing below was measured from his feed yet. To calibrate against
  his real work, add screenshots to `../reference-stills/` and follow the steps in
  SKILL.md.
- What *is* documented comes from his own product site,
  [gustavorossi.media](https://gustavorossi.media/):
  - A 9-stage node tree: Input, Image Prep, Primary Corrections, Film LUTs,
    Development, Advanced DCTLs, Film Print, Masks, Effects. He calls it "A real
    film pipeline: correction, film stock, print, finish. Every stage its own
    editable node."
  - Input: "Footage is read in its native color space and tagged … nothing lost."
    Colour-managed input means "every camera lands on the same neutral base before
    the look goes on."
  - Film LUTs v2: eight emulations "measured from real Vision 3 stocks and Kodak
    2383 prints". These are Kodak 500T ("the workhorse … warm, forgiving … low-light
    & interiors"), 250D, 50D, 200T, 2383 Print O1/O2/O3, and GR Cinema.
  - His philosophy on LUTs: they "live inside this controllable system … instead of
    sitting on top as the only thing you can do."
  - Density Pro DCTL: "Adds real photochemical weight and separation". It has 16
    weights with density and desaturation per colour family, plus
    "skin & highlight protect".
  - Tetra Hue Pro DCTL: six gamut-aware, reversible hue vectors.
  - His critique of native tools: "Crank saturation and contrast to fake 'density'
    and highlights clip while skin turns ruddy", and "HSL qualifiers … bleed into
    everything near it."
  - Check nodes: skin-tone check (on target / too yellow / too red) and a
    highlight-clipping warning.
  - Works with any camera (iPhone and 8-bit through ARRI and RED), and on non-log
    footage too.

## Inferred aesthetic (hypothesis, verify with stills)
These follow from the documented tools (Vision3 negative, 2383 print, density and
skin protection):
- Rich but *dense* colour. Saturated objects are deep, not neon.
- Warm highlights, gently cool shadows. This is the standard tungsten negative
  printed on 2383 crossover.
- A 2383 print curve: soft toe, firm mid contrast, gently rolled shoulder, and
  highlights that desaturate toward warm white.
- Natural, protected skin in the orange 25–30° hue band.
- Olive greens and cyan-shifted blue skies, which are typical Vision3/2383 hue rendering.
- Analogue finishing: halation, grain, a touch of bloom.

## Calibration log
| Date | Stills analysed | Findings | Changes made |
|------|-----------------|----------|--------------|
| (none yet) | | | |
