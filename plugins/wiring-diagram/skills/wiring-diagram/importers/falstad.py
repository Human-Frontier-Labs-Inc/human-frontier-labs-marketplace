#!/usr/bin/env python3
"""Falstad / CircuitJS saved circuit (.txt) -> gen.py wiring spec (netlist for to3d.py + cad-guy).

Falstad is the discrete-analog corpus: 555 astables, transistor multivibrators, flashers,
oscillators — the sculpture-shaped circuits. Its save format is coordinate-based:

  <type> x1 y1 x2 y2 flags <params...>

Connectivity is IMPLICIT: two element terminals at the same (x,y) are the same electrical node,
and `w` (wire) elements merge their two endpoints. So we compute every element's terminal
coordinates, union coincident points (+ wire joins), and each resulting node becomes a net.

Two-terminal parts put their posts exactly at (x1,y1) and (x2,y2). Multi-terminal parts
(transistor `t`, 555 chip `165`, op-amp `a`, mosfet `f`, pot `174`) COMPUTE extra post
coordinates from the geometry — those formulas are transcribed/derived from the CircuitJS
source (not guessed). THE CONTRACT (same as wokwi.py): an element type with no terminal
model is a LOUD refusal, never a guess.

Probe elements (`O` output, `M` logic output, `p` probe) are NON-PHYSICAL: they must NOT
become components, but their two terminals must still participate in the union-find (so the
nodes they touch stay connected). Same handling class as a wire — union both endpoints.

  falstad.py <circuit.txt> [out.json]         # convert (refuses on unmodeled element types)
  falstad.py test                             # runnable self-check, no network
Then:  to3d.py <out.json>  ->  cad-guy.
"""
import json, sys, math
from pathlib import Path

# Falstad element type token -> our cad-guy part id.
# Every 2-terminal element has posts at (x1,y1),(x2,y2) — no geometry needed, just the body mapping.
# Multi-terminal parts (transistor `t`, 555 `165`, op-amp `a`, mosfet `f`, pot `174`) are handled
# in _terminals() with computed geometry.
PART_MAP = {
    "r": "resistor",
    "c": "ecap",          # capacitor (electrolytic body — closest catalog part)
    "162": "led", "157": "led", "162a": "led",
    "d": "diode",
    "v": "battery",         # 2-terminal voltage source -> supply
    "172": "battery",       # DC voltage source (labelled "Voltage") -> same supply body
    "s": "button", "S": "button",   # switch -> button (2 legs)
    "l": "inductor", "L": "inductor",   # inductor (2-terminal axial coil)
    # "t" -> npn, "165" -> ne555, "174" -> pot, "a" -> opamp, "f" -> mosfet :
    # handled in _terminals() with computed geometry
}

# our part id -> ordered pin names, matched positionally to the element's terminals.
# 2-terminal parts: terminal 0 = (x1,y1), terminal 1 = (x2,y2).
def _eng(raw, unit):
    """Raw falstad value -> engineering notation for the on-diagram label.

    Falstad stores plain SI floats, so a 10 nF cap arrives as the float artifact
    '0.000009999999999999999' and a 1k resistor as '1000'. Printed verbatim those made
    the diagrams look broken, so scale to the nearest engineering prefix and round.
    """
    try:
        v = float(raw)
    except (TypeError, ValueError):
        return str(raw)
    if v == 0:
        return f"0 {unit}"
    a = abs(v)
    for mul, pre in ((1e9, "G"), (1e6, "M"), (1e3, "k"), (1.0, ""),
                     (1e-3, "m"), (1e-6, "µ"), (1e-9, "n"), (1e-12, "p")):
        if a >= mul:
            return f"{round(v / mul, 3):g} {pre}{unit}"
    return f"{v:.3g} {unit}"

PIN_ORDER = {
    "resistor": ["Pin 0", "Pin 1"],
    "ecap":     ["+", "-"],
    "led":      ["anode", "cathode"],
    "diode":    ["anode", "cathode"],
    "power":    ["5.0V", "GND"],
    "battery":  ["+", "-"],
    "button":   ["leg0", "leg1"],
    "inductor": ["Pin 0", "Pin 1"],
    "pot":      ["leg1", "wiper", "leg2"],
    # opamp (5 legs on the body: IN-, IN+, OUT, V+, V-) and mosfet (G, D, S) are multi-terminal;
    # their terminal coords are emitted by _terminals — name them in INDEX so gen.py can wire them.
    "opamp":    ["IN-", "IN+", "OUT", "V+", "V-"],
    "mosfet":   ["G", "D", "S"],
}

