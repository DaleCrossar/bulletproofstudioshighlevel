# DaVinci Resolve node recipes

Use either a project in DaVinci YRGB with node-level CSTs, or Color Managed with
DaVinci Wide Gamut / DaVinci Intermediate as the working space. The recipe below
assumes the **CST sandwich**: the working space is DWG/DI and the output is
Rec.709 Gamma 2.4.

## Serial tree

```
[01 CST IN] → [02 NR] → [03 EXP] → [03 WB] → [04 NEG] → [05 DEV] → [06 HUE] → [06 DENS]
   → [07 PRINT] → [08 masks: SKIN | SKY | FACE] → [09 HAL] → [09 GRAIN] → [CST OUT/print LUT]
```

| Node | Tool | Settings (starting point) |
|------|------|---------------------------|
| 01 CST IN | Color Space Transform | Input = camera gamut/gamma → DWG / DaVinci Intermediate. Tone mapping: None. For iPhone or 8-bit footage, input Rec.709 Gamma 2.4 and expect less latitude. |
| 02 NR | Temporal NR | 2 frames, Better, Luma/Chroma 6–10. Add spatial NR only if needed. |
| 03 EXP | HDR wheels → Global exposure or Offset | Middle grey at around 0.336 (DI). Use false colour or Check nodes. Highlights must not clip. |
| 03 WB | Offset / Temp-Tint (in linear or DI) | Neutralise a grey card or white. Use the vectorscope skin line to verify skin. |
| 04 NEG | Stock LUT or manual crossover | **500T**: Temp +80 in highlights and −40 in shadows (HDR zones). **250D**: ±30. **50D**: neutral. **200T**: highlights +60, shadows −60 with extra cyan. |
| 05 DEV | HDR zones / Log wheels | Shadow balance toward teal (Offset of b +0.01, r −0.008). Highlight balance warm. Contrast 1.1–1.2, pivot 0.40 (DI). |
| 06 HUE | Color Warper (Hue-Sat) or HSV/HSL curves at low softness | Greens −15° toward yellow and sat 0.7. Blues −10° toward cyan and sat 0.85. Yellows −6°, sat 0.85. Magentas −10°, sat 0.7. **Lock skin (around 28°) in Color Warper.** |
| 06 DENS | Color Slice (Resolve 19+): Density per vector | Red, yellow, blue: density +0.3 to +0.5. Green: +0.35. Skin vector density 0. Global Depth +0.2. On older Resolve, use Lum vs Sat curves, pulling lum down where sat is high. |
| 07 PRINT | Custom curve or 2383 print LUT (via CST to Cineon) | S-curve: toe lifts black to around 3–4 IRE, shoulder rolls to around 96 IRE. Hi-sat roll-off: Lum vs Sat −30% above 80%. **O1** neutral, **O2** Temp +15 and density +, **O3** contrast +10% with teal shadows. |
| 08 SKIN | Qualifier on skin + soft mask | Hue to 25–30°, sat −5 to −10% if ruddy, a touch of midtone detail −10. |
| 08 SKY | Gradient window | Density +, hue toward cyan, exposure −0.3 stop. |
| 09 HAL | Film Look Creator or Halation OFX | Threshold high (practicals only), colour red-orange, strength 0.15–0.3, radius tight. |
| 09 GRAIN | Film Grain OFX / Film Look Creator | 35mm, strength 0.15–0.3, softness 0.3. Weight toward midtones. |
| CST OUT | CST → Rec.709 Gamma 2.4 | Tone mapping: DaVinci, with Adaptation 9. Or use the 2383 print LUT path if node 07 used Cineon. |

## Parallel density trick
Put **06 HUE** and **06 DENS** into a Layer Mixer instead of serial nodes, and use
the bottom layer's key output to fade density. This mirrors the "Global Blend"
concept: one master dial for how filmic the image is.

## Using the engine's LUT
`grade.py lut x.cube` produces a display-referred LUT (Rec.709 in/out). In Resolve,
place it **after** the CST OUT on its own node. Lower the key output gain (around 0.6–0.9)
to blend. Add halation and grain natively.

## Quick look-building order (under 60 seconds)
1. CST in → balance exposure and white balance.
2. Choose a stock node by lighting.
3. Choose a print (O1/O2/O3).
4. Density +0.4 with skin locked.
5. Halation and grain at a low level.
6. Check skin, highlights and blacks, then fine-tune.
