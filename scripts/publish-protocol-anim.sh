#!/usr/bin/env bash
# Refresh plugins/protocol-anim from the source of truth (~/projects/protocol-anim) + the make-diagram command.
# The plugin is a published SNAPSHOT; development never happens here.
set -euo pipefail
SRC="${PROTOCOL_ANIM_SRC:-$HOME/projects/protocol-anim}"
DST="$(cd "$(dirname "$0")/.." && pwd)/plugins/protocol-anim/skills/make-diagram"
[ -f "$SRC/gen.mjs" ] || { echo "source not found: $SRC" >&2; exit 1; }
mkdir -p "$DST/specs"
install -m 644 "$SRC/gen.mjs" "$SRC/README.md" "$DST/"
install -m 755 "$SRC/shot.sh" "$DST/"
install -m 644 "$SRC/specs/serving.json" "$SRC/specs/deps-example.json" "$DST/specs/"
rsync -a --delete "$SRC/vendor/" "$DST/vendor/"
for f in serving deps-example; do node "$DST/gen.mjs" "$DST/specs/$f.json" > /dev/null; done
echo "published -> $DST ($(ls "$DST/vendor/isoflow/icons" | wc -l) icons)"
echo "remember: bump protocol-anim version in .claude-plugin/marketplace.json"
