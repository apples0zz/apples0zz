"""Daily Rip (Gholdengo Haters channel), season 1 episode 15: Coin flip picks.
What happens (Daily Rip footage sheet): Coin flip decides each set. Dry. Ends abruptly when Aiden's dad calls, so it needs a proper outro.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 15: Coin flip picks",
    "format": "rip",
    "episode": 15,
    "challenge": "COIN FLIP PICKS",
    "battle": True,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1760NcPmv56LrkQYMIRhnc5UFoYHzQM5n", "file": "IMG_4937.MOV"},   # faces + audio
    },
    "pov": {"drive": "1H6y9prBuHO1QGLARp97ROcWBN2eHwRcc", "file": "MMNT_20261220_160243569.MOV"},  # card camera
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
