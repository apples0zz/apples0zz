""""THE BIG HITS OF <SET>" segment: when we say "these are the big hits of the set" (or "the chase cards", "what we're
hunting for"...), the top cards of that set pop in one by one over the table with their current prices.

Project: "set_hits": [(cam_time, set_id, seconds), ...]   e.g. (296.9, "me06", 6)  -> top 5 Delta Reign cards
Find candidate moments:  python3 editor/sethits.py <project> --find
Make the clip only:      python3 editor/sethits.py <project> --render me06 6 out.mov
Prices come from TCGdex (TCGplayer market, free) and are cached in work/cardref/<set>/prices.json for a day.
"""
import datetime, json, os, re, subprocess, sys, time
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C, ghbrand as GB, prices

W, BOX_H = 1080, 1080
INK, GREEN = (16, 16, 24), (120, 255, 140)
HIT_RARITIES = ("Rare", "Ultra", "Illustration", "Hyper", "Secret", "ACE", "Double", "Shiny", "Mega")
PHRASES = r"(big hits?|chase( cards?)?|top chase|hits of (the|this) set|hunting for|the hits|best cards?|money cards?)"


def top_cards(set_id, n=5):
    d = os.path.join(C.REPO, "work", "cardref", set_id); os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "prices.json")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < 86400:
        allp = json.load(open(path))
    else:
        cards = prices._get(f"{prices.API}/sets/{set_id}")["cards"]
        allp = []
        for c in cards:
            try:
                info = prices.tcgdex(set_id, c["localId"])
            except Exception:
                continue
            if any(r in info["rarity"] for r in HIT_RARITIES) or info["price"] >= 5:
                allp.append(info)
        json.dump(allp, open(path, "w"), indent=1)
    return sorted(allp, key=lambda x: -x["price"])[:n], allp


def card_img(info, w):
    d = os.path.join(C.REPO, "work", "cardref", "high"); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, re.sub(r"[^\w.-]", "_", info["image"].split("/en/")[-1]) + ".png")
    if not os.path.exists(p):
        open(p, "wb").write(prices.urllib.request.urlopen(prices.urllib.request.Request(info["image"], headers=prices.UA), timeout=60).read())
    im = Image.open(p).convert("RGBA")
    return im.resize((w, int(w * im.height / im.width)), Image.LANCZOS)


def render(set_id, seconds, out, fps=30000 / 1001):
    """RGBA qtrle clip (1080 x BOX_H): title + top 5 cards popping in one by one with prices."""
    top, _ = top_cards(set_id)
    set_name = top[0]["set"] if top else set_id
    f_t, f_p, f_n = GB.font(GB.DISPLAY, 70), GB.font(GB.HEAVY, 52), GB.font(GB.BOLD, 26)
    # layout: #1 big in the middle, 2-5 in the corners
    slots = [(540, 540, 330), (190, 300, 220), (890, 300, 220), (190, 810, 220), (890, 810, 220)]
    order = list(range(len(top)))[::-1]            # reveal from #5 up to #1
    sprites = []
    for i, info in enumerate(top):
        x, y, w = slots[i]
        im = card_img(info, w)
        sh = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((20, 26, im.width + 20, im.height + 26), 14, fill=(0, 0, 0, 140))
        sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im, (20, 20))
        sprites.append((x, y, sh, info))
    n = int(seconds * fps)
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{BOX_H}", "-r", "30000/1001",
                             "-i", "-", "-c:v", "qtrle", out], stdin=subprocess.PIPE)
    step = min(0.45, (seconds - 2.0) / max(1, len(top)))
    for k in range(n):
        t = k / fps
        fade = min(1, t / 0.25, (seconds - t) / 0.35)
        cv = Image.new("RGBA", (W, BOX_H), (0, 0, 0, 0))
        bg = Image.new("RGBA", (W, BOX_H), (12, 8, 20, int(200 * max(0, fade)))); cv.alpha_composite(bg)
        d = ImageDraw.Draw(cv)
        title = f"BIG HITS OF {set_name.upper()}"
        sz = 70
        while GB.font(GB.DISPLAY, sz).getlength(title) > 1000: sz -= 4
        d.text((540, 70), title, font=GB.font(GB.DISPLAY, sz), fill=GB.GOLD, anchor="mm", stroke_width=7, stroke_fill=INK)
        for r, i in enumerate(order):
            t0 = 0.3 + r * step
            if t < t0:
                continue
            u = min(1, (t - t0) / 0.3)
            s = 0.6 + 0.5 * u - 0.1 * max(0, u - 0.7) / 0.3 if u < 1 else 1.0   # pop with a little overshoot
            x, y, sp, info = sprites[i]
            im = sp.resize((max(1, int(sp.width * s)), max(1, int(sp.height * s))), Image.BICUBIC)
            cv.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))
            py = y + sp.height / 2 * s + 6
            d.text((x, py), f"${info['price']:,.2f}", font=f_p, fill=GREEN, anchor="mt", stroke_width=5, stroke_fill=INK)
            d.text((x, py + 62), info["name"], font=f_n, fill=(255, 255, 255), anchor="mt", stroke_width=3, stroke_fill=INK)
        if fade < 1:
            cv.putalpha(cv.split()[3].point(lambda q: int(q * max(0, fade))))
        proc.stdin.write(cv.tobytes())
    proc.stdin.close(); proc.wait()
    return out


def find(p):
    words = json.load(open(os.path.join(p["work"], "analysis", "cam_words.json")))
    ws = words if isinstance(words, list) and words and isinstance(words[0], dict) else []
    if not ws:
        ws = [dict(a=w[0], b=w[1], w=w[2]) for w in words] if words and isinstance(words[0], (list, tuple)) else []
    txt = " ".join(x["w"] for x in ws)
    hits = []
    for i in range(len(ws)):
        win = " ".join(x["w"] for x in ws[i:i + 6]).lower()
        if re.search(PHRASES, win) and (not hits or ws[i]["a"] - hits[-1][0] > 8):
            hits.append((ws[i]["a"], " ".join(x["w"] for x in ws[max(0, i - 4):i + 12])))
    for t, ctx in hits:
        print(f"{t:7.1f}  {ctx}")


if __name__ == "__main__":
    p = C.load_project(sys.argv[1])
    if "--find" in sys.argv:
        find(p)
    elif "--render" in sys.argv:
        i = sys.argv.index("--render")
        print(render(sys.argv[i + 1], float(sys.argv[i + 2]), sys.argv[i + 3]))
