"""Daily Rip (Gholdengo Haters channel), season 1 episode 8: Wheel: road to completion.
What happens (Daily Rip footage sheet): Aiden wants the Salamence SIR; Sophie wants Clefairy and Erika's Tangela. Mega Dragonite ex and a Brock's Scouting full art. Three wheel rerolls to trim.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 8: Wheel: road to completion",
    "format": "rip",
    "episode": 8,
    "challenge": "WHEEL: ROAD TO COMPLETION",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1EPRNEFUBcgPLVKzPgZf_-MPxvMAVyHHl", "file": "IMG_4925.MOV"},   # faces + audio
    },
    "pov": {"drive": "1__vsqPBSKA-v5WRZa3wdW-RxulUAJpEq", "file": "MMNT_20261219_201707747.MOV"},  # card camera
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
