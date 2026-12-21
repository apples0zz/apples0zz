"""Daily Rip (Gholdengo Haters channel), season 1 episode 28: Last Delta Rain: final Rayquaza chance.
What happens (Daily Rip footage sheet): Sophie opens the last 7 Delta Rain hits-only for Aiden. Masquerain IR and a full art, no Rayquaza.

PLAN STATUS: footage ids filled in; the edit plan (timeline trim, full-screen card moments, hits, short) still needs
doing from the transcript and contact sheets. See editor/DAILY_RIP.md. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 28: Last Delta Rain: final Rayquaza chance",
    "format": "rip",
    "episode": 28,
    "challenge": "LAST DELTA RAIN: FINAL RAYQUAZA CHANCE",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter (head-to-head episodes only)
    "solo": None,             # "Aiden" for takeover episodes: one teal bubble and an AIDEN SOLO pill
    "sources": {
        "cam": {"drive": "1CgCFL6XoivxJz8naQsRTPLn36skypxOv", "file": "IMG_4950.MOV"},   # faces + audio
    },
    "pov": {"drive": "1NUjcH-2UdBduZ7TwMTjN4Nb6u_tOFTa4", "file": "MMNT_20261220_175156063.MOV"},  # card camera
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
