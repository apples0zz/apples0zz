"""Daily Rip episodes (Gholdengo Haters channel): vertical 1080x1920 from two cameras.

    python3 editor/build_rip.py <project>               full episode (+ 1080p send copy + 720p preview)
    python3 editor/build_rip.py <project> --short       the < 3 min cut (project "short" pieces)
    python3 editor/build_rip.py <project> --test 40     first 40 s only, to check the look
    python3 editor/build_rip.py <project> --plan        timings only

Cameras: "cam" is Aiden's phone facing us (faces + the lav audio, which is the only audio used), "pov" is the
MMNT card camera. pov time = cam time + offset (found from the audio, see sync()). All project times are cam times.

Layout (from Sophie's mockups, Dec 2026):
  split  face bubbles on top (Sophie pink left, Aiden purple right), the subtitle pill, the card camera in a band,
         and under it the SOPHIE vs AIDEN hit score (battle episodes) or the episode title.
  full   the card camera fills the screen for reveals, face bubbles stay on top, subtitle pill near the bottom.
  solo   one bubble (teal ring) and a "<NAME> SOLO" pill, for takeover episodes ("solo": "Aiden").
Subtitles are both speakers in one white pill, each word in its speaker's color (Montserrat ExtraBold).
"""
import json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, subs, music, sfxlib, faces

W, H = 1080, 1920
FPS, HALF, SR = C.FPS, C.HALF, C.SR
FONT = os.path.join(C.EDITOR, "fonts", "LuckiestGuy-Regular.ttf")   # Gholdengo Haters display font
VSFONT = os.path.join(C.EDITOR, "fonts", "PermanentMarker-Regular.ttf")
COL = {"Sophie": (255, 92, 196), "Aiden": (150, 110, 255), "solo": (64, 214, 226)}
PILL = (238, 249, 250)
INK = (16, 16, 24)
GRAD = ((96, 40, 200), (10, 150, 90))           # purple -> green (top to bottom)
import ghbrand as GB
BUB = {"Sophie": (218, 200), "Aiden": (862, 200)}  # bubble centers (simple layout: small, top corners)
D, RING = 356, 14                                  # face diameter, ring width
BAND_Y, BAND_H = 410, 1080                         # card camera band in the split layout
SUB_Y = {"split": 1565, "full": 1640}               # subtitle pill centers
SUB_H = 200


TABLE = "--table" in sys.argv   # format 2: card camera only, full screen, our real audio
GPU = "--gpu" in sys.argv or os.environ.get("RIP_GPU") == "1"   # NVIDIA: decode with CUDA, encode with NVENC


def venc(quality=19):
    """video encoder args: NVENC on an NVIDIA card (--gpu), else libx264."""
    if GPU:
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", str(quality + 2), "-b:v", "0",
                "-pix_fmt", "yuv420p"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(quality), "-pix_fmt", "yuv420p"]


def hw_in():
    return ["-hwaccel", "cuda"] if GPU else []


def sh(cmd, log=None):
    subprocess.run(cmd, check=True, stderr=open(log, "w") if log else None)


def dur_of(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                capture_output=True, text=True).stdout)


# ---------------------------------------------------------------- sync
def sync(p):
    """offset so that pov_time = cam_time + offset, by cross-correlating the two cameras' audio (cached)."""
    cache = os.path.join(p["work"], "analysis", "pov_offset.json")
    if os.path.exists(cache):
        return json.load(open(cache))["offset"]
    def pcm(path, ss=0, t=300):
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(t), "-i", path, "-vn", "-ac", "1", "-ar", "8000",
                            "-f", "s16le", "-"], capture_output=True)
        x = np.frombuffer(r.stdout, np.int16).astype(np.float32)
        return (x - x.mean()) / (x.std() + 1e-9)
    a, b = pcm(C.src_path(p, "cam")), pcm(pov_path(p))
    n = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    k = int(np.argmax(np.abs(c))); lag = k if k < n // 2 else k - n
    off = -lag / 8000
    json.dump({"offset": off}, open(cache, "w"))
    return off


def pov_path(p):
    path = os.path.join(p["work"], "src", p["pov"]["file"])
    if not os.path.exists(path):
        sh(["curl", "-sSL", "-o", path, f"https://drive.usercontent.google.com/download?id={p['pov']['drive']}&export=download&confirm=t"])
    return path


