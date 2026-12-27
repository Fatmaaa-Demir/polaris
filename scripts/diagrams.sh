#!/usr/bin/env bash
# scripts/diagrams.sh — rebuild the generated class diagram straight from the models. Run from the
# repo root. Needs Graphviz's dot and a configured database (an empty one is enough). The other
# figures, the ER diagram included, are hand-placed: scripts/figures.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=docs/diagrams

# Every model of every app: proof the hand-placed class diagram matches the code.
uv run python manage.py graph_models accounts catalog outcomes grading scoring reports core ingestion assistant \
  --group-models --arrow-shape normal --exclude-models "AbstractUser,AbstractBaseUser,PermissionsMixin" \
  --dot -o "$OUT/classes-generated.dot"
# left to right, so the drawing is taller than wide and fits a portrait page
dot -Grankdir=LR -Tsvg "$OUT/classes-generated.dot" -o "$OUT/classes-generated.svg"
dot -Grankdir=LR -Tpng -Gdpi=150 "$OUT/classes-generated.dot" -o "$OUT/classes-generated.png"
cp "$OUT/classes-generated.png" docs/reports/cse321/figures/s2-class-diagram.png
echo "Generated class diagram written to $OUT/ and docs/reports/cse321/figures/"
