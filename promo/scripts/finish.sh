#!/bin/bash
# Mux the original 48 kHz master without a video transcode.
set -euo pipefail
cd "$(dirname "$0")/.."
bin="$(python3 -c 'import sys,os; sys.path.insert(0,"scripts"); from qa_verify import find_bin; print(os.path.dirname(find_bin("ffmpeg")))')"
export DYLD_LIBRARY_PATH="$bin${DYLD_LIBRARY_PATH:+:$DYLD_LIBRARY_PATH}"
"$bin/ffmpeg" -hide_banner -loglevel error -y -i render-work/final-silent.mp4 -i public/soundtrack.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -ar 48000 -ac 2 -b:a 192k \
  -movflags +faststart render-work/muxed.mp4
python3 scripts/qa_verify.py render-work/muxed.mp4
cp render-work/muxed.mp4 Benchmark-Bounty.mp4
cmp render-work/muxed.mp4 Benchmark-Bounty.mp4
python3 scripts/qa_verify.py
