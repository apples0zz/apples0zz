"""Daily Rip (Gholdengo Haters channel), season 1 episode 17: Premium collection: vintage packs.
What happens (Daily Rip footage sheet): Opens a premium collection for a guaranteed Pokedex promo, then Brilliant Stars, Chilling Reign and Cosmic Eclipse. Mimikyu VMAX. 5,000-sub milestone CTA.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 17: Premium collection: vintage packs",
    "format": "rip",
    "episode": 17,
    "challenge": "PREMIUM COLLECTION: VINTAGE PACKS",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1GuIlijsa2-F383y3rdAT-Zgj8gVotW4y", "file": "IMG_4939.MOV"},   # faces + audio
    },
    "pov": {"drive": "1Cz87taclGvYRZgUYMGmpe087pDB05A87", "file": "MMNT_20261220_162117716.MOV"},  # card camera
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
