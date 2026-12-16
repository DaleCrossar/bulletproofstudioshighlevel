#!/usr/bin/env python3
"""Build the Rivals Fight Night effects edit (video segments) with ffmpeg."""
import json, subprocess, os, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, "raw")
SEG = os.path.join(ROOT, "seg")
os.makedirs(SEG, exist_ok=True)
W, H, FPS = 1080, 1920, 25
BASE = f"scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p"
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-an"]


def run(args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + args)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {args}")


def src(name):
    return os.path.join(RAW, name + ".mp4")


def shake(amp, t0, decay):
    """Crop-based camera shake: scale up 10%, jitter crop offset, decaying from t0."""
    a = f"({amp}*exp(-max(t-{t0},0)/{decay})*gte(t,{t0}))"
    return (f"scale={int(W*1.1)}:{int(H*1.1)},"
            f"crop={W}:{H}:x='(iw-{W})/2+{a}*sin(t*97)':y='(ih-{H})/2+{a}*cos(t*83)'")


def flash(t0, dur, a=0.85):
    return f"drawbox=c=white@{a}:t=fill:enable='between(t,{t0},{t0+dur})'"


segs = []  # (file, duration)

# S1 - Pixel assemble (CC Ball Action style): face-off stare resolves out of blocks
d = 2.0
run(["-ss", "0.6", "-t", str(d), "-i", src("dale321"), "-vf",
     BASE + ",pixelize=w=120:h=120:enable='lt(t,0.16)',pixelize=w=60:h=60:enable='between(t,0.16,0.32)',"
     "pixelize=w=30:h=30:enable='between(t,0.32,0.48)',pixelize=w=14:h=14:enable='between(t,0.48,0.64)',"
     "pixelize=w=6:h=6:enable='between(t,0.64,0.76)'",
     *ENC, f"{SEG}/s01.mp4"])
segs.append(("s01.mp4", d))

# S2 - Pixel-sort melt: walkout, vertical streak curtain drops over the last 0.5 s
d = 1.8
run(["-ss", "0.0", "-t", str(d), "-i", src("dale300"), "-filter_complex",
     f"[0:v]{BASE},split[a][b];[b]scale={W}:10:flags=area,scale={W}:{H}:flags=bilinear[s];"
     f"[a][s]overlay=x=0:y='-H+(t-1.3)*{2*H}':enable='gt(t,1.3)'",
     *ENC, f"{SEG}/s02.mp4"])
segs.append(("s02.mp4", d))

# S3 - Hotspot flare: referee + fighter, a light bloom grows from the rig
d = 1.4
run(["-ss", "1.4", "-t", str(d), "-i", src("dale327"),
     "-f", "lavfi", "-t", str(d), "-i", f"color=black:s={W//4}x{H//4}:r={FPS}",
     "-filter_complex",
     f"[1:v]format=gray,geq=lum='clip(255*(exp(-((X-200)^2+(Y-70)^2)/(2*pow(4+T*30,2)))"
     f"+0.6*exp(-((X-200)^2)/(2*pow(60+T*80,2))-((Y-70)^2)/8)),0,255)',"
     f"scale={W}:{H},format=yuv420p[f];[0:v]{BASE}[v];[v][f]blend=all_mode=screen",
     *ENC, f"{SEG}/s03.mp4"])
segs.append(("s03.mp4", d))

# S4 - Mosaic hit: punch exchange, mosaic + flash + shake on the straight right
d = 1.6
run(["-ss", "0.0", "-t", str(d), "-i", src("lew14"), "-vf",
     BASE + ",pixelize=w=48:h=48:enable='between(t,0.44,0.56)',pixelize=w=20:h=20:enable='between(t,0.56,0.64)',"
     + flash(0.40, 0.04) + "," + shake(28, 0.44, 0.18),
     *ENC, f"{SEG}/s04.mp4"])
segs.append(("s04.mp4", d))

# S5 - Stretch wipe: a single row of the frame stretched to full height
d = 0.32
run(["-ss", "1.55", "-t", str(d), "-i", src("lew14"), "-vf",
     f"{BASE},crop=iw:6:0:ih*0.42,scale={W}:{H}:flags=bilinear",
     *ENC, f"{SEG}/s05.mp4"])
segs.append(("s05.mp4", d))

