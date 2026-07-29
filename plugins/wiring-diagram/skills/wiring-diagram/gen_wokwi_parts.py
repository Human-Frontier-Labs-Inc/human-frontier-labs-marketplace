#!/usr/bin/env python3
"""gen_wokwi_parts.py — GENERATE the diagram parts catalog from Wokwi's own element source.

  uv run python3 tools/diagram/gen_wokwi_parts.py [--dry-run]

Why this exists: the Wokwi importer used to carry a hand-written PART_MAP + PIN_MAP, which
covered 7 passives and rotted the moment Wokwi shipped anything new. But every Wokwi element
already declares its pins machine-readably:

    @customElement('wokwi-hc-sr04')
    readonly pinInfo: ElementPin[] = [
      { name: 'VCC',  x: 71.3, y: 94.5, signals: [{ type:'power', signal:'VCC' }] },
      { name: 'TRIG', x: 81.3, y: 94.5, signals: [] },
      ...

That is the authoritative source: exact pin NAMES and exact pin COORDINATES. So we read it and
emit a part per element. Because we keep Wokwi's pin names verbatim, the importer needs no pin
translation at all — PIN_MAP disappears for every generated part.

Idempotent: only touches catalog keys beginning "wokwi_"; hand-authored parts are never altered.
"""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SRC = ROOT / "vendor/wokwi-elements/src"
PARTS = HERE / "parts"
SVGDIR = PARTS / "svg"
INDEX = PARTS / "index.json"
MANIFEST = PARTS / "wokwi_generated.json"

TAG_RE = re.compile(r"@customElement\(\s*['\"]([\w-]+)['\"]\s*\)")
PININFO_RE = re.compile(r"pinInfo\s*:\s*ElementPin\[\]\s*=\s*\[(.*?)\];", re.S)
NAME_RE = re.compile(r"name:\s*['\"]([^'\"]+)['\"]")
X_RE = re.compile(r"\bx:\s*(-?[\d.]+)")
Y_RE = re.compile(r"\by:\s*(-?[\d.]+)")

def parse_pins(body: str):
    """Extract [(name, x, y)] from a pinInfo array body.

    Key ORDER is not stable across Wokwi's elements: most write { name, x, y, ... } but 17
    of them (ky-040, neopixel, ir-receiver, pir-motion-sensor, ...) write { name, y, x, ... }.
    So match each key independently inside that pin's slice instead of assuming a fixed
    order -- an order-sensitive pattern silently skipped those elements entirely.
    A pin whose coordinates are expressions rather than literals is skipped, as intended.
    """
    marks = [m.start() for m in NAME_RE.finditer(body)]
    pins = []
    for i, start in enumerate(marks):
        chunk = body[start: marks[i + 1] if i + 1 < len(marks) else len(body)]
        x, y = X_RE.search(chunk), Y_RE.search(chunk)
        if x and y:
            pins.append((NAME_RE.search(chunk).group(1), float(x.group(1)), float(y.group(1))))
    return pins

def parse(path: Path):
    """-> (wokwi tag, [(pin name, x, y)]) or None if the element declares no pins."""
    txt = path.read_text(errors="ignore")
    m = PININFO_RE.search(txt)
    if not m:
        return None
    pins = parse_pins(m.group(1))
    if not pins:
        return None
    tag = TAG_RE.search(txt)
    tag = tag.group(1) if tag else "wokwi-" + path.stem.replace("-element", "")
    return tag, pins

