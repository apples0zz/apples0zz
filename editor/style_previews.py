"""Still previews of the 8 short styles (see editor/STYLES.md).

    python3 editor/style_previews.py cam.jpg pov.jpg out.jpg
cam.jpg = a frame from Aiden's phone (both faces), pov.jpg = the card camera at the same moment.
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
sys.path.insert(0, __import__("os").path.dirname(__file__))
import ghbrand as GB

W, H = 1080, 1920
F = GB.FONTS + "/"
INK = (16, 16, 24); WHITE = (255, 255, 255)
SOPH, AID = (255, 92, 196), (150, 110, 255)
FACES = {"Sophie": (0.27, 0.49, 0.31), "Aiden": (0.76, 0.35, 0.33)}


def fnt(name, size):
    return GB.font(F + name, size)


def face(cam, who, d, shape="circle", zoom=1.85):
    cx, cy, sz = FACES[who]
    w, h = cam.size; s = int(sz * h * zoom)
    x = int(min(max(cx * w - s / 2, 0), w - s)); y = int(min(max(cy * h - s / 2, 0), h - s))
    im = cam.crop((x, y, x + s, y + s)).resize((d, d), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (d, d), 0); dr = ImageDraw.Draw(m)
    if shape == "circle": dr.ellipse((0, 0, d - 1, d - 1), fill=255)
    elif shape == "round": dr.rounded_rectangle((0, 0, d - 1, d - 1), d // 6, fill=255)
    else: dr.rectangle((0, 0, d - 1, d - 1), fill=255)
    im.putalpha(m)
    return im


def ringed(cam, who, d, col, rw=14, outline=INK):
    out = Image.new("RGBA", (d + 2 * rw + 10, d + 2 * rw + 10), (0, 0, 0, 0))
    dr = ImageDraw.Draw(out); n = out.size[0]
    dr.ellipse((0, 0, n - 1, n - 1), fill=outline); dr.ellipse((5, 5, n - 6, n - 6), fill=col)
    out.alpha_composite(face(cam, who, d), (rw + 5, rw + 5))
    return out


def table(pov, w, h, cx=0.45, zoom=1.0):
    s = max(w / pov.size[0], h / pov.size[1]) * zoom
    im = pov.resize((int(pov.size[0] * s) + 1, int(pov.size[1] * s) + 1), Image.LANCZOS)
    x = int(min(max(cx * im.size[0] - w / 2, 0), im.size[0] - w)); y = (im.size[1] - h) // 2
    return im.crop((x, y, x + w, y + h)).convert("RGBA")


def grad(a, b):
    y = np.linspace(0, 1, H)[:, None, None]
    g = np.array(a) * (1 - y) + np.array(b) * y
    return Image.fromarray(np.repeat(g, W, 1).astype(np.uint8), "RGB").convert("RGBA")


def words(cv, parts, f, cy, stroke=9, shadow=True, cx=W / 2, anchor="center"):
    d = ImageDraw.Draw(cv)
    tw = sum(f.getlength(t) for t, _ in parts)
    x = cx - tw / 2 if anchor == "center" else cx
    for t, c in parts:
        if shadow:
            d.text((x + 4, cy + 7), t, font=f, fill=INK, anchor="lm", stroke_width=stroke, stroke_fill=INK)
        d.text((x, cy), t, font=f, fill=c, anchor="lm", stroke_width=stroke, stroke_fill=INK)
        x += f.getlength(t)


def burst(cv, cx, cy, r1, r2, col, n=18, width=14):
    d = ImageDraw.Draw(cv)
    for k in range(n):
        a = k / n * np.pi * 2 + 0.1
        d.line((cx + r1 * np.cos(a), cy + r1 * np.sin(a), cx + r2 * np.cos(a), cy + r2 * np.sin(a)), fill=col, width=width)


def sticker(text, fname, size, fill, bg, rot=0, pad=22, stroke=INK):
    f = fnt(fname, size)
    w = int(f.getlength(text)) + 2 * pad; h = int(size * 1.25) + pad
    im = Image.new("RGBA", (w + 16, h + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, w + 8, h + 8), 18, fill=bg, outline=stroke, width=6)
    d.text((w / 2 + 8, h / 2 + 8), text, font=f, fill=fill, anchor="mm")
    return im.rotate(rot, expand=True, resample=Image.BICUBIC)


def paste(cv, im, cx, cy):
    cv.alpha_composite(im, (int(cx - im.size[0] / 2), int(cy - im.size[1] / 2)))


# ---------------------------------------------------------------- the 8 styles
def s1_slop(cam, pov):
    cv = grad((255, 60, 120), (255, 170, 0))
    cv.alpha_composite(table(pov, W, 1180, zoom=1.15), (0, 400))
    d = ImageDraw.Draw(cv)
    d.rectangle((0, 392, W, 400), fill=(255, 235, 0)); d.rectangle((0, 1580, W, 1588), fill=(255, 235, 0))
    paste(cv, ringed(cam, "Sophie", 300, SOPH, rw=16, outline=(255, 235, 0)), 210, 210)
    paste(cv, ringed(cam, "Aiden", 300, AID, rw=16, outline=(255, 235, 0)), 870, 210)
    paste(cv, sticker("VS", "Anton-Regular.ttf", 90, WHITE, (230, 20, 40), rot=-6), 540, 210)
    words(cv, [("NO WAY ", WHITE), ("MEWTWO", (255, 235, 0)), ("!!", WHITE)], fnt("Anton-Regular.ttf", 120), 1250, stroke=12)
    d.ellipse((560, 760, 900, 1060), outline=(255, 30, 30), width=14)
    d.line((300, 640, 560, 840), fill=(255, 30, 30), width=18); d.polygon([(560, 840), (505, 840), (548, 790)], fill=(255, 30, 30))
    paste(cv, sticker("+1 HIT", "LuckiestGuy-Regular.ttf", 64, INK, (255, 235, 0), rot=8), 860, 520)
    d.rounded_rectangle((60, 1640, 1020, 1680), 20, fill=(0, 0, 0, 120)); d.rounded_rectangle((60, 1640, 700, 1680), 20, fill=(255, 235, 0))
    return cv


def s2_minimal(cam, pov):
    cv = Image.new("RGBA", (W, H), (246, 241, 234, 255))
    t = table(pov, 1000, 1150)
    m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, t.size[0] - 1, t.size[1] - 1), 36, fill=255); t.putalpha(m)
    cv.alpha_composite(t, (40, 360))
    for who, x in (("Sophie", 40), ("Aiden", 560)):
        f = face(cam, who, 280, "round")
        cv.alpha_composite(f, (x + 100, 40))
    d = ImageDraw.Draw(cv)
    d.text((240, 335), "Sophie", font=fnt("Montserrat-Bold.ttf", 30), fill=(60, 50, 60), anchor="mm")
    d.text((780, 335), "Aiden", font=fnt("Montserrat-Bold.ttf", 30), fill=(60, 50, 60), anchor="mm")
    f = fnt("Montserrat-Bold.ttf", 52)
    d.rounded_rectangle((90, 1560, 990, 1680), 26, fill=(30, 26, 32))
    d.text((540, 1620), "No way, that's the Mewtwo!", font=f, fill=WHITE, anchor="mm")
    d.text((540, 1740), "Episode 5  ·  High roller picks", font=fnt("Montserrat-Bold.ttf", 34), fill=(120, 110, 115), anchor="mm")
    return cv


def s3_edgy(cam, pov):
    cv = Image.new("RGBA", (W, H), (10, 10, 12, 255))
    t = ImageEnhance.Contrast(table(pov, W, 1180, zoom=1.05).convert("RGB")).enhance(1.25).convert("RGBA")
    cv.alpha_composite(t, (0, 420))
    rng = np.random.default_rng(2); grain = Image.fromarray(rng.integers(0, 40, (H, W), dtype=np.uint8), "L")
    cv.alpha_composite(Image.merge("RGBA", (grain, grain, grain, grain.point(lambda v: v // 2))))
    d = ImageDraw.Draw(cv)
    acid = (190, 255, 40)
    for who, x in (("Sophie", 40), ("Aiden", 560)):
        f = face(cam, who, 300, "square").convert("RGB")
        f = ImageOps.autocontrast(f).convert("RGBA")
        cv.alpha_composite(f.resize((480, 300)) if False else f, (x + 90, 70))
        d.rectangle((x + 90, 70, x + 390, 370), outline=acid if who == "Sophie" else WHITE, width=4)
        d.text((x + 90, 385), who.upper(), font=fnt("Anton-Regular.ttf", 34), fill=acid if who == "Sophie" else WHITE)
    d.line((0, 420, W, 420), fill=WHITE, width=2); d.line((0, 1600, W, 1600), fill=WHITE, width=2)
    f = fnt("Anton-Regular.ttf", 96)
    d.text((70, 1700), "NO WAY.", font=f, fill=WHITE, anchor="lm")
    tw = f.getlength("NO WAY. ")
    d.rectangle((70 + tw - 8, 1640, 70 + tw + f.getlength("MEWTWO") + 8, 1760), fill=acid)
    d.text((70 + tw, 1700), "MEWTWO", font=f, fill=(10, 10, 12), anchor="lm")
    d.text((1010, 460), "EP.05 / HIGH ROLLER", font=fnt("Anton-Regular.ttf", 30), fill=WHITE, anchor="rt")
    return cv


def s4_basic(cam, pov):
    cv = table(pov, W, H, zoom=1.0)
    words(cv, [("No way, that's the Mewtwo!", WHITE)], fnt("Montserrat-Bold.ttf", 54), 1500, stroke=5, shadow=False)
    return cv


def _motion_base(cam, pov):
    cv = grad((96, 40, 200), (10, 150, 90))
    cv.alpha_composite(table(pov, W, 1080, zoom=1.35, cx=0.5), (0, 410))   # punch-in zoom on the reveal
    paste(cv, ringed(cam, "Sophie", 340, SOPH), 220, 200)
    paste(cv, ringed(cam, "Aiden", 340, AID), 860, 200)
    burst(cv, 540, 950, 330, 520, (255, 235, 120), width=16)
    # big reaction cut-in (face pops over the table)
    big = ringed(cam, "Sophie", 520, SOPH, rw=18)
    paste(cv, big.rotate(-6, expand=True, resample=Image.BICUBIC), 320, 1180)
    words(cv, [("NO WAY ", SOPH), ("MEWTWO!", (255, 235, 120))], fnt("LuckiestGuy-Regular.ttf", 84), 1600)
    return cv


def s5_motion(cam, pov):
    cv = _motion_base(cam, pov)
    d = ImageDraw.Draw(cv)
    for k in range(6):   # speed lines at the edges
        d.line((0, 450 + k * 160, 120, 470 + k * 160), fill=(255, 255, 255, 200), width=6)
        d.line((W, 450 + k * 160, W - 120, 470 + k * 160), fill=(255, 255, 255, 200), width=6)
    paste(cv, sticker("ZOOM 1.35x, THEN CUT TO FACE", "Montserrat-Bold.ttf", 30, WHITE, (0, 0, 0, 170), stroke=(0, 0, 0, 0)), 540, 1760)
    return cv


def s6_sfx(cam, pov):
    cv = _motion_base(cam, pov)
    paste(cv, sticker("*DING!*", "LuckiestGuy-Regular.ttf", 64, INK, (255, 235, 120), rot=10), 860, 560)
    paste(cv, sticker("*WHOOSH*", "LuckiestGuy-Regular.ttf", 50, WHITE, AID, rot=-8), 230, 560)
    paste(cv, sticker("*BOOM*", "LuckiestGuy-Regular.ttf", 58, WHITE, (230, 30, 50), rot=6), 820, 1330)
    paste(cv, sticker("SFX on every cut, zoom & hit", "Montserrat-Bold.ttf", 30, WHITE, (0, 0, 0, 170), stroke=(0, 0, 0, 0)), 540, 1760)
    return cv


def _fried(im):
    im = ImageEnhance.Color(im.convert("RGB")).enhance(2.6)
    im = ImageEnhance.Contrast(im).enhance(1.7)
    im = ImageEnhance.Sharpness(im).enhance(4)
    return im.convert("RGBA")


def s7_memes(cam, pov):
    cv = _motion_base(cam, pov)
    # meme cut-in: Aiden's face deep-fried with impact-style text (callback to "I'm getting fried")
    f = _fried(face(cam, "Aiden", 520, "square"))
    fr = Image.new("RGBA", (540, 640), WHITE); fr.alpha_composite(f, (10, 10))
    d = ImageDraw.Draw(fr)
    d.text((270, 590), "GETTING FRIED", font=fnt("Anton-Regular.ttf", 64), fill=WHITE, anchor="mm", stroke_width=6, stroke_fill=INK)
    paste(cv, fr.rotate(5, expand=True, resample=Image.BICUBIC), 790, 760)
    paste(cv, sticker("L", "Anton-Regular.ttf", 120, WHITE, (230, 30, 50), rot=-12), 960, 1120)
    paste(cv, sticker("memes: our own reactions remixed (no downloaded clips)", "Montserrat-Bold.ttf", 26, WHITE, (0, 0, 0, 170), stroke=(0, 0, 0, 0)), 540, 1760)
    return cv


def s8_minimal_plus(cam, pov):
    cv = s2_minimal(cam, pov)
    t = table(pov, 1000, 1150, zoom=1.3)
    m = Image.new("L", t.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, t.size[0] - 1, t.size[1] - 1), 36, fill=255); t.putalpha(m)
    cv.alpha_composite(t, (40, 360))
    big = face(cam, "Sophie", 420, "round")
    sh = Image.new("RGBA", (470, 470), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 20, 460, 465), 80, fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(big, (25, 25))
    paste(cv, sh.rotate(-4, expand=True, resample=Image.BICUBIC), 300, 1200)
    paste(cv, sticker("ding", "Montserrat-Bold.ttf", 36, (60, 50, 60), (255, 255, 255), rot=8, stroke=(220, 210, 200)), 880, 450)
    f = _fried(face(cam, "Aiden", 260, "round"))
    paste(cv, f.rotate(6, expand=True, resample=Image.BICUBIC), 860, 1260)
    d = ImageDraw.Draw(cv)
    d.text((860, 1420), "aiden, fried", font=fnt("Montserrat-Bold.ttf", 32), fill=(60, 50, 60), anchor="mm")
    return cv


STYLES = [("1 YOUTUBE SLOP", s1_slop), ("2 MINIMAL", s2_minimal), ("3 MODERN EDGY", s3_edgy), ("4 VERY BASIC", s4_basic),
          ("5 MOTION", s5_motion), ("6 MOTION + SFX", s6_sfx), ("7 MOTION + MEMES", s7_memes), ("8 MINIMAL + ALL", s8_minimal_plus)]

if __name__ == "__main__":
    cam, pov = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB")
    tw, th = 405, 720
    sheet = Image.new("RGB", (4 * tw + 5 * 20, 2 * (th + 70) + 20), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (name, fn) in enumerate(STYLES):
        x, y = 20 + (i % 4) * (tw + 20), 10 + (i // 4) * (th + 70)
        d.text((x + tw / 2, y + 30), name, font=fnt("LuckiestGuy-Regular.ttf", 40), fill=INK, anchor="mm")
        sheet.paste(fn(cam, pov).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + 60))
    sheet.save(sys.argv[3], quality=92)
