# Edit Structure, Pacing & Sound

## Short-form structure (15–45 s)
1. **Hook (0–2 s):** The strongest action or the outcome first. Use a cut on the
   first beat, an on-screen promise and an effect accent (E04/E09).
2. **Build (2–10 s):** Shorter shots (0.5–1.2 s), cut on beats, with light effects.
3. **Peak (mid-point):** The hero moment gets the full stack: speed ramp + impact
   frame + shake + flash + SFX.
4. **Breather:** One 1–2 s slow or quiet shot (T16) to reset attention.
5. **Final drop + CTA/loop:** The biggest move, then end on a frame that loops
   cleanly to the opening.

## Beat sync workflow
- Mark beats: AE: tap `*` on the numpad during RAM preview. PR/DR: press `M` on
  playback. CapCut: Beats → Auto Generate.
- Snap cuts to markers. Put the impact frame **on** the marker, not after it.
- Audio waveform zoom: align the transient spike of the hit SFX to the contact frame.

## Sound design layers (per hit)
| Layer | Timing | Purpose |
|---|---|---|
| Whoosh / scrape riser | starts 3–8 frames before the cut | anticipation |
| Impact / sub-drop | exactly on the contact frame | weight |
| Texture (snow crunch, cloth, crowd) | on the action | realism |
| Reverse cymbal / tail | into the next shot | glue |
- Duck the music −4 to −8 dB under hero SFX for 6–10 frames.
- Final loudness for social: about −14 LUFS integrated, true peak −1 dB.

## Numbered breakdown template
Use this when breaking down a reference edit or planning one:

```
# Edit: <title>   Tool: <AE/PR/DR/CapCut>   Length: <s>   FPS: <24/30>
Music: <track>  BPM: <bpm>

#  | Time   | Shot                      | Effect / Transition IDs | Key settings              | SFX
1  | 00:00  | Rider drops in (wide)     | E01, T01                | 100→25→100%, blur 120     | whoosh -6f
2  | 00:02  | Landing (tight)           | E02, E03, E04           | 2f invert, wiggle(20,30)  | impact on contact
3  | 00:03  | Spin trick                | E09, T15                | 18f hold, 8px white stroke| riser + hit
...
```

Close every breakdown with: "Comment the number you want a full tutorial on."
Numbered effects drive comments, the engagement mechanic used by breakdown creators.

## Common mistakes
- Effects off-beat by 1–2 frames (it feels "wrong" even if viewers can't say why).
- Shake without motion blur (looks digital).
- Speed ramps on 24/30 fps footage (stutter). Use optical flow or shoot higher.
- Overusing one effect: change the accent every 3–4 beats.
- Forgetting the safe zones: keep text out of the bottom 20% and the right 15%
  on Reels and TikTok.
