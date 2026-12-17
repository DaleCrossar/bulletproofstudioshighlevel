"""Build a 9:16 ad from graded Uddingston b-roll. Usage: python3 make_ad.py <ad_name>"""
import subprocess, sys, os, json
RAW = "raw"
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONTI = "/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf"
MONO = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"
CROP = "crop=1215:2160:1312:0"
# Punchy cool-shadow / warm-skin grade
GRADE = ("eq=contrast=1.10:saturation=1.18:gamma=0.97,"
         "colorbalance=rs=-0.05:gs=0.0:bs=0.07:rh=0.04:gh=0.01:bh=-0.04,"
         "curves=all='0/0.02 0.25/0.21 0.5/0.52 0.75/0.80 1/0.98',"
         "vignette=angle=0.55")

# (clip, start_s, source_seconds, speed, line1, line2)
ADS = {
 "ad1_kids_kickboxing": [
  ("U03137712", 2.0, 2.0, 1.0, "KIDS", "KICKBOXING"),
  ("U04015704", 0.6, 1.6, 0.5, "", ""),
  ("U03072792", 9.2, 1.6, 0.5, "CONFIDENCE", ""),
  ("U04023768", 1.0, 2.2, 1.0, "", ""),
  ("U04016616", 8.0, 1.2, 0.5, "DISCIPLINE", ""),
  ("U04050600", 0.4, 2.2, 1.0, "", ""),
  ("U03132905", 4.0, 2.0, 1.0, "FITNESS", ""),
  ("U04048920", 1.0, 1.2, 0.5, "", ""),
  ("U04022136", 1.0, 2.0, 1.0, "FRIENDSHIPS", ""),
  ("U03080424", 12.3, 3.0, 1.0, "RIVALS GYM", "UDDINGSTON", "end"),
 ],
 "ad2_grading_day": [
  ("U04011456", 4.2, 1.5, 0.5, "GRADING", "DAY"),
  ("U03088584", 6.0, 1.8, 1.0, "", ""),
  ("U04055144", 1.5, 1.2, 0.5, "HARD WORK", ""),
  ("U04049280", 1.5, 1.8, 1.0, "", ""),
  ("U03136464", 6.0, 1.0, 0.5, "PRESSURE", ""),
  ("U04026288", 1.2, 2.0, 1.0, "EARNED", ""),
  ("U04011456", 7.0, 1.0, 0.5, "NEW BELTS", ""),
  ("U03080424", 12.3, 3.0, 1.0, "RIVALS GYM", "UDDINGSTON", "end2"),
 ],
}

def esc(t): return t.replace(":", r"\:").replace("'", r"\'")

def seg(i, s, out):
    clip, st, src, speed, l1, l2 = s[:6]
    end = s[6] if len(s) > 6 else None
    dur = src / speed
    vf = [CROP, "scale=1080:1920:flags=lanczos", f"setpts=PTS/{speed}", "fps=25", GRADE]
    fade = f"if(lt(t,0.15),t/0.15,1)"
    if l1:
        size1 = 190 if len(l1) <= 7 else (150 if len(l1) <= 10 else 128)
        y1 = "h*0.40" if not end else "h*0.36"
        vf.append(f"drawtext=fontfile={FONTI if not end else FONT}:text='{esc(l1)}':fontsize={size1}:fontcolor=white:"
                  f"x=(w-text_w)/2:y={y1}:alpha='{fade}':shadowcolor=black@0.55:shadowx=0:shadowy=6")
    if l2:
        size2 = 118 if end else (150 if len(l2) <= 10 else 120)
        vf.append(f"drawtext=fontfile={FONTI if not end else FONT}:text='{esc(l2)}':fontsize={size2}:fontcolor=0xE4002B:"
                  f"x=(w-text_w)/2:y={y1}+{size1 + 10}:alpha='{fade}':shadowcolor=black@0.55:shadowx=0:shadowy=6")
    if end:
        cta = "BOOK A TRIAL CLASS" if end == "end" else "JOIN THE TEAM"
        vf.insert(5, "eq=brightness=-0.10")
        vf.append(f"drawbox=x=(iw-760)/2:y=ih*0.62:w=760:h=130:color=0xE4002B@1:t=fill:enable='gte(t,0.4)'")
        vf.append(f"drawtext=fontfile={FONT}:text='{cta}':fontsize=66:fontcolor=white:x=(w-text_w)/2:y=h*0.62+(130-text_h)/2:enable='gte(t,0.4)'")
        vf.append(f"drawtext=fontfile={MONO}:text='LINK IN BIO':fontsize=40:fontcolor=white@0.85:x=(w-text_w)/2:y=h*0.62+165:enable='gte(t,0.4)'")
    # small corner micrographics, consistent with the poster series
    vf.append(f"drawtext=fontfile={MONO}:text='RIVALS GYM // UDDINGSTON':fontsize=30:fontcolor=white@0.8:x=60:y=80")
    vf.append(f"drawtext=fontfile={MONO}:text='{('0.5X' if speed < 1 else '1.0X')} // {i+1:02d}':fontsize=30:fontcolor=white@0.8:x=w-text_w-60:y=80")
    if not end:
        vf.append(f"fade=t=in:st=0:d=0.12")
    else:
        vf.append(f"fade=t=out:st={dur-0.5}:d=0.5")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(st), "-t", str(src), "-i", f"{RAW}/{clip}.mov",
           "-vf", ",".join(vf), "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True)
    return dur

name = sys.argv[1]
os.makedirs(f"build/{name}", exist_ok=True)
parts = []
for i, s in enumerate(ADS[name]):
    p = f"build/{name}/{i:02d}.mp4"; seg(i, s, p); parts.append(p)
with open(f"build/{name}/list.txt", "w") as f:
    for p in parts: f.write(f"file '{os.path.basename(p)}'\n")
os.makedirs("ads", exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"build/{name}/list.txt",
                "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-shortest",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", f"ads/{name}.mp4"], check=True)
print("built", name)
