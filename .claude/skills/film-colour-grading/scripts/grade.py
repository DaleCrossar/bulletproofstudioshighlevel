#!/usr/bin/env python3
"""
Film-pipeline colour grading engine (stills + .cube LUT export).

Stages mirror a film pipeline:  input -> primaries -> negative stock ->
development (hue vectors, density) -> print -> finishing (halation, bloom,
grain, vignette).

Commands
  grade    apply a look to an image
  lut      export a look's colour stages as a 33^3 .cube LUT (Rec.709/sRGB in & out)
  analyze  fingerprint a reference still (black/white point, tints, sat, hues)
  match    derive a look JSON that moves a source toward a reference's fingerprint
  looks    list built-in looks
  sheet    render one image through every look into a contact sheet

Examples
  python3 grade.py grade in.jpg out.jpg --look gr-cinema
  python3 grade.py grade in.jpg out.jpg --look kodak-500t --set density=0.5 grain=0.04
  python3 grade.py lut gr-cinema.cube --look gr-cinema
  python3 grade.py analyze ref.jpg
  python3 grade.py match --ref ref.jpg --src in.jpg --base gr-cinema -o matched.json
  python3 grade.py grade in.jpg out.jpg --look-file matched.json
"""
import argparse, json, math, sys, copy
import numpy as np
from PIL import Image, ImageFilter

# --------------------------------------------------------------------------
# Look definition
# --------------------------------------------------------------------------
DEFAULT = dict(
    # primaries (linear light)
    exposure=0.0,          # stops
    temp=0.0,              # + warm / - cool   (~ -1..1)
    tint=0.0,              # + magenta / - green
    # negative stock
    crossover=0.0,         # + warm highs/cool shadows baked per channel
    neg_sat=1.0,
    # development: hue vectors (degrees shift, sat mult, density 0..1)
    hue=dict(
        red=[0, 1.0, 0.0], yellow=[0, 1.0, 0.0], green=[0, 1.0, 0.0],
        cyan=[0, 1.0, 0.0], blue=[0, 1.0, 0.0], magenta=[0, 1.0, 0.0],
    ),
    density=0.0,           # subtractive density: saturated colours get darker
    skin_protect=0.8,      # 0..1 shields skin hues from hue/density moves
    skin_hue=20.0,         # HSV degrees target for skin (~123° on the vectorscope skin line)
    skin_pull=0.0,         # 0..1 pulls skin hue toward skin_hue
    sat=1.0,
    sat_shadow_roll=0.0,   # desaturate deep shadows
    sat_high_roll=0.0,     # desaturate highlights (film shoulder)
    # print (display referred)
    contrast=1.0,          # S-curve strength (1 = none, 1.3 = punchy)
    pivot=0.45,
    black=0.0,             # lifted black (0..0.1)
    white=1.0,             # rolled white (0.9..1)
    shadow_tint=[0, 0, 0], # rgb offsets added to shadows (e.g. teal = [-.01,.005,.012])
    mid_tint=[0, 0, 0],
    high_tint=[0, 0, 0],
    # finishing
    halation=0.0, halation_threshold=0.75, halation_radius=0.012, halation_color=[1.0, 0.35, 0.12],
    bloom=0.0, bloom_radius=0.03,
    grain=0.0, grain_size=1.0, grain_chroma=0.15,
    vignette=0.0,
)

def V(h):  # helper to build hue dicts
    out = copy.deepcopy(DEFAULT["hue"]); out.update(h); return out

