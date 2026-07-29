#!/usr/bin/env python3
"""Wokwi diagram.json -> gen.py wiring spec (the netlist to3d.py + cad-guy consume).

Wokwi is a huge, machine-readable tutorial corpus. A diagram.json carries everything we need:
  parts:       [{type:"wokwi-...", id, top, left, rotate?, attrs:{label,color,...}}]
  connections: [[ "srcId:PIN", "dstId:PIN", color, [wire waypoints] ], ...]
Pins are "partId:PinName"; a ".n" suffix (e.g. "esp:GND.2") disambiguates duplicate pins.
Virtual parts ($serialMonitor, $scope, ...) and their wires are dropped.

We translate every Wokwi part type -> our catalog id, and every Wokwi pin name -> cad-guy's
exact registry pin name. THE CONTRACT: an unmapped part type or pin name is a LOUD error that
blocks output — we never invent a pin, because a wrong netlist builds a wrong sculpture. Extend
PART_MAP / PIN_MAP when the loud errors name a gap; that's the intended workflow.

  wokwi.py <diagram.json> [out.json]        # convert (refuses on unmapped parts/pins)
  wokwi.py <diagram.json> [out.json] --force # emit anyway, raw names, for inspection
  wokwi.py test                              # runnable self-check, no network

Then:  to3d.py <out.json>  ->  cad-guy.
"""
import json, sys, re
from pathlib import Path

# Wokwi part type -> our gen.py/cad-guy part id.
# NOTE (verified against wokwi/wokwi-elements): Wokwi has NO discrete-analog parts — no 555, no
# transistor, no diode, no capacitor. Its catalog is dev-boards + modules + a few passives
# (resistor/led/pot/button/buzzer). So this importer serves MCU+module sculptures, not the
# discrete freeform (Bhoite astable/flasher) aesthetic — for those, use a Falstad/KiCad importer.
PART_MAP = {
    "wokwi-resistor": "resistor",
    "wokwi-led": "led",
    "wokwi-potentiometer": "pot",
    "wokwi-slide-potentiometer": "pot",
    "wokwi-buzzer": "speaker",
    "wokwi-pushbutton": "button",
    "wokwi-pushbutton-6mm": "button",
}

# our part id -> { wokwi pin name : cad-guy registry pin name }.
# Left side = exact Wokwi pin names (verified from wokwi-elements src); right = cad-guy's registry.
PIN_MAP = {
    "resistor": {"1": "Pin 0", "2": "Pin 1"},
    "led":      {"A": "anode", "C": "cathode"},
    "speaker":  {"1": "pin1", "2": "pin2"},
    "pot":      {"GND": "leg1", "SIG": "wiper", "VCC": "leg2"},
    # Wokwi's 4 button legs (1.l/2.l/1.r/2.r) collapse to 2 electrical nodes.
    "button":   {"1.l": "leg0", "1.r": "leg0", "2.l": "leg1", "2.r": "leg1"},
}

def _split_pin(ref):
    """'lcd1:GND.2' -> ('lcd1', 'GND'). Strips the .n duplicate-pin suffix."""
    part_id, _, pin = ref.partition(":")
    pin = re.sub(r"\.\d+$", "", pin)
    return part_id, pin

