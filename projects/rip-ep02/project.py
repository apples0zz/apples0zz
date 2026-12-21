"""Daily Rip (Gholdengo Haters channel), season 1 episode 2: Loading the dispenser.
What happens (Daily Rip footage sheet): Counts 71 Delta Rain packs (one missing from a box). Ends on a one-pack Delta Rain snipe and a trailer-style outro. Cut the mid-take note about pauses.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 2: Loading the dispenser",
    "format": "rip",
    "episode": 2,
    "challenge": "LOADING THE DISPENSER",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "142e7vIDzFZA7vUUSmd1g6jOzHh8oA19b", "file": "IMG_4915.MOV"},   # faces + audio
    },
    "pov": {"drive": "11v7eXfAClByJzRgAdQD4VDrF-wqvqJ9p", "file": "MMNT_20261219_191304965.MOV"},  # card camera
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