LOOKS = {
    "neutral": {},
    # Signature 'modern film' look: warm dense highlights, soft teal-leaning
    # shadows, olive greens, cyan-blue skies, rich but controlled saturation.
    "gr-cinema": dict(
        temp=0.06, crossover=0.35,
        hue=V(dict(red=[4, 1.0, 0.25], yellow=[-8, 0.85, 0.2], green=[-18, 0.7, 0.35],
                   cyan=[-6, 0.9, 0.2], blue=[-12, 0.85, 0.3], magenta=[-10, 0.7, 0.1])),
        density=0.45, skin_protect=0.85, skin_pull=0.35, sat=1.05,
        sat_shadow_roll=0.35, sat_high_roll=0.4,
        contrast=1.28, pivot=0.42, black=0.035, white=0.965,
        shadow_tint=[-0.012, 0.004, 0.014], mid_tint=[0.004, 0.0, -0.004], high_tint=[0.018, 0.006, -0.02],
        halation=0.18, bloom=0.06, grain=0.02, vignette=0.18,
    ),
    # Tungsten negative interpretation: warm, forgiving, low-light & interiors.
    "kodak-500t": dict(
        temp=0.10, crossover=0.5,
        hue=V(dict(red=[6, 1.05, 0.2], yellow=[-6, 0.9, 0.15], green=[-20, 0.65, 0.3],
                   cyan=[-4, 0.85, 0.15], blue=[-14, 0.8, 0.25])),
        density=0.35, skin_pull=0.3, sat=1.0, sat_shadow_roll=0.5, sat_high_roll=0.35,
        contrast=1.18, pivot=0.4, black=0.05, white=0.955,
        shadow_tint=[-0.016, 0.006, 0.02], high_tint=[0.025, 0.01, -0.02],
        halation=0.32, halation_threshold=0.68, bloom=0.1, grain=0.035, grain_size=1.4, vignette=0.22,
    ),
    # Daylight negative: clean, natural, gentle warmth, good for exteriors.
    "kodak-250d": dict(
        temp=0.03, crossover=0.2,
        hue=V(dict(yellow=[-5, 0.9, 0.15], green=[-14, 0.75, 0.25], blue=[-8, 0.9, 0.2])),
        density=0.3, skin_pull=0.25, sat=1.02, sat_shadow_roll=0.25, sat_high_roll=0.3,
        contrast=1.15, black=0.03, white=0.97,
        shadow_tint=[-0.006, 0.002, 0.008], high_tint=[0.012, 0.004, -0.012],
        halation=0.1, grain=0.02, vignette=0.12,
    ),
    # Fine-grain daylight: crisp, saturated, highest fidelity.
    "kodak-50d": dict(
        crossover=0.1,
        hue=V(dict(green=[-10, 0.85, 0.2], blue=[-6, 0.95, 0.2])),
        density=0.25, skin_pull=0.2, sat=1.08, sat_high_roll=0.25,
        contrast=1.22, black=0.015, white=0.985,
        high_tint=[0.006, 0.002, -0.006], halation=0.05, grain=0.01,
    ),
    # Tungsten 200T: cooler mid-ground between 500T and 250D, crisp night exteriors.
    "kodak-200t": dict(
        temp=-0.04, crossover=0.45,
        hue=V(dict(green=[-16, 0.7, 0.3], cyan=[-8, 0.95, 0.2], blue=[-10, 0.9, 0.3])),
        density=0.35, skin_pull=0.3, sat_shadow_roll=0.4, sat_high_roll=0.3,
        contrast=1.2, black=0.04, white=0.96,
        shadow_tint=[-0.018, 0.004, 0.024], high_tint=[0.02, 0.008, -0.016],
        halation=0.25, grain=0.028, vignette=0.18,
    ),
    # Print variations (use on top of a stock via --print, or alone)
    "print-o1": dict(  # neutral 2383-style print: S-curve, rolled shoulder
        contrast=1.25, pivot=0.43, black=0.025, white=0.97, sat_high_roll=0.3,
        shadow_tint=[-0.006, 0.0, 0.008], high_tint=[0.01, 0.004, -0.01],
    ),
    "print-o2": dict(  # warmer, denser print
        temp=0.05, density=0.3, contrast=1.3, pivot=0.42, black=0.03, white=0.96,
        sat_high_roll=0.35, shadow_tint=[-0.004, 0.002, 0.006], high_tint=[0.02, 0.008, -0.018],
    ),
    "print-o3": dict(  # punchier, cooler shadows
        contrast=1.4, pivot=0.45, black=0.02, white=0.975, sat_high_roll=0.3,
        shadow_tint=[-0.016, 0.004, 0.02], high_tint=[0.012, 0.004, -0.012],
    ),
}

