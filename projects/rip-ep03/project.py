"""Daily Rip (Gholdengo Haters channel), season 1 episode 3: Lucky vs unlucky.
What happens (Daily Rip footage sheet): Each picks the other's luckiest and unluckiest set. Sophie wins on a Master Ball pull; Aiden gets nothing.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 3: Lucky vs unlucky",
    "format": "rip",
    "episode": 3,
    "challenge": "LUCKY VS UNLUCKY",
    "battle": True,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1O1bRzbSo8gDcyzE2ANkOLX9lsOGvQP6X", "file": "IMG_4919.MOV"},   # faces + audio
    },
    "pov": {"drive": "1boCgES0xU_EVHSOJadHonVeuu5QXL3G9", "file": "MMNT_20261219_193606232.MOV"},  # card camera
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
