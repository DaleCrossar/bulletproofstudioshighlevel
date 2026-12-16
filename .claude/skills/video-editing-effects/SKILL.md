---
name: video-editing-effects
description: >
  Video editing effects and transitions playbook for short-form and action/sports
  edits (Reels, TikTok, Shorts, brand promos). Gives step-by-step recipes for
  After Effects, Premiere Pro, DaVinci Resolve and CapCut: speed ramps, impact
  frames, flash frames, camera shake, RGB split, freeze-frame outlines, whip-pan,
  zoom, mask, match-cut and luma transitions, tracked text, glow and grain, and
  sound-design sync. Use when the user asks how to recreate an effect or
  transition, wants an edit breakdown or shot list with effects marked, wants a
  reel to feel more energetic or premium, or asks for an After Effects / CapCut
  tutorial. Do not use for writing ad copy or campaign concepts (use
  creative-director) or for static graphic design.
---

# Video Editing Effects & Transitions

A working reference for building high-energy edits in the style of motion-design
breakdowns (for example, action-sports edits broken down into numbered effects by
After Effects creators such as stproductions_co). The recipes are generic
techniques. They do not copy any one creator's project file.

## How to use this skill

1. **Identify the job.** Is the user (a) recreating a specific effect they saw,
   (b) planning an edit from scratch, or (c) upgrading an existing cut?
2. **Ask for the tool** if it isn't stated: After Effects (AE), Premiere Pro
   (PR), DaVinci Resolve (DR) or CapCut (CC). Default to AE for motion design and
   CC for fast phone edits.
3. **Pull recipes** from the reference files:
   - `references/effects-library.md`: effects (E01–E20), each with purpose,
     settings and steps per tool.
   - `references/transitions-library.md`: transitions (T01–T16), each with when
     to use it and how to build it.
   - `references/edit-structure.md`: pacing, beat sync, sound design and a
     numbered breakdown template.
   - `references/breakdown-snowboard-flow-edit.md`: a frame-by-frame breakdown of
     a real After Effects breakdown reel. It covers 10 named effects (CC Ball
     Action, Pixel Sorter, S_Hotspots, Mosaic, Stretch Wipe, S_Shake, Dust
     Overlay, Minimax, One Framers, Trapcode Particular), with timestamps,
     recipes, free alternatives, the B&W + HUD look and the numbered-list post
     format.
4. **Output format.** For a breakdown or plan, use the numbered template in
   `edit-structure.md` (timestamp → shot → effect ID → settings → SFX). For a
   single effect, give numbered steps for the user's tool plus exact starting
   values, then one line on how to tweak it to taste.

## Core principles (apply to every edit)

- **Sound leads picture.** Cut on the transient. The impact frame (board hits
  snow, foot hits ball, door slams) lands on the beat or hit SFX. A scrape or
  whoosh SFX starts 2–6 frames *before* the cut so the ear anticipates it.
- **One hero effect per beat.** Stacking shake + flash + RGB + zoom on every cut
  turns into noise. Save the stack for the 2–3 biggest moments.
- **Contrast creates energy.** Slow → fast (speed ramp), dark → bright (flash),
  wide → tight (punch-in), silence → hit (audio drop).
- **Motion continuity.** In a transition, the direction of movement out of shot A
  should match the movement into shot B (whip right → enter moving right).
- **Ease everything.** Use Easy Ease (F9) at minimum, then shape the graph in the
  Graph Editor. Linear keyframes look cheap.
- **Frame rate.** Shoot 60–120 fps for slow motion and deliver at 24/25/30. Use
  shutter angle 180° for natural blur, or a faster shutter for crisp freeze
  frames.
- **Finish.** Use a consistent grade, a light grain pass and 1–2 recurring
  stylistic motifs (for example, white outline + flash) so the edit feels
  designed, not random.

## Quick picker

| Goal | Effects | Transitions |
|---|---|---|
| Hype / sports | E01 speed ramp, E02 impact frame, E03 shake, E04 flash | T01 whip pan, T03 zoom punch, T09 flash cut |
| Premium / brand | E10 glow, E13 film grain, E12 letterbox | T05 match cut, T07 luma fade, T11 object wipe |
| Real estate / property | E01 speed ramp (drone), E14 parallax still, E15 tracked text | T02 masked object wipe, T06 hyperlapse cut, T12 light leak |
| Talking head | E16 punch-in zoom, E15 tracked captions | T03 zoom punch, T13 jump cut |
| Product reveal | E09 freeze-frame outline, E10 glow | T04 spin, T08 shape mask |

## Attribution

Prompted by an After Effects breakdown reel by stproductions_co (Instagram reel
DhLjR5XBgUf), which breaks down a snowboarding edit by @furyssv. That reel is
analysed frame by frame in `references/breakdown-snowboard-flow-edit.md`. The
other libraries are general industry techniques.
