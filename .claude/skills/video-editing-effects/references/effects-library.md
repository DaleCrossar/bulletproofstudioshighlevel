# Effects Library (E01–E20)

Format: **Purpose** · **AE** · **PR/DR** · **CapCut** · **Starting values**

---

## E01: Speed Ramp
**Purpose:** Real-time → slow-mo on the peak of the action → snap back to real time.
- **AE:** Right-click layer → Time → Enable Time Remapping. Add keyframes before
  the peak, at the peak and after it. In the Graph Editor (speed graph), drop the
  middle section to 20–30% and use steep ease handles (influence 80–95%) on the
  ramp in and out. Add Pixel Motion Blur or RSMB for smoothness.
- **PR:** Right-click clip → Show Clip Keyframes → Time Remapping → Speed. Ctrl/Cmd-click
  the rubber band to add keyframes, drag the middle down and split the
  keyframes into ramps. Set Optical Flow under Time Interpolation.
- **DR:** Retime Controls (Ctrl+R) → speed points → Retime Curve. Set Optical Flow
  under Clip Attributes.
- **CapCut:** Speed → Curve → Custom (or "Montage" / "Hero" preset). Turn on
  Smooth Slow-Mo.
- **Values:** 100% → 25% for 8–15 frames → 100%. Requires 60 fps+ footage.

## E02: Impact Frame
**Purpose:** A 1–3 frame stylised hit on contact (landing, kick, punch).
- **AE:** On the contact frame, duplicate the layer, apply Fill (black or white)
  or Invert + Threshold for a high-contrast silhouette, and hold for 1–2 frames.
  Optionally add a Roto Brush outline (see E09). Pair with E03 shake.
- **PR/DR:** Freeze-frame the contact frame (2 frames) and apply Invert /
  Threshold or a white Solid with the Difference blend mode.
- **CapCut:** Split at contact → Effects → "Black Flash" / "Invert" on 2 frames.
- **Values:** 2 frames at 25/30 fps. Sync to the hit SFX.

## E03: Camera Shake
**Purpose:** Sells impact and energy.
- **AE:** Null → expression on Position: `wiggle(20,25)`. Keyframe a Slider
  Control for amplitude to spike on the hit (25 → 0 over 6–10 frames). Parent
  the footage to the null and scale it 110% to hide the edges, or use Transform →
  Motion Tile with Mirror Edges. Add Directional Blur matched to the motion.
- **PR:** Transform effect with keyframed position jitter, or a preset pack. Enable
  shutter angle in Transform.
- **DR (Fusion):** Camera Shake node.
- **CapCut:** Effects → Basic → "Shake" / "Camera Shake". Trim to 6–10 frames.
- **Values:** Frequency 15–25, amplitude 15–40 px decaying to 0.

## E04: Flash Frame / White Flash
**Purpose:** Punctuates a cut or beat drop.
- **AE:** White solid, Add or Screen blend, opacity 100 → 0 over 4–6 frames.
  Or use Exposure +3 → 0.
- **PR/DR:** Dip to White at 2–4 frames, or Lumetri Exposure keyframes.
- **CapCut:** Transition "Flash" or Effect "Flash".
- **Values:** 3–5 frames. Stronger on the first beat of a drop.

## E05: RGB Split / Chromatic Aberration
**Purpose:** A glitchy, aggressive accent.
- **AE:** Duplicate the layer three times, apply Shift Channels on each (R only, G
  only, B only), set the blend to Screen and offset position ±5–15 px on the hit.
  Or use the VC Color Vibrance / Deep Glow / built-in "Chromatic Aberration" in
  AE 2025+.
- **PR:** VR Chromatic Aberrations or a Lumetri + Offset stack.
- **CapCut:** Effects → "RGB Split" / "Chromatic".
- **Values:** 8 px offset decaying over 5 frames.

## E06: Directional / Radial Blur Smear
**Purpose:** Motion smear for whips and zooms.
- **AE:** Directional Blur (length 40–120 keyed to 0) or CC Radial Blur (Fading
  Zoom, amount 30–60).
