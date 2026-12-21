"""Daily Rip (Gholdengo Haters channel), season 1 episode 1: unboxing all the sealed product.
Vertical 1080x1920 two-camera format, built with editor/build_rip.py. All times are CAM (Aiden's phone) times."""
PROJECT = {
    "title": "Daily Rip ep 1: unboxing all the sealed product",
    "format": "rip",
    "episode": 1,
    "challenge": "UNBOXING ALL THE SEALED PRODUCT",
    "battle": False,            # True shows the SOPHIE vs AIDEN hit counter
    "sources": {
        "cam": {"drive": "1tEPHOAu8KOW6s25U-7_jlg80YzVzc6PZ", "file": "IMG_4914.MOV"},   # faces + audio
    },
    "pov": {"drive": "1QTNMxd5ERT3jLAuQl1ETI9boNFe6Wxxz", "file": "MMNT_20261219_185742445.MOV"},  # card camera
    "timeline": [("cam", 13.2, 838.0)],
    "pause_min": 0.45, "pause_pad": 0.1,
    "protect": {},
    "speakers": {"solo": {}},
    "full": [(166, 173), (424, 430), (446, 456), (498, 507), (546, 553), (752, 760), (808, 826)],  # card camera full screen
    "hits": [],                 # (t, "Sophie"|"Aiden", "CARD NAME") battle episodes: adds a point
    "bleeps": [],
    "short": [("cam", 13.2, 37.5), ("cam", 41.0, 73.0), ("cam", 163.5, 172.5), ("cam", 416.0, 456.5),
              ("cam", 576.0, 612.0), ("cam", 660.0, 700.5), ("cam", 752.0, 760.5), ("cam", 825.0, 838.0)],
    "short_full": [],
    "vocab": "Delta Rain, 30th Celebration, Black Bolt, White Flare, elite trainer box, tin, dispenser, Gholdengo",
}