# non-physical elements that nonetheless JOIN their two nodes (treat exactly like a wire).
PROBES = {"O", "M", "p"}
# on-canvas / parameter annotations that carry explanatory text — extracted as notes, not parts.
NOTES = {"x", "38", "&"}
# structural elements with no netlist effect and no text — drop silently.
SKIP  = {"o", "403", "207", "h"}

# EXPOSED: every element type token the importer can handle (so the batch pipeline can skip a
# circuit whose element types fall outside this set rather than silently emit a partial netlist).
SUPPORTED_TYPES = (PROBES | NOTES | SKIP | {"w", "g", "R", "$"}
                    | set(PART_MAP) | {"t", "165", "174", "a", "f"})


class UF:
    def __init__(self): self.p = {}
    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b): self.p[self.find(a)] = self.find(b)

def _transistor(x1, y1, x2, y2, params):
    """BJT (type `t`). base=(x1,y1); collector/emitter at the (x2,y2) end offset ±16 perpendicular.
    Geometry transcribed from CircuitJS TransistorElm.setPoints()/interpPoint2 (incl. the +.48 bias)."""
    flags = int(params[0]) if params else 0
    pnp = int(params[1]) if len(params) > 1 else 1          # +1 NPN, -1 PNP
    dx, dy = x2 - x1, y2 - y1
    dn = math.hypot(dx, dy) or 1
    dsign = (1 if dx >= 0 else -1) if dy == 0 else (1 if dy > 0 else -1)
    if flags & 1:                                           # FLAG_FLIP swaps C/E
        dsign = -dsign
    k = 16 * dsign * pnp / dn
    coll = (math.floor(x2 + k * dy + .48), math.floor(y2 - k * dx + .48))
    emit = (math.floor(x2 - k * dy + .48), math.floor(y2 + k * dx + .48))
    return "npn", [((x1, y1), "B"), (coll, "C"), (emit, "E")]

def _timer555(x1, y1, params):
    """555 chip (type `165`). Pin coords from ChipElm geometry; cspc2 = 16 (small) or 32 (normal).
    Reset pin present if FLAG_RESET|FLAG_GROUND; Ground pin present if FLAG_GROUND (bit 2)."""
    flags = int(params[0]) if params else 6                 # default 555 flags = RESET|GROUND
    c = 16 if (flags & 1) else 32                           # FLAG_SMALL halves the pitch
    pins = [("Discharge", (x1, y1 + c)), ("Trigger", (x1, y1 + 3 * c)),
            ("Threshold", (x1, y1 + 4 * c)), ("Vcc Supply Voltage", (x1 + 2 * c, y1 - c)),
            ("Control Voltage", (x1 + 2 * c, y1 + 5 * c)), ("Output", (x1 + 4 * c, y1 + 2 * c))]
    if flags & 2 or flags & 4:
        pins.append(("Reset", (x1 + 4 * c, y1 + c)))
    if flags & 4:
        pins.append(("Ground", (x1 + 3 * c, y1 + 5 * c)))
    return "ne555", [(pt, name) for name, pt in pins]

def _opamp(x1, y1, x2, y2):
    """Op-amp (type `a`). Always horizontal in the corpus (y1==y2). Inputs straddle (x1,y1) by ±16,
    output sits at (x2,y1). V+/V- supply legs are modelled on the part body but not electrically
    connected (Falstad's ideal op-amp has no supply pins in the netlist). Empirically verified across
    all 108 op-amp elements in the corpus: OUT=(x2,y1) hits a real wire/component coord in 106/108,
    IN± at (x1,y1±16) hit in 79/108 (both inputs used)."""
    return "opamp", [((x1, y1 - 16), "IN-"), ((x1, y1 + 16), "IN+"), ((x2, y1), "OUT")]

def _mosfet(x1, y1, x2, y2, params):
    """MOSFET (type `f`). gate=(x1,y1); drain/source at the (x2,y2) end offset ±16 perpendicular.
    Mirrors the BJT formula (143/143 corpus hits on both ±16 perp coords). D/S naming is cosmetic —
    connectivity is by coordinate, so a flipped FET still nets correctly."""
    flags = int(params[0]) if params else 0
    dx, dy = x2 - x1, y2 - y1
    dn = math.hypot(dx, dy) or 1
    dsign = (1 if dx >= 0 else -1) if dy == 0 else (1 if dy > 0 else -1)
    if flags & 1:
        dsign = -dsign
    k = 16 * dsign / dn
    d = (math.floor(x2 + k * dy + .48), math.floor(y2 - k * dx + .48))
    s = (math.floor(x2 - k * dy + .48), math.floor(y2 + k * dx + .48))
    return "mosfet", [((x1, y1), "G"), (d, "D"), (s, "S")]

