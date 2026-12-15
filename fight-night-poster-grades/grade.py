"""Fight-night poster grades, following the reel's five sports-poster traits:
strong angle (chosen in selection), motion-blurred background, one colour over the
whole frame, micrographics in the negative space, one giant title."""
import sys, random, math
from pathlib import Path
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
from rembg import remove, new_session

RAW = Path(sys.argv[1]); OUT = Path(sys.argv[2]); SET = sys.argv[3] if len(sys.argv) > 3 else "bib11"
(OUT / "posters").mkdir(parents=True, exist_ok=True)
(OUT / "grades").mkdir(parents=True, exist_ok=True)
W, H = 2160, 2700
TITLE = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
TITLE_I = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf"
MONO_B = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"
SESSION = new_session("u2net_human_seg")

def hx(h): h = h.lstrip("#"); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], np.float32)

# name, file, title, look (shadow, mid, high), accent, blur, focus(x,y), title layout
SETS = {}
SETS["bib11"] = dict(event="BATTLE IN BELHAVEN 11", date="FIGHT NIGHT  07.06.2026", shots=[
 ("01_crimson_champ", "dale pics81.JPG", "CHAMP", ("#0a0000", "#b0101a", "#ffd9c8"), "#ff2a2a", ("dir", 0), (0.5, 0.42), ("behind", 0.14, 0.94)),
 ("02_electric_blue", "lew pics11.JPG", "RIVALS", ("#00030f", "#1446ff", "#d8f0ff"), "#4fd2ff", ("zoom", 0), (0.5, 0.40), "vertical"),
 ("03_acid_green", "lew pics162.JPG", "WAR", ("#010800", "#2f8a00", "#e9ffb0"), "#b6ff00", ("dir", 15), (0.62, 0.45), ("behind", 0.30, 0.94)),
 ("04_gold_amber", "lew pics42.JPG", "11", ("#0a0500", "#a8640a", "#fff0c4"), "#ffb400", ("dir", -20), (0.5, 0.48), ("behind", 0.34, 0.66)),
 ("05_neon_magenta", "lew pics312.JPG", "WALKOUT", ("#0d0010", "#b0107a", "#ffd6f2"), "#ff3cc8", ("dir", 90), (0.47, 0.5), "vertical"),
 ("06_cobalt_pride", "lew pics297.JPG", "PRIDE", ("#000616", "#0a3c9c", "#e6eeff"), "#ffffff", ("zoom", 0), (0.5, 0.5), "bottom"),
 ("07_burnt_orange", "lew pics57.JPG", "VICTORY", ("#0c0300", "#c2480a", "#ffe6cc"), "#ff6a00", ("dir", 75), (0.42, 0.42), "top"),
 ("08_teal_focus", "lew pics342.JPG", "FOCUS", ("#000a0a", "#0a7a78", "#dcfff8"), "#00ffd5", ("dir", 0), (0.55, 0.45), "bottom"),
 ("09_ultraviolet", "lew pics192.JPG", "CLINCH", ("#06000f", "#5a18c8", "#eadcff"), "#a46bff", ("zoom", 0), (0.5, 0.45), ("behind", 0.13, 0.94)),
 ("10_mono_red", "lew pics867.JPG", "SHOWTIME", ("#000000", "#6e6e6e", "#ffffff"), "#ff1e1e", ("dir", 10), (0.5, 0.42), "top"),
])
SETS["bib12"] = dict(event="BATTLE IN BELHAVEN 12", date="FIGHT NIGHT", shots=[
 ("11_cyanotype", "Marc_153of170.jpg", "MAIN EVENT", ("#00101f", "#1b5fa8", "#eef6ff"), "#9fd3ff", ("zoom", 0), (0.5, 0.42), "top"),
 ("12_chrome_yellow", "Marc_84of170.jpg", "12", ("#000000", "#7a7a7a", "#ffffff"), "#ffe600", ("dir", 0), (0.55, 0.45), ("behind", 0.22, 0.52)),
 ("13_tobacco_sepia", "Marc_46of170.jpg", "CORNER", ("#0d0703", "#7a4a22", "#f7e3c6"), "#f3d3a2", ("dir", 20), (0.45, 0.5), "top"),
 ("14_toxic_yellow", "Fight7_82of90.jpg", "BELIEVE", ("#0a0900", "#8f7f00", "#fffbd6"), "#fff200", ("zoom", 0), (0.5, 0.42), "bottom"),
 ("15_lava_heatmap", "Fight7_64of90.jpg", "GRIT", ("#0a0000", "#c41e00", "#ffe94a"), "#ffe600", ("dir", 0), (0.5, 0.5), "bottom"),
 ("16_ice", "Fight8_41of81.jpg", "GUARD UP", ("#000814", "#3f7396", "#f2fcff"), "#bff3ff", ("dir", -25), (0.5, 0.45), "bottom"),
 ("17_emerald", "Kyle_22of215.jpg", "READY", ("#000d06", "#0b7a46", "#dbffec"), "#00ff88", ("dir", 0), (0.5, 0.42), ("behind", 0.22, 0.94)),
 ("18_riso_halftone", "Pre_2of6.jpg", "LIVE", ("#14146b", "#ff4f9a", "#fff2f7"), "#3d5afe", ("dir", 0), (0.42, 0.5), "top"),
 ("19_bordeaux", "Nathan_21of204.jpg", "ENTER", ("#0d0006", "#6e0f36", "#ffd8e8"), "#ff2e6e", ("zoom", 0), (0.5, 0.45), "bottom"),
 ("20_indigo_night", "Marc_119of170.jpg", "THE RING", ("#03001a", "#2b2aa8", "#e2e6ff"), "#7c83ff", ("dir", 0), (0.42, 0.5), "top"),
])
SETS["ro2"] = dict(event="RIVALS OPEN 2", date="TOURNAMENT", shots=[
 ("21_coral_kick", "RO_327.jpg", "KICK", ("#120403", "#d2452f", "#ffe6d9"), "#ff7a5c", ("dir", 0), (0.5, 0.5), ("behind", 0.13, 0.94)),
 ("22_cobalt_gold_winner", "RO_398.jpg", "WINNER", ("#00062b", "#1d3fbf", "#fff1c2"), "#ffc93c", ("zoom", 0), (0.5, 0.45), "bottom"),
 ("23_mint_grin", "RO_212.jpg", "GRIN", ("#001410", "#1f8f78", "#e8fff8"), "#7dffd6", ("dir", 0), (0.55, 0.45), "top"),
 ("24_rust_rivals", "RO_163.jpg", "RIVALS", ("#120600", "#9a3d0c", "#ffe2c4"), "#ff8a2b", ("zoom", 0), (0.45, 0.45), "vertical"),
 ("25_electric_lilac", "RO_510.jpg", "IMPACT", ("#0c0018", "#7a3bd1", "#f4e9ff"), "#d7a8ff", ("zoom", 0), (0.45, 0.4), "bottom"),
 ("26_silver_respect", "RO_559.jpg", "RESPECT", ("#050505", "#6b6b6b", "#f5f5f5"), "#ffffff", ("dir", 15), (0.5, 0.45), "bottom"),
 ("27_scarlet_champions", "RO_635.jpg", "CHAMPIONS", ("#140000", "#b0001e", "#ffe0e4"), "#ff2847", ("dir", -15), (0.5, 0.5), "top"),
 ("28_steel_cyan_strike", "RO_200.jpg", "STRIKE", ("#00090f", "#155e75", "#e6fbff"), "#22d3ee", ("dir", 0), (0.5, 0.45), "bottom"),
 ("29_brass_pressure", "RO_675.jpg", "PRESSURE", ("#0d0800", "#8c6418", "#fff4d6"), "#ffcf4a", ("zoom", 0), (0.55, 0.45), "top"),
 ("30_olive_still", "RO_382.jpg", "STILL", ("#070a02", "#55632a", "#f1f6dc"), "#c6e05a", ("dir", 0), (0.5, 0.45), ("behind", 0.22, 0.9)),
])
SETS["bib12_action"] = dict(event="BATTLE IN BELHAVEN 12", date="FIGHT NIGHT", shots=[
 ("31_blood_orange", "Nathan_143of204.jpg", "SWING", ("#1a0500", "#ff5a0a", "#fff6e8"), "#ff6a00", ("dir", 0), (0.5, 0.45), "top"),
 ("32_pacific", "Fight8_25of81.jpg", "LOCKED IN", ("#000a14", "#1a86ad", "#f0fcff"), "#3ad1ff", ("dir", 0), (0.5, 0.4), "bottom"),
 ("33_hot_pink_war", "Fight7_46of90.jpg", "WAR", ("#12000a", "#c2186b", "#ffe3f1"), "#ff3d9a", ("zoom", 0), (0.5, 0.4), ("behind", 0.2, 0.9)),
 ("34_crimson_noir", "Fight7_28of90.jpg", "CLINCH", ("#080000", "#7d0a0a", "#ffe9e0"), "#ff3b30", ("dir", 0), (0.5, 0.45), "bottom"),
 ("35_acid_lime", "Nathan_62of204.jpg", "HOOK", ("#030800", "#4f7d00", "#f4ffd9"), "#b6ff00", ("dir", -15), (0.5, 0.42), "bottom"),
])
CFG = SETS[SET]; SHOTS = CFG["shots"]

