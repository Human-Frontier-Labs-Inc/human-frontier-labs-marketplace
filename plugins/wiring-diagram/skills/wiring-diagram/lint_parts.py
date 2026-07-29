#!/usr/bin/env python3
"""lint_parts.py — catalog integrity checks. Exit 0 clean, 1 dirty.

  uv run python3 lint_parts.py

Each check exists because its failure shipped a real defect:
  aliasing    ky040 pointed at inmp441.svg (microphone art) — Willy builds from the
              picture, so wrong art is worse than no part
  duplicates  resistor + wokwi_resistor were the same physical part twice, no rule
              for which one a spec should use
  provenance  hand-authored parts with no marker are unverifiable against any source
  dead refs   catalog pins naming connector ids that aren't in the SVG render as
              missing wires; orphan SVGs are cruft that later gets aliased onto
"""
import json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARTS = HERE / "parts"
FAIL = []

def fail(msg): FAIL.append(msg); print(f"  FAIL {msg}")

idx = json.loads((PARTS / "index.json").read_text())

# 1. every SVG parses and exists; every pin's connector id exists in its SVG
for key, part in idx.items():
    svg = PARTS / "svg" / part.get("svg", "")
    if not svg.is_file():
        fail(f"{key}: svg missing ({part.get('svg')})"); continue
    try:
        ids = {e.get("id") for e in ET.parse(svg).getroot().iter() if e.get("id")}
    except ET.ParseError as e:
        fail(f"{key}: svg not well-formed ({e})"); continue
    for pin, conn in part.get("pins", {}).items():
        if conn not in ids:
            fail(f"{key}: pin {pin!r} -> {conn!r} not present in {svg.name}")

# 2. no two parts share one artwork file (aliasing)
byfile = {}
for key, part in idx.items():
    byfile.setdefault(part.get("svg"), []).append(key)
for svg, keys in byfile.items():
    if len(keys) > 1:
        fail(f"artwork aliased: {svg} <- {keys}")

# 3. no duplicate physical part across namespaces (hand 'ky040' vs 'wokwi_ky_040')
norm = lambda k: re.sub(r"[^a-z0-9]", "", k.replace("wokwi_", "").lower())
bynorm = {}
for key in idx:
    bynorm.setdefault(norm(key), []).append(key)
for n, keys in bynorm.items():
    if len(keys) > 1:
        fail(f"same physical part twice: {keys} (suppress one in gen_wokwi_parts.py)")

# 4. provenance: every entry states where its data came from
OK_FZP = re.compile(r"(\.fzp$|^\(hand-authored|^\(generated from wokwi-elements\)$)")
for key, part in idx.items():
    if not OK_FZP.search(part.get("fzp", "")):
        fail(f"{key}: no provenance (fzp={part.get('fzp')!r}) — real .fzp, "
             f"'(hand-authored ...)', or the wokwi generator marker required")

# 5. no orphan SVGs on disk
referenced = {p.get("svg") for p in idx.values()}
for f in sorted((PARTS / "svg").glob("*.svg")):
    if f.name not in referenced:
        fail(f"orphan svg (unreferenced): {f.name}")

n = len(idx)
if FAIL:
    print(f"\n{len(FAIL)} problem(s) across {n} parts")
    sys.exit(1)
print(f"clean: {n} parts, {sum(len(p.get('pins', {})) for p in idx.values())} pins, "
      f"no aliasing, no duplicates, provenance complete")
