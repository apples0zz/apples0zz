"""Daily Rip (Gholdengo Haters channel), season 1 episode 6: Aiden takeover: Delta Rain ETB.
What happens (Daily Rip footage sheet): Aiden opens a hits-only ETB solo. His first hits: Raichu full art and two IRs including Masquerain. Off-camera chat at the start to cut.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 6: Aiden takeover: Delta Rain ETB",
    "format": "rip",
    "episode": 6,
    "challenge": "AIDEN TAKEOVER: DELTA RAIN ETB",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": 'Aiden',             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1XBbGI3K8qaK-_TDeASyCPqvLgMjHXOGI", "file": "IMG_4923.MOV"},   # faces + audio
    },
    "pov": {"drive": "1JOH_XXCY0g_Ohrx0y8HIYud6aHfEUbD8", "file": "MMNT_20261219_200415599.MOV"},  # card camera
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
