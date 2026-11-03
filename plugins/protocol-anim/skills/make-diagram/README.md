# protocol-anim

Spec JSON -> one self-contained HTML page: isometric network view + sequence view, packets animated with `el.animate`, play/step/speed, light/dark. No dependencies.

```
node gen.mjs specs/serving.json > out/serving.html
```

URL params: `?theme=dark|light`, `?view=seq`, `?step=N` (freezes mid-flight at step N, for screenshots).

## Spec

```json
{ "title": "...", "subtitle": "...",
  "nodes": [{ "id": "api", "icon": "server", "label": "API", "sub": ":443", }],
  "steps": [{ "from": "web", "to": "api", "label": "POST /x", "color": "req|res|err|auth|<css>", "note": "...", "dur": 1100 }] }
```

No coordinates: nodes are auto-laid out in layers by first reach. Links come from steps. Under 600px wide the network view flips to vertical. Lint (stderr, exit 1) catches unreachable steps, unused nodes, long labels, unknown icons, links through nodes.

### `kind: "deps"` (before/after: who uses whose code)

```json
{ "kind": "deps", "title": "...", "subtitle": "...", "nodes": [...],
  "before": { "note": "...", "owns": { "web": ["chat rows"] }, "edges": [{ "from": "web", "to": "core", "kind": "uses|copies|drift", "ref": "file:line", "label": "..." }] },
  "after": { ... } }
```

Consumers sit above what they use. Plays removed edges -> ownership changes -> added edges. Tabs: Before / After. See `specs/deps-example.json`.
Icons: any file name in `vendor/isoflow/icons/` (block, cache, cloud, cronjob, cube, desktop, dns, firewall, function-module, laptop, loadbalancer, lock, mail, mobiledevice, queue, router, server, storage, switch-module, user, vm, ...).

## Icons

`vendor/isoflow/` = Isoflow isopack, MIT, Copyright 2023 Mark Mankarious, from github.com/markmanx/isopacks @ ab71751 (`collections/isoflow`).
Modified: `tools/vendor-isoflow.mjs` collapses every fill/stroke to 4 luminance tones (`--ink --shade --face --paper`) so they theme, and prefixes ids.

Sets considered:

| Set | License | Fit to the reference style |
|---|---|---|
| Isoflow isopack (picked) | MIT | Isometric infra icons, good coverage. Heavier, filled outlines than the reference's thin line art; recolor brings it to monochrome blue. |
| go-widgets/isoicons | BSD-3 / CC0 (aws) / Apache-2.0 (cloudnative) | Mostly PNG, mixed styles. Out. |
| Icons8 isometric, Roundicons, Envato | Commercial | Out. |
| SVGOwl isometric | Per pack, some attribution | Unverified. Out. |
