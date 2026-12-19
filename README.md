# vanished-template

The build kit behind the **Vanished Main Street** YouTube videos ("The America that disappeared"): Python/numpy/PIL frames piped to ffmpeg,
Kokoro voice-over, synthesized music + SFX, sidechain mix, SRT. Everything is code – no editor.
The goal of this repo is to let another tool (YAAS / a studio) reproduce the **same look**; see `docs/STYLE.md` for every colour, font and number.

> **Honesty note – what is original and what is rebuilt.** The original working folders were lost when the build workspace was replaced, so the files were
> recovered from the chat log. Read this table before trusting a file.

| File | Status |
|---|---|
| `scripts/narr.py tts.py cues.py trans.py build_mt.py mix_mt.py cleanup.sh` | **Recovered original** (Montana video, first version as written; small later patch re-applied: section 0 uses transitions instead of cuts) |
| `scripts/gfx.py photo.py` | **Recovered original** (older Pennsylvania/West-Virginia-era version; same functions the Montana build used) |
| `scripts/audio_mt.py` | **Reassembled** from the original `audio2.py` + the patch that was applied to it in the log (not run end-to-end) |
| `intro/build.py audio.py` | **Recovered original** (photo-stack intro, final tweaked version) |
| `cards/index.html` | **Recovered original** (Montana chapter cards). `cards/fonts/fonts.css` is rebuilt |
| `scripts/subanim.py` | **Reconstructed** from the spec (button, click, bell); tested, looks slightly different from the original |
| `scripts/filmfx.py` (dust/scratch loop) | **Reconstructed** – the original generator was not recoverable |
| `scripts/render_cards.py` | **Reconstructed** (original used lemo-opuscar's `core/render/video.mjs`); tested, renders a card in ~17 s |
| `scripts/prep_imgs.py` | **Reconstructed** (simple crop + Lanczos upscale; originals used a better upscaler) |
| Shorts cutter (`make2.py/make3.py`) | **Not recovered** – only described in `docs/STYLE.md` (Shorts are paused anyway) |
| `reference_v2/` | Older (Pennsylvania/WV/Nevada-era) scripts, unmodified, for reference |
| upload/schedule | not here – see repo `reshad123/vanished-main-street-uploader` |

Not run end-to-end here: a full video needs the photos and ~1 h of rendering. What *was* tested in this repo: chapter-card rendering, subscribe overlay, dust loop,
every transition function, syntax of all scripts, `setup.sh`.

## Requirements
```
sudo apt install ffmpeg fonts-freefont-ttf google-chrome-stable      # or: playwright install chromium
pip install numpy scipy pillow soundfile opencv-python playwright kokoro-onnx
# Kokoro model files (download once, put in /tmp/kok/):
#   kokoro-v1.0.onnx and voices-v1.0.bin   (https://github.com/thewh1teagle/kokoro-onnx/releases)
```
Fonts are in `fonts/` (all open licences: OFL). 2 CPU cores are enough; expect roughly 1 h of rendering for a 10-minute video.

## Layout the scripts expect
The scripts hard-code the original paths (`/home/claude/mt` = project folder, `/home/claude/mt_up` = upscaled photos,
`/home/claude/mt_cards`, `/home/claude/mt_intro`). `./setup.sh` creates all of these and symlinks the scripts, so just run:
```
./setup.sh                 # creates /home/claude/mt/... and renders out/dust.mp4
```
If you port the code, replace those paths with a config object – they are the only environment-specific part.

## Run order (one video)
1. **Script** – edit `scripts/narr.py`: list `S` of sections, each `{'sents': [(sentence, pause_after_seconds), ...]}`. Section 0 = hook, 1..N = towns, last = outro.
2. **Photos** – put them in `/home/claude/mt_up/<Town>/`. Optional: `python3 prep_imgs.py in out --crop-bottom 0.08` (watermark crop + upscale to ≥2880 px).
3. **Voice** – `cd /home/claude/mt && python3 tts.py` → `audio/s<i>_<j>.wav` (skips existing files; edit `fix()` for pronunciations).
4. **Cue sheet** – edit `cues.py`: per section `Z[i] = dict(shots=[(sentence, offset, (code, motion, layout, opts))...], ovs=[(sentence, offset, dur, kind, kwargs)...], sfx=[...])`,
   `CRED` = credits for the SOURCE box, `path(code)` = image path. Overlay kinds: `slam tag counter stamp sub`. Motion: `in out l r up down`, layout `full|card`.
5. **Chapter cards** – edit `CARDS` in `cards/index.html`, put one image per town in `/home/claude/mt_cards/assets/<key>.jpg`, then for each key:
   `python3 scripts/render_cards.py /home/claude/mt_cards <key> /home/claude/mt_cards/out/<key>.mp4` (build_mt.py's `render_card()` reads those names).
6. **Intro** – edit image lists/title in `intro/build.py`, run `intro/make_intro.sh`, copy the result to `/home/claude/mt/out/clips/intro.mp4`.
7. **Render** – `cd /home/claude/mt && python3 build_mt.py` (all sections; or `python3 build_mt.py 1 3` for some; `--timeline` only writes `out/timeline.json`).
   Two processes in parallel (`build_mt.py 1 3 5 0` and `build_mt.py 2 4 6 7`) is the fastest on 2 cores.
8. **Sound** – `python3 audio_mt.py` → `out/sfx.wav`, `out/music.wav`.
9. **Mix** – `python3 mix_mt.py` → `<title>_full.mp4` (video concat + ducked mix + loudnorm) and the `.srt`. Change the title string at the bottom of the script.
10. **Publish** – outside this repo: see the uploader repo (`media/<slug>` branch, `videos/<slug>/meta.json`, `queue/<slug>`).

## Porting to another studio – what matters most for the look
Ken Burns on graded stills with film grain + dust; paper-style transitions; red-tab SOURCE credit box; Plex Condensed headlines on near-black cards;
photo-stack intro; calm Kokoro `am_michael` voice at 0.93x over a dark drone bed that ducks under the voice. Numbers: `docs/STYLE.md`.
