"""Daily Rip (Gholdengo Haters channel), season 1 episode 20: Pack battle, winner gets a bonus pack.
What happens (Daily Rip footage sheet): Delta Rain, Chaos Rising, Destined Rivals and 30th. Sophie pulls the Greninja SIR, wins, and gets an IR from the bonus Ascended Heroes pack.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 20: Pack battle, winner gets a bonus pack",
    "format": "rip",
    "episode": 20,
    "challenge": "PACK BATTLE, WINNER GETS A BONUS PACK",
    "battle": True,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1wv0QJLNX8ar9ozbFE7lp4TNjPPY-E4xu", "file": "IMG_4942.MOV"},   # faces + audio
    },
    "pov": {"drive": "1_IJ1GjDMPS1Cw3MXdCtMS4NdIsE1QXdM", "file": "MMNT_20261220_165534722.MOV"},  # card camera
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
