"""Daily Rip (Gholdengo Haters channel), season 1 episode 13: Hunting the RGB Mew.
What happens (Daily Rip footage sheet): Aiden's intro. 30th Celebration runs dry, no Pokedex adds. Aiden teases a surprise he's saving for later.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 13: Hunting the RGB Mew",
    "format": "rip",
    "episode": 13,
    "challenge": "HUNTING THE RGB MEW",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1rfQ6oSrLP5IOxPKwe3Kjej7fSwVAFA53", "file": "IMG_4935.MOV"},   # faces + audio
    },
    "pov": {"drive": "1luaMPcT0GUdf6WDxi0v__zxEw84vG9Cs", "file": "MMNT_20261220_154720968.MOV"},  # card camera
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
