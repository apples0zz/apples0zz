"""Daily Rip (Gholdengo Haters channel), season 1 episode 10: No food until we pull an SIR.
What happens (Daily Rip footage sheet): 8x 30th Celebration. Mewtwo SIR pulled, so it's pizza time. Crispy vs deep dish CTA and a giveaway offer for a card they keep pulling.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 10: No food until we pull an SIR",
    "format": "rip",
    "episode": 10,
    "challenge": "NO FOOD UNTIL WE PULL AN SIR",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1eEKZi6vIiHl4iees6gG23MbLjAXxrrsX", "file": "IMG_4927.MOV"},   # faces + audio
    },
    "pov": {"drive": "1yL1Pt89VivwjbVKrBigtwIbfXcsqX4xP", "file": "MMNT_20261219_203213887.MOV"},  # card camera
    "timeline": [],             # [("cam", start, end)] -- trim the clap/setup at the start and any dead end
    "pause_min": 0.45, "pause_pad": 0.1,
    "protect": {},              # {"cam": [(from, to)]} no jump cuts inside reveals
    "speakers": {"solo": {}},
    "full": [],                 # (from, to) card camera full screen: every hit reveal, close-ups of products
    "hits": [],                 # (t, "Sophie"|"Aiden", "CARD NAME") battle episodes: +1 at the reveal
    "bleeps": [],
    "vocab": "Delta Rain, 30th Celebration, Black Bolt, White Flare, Destined Rivals, Pitch Black, Chaos Rising, Ascended Heroes, Pokedex, illustration rare, special illustration rare, full art, Gholdengo",
    "short": [],                # [("cam", from, to), ...] under 3 minutes after jump cuts: hook, the hits, the result
}
