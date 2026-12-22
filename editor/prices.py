"""Card info + prices for the on-screen running total and the card scanner (all free, no keys).

Source: TCGdex (api.tcgdex.net): card name, rarity and official image, plus TCGplayer market prices in USD that update
daily. Optional: PriceCharting, used only if PRICECHARTING_TOKEN is set (needs a paid subscription).

A card in a project's "cards" list is (cam_time, "Sophie"|"Aiden", set_id, number[, variant[, price]]):
    (432.1, "Sophie", "me06", "112")                 # TCGdex set id + card number
    (485.0, "Sophie", "me06", "131", "holofoil")     # pick the price variant: normal | reverse-holofoil | holofoil
    (525.4, "Sophie", "30th", "045", None, 3.50)     # a price typed in by hand wins
Set ids: python3 editor/prices.py --sets

Results are cached in projects/<project>/prices.json (with the date), so a render always shows the same numbers and the
video can say "prices as of <date>". Delete an entry to look it up again.

    python3 editor/prices.py <project>     # look up every card in the project and print the totals
"""
import datetime, json, os, sys, time, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

UA = {"User-Agent": "daily-rip-editor/1.0"}
API = "https://api.tcgdex.net/v2/en"


def _get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r:
                return json.load(r)
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def card_id(set_id, number):
    n = str(number)
    return f"{set_id}-{n.zfill(3) if n.isdigit() else n}"


def tcgdex(set_id, number, variant=None):
    d = _get(f"{API}/cards/{urllib.parse.quote(card_id(set_id, number))}")
    tp = (d.get("pricing") or {}).get("tcgplayer") or {}
    for v in d.get("variants_detailed") or []:            # newer entries carry prices per variant
        tp = tp or ((v.get("pricing") or {}).get("tcgplayer") or {})
    order = [variant] if variant else []
    order += ["holofoil", "normal", "reverse-holofoil", "1st-edition-holofoil", "unlimited-holofoil"]
    price, used = None, None
    for k in order:
        e = tp.get(k) if k else None
        if isinstance(e, dict) and (e.get("marketPrice") or e.get("midPrice")):
            price, used = e.get("marketPrice") or e.get("midPrice"), k
            break
    return dict(name=d["name"], rarity=d.get("rarity", ""), set=d["set"]["name"], number=d.get("localId", str(number)),
                image=(d.get("image") + "/high.png") if d.get("image") else "", price=round(price or 0.0, 2),
                variant=used or "", source="TCGplayer market (via TCGdex)" if price is not None else "no price yet")


def pricecharting(name, set_name, number):
    tok = os.environ.get("PRICECHARTING_TOKEN")
    if not tok:
        return None
    q = f"{name} {set_name} #{number}"
    res = _get("https://www.pricecharting.com/api/products?" + urllib.parse.urlencode({"t": tok, "q": q}))
    prods = res.get("products", [])
    if not prods:
        return None
    d = _get("https://www.pricecharting.com/api/product?" + urllib.parse.urlencode({"t": tok, "id": prods[0]["id"]}))
    return (d.get("loose-price") or 0) / 100


def key(card):
    return card_id(card[2], card[3]) + (f"/{card[4]}" if len(card) > 4 and card[4] else "")


def resolve(p):
    """{key: info} for every card in p["cards"] (looks up anything not cached yet)."""
    path = os.path.join(p["dir"], "prices.json")
    cache = json.load(open(path)) if os.path.exists(path) else {}
    changed = False
    for card in p.get("cards", []):
        k = key(card)
        manual = card[5] if len(card) > 5 else None
        if k in cache and (manual is None or cache[k]["price"] == manual):
            continue
        try:
            info = tcgdex(card[2], card[3], card[4] if len(card) > 4 else None)
        except Exception as e:
            print(f"  lookup failed for {k}: {e}")
            continue
        pc = None
        try:
            pc = pricecharting(info["name"], info["set"], info["number"])
        except Exception as e:
            print(f"  PriceCharting failed for {k}: {e}")
        if pc:
            info.update(price=round(pc, 2), source="PriceCharting (ungraded)")
        if manual is not None:
            info.update(price=float(manual), source="typed in")
        info["date"] = str(datetime.date.today())
        cache[k] = info; changed = True
        print(f"  {k}: {info['name']} ({info['rarity']}) ${info['price']:.2f}  [{info['source']}]")
    if changed:
        json.dump(cache, open(path, "w"), indent=1, sort_keys=True)
    return cache


def totals(p, cache=None):
    cache = cache or resolve(p)
    tot = {}
    for card in p.get("cards", []):
        tot[card[1]] = round(tot.get(card[1], 0) + cache.get(key(card), {}).get("price", 0), 2)
    return tot


if __name__ == "__main__":
    if sys.argv[1] == "--sets":
        for s in _get(f"{API}/sets")[-40:]:
            print(f"{s['id']:10s} {s['name']}")
    else:
        p = C.load_project(sys.argv[1])
        print("totals:", totals(p))