# S6 - Shake: exchange into the clinch, violent handheld shake + directional blur on hits
d = 2.2
run(["-ss", "3.4", "-t", str(d), "-i", src("lew13"), "-vf",
     BASE + ",dblur=angle=0:radius=10:enable='between(t,0.18,0.30)+between(t,0.50,0.62)+between(t,1.30,1.42)',"
     + shake(34, 0.18, 0.15) + "," + flash(1.30, 0.04, 0.6),
     *ENC, f"{SEG}/s06.mp4"])
segs.append(("s06.mp4", d))

# S7 - Speed ramp + impact frame + dust overlay: green-shorts head kick
#   A: 15.00-15.45 real time | B: 15.45-15.85 at 1/3 speed (interpolated) | C: 15.85-16.30 real time
run(["-ss", "15.0", "-t", "1.3", "-i", src("lew7"), "-filter_complex",
     f"[0:v]scale={W}:{H}:flags=lanczos,fps={FPS},split=3[x][y][z];"
     f"[x]trim=0:0.45,setpts=PTS-STARTPTS[a];"
     f"[y]trim=0.45:0.85,setpts=PTS-STARTPTS,minterpolate=fps={FPS*3}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,"
     f"setpts=3*PTS,fps={FPS}[b];"
     f"[z]trim=0.85:1.3,setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1,format=yuv420p[v]",
     "-map", "[v]", *ENC, f"{SEG}/s07a.mp4"])
d = 2.1
impact = 0.90
run(["-i", f"{SEG}/s07a.mp4",
     "-f", "lavfi", "-t", str(d), "-i", f"color=black:s={W//4}x{H//4}:r={FPS}",
     "-filter_complex",
     # dust: sparse random sparkles with long trails drifting upward
     f"[1:v]format=gray,noise=alls=100:allf=t,lutyuv=y='if(gt(val,252),255,0)',gblur=sigma=1.2,"
     f"lagfun=decay=0.93,scroll=vertical=-0.004,scale={W}:{H},eq=brightness=0.05:contrast=2.2,"
     f"format=yuv420p,fade=in:st={impact}:d=0.05,fade=out:st={impact+0.5}:d=0.5[dust];"
     f"[0:v]negate=enable='between(t,{impact},{impact+0.08})',"
     + flash(impact + 0.08, 0.06) + "," + shake(40, impact, 0.2) + "[v];"
     f"[v][dust]blend=all_mode=screen:enable='gte(t,{impact})'",
     *ENC, f"{SEG}/s07.mp4"])
segs.append(("s07.mp4", d))

# S8 - Minimax smear: exchange gets a painterly horizontal max-filter smear + reticle
d = 1.5
mm = ",".join(["dilation=coordinates=24"] * 7)
run(["-ss", "9.9", "-t", str(d), "-i", src("lew6"), "-filter_complex",
     f"[0:v]{BASE},split[a][b];[b]{mm},erosion=coordinates=66[m];"
     f"[a][m]blend=all_expr='A*(1-min(1,abs(sin(T*4))))+B*min(1,abs(sin(T*4)))',"
     f"drawbox=x=500:y=820:w=80:h=80:c=white@0.8:t=2,drawbox=x=539:y=760:w=2:h=200:c=white@0.8:t=fill,"
     f"drawbox=x=440:y=859:w=200:h=2:c=white@0.8:t=fill",
     *ENC, f"{SEG}/s08.mp4"])
segs.append(("s08.mp4", d))

# S9 - One framers: 2-frame inserts (some inverted) between the action
inserts = [("dale307", 1.0, True), ("dale321", 2.0, False), ("dale300", 0.4, True), ("lew13", 4.6, False)]
for i, (n, ss, inv) in enumerate(inserts):
    vf = BASE + (",negate" if inv else "")
    run(["-ss", str(ss), "-i", src(n), "-frames:v", "2", "-vf", vf, *ENC, f"{SEG}/s09_{i}.mp4"])
    segs.append((f"s09_{i}.mp4", 2 / FPS))
run(["-f", "lavfi", "-i", f"color=black:s={W}x{H}:r={FPS}", "-frames:v", "2", *ENC, f"{SEG}/s09_k.mp4"])
segs.append(("s09_k.mp4", 2 / FPS))