- **CapCut:** Effects → "Motion Blur" / "Radial Blur".

## E07: Echo / Trail
**Purpose:** Ghosted trail behind a rider or object.
- **AE:** Echo effect: Echo Time −0.03, Number 6–10, Decay 0.6–0.75, Operator
  Composite in Back. Works best on a rotoscoped subject over a clean plate.
- **CapCut:** Effects → "Afterimage" / "Ghosting".

## E08: Posterise Time / Stutter
**Purpose:** Choppy, stop-motion feel for a beat section.
- **AE:** Posterize Time 8–12 fps on an adjustment layer for 1–2 beats.
- **CapCut:** Speed curve "Stutter" or the "Frame Skip" effect.

## E09: Freeze-Frame Outline (cutout pop)
**Purpose:** Freeze the subject at the peak, stroke them white and pop text or a
number beside them. This is the signature move of action-sports breakdowns.
- **AE:** Freeze frame (Time → Freeze Frame), Roto Brush 3.0 the subject →
  duplicate → Layer Styles → Stroke (white, 6–12 px), or use Fill white + Simple
  Choker. Scale the cutout 100 → 105% with overshoot, darken or desaturate the
  background (Exposure −1, Saturation −60) and add E04 on entry.
- **PR/DR:** Freeze frame + Object Mask (PR 2025+) or Magic Mask (DR), then
  stroke with a Glow/Stroke plugin or a duplicated matte.
- **CapCut:** Freeze → Cutout (Auto Remove) on the overlay → Effects
  "Outline" / "Stroke".
- **Values:** Hold 12–24 frames, then unfreeze with E01 ramp back into motion.

## E10: Glow / Bloom
- **AE:** Deep Glow (plugin) or the built-in Glow (Threshold 60–75%, Radius 30–80,
  Intensity 0.5–1.5), applied to highlights only.
- **CapCut:** Adjust → Glow, or Effects → "Bloom".

## E11: Light Leaks / Lens Flare
- Overlay a light-leak clip set to Screen/Add at 40–80% opacity, or use Optical
  Flares. Use these on transitions or golden-hour shots.

## E12: Letterbox / Aspect Shift
- Black bars animate in to 2.39:1 for a "cinematic" moment, then open back to
  9:16 on the drop. AE: two shape layers with keyframed position.

## E13: Film Grain + Halation (finish)
- **AE:** Add Grain (Intensity 0.2–0.4) or a grain overlay on Overlay/Soft Light.
  Halation: a red glow on highlights at 10–20%.
- **DR:** Film Grain + Halation OFX.

## E14: 2.5D Parallax Still
- Split a photo into foreground, mid and background (Photoshop / Generative
  Fill to patch the gaps), then push a 3D camera through it. Great for property
  photos and thumbnails.

## E15: Tracked Text / Captions
- **AE:** Track Motion or 3D Camera Tracker → attach the text to a null. Place text
  behind the subject with a Roto matte.
- **CapCut:** Text → Tracking. Use Auto Captions with a bold highlight-word style.

## E16: Punch-in Zoom
- Scale 100 → 115–130% over 3–6 frames on the beat, with motion blur. Snap back or
  hold. Use it for talking heads and emphasis.

## E17: Mirror / Kaleidoscope
- **AE:** Motion Tile (Mirror Edges) + CC Kaleida, or Mirror. Use sparingly as a
  drop accent.

## E18: Color Pop / Selective Color
- Desaturate everything except the hero colour (Leave Color in AE, HSL
  qualifier in DR, "Colour Pop" in CapCut).

## E19: Sky / Speed Lines Overlay
- Anime-style speed lines on Screen during peak speed (AE: Fractal Noise →
  Polar Coordinates, or a stock overlay).

## E20: Lens Distortion Bump
- On the hit, Optics Compensation 0 → 40 → 0 over 6 frames (Reverse Lens
  Distortion) or CC Lens. This gives a "fisheye punch" on landings.