def build_look(name=None, file=None, overrides=None):
    look = copy.deepcopy(DEFAULT)
    if name:
        if name not in LOOKS: sys.exit(f"unknown look '{name}'. try: {', '.join(LOOKS)}")
        look.update(copy.deepcopy(LOOKS[name]))
    if file:
        data = json.load(open(file))
        base = data.pop("base", None)
        if base: look = build_look(base)
        hue = data.pop("hue", None)
        look.update(data)
        if hue: look["hue"].update(hue)
    for kv in overrides or []:
        k, v = kv.split("=", 1)
        look[k] = json.loads(v)
    return look

# --------------------------------------------------------------------------
# Colour helpers
# --------------------------------------------------------------------------
def to_lin(x): return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
def to_srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055)
def luma(x): return x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722

def rgb_to_hsv(x):
    mx, mn = x.max(-1), x.min(-1); d = mx - mn
    h = np.zeros_like(mx); r, g, b = x[..., 0], x[..., 1], x[..., 2]
    nz = d > 1e-8
    rm = nz & (mx == r); gm = nz & (mx == g) & ~rm; bm = nz & ~rm & ~gm
    h[rm] = ((g - b)[rm] / d[rm]) % 6
    h[gm] = (b - r)[gm] / d[gm] + 2
    h[bm] = (r - g)[bm] / d[bm] + 4
    s = np.where(mx > 1e-8, d / np.maximum(mx, 1e-8), 0)
    return h * 60.0, s, mx

def hsv_to_rgb(h, s, v):
    h = (h % 360) / 60.0; i = np.floor(h).astype(int) % 6; f = h - np.floor(h)
    p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
    choices = [np.stack(c, -1) for c in
               [(v, t, p), (q, v, p), (p, v, t), (p, q, v), (t, p, v), (v, p, q)]]
    out = np.zeros(h.shape + (3,))
    for k in range(6): out[i == k] = choices[k][i == k]
    return out

CENTERS = dict(red=0, yellow=60, green=120, cyan=180, blue=240, magenta=300)
def hue_weight(h, c, width=38.0):
    d = np.abs(((h - c) + 180) % 360 - 180)
    return np.exp(-0.5 * (d / width) ** 2)