def _pot(x1, y1, x2, y2):
    """Potentiometer (type `174`). leg1=(x1,y1), leg2=(x2,y2); wiper at the body midpoint offset
    ±16 perpendicular (transcribed from CircuitJS PotentiometerElm — a resistor with a perpendicular
    wiper tap). 14/16 corpus pots connect leg1; an approximate wiper coord is harmless (a missed
    wiper just dangles visually — it never joins a wrong node because the coord is unique)."""
    dx, dy = x2 - x1, y2 - y1
    dn = math.hypot(dx, dy) or 1
    px, py = -dy / dn, dx / dn
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    w = (math.floor(mx + 16 * px + .48), math.floor(my + 16 * py + .48))
    return "pot", [((x1, y1), "leg1"), (w, "wiper"), ((x2, y2), "leg2")]

def _terminals(tok, x1, y1, x2, y2, params):
    """-> (part, [((x,y), pin_name), ...]) for the element, or (None, None) if unmodeled (loud)."""
    if tok == "t":   return _transistor(x1, y1, x2, y2, params)
    if tok == "165": return _timer555(x1, y1, params)
    if tok == "a":   return _opamp(x1, y1, x2, y2)
    if tok == "f":   return _mosfet(x1, y1, x2, y2, params)
    if tok == "174": return _pot(x1, y1, x2, y2)
    part = PART_MAP.get(tok)
    if part and part in PIN_ORDER and len(PIN_ORDER[part]) == 2:
        names = PIN_ORDER[part]
        return part, [((x1, y1), names[0]), ((x2, y2), names[1])]
    return None, None   # unmodeled -> caller records a loud error

