#!/bin/sh
# usage: shot.sh page.html -> PNGs in $TMPDIR/make-diagram/ (flow: net, seq, phone mid-step 3; deps: before, mid, after)
set -e
C=${CHROME:-$(command -v chromium || command -v chromium-browser || command -v google-chrome || command -v google-chrome-stable || echo "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")}
p=$(realpath "$1"); d=${TMPDIR:-/tmp}/make-diagram; mkdir -p "$d"; b=$d/$(basename "${p%.html}")
if grep -q '"kind":"deps"' "$p"; then set -- "before 1280,1000 view=before" "mid 1280,1000 step=1" "after 1280,1000 view=after"
else set -- "net 1280,860 view=net&step=2" "seq 1280,1100 view=seq&step=2" "phone 390,900 view=net&step=2"; fi
for v in "$@"; do
  set -- $v
  "$C" --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=2000 --window-size=$2 --screenshot="$b-$1.png" "file://$p?theme=light&$3" >/dev/null 2>&1
  echo "$b-$1.png"
done
