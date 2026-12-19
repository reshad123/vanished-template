#!/bin/bash
# Creates the working layout the scripts expect (they were written against /home/claude/mt).
# Usage: ./setup.sh [project_dir=/home/claude/mt]
set -e
REPO="$(cd "$(dirname "$0")" && pwd)"; P="${1:-/home/claude/mt}"
mkdir -p "$P"/{audio,out/clips,out/stills,out/ov,out/cards} /home/claude/mt_up /home/claude/mt_cards/assets /home/claude/mt_intro
for f in narr tts cues trans build_mt audio_mt mix_mt subanim filmfx prep_imgs render_cards; do ln -sf "$REPO/scripts/$f.py" "$P/$f.py"; done
ln -sf "$REPO/scripts/gfx.py" "$P/gfx.py"; ln -sf "$REPO/scripts/photo.py" "$P/photo.py"
# build_mt.py adds /home/claude/nv to sys.path for gfx/photo, so link them there too
mkdir -p /home/claude/nv && ln -sf "$REPO/scripts/gfx.py" /home/claude/nv/gfx.py && ln -sf "$REPO/scripts/photo.py" /home/claude/nv/photo.py
cp -rn "$REPO/cards/." /home/claude/mt_cards/
cp -rn "$REPO/intro/." /home/claude/mt_intro/
python3 "$REPO/scripts/filmfx.py" "$P/out/dust.mp4" 8
echo "layout ready in $P"
