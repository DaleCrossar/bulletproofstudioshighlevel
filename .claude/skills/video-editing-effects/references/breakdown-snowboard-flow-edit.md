# Reference Breakdown: "furys.vfx Snowboarding Flow Edit" (AE Effects Breakdown)

Source: Instagram reel DhLjR5XBgUf by stproductions_co, breaking down an edit by
@furyssv / furys.vfx. Watched frame by frame (18 s, 1080×1920, 30 fps).

## What the reel looks like (the format itself)
- **Layout (9:16):** The top third is a black panel with the title "AE: Effects
  Breakdown" (underlined, white bold sans, Poppins-style). Below it is a
  two-column numbered list, 1–6 on the left and 7–12 on the right. The middle
  shows the 16:9 edit in a thin white-bordered frame. The bottom caption reads
  "furys.vfx Snowboarding Flow Edit". The background is a dark charcoal gradient.
- **Mechanic:** The numbers start empty. Each effect's name types or pops into its
  slot at the moment it appears in the edit (one of them, "Pixel Sorter",
  enters through its own pixel-sorted glitch). Only 10 of 12 slots fill, and 11
  and 12 stay blank, which implies "more to come" and drives comments. The
  caption asks viewers to comment their favourite number for a full tutorial.
- **On-screen text, final state:**
  1. CC_BallAction · 2. Pixel Sorter · 3. S_Hotspots · 4. Mosaic · 5. Stretch Wipe ·
  6. S_Shake · 7. Dust Overlay · 8. Minimax · 9. One Framers · 10. Trapcode Particular

## The edit's look
- **Fully black-and-white**, high contrast, crushed blacks and blown snow
  highlights. It has a heavy film grain/noise texture throughout.
- **HUD / viewfinder graphics:** Corner brackets, crosshair "+" reticles,
  small scrambled data text, tick-mark rulers on the frame edges, thin grid and
  panel lines, a targeting circle on the rider. The edit is styled like a
  camera or drone tracking interface.
- **Pacing:** Moody, atmospheric opening (summit, cave, storm) → a black
  "flash" beat → fast riding shots with smear, shake and dust → a hyper-speed
  particle-tunnel finale.

## Effect-by-effect timeline

| # | Effect | Appears | What it does on screen | How to build it |
|---|---|---|---|---|
| 1 | **CC Ball Action** (AE built-in) | 0:00–0:01 | The summit shot assembles from or dissolves into a grid of tiny spheres (the "beaded" fog figure on the peak) before resolving to the clean image. | Effect → Simulation → CC Ball Action. Keyframe **Scatter** 200→0 and **Grid Spacing** 6→1 (or Ball Size up) over 12–20 frames. Use Rotation/Twist for a swirl. Set Instability State for a shimmer. |
| 2 | **Pixel Sorter** (third-party plugin, e.g. aescripts Pixel Sorter) | 0:01.5–0:02.5 | Vertical streaks melt down from the mountain silhouette, sorting pixels by brightness, as the transition out of the summit shot. | Pixel Sorter on the clip: Direction 90° (vertical), sort by luminance, keyframe the Threshold/Length ramp up over 6–10 frames, then cut. Free alternative: **Time Displacement** + vertical Linear Wipe map, or CC Scale Wipe at 90°. |
| 3 | **S_Hotspots** (Boris FX Sapphire) | 0:03–0:05 | A tiny bright flare in the black travels in and then blooms as the light at the cave mouth. A sun/lens hotspot with streak glints. | Sapphire Lighting → S_Hotspots. Animate the hotspot position along the light source, Brightness 0→1.5 on the reveal, and add a slight streak. Free alternative: **Lens Flare** (105mm Prime) or Optical Flares + Glow. |
| 4 | **Mosaic** (AE built-in) | 0:06–0:07.5 | The storm shot breaks into blocky panels with thin HUD grid lines. Paired with the viewfinder graphics, so it looks like a digital-camera glitch. | Effect → Stylize → Mosaic. Use Horizontal/Vertical Blocks 8–40 on a duplicated layer masked into a few rectangles, stepped on for 2–4 frames. Add Sharp Colors on. Overlay HUD shape lines. |
| 5 | **Stretch Wipe** (Sapphire S_WipeStretch-style / pixel stretch) | 0:07.5–0:08.5 | A white frame with ink-like stretched strokes smears into the next shot. Pixels are stretched along one axis as a wipe. | Sapphire **S_WipeStretch**, or free: duplicate clip, **Transform** scale X 100→2000% from a slice + Motion Blur, or the "Stretch" technique: a 1 px-high crop → Scale Y. |
| 6 | **S_Shake** (Sapphire) | 0:10–0:12 | Speed riding shots get violent handheld shake plus directional blur smear on the carve and the snow wall. | Sapphire Distort → S_Shake (Amplitude 0.1–0.3, Frequency 8–15, Motion Blur on). Free: `wiggle(12,40)` on a null + CC Force Motion Blur or Directional Blur. |
| 7 | **Dust Overlay** (stock footage) | 0:12–0:13 | A spray/powder burst over black: snow dust explodes off the board, leaving glowing particle trails. | Stock dust/particle clip (black background) set to **Screen** or **Add**, 60–100% opacity, timed to the turn or impact. Tint white and add Glow. |
| 8 | **Minimax** (AE built-in, Channel) | 0:13.5–0:14.5 | The steep-slope shot gets a painterly, smeared, chunky texture with streaks along the slope. The rider becomes a dark blot with a targeting circle overlay. | Effect → Channel → Minimax. Operation Maximum (or Minimum for dark smears), Radius 4–15, Direction Horizontal or Vertical only for streaks. Keyframe the radius for a pulse. Combine with a tracked reticle shape layer. |
| 9 | **One Framers** | 0:15–0:16 | Single-frame inserts: a near-silhouette close-up of the rider's helmet/goggles (white background) flashes for 1–2 frames between action shots. | Cut 1–2 frame inserts of contrasting shots (macro, silhouette, inverted) on the snare hits. Often an invert or threshold on that single frame. |
| 10 | **Trapcode Particular** (Red Giant) | 0:16–0:18 | The finale: a hyperspace tunnel of light streaks bursts from a vanishing point behind the rider. The streaks start as a single point in black (0:13.8) and then explode outward. | Particular emitter at the vanishing point, Velocity 800+, Particle Type Streaklet, long Life, Motion Blur on, emitter Z behind the subject, and a rotoscoped rider on top. Free: **CC Star Burst** + Directional/Radial Blur, or Fractal Noise → Polar Coordinates streaks. |

## Global finishing stack (adjustment layers, top → bottom)
1. HUD overlay comp (corner brackets, crosshairs, edge rulers, micro-text):
   shape layers + Text layer with the "Random" text animator for scrambled data.
2. Film grain: Add Grain, or Noise 8–15% with a Monochromatic overlay.
3. B&W grade: Black & White or Tint 100%, then Curves with a hard S-curve
   (crush blacks and clip highlights).
4. Optional vignette.

## How to reuse this format for Bulletproof Studios content
- Copy the **numbered-list-fills-in** layout for any "how we edited this"
  post (property tour, brand promo). Leave the last 1–2 numbers blank and ask
  viewers to "comment the number" for a tutorial.
- Reveal each label on the exact frame the effect first appears.
- Keep a consistent monochrome or brand palette so the effects read as one
  system.