# S10 - Knockdown: real time -> 1/3 speed through the drop -> freeze with edge outline
run(["-ss", "18.5", "-t", "1.2", "-i", src("lew6"), "-filter_complex",
     f"[0:v]scale={W}:{H}:flags=lanczos,fps={FPS},split=2[x][y];"
     f"[x]trim=0:0.5,setpts=PTS-STARTPTS[a];"
     f"[y]trim=0.5:1.2,setpts=PTS-STARTPTS,minterpolate=fps={FPS*3}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,"
     f"setpts=3*PTS,fps={FPS}[b];[a][b]concat=n=2:v=1,format=yuv420p[v]",
     "-map", "[v]", *ENC, f"{SEG}/s10a.mp4"])
run(["-ss", "19.75", "-i", src("lew6"), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", f"{SEG}/freeze.png"])
run(["-loop", "1", "-t", "0.9", "-r", str(FPS), "-i", f"{SEG}/freeze.png", "-filter_complex",
     f"[0:v]format=yuv420p,split[a][b];[b]edgedetect=low=0.08:high=0.25,format=yuv420p,eq=brightness=0.1[e];"
     f"[a]eq=brightness=-0.15:saturation=0[d];[d][e]blend=all_mode=screen,"
     f"scale=w='{W}*(1+0.06*t)':h='{H}*(1+0.06*t)':eval=frame,crop={W}:{H},"
     + flash(0, 0.08),
     *ENC, f"{SEG}/s10b.mp4"])
segs += [("s10a.mp4", 2.6), ("s10b.mp4", 0.9)]

# Smash cut to silence: 0.35 s black
run(["-f", "lavfi", "-t", "0.36", "-i", f"color=black:s={W}x{H}:r={FPS}", *ENC, f"{SEG}/s11.mp4"])
segs.append(("s11.mp4", 0.36))

# S12 - Hyperspace streak finale (Trapcode Particular style) + end card
d = 3.2
run(["-ss", "20.3", "-i", src("lew6"), "-frames:v", "1", "-vf", f"scale={W}:{H}:flags=lanczos", f"{SEG}/final.png"])
geq = ("clip(255*lt(mod(hypot(X-270,Y-400)/220-T*1.8+st(0,abs(mod(sin(floor((atan2(Y-400,X-270)+PI)*110)*12.9898)*43758.5453,1)))*7,1),"
       "0.05+0.12*ld(0))*gt(ld(0),0.74)*min(1,hypot(X-270,Y-400)/120)*(0.5+ld(0)/2),0,255)")
run(["-loop", "1", "-t", str(d), "-r", str(FPS), "-i", f"{SEG}/final.png",
     "-f", "lavfi", "-t", str(d), "-i", f"color=black:s={W//2}x{H//2}:r={FPS}",
     "-filter_complex",
     f"[1:v]format=gray,geq=lum='{geq}',scale={W}:{H}:flags=bilinear,gblur=sigma=1.0,lagfun=decay=0.6,format=yuv420p,"
     f"fade=in:st=0:d=0.3,fade=out:st=1.7:d=0.5[st];"
     f"[0:v]format=yuv420p,scale=w='{W}*(1.0+0.12*t)':h='{H}*(1.0+0.12*t)':eval=frame,crop={W}:{H},"
     f"eq=brightness=-0.1[bg];[bg][st]blend=all_mode=screen,"
     f"drawbox=c=black@1:t=fill:enable='gte(t,2.1)',"
     + flash(2.1, 0.08) + ","
     f"drawtext=fontfile=/usr/share/fonts/opentype/inter/Inter-Black.otf:text='RIVALS':fontsize=190:fontcolor=white:"
     f"x=(w-tw)/2:y=h/2-200:enable='gte(t,2.12)',"
     f"drawtext=fontfile=/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf:text='FIGHT NIGHT':"
     f"fontsize=64:fontcolor=white:x=(w-tw)/2:y=h/2+20:enable='gte(t,2.3)'",
     *ENC, f"{SEG}/s12.mp4"])
segs.append(("s12.mp4", d))

with open(f"{SEG}/list.txt", "w") as f:
    for n, _ in segs:
        f.write(f"file '{n}'\n")

# real durations for the audio script
durs = []
for n, _ in segs:
    out = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries", "stream=nb_read_frames",
                          "-of", "csv=p=0", f"{SEG}/{n}"], capture_output=True, text=True).stdout.strip()
    durs.append((n, int(out) / FPS))
json.dump(durs, open(f"{SEG}/durs.json", "w"), indent=1)
t = 0
for n, x in durs:
    print(f"{t:6.2f}  {n}  {x:.2f}")
    t += x
print("total", round(t, 2))
