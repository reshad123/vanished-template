# Vanished Main Street – look & sound spec (for matching the style in another tool, e.g. YAAS)

Canvas **1920x1080, 30 fps**, H.264 crf 19 (intermediate clips), final AAC 192k. All numbers below are read from the code in `scripts/`.

## Colours
| Use | Value |
|---|---|
| Card ink / panel / hairline | `#0B0C0E` / `#141619` / `#2E3238` |
| Card text / secondary / accent red | `#ECEAE4` / `#8B9097` / `#FF4A2E` |
| Overlay palette (gfx.py) | CHAR (24,22,19), CREAM (240,232,214), TAN (201,180,138), RUST (206,82,52), DARK (14,12,10) |
| Photo "paper" border (intro/transitions) | (232,226,212) |

## Fonts (files in `fonts/`)
Anton (slam titles), Bebas Neue (sub-lines, SUBSCRIBE button), IBM Plex Mono Regular/Medium/SemiBold (stamps, labels, credit line),
IBM Plex Sans Condensed **Bold** (headlines, credit name, intro title), Source Serif 4 italic (card captions), Poppins Bold (Shorts captions),
FreeSerif Italic/Bold (system font `fonts-freefont-ttf`, used in some gfx overlays).

## Photos (photo.py + build_mt.py `shot_frame`)
* Still canvas 2880x1620. Layout `full` = photo fills frame; `card` = photo as a slightly rotated print with border + shadow over a blurred/darkened copy of itself.
* Grade: `toned()`, `edge_burn(0.45)`, vignette; (`is_bw()` detects black-and-white photos and `toned()` warms them.) Film grain: gaussian sigma 5.5 added to every frame (6 noise tiles cycled).
* Ken Burns: zoom amount **0.055 (card) / 0.11 (full)**, smoothstep ease `3p²-2p³`, modes `in out l r up down`, plus a tiny sine drift (±~10 px).
* Dust/scratches loop (`filmfx.py`, reconstructed) screen-blended at **opacity 0.55**. Each photo section fades in/out from black 0.5 s.

## Transitions (trans.py) – 0.8 s each, `fade` 0.5 s, `cut` 0
`card` (paper print slides in at a tilt), `push` (side push + motion blur), `zoom` (zoom-through with white flash), `wipe` (diagonal paper-edge wipe, -18°),
`strips` (8 vertical strips rise), `flip`. Chain used in builds: card → push → zoom → wipe → strips (round-robin per section). Same photo twice in a row = `fade`.

## SOURCE credit box (build_mt.py `credit_sprite`)
Bottom-left at x=70, y=824. Red tab "SOURCE" (230,40,40) with IBM Plex Mono SemiBold 22 px white; below it a dark box RGBA (11,12,14,228):
name in IBM Plex Sans Condensed Bold 40 px (30 px if >760 px wide), line 2 "PHOTO · source · licence" in IBM Plex Mono Regular 24 px grey (170,175,182).
Appears 0.25 s after the shot has fully transitioned in (fade-in 0.25 s), stays ~3.7 s, fade-out 0.3 s. Only on the **first use** of a credited image. See `docs/credit_box_preview.jpg`.

## Chapter cards (cards/index.html, 4.5 s each)
Four styles chosen per town: `vi` (visual-investigation: data rows + ring on photo + timeline), `alt` (catalogue card with loupe), `col` (collage with handwritten notes),
`news` (newspaper front page with ticker). Rendered through Playwright (`render_cards.py`); each card is followed by the town's photo section (LEAD = 4.5 s).

## Photo-stack intro (intro/, 9 s)
28 photos (4–5 per town, interleaved) turned greyscale + warm tint, white print border, random tilt ±8°, drop onto a dark vignette background with a drop shadow.
Drop interval starts 0.30 s and shrinks ×0.9 per photo to a floor of 0.085 s; each lands with scale 1.22→1.0 in 0.14 s; slow camera push 5 %.
After the last photo: white flash (0.12 s), pile dims 80 %, title "6 GHOST TOWNS / OF MONTANA" (IBM Plex Sans Condensed Bold, big number 420 px, lines 120 px),
red underline (255,74,46) wipes in, tagline "THE AMERICA THAT DISAPPEARED" (Plex Mono 34 px grey). Fade to black over last 0.6 s. Sound = soft thud per photo, sub boom at the title, very quiet drone.

## Subscribe animation (subanim.py, reconstructed)
Red pill "SUBSCRIBE" slides in at bottom-left (x≈60, y=H-340) at about 0.4 s, cursor clicks at 1.6 s, pill turns grey "SUBSCRIBED", bell rings, slides out. Placed with cue `'sub'` (offset 0.4 s, 4.5 s long) several times per long video; positions were chosen per video in `cues.py`.

## Voice (tts.py)
Kokoro ONNX (`kokoro-v1.0.onnx` + `voices-v1.0.bin`), voice **am_michael**, `lang='en-us'`, speed **0.90 for the hook (section 0), 0.93 for everything else**.
One wav per sentence, `fix()` rewrites place names phonetically before synthesis. build_mt.py trims silence (threshold 0.012, 30 ms head / 60 ms tail), and places sentences on a timeline with the pause values from `narr.py`.

## Audio mix (audio_mt.py + mix_mt.py)
* `audio_mt.py`: synthesized SFX (hits, sub booms, whooshes, paper, ticks, typing, counters, risers) placed from the cue sheet + transition list; synthesized music (slow minor chord pads, detuned pairs, plus a drone cluster and heartbeat pulse whose level follows a per-section "tension curve").
* `mix_mt.py`: voice = aresample 48k, highpass 70 Hz, compressor (thr 0.1, ratio 3, att 5, rel 90, makeup 2.5), EQ +2 dB @3.2 kHz, mono→stereo. Music × 0.39 **sidechain-ducked by the voice** (thr 0.02, ratio 9, attack 20, release 450). SFX × 0.85. `amix` (no normalise) → `loudnorm I=-16 TP=-1.5 LRA=11`.
* Section order: sec0 (hook) → intro → sec1..secN → outro/end section.

## Subtitles / chapters
* SRT is generated by `mix_mt.py` from the sentence timeline: chunks of ≥70 chars at punctuation (hard cap 84), wrapped at 42 chars, duration proportional to chunk length within the sentence's speech time.
* YouTube chapters are written by hand into the description (`CHAPTERS` block of `videos/<slug>/meta.json` in the uploader repo): one line per section, timestamp = section start (+ intro length for sections after the hook); `timeline.json` from build_mt.py has the numbers. (The exact wording of the chapter lines was written by hand, not generated.)

## Shorts (paused since Dec 16)
9:16 cut from the long video: blurred copy fills 1080x1920, sharp 1080x608 copy centred, drawtext heading, Poppins Bold .ass captions, "Full story on the channel" outro, subscribe overlay at (30,1500) at t=6 s and t=28 s.
**The make2.py/make3.py source was not recoverable from the chat log in full** – only this description.
