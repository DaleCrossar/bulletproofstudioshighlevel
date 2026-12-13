#!/usr/bin/env python3
"""
Stage 08-09: masks/secondaries + finishing for stills and video frames.

The masks are defined in a JSON file with normalised (0..1) coordinates, so one
config works at any resolution. Each mask is a soft shape (ellipse or gradient),
optionally gated by a qualifier (skin, highlights). Each one gets its own
correction, like a Resolve node with a power window and a qualifier.

Usage
  # preview on a still; --overlay draws the mask outlines
  python3 secondaries.py still in.png out.png --masks masks.json [--overlay]
  # video: stream raw rgb24 frames through (see SKILL.md / resolve-node-recipes.md)
  ffmpeg -i in.mov -vf "lut3d=look.cube,scale=1080:1920" -f rawvideo -pix_fmt rgb24 - |
    python3 secondaries.py stream 1080 1920 --masks masks.json |
    ffmpeg -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 25 -i - -i in.mov -map 0:v -map 1:a:0 ...

masks.json
{
  "masks": [
    {"name": "subjects", "shape": "ellipse", "cx": .5, "cy": .55, "rx": .5, "ry": .3, "feather": .15,
     "invert": true, "exposure": -0.6, "sat": 0.85, "tint": [-0.01, 0, 0.012]},
    {"name": "faces", "shape": "ellipse", ..., "qualifier": "skin", "exposure": 0.25, "warm": 0.03},
    {"name": "floor", "shape": "gradient", "y0": .7, "y1": 1.0, "exposure": -0.8},
    {"name": "practicals", "qualifier": "highlights", "glow": 0.6, "glow_radius": 0.02}
  ],
  "union": {"subjects": ["a", "b"]},           # optional: named unions of ellipses
  "vignette": 0.3, "grain": 0.02, "halation": 0.25
}
"""
import sys, json, math, argparse
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