def make_svg(tag, pins, label):
    """A labelled body with a terminal rect at each pin's REAL coordinate.

    Not photographic -- deliberately. What a wiring diagram needs from a generated part is
    correct pin POSITIONS and readable pin NAMES; a pretty but wrongly-pinned body is worse
    than an honest box. Hand-authored photo-real parts still win via the importer's alias list.
    """
    xs = [p[1] for p in pins]; ys = [p[2] for p in pins]
    pad = 26
    minx, maxx = min(xs) - pad, max(xs) + pad
    miny, maxy = min(ys) - pad, max(ys) + pad
    w, h = max(maxx - minx, 60), max(maxy - miny, 44)
    out = [f'<?xml version="1.0" encoding="utf-8"?>',
           f'<!-- GENERATED from vendor/wokwi-elements by gen_wokwi_parts.py — do not hand-edit.',
           f'     Source element: {tag}. Pin coordinates are Wokwi\'s own. -->',
           f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" '
           f'viewBox="{minx:.1f} {miny:.1f} {w:.1f} {h:.1f}">',
           ' <g id="breadboard">',
           f'  <rect x="{minx+4:.1f}" y="{miny+4:.1f}" width="{w-8:.1f}" height="{h-8:.1f}" rx="4" '
           f'fill="#20242e" stroke="#4b5566" stroke-width="1.2"/>',
           f'  <text x="{(minx+maxx)/2:.1f}" y="{(miny+maxy)/2:.1f}" font-family="monospace" '
           f'font-size="{max(9, min(16, w/max(len(label),1)*1.5)):.0f}" fill="#9aa6bb" '
           f'text-anchor="middle">{label}</text>']
    for i, (name, x, y) in enumerate(pins):
        out.append(f'  <rect id="connector{i}pin" x="{x-2.2:.1f}" y="{y-2.2:.1f}" width="4.4" '
                   f'height="4.4" fill="#c9a227"/>')
    out += [' </g>', '</svg>', '']
    return "\n".join(out)

# Elements NOT generated because a hand-authored part already covers the same physical
# component with better art or corrected data. One part, one catalog entry.
SUPPRESS = {
    "wokwi-resistor": "use 'resistor' (real Fritzing art, same 2-pin part)",
    "wokwi-ky-040": "use 'ky040' (hand-authored art + pullup gotcha note)",
}

def main(dry=False):
    if not SRC.exists():
        sys.exit(f"missing {SRC} — vendor wokwi-elements first")
    idx = json.loads(INDEX.read_text())
    hand = {k: v for k, v in idx.items() if not k.startswith("wokwi_")}
    generated, skipped = {}, []

    for f in sorted(SRC.glob("*-element.ts")):
        got = parse(f)
        if not got:
            skipped.append((f.name, "no pinInfo"))
            continue
        tag, pins = got
        if tag in SUPPRESS:
            skipped.append((f.name, f"suppressed: {SUPPRESS[tag]}"))
            continue
        slug = re.sub(r"[^a-z0-9]+", "_", tag.replace("wokwi-", "").lower()).strip("_")
        key = f"wokwi_{slug}"
        names = [p[0] for p in pins]
        if len(set(names)) != len(names):          # duplicate pin names would alias in the map
            seen = {}
            fixed = []
            for n in names:
                seen[n] = seen.get(n, 0) + 1
                fixed.append(n if seen[n] == 1 else f"{n}.{seen[n]}")
            names = fixed
        label = tag.replace("wokwi-", "")
        if not dry:
            (SVGDIR / f"{key}.svg").write_text(make_svg(tag, pins, label))
        generated[key] = {
            "fzp": "(generated from wokwi-elements)",
            "svg": f"{key}.svg",
            "label": label,
            "wokwi_type": tag,
            "pins": {n: f"connector{i}pin" for i, n in enumerate(names)},
        }

    merged = dict(hand); merged.update(generated)
    if not dry:
        INDEX.write_text(json.dumps(merged, indent=1))
        MANIFEST.write_text(json.dumps(
            {"generated_from": "vendor/wokwi-elements/src",
             "count": len(generated),
             "parts": {k: v["wokwi_type"] for k, v in sorted(generated.items())}}, indent=1))

    print(f"generated {len(generated)} wokwi parts   (hand-authored kept: {len(hand)})")
    print(f"skipped {len(skipped)} elements (no pinInfo)")
    tot = sum(len(v["pins"]) for v in generated.values())
    print(f"total pins mapped: {tot}")
    for k in ("wokwi_servo", "wokwi_hc_sr04", "wokwi_ssd1306", "wokwi_esp32_devkit_v1"):
        if k in generated:
            print(f"  {k:26} {list(generated[k]['pins'])[:6]}")
    return 0

if __name__ == "__main__":
    sys.exit(main(dry="--dry-run" in sys.argv))
