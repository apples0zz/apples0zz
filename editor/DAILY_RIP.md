# Daily Rip episodes (Gholdengo Haters channel)

Vertical 1080x1920 episodes from two cameras, built with `editor/build_rip.py`. The footage list is Sophie's
"Daily Rip footage audit" sheet; every episode has `projects/rip-epNN/project.py` with its Drive ids filled in.

- **cam** = Aiden's phone, facing us (faces for the bubbles, and the lav audio: the ONLY audio used).
- **pov** = the MMNT card camera. Synced automatically from the audio (pov time = cam time + offset).
- Each episode gets a **full vertical episode** (jump cuts, all of it) and a **short under 3 minutes**.
- The **SOPHIE vs AIDEN hit score** only shows on head-to-head episodes (`"battle": True`). Other episodes show
  "EPISODE N" + the challenge name under the card camera. Takeover episodes set `"solo": "Aiden"`.

## Planning an episode (all times are cam times, from the transcript)

1. `python editor/prep.py rip-epNN` (add `--gpu` on the PC). Read `work/rip-epNN/analysis/cam_transcript.txt`
   and look at `cam_sheet.jpg`.
2. `"timeline": [("cam", start, end)]`: start just after the clap/setup ("all right guys..."), end after the sign-off.
   Cut things the sheet says to cut (wheel rerolls, off-camera chat, glitches) by splitting into several pieces.
3. `"full"`: windows where the card camera goes full screen, roughly 4-10 s each: every hit being revealed
   and held up, and close-ups of products. Check card-camera frames at (cam time + offset) with ffmpeg first;
   the offset is printed by the builder and cached in `work/rip-epNN/analysis/pov_offset.json`.
4. Battle episodes: `"hits": [(t, "Sophie"|"Aiden", "CARD")]` at the moment each hit is revealed (IR, SIR, full art,
   ex, Master Ball... whatever they react to as a hit).
5. `"short"`: pieces that add up to under 3:00 after jump cuts: the hook/challenge, the hits, the result/winner.
6. `python editor/build_rip.py rip-epNN --test 40` and look at frames, then the full episode, then `--short`.

Episode 1 (`projects/rip-ep01/project.py`) is the finished example.