def to_lin(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
def to_srgb(x):
    x = np.clip(x, 0, None); return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
def luma(x): return x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722

def smooth(e0, e1, x):
    t = np.clip((x - e0) / max(e1 - e0, 1e-6), 0, 1); return t * t * (3 - 2 * t)

def blur1(a, r):
    if r < 0.5: return a
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255

def blur3(a, r):
    return np.stack([blur1(a[..., c], r) for c in range(3)], -1)

class Masks:
    """Precomputes the static shape masks for one frame size."""
    def __init__(self, cfg, W, H):
        self.cfg, self.W, self.H = cfg, W, H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        self.u, self.v = xx / W, yy / H
        self.aspect = W / H
        self.shapes = {}
        for m in cfg["masks"]:
            self.shapes[m["name"]] = self.shape(m)

    def ellipse(self, m):
        dx = (self.u - m["cx"]) / m["rx"]; dy = (self.v - m["cy"]) / m["ry"]
        d = np.sqrt(dx * dx + dy * dy)
        f = m.get("feather", 0.2)
        return 1 - smooth(1 - f, 1 + f, d)

    def shape(self, m):
        s = m.get("shape")
        if s == "ellipse": a = self.ellipse(m)
        elif s == "union":
            a = np.zeros_like(self.u)
            for e in m["parts"]: a = np.maximum(a, self.ellipse({**e, "feather": e.get("feather", m.get("feather", 0.2))}))
        elif s == "gradient":
            if "y0" in m: a = smooth(m["y0"], m["y1"], self.v)
            else: a = smooth(m["x0"], m["x1"], self.u)
        else: a = np.ones_like(self.u)
        if m.get("invert"): a = 1 - a
        return a.astype(np.float32)

def rgb_hue_sat(x):
    mx, mn = x.max(-1), x.min(-1); d = mx - mn
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    h = np.zeros_like(mx); nz = d > 1e-6
    rm = nz & (mx == r); gm = nz & (mx == g) & ~rm; bm = nz & ~rm & ~gm
    h[rm] = (((g - b)[rm] / d[rm]) % 6) * 60
    h[gm] = ((b - r)[gm] / d[gm] + 2) * 60
    h[bm] = ((r - g)[bm] / d[bm] + 4) * 60
    s = np.where(mx > 1e-6, d / np.maximum(mx, 1e-6), 0)
    return h, s, mx

def qualifier(x, kind, m, W):
    h, s, v = rgb_hue_sat(x); y = luma(x)
    if kind == "skin":
        hd = np.abs(((h - m.get("hue", 22)) + 180) % 360 - 180)
        q = (1 - smooth(m.get("hue_width", 22), m.get("hue_width", 22) + 14, hd)) \
            * smooth(0.10, 0.2, s) * (1 - smooth(0.62, 0.8, s)) * smooth(0.12, 0.25, y)
    elif kind == "highlights":
        q = smooth(m.get("lo", 0.72), m.get("hi", 0.92), y)
    elif kind == "warm_highlights":
        hd = np.abs(((h - 35) + 180) % 360 - 180)
        q = smooth(m.get("lo", 0.6), m.get("hi", 0.85), v) * (1 - smooth(25, 50, hd)) * smooth(0.25, 0.45, s)
    elif kind == "shadows":
        q = 1 - smooth(m.get("lo", 0.08), m.get("hi", 0.3), y)
    else:
        q = np.ones_like(y)
    return blur1(q.astype(np.float32), m.get("q_blur", 0.004) * W)  # clean up the key

def apply_correction(x, a, m):
    """x: display rgb 0..1, a: mask 0..1 (H,W)."""
    a3 = a[..., None]
    y = x
    if m.get("exposure"):
        y = to_srgb(to_lin(y) * 2 ** m["exposure"])
    if m.get("contrast", 1) != 1:
        p = m.get("pivot", 0.4); y = p + (y - p) * m["contrast"]
    if m.get("sat", 1) != 1:
        l = luma(y)[..., None]; y = l + (y - l) * m["sat"]
    if m.get("hue_rot"):  # rotate hue in the Cb/Cr plane (+ = lower scope angle, toward red/magenta; - = toward yellow)
        l = luma(y)[..., None]; cb = (y[..., 2:3] - l) / 1.8556; cr = (y[..., 0:1] - l) / 1.5748
        t = math.radians(m["hue_rot"]); c, s_ = math.cos(t), math.sin(t)
        cb2, cr2 = cb * c + cr * s_, -cb * s_ + cr * c
        r = l + 1.5748 * cr2; b = l + 1.8556 * cb2; g = (l - 0.2126 * r - 0.0722 * b) / 0.7152
        y = np.concatenate([r, g, b], -1)
    if m.get("sat_shadows"):  # extra saturation multiplier weighted to darker skin (jaw, beard, neck)
        l = luma(y)[..., None]; w = 1 - smooth(0.35, 0.7, l)
        y = l + (y - l) * (1 + (m["sat_shadows"] - 1) * w)
    if m.get("warm"):
        w = m["warm"]; y = y + np.array([w, w * 0.35, -w])
    if m.get("tint"):
        y = y + np.array(m["tint"])
    if m.get("soften"):  # skin softening: blend toward a blurred copy (midtones only)
        bl = blur3(y, m.get("soften_radius", 0.002) * x.shape[1])
        y = y + (bl - y) * m["soften"]
    return np.clip(x + (y - x) * a3, 0, 1)

# ---------------------------------------------------------------------------
# Finishing effects (stage 09). See references/effects.md for when/how much.
# ---------------------------------------------------------------------------
def _cfg(v, defaults):
    """Accept a bare number (amount) or a dict of settings."""
    d = dict(defaults)
    if isinstance(v, dict): d.update(v)
    else: d["amount"] = float(v)
    return d

def contrast_pop(x, v, M):
    """Midtone local contrast ('punch' without crushing): boost luma detail around a
    medium blur, weighted to midtones, and leave shadows, highlights and (optionally) skin alone."""
    c = _cfg(v, dict(amount=0.35, radius=0.006, skin_protect=0.7))
    y = luma(x)
    detail = y - blur1(y, c["radius"] * math.hypot(M.W, M.H))
    w = np.clip(4 * y * (1 - y), 0, 1) ** 1.5                      # midtone bell: blacks/whites untouched
    if c["skin_protect"]:
        w = w * (1 - c["skin_protect"] * qualifier(x, "skin", {"hue": 20, "hue_width": 24}, M.W))
    y2 = np.clip(y + c["amount"] * 2.0 * detail * w, 1e-4, 1)
    return np.clip(x * (y2 / np.maximum(y, 1e-4))[..., None], 0, 1)  # luma ratio: no hue shift

def halation(x, v, M):
    """Film halation: red-orange glow bleeding from bright edges (light scattering
    back through the red layer). Tight red core and a wider, weaker orange spread."""
    c = _cfg(v, dict(amount=0.2, threshold=0.65, radius=0.006, color=[1.0, 0.28, 0.08]))
    lin = to_lin(x); y = luma(lin)
    hm = np.clip((y - c["threshold"]) / max(1 - c["threshold"], 1e-3), 0, 1)
    d = math.hypot(M.W, M.H)
    g = 0.65 * blur1(hm, c["radius"] * d) + 0.35 * blur1(hm, c["radius"] * 3 * d)
    g = np.clip(g - hm * 0.6, 0, 1)                                 # glow around, not on top of, the source
    return to_srgb(lin + g[..., None] * np.array(c["color"]) * c["amount"])

def radial_blur(x, v, M, frame=0):
    """Zoom/radial blur: sharp centre, streaking outward. Use for transitions and impact
    moments. 'keys' animates the amount by frame: [[frame, amount], ...] (linear)."""
    c = _cfg(v, dict(amount=0.04, cx=0.5, cy=0.5, inner=0.25, samples=10, keys=None))
    amt = c["amount"]
    if c["keys"]:
        k = np.array(c["keys"], dtype=float); amt = float(np.interp(frame, k[:, 0], k[:, 1]))
    if amt <= 1e-4: return x
    H, W = x.shape[:2]; im = Image.fromarray((x * 255).astype(np.uint8))
    acc = np.zeros_like(x); px, py = c["cx"] * W, c["cy"] * H
    for i in range(c["samples"]):
        s = 1 + amt * i / max(c["samples"] - 1, 1)
        acc += np.asarray(im.transform((W, H), Image.AFFINE, (1 / s, 0, px - px / s, 0, 1 / s, py - py / s),
                                       resample=Image.BILINEAR), dtype=np.float32) / 255
    acc /= c["samples"]
    r = np.hypot((M.u - c["cx"]) * M.aspect, M.v - c["cy"]) / 0.7
    mask = smooth(c["inner"], c["inner"] + 0.45, r)[..., None]
    return np.clip(x + (acc - x) * mask, 0, 1)

def process(x, M, seed=0):
    cfg = M.cfg; W = M.W
    for m in cfg["masks"]:
        a = M.shapes[m["name"]]
        if m.get("qualifier"):
            a = a * qualifier(x, m["qualifier"], m, W)
        a = a * m.get("strength", 1.0)
        if m.get("glow"):
            lin = to_lin(x)
            g = blur3(lin * a[..., None], m.get("glow_radius", 0.02) * math.hypot(M.W, M.H))
            col = np.array(m.get("glow_color", [1.0, 0.55, 0.25]))
            x = to_srgb(lin + g * col * m["glow"])
            continue
        x = apply_correction(x, a, m)
    if cfg.get("contrast_pop"):
        x = contrast_pop(x, cfg["contrast_pop"], M)
    if cfg.get("halation"):
        x = halation(x, cfg["halation"], M)
    if cfg.get("radial_blur"):
        x = radial_blur(x, cfg["radial_blur"], M, seed)
    if cfg.get("vignette"):
        r = np.hypot((M.u - 0.5) * 2, (M.v - 0.5) * 2 / 1.0) / math.sqrt(2)
        x = x * (1 - cfg["vignette"] * np.clip(r, 0, 1) ** 2.0)[..., None]
    if cfg.get("grain"):
        rng = np.random.default_rng(seed)
        n = rng.standard_normal(x.shape[:2]).astype(np.float32)
        n = (blur1(n * 0.15 + 0.5, 0.6) - 0.5) / 0.15
        l = luma(x)
        x = x + (n * cfg["grain"] * (0.4 + 2.4 * l * (1 - l)))[..., None]
    return np.clip(x, 0, 1)

def overlay(x, M):
    img = Image.fromarray((x * 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(img); W, H = M.W, M.H
    cols = [(255, 80, 80), (80, 255, 120), (80, 160, 255), (255, 220, 60), (255, 80, 255)]
    for i, m in enumerate(M.cfg["masks"]):
        c = cols[i % len(cols)]
        parts = m["parts"] if m.get("shape") == "union" else ([m] if m.get("shape") == "ellipse" else [])
        for e in parts:
            d.ellipse([(e["cx"] - e["rx"]) * W, (e["cy"] - e["ry"]) * H,
                       (e["cx"] + e["rx"]) * W, (e["cy"] + e["ry"]) * H], outline=c, width=4)
        if m.get("shape") == "gradient" and "y0" in m:
            for yv in (m["y0"], m["y1"]): d.line([0, yv * H, W, yv * H], fill=c, width=4)
        d.text((10, 10 + 18 * i), m["name"], fill=c)
    return img.convert("RGB")

def main():
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("still"); s.add_argument("src"); s.add_argument("dst")
    s.add_argument("--masks", required=True); s.add_argument("--overlay", action="store_true")
    s.add_argument("--show-mask")
    st = sp.add_parser("stream"); st.add_argument("w", type=int); st.add_argument("h", type=int)
    st.add_argument("--masks", required=True)
    a = ap.parse_args(); cfg = json.load(open(a.masks))
    if a.cmd == "still":
        x = np.asarray(Image.open(a.src).convert("RGB"), dtype=np.float32) / 255
        M = Masks(cfg, x.shape[1], x.shape[0])
        if a.show_mask:
            m = next(mm for mm in cfg["masks"] if mm["name"] == a.show_mask)
            k = M.shapes[m["name"]] * (qualifier(x, m["qualifier"], m, M.W) if m.get("qualifier") else 1)
            Image.fromarray((k * 255).astype(np.uint8)).save(a.dst); return
        out = overlay(x, M) if a.overlay else Image.fromarray((process(x, M) * 255 + .5).astype(np.uint8))
        out.save(a.dst, quality=95)
    else:
        W, H = a.w, a.h; M = Masks(cfg, W, H); n = W * H * 3; i = 0
        inp, outp = sys.stdin.buffer, sys.stdout.buffer
        while True:
            buf = inp.read(n)
            if len(buf) < n: break
            x = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
            outp.write((process(x, M, seed=i) * 255 + .5).astype(np.uint8).tobytes()); i += 1
        sys.stderr.write(f"processed {i} frames\n")

if __name__ == "__main__":
    main()
