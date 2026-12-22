# Gholdengo Haters: 8 test styles for one Short

**Goal:** render the SAME Short (episode 5, "High roller picks") in 8 styles so Sophie and Aiden can compare them and choose.
Still previews of all 8 styles: run `python3 editor/style_previews.py cam.jpg pov.jpg out.jpg` (cam.jpg is a frame from
Aiden's phone, pov.jpg is the card camera at the same moment). The preview sheet is the visual reference for each style.

**How to build it:** add `--style N` (1–8) to `editor/build_rip.py`. Keep one `STYLES` dict of settings, so every style
reuses the same cut. The jump-cut pass (`cut()`) is cached, so after the first style only the composite re-renders.
Output name: `work/rip-ep05/out/rip-ep05_short_style{N}_master.mp4`, plus the usual 1080p and 720p copies.
Render on the GPU: `$env:RIP_GPU="1"; py -3.12 editor\build_rip.py rip-ep05 --short --style N`.

The current branded layout (what `build_rip.py` does today) is the base for styles 5, 6 and 7. That layout is the
purple-to-green background, big table band, big face cams with solid pink/purple rings, captions under the table and no logo.

## The Short (episode 5): plan it first

Card camera offset: **pov = cam + 2.293 s** (cached in `work/rip-ep05/analysis/pov_offset.json`). Everything below is in
CAM (Aiden's phone) seconds. This is a proposal taken from the transcript, so **check frames before using it** (card camera
at cam + 2.293), tighten the edges, and put the result in `projects/rip-ep05/project.py` as `"short"`, `"hits"` and `"full"`:

| # | cam from–to | what |
|---|---|---|
| 1 | 320.2–327.6 | hook: Aiden "three episodes in a row that I get absolutely nothing" |
| 2 | 16.2–36.1 | the rules: two dice, the high roll picks and opens |
| 3 | 45.2–56.0 | the roll: "I got a hundred" |
| 4 | 282.0–296.8 | Aiden: "the streak continues… getting absolutely fried" |
| 5 | 418.8–437.0 | Sophie: **Bellsprout IR** (hit) |
| 6 | 478.3–498.7 | Sophie: **Fennel full art** (hit); "she's gotten two hits, I've got nothing" |
| 7 | 516.0–533.3 | Sophie: **Detective Pikachu** (hit) |
| 8 | 533.3–546.9 | outro: "another loss for Aiden, another win for his girlfriend" |

Hits (battle score): three Sophie hits at about cam 432, 485 and 525. Find the exact reveal frame for each.
Make every reveal a `full` window (card camera full screen) and a `protect` window (no jump cuts inside it).
Target length after jump cuts: about 60–90 s.

## The 8 styles

Rules for every style:
- Sophie = pink (255,92,196), Aiden = purple (150,110,255).
- There are subtitles for all speech, and swears get bleeped.
- No logo.
- Music and SFX must be ones we have the rights to. Synthesize SFX in `editor/sfxlib.py`, and take music only from
  Mixkit via `editor/music.py`. **No downloaded meme clips, meme sounds or copyrighted audio.** The "memes" are made
  from our own footage (see style 7).

### 1. YouTube slop (colorful, punchy, optimized)
- Background: hot pink → orange gradient. Thick yellow (255,235,0) lines frame the table. The table is zoomed 1.15x.
- Face cams: circles with yellow outer rings. A red tilted "VS" sticker sits between them.
- Captions: **Anton**, 110–120 px, UPPERCASE, white with a black stroke (12). Key words (card names, "NO WAY", numbers)
  are yellow. Show 1–3 words at a time in the middle of the table, and pop each one in (scale 0.7 → 1.1 → 1.0 over 5 frames).
- Extras: a red circle and arrow pointing at each hit, a yellow "+1 HIT" sticker, and a progress bar along the bottom.
  Use a punch-in zoom about every 2 s.
- Sound: loud and bright, with a pop on every caption.

### 2. Minimal (down to earth, just us, accessible)
- Background: warm off-white (246,241,234). The table has rounded corners (36 px) and a 40 px margin.
- Face cams: small rounded squares at the top, with the names in small Montserrat Bold (dark grey) underneath.
- Captions: **Montserrat Bold**, 52 px, **sentence case**, white on a dark rounded box (30,26,32) under the table.
  Show full sentences, 2 lines at most, high contrast, no pop animation (a short fade only).
- One quiet info line under the captions: "Episode 5 · High roller picks".
- Soft lofi music, quiet, ducked under our voices. No SFX apart from the bleeps.
- Cuts: normal jump cuts only. No zooms.

### 3. Modern and edgy
- Background: near-black (10,10,12) with film grain. Thin white rules above and below the table. The table has extra contrast.
- Face cams: square, hard-edged, with a 4 px outline: acid green (190,255,40) for Sophie, white for Aiden.
  The names go underneath in Anton.
- Captions: **Anton**, 96 px, UPPERCASE, left-aligned at the bottom. The key word sits in an acid-green box with
  black text. The other words are white.
- A small "EP.05 / HIGH ROLLER" label in the top right of the table.
- Hard cuts, quick 1.1x snap zooms on reveals and a bass hit on each hit. Darker, beat-driven music.

### 4. Very basic
- The card camera fills the whole frame. No face cams, background, stickers, zooms or SFX.
- Captions: plain white Montserrat Bold, 54 px, sentence case, with a thin black outline, near the bottom.
- Our audio only, plus very quiet music.

### 5. Motion (lots of movement, face cuts, reactions, bursts)
- Base: the current branded layout.
- **Reaction cut-ins:** on every excited moment (pulls, "no way", "fried", laughs), a BIG face of whoever is reacting
  pops over the table: a circle about 520 px wide with that person's ring color, tilted ±6°. It springs in (overshoot)
  and stays 0.8–1.5 s.
- **Zooms:** smooth punch-ins about every 2.5 s (1.15x). Reveals ease into 1.35–1.6x.
- **Bursts:** yellow burst lines behind every reveal, speed lines at the edges and a quick white flash on hits.
- Captions: the current style (Luckiest Guy, speaker colors, popping in).
- SFX: light, just a whoosh on cut-ins.

### 6. Motion + lots of SFX
- Everything in style 5, plus a sound on almost every event:
  - a whoosh on each cut-in and zoom
  - a ding plus sparkle on each hit
  - a bass boom on the big reveals
  - a pop on each caption
  - a record scratch on "wait"
  - a cash register on prices and values
  - a drumroll into each reveal
- Show comic-style SFX words on screen at the same moments (*WHOOSH*, *DING!*, *BOOM*): Luckiest Guy on colored tilted stickers.

### 7. Motion + memes
- Everything in style 5, plus meme moments **made from our own footage**:
  - A "deep-fried" freeze frame of Aiden's face (saturation 2.6, contrast 1.7, heavy sharpen) on a white
    polaroid card, with Anton top or bottom text such as "GETTING FRIED" or "0 HITS". Use it every time Aiden says he's
    getting fried or has nothing.
  - A big red "L" stamp on Aiden's losses, and a "W" stamp on Sophie's hits.
  - A slow-mo zoom on a face plus a freeze frame with a short caption, used for the funniest reactions.
  - An instant replay of the best pull, shown twice ("AGAIN"), the second time at 0.5x speed.
- SFX: a bass boom on stamps, a quick zoom whoosh on freeze frames. All synthesized, nothing downloaded.

### 8. Minimal + motion + SFX + memes
- Style 2's look: off-white background, rounded table, rounded-square face cams, sentence-case Montserrat captions on a dark box.
- Style 5's motion, but gentler: reaction cut-ins as big rounded-square faces with a soft drop shadow, tilted ±4°,
  smooth 1.1–1.3x zooms and no burst lines.
- Style 6's SFX, but softer and quieter: a soft ding, a soft whoosh, and a lowercase "ding" tag on hits.
- Style 7's memes, kept low-key: a small deep-fried Aiden photo labelled in lowercase ("aiden, fried"), no big stamps.

## Card scanner + running $ totals (every style, every episode)

See `docs/scanner_preview.jpg`. Everything here is free, with no keys or subscriptions.

- **Prices and card info:** `editor/prices.py` (TCGdex: name, rarity, official image, and the TCGplayer market price in
  USD, updated daily). Put every card pulled in the project as `"cards": [(cam_time, "Sophie"|"Aiden", set_id, number), ...]`.
  Find set ids with `python3 editor/prices.py --sets` (for example me06 = Delta Reign, 30th = 30th Celebration).
  Running `python3 editor/prices.py <project>` caches every price in `projects/<project>/prices.json` with the date.
- **Totals start at $0.00** (never negative; pack cost is not subtracted). Each person's total sits in a small dark pill
  under their face ring, in green (120,255,140) Anton. It counts up over ~0.7 s every time a card is added, and a
  "+$X.XX" floats up from the pill.
- **Every card counts** (commons too). Bulk cards are just a quick "+$0.10" float with no scanner, so the total
  ticks along.
- **The scanner, for hits (rare and up, or $2+):** when the card is revealed, cyan (80,240,255) corner brackets lock
  onto the card, a laser line sweeps down it once with a soft glow, and "SCANNING..." shows. That takes 0.8 s, with a
  soft scan "beep" from sfxlib. Then a result panel slides in at the top of the table (never over the captions): the
  official card image from TCGdex, the NAME, the rarity · set and number, and the price, big, in green Anton, with "TCGplayer
  market price" in small text. It holds 1.8–2.5 s, then slides off, and the price adds to that person's total.
- **Finding which card is which:** the set is known from the pack being opened. Download that set's card images from
  TCGdex (`https://api.tcgdex.net/v2/en/sets/<set_id>` lists them; each image is `<image>/low.png`). Then match the
  card in the card-camera frame against them, using OpenCV ORB features on the card warped flat, or a perceptual hash.
  Take the top 3 matches, confirm by eye, and fix any misses.
- Put a small "Prices: TCGplayer market, <date>" note in the video description, not on screen.
