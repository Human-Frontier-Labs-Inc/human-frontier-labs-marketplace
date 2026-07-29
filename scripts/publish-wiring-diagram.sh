#!/usr/bin/env bash
# Refresh plugins/wiring-diagram from the source of truth (builder-area/tools/diagram).
# The plugin is a published SNAPSHOT; development never happens here.
set -euo pipefail

SRC="${WIRING_DIAGRAM_SRC:-$HOME/projects/raspdeck-learning/builder-area/tools/diagram}"
DST="$(cd "$(dirname "$0")/.." && pwd)/plugins/wiring-diagram/skills/wiring-diagram"
[ -f "$SRC/gen.py" ] || { echo "source not found: $SRC" >&2; exit 1; }

FILES=(SKILL.md README.md gen.py fritzing.py lint_parts.py torture.py gen_wokwi_parts.py)
DIRS=(importers parts references examples)
# to3d.py / build_breadboard.py stay home: they feed builder-area pipelines (cad-guy, makebench)
# and are meaningless without them.

mkdir -p "$DST"
for f in "${FILES[@]}"; do install -m 644 "$SRC/$f" "$DST/$f"; done
for d in "${DIRS[@]}"; do
  rsync -a --delete \
    --exclude '__pycache__' --exclude '*.pyc' \
    --exclude '_render*' --exclude '_score*' \
    "$SRC/$d/" "$DST/$d/"
done
# junk that predates the excludes, if any survived at top level
rm -f "$DST/_render"*.html "$DST/_score"*.html "$DST/_render.html" 2>/dev/null || true

PY="python3"; command -v uv >/dev/null 2>&1 && PY="uv run python3"
parts=$($PY -c "import json;print(len(json.load(open('$DST/parts/index.json'))))")
echo "published: ${#FILES[@]} files + ${DIRS[*]} -> $DST"
echo "parts in snapshot: $parts"
echo "remember: bump wiring-diagram version in .claude-plugin/marketplace.json"
