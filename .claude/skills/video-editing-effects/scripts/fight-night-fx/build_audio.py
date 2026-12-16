#!/usr/bin/env python3
"""Sound design for the Rivals Fight Night edit: synthesized SFX + ringside audio, frame-synced."""
import subprocess, os, wave
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
SR = 48000
LEN = 20.6
N = int(LEN * SR)
rng = np.random.default_rng(7)
mix = np.zeros((N, 2), np.float32)


def t_(d):
    return np.arange(int(d * SR)) / SR


def add(sig, at, gain=1.0, pan=0.0):
    if sig.ndim == 1:
        l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
        sig = np.stack([sig * l * 1.41, sig * r * 1.41], 1)
    i = int(at * SR)
    j = min(N, i + len(sig))
    if j > i:
        mix[i:j] += sig[: j - i] * gain


def lp(x, a):  # one-pole low-pass, a in (0,1): smaller = darker
    y = np.empty_like(x); acc = 0.0
    for k in range(len(x)):
        acc += a * (x[k] - acc); y[k] = acc
    return y


def lp_fast(x, cutoff):
    """FFT brick-ish low-pass (fast)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / (1 + (f / cutoff) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def bp_fast(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4))
    return np.fft.irfft(X, len(x)).astype(np.float32)


def env(n, a, r):
    e = np.ones(n, np.float32)
    na = max(1, int(a * SR)); nr = max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr) ** 2
    return e


def impact(size=1.0):
    """Sub drop + body thump + transient crack."""
    d = 0.9 * size
    t = t_(d)
    f = 38 + 110 * np.exp(-t * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5 / size)
    body = lp_fast(rng.standard_normal(len(t)), 900) * np.exp(-t * 22)
    crack = bp_fast(rng.standard_normal(len(t)), 1500, 9000) * np.exp(-t * 70)
    s = sub * 1.0 + body * 0.9 + crack * 0.5
    return np.tanh(s * 1.6) * 0.8


def punch():
    t = t_(0.35)
    thud = lp_fast(rng.standard_normal(len(t)), 600) * np.exp(-t * 30)
    slap = bp_fast(rng.standard_normal(len(t)), 2000, 7000) * np.exp(-t * 90)
    low = np.sin(2 * np.pi * (70 + 60 * np.exp(-t * 30)) * t) * np.exp(-t * 14)
    return np.tanh((thud * 1.2 + slap * 0.6 + low) * 1.5) * 0.7


def whoosh(d=0.45, lo=300, hi=4000, rise=True):
    t = t_(d)
    n = rng.standard_normal(len(t))
    # sweep by crossfading 3 bands
    b1, b2, b3 = bp_fast(n, lo, lo * 3), bp_fast(n, lo * 3, hi / 2), bp_fast(n, hi / 2, hi)
    p = t / d if rise else 1 - t / d
    s = b1 * (1 - p) + b2 * np.sin(np.pi * p) + b3 * p
    e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 if not rise else (t / d) ** 2.2
    return s * e * 1.4


def riser(d=1.5):
    t = t_(d)
    f = 120 * (12 ** (t / d))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    noise = bp_fast(rng.standard_normal(len(t)), 800, 8000) * 0.5
    return (tone + noise) * (t / d) ** 2.5


def reverse_swell(d=1.2):
    t = t_(d)
    n = bp_fast(rng.standard_normal(len(t)), 3000, 14000)
    return n * np.exp((t - d) * 4.5) * 0.9


def glitch(d=0.12):
    t = t_(d)
    f = rng.choice([220, 440, 880, 1760])
    sq = np.sign(np.sin(2 * np.pi * f * t)) * 0.3
    bit = np.round(rng.standard_normal(len(t)) * 2) / 4
    gate = (np.floor(t * 120) % 2)
    return (sq + bit * 0.4) * gate * env(len(t), 0.002, 0.02)


def click():
    t = t_(0.06)
    return bp_fast(rng.standard_normal(len(t)), 2000, 12000) * np.exp(-t * 120) * 0.9


def shimmer(d=1.4):
    t = t_(d)
    f = 900 * (2.6 ** (t / d))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 14 * t)
    return s * trem * env(len(t), 0.3, 0.4) * 0.12


def tinnitus(d=0.9):
    t = t_(d)
    return np.sin(2 * np.pi * 3900 * t) * env(len(t), 0.02, 0.5) * 0.05


def bell(d=1.6):
    t = t_(d)
    partials = [(1.0, 1.0), (2.76, 0.5), (5.4, 0.25), (8.93, 0.12)]
    s = sum(a * np.sin(2 * np.pi * 720 * m * t) * np.exp(-t * (2.2 + m)) for m, a in partials)
    return s * 0.35


def kick():
    t = t_(0.3)
    return np.sin(2 * np.pi * np.cumsum(45 + 90 * np.exp(-t * 35)) / SR) * np.exp(-t * 11) * 0.9


def hat():
    t = t_(0.05)
    return bp_fast(rng.standard_normal(len(t)), 7000, 16000) * np.exp(-t * 90) * 0.25


# ---------- bed: dark drone + heartbeat + pulse ----------
t = t_(LEN)
drone = (np.sin(2 * np.pi * 41.2 * t) + 0.5 * np.sin(2 * np.pi * 61.7 * t + 0.4 * np.sin(2 * np.pi * 0.2 * t)))
air = lp_fast(rng.standard_normal(len(t)), 400) * 0.6
bed = (drone * 0.18 + air * 0.12) * np.clip(t / 1.0, 0, 1)
add(bed, 0, 0.9)
for hb in [0.0, 0.85]:  # heartbeat intro
    add(kick(), hb, 0.6); add(kick(), hb + 0.22, 0.4)
# pulse beat 120 BPM from the walkout to the knockdown
b = 2.0
while b < 16.8:
    if not any(abs(b - x) < 0.2 for x in (10.22, 14.5)):
        add(kick(), b, 0.45)
    add(hat(), b + 0.25, 0.8, pan=0.3)
    b += 0.5

# ---------- events (seconds on the edit timeline) ----------
for x in [0.0, 0.16, 0.32, 0.48, 0.64]:            # 1 pixel assemble
    add(glitch(0.1), x, 0.7, pan=rng.uniform(-.6, .6))
add(riser(1.5), 0.5, 0.6)
add(whoosh(0.35), 1.65, 0.8); add(impact(0.8), 2.0, 0.9)  # cut to walkout
add(whoosh(0.5, 200, 2500, rise=False), 3.3, 0.8)  # 2 melt (falling sweep)
add(impact(0.7), 3.8, 0.8)
add(shimmer(1.4), 3.8, 1.0)                         # 3 hotspot flare
add(whoosh(0.3), 5.0, 0.7)
add(punch(), 5.62, 1.0); add(impact(0.9), 5.64, 0.7)  # 4 mosaic hit
add(glitch(0.2), 5.64, 0.6)
add(whoosh(0.32, 1000, 12000), 6.75, 1.0)           # 5 stretch wipe zip
add(punch(), 7.29, 1.0, -0.2); add(punch(), 7.61, 0.9, 0.2)  # 6 shake hits
add(impact(0.8), 8.42, 0.9)                         # knee in the clinch
add(riser(1.2), 8.57, 0.7)                          # 7 build into the kick
add(reverse_swell(1.0), 9.22, 0.8)
add(whoosh(1.1, 120, 1500, rise=False), 9.77, 0.9)  # slow-mo leg whoosh
add(impact(1.6), 10.22, 1.3); add(punch(), 10.21, 1.0)  # impact frame
add(shimmer(0.9), 10.3, 0.6)                        # dust sparkle
for x in np.arange(11.44, 13.0, 0.393):              # 8 minimax grind pulses
    add(glitch(0.08), x, 0.5, pan=rng.uniform(-.5, .5))
add(punch(), 11.5, 0.8)
for x in [13.0, 13.08, 13.16, 13.24, 13.32]:         # 9 one framers
    add(click(), x, 1.0, pan=rng.uniform(-.7, .7))
add(reverse_swell(1.1), 13.4, 0.9)                  # knockdown
add(impact(1.8), 14.5, 1.2)
add(whoosh(1.2, 100, 1200, rise=False), 14.55, 0.8)
add(impact(1.2), 15.92, 1.1); add(click(), 15.92, 1.2)  # freeze + outline
add(tinnitus(0.9), 15.95, 1.0)
add(impact(2.0), 17.2, 1.3)                          # 10 hyperspace finale
add(riser(2.0), 17.25, 0.9)
add(whoosh(2.0, 300, 9000), 17.3, 0.8)
add(impact(1.5), 19.3, 1.2)                          # flash to end card
add(bell(1.4), 19.3, 1.0); add(bell(1.2), 19.75, 0.9)


# ---------- ringside audio from the real clips ----------
def clip_audio(name, ss, d):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(d), "-i",
                          os.path.join(ROOT, "raw", name + ".mp4"), "-vn", "-ac", "2", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = len(a); f = int(0.03 * SR)
    a[:f] *= np.linspace(0, 1, f)[:, None]; a[-f:] *= np.linspace(1, 0, f)[:, None]
    return a


ring = [("dale321", 0.6, 2.0, 0.0), ("dale300", 0.0, 1.8, 2.0), ("dale327", 1.4, 1.4, 3.8),
        ("lew14", 0.0, 1.6, 5.2), ("lew13", 3.4, 2.2, 7.12), ("lew7", 15.0, 0.45, 9.32),
        ("lew7", 15.85, 0.45, 10.97), ("lew6", 9.9, 1.56, 11.44), ("lew6", 18.5, 0.5, 13.4)]
ringbus = np.zeros_like(mix)
for n, ss, d, at in ring:
    a = clip_audio(n, ss, d)
    i = int(at * SR); ringbus[i:i + len(a)] += a[: N - i]
peak = np.abs(ringbus).max() or 1
mix += ringbus / peak * 0.35

# smash cut to silence 16.84-17.20
s0, s1 = int(16.84 * SR), int(17.2 * SR)
mix[s0:s1] *= 0.02
# master: soft clip, normalize to about -1 dBFS peak, fade tail
mix = np.tanh(mix * 1.1)
mix /= np.abs(mix).max() / 0.89
fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]

out = os.path.join(ROOT, "seg", "sound.wav")
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("wrote", out)
