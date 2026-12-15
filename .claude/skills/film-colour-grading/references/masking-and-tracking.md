# Masking, relighting and tracking in DaVinci Resolve

Source: learning session of 10 Dec 2026, from a Gustavo Rossi post on masked relighting. Use with stage 08 (Masks) of the pipeline.

## 1. Start with the base grade

Masks fix one area. They can't save a shot whose overall grade is wrong, so set up your nodes like this first:

```
[01 Exposure/WB] → [02 Contrast] → [03 Saturation] → [04 Look/LUT]
```

Get skin tones right and the image balanced *before* you draw any masks. Then decide what the shot should feel like: where the eye should go, and which areas should be brighter, darker, warmer or cooler.

## 2. The four ways to make a mask in Resolve

| Tool | Where | Best for |
|---|---|---|
| **Power Windows** | Window palette (circle, linear, polygon, curve, gradient) | Adding or removing light in shapes: vignettes, a light patch on a wall, darkening the sky |
| **Qualifier (HSL key)** | Qualifier palette, eyedropper | Picking one color or brightness range: skin, a sky, highlights only |
| **Magic Mask** | Magic Mask palette (Studio version only) | People or objects that move: AI picks the subject for you |
| **Combined** | Window + qualifier on one node | A qualifier limited to an area, e.g. skin, but only on the face |

## 3. Relighting step by step

**A. Add light (fake a key light on the face)**
1. Add a **serial node** (Alt/Opt+S) after the base grade and label it "Face light".
2. Draw a **circular window** over the face. Make it larger than the face and **soften it heavily** (Soft 1 around 20–40). Hard edges give the mask away.
3. Raise **Gain/Offset** slightly, or lift the midtones with a curve. Push it a little warm if the light should come from a warm source.
4. Toggle the node on and off with Ctrl/Cmd+D. If you can spot the mask, you've gone too far.

**B. Take light away (pull focus to the subject)**
1. Add a new node, draw a window around the subject, then click **Invert** in the window palette.
2. Lower Gain/Offset and drop a little saturation. This is a custom vignette that follows the subject's shape.

**C. Change mood in one area**
- Darken the sky: use a **gradient window**, pull Gain down, and push the color slightly toward cyan or teal.
- Add a motivated light: put a soft **polygon window** next to a lamp or window in the frame and give it a warm tint, so the light looks like it comes from that source.

**D. Protect skin**
- Use a **Qualifier** on skin, then **Shift+H** to view the key. Clean it up with Matte Finesse (Clean Black/White, Blur Radius).
- Use that key to keep skin out of an aggressive look grade.

## 4. Moving shots (most of the comments asked about this)

- **Tracker (Color page > Tracker palette):** select the window node, check Pan/Tilt/Zoom/Rotate, then click track forward/backward. It handles most handheld shots.
- **When tracking slips:** switch the Tracker to **Frame mode** and nudge the window by hand on the bad frames. You can also track a small high-contrast area, using the **Interactive** mode and placing points on it.
- **Magic Mask:** best for people. Draw a stroke on the subject, track it, then refine with Quality "Better" and Consistency. It's slower but saves rotoscoping. You can also **intersect it with a window** to limit it to one area.
- **Whip pans:** tracking usually fails across the blur. Split the clip at the pan (Ctrl/Cmd+B on the Edit page) and grade each side separately, or keyframe the window's opacity out during the pan.
- **Keep windows large and soft.** A loose, feathered mask hides tracking errors, and a tight one shows every slip.

## 5. Node habits that keep this manageable

- One task per node, each with a label ("Face light", "Sky down", "BG neg fill").
- Put masked relight nodes **after** the base correction and **before** the final look/LUT, so the look sits evenly over everything.
- Use a **Parallel** or **Layer mixer** node when you want several masked adjustments without them stacking up and fighting.
- Use **Alt/Opt+S** for a serial node, **Alt/Opt+P** for parallel, **Shift+H** to view the mask, and **Ctrl/Cmd+D** to bypass a node.

## 6. A practice exercise

Take a dull, flat interview or street clip and:
1. Balance it (node 1–2).
2. Add a soft warm "key" on the face (window + tracker).
3. Add an inverted window to darken the background by about 1 stop.
4. Use a gradient to cool the top third.
5. Compare before and after with Ctrl/Cmd+D on each node.

If you can't easily spot any of the masks after that, you've got the technique Gustavo is teaching.
