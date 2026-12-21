"""Aesthetic unboxing cut (Daily Rip): card camera only, music-led, slow push-ins, dissolves, small product labels.

    python3 editor/build_aesthetic.py <project>

Project key "aesthetic": dict(title="...", music=[480], shots=[(pov_time, seconds, "LABEL", x_center), ...]).
Shot times are CARD CAMERA (pov) times. Each shot is framed 4:5 over a soft blurred fill of itself.
"""
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, music, build_rip as R

W, H, FW, FH = 1080, 1920, 1080, 1350
XF = 0.6           # dissolve length
GRADE = "eq=saturation=1.06:brightness=0.02:gamma=1.02,colorbalance=rs=0.04:gs=0.01:bs=-0.02"
LIGHT = os.path.join(C.EDITOR, "fonts", "Montserrat-Bold.ttf")


def label_png(text, path, size=34, spacing=5):
    f = ImageFont.truetype(LIGHT, size)
    spaced = text.upper()
    w = int(sum(f.getlength(c) + spacing for c in spaced)) + 60
    img = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(img), ImageDraw.Draw(sh)
    x = (W - w) / 2 + 30
    for c in spaced:
        ds.text((x + 2, 52), c, font=f, fill=(20, 10, 30, 160)); d.text((x, 48), c, font=f, fill=(255, 250, 242, 255))
        x += f.getlength(c) + spacing
    img = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), img)
    img.save(path)


def main(name):
    p = C.load_project(name)
    a = p["aesthetic"]
    out_dir = os.path.join(p["work"], "out", "aesthetic"); os.makedirs(out_dir, exist_ok=True)
    pov = R.pov_path(p)
    shots = a["shots"]
    args, fc = [], []
    sw = int(1920 * FH / 1080) // 2 * 2      # card camera scaled to the 4:5 frame height
    for i, (t, d, lab, x) in enumerate(shots):
        args += ["-ss", f"{t:.3f}", "-t", f"{d + XF:.3f}", "-i", pov]
        dd = d + XF
        cx = int(min(max(x * sw - FW / 2, 0), sw - FW))
        fc += [f"[{i}:v]fps=30000/1001,{GRADE},split=2[a{i}][b{i}]",
               # blurred fill
               f"[a{i}]scale=-2:{H},crop={W}:{H},boxblur=30:3,eq=brightness=-0.08:saturation=0.9[bg{i}]",
               # framed shot with a slow push-in (1.00 -> 1.08)
               f"[b{i}]scale=w='trunc({sw}*(1+0.08*t/{dd:.2f})/2)*2':h=-2:eval=frame,"
               f"crop={FW}:{FH}:x='{cx}+(iw-{sw})/2':y='(ih-{FH})/2'[fg{i}]",
               f"[bg{i}][fg{i}]overlay=0:{(H - FH) // 2 - 60},setsar=1,format=yuv420p,setpts=PTS-STARTPTS[s{i}]"]
    # dissolve chain
    cur, off = "s0", shots[0][1]
    for i in range(1, len(shots)):
        fc.append(f"[{cur}][s{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]")
        cur = f"x{i}"; off += shots[i][1]
    total = off + XF
    # labels + title
    n = len(shots)
    idx = n
    t0 = 0.0
    lab_in = []
    for i, (t, d, lab, x) in enumerate(shots):
        if lab:
            path = os.path.join(out_dir, f"label_{i}.png"); label_png(lab, path)
            lab_in += ["-loop", "1", "-framerate", "30000/1001", "-i", path]
            a_, b_ = t0 + 0.5, t0 + d - 0.1
            fc.append(f"[{idx}:v]format=rgba,fade=t=in:st={a_:.2f}:d=0.4:alpha=1,fade=t=out:st={b_ - 0.4:.2f}:d=0.4:alpha=1[l{idx}]")
            fc.append(f"[{cur}][l{idx}]overlay=0:{(H + FH) // 2 - 40}:shortest=1[o{idx}]")
            cur = f"o{idx}"; idx += 1
        t0 += d
    tp = os.path.join(out_dir, "title.png"); label_png(a["title"], tp, size=44, spacing=8)
    lab_in += ["-loop", "1", "-framerate", "30000/1001", "-i", tp]
    fc.append(f"[{idx}:v]format=rgba,fade=t=in:st=0.3:d=0.6:alpha=1,fade=t=out:st=3.4:d=0.6:alpha=1[ttl]")
    fc.append(f"[{cur}][ttl]overlay=0:{(H - FH) // 2 - 210}:shortest=1,fade=t=in:st=0:d=0.5,fade=t=out:st={total - 1.2:.2f}:d=1.2[v]")
    idx += 1
    # audio: lofi bed + the card camera's own quiet table sounds
    mus = os.path.join(out_dir, "music.wav")
    music.bed(mus, total, [(0.0, total, a.get("music", [480]))])
    afc = []
    for i, (t, d, lab, x) in enumerate(shots):
        afc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=120,volume=0.22,"
                   f"afade=t=in:d=0.3,afade=t=out:st={d + XF - 0.4:.2f}:d=0.4,adelay={int(sum(s[1] for s in shots[:i]) * 1000)}|{int(sum(s[1] for s in shots[:i]) * 1000)}[aa{i}]")
    afc.append("".join(f"[aa{i}]" for i in range(n)) + f"amix=inputs={n}:normalize=0[tab]")
    afc.append(f"[{idx}:a]volume=0.9,afade=t=out:st={total - 2:.2f}:d=2[mus]")
    afc.append(f"[tab][mus]amix=inputs=2:normalize=0:duration=longest,atrim=duration={total:.2f},loudnorm=I=-15:TP=-1.5[a]")
    fcp = os.path.join(out_dir, "fc.txt"); open(fcp, "w").write(";\n".join(fc + afc))
    out = os.path.join(p["work"], "out", f"{p['name']}_aesthetic.mp4")
    R.sh(["ffmpeg", "-hide_banner", "-y", *args, *lab_in, "-i", mus, "-filter_complex_script", fcp, "-map", "[v]", "-map", "[a]",
          "-t", f"{total:.2f}", *R.venc(18), "-r", "30000/1001", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out],
         log=out + ".log")
    print(f"aesthetic cut {total:.1f}s ->", out)


if __name__ == "__main__":
    main(sys.argv[1])