# --------------------------------------------------------------------------
# Pipeline (colour stages: operate on display-referred sRGB 0..1)
# --------------------------------------------------------------------------
def colour_stages(img, L):
    # 01-03 input + primaries in linear light
    lin = to_lin(np.clip(img, 0, 1)) * (2.0 ** L["exposure"])
    t, tn = L["temp"], L["tint"]
    lin = lin * np.array([1 + 0.18 * t, 1 - 0.12 * tn, 1 - 0.22 * t])
    x = to_srgb(lin)

    # 04 negative stock: channel crossover (warm highs / cool lows)
    if L["crossover"]:
        c = L["crossover"] * 0.06
        y = luma(x)[..., None]
        x = x + c * np.concatenate([y - 0.5, 0 * y, 0.5 - y], -1)
    if L["neg_sat"] != 1.0:
        y = luma(x)[..., None]; x = y + (x - y) * L["neg_sat"]
    x = np.clip(x, 0, 1)

    # 05 development: hue vectors, density, skin
    h, s, v = rgb_to_hsv(x)
    skin = hue_weight(h, L["skin_hue"], 16.0) * np.clip(s * 3, 0, 1) * L["skin_protect"]
    shield = 1 - skin
    dh = np.zeros_like(h); sm = np.zeros_like(h); dn = np.zeros_like(h); wsum = np.zeros_like(h)
    for name, c in CENTERS.items():
        sh, smul, dens = L["hue"][name]
        w = hue_weight(h, c)
        dh += w * sh; sm += w * (smul - 1); dn += w * dens; wsum += w
    wsum = np.maximum(wsum, 1e-6)
    h = h + shield * dh / wsum * np.minimum(wsum, 1)
    s = s * (1 + shield * sm / wsum * np.minimum(wsum, 1))
    if L["skin_pull"]:
        d = ((L["skin_hue"] - h) + 180) % 360 - 180
        h = h + d * hue_weight(h, L["skin_hue"], 22.0) * L["skin_pull"] * 0.5
    # subtractive density: saturated colours lose value, like dye layers
    dens = (L["density"] + shield * dn / wsum * np.minimum(wsum, 1) * 0.5)
    v = v * (1 - np.clip(dens, 0, 1) * 0.35 * np.clip(s, 0, 1) ** 1.3 * (0.4 + 0.6 * v))
    s = np.clip(s * L["sat"], 0, 1)
    s = s * (1 - L["sat_shadow_roll"] * np.clip(1 - v / 0.25, 0, 1))
    s = s * (1 - L["sat_high_roll"] * np.clip((v - 0.7) / 0.3, 0, 1) ** 1.5)
    x = hsv_to_rgb(h, np.clip(s, 0, 1), np.clip(v, 0, 1))

    # 07 print: S-curve around pivot, lifted black, rolled white
    k = L["contrast"]
    if k != 1.0:
        g = 4.0 * k; p = L["pivot"]
        sig = lambda z: 1 / (1 + np.exp(-g * (z - p)))
        lo, hi = sig(0.0), sig(1.0)
        curve = (sig(x) - lo) / (hi - lo)
        a = min(1.0, (k - 1.0) * 2.5)
        x = x * (1 - a) + curve * a
    x = L["black"] + x * (L["white"] - L["black"])
    y = luma(x)[..., None]
    sw = np.clip(1 - y / 0.45, 0, 1) ** 2
    hw = np.clip((y - 0.55) / 0.45, 0, 1) ** 2
    mw = 1 - sw - hw
    x = x + sw * np.array(L["shadow_tint"]) + mw * np.array(L["mid_tint"]) + hw * np.array(L["high_tint"])
    return np.clip(x, 0, 1)

def blur(arr, radius_px):
    out = np.empty_like(arr)
    for c in range(arr.shape[-1]):
        im = Image.fromarray(np.clip(arr[..., c] * 255, 0, 255).astype(np.uint8))
        out[..., c] = np.asarray(im.filter(ImageFilter.GaussianBlur(radius_px)), dtype=np.float32) / 255
    return out

def finishing(x, L, seed=7):
    H, W = x.shape[:2]; diag = math.hypot(H, W)
    lin = to_lin(x)
    if L["halation"]:
        y = luma(lin)[..., None]
        m = np.clip((y - L["halation_threshold"]) / (1 - L["halation_threshold"]), 0, 1)
        glow = blur(np.repeat(m, 3, -1), L["halation_radius"] * diag)
        lin = lin + glow * np.array(L["halation_color"]) * L["halation"]
    if L["bloom"]:
        b = blur(np.clip(lin, 0, 1), L["bloom_radius"] * diag)
        lin = lin + (b - lin).clip(0) * L["bloom"]
    x = to_srgb(lin)
    if L["vignette"]:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2)) / math.sqrt(2)
        x = x * (1 - L["vignette"] * np.clip(r, 0, 1) ** 2.2)[..., None]
    if L["grain"]:
        rng = np.random.default_rng(seed)
        n = rng.standard_normal((H, W, 3)).astype(np.float32)
        if L["grain_size"] > 1.0:
            n = (blur(n * 0.18 + 0.5, (L["grain_size"] - 1.0) * 0.9) - 0.5) / 0.18 * 0.85
        mono = n[..., :1]
        n = mono * (1 - L["grain_chroma"]) + n * L["grain_chroma"]
        y = luma(x)[..., None]
        x = x + n * L["grain"] * (0.35 + 1.3 * y * (1 - y) * 2)
    return np.clip(x, 0, 1)

