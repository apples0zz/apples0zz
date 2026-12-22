"""Behind-the-scenes card identifier (nothing here shows on screen): which card is on the table?

Matches a card-camera frame against the official card images of the sets being opened (free, from TCGdex), using
OpenCV ORB features. It finds card-shaped rectangles in the frame, flattens each one, and ranks the closest cards.

    python3 editor/identify.py <project> <cam_time> <set_id> [<set_id> ...]      # e.g. rip-ep05 432 me06 me03
    python3 editor/identify.py --image some.jpg <set_id> ...                    # any still

Prints the top 3 matches per card found, with a score (good feature matches; > ~25 is usually right, < ~12 is a guess),
and saves a debug image with the detected cards outlined. Always confirm the top pick by eye; fix misses by hand.
Reference images and features are cached in work/cardref/<set_id>/.
"""
import concurrent.futures as cf, json, os, subprocess, sys, urllib.request
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

API = "https://api.tcgdex.net/v2/en"
REF = os.path.join(C.REPO, "work", "cardref")
CW, CH = 300, 419                       # flattened card size (63 x 88 mm)
orb = cv2.ORB_create(nfeatures=700)


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "daily-rip-editor/1.0"}), timeout=60) as r:
        return r.read()


def load_set(set_id):
    """[(card_id, name, descriptors)] for every card in the set (downloads + caches on first use)."""
    d = os.path.join(REF, set_id); os.makedirs(d, exist_ok=True)
    meta = os.path.join(d, "cards.json")
    if not os.path.exists(meta):
        open(meta, "wb").write(_get(f"{API}/sets/{set_id}"))
    cards = [c for c in json.load(open(meta))["cards"] if c.get("image")]

    def fetch(c):
        p = os.path.join(d, c["id"] + ".png")
        if not os.path.exists(p):
            try:
                open(p, "wb").write(_get(c["image"] + "/low.png"))
            except Exception as e:
                print("  could not fetch", c["id"], e)
        return c, p
    with cf.ThreadPoolExecutor(8) as ex:
        pairs = list(ex.map(fetch, cards))
    feats = os.path.join(d, "orb2.npz")
    if os.path.exists(feats):
        z = np.load(feats, allow_pickle=True)
        return list(z["refs"])
    refs = []
    for c, p in pairs:
        im = cv2.imread(p, cv2.IMREAD_GRAYSCALE)
        if im is None:
            continue
        kp, des = orb.detectAndCompute(cv2.resize(im, (CW, CH)), None)
        if des is not None:
            refs.append((c["id"], c["name"], des, [k.pt for k in kp]))
    np.savez(feats, refs=np.array(refs, dtype=object))
    return refs


