#!/usr/bin/env bash
# Pull the useful frames out of a house walkthrough video, plus 3x3 contact sheets to scan fast.
# Usage: frames.sh <video> <out_dir> [max_frames=48]
set -euo pipefail
VID="${1:?video path}"; OUT="${2:?out dir}"; MAX="${3:-48}"
command -v ffmpeg >/dev/null || { echo "ffmpeg not found. Install: sudo apt install ffmpeg  |  brew install ffmpeg  |  winget install ffmpeg"; exit 1; }
mkdir -p "$OUT/frames" "$OUT/sheets"
rm -f "$OUT"/frames/*.jpg "$OUT"/sheets/*.jpg
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VID" | cut -d. -f1); DUR=${DUR:-0}
# 1) scene changes (new room / new wall), one frame every 2 s at least so slow pans aren't missed
ffmpeg -v error -i "$VID" -vf "select='gt(scene,0.22)+not(mod(n,60))',scale='min(1280,iw)':-2" -vsync vfr -q:v 3 "$OUT/frames/raw_%04d.jpg"
N=$(ls "$OUT"/frames/raw_*.jpg 2>/dev/null | wc -l)
if [ "$N" -lt 6 ]; then  # very short or static clip: fall back to even sampling
  rm -f "$OUT"/frames/raw_*.jpg
  STEP=$(( DUR > 12 ? DUR / 12 : 1 ))
  ffmpeg -v error -i "$VID" -vf "fps=1/$STEP,scale='min(1280,iw)':-2" -q:v 3 "$OUT/frames/raw_%04d.jpg"
  N=$(ls "$OUT"/frames/raw_*.jpg | wc -l)
fi
# 2) thin to MAX, evenly
i=0; k=0; KEEP=$(( (N + MAX - 1) / MAX )); [ "$KEEP" -lt 1 ] && KEEP=1
for f in $(ls "$OUT"/frames/raw_*.jpg | sort); do
  if [ $(( i % KEEP )) -eq 0 ]; then k=$((k+1)); mv "$f" "$OUT/frames/f_$(printf %03d $k).jpg"; else rm -f "$f"; fi
  i=$((i+1))
done
# 3) contact sheets, 9 frames each, numbered in reading order
ffmpeg -v error -pattern_type glob -i "$OUT/frames/f_*.jpg" -vf "scale=560:-2,tile=3x3:padding=6:color=white" -q:v 3 "$OUT/sheets/sheet_%02d.jpg"
echo "video: $VID (${DUR}s)"
echo "frames: $k in $OUT/frames (f_001.jpg ...)"
echo "sheets: $(ls "$OUT"/sheets/*.jpg | wc -l) in $OUT/sheets (9 frames each, left-to-right, top-to-bottom; sheet_01 = f_001..f_009)"