# ---------------------------------------------------------------- graphics
def font(size, path=FONT):
    return ImageFont.truetype(path, size)


def pill(text_parts, size=70, padx=30, pady=24, radius=30, bg=(24, 16, 34)):
    """text_parts: [(text, color), ...] on one rounded white pill."""
    f = font(size)
    full = "".join(t for t, _ in text_parts)
    l, t, r, b = f.getbbox(full)
    asc = f.getbbox("H")[1]
    th = f.getbbox("H")[3] - asc
    pw, ph = r - l + 2 * padx, th + 2 * pady
    img = Image.new("RGBA", (pw + 16, ph + 16), (0, 0, 0, 0))
    sh_ = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_).rounded_rectangle((8, 12, 8 + pw, 12 + ph), radius=radius, fill=(30, 10, 60, 70))
    img = Image.alpha_composite(img, sh_.filter(ImageFilter.GaussianBlur(6)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, 8 + pw, 8 + ph), radius=radius, fill=bg, outline=GB.GOLD, width=max(4, size // 12))
    x = 8 + padx - l
    for txt, col in text_parts:
        d.text((x, 8 + pady - asc), txt, font=f, fill=col, stroke_width=max(2, size // 22), stroke_fill=INK)
        x += f.getlength(txt)
    return img


def caption(parts, size=56):
    """subtitle: chunky outlined words in the speaker colors (Gholdengo Haters style)."""
    f = font(size)
    w = int(sum(f.getlength(t) for t, _ in parts)) + 60
    img = Image.new("RGBA", (w, int(size * 1.9)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x, y = 30, int(size * 0.35)
    for t, col in parts:
        d.text((x + 4, y + 7), t, font=f, fill=INK, stroke_width=10, stroke_fill=INK)
        d.text((x, y), t, font=f, fill=col, stroke_width=10, stroke_fill=INK)
        x += f.getlength(t)
    return img


def gradient():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    k = np.clip((yy / H) * 0.9 + (xx / W) * 0.1, 0, 1)[..., None]
    a, b = np.array(GRAD[0], np.float32), np.array(GRAD[1], np.float32)
    cv = Image.fromarray((a * (1 - k) + b * k).astype(np.uint8), "RGB").convert("RGBA")
    pat = GB.coin_pattern(W, H, (0, 0, 0), alpha=50, seed=9)
    a_ = pat.split()[3].point(lambda v: max(0, v - 205)); pat.putalpha(a_)
    cv.alpha_composite(pat)
    return cv


def paste_c(cv, sprite, cx, cy):
    cv.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))


def base_split(p, out):
    """simple Gholdengo Haters base: gradient + faint coins, thin gold lines around a big table, small logo at the top,
    one small info line at the bottom (episode + challenge; the score sits there on battle episodes)."""
    cv = gradient()
    d = ImageDraw.Draw(cv)
    d.rectangle((0, BAND_Y - 8, W, BAND_Y), fill=GB.GOLD); d.rectangle((0, BAND_Y + BAND_H, W, BAND_Y + BAND_H + 8), fill=GB.GOLD)
    if not p.get("battle") and not p.get("cards"):
        txt = f"EP {p['episode']}  \u2022  {p['challenge'].upper()}"
        sz = 40
        while font(sz).getlength(txt) > 980 and sz > 24: sz -= 2
        d.text((540, 1660), txt, font=font(sz), fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=INK)
    cv.save(out)


def bubbles_png(p, out, only):
    """gold coin-rim ring around one face bubble, a thin speaker-colored inner ring and a name tag (plus the SOLO pill)."""
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(cv)
    cx, cy = bubble_center(p, only)
    col = COL["solo"] if p.get("solo") else COL[only]
    r = D / 2 + RING
    d.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=INK)      # thin dark outline
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)                      # solid speaker-colour ring
    m = D / 2 - 1                                                               # hole for the face
    hole = Image.new("L", (W, H), 0); ImageDraw.Draw(hole).ellipse((cx - m, cy - m, cx + m, cy + m), fill=255)
    cv.putalpha(ImageChops.subtract(cv.split()[3], hole))
    if p.get("solo"):
        paste_c(cv, pill([(f"{p['solo'].upper()} SOLO", COL["solo"])], size=44, padx=20, pady=16, radius=22), 160, 168)
    cv.save(out)


def who_list(p):
    return [p["solo"]] if p.get("solo") else ["Sophie", "Aiden"]


def bubble_center(p, who):
    return BUB["Aiden"] if p.get("solo") else BUB[who]


def presence(p, T, who):
    """edit-time windows where `who` is in the cam shot (from the raw face detections; gaps and blips < 2 s ignored)."""
    raw = json.load(open(os.path.join(p["work"], "analysis", "cam_faces_raw.json")))
    det = np.array(sorted(r[0] for r in raw.get(who, [])))
    if p.get("solo") or not len(det):
        return None
    step = 0.5
    grid = np.arange(0, det[-1] + 2, step)
    near = np.array([np.any(np.abs(det - g) <= 1.0) for g in grid])
    def runs(v, val):
        out, i = [], 0
        while i < len(v):
            j = i
            while j < len(v) and v[j] == val: j += 1
            if v[i] == val: out.append((i, j))
            i = max(j, i + 1)
        return out
    for i, j in runs(near, False):           # short absences: keep the bubble
        if (j - i) * step < 2.0: near[i:j] = True
    for i, j in runs(near, True):            # short blips of presence: ignore
        if (j - i) * step < 2.0: near[i:j] = False
    ws = []
    for c_, key, a, b, o in T.segs:
        ts = np.arange(a, b, step)
        on = [bool(near[min(int(t / step), len(near) - 1)]) if t / step < len(near) else False for t in ts]
        k = 0
        while k < len(on):
            if on[k]:
                m = k
                while m < len(on) and on[m]: m += 1
                ws.append((o + k * step, o + min(m * step, b - a)))
                k = m
            else:
                k += 1
    merged = []
    for a, b in ws:
        if merged and a - merged[-1][1] < 0.05: merged[-1] = (merged[-1][0], b)
        else: merged.append((a, b))
    return merged


def mask_png(out):
    m = Image.new("L", (D * 4, D * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, D * 4 - 1, D * 4 - 1), fill=255)
    m.resize((D, D), Image.LANCZOS).save(out)


def score_pngs(p, T, outdir):
    """one PNG per score state, with the edit time it starts. Returns [(t0, t1, png)]."""
    if not p.get("battle"):
        return []
    ev = sorted((T.at("cam", t), who) for t, who, *_ in p.get("hits", []) if T.at("cam", t) is not None)
    states, s, t0 = [], {"Sophie": 0, "Aiden": 0}, 0.0
    for t, who in ev + [(T.total + 1, None)]:
        states.append((t0, t, dict(s)))
        if who:
            s[who] += 1; t0 = t
    out = []
    for i, (a, b, sc) in enumerate(states):
        cv = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        d = ImageDraw.Draw(cv)
        d.text((540, 100), "VS", font=font(48), fill=GB.RED, anchor="mm", stroke_width=5, stroke_fill=INK)
        for who, x, sgn in (("Sophie", 470, -1), ("Aiden", 610, 1)):
            n = sc[who]
            label = f"{who.upper()} {n}"
            d.text((x, 100), label, font=font(46), fill=COL[who], anchor="rm" if sgn < 0 else "lm", stroke_width=5, stroke_fill=INK)
        path = os.path.join(outdir, f"score_{i}.png"); cv.save(path)
        out.append((a, b, path))
    return out


def table_tops(p, T, scores, outdir):
    """format 2 top strip (1080x200): "EP N" pill + the score (battle) as small pills."""
    states = scores or [(0.0, T.total + 1, None)]
    out = []
    for i, (a, b, png) in enumerate(states):
        cv = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        paste_c(cv, pill([(f"EP {p['episode']}", COL["Aiden"])], size=54, padx=24, pady=18, radius=24), 120, 60)
        if png:
            sc = re.findall(r"score_(\d+)", png)
            n = score_counts(p, T)[i]
            paste_c(cv, pill([(f"SOPHIE {n['Sophie']}", COL["Sophie"]), ("  vs  ", INK), (f"AIDEN {n['Aiden']}", COL["Aiden"])],
                             size=54, padx=26, pady=18, radius=24), 640, 60)
        path = os.path.join(outdir, f"tabletop_{i}.png"); cv.save(path)
        out.append((a, b, path))
    return out


def score_counts(p, T):
    ev = sorted((T.at("cam", t), who) for t, who, *_ in p.get("hits", []) if T.at("cam", t) is not None)
    s, out = {"Sophie": 0, "Aiden": 0}, [{"Sophie": 0, "Aiden": 0}]
    for t, who in ev:
        s[who] += 1; out.append(dict(s))
    return out


# ---------------------------------------------------------------- running $ totals (replace the score)
GREEN = (120, 255, 140)


def sides(p):
    """the two sides of a VS episode: people ("Sophie", "Aiden") or anything else ("BLACK BOLT", "WHITE FLARE")."""
    return p.get("sides") or (["Sophie", "Aiden"] if p.get("battle") else ["TOTAL"])


def side_color(p, name, i):
    return COL.get(name, (GB.GOLD, (80, 240, 255))[i % 2])


def value_track(p, T, total, out):
    """RGBA qtrle strip (1080x200): "SOPHIE $12.40  VS  AIDEN $3.10" (or one TOTAL). Starts at $0.00; each card's price
    counts up over 0.7 s with a "+$x.xx" floating up. Cards: p["cards"] = [(cam_t, side, set_id, number, ...)]."""
    import prices
    cache = prices.resolve(p)
    names = sides(p)
    ev = []
    for c in p.get("cards", []):
        t = T.at("cam", c[0])
        side = c[1] if c[1] in names else names[0]
        if t is not None:
            ev.append((t, side, cache.get(prices.key(c), {}).get("price", 0.0)))
    ev.sort()
    n = int(round(total * FPS)) + 1
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x200",
                             "-r", "30000/1001", "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    fn, fa, fp = font(46), ImageFont.truetype(GB.HEAVY, 60), ImageFont.truetype(GB.HEAVY, 40)
    cache_img, k = {}, 0
    done = {s_: 0.0 for s_ in names}
    for i in range(n):
        t = i / FPS
        shown, floats = dict(done), []
        while k < len(ev) and ev[k][0] + 0.7 <= t:      # finished count-ups
            done[ev[k][1]] += ev[k][2]; k += 1
        shown = dict(done)
        for t0, side, v in ev[k:]:
            if t0 > t:
                break
            u = (t - t0) / 0.7
            shown[side] += v * (1 - (1 - u) ** 3)
        for t0, side, v in ev:
            if t0 <= t < t0 + 1.2 and v >= 0.01:
                floats.append((side, v, (t - t0) / 1.2))
            if t0 > t:
                break
        key_ = (tuple(round(shown[s_], 2) for s_ in names), tuple((s_, round(v, 2), round(u, 2)) for s_, v, u in floats))
        if key_ not in cache_img:
            if len(cache_img) > 400: cache_img.clear()
            cv = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(cv)
            xs = {}
            if len(names) == 2:
                d.text((540, 130), "VS", font=font(44), fill=GB.RED, anchor="mm", stroke_width=5, stroke_fill=INK)
                for j, (s_, anchor_x, side_) in enumerate(((names[0], 478, "r"), (names[1], 602, "l"))):
                    amt = f"${shown[s_]:,.2f}"
                    lab = s_.upper() + " "
                    col = side_color(p, s_, j)
                    if side_ == "r":
                        x = anchor_x - fa.getlength(amt)
                        d.text((x, 130), amt, font=fa, fill=GREEN, anchor="lm", stroke_width=5, stroke_fill=INK)
                        d.text((x, 130), lab, font=fn, fill=col, anchor="rm", stroke_width=5, stroke_fill=INK)
                        xs[s_] = x + fa.getlength(amt) / 2
                    else:
                        d.text((anchor_x, 130), lab, font=fn, fill=col, anchor="lm", stroke_width=5, stroke_fill=INK)
                        x = anchor_x + fn.getlength(lab)
                        d.text((x, 130), amt, font=fa, fill=GREEN, anchor="lm", stroke_width=5, stroke_fill=INK)
                        xs[s_] = x + fa.getlength(amt) / 2
            else:
                s_ = names[0]; amt = f"${shown[s_]:,.2f}"
                lab = "TOTAL PULLED "
                wd = fn.getlength(lab) + fa.getlength(amt); x = 540 - wd / 2
                d.text((x, 130), lab, font=fn, fill=(255, 255, 255), anchor="lm", stroke_width=5, stroke_fill=INK)
                d.text((x + fn.getlength(lab), 130), amt, font=fa, fill=GREEN, anchor="lm", stroke_width=5, stroke_fill=INK)
                xs[s_] = x + fn.getlength(lab) + fa.getlength(amt) / 2
            for s_, v, u in key_[1]:
                if s_ not in xs: continue
                y = 85 - 55 * u; a_ = int(255 * min(1, (1 - u) * 2.5))
                lay = Image.new("RGBA", cv.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).text((xs[s_], y), f"+${v:,.2f}", font=fp, fill=GREEN + (255,), anchor="mm", stroke_width=4, stroke_fill=INK + (255,))
                lay.putalpha(lay.split()[3].point(lambda q: q * a_ // 255))
                cv.alpha_composite(lay)
            cache_img[key_] = cv.tobytes()
        proc.stdin.write(cache_img[key_])
    proc.stdin.close(); proc.wait()


# ---------------------------------------------------------------- subtitles (one pill, colored per speaker)
def sub_lines(p, T):
    words = {"cam": subs.load_words(p, "cam")}
    ow = T.words(words)
    lines, cur = [], []
    def flush():
        if cur:
            lines.append(dict(a=cur[0]["oa"], b=cur[-1]["ob"], words=[(subs.clean(x["w"]), x["spk"]) for x in cur]))
    for x in ow:
        if cur:
            n = len(" ".join(y["w"] for y in cur)) + 1 + len(x["w"])
            if (x["oa"] - cur[-1]["ob"] > 0.5 or n > 24 or x["ob"] - cur[0]["oa"] > 2.4
                    or (cur[-1]["w"][-1:] in ".?!" and n > 12)):
                flush(); cur = []
        cur.append(x)
    flush()
    for i, l in enumerate(lines):
        nxt = lines[i + 1]["a"] if i + 1 < len(lines) else l["b"] + 1
        l["b"] = min(max(l["b"] + 0.25, l["a"] + 0.7), nxt - 0.03)
        for k, v in subs.FIX.items():
            l["words"] = [(w.replace(k, v), s) for w, s in l["words"]]
    return [l for l in lines if l["b"] - l["a"] > 0.15]


def sub_track(lines, total, out):
    """RGBA qtrle strip (1080 x SUB_H) with the subtitle pills, popping in. Placed by the composite."""
    n = int(round(total * FPS)) + 1
    blank = bytes(W * SUB_H * 4)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{SUB_H}",
                          "-r", "30000/1001", "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    li, cache = 0, {}
    pops = [0.82, 0.97, 1.05, 1.02, 1.0]
    for i in range(n):
        t = i / FPS
        while li < len(lines) and lines[li]["b"] <= t:
            li += 1
        l = lines[li] if li < len(lines) else None
        if not l or t < l["a"]:
            p.stdin.write(blank); continue
        k = min(int((t - l["a"]) * FPS), len(pops) - 1)
        key = (li, k)
        if key not in cache:
            if len(cache) > 50: cache.clear()
            parts, prev = [], None
            for j, (w, spk) in enumerate(l["words"]):
                parts.append((("" if j == 0 else " ") + w.upper(), COL[spk]))
            sp = caption(parts)
            s = pops[k]
            if sp.width > W - 20:
                s *= (W - 20) / sp.width
            if abs(s - 1) > 1e-3:
                sp = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BICUBIC)
            cv = Image.new("RGBA", (W, SUB_H), (0, 0, 0, 0))
            paste_c(cv, sp, W / 2, SUB_H / 2)
            cache[key] = cv.tobytes()
        p.stdin.write(cache[key])
    p.stdin.close(); p.wait()


# ---------------------------------------------------------------- face crop commands
def face_cmds(p, T, out):
    """sendcmd file moving each bubble's crop window with the tracked face (edit time)."""
    tr = faces.track(C.src_path(p, "cam"), os.path.join(p["work"], "analysis", "cam_faces.json"), solo=p.get("solo"))
    sw, shh = 1920, 1080
    size, lines = {}, []
    for who in who_list(p):
        t, cx, cy, fs = tr[who]
        size[who] = int(min(1000, np.median(fs) * shh * p.get("face_zoom", 1.85)) // 2 * 2)
    step = 2 / FPS
    for c_, key, a, b, o in T.segs:
        tt = np.arange(a, b, step)
        for s in tt:
            cmds = []
            for who in who_list(p):
                t, cx, cy, fs = tr[who]
                S = size[who]
                x = float(np.interp(s, t, cx)) * sw - S / 2
                y = float(np.interp(s, t, cy)) * shh - S * 0.5
                x = min(max(x, 0), sw - S); y = min(max(y, 0), shh - S)
                cmds.append(f"crop@{who} x {int(x)}, crop@{who} y {int(y)}")
            lines.append(f"{o + (s - a):.3f} " + ", ".join(cmds) + ";")
    open(out, "w").write("\n".join(lines) + "\n")
    return size


# ---------------------------------------------------------------- build
def cut(p, T, off, outdir):
    """pass 1: the jump-cut timeline from both cameras -> cam_cut.mp4 (with audio) and pov_cut.mp4."""
    keep = [(a, b) for c_, k, a, b, o in T.segs]
    sel = "+".join(f"between(t,{a-HALF:.4f},{b-HALF:.4f})" for a, b in keep)
    asel = "+".join(f"between(t,{a:.4f},{b:.4f})" for a, b in keep)
    end = keep[-1][1] + 1
    selp = os.path.join(outdir, "sel.txt")
    pov_pre = (f"trim=start={off:.4f},setpts=PTS-STARTPTS," if off > 0 else
               f"tpad=start_duration={-off:.4f}:start_mode=add:color=black," if off < 0 else "")
    fc = [f"[0:v]fps=30000/1001,select='{sel}',scale=1920:1080,setsar=1,setpts=N/FRAME_RATE/TB[cv]",
          f"[0:a]aresample={SR},aformat=channel_layouts=stereo,asetnsamples=n=48,aselect='{asel}',asetpts=N/SR/TB[ca]",
          f"[1:v]{pov_pre}fps=30000/1001,select='{sel}',scale=1920:1080,setsar=1,setpts=N/FRAME_RATE/TB[pv]"]
    cam_o, pov_o = os.path.join(outdir, "cam_cut.mp4"), os.path.join(outdir, "pov_cut.mp4")
    done = os.path.join(outdir, "cut.done")
    if os.path.exists(done) and os.path.exists(selp) and open(selp).read() == ";\n".join(fc):
        return cam_o.replace(".mp4", ".mov"), pov_o          # same cuts as last time: reuse
    open(selp, "w").write(";\n".join(fc))
    enc = venc(17)
    sh(["ffmpeg", "-hide_banner", "-y", *hw_in(), "-t", f"{end:.2f}", "-i", C.src_path(p, "cam"), *hw_in(), "-t", f"{end + max(off, 0):.2f}",
        "-i", pov_path(p), "-filter_complex_script", selp,
        "-map", "[cv]", "-map", "[ca]", *enc, "-c:a", "pcm_s16le", cam_o.replace(".mp4", ".mov"),
        "-map", "[pv]", *enc, pov_o], log=os.path.join(outdir, "cut.log"))
    open(done, "w").write("ok")
    return cam_o.replace(".mp4", ".mov"), pov_o


def windows_expr(ws):
    return "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in ws) or "0"


def build(p, pieces, tag, test=None):
    outdir = os.path.join(p["work"], "out", tag)
    os.makedirs(outdir, exist_ok=True)
    T = C.Timeline(p, pieces)
    print(T.report())
    off = sync(p)
    print(f"card camera offset: {off:+.3f} s")
    if "--plan" in sys.argv:
        return
    cam_cut, pov_cut = cut(p, T, off, outdir)
    total = T.total

    # graphics
    g = lambda n: os.path.join(outdir, n)
    base_split(p, g("base.png")); mask_png(g("mask.png"))
    who = [] if TABLE else who_list(p)
    for w_ in who:
        bubbles_png(p, g(f"ring_{w_}.png"), w_)
    size = face_cmds(p, T, g("faces.cmd")) if who else {}
    lines = sub_lines(p, T)
    subs.write_srt([dict(a=l["a"], b=l["b"], spk=l["words"][0][1], text=" ".join(w for w, _ in l["words"])) for l in lines],
                   g("subs.srt"))
    sub_track(lines, total, g("subs.mov"))
    scores = [] if p.get("cards") else score_pngs(p, T, outdir)
    has_vals = bool(p.get("cards"))
    if has_vals:
        value_track(p, T, total, g("vals.mov"))
    if TABLE:   # top strip: episode pill, plus the live score on battle episodes
        scores = table_tops(p, T, scores, outdir)

    # full-screen windows (edit time)
    full = []
    for a, b in p.get("full", []):
        oa, ob = T.at("cam", a), T.at("cam", b) or T.end_of("cam", a)
        if oa is not None and ob is not None and ob > oa:
            full.append((oa, ob))
    fullx = p.get("full_x", 0.5)
    if TABLE:
        full = [(0.0, total + 1)]

    # audio: voice + soft sfx + lofi bed
    track = np.zeros(int((total + 2) * SR), np.float32)
    def place(t, snd, gain):
        x = getattr(sfxlib, snd)() if isinstance(snd, str) else snd
        i = int(t * SR); j = min(len(track), i + len(x)); track[i:j] += x[: j - i] * gain
    for a, b in full:
        place(max(0, a - 0.12), "softwhoosh", 0.35)
    for a, b, png in scores[1:]:
        place(a, "ding", 0.35); place(a, "sparkle", 0.25)
    mute = []
    for x in subs.load_words(p, "cam"):
        if re.sub(r"[^a-z']", "", x["w"].lower()) in subs.CENSOR:
            oa = T.at("cam", x["a"] - 0.03)
            if oa is not None:
                d_ = x["b"] - x["a"] + 0.06
                place(oa, sfxlib.bleep(d_), 0.22); mute.append((oa, oa + d_))
    sfx_wav, mus_wav = g("sfx.wav"), g("music.wav")
    for ct, _set, _secs in p.get("set_hits", []):
        et = T.at("cam", ct)
        if et is not None:
            place(et, "sparkle", 0.3); place(max(0, et - 0.1), "softwhoosh", 0.3)
    music.write_wav(sfx_wav, np.repeat(np.clip(track, -1, 1)[:, None], 2, axis=1))
    music.bed(mus_wav, total, [(0.0, total, p.get("music", [738, 282, 970, 400]))])

    # composite
    ring_idx = {w_: 8 + len(scores) + i for i, w_ in enumerate(who)}
    bw = int(1920 * BAND_H / 1080) // 2 * 2
    fh_w = int(1920 * H / 1080) // 2 * 2
    fc = [f"[2:v]format=rgba[base]",
          f"[1:v]split=2[pa][pb]",
          f"[pa]scale={bw}:{BAND_H},crop={W}:{BAND_H}:{(bw - W) // 2}:0[band]",
          f"[base][band]overlay=0:{BAND_Y}:shortest=1[s1]",
          f"[pb]scale={fh_w}:{H},crop={W}:{H}:{int((fh_w - W) * fullx)}:0[full]",
          f"[s1][full]overlay=0:0:enable='{windows_expr(full)}'[s2]"]
    if who:
        fc += [f"[0:v]sendcmd=f='{os.path.relpath(g('faces.cmd')).replace(os.sep, '/')}',split={len(who)}" + "".join(f"[c{i}]" for i in range(len(who))),
               f"[4:v]format=gray,split={len(who)}" + "".join(f"[m{i}]" for i in range(len(who)))]
    cur = "s2"
    for i, w_ in enumerate(who):
        S = size[w_]
        cx, cy = bubble_center(p, w_)
        pr = presence(p, T, w_)
        en = "" if pr is None else f":enable='{windows_expr(pr)}'"
        fc += [f"[c{i}]crop@{w_}={S}:{S}:0:0,scale={D}:{D},format=rgba[f{i}]",
               f"[f{i}][m{i}]alphamerge[fa{i}]",
               f"[{cur}][fa{i}]overlay={cx - D // 2}:{cy - D // 2}{en}[b{i}]",
               f"[b{i}][{ring_idx[w_]}:v]overlay=0:0{en}[bb{i}]"]
        cur = f"bb{i}"
    fc += [f"[{cur}]null[r]",
           f"[r][5:v]overlay=0:y='if({windows_expr(full)},{SUB_Y['full'] - SUB_H // 2},{SUB_Y['split'] - SUB_H // 2})':eof_action=pass[sb]"]
    cur, idx = "sb", 8
    if has_vals:   # running $ totals (input 3)
        fc.append(f"[{cur}][3:v]overlay=0:{1560 if not TABLE else 90}:eof_action=pass[vals]"); cur = "vals"
    extra_in = []
    for a, b, png in scores:
        extra_in += ["-i", png]
        if TABLE:
            fc.append(f"[{cur}][{idx}:v]overlay=0:90:enable='between(t,{a:.3f},{b:.3f})'[sc{idx}]")
        else:
            fc.append(f"[{cur}][{idx}:v]overlay=0:{1560}:enable='between(t,{a:.3f},{b:.3f})*not({windows_expr(full)})'[sc{idx}]")
        cur, idx = f"sc{idx}", idx + 1
    # "big hits of the set" lineups (qtrle clips over the table band)
    clip_in = []
    for j, (ct, set_id, secs) in enumerate(p.get("set_hits", [])):
        et = T.at("cam", ct)
        if et is None:
            continue
        import sethits
        clip = sethits.render(set_id, secs, g(f"sethits_{j}.mov"))
        k = 8 + len(extra_in) // 2 + len(who) + len(clip_in)
        clip_in += ["-i", clip]
        fc += [f"[{k}:v]setpts=PTS+{et:.3f}/TB[sh{j}]", f"[{cur}][sh{j}]overlay=0:{BAND_Y}:eof_action=pass[shv{j}]"]
        cur = f"shv{j}"
    fc.append(f"[{cur}]format=yuv420p[v]")
    mutex = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in mute) or "0"
    fc += [f"[0:a]volume=0:enable='{mutex}',highpass=f=70,acompressor=threshold=-22dB:ratio=3.5:attack=8:release=180:makeup=2,asplit=2[voice][sc]",
           f"[7:a]volume=0.42,atrim=duration={total:.2f}[mus0]",
           "[mus0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[mus]",
           f"[voice][6:a][mus]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"]
    fcp = g("fc.txt"); open(fcp, "w").write(";\n".join(fc))
    out = os.path.join(p["work"], "out", f"{p['name']}_{tag}_master.mp4")
    args = ["-i", cam_cut, "-i", pov_cut, "-loop", "1", "-framerate", "30000/1001", "-i", g("base.png"),
            *(["-i", g("vals.mov")] if has_vals else ["-loop", "1", "-framerate", "30000/1001", "-i", g("base.png")]),
            "-loop", "1", "-framerate", "30000/1001", "-i", g("mask.png"),
            "-i", g("subs.mov"), "-i", sfx_wav, "-i", mus_wav]
    for w_ in who:
        extra_in += ["-i", g(f"ring_{w_}.png")]
    for e in range(0, len(extra_in), 2):
        args += ["-loop", "1", "-framerate", "30000/1001"] + extra_in[e:e + 2]
    args += clip_in
    lim = ["-t", str(test)] if test else ["-t", f"{total:.3f}"]
    sh(["ffmpeg", "-hide_banner", "-y", *args, "-filter_complex_script", fcp, "-map", "[v]", "-map", "[a]", *lim,
        *venc(19), "-r", "30000/1001",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], log=out + ".log")
    print("master ->", out)
    return out, total


def deliver(master, total):
    base = master.replace("_master.mp4", "")
    vb = int(min(8000, (380 * 8 * 1024) / total - 200))
    enc = (["-c:v", "h264_nvenc", "-preset", "p6", "-rc", "vbr"] if GPU else ["-c:v", "libx264", "-preset", "medium"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", master, *enc, "-b:v", f"{vb}k",
        "-maxrate", "8000k", "-bufsize", "10000k", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", base + "_1080p.mp4"])
    sh(["ffmpeg", "-v", "error", "-y", "-i", master, "-vf", "scale=720:-2", "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "26", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", base + "_preview720.mp4"])
    return base + "_1080p.mp4", base + "_preview720.mp4"


if __name__ == "__main__":
    p = C.load_project(sys.argv[1])
    test = float(sys.argv[sys.argv.index("--test") + 1]) if "--test" in sys.argv else None
    if "--short" in sys.argv:
        pieces, tag = p["short"], "short"
    elif TABLE and p.get("table_short"):
        pieces, tag = p["table_short"], "table"
    else:
        pieces = p["timeline"] or [("cam", p.get("start", 0.0), p.get("end", dur_of(C.src_path(p, "cam"))))]
        tag = "episode"
    if TABLE and not tag.startswith("table"):
        tag = "table_" + tag
    if test:
        a = pieces[0]
        pieces = [(a[0], a[1], min(a[2], a[1] + test * 1.6))]
        tag += "_test"
    r = build(p, pieces, tag, test)
    if r and not test:
        for f in deliver(*r):
            print("deliver ->", f)