def load(path):
    return np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255.0
def save(arr, path):
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, quality=95)

def apply(img, L, finish=True):
    x = colour_stages(img.astype(np.float64), L)
    return finishing(x, L) if finish else x

# --------------------------------------------------------------------------
# Analysis / matching
# --------------------------------------------------------------------------
def fingerprint(img):
    y = luma(img); h, s, v = rgb_to_hsv(img)
    bands = dict(shadows=y < 0.25, mids=(y >= 0.25) & (y < 0.7), highs=y >= 0.7)
    fp = dict(
        black_point=float(np.percentile(y, 0.5)), p05=float(np.percentile(y, 5)),
        median=float(np.median(y)), p95=float(np.percentile(y, 95)),
        white_point=float(np.percentile(y, 99.5)),
        contrast_spread=float(np.percentile(y, 90) - np.percentile(y, 10)),
        tint={}, saturation={},
    )
    for k, m in bands.items():
        if m.sum() < 50:
            fp["tint"][k] = [0, 0, 0]; fp["saturation"][k] = 0; continue
        fp["tint"][k] = [round(float(c), 4) for c in (img[m] - y[m][:, None]).mean(0)]
        fp["saturation"][k] = round(float(s[m].mean()), 4)
    hist = np.zeros(12)
    idx = (h // 30).astype(int) % 12
    np.add.at(hist, idx.ravel(), (s * v).ravel())
    hist = hist / max(hist.sum(), 1e-6)
    fp["hue_energy"] = {f"{i*30}-{i*30+30}": round(float(hh), 3) for i, hh in enumerate(hist)}
    return fp

def match(ref, src, base):
    a, b = fingerprint(ref), fingerprint(src)
    L = build_look(base) if base else copy.deepcopy(DEFAULT)
    L["black"] = round(max(0.0, a["black_point"] - b["black_point"] * 0.5), 4)
    L["white"] = round(min(1.0, max(0.85, a["white_point"] + (1 - b["white_point"]) * 0.5)), 4)
    ratio = a["contrast_spread"] / max(b["contrast_spread"], 1e-3)
    L["contrast"] = round(float(np.clip(1 + (ratio - 1) * 1.5, 0.8, 1.6)), 3)
    for band, key in [("shadows", "shadow_tint"), ("mids", "mid_tint"), ("highs", "high_tint")]:
        L[key] = [round(float(r - s_), 4) for r, s_ in zip(a["tint"][band], b["tint"][band])]
    sa = np.mean(list(a["saturation"].values())); sb = np.mean(list(b["saturation"].values()))
    L["sat"] = round(float(np.clip(sa / max(sb, 1e-3), 0.5, 1.6)), 3)
    if a["saturation"]["highs"] < a["saturation"]["mids"] * 0.6: L["sat_high_roll"] = 0.45
    if a["saturation"]["shadows"] < a["saturation"]["mids"] * 0.6: L["sat_shadow_roll"] = 0.45
    return L, a, b

# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def write_cube(path, L, size=33, title="look"):
    r = np.linspace(0, 1, size)
    b, g, rr = np.meshgrid(r, r, r, indexing="ij")  # red fastest
    grid = np.stack([rr, g, b], -1).reshape(-1, 1, 3)
    out = colour_stages(grid, L).reshape(-1, 3)
    with open(path, "w") as f:
        f.write(f'TITLE "{title}"\n# Rec.709/sRGB display in -> out. Apply after a CST to Rec.709 (Gamma 2.4).\n')
        f.write(f"LUT_3D_SIZE {size}\nDOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n")
        for p in out: f.write(f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    def look_args(p):
        p.add_argument("--look"); p.add_argument("--look-file")
        p.add_argument("--set", nargs="*", default=[], help="key=json overrides, e.g. density=0.5")
    g = sp.add_parser("grade"); g.add_argument("src"); g.add_argument("dst"); look_args(g)
    g.add_argument("--no-finish", action="store_true"); g.add_argument("--mix", type=float, default=1.0)
    g.add_argument("--max-size", type=int, default=0)
    l = sp.add_parser("lut"); l.add_argument("dst"); look_args(l); l.add_argument("--size", type=int, default=33)
    a = sp.add_parser("analyze"); a.add_argument("images", nargs="+")
    m = sp.add_parser("match"); m.add_argument("--ref", required=True, nargs="+"); m.add_argument("--src", required=True)
    m.add_argument("--base"); m.add_argument("-o", "--out", required=True)
    sp.add_parser("looks")
    s = sp.add_parser("sheet"); s.add_argument("src"); s.add_argument("dst"); s.add_argument("--width", type=int, default=640)
    args = ap.parse_args()

    if args.cmd == "looks":
        for k in LOOKS: print(k)
    elif args.cmd == "grade":
        L = build_look(args.look, args.look_file, args.set)
        img = load(args.src)
        if args.max_size and max(img.shape[:2]) > args.max_size:
            im = Image.open(args.src).convert("RGB"); im.thumbnail((args.max_size,) * 2)
            img = np.asarray(im, dtype=np.float32) / 255
        out = apply(img, L, not args.no_finish)
        if args.mix < 1: out = img + (out - img) * args.mix
        save(out, args.dst); print(f"wrote {args.dst}")
    elif args.cmd == "lut":
        L = build_look(args.look, args.look_file, args.set)
        write_cube(args.dst, L, args.size, args.look or "custom"); print(f"wrote {args.dst}")
    elif args.cmd == "analyze":
        for p in args.images:
            print(json.dumps({"image": p, **fingerprint(load(p))}, indent=2))
    elif args.cmd == "match":
        refs = [load(p) for p in args.ref]
        # average multiple references by stacking small thumbnails
        thumbs = []
        for p in args.ref:
            im = Image.open(p).convert("RGB"); im.thumbnail((512, 512))
            thumbs.append(np.asarray(im, dtype=np.float32).reshape(-1, 1, 3) / 255)
        ref = np.concatenate(thumbs, 0)
        L, fa, fb = match(ref, load(args.src), args.base)
        json.dump(L, open(args.out, "w"), indent=2)
        print(json.dumps(dict(reference=fa, source=fb), indent=2)); print(f"wrote {args.out}")
    elif args.cmd == "sheet":
        im = Image.open(args.src).convert("RGB"); im.thumbnail((args.width, args.width))
        img = np.asarray(im, dtype=np.float32) / 255
        tiles = [("original", img)] + [(k, apply(img, build_look(k))) for k in LOOKS if k != "neutral"]
        from PIL import ImageDraw
        h, w = img.shape[:2]; cols = 3; rows = math.ceil(len(tiles) / cols)
        sheet = Image.new("RGB", (cols * w, rows * (h + 24)), (12, 12, 12))
        d = ImageDraw.Draw(sheet)
        for i, (name, t) in enumerate(tiles):
            x0, y0 = (i % cols) * w, (i // cols) * (h + 24)
            sheet.paste(Image.fromarray((np.clip(t, 0, 1) * 255).astype(np.uint8)), (x0, y0 + 24))
            d.text((x0 + 8, y0 + 6), name, fill=(230, 230, 230))
        sheet.save(args.dst, quality=92); print(f"wrote {args.dst}")

if __name__ == "__main__":
    main()
