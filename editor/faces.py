"""Face tracking for the Daily Rip face bubbles: finds Sophie (left) and Aiden (right) in the cam clip.

track(path, solo=None) -> {"Sophie": (times, cx, cy, size), "Aiden": (...)} in 0..1 frame units, smoothed.
Cached next to the analysis files.
"""
import json, os, subprocess
import numpy as np

W, H, STEP = 960, 540, 0.5


def _frames(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={1/STEP},scale={W}:{H},format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    i = 0
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H:
            break
        yield i * STEP, np.frombuffer(b, np.uint8).reshape(H, W)
        i += 1


def _smooth(t, v, win=4.0):
    out = np.empty_like(v)
    for i, x in enumerate(t):
        m = np.abs(t - x) <= win / 2
        out[i] = np.median(v[m])
    k = max(1, int(win / STEP / 2))
    return np.convolve(np.pad(out, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="valid")


def track(path, cache, solo=None):
    if os.path.exists(cache):
        d = json.load(open(cache))
        return {k: tuple(np.array(x) for x in v) for k, v in d.items()}
    rawp = cache.replace(".json", "_raw.json")
    import cv2
    det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    raw = {"Sophie": [], "Aiden": []}
    for t, g in ([] if os.path.exists(rawp) else _frames(path)):
        fs = det.detectMultiScale(g, 1.1, 6, minSize=(70, 70))
        fs = sorted([f for f in fs], key=lambda f: -f[2])[:2]
        fs = sorted(fs, key=lambda f: f[0])
        for f in fs:
            x, y, w, h = f
            c = ((x + w / 2) / W, (y + h / 2) / H, h / H)
            if solo:
                raw[solo].append((t, *c))
            elif len(fs) == 2:
                raw["Sophie" if f is fs[0] else "Aiden"].append((t, *c))
            else:  # one face found: left half is Sophie
                raw["Sophie" if c[0] < 0.5 else "Aiden"].append((t, *c))
    if os.path.exists(rawp):
        raw = json.load(open(rawp))
    else:
        json.dump(raw, open(rawp, "w"))
    out = {}
    for k, v in raw.items():
        if not v:
            continue
        a = np.array(v)
        med = np.median(a[:, 1:], axis=0)   # drop stray detections (a shirt logo, a poster) far from the usual spot
        a = a[(np.abs(a[:, 1] - med[0]) < 0.14) & (np.abs(a[:, 2] - med[1]) < 0.16) & (np.abs(a[:, 3] - med[2]) < 0.12)]
        t = np.arange(0, a[-1, 0] + STEP, STEP)
        cols = [np.interp(t, a[:, 0], a[:, i]) for i in (1, 2, 3)]
        out[k] = (t, *[_smooth(t, c) for c in cols])
    json.dump({k: [x.tolist() for x in v] for k, v in out.items()}, open(cache, "w"))
    return out
