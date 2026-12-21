"""Gholdengo Haters brand kit: logo (a gold coin with a red "no" slash + wordmark), colors, fonts and style frames.

    python3 editor/ghbrand.py logo out.png          # transparent logo
    python3 editor/ghbrand.py frames cam.jpg pov.jpg out.jpg   # style-frame comparison
All artwork is drawn here (no official Pokemon art).
"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
DISPLAY = os.path.join(FONTS, "LuckiestGuy-Regular.ttf")
HEAVY = os.path.join(FONTS, "Anton-Regular.ttf")
BOLD = os.path.join(FONTS, "Montserrat-ExtraBold.ttf")

GOLD = (255, 196, 42); GOLD_D = (176, 112, 10); GOLD_L = (255, 236, 150)
RED = (232, 36, 52); INK = (22, 16, 28); CREAM = (255, 246, 222)
SOPHIE = (255, 92, 196); AIDEN = (124, 84, 255)


def font(path, size):
    return ImageFont.truetype(path, size)


def radial(size, inner, outer, center=(0.38, 0.32)):
    w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.hypot(x / w - center[0], y / h - center[1]) / 0.85
    d = np.clip(d, 0, 1)[..., None]
    a = np.array(inner, np.float32); b = np.array(outer, np.float32)
    return Image.fromarray((a * (1 - d) + b * d).astype(np.uint8), "RGB")


def coin(d, slash=True):
    """gold coin, d px across, with a red prohibition ring + slash."""
    S = d * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    m = int(S * 0.06)
    face = radial((S, S), GOLD_L, GOLD_D)
    mask = Image.new("L", (S, S), 0); ImageDraw.Draw(mask).ellipse([m, m, S - m, S - m], fill=255)
    img.paste(face, (0, 0), mask)
    dr = ImageDraw.Draw(img)
    # rim ridges + inner ring
    for k in range(72):
        a = k / 72 * math.tau
        r1, r2 = S / 2 - m - S * 0.01, S / 2 - m - S * 0.05
        dr.line([(S / 2 + r1 * math.cos(a), S / 2 + r1 * math.sin(a)), (S / 2 + r2 * math.cos(a), S / 2 + r2 * math.sin(a))],
                fill=GOLD_D + (255,), width=max(2, S // 160))
    r = S / 2 - m - S * 0.08
    dr.ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], outline=GOLD_D + (255,), width=S // 60)
    f = font(DISPLAY, int(S * 0.46))
    dr.text((S / 2 + S * 0.012, S / 2 + S * 0.03), "G", font=f, fill=GOLD_D + (255,), anchor="mm")
    dr.text((S / 2, S / 2 + S * 0.01), "G", font=f, fill=GOLD_L + (255,), anchor="mm")
    dr.ellipse([m, m, S - m, S - m], outline=INK + (255,), width=S // 40)
    if slash:
        w = int(S * 0.085)
        dr.ellipse([m // 2, m // 2, S - m // 2, S - m // 2], outline=RED + (255,), width=w)
        a = math.radians(45); r = S / 2 - m / 2 - w / 2
        dr.line([(S / 2 - r * math.cos(a), S / 2 - r * math.sin(a)), (S / 2 + r * math.cos(a), S / 2 + r * math.sin(a))],
                fill=RED + (255,), width=w)
    return img.resize((d, d), Image.LANCZOS)


def outlined(text, fpath, size, fill, stroke=INK, sw=None, shadow=True, tracking=0):
    f = font(fpath, size)
    sw = sw if sw is not None else max(3, size // 9)
    bb = f.getbbox(text, stroke_width=sw)
    w, h = bb[2] - bb[0] + 20 + tracking * len(text), bb[3] - bb[1] + 30
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 10 - bb[0]
    for ch in text if tracking else [text]:
        if shadow:
            d.text((x + size * 0.04, 10 - bb[1] + size * 0.07), ch, font=f, fill=stroke + (255,), stroke_width=sw, stroke_fill=stroke + (255,))
        d.text((x, 10 - bb[1]), ch, font=f, fill=fill + (255,) if len(fill) == 3 else fill, stroke_width=sw, stroke_fill=stroke + (255,))
        x += f.getlength(ch) + tracking
    return img


def gold_text(text, fpath, size, sw=None):
    """text with a vertical gold gradient fill and a dark outline."""
    base = outlined(text, fpath, size, (255, 255, 255), sw=sw)
    f = font(fpath, size)
    mask = Image.new("L", base.size, 0)
    bb = f.getbbox(text, stroke_width=sw or max(3, size // 9))
    ImageDraw.Draw(mask).text((10 - bb[0], 10 - bb[1]), text, font=f, fill=255)
    h = base.size[1]
    grad = np.zeros((h, base.size[0], 3), np.float32)
    t = np.linspace(0, 1, h)[:, None, None]
    top, mid, bot = np.array(GOLD_L), np.array(GOLD), np.array(GOLD_D)
    grad[:] = np.where(t < 0.5, top * (1 - t * 2) + mid * t * 2, mid * (2 - t * 2) + bot * (t * 2 - 1))
    g = Image.fromarray(grad.astype(np.uint8), "RGB").convert("RGBA")
    out = base.copy(); out.paste(g, (0, 0), mask)
    return out


def logo(width=760):
    """stacked lockup: coin + GHOLDENGO / HATERS."""
    c = coin(int(width * 0.36))
    top = gold_text("GHOLDENGO", DISPLAY, int(width * 0.115))
    bot = outlined("HATERS", DISPLAY, int(width * 0.2), RED, sw=int(width * 0.018))
    tw = max(top.size[0], bot.size[0])
    W = c.size[0] + tw - int(width * 0.02); H = max(c.size[1], top.size[1] + bot.size[1] - int(width * 0.03))
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    img.alpha_composite(c, (0, (H - c.size[1]) // 2))
    x0 = c.size[0] - int(width * 0.02)
    yt = (H - (top.size[1] + bot.size[1] - int(width * 0.03))) // 2
    img.alpha_composite(top, (x0 + (tw - top.size[0]) // 2, yt))
    img.alpha_composite(bot, (x0 + (tw - bot.size[0]) // 2, yt + top.size[1] - int(width * 0.03)))
    r = width / img.size[0]
    return img.resize((width, int(img.size[1] * r)), Image.LANCZOS)


def circ(im, d, ring, rw=14, cx=0.5, cy=0.5, zoom=1.0):
    w, h = im.size
    s = int(min(w, h) / zoom)
    x = int(min(max(cx * w - s / 2, 0), w - s)); y = int(min(max(cy * h - s / 2, 0), h - s))
    face = im.crop((x, y, x + s, y + s)).resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d, d), 0); ImageDraw.Draw(m).ellipse([0, 0, d - 1, d - 1], fill=255)
    out = Image.new("RGBA", (d + 2 * rw, d + 2 * rw), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out)
    dr.ellipse([0, 0, d + 2 * rw - 1, d + 2 * rw - 1], fill=ring + (255,))
    dr.ellipse([rw // 2, rw // 2, d + 2 * rw - rw // 2, d + 2 * rw - rw // 2], outline=INK + (255,), width=4)
    out.paste(face, (rw, rw), m)
    return out


def rounded(im, r, border=None, bw=0):
    im = im.convert("RGBA")
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    if border:
        ImageDraw.Draw(out).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, outline=border + (255,), width=bw)
    return out


def fill_crop(im, w, h, cx=0.5):
    s = max(w / im.size[0], h / im.size[1])
    im = im.resize((int(im.size[0] * s + 1), int(im.size[1] * s + 1)), Image.LANCZOS)
    x = int(min(max(cx * im.size[0] - w / 2, 0), im.size[0] - w)); y = (im.size[1] - h) // 2
    return im.crop((x, y, x + w, y + h))


def coin_pattern(W, H, bg, alpha=40, seed=3):
    img = Image.new("RGBA", (W, H), bg + (255,))
    rng = np.random.default_rng(seed)
    c = coin(110)
    for _ in range(34):
        cc = c.rotate(rng.uniform(-30, 30), resample=Image.BICUBIC)
        a = cc.split()[3].point(lambda v: v * alpha // 255); cc.putalpha(a)
        img.alpha_composite(cc, (int(rng.uniform(-40, W)), int(rng.uniform(-40, H))))
    return img


def sub_bar(text_parts, style):
    """subtitle: [(text, color)] in Luckiest Guy."""
    f = font(DISPLAY, 70)
    w = sum(f.getlength(t) for t, _ in text_parts) + 40
    img = Image.new("RGBA", (int(w) + 40, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 30
    for t, col in text_parts:
        d.text((x + 4, 34), t, font=f, fill=INK + (255,), stroke_width=9, stroke_fill=INK + (255,))
        d.text((x, 28), t, font=f, fill=col + (255,), stroke_width=9, stroke_fill=INK + (255,))
        x += f.getlength(t)
    return img


def frame_a(cam, pov, faces):
    """A: HATER CLUB - black, gold & red. Coin-rim face cams, gold-framed table, scoreboard."""
    W, H = 1080, 1920
    img = coin_pattern(W, H, (20, 14, 26), alpha=34)
    # red diagonal band behind faces
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).polygon([(0, 140), (W, 40), (W, 520), (0, 620)], fill=(120, 14, 30, 255))
    img.alpha_composite(band)
    lg = logo(560); img.alpha_composite(lg, ((W - lg.size[0]) // 2, 28))
    for who, x, ring in (("Sophie", 70, SOPHIE), ("Aiden", 590, AIDEN)):
        cx, cy, sz = faces[who]
        b = circ(cam, 380, GOLD, rw=18, cx=cx, cy=cy, zoom=1 / (sz * 1.9))
        img.alpha_composite(b, (x, 230))
        tag = outlined(who.upper(), DISPLAY, 50, ring, sw=7)
        img.alpha_composite(tag, (x + 210 - tag.size[0] // 2, 610))
    t = rounded(fill_crop(pov, 1000, 900, 0.45), 34, border=GOLD, bw=12)
    img.alpha_composite(t, (40, 720))
    s = sub_bar([("NO WAY ", (255, 255, 255)), ("MEWTWO!", GOLD)], "a")
    img.alpha_composite(s, ((W - s.size[0]) // 2, 1530))
    # scoreboard
    sb = Image.new("RGBA", (W, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(sb)
    d.rounded_rectangle([40, 30, W - 40, 210], 40, fill=(12, 8, 16, 255), outline=GOLD + (255,), width=8)
    for name, col, n, x in (("SOPHIE", SOPHIE, 2, 110), ("AIDEN", AIDEN, 1, 640)):
        d.text((x, 62), name, font=font(DISPLAY, 58), fill=col, stroke_width=5, stroke_fill=INK)
        for k in range(3):
            c = coin(58, slash=False) if k < n else coin(58, slash=False).point(lambda v: v // 3)
            sb.alpha_composite(c, (x + k * 66, 130))
    vs = outlined("VS", DISPLAY, 70, RED, sw=8); sb.alpha_composite(vs, ((W - vs.size[0]) // 2, 70))
    img.alpha_composite(sb, (0, 1680))
    return img


def frame_b(cam, pov, faces):
    """B: GOLD RUSH - the purple-green mockup layout, rebranded: gold coins, logo bug, gold-edged pills."""
    W, H = 1080, 1920
    y = np.linspace(0, 1, H)[:, None, None]
    g = np.array((96, 40, 200)) * (1 - y) + np.array((10, 150, 90)) * y
    img = Image.fromarray(np.repeat(g, W, 1).astype(np.uint8), "RGB").convert("RGBA")
    img.alpha_composite(coin_pattern(W, H, (0, 0, 0), alpha=60).split()[3].point(lambda v: 0).convert("RGBA") if False else Image.new("RGBA", (W, H)))
    pat = coin_pattern(W, H, (0, 0, 0), alpha=55, seed=9); pat.putalpha(ImageChops.subtract(pat.split()[3], Image.new("L", (W, H), 255 - 55)))
    img.alpha_composite(pat)
    for who, x, ring in (("Sophie", 80, SOPHIE), ("Aiden", 640, AIDEN)):
        cx, cy, sz = faces[who]
        img.alpha_composite(circ(cam, 330, ring, rw=20, cx=cx, cy=cy, zoom=1 / (sz * 1.9)), (x, 70))
    c = coin(170); img.alpha_composite(c, ((W - 170) // 2, 160))
    t = rounded(fill_crop(pov, 1080, 820, 0.45), 0)
    img.alpha_composite(t, (0, 560))
    ImageDraw.Draw(img).rectangle([0, 552, W, 566], fill=GOLD); ImageDraw.Draw(img).rectangle([0, 1376, W, 1390], fill=GOLD)
    s = sub_bar([("NO WAY ", (255, 255, 255)), ("MEWTWO!", GOLD)], "b")
    img.alpha_composite(s, ((W - s.size[0]) // 2, 1240))
    lg = logo(620); img.alpha_composite(lg, ((W - lg.size[0]) // 2, 1440))
    d = ImageDraw.Draw(img)
    for name, col, n, x in (("SOPHIE 2", SOPHIE, 2, 70), ("AIDEN 1", AIDEN, 1, 590)):
        d.rounded_rectangle([x, 1720, x + 420, 1830], 55, fill=CREAM, outline=GOLD, width=8)
        d.text((x + 210, 1776), name, font=font(DISPLAY, 60), fill=col, anchor="mm", stroke_width=4, stroke_fill=INK)
    return img


def frame_c(cam, pov, faces):
    """C: WANTED / STAMPED - cream poster paper, red stamps, table as a taped polaroid."""
    W, H = 1080, 1920
    rng = np.random.default_rng(1)
    paper = (np.array(CREAM, np.float32)[None, None] + rng.normal(0, 7, (H, W, 1))).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(paper, "RGB").convert("RGBA")
    d = ImageDraw.Draw(img)
    for yy in range(0, H, 60):
        d.line([(0, yy), (W, yy - 300)], fill=(240, 222, 190), width=18)
    lg = logo(700); img.alpha_composite(lg, ((W - lg.size[0]) // 2, 30))
    for who, x, ring, rot in (("Sophie", 60, SOPHIE, -4), ("Aiden", 600, AIDEN, 3)):
        cx, cy, sz = faces[who]
        b = circ(cam, 360, ring, rw=16, cx=cx, cy=cy, zoom=1 / (sz * 1.9))
        img.alpha_composite(b.rotate(rot, resample=Image.BICUBIC, expand=True), (x, 330))
    pol = Image.new("RGBA", (980, 920), (255, 255, 255, 255))
    pol.paste(fill_crop(pov, 920, 780, 0.45), (30, 30))
    pd = ImageDraw.Draw(pol); pd.text((490, 860), "PACK #12", font=font(DISPLAY, 50), fill=INK, anchor="mm")
    sh = Image.new("RGBA", (1040, 980), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([30, 30, 1010, 950], fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(pol, (30, 30))
    sh = sh.rotate(-2, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(sh, (10, 730))
    tape = Image.new("RGBA", (220, 60), (255, 220, 120, 190))
    img.alpha_composite(tape.rotate(8, expand=True), (420, 720))
    st = outlined("HATED!", DISPLAY, 120, RED, stroke=RED, sw=0, shadow=False).rotate(14, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(st, (640, 1420))
    s = sub_bar([("NO WAY ", (255, 255, 255)), ("MEWTWO!", GOLD)], "c")
    img.alpha_composite(s, ((W - s.size[0]) // 2, 1640))
    return img


if __name__ == "__main__":
    if sys.argv[1] == "logo":
        logo(int(sys.argv[3]) if len(sys.argv) > 3 else 900).save(sys.argv[2])
    elif sys.argv[1] == "frames":
        cam, pov = Image.open(sys.argv[2]).convert("RGB"), Image.open(sys.argv[3]).convert("RGB")
        faces = {"Sophie": (0.27, 0.49, 0.31), "Aiden": (0.76, 0.35, 0.33)}
        fr = [f(cam, pov, faces) for f in (frame_a, frame_b, frame_c)]
        out = Image.new("RGB", (3 * 540 + 40, 960 + 90), (255, 255, 255))
        dd = ImageDraw.Draw(out)
        for i, (f, name) in enumerate(zip(fr, ("A  HATER CLUB", "B  GOLD RUSH", "C  WANTED"))):
            out.paste(f.convert("RGB").resize((540, 960), Image.LANCZOS), (i * 560, 90))
            dd.text((i * 560 + 270, 45), name, font=font(DISPLAY, 48), fill=INK, anchor="mm")
        out.save(sys.argv[4], quality=92)
