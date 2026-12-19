#!/bin/bash
cd /home/claude/mt/out/clips
while true; do
  for i in 1 2 3 4 5 6; do
    if [ -f sec$i.mp4 ] && [ -f ph$i.mp4 ]; then rm -f ph$i.mp4; fi
  done
  sleep 20
done