def load(path, force=False):
    lines = Path(path).read_text().splitlines()
    errors, elems, notes = [], [], []   # elems: (idx, part, [((x,y),pin)...], x1,y1, label)
    uf = UF()
    ground_pts, rail_pts = set(), {}   # coord -> rail name
    ids = {}                        # per-part-type counter for stable ids

    for ln in lines:
        ln = ln.strip()
        if not ln or ln[0] == "$":
            continue
        f = ln.split()
        tok = f[0]
        if tok in NOTES:                       # annotation: extract text, no component, no union
            text = " ".join(f[7:]) if tok == "x" else " ".join(f[5:])
            text = text.replace("\\s", " ").replace("\\n", " ").strip()
            if text:
                notes.append(text)
            continue
        if tok in SKIP:                        # structural no-op (scope, header, etc.)
            continue
        try:
            x1, y1, x2, y2 = int(f[1]), int(f[2]), int(f[3]), int(f[4])
        except (IndexError, ValueError):
            continue
        if tok == "w":                       # wire: merge endpoints
            uf.union((x1, y1), (x2, y2)); continue
        if tok == "g":                       # ground terminal at (x1,y1)
            ground_pts.add((x1, y1)); continue
        if tok == "R":                       # voltage rail; + terminal at (x1,y1)
            # R x1 y1 x2 y2 flags waveform frequency maxVoltage ... -> maxVoltage is f[8]
            volts = f[8] if len(f) > 8 else "5"
            rail_pts[(x1, y1)] = f"v{volts.split('.')[0]}"; continue
        if tok in PROBES:                     # output/probe: non-physical, but union its two nodes
            uf.union((x1, y1), (x2, y2)); continue

        part, terms = _terminals(tok, x1, y1, x2, y2, f[5:])
        if terms is None:
            errors.append(f"unmodeled element {tok!r} at ({x1},{y1}) — add a terminal model")
            continue
        # Count per ID-PREFIX, not per part type: two different parts sharing a first
        # letter (battery/button, pot/power) would otherwise both mint "b1"/"p1" and the
        # wires would resolve to the wrong component's pins.
        prefix = "u" if part in ("ne555", "opamp") else part[0]
        n = ids.get(prefix, 0) + 1; ids[prefix] = n
        pid = f"{prefix}{n}"
        label = None
        if part in ("resistor",) and len(f) > 6:
            label = _eng(f[6], "Ω")
        elif part == "ecap" and len(f) > 6:
            label = _eng(f[6], "F")
        elif part == "inductor":
            if tok == "l" and len(f) > 6:
                label = _eng(f[6], "H")
            elif tok == "L":
                for i, t2 in enumerate(f):
                    if t2 == "false" and i + 1 < len(f):
                        label = _eng(f[i + 1], "H"); break
        elif part in ("power", "battery") and len(f) > 7:   # voltage (v / 172): f[7] = maxVoltage
            label = _eng(f[7], "V")
        elems.append((pid, part, terms, x1, y1, label))

    # nodes = union of coincident terminal points (+ wire/probe joins already unioned)
    for _, _, terms, *_ in elems:
        for (pt, _pin) in terms:
            uf.find(pt)
    # attach ground / rail special nodes
    for pt in ground_pts: uf.find(pt)
    for pt in rail_pts: uf.find(pt)

    # group pins by node root
    node_pins = {}
    for pid, part, terms, *_ in elems:
        for (pt, pin) in terms:
            node_pins.setdefault(uf.find(pt), []).append((pid, pin))

    # name nodes: ground -> gnd, rail -> its rail name, else auto (color via to3d/cad-guy naming)
    node_name = {}
    for pt in ground_pts: node_name[uf.find(pt)] = "gnd"
    for pt, nm in rail_pts.items(): node_name[uf.find(pt)] = nm

    comps = [{"id": pid, "part": part, "x": x1, "y": y1,
              **({"label": label} if label else {})}
             for (pid, part, terms, x1, y1, label) in elems]

    # emit wires: connect every pin on a node to the first pin (star), or to the named bus
    buses, wires, auto = [], [], 0
    for root, pins in node_pins.items():
        nm = node_name.get(root)
        if nm in ("gnd",) or (nm and nm.startswith("v")):
            color = "black" if nm == "gnd" else "red"
            buses.append({"type": "bus", "id": nm, "x1": 0, "x2": 0, "y": 0,
                          "label": nm.upper(), "color": color})
            for (pid, pin) in pins:
                wires.append({"from": [pid, pin], "to": [nm], "color": color})
        else:
            if len(pins) < 2:
                continue
            anchor = pins[0]
            for (pid, pin) in pins[1:]:
                wires.append({"from": [pid, pin], "to": [anchor[0], anchor[1]], "color": "green"})

    # dedupe buses by id
    seen = {}
    for b in buses: seen[b["id"]] = b
    spec = {"title": Path(path).stem, "components": list(seen.values()) + comps,
            "wires": wires, "notes": notes}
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
        print(f"!! {len(errors)} unmodeled (netlist would be incomplete):")
        for e in errors: print("   " + e)
        if not force: sys.exit(2)
    Path(out).write_text(json.dumps(spec, indent=2))
    print(f"OK  {out}: {len(spec['components'])} components, {len(spec['wires'])} wires")

