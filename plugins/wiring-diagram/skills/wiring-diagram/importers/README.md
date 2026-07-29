# Feeding cad-guy: netlist → sculpture

cad-guy (macbook1, `cad-lab/circuit_sculpture/`) turns a **3D netlist spec** into a build123d
STEP. Our job on this side is to produce that netlist. Two ways in, one format out:

```
  [import]  wokwi.py / falstad.py  ─┐
                                    ├─► gen.py wiring spec ─► to3d.py ─► 3D spec ─► cad-guy
  [author]  hand-write the JSON  ──┘        (netlist)                  (nets+seed)
```

The wiring spec is the same whether imported or hand-authored. `to3d.py` derives the nets
(union-find over the wires) and seeds a flat placement; **the nets are the correctness
contract**, placement is a starting point cad-guy nudges.

## Producing a netlist

- **Import (Wokwi):** `wokwi.py <diagram.json> [out.json]` → gen.py wiring spec. Refuses on any
  unmapped part/pin (never guesses). Wokwi = MCU + module builds; it has **no** 555/transistor/
  diode/cap, so it's not the discrete-freeform corpus.
- **Import (Falstad / CircuitJS):** `falstad.py <circuit.txt> [out.json]` → gen.py wiring spec.
  The discrete-analog corpus (555 astables, transistor multivibrators, flashers) — the
  sculpture-shaped circuits. Connectivity is coordinate-based (shared endpoints + `w` wires);
  transistor + 555 terminal geometry is transcribed from the CircuitJS source and regression-tested.
  Supported: `r c l w g R d`, LED `162`, transistor `t`, 555 `165`. Unmodeled types (e.g. pot `174`,
  which has computed posts) are loud-refused, never guessed. Corpus lives in `pfalstad/circuitjs1`
  (`public/circuits/*.txt`) or any exported CircuitJS circuit.
- **Author custom:** write the JSON by hand (copy `../examples/555-blink.json`). This is how the
  first 3 sculptures were made. Use the exact part + pin names below, then run `to3d.py`.

## Wiring spec format (author this)

```json
{
  "title": "...",
  "components": [
    { "id": "u1", "part": "ne555", "x": 460, "y": 320 },
    { "id": "r1", "part": "resistor", "x": 500, "y": 170, "label": "10k" },
    { "type": "bus", "id": "v5", "x1": 180, "x2": 1140, "y": 110, "label": "5V", "color": "red" }
  ],
  "wires": [
    { "from": ["u1", "Discharge"], "to": ["r1", "Pin 1"], "color": "green" },
    { "from": ["u1", "Vcc Supply Voltage"], "to": ["v5"], "color": "red" }
  ]
}
```
A wire endpoint is `[componentId, "Pin Name"]`, or `[busId]` to tie onto a rail. `x`/`y` are a
rough 2D layout (px); `to3d.py` scales them to mm.

## cad-guy part catalog — EXACT pin names (get these right, or the sculpture builds wrong)

| part | pins | notes |
|---|---|---|
| `ne555` | Ground · Trigger · Output · Reset · Control Voltage · Threshold · Discharge · Vcc Supply Voltage | |
| `resistor` | Pin 0 · Pin 1 | axial, body ~8mm |
| `led` | anode · cathode | put color in `label` ("LED red") — cad-guy tints from it |
| `diode` | anode · cathode | |
| `ecap` | + · - | |
| `cerc` | 0 · 1 | ceramic cap |
| `npn` | E · B · C | TO-92 |
| `pot` | leg1 · wiper · leg2 | |
| `button` | leg0 · leg1 | |
| `speaker` | pin1 · pin2 | |
| `power` | 5.0V · GND | rail pin name is dynamic now — any voltage name routes |
| `pico` | GP0–GP22 · GP26–GP28 · GND1–GND8 · RUN · 3V3 · 3V3_EN · ADC_VREF · VSYS · VBUS | keep other parts >15mm from its 51×21mm outline |
| `st7789` | VIN · 3V3 · GND · SCK · MISO · MOSI · TFT_CS · RST · DC · SD_CS · LITE | ~36×38mm, keep parts >20mm from center |

## Net naming = wire color (cad-guy ignores explicit color fields)

cad-guy colors by net name: name contains **gnd** → black; **v5 / vcc / 3v3 / vbus / vsys /
power** → red; everything else → bare copper. Name ground/power buses accordingly (`gnd`, `v5`).

## Layout rules

5–15 parts, spaced ≥10mm apart, flat XY (z=0). Keep the layout freeform/artistic — that's the
Bhoite spirit; cad-guy's router handles the wire geometry.