def crop45(img, fx, fy):
    w, h = img.size; t = W / H
    if w / h > t: cw, ch = int(h * t), h
    else: cw, ch = w, int(w / t)
    x = min(max(int(fx * w - cw / 2), 0), w - cw); y = min(max(int(fy * h - ch / 2), 0), h - ch)
    return img.crop((x, y, x + cw, y + ch)).resize((W, H), Image.LANCZOS)

def subject_mask(img):
    small = img.resize((W // 2, H // 2))
    m = remove(small, session=SESSION, only_mask=True)
    m = np.asarray(m.resize((W, H), Image.BILINEAR), np.float32) / 255
    m = cv2.GaussianBlur(m, (0, 0), 3)
    return np.clip((m - 0.15) / 0.6, 0, 1)

def motion_blur(a, kind, ang):
    if kind == "dir":
        L = 161; k = np.zeros((L, L), np.float32); k[L // 2, :] = 1
        R = cv2.getRotationMatrix2D((L / 2 - .5, L / 2 - .5), ang, 1); k = cv2.warpAffine(k, R, (L, L)); k /= k.sum()
        return cv2.filter2D(a, -1, k)
    acc = np.zeros_like(a); n = 14  # radial zoom blur
    for i in range(n):
        s = 1 + 0.09 * i / n
        M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, s)
        acc += cv2.warpAffine(a, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return acc / n

def grade(a, look):
    lum = (a @ np.array([.2126, .7152, .0722], np.float32)) / 255
    lum = np.clip((lum - 0.03) / 0.92, 0, 1)
    lum = lum * lum * (3 - 2 * lum)  # S-curve contrast
    s, m, h = (hx(c) for c in look)
    lo = np.clip(lum * 2, 0, 1)[..., None]; hi = np.clip(lum * 2 - 1, 0, 1)[..., None]
    out = np.where(lum[..., None] < .5, s + (m - s) * lo, m + (h - m) * hi)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.55 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.2
    out *= np.clip(v, 0.35, 1)[..., None]
    rng = np.random.default_rng(7)
    out += rng.normal(0, 7, (H, W, 1)).astype(np.float32)
    return np.clip(out, 0, 255)

def halftone(g, look, cell=18):
    lum = (g @ np.array([.2126, .7152, .0722], np.float32)) / 255
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    c, s_ = math.cos(math.radians(45)), math.sin(math.radians(45))
    u = ((xx * c + yy * s_) % cell) / cell - .5; v = ((-xx * s_ + yy * c) % cell) / cell - .5
    dot = np.sqrt(u * u + v * v)  # 0..0.7
    ink = (dot < (1 - lum) * 0.62).astype(np.float32)
    ink = cv2.GaussianBlur(ink, (0, 0), 0.8)[..., None]
    paper, inkc = hx(look[2]), hx(look[0]); mid = hx(look[1])
    base = paper * (1 - ink) + inkc * ink
    tint = np.clip(lum * 1.6, 0, 1)[..., None] * (1 - lum[..., None])
    return np.clip(base * (1 - 0.55 * tint) + mid * 0.55 * tint, 0, 255)

def fit_font(path, text, width, max_size=2400):
    lo, hi = 20, max_size
    while lo < hi:
        mid = (lo + hi + 1) // 2; f = ImageFont.truetype(path, mid)
        b = f.getbbox(text)
        if b[2] - b[0] <= width: lo = mid
        else: hi = mid - 1
    return ImageFont.truetype(path, lo)

def title_layer(text, accent, layout):
    ty, tw = 0.30, 0.94
    if isinstance(layout, tuple): layout, ty, tw = layout
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    col = tuple(int(c) for c in hx(accent)) + (255,)
    if layout == "vertical":
        tmp = Image.new("RGBA", (H, W // 2), (0, 0, 0, 0)); td = ImageDraw.Draw(tmp)
        f = fit_font(TITLE, text, int(H * 0.80)); b = f.getbbox(text)
        td.text(((H - (b[2] - b[0])) * 0.72 - b[0], (W // 2 - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=col)
        tmp = tmp.rotate(90, expand=True); lay.alpha_composite(tmp, (W - tmp.width + 60, 0))
        return lay
    f = fit_font(TITLE_I if layout == "top" else TITLE, text, int(W * tw)); b = f.getbbox(text)
    th = b[3] - b[1]
    y = {"behind": H * ty - th / 2, "top": 190, "bottom": H - th - 430}[layout]
    d.text(((W - (b[2] - b[0])) / 2 - b[0], y - b[1]), text, font=f, fill=col)
    return lay

def micrographics(img, name, src, accent, title):
    d = ImageDraw.Draw(img); rnd = random.Random(name)
    ac = tuple(int(c) for c in hx(accent)); wh = (235, 235, 235)
    sm = ImageFont.truetype(MONO, 30); xs = ImageFont.truetype(MONO, 24); bd = ImageFont.truetype(MONO_B, 34)
    M = 80
    # corner registration marks
    for x, y in [(M, M), (W - M, M), (M, H - M), (W - M, H - M)]:
        d.line([(x - 26, y), (x + 26, y)], fill=wh, width=3); d.line([(x, y - 26), (x, y + 26)], fill=wh, width=3)
        d.ellipse([x - 12, y - 12, x + 12, y + 12], outline=wh, width=2)
    # top info strip
    d.text((M + 50, M - 16), f"RIVALS // {CFG['event']}", font=bd, fill=wh)
    d.text((W - M - 50 - d.textlength(CFG["date"], font=sm), M - 12), CFG["date"], font=sm, fill=wh)
    # spec table bottom-left
    rows = [("EVENT", CFG["event"]), ("PROMO", "RIVALS"), ("FRAME", src.replace(" ", "_").upper()),
            ("LOOK", name.split("_", 1)[1].replace("_", " ").upper()), ("STUDIO", "BULLETPROOF STUDIOS")]
    y0 = H - M - 70 - len(rows) * 40
    d.line([(M + 50, y0 - 18), (M + 560, y0 - 18)], fill=ac, width=4)
    for i, (k, v) in enumerate(rows):
        d.text((M + 50, y0 + i * 40), f"{k:<7}", font=xs, fill=ac); d.text((M + 190, y0 + i * 40), v, font=xs, fill=wh)
    # barcode bottom-right
    bx, by, bh = W - M - 50 - 420, H - M - 210, 110; x = bx
    while x < bx + 420:
        w = rnd.choice([2, 3, 4, 6]); d.rectangle([x, by, x + w - 1, by + bh], fill=wh); x += w + rnd.choice([3, 4, 6])
    d.text((bx, by + bh + 10), f"{rnd.randrange(10**11, 10**12)}  {title}", font=xs, fill=wh)
    # side ticker + ruler
    for i in range(0, 60):
        yy = 420 + i * 30; L = 30 if i % 5 == 0 else 14
        d.line([(M - 30, yy), (M - 30 + L, yy)], fill=wh, width=2)
    side = Image.new("RGBA", (1400, 40), (0, 0, 0, 0))
    ImageDraw.Draw(side).text((0, 0), f"■ {title} ■ FRAME {rnd.randrange(100, 999)} ■ 4:5 ■ ISO GRADE ■ NO.{name[:2]}", font=xs, fill=wh + (255,))
    img.alpha_composite(side.rotate(-90, expand=True), (W - M + 4, 430))
    # crosshair near subject + accent square
    d.rectangle([M + 50, 300, M + 80, 330], fill=ac)
    d.text((M + 100, 300), f"NO.{name[:2]}", font=sm, fill=wh)

for name, src, title, look, accent, (bk, ba), (fx, fy), layout in SHOTS:
    img = crop45(ImageOps.exif_transpose(Image.open(RAW / src)).convert("RGB"), fx, fy)
    a = np.asarray(img, np.float32)
    m = subject_mask(img)[..., None]
    blurred = motion_blur(a, bk, ba)
    comp = a * m + blurred * (1 - m)
    g = grade(comp, look)
    if "halftone" in name: g = halftone(g, look)
    Image.fromarray(g.astype(np.uint8)).save(OUT / "grades" / f"{name}.jpg", quality=93)
    bg = Image.fromarray(g.astype(np.uint8)).convert("RGBA")
    tl = title_layer(title, accent, layout)
    poster = Image.alpha_composite(bg, tl)
    if (layout[0] if isinstance(layout, tuple) else layout) in ("behind", "vertical"):  # subject in front of the title for depth
        subj = bg.copy(); subj.putalpha(Image.fromarray((m[..., 0] * 255).astype(np.uint8)))
        poster = Image.alpha_composite(poster, subj)
    micrographics(poster, name, Path(src).stem, accent, title)
    poster.convert("RGB").save(OUT / "posters" / f"{name}.jpg", quality=93)
    print("done", name, flush=True)
