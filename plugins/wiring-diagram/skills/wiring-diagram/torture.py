#!/usr/bin/env python3
"""torture.py — adversarial test harness for the diagram pipeline.

  uv run python3 tools/diagram/torture.py

Every case is a deliberate attempt to BREAK gen.py or an importer. For each we state the
EXPECTED behaviour up front; a case passes only if reality matches. The contract we are
defending, in priority order:

  1. NEVER silently drop a connection the author asked for  (a missing wire is invisible
     in a headless PNG, so silence is the worst possible failure mode)
  2. Fail LOUD and specific on bad input, with a non-zero exit
  3. Never crash with an unhandled traceback
  4. Never emit a corrupt/zero-byte PNG

Findings are printed as PASS / FAIL / BUG with the evidence.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TMP = Path(tempfile.mkdtemp(prefix="torture_"))
RESULTS = []

def run(spec, name, timeout=120):
    """render a spec dict; return (returncode, stdout+stderr, png_bytes_or_None)"""
    sp = TMP / f"{name}.json"
    png = TMP / f"{name}.png"
    sp.write_text(json.dumps(spec))
    try:
        r = subprocess.run(["uv", "run", "python3", str(HERE / "gen.py"), str(sp), str(png)],
                           cwd=HERE, capture_output=True, text=True, timeout=timeout)
        out = (r.stdout or "") + (r.stderr or "")
        return r.returncode, out, (png.read_bytes() if png.exists() else None)
    except subprocess.TimeoutExpired:
        return -99, "TIMEOUT", None

def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"  {'PASS' if cond else 'FAIL'}  {name}" + (f"  :: {detail}" if detail and not cond else ""))

def base(comps, wires, **kw):
    s = {"width": 900, "height": 600, "routing": "ortho", "components": comps, "wires": wires}
    s.update(kw); return s

R = lambda i, x, y: {"id": i, "part": "resistor", "x": x, "y": y}

print("=" * 72)
print("TORTURE: diagram pipeline")
print("=" * 72)

# ---------------------------------------------------------------- malformed input
print("\n[bad input must fail LOUD, not silently]")

rc, out, png = run(base([R("r1", 100, 100)], [{"from": ["r1", "NOPE"], "to": ["r1", "Pin 1"]}]), "badpin")
check("wire to a nonexistent pin -> non-zero exit", rc != 0, f"rc={rc}")
check("  ...and names the offending pin", "NOPE" in out, out[:120])

rc, out, png = run(base([R("r1", 100, 100)], [{"from": ["ghost", "Pin 0"], "to": ["r1", "Pin 1"]}]), "badcomp")
check("wire to an unknown component -> non-zero exit", rc != 0, f"rc={rc}")

rc, out, png = run(base([{"id": "x1", "part": "not_a_real_part", "x": 10, "y": 10}], []), "badpart")
check("unknown part id -> non-zero exit", rc != 0, f"rc={rc}")
check("  ...and does not traceback", "Traceback" not in out, out[-200:])

# ---------------------------------------------------------------- degenerate geometry
print("\n[degenerate geometry must not crash]")

rc, out, png = run(base([], []), "empty")
check("zero components, zero wires -> no crash", rc == 0 or "Traceback" not in out, out[-160:])

rc, out, png = run(base([R("r1", 100, 100), R("r2", 100, 100)],
                        [{"from": ["r1", "Pin 0"], "to": ["r2", "Pin 1"]}]), "coincident")
check("two parts at identical coords -> renders", png is not None and len(png) > 1000, f"rc={rc}")

rc, out, png = run(base([R("r1", -5000, -5000), R("r2", 99999, 99999)],
                        [{"from": ["r1", "Pin 0"], "to": ["r2", "Pin 1"]}]), "offcanvas")
check("wildly off-canvas coords -> no crash", "Traceback" not in out, out[-160:])

rc, out, png = run(base([R("r1", 100, 100)],
                        [{"from": ["r1", "Pin 0"], "to": ["r1", "Pin 1"]}]), "selfloop")
check("self-loop (both ends same part) -> no crash", "Traceback" not in out, out[-160:])

# duplicate ids: the second silently wins in a dict -> wires may bind to the wrong part
rc, out, png = run(base([R("dup", 100, 100), R("dup", 400, 300)],
                        [{"from": ["dup", "Pin 0"], "to": ["dup", "Pin 1"]}]), "dupid")
check("duplicate component ids -> flagged or handled", "Traceback" not in out, out[-160:])

# ---------------------------------------------------------------- injection
print("\n[label/title content must not break the HTML]")

evil = '</div><script>document.title="PWNED"</script><div class="cap">'
rc, out, png = run(base([{"id": "r1", "part": "resistor", "x": 100, "y": 100, "label": evil}],
                        []), "inject_label")
check("HTML in a component label -> no crash", "Traceback" not in out, out[-160:])
check("  ...PNG still produced", png is not None and len(png) > 1000, f"rc={rc}")

rc, out, png = run(base([R("r1", 100, 100)], [], title='</h1><script>alert(1)</script>'), "inject_title")
check("HTML in the title -> no crash", "Traceback" not in out, out[-160:])

longlab = "X" * 4000
rc, out, png = run(base([{"id": "r1", "part": "resistor", "x": 100, "y": 100, "label": longlab}], []), "longlabel")
check("4000-char label -> no crash", "Traceback" not in out, out[-160:])

# ---------------------------------------------------------------- scale
print("\n[scale: does routing survive a big graph]")

comps = [R(f"r{i}", 60 + (i % 20) * 90, 60 + (i // 20) * 70) for i in range(60)]
wires = [{"from": [f"r{i}", "Pin 1"], "to": [f"r{i+1}", "Pin 0"], "color": "green"} for i in range(59)]
rc, out, png = run(base(comps, wires, width=2000, height=1200), "scale60", timeout=300)
check("60 parts / 59 wires -> renders", png is not None and len(png) > 5000, f"rc={rc} out={out[-120:]}")

# huge fan-out from one pin (star topology) — worst case for the anti-convergence router
comps = [R("hub", 900, 500)] + [R(f"n{i}", 80 + (i % 12) * 140, 80 + (i // 12) * 200) for i in range(36)]
wires = [{"from": ["hub", "Pin 0"], "to": [f"n{i}", "Pin 1"], "color": "blue"} for i in range(36)]
rc, out, png = run(base(comps, wires, width=2000, height=1200), "fanout36", timeout=300)
check("36-wire fan-out from ONE pin -> renders", png is not None and len(png) > 5000, f"rc={rc}")

# ---------------------------------------------------------------- regressions
print("\n[regressions: bugs already found must stay fixed]")

# 1. id-prefix collision (battery/button both wanted "b1"; pot/power both "p1")
sys.path.insert(0, str(HERE / "importers"))
import falstad  # noqa: E402
txt = "\n".join([
    "$ 1 0.000005 10 50 5 50",
    "R 0 0 -32 0 0 0 40 5 0 0 0.5",
    "172 0 100 0 150 0 5 0",     # voltage source -> battery ("b")
    "s 0 150 0 200 0 1 false",   # switch -> button  ("b")
    "g 0 200 0 232 0",
])
p = TMP / "collide.txt"; p.write_text(txt)
spec, errs = falstad.load(p)
ids = [c["id"] for c in spec["components"] if c.get("part")]
check("falstad: no duplicate component ids", len(ids) == len(set(ids)), f"ids={ids}")

# 2. parallel-render race (fixed filename) — render 4 DIFFERENT specs concurrently and verify
#    each PNG differs from the others (identical bytes would mean cross-contamination)
from concurrent.futures import ThreadPoolExecutor
def one(k):
    s = base([R("r1", 100, 100 + k * 40), R("r2", 500, 300)],
             [{"from": ["r1", "Pin 1"], "to": ["r2", "Pin 0"]}], title=f"race-{k}")
    return run(s, f"race{k}", timeout=300)[2]
with ThreadPoolExecutor(max_workers=4) as ex:
    pngs = list(ex.map(one, range(4)))
ok = all(p is not None for p in pngs) and len({bytes(p) for p in pngs if p}) == len([p for p in pngs if p])
check("parallel renders produce DISTINCT images (no race)", ok,
      f"{len({bytes(p) for p in pngs if p})} distinct of {len([p for p in pngs if p])}")

# 3. no leftover scratch html
leftovers = list(HERE.glob("_render_*.html")) + list(HERE.glob("_score_*.html"))
check("no leftover scratch HTML files", not leftovers, str(leftovers[:3]))

# 3b. catalog integrity (aliased artwork, duplicate parts, provenance, dead pin refs)
r = subprocess.run(["uv", "run", "python3", str(HERE / "lint_parts.py")],
                   capture_output=True, text=True, timeout=120)
check("parts catalog lint passes", r.returncode == 0, (r.stdout + r.stderr)[-200:])

# 4. every wire in the spec is actually drawn (no silent drops)
s = base([R("r1", 100, 100), R("r2", 500, 100), R("r3", 300, 400)],
         [{"from": ["r1", "Pin 1"], "to": ["r2", "Pin 0"]},
          {"from": ["r2", "Pin 1"], "to": ["r3", "Pin 0"]},
          {"from": ["r3", "Pin 1"], "to": ["r1", "Pin 0"]}])
rc, out, png = run(s, "nodrop")
check("3 wires requested -> 3 wires reported", "3 wires" in out, out.strip()[-120:])

# ---------------------------------------------------------------- summary
print("\n" + "=" * 72)
bad = [r for r in RESULTS if not r[1]]
print(f"{len(RESULTS) - len(bad)}/{len(RESULTS)} passed")
if bad:
    print("\nFAILURES / BUGS:")
    for n, _, d in bad:
        print(f"  - {n}\n      {d}")
print(f"\nartifacts: {TMP}")
sys.exit(1 if bad else 0)