def load(path, force=False):
    d = json.loads(Path(path).read_text())
    errors, comps, wires = [], [], []
    kind = {}                                   # id -> our part id (for pin lookup on wires)

    for p in d.get("parts", []):
        pid, wtype = p["id"], p["type"]
        if pid.startswith("$"):
            continue
        part = PART_MAP.get(wtype)
        if not part:
            errors.append(f"unmapped part type {wtype!r} (id {pid}) — add to PART_MAP")
            if not force:
                continue
            part = wtype                        # --force: pass raw for inspection
        kind[pid] = part
        c = {"id": pid, "part": part,
             "x": round(p.get("left", 0)), "y": round(p.get("top", 0))}
        if p.get("rotate"):
            c["rotate"] = p["rotate"]
        attrs = p.get("attrs") or {}
        lbl = attrs.get("label") or attrs.get("color")   # LEDs carry color; cad-guy tints from label
        if lbl:
            c["label"] = lbl
        comps.append(c)

    def endpoint(ref):
        pid, wpin = _split_pin(ref)
        if pid.startswith("$") or pid not in kind:
            return None                         # virtual / dropped part
        part = kind[pid]
        pmap = PIN_MAP.get(part, {})
        pin = pmap.get(wpin)
        if pin is None:
            if force:
                pin = wpin
            else:
                errors.append(f"unmapped pin {part}:{wpin!r} (from {ref!r}) — add to PIN_MAP[{part!r}]")
                return None
        return [pid, pin]

    for conn in d.get("connections", []):
        a, b = endpoint(conn[0]), endpoint(conn[1])
        if a is None or b is None:
            continue
        color = conn[2] if len(conn) > 2 and conn[2] else "green"
        wires.append({"from": a, "to": b, "color": color})

    spec = {"title": Path(path).stem, "components": comps, "wires": wires}
    return spec, errors

def main():
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    if not args:
        print(__doc__); sys.exit(1)
    src = args[0]
    out = args[1] if len(args) > 1 else str(Path(src).with_name(Path(src).stem + "-wiring.json"))
    spec, errors = load(src, force=force)
    if errors:
        print(f"!! {len(errors)} unmapped (netlist would be WRONG — fix the maps or pass --force to inspect):")
        for e in errors:
            print("   " + e)
        if not force:
            sys.exit(2)
    Path(out).write_text(json.dumps(spec, indent=2))
    print(f"OK  {out}: {len(spec['components'])} parts, {len(spec['wires'])} wires")

# --- runnable self-check: real Wokwi parts convert to the right cad-guy netlist ---
def _test():
    wok = {"parts": [
        {"type": "wokwi-potentiometer", "id": "pot1", "top": 0, "left": 0},
        {"type": "wokwi-resistor", "id": "r1", "top": 0, "left": 100, "attrs": {"value": "330"}},
        {"type": "wokwi-led", "id": "d1", "top": 100, "left": 200, "attrs": {"color": "red"}},
        {"type": "$scope", "id": "$scope1"},
    ], "connections": [
        ["pot1:SIG", "r1:1", "green", []],
        ["r1:2", "d1:A", "green", []],
        ["d1:C", "pot1:GND", "black", []],
        ["pot1:SIG", "$scope1:A", "", []],          # one end virtual -> whole wire dropped
    ]}
    p = Path("/tmp/_wokwi_selftest.json"); p.write_text(json.dumps(wok))
    spec, errors = load(p)
    assert not errors, f"unexpected unmapped: {errors}"
    ids = {c["id"] for c in spec["components"]}
    assert ids == {"pot1", "r1", "d1"}, ids                     # $scope dropped
    assert {"from": ["pot1", "wiper"], "to": ["r1", "Pin 0"], "color": "green"} in spec["wires"]
    assert {"from": ["d1", "cathode"], "to": ["pot1", "leg1"], "color": "black"} in spec["wires"]
    assert d1_label(spec) == "red"
    assert len(spec["wires"]) == 3                              # virtual wire dropped
    # loud-failure contract: an unknown pin must be reported, not silently emitted
    bad = {"parts": [{"type": "wokwi-resistor", "id": "r1", "top": 0, "left": 0}],
           "connections": [["r1:BOGUS", "r1:2", "", []]]}
    p.write_text(json.dumps(bad))
    _, errs = load(p)
    assert any("BOGUS" in e for e in errs), "unknown pin should be a loud error"
    print("wokwi self-check OK (real-part mapping + virtual drop + loud-on-unknown)")

def d1_label(spec):
    return next((c.get("label") for c in spec["components"] if c["id"] == "d1"), None)

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        _test()
    else:
        main()
