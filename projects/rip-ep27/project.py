"""Daily Rip (Gholdengo Haters channel), season 1 episode 27: Farewell to Black Bolt and White Flare.
What happens (Daily Rip footage sheet): Last packs of both, plus Destined Rivals and Pitch Black. Dry. Poll for which sets to restock.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 27: Farewell to Black Bolt and White Flare",
    "format": "rip",
    "episode": 27,
    "challenge": "FAREWELL TO BLACK BOLT AND WHITE FLARE",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1nL6l2lEg_Oc0WLy12Y4FwiEdpbFEgcw1", "file": "IMG_4949.MOV"},   # faces + audio
    },
    "pov": {"drive": "1vuICGEMFahYrzlll4tglmncqt-OpT5Ri", "file": "MMNT_20261220_174411843.MOV"},  # card camera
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
