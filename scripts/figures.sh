#!/usr/bin/env bash
# scripts/figures.sh — rebuild the hand-placed figures (macOS + Microsoft PowerPoint).
# build_figures.py writes one .pptx per figure (and prints its overlap check); PowerPoint exports each
# to PDF with the real Avenir Next and DIN Alternate fonts; pdftoppm turns the PDFs into 300 dpi PNGs.
set -euo pipefail
cd "$(dirname "$0")/.."
WORK="$HOME/Library/Containers/com.microsoft.Powerpoint/Data/Documents/polaris-figs"  # PowerPoint can write here
FIGS=(chain velocity architecture classes er branching)
mkdir -p "$WORK"
uv run --no-project --with python-pptx python docs/diagrams/source/build_figures.py "$WORK"
for f in "${FIGS[@]}"; do
  osascript -e "tell application \"Microsoft PowerPoint\"" \
            -e "open POSIX file \"$WORK/$f.pptx\"" \
            -e "set p to active presentation" \
            -e "save p in POSIX file \"$WORK/$f.pdf\" as save as PDF" \
            -e "close p saving no" -e "end tell"
  pdftoppm -r 300 -png -singlefile "$WORK/$f.pdf" "$WORK/$f"
  cp "$WORK/$f.pptx" docs/diagrams/source/
  cp "$WORK/$f.png" docs/diagrams/
done
# the copies the reports and the process notes use
cp "$WORK/velocity.png" docs/process/velocity.png
cp "$WORK/velocity.png" docs/reports/cse311/figures/s2-velocity.png
cp "$WORK/branching.png" docs/reports/cse311/figures/s4-branching.png
cp "$WORK/architecture.png" docs/reports/cse321/figures/s2-architecture.png
cp "$WORK/classes.png" docs/reports/cse321/figures/s2-classes.png
cp "$WORK/er.png" docs/reports/cse321/figures/s3-er.png
echo "Figures written to docs/diagrams, docs/process and docs/reports/*/figures"
