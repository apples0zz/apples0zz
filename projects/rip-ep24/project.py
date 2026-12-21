"""Daily Rip (Gholdengo Haters channel), season 1 episode 24: Aiden takeover 2: Delta Rain.
What happens (Daily Rip footage sheet): Hits-only. Eevee IR and a full-art trainer, but no Rayquaza. Long off-camera planning chat to cut.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 24: Aiden takeover 2: Delta Rain",
    "format": "rip",
    "episode": 24,
    "challenge": "AIDEN TAKEOVER 2: DELTA RAIN",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": 'Aiden',             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1YY4g9j2jZRGECWbkKtjB6N9ujVvPTLNB", "file": "IMG_4946.MOV"},   # faces + audio
    },
    "pov": {"drive": "1AXpBGFzqMS2C8MovgfIrnSf8P_ismcPT", "file": "MMNT_20261220_172415508.MOV"},  # card camera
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
