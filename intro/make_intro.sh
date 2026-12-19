#!/bin/bash
# Photo-stack intro (9 s). Run from this folder after editing the image lists in build.py.
set -e
python3 build.py            # writes fr/0000.jpg.. and times.txt
python3 audio.py            # writes a.wav (thuds + title boom + quiet bed)
ffmpeg -y -loglevel error -framerate 30 -i fr/%04d.jpg -i a.wav -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k -shortest intro.mp4
# for the main build: video-only copy, same encoder settings as the other sections
ffmpeg -y -loglevel error -framerate 30 -i fr/%04d.jpg -c:v libx264 -crf 19 -preset veryfast -pix_fmt yuv420p -an ../scripts/intro_video_only.mp4
echo "now copy intro_video_only.mp4 to <project>/out/clips/intro.mp4 (the SFX track already contains a.wav at title_start)"