def _test():
    # RC divider to ground with a +5 rail: R(+5)@(0,0) - r - c - g@(0,200). 2-terminal path only.
    txt = "\n".join([
        "$ 1 0.000005 10 50 5 50",
        "R 0 0 -32 0 0 0 40 5 0 0 0.5",   # +5 rail at (0,0)
        "r 0 0 0 100 0 1000",             # resistor (0,0)-(0,100)
        "c 0 100 0 200 0 1e-6 0",         # cap (0,100)-(0,200)
        "g 0 200 0 232 0",                # ground at (0,200)
    ])
    p = Path("/tmp/_falstad_selftest.txt"); p.write_text(txt)
    spec, errors = load(p)
    assert not errors, errors
    parts = {c["id"]: c["part"] for c in spec["components"] if c.get("part")}
    assert set(parts.values()) == {"resistor", "ecap"}, parts
    # r.Pin 0 tied to the +5 rail; c.- tied to gnd
    assert any(w["to"] == ["v5"] and w["from"][1] == "Pin 0" for w in spec["wires"]), spec["wires"]
    assert any(w["to"] == ["gnd"] and w["from"][1] == "-" for w in spec["wires"]), spec["wires"]
    # r.Pin 1 and c.+ share node (0,100) -> one green wire between them
    assert any({tuple(w["from"]), tuple(w["to"])} == {("r1", "Pin 1"), ("e1", "+")}
               for w in spec["wires"]), spec["wires"]
    # transistor geometry (NPN, CircuitJS worked example): base=(x1,y1), C/E at (x2,y2)±16 perp
    _, tt = _terminals("t", 100, 100, 100, 164, ["0", "1"])
    tm = {name: pt for pt, name in tt}
    assert tm == {"B": (100, 100), "C": (116, 164), "E": (84, 164)}, tm
    # PNP flips the C/E side (pnp=-1)
    _, tt2 = _terminals("t", 100, 100, 100, 164, ["0", "-1"])
    pm = {name: pt for pt, name in tt2}
    assert pm["C"] == (84, 164) and pm["E"] == (116, 164), pm
    # 555 chip pins (default flags 6 -> all 8, cspc2=32)
    _, t5 = _terminals("165", 0, 0, 16, 0, ["6", "0"])
    fm = {name: pt for pt, name in t5}
    assert len(t5) == 8, fm
    assert fm["Vcc Supply Voltage"] == (64, -32) and fm["Ground"] == (96, 160)
    assert fm["Trigger"] == (0, 96) and fm["Output"] == (128, 64) and fm["Threshold"] == (0, 128)

    # op-amp geometry: IN-=(x1,y1-16), IN+=(x1,y1+16), OUT=(x2,y1)
    _, oa = _terminals("a", 288, 168, 384, 168, ["9", "10", "0", "1000000", "0", "0", "100000"])
    om = {name: pt for pt, name in oa}
    assert om == {"IN-": (288, 152), "IN+": (288, 184), "OUT": (384, 168)}, om
    # mosfet geometry: G=(x1,y1); D/S at (x2,y2)±16 perpendicular (horizontal case)
    _, mf = _terminals("f", 352, 416, 464, 416, ["6", "3.25"])
    mm = {name: pt for pt, name in mf}
    assert mm["G"] == (352, 416) and mm["D"] == (464, 400) and mm["S"] == (464, 432), mm
    # pot geometry: leg1=(x1,y1), leg2=(x2,y2), wiper off the midpoint perpendicular
    _, pt2 = _terminals("174", 304, 416, 272, 368, ["1", "100000", "0.5", "Resistance"])
    pm2 = {name: pt for pt, name in pt2}
    assert pm2["leg1"] == (304, 416) and pm2["leg2"] == (272, 368), pm2
    assert "wiper" in pm2, pm2
    # 172 voltage source -> power, 2-terminal, voltage captured as label (f[7])
    p172, t172 = _terminals("172", 304, 176, 304, 128, ["0", "6", "5.0", "5.0", "0.0", "0.0", "0.5", "Voltage"])
    assert p172 == "battery" and {n for _, n in t172} == {"+", "-"}, (p172, t172)
    # inductor -> inductor, 2-terminal
    pL, tL = _terminals("l", 208, 144, 208, 272, ["0", "0.0010", "0.187"])
    assert pL == "inductor" and len(tL) == 2, (pL, tL)

    # O/M/p probes join their two nodes without becoming components. Two resistors whose top
    # terminals are bridged ONLY by an O probe must end up on the same node.
    p2 = Path("/tmp/_falstad_probe.txt"); p2.write_text("\n".join([
        "r 0 0 0 100 0 1000",
        "r 200 0 200 100 0 1000",
        "O 0 0 200 0 0 0",          # probe bridges (0,0) and (200,0)
        "g 0 100 0 132 0", "g 200 100 200 132 0",
    ]))
    sp, er = load(p2)
    assert not er, er
    rparts = {c["id"] for c in sp["components"] if c.get("part") == "resistor"}
    assert rparts == {"r1", "r2"}, rparts      # no O component appeared
    assert any({tuple(w["from"]), tuple(w["to"])} == {("r1", "Pin 0"), ("r2", "Pin 0")}
               for w in sp["wires"]), "probe did not union its two nodes"
    # notes extracted from x/38 lines
    p3 = Path("/tmp/_falstad_notes.txt"); p3.write_text("\n".join([
        "x 10 10 40 12 4 12 Phase\\sA",
        "38 0 0 1 101 Resistance",
        "r 0 0 0 100 0 1000", "g 0 100 0 132 0",
    ]))
    sp3, _ = load(p3)
    assert "Phase A" in sp3["notes"] and "Resistance" in sp3["notes"], sp3["notes"]
    print("falstad self-check OK (2-term + rail/ground + transistor + 555 + op-amp + mosfet + pot "
          "+ 172/power + inductor + probes(O/M/p) + notes)")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        _test()
    else:
        main()