def find_cards(bgr):
    """flattened card images found in a frame (largest first); falls back to the middle of the frame."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    e = cv2.Canny(cv2.GaussianBlur(g, (5, 5), 0), 40, 120)
    e = cv2.dilate(e, np.ones((3, 3), np.uint8))
    cnts, _ = cv2.findContours(e, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    H, W = g.shape
    quads = []
    for c in cnts:
        a = cv2.contourArea(c)
        if a < 0.01 * W * H or a > 0.6 * W * H:
            continue
        ap = cv2.approxPolyDP(c, 0.03 * cv2.arcLength(c, True), True)
        if len(ap) != 4 or not cv2.isContourConvex(ap):
            continue
        pts = ap.reshape(4, 2).astype(np.float32)
        s, dd = pts.sum(1), np.diff(pts, axis=1).ravel()
        tl, br, tr, bl = pts[np.argmin(s)], pts[np.argmax(s)], pts[np.argmin(dd)], pts[np.argmax(dd)]
        w = (np.linalg.norm(tr - tl) + np.linalg.norm(br - bl)) / 2
        h = (np.linalg.norm(bl - tl) + np.linalg.norm(br - tr)) / 2
        r = min(w, h) / max(w, h)
        if not 0.6 < r < 0.82:                       # card aspect 0.716
            continue
        src = np.array([tl, tr, br, bl]) if h >= w else np.array([bl, tl, tr, br])
        M = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]))
        quads.append((a, src, cv2.warpPerspective(bgr, M, (CW, CH))))
    quads.sort(key=lambda q: -q[0])
    out, used = [], []
    for a, src, im in quads:                         # drop near-duplicate contours of the same card
        c = src.mean(0)
        if any(np.linalg.norm(c - u) < 40 for u in used):
            continue
        used.append(c); out.append((src, im))
    if not out:
        y0, x0 = int(H * 0.2), int(W * 0.35)
        out.append((None, cv2.resize(bgr[y0:H - y0, x0:W - x0], (CW, CH))))
    return out[:6]


def rank(card_bgr, refs, top=3):
    g = cv2.cvtColor(card_bgr, cv2.COLOR_BGR2GRAY)
    res = []
    for rot in (0, 2):                               # the card may be upside down
        im = np.rot90(g, rot).copy()
        _, des = orb.detectAndCompute(im, None)
        if des is None:
            continue
        bf = cv2.BFMatcher(cv2.NORM_HAMMING)
        for cid, name, rd, _kp in refs:
            m = bf.knnMatch(des, rd, k=2)
            good = sum(1 for p in m if len(p) == 2 and p[0].distance < 0.75 * p[1].distance)
            res.append((good, cid, name))
    best = {}
    for s, cid, name in res:
        if s > best.get(cid, (0,))[0]:
            best[cid] = (s, cid, name)
    return sorted(best.values(), reverse=True)[:top]


def rank_scene(bgr, refs, top=3):
    """whole-frame match (works for cards held in a hand, partly covered): ORB + RANSAC homography inliers."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    s = 1280 / g.shape[1]; g = cv2.resize(g, None, fx=s, fy=s)
    big = cv2.ORB_create(nfeatures=4000)
    kq, dq = big.detectAndCompute(g, None)
    if dq is None:
        return []
    bf = cv2.BFMatcher(cv2.NORM_HAMMING)
    res = []
    for cid, name, rd, kp in refs:
        m = bf.knnMatch(rd, dq, k=2)
        good = [p[0] for p in m if len(p) == 2 and p[0].distance < 0.75 * p[1].distance]
        if len(good) < 8:
            res.append((len(good) // 3, cid, name)); continue
        src = np.float32([kp[x.queryIdx] for x in good]).reshape(-1, 1, 2)
        dst = np.float32([kq[x.trainIdx].pt for x in good]).reshape(-1, 1, 2)
        H_, mask = cv2.findHomography(src, dst, cv2.RANSAC, 6.0)
        res.append((int(mask.sum()) if mask is not None else 0, cid, name))
    return sorted(res, reverse=True)[:top]


def identify(bgr, set_ids, debug=None):
    refs = [r for s in set_ids for r in load_set(s)]
    found = find_cards(bgr)
    results = [rank_scene(bgr, refs)]          # first line: whole-frame match (best for cards in a hand)
    dbg = bgr.copy()
    for i, (src, im) in enumerate(found):
        top = rank(im, refs)
        results.append(top)
        if src is not None:
            cv2.polylines(dbg, [src.astype(np.int32)], True, (0, 255, 255), 4)
            cv2.putText(dbg, f"{i + 1}: {top[0][2] if top else '?'}", tuple(src[0].astype(int)), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
    if debug:
        cv2.imwrite(debug, dbg)
    return results


def frame_at(p, cam_t):
    import build_rip as R
    pov = R.pov_path(p); off = R.sync(p)
    out = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{cam_t + off:.3f}", "-i", pov, "-frames:v", "1", "-f", "image2pipe",
                          "-vcodec", "png", "-"], capture_output=True, check=True).stdout
    return cv2.imdecode(np.frombuffer(out, np.uint8), cv2.IMREAD_COLOR)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "--image":
        bgr, sets, dbg = cv2.imread(a[1]), a[2:], a[1] + ".ids.jpg"
    else:
        p = C.load_project(a[0]); t = float(a[1]); sets = a[2:]
        bgr = frame_at(p, t); dbg = os.path.join(p["work"], "analysis", f"ids_{t:.1f}.jpg")
    for i, top in enumerate(identify(bgr, sets, dbg)):
        print(("whole frame: " if i == 0 else f"card {i}: ") + "  |  ".join(f"{n} [{c}] score {s}" for s, c, n in top))
    print("debug image:", dbg)
