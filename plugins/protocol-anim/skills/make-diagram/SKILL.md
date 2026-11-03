---
name: make-diagram
description: Animated isometric diagram of THIS codebase, generated from a JSON spec - either one request's runtime flow (network view + sequence view, packets flying hop by hop) or a before/after of who uses whose code (deps). Use when the user asks to "make a diagram", "architecture diagram", "sequence diagram", "show how a request flows", "diagram the refactor", "before/after of who imports what", or runs /make-diagram. Not for feature lists, timelines, roadmaps or org charts.
argument-hint: [what to show, e.g. "user sends a chat message" or "before/after of the chat refactor"]
---

`SKILL_DIR` below = this skill's base directory (shown when the skill loads). Needs `node` (18+) and Chrome/Chromium (set `CHROME=/path` if it isn't on PATH).


Make a protocol-anim diagram of: $ARGUMENTS (empty = the single most important request path in this project).

HARD RULES:
- The ONLY way to produce output is `node "$SKILL_DIR"/gen.mjs`. Never write HTML, SVG, CSS or a page yourself. If the generator can't express something, say so and stop.
- Never write coordinates. The generator lays out the nodes.
- Pick ONE kind:
  - `flow` = one request's lifecycle at RUNTIME: who calls whom over the network, and the answer coming back.
  - `deps` = who USES / IMPORTS / COPIES whose CODE, before vs after a change (refactor, extraction, migration).
  - Feature lists, timelines, roadmaps, org charts fit neither. Reply in one line that it doesn't fit and stop.
- Every node, step and edge must map to code you read. If you can't find it, leave it out. If the argument names something you can't find, say so and stop.

FLOW (kind omitted or "flow"):
1. Trace the real flow. Find the entry point (UI handler, CLI, cron) and follow the actual calls: HTTP routes, SDK clients, queue publishes, DB queries, external APIs. Note `file:line` for each hop.
2. One-sentence story: "<actor> does <action>; it goes A -> B -> C and the answer comes back." -> `title` (short) + `subtitle` (the path).
3. Write `docs/diagrams/<slug>.json`:
   - `nodes` (3-8): one per real process or service the request crosses. A library or function is not a node; a separate process, service, DB, queue or third-party API is. `label` <=16 chars, `sub` <=22 chars (port, route, or what it is).
   - `icon`: user/laptop/desktop/mobiledevice = actors; loadbalancer = gateway/proxy/router; server = app/API; function-module = serverless/worker; firewall or lock = auth/tunnel; storage = DB; cache; queue; cloud = third-party API; dns; mail; vm; cronjob. Others: `ls $SKILL_DIR/vendor/isoflow/icons/`.
   - `steps` (6-16) in time order, each one network hop. A step must start at a node an earlier step reached. `label` <=24 chars, the literal thing on the wire (`POST /api/chat`, `SELECT messages`, `SSE tokens`). `note` = one plain sentence, cite `file.ts` where useful. `color`: `req` outbound, `res` coming back, `auth` tokens/sessions, `err` failure path. Responses follow the real return path.

DEPS (`"kind": "deps"`):
1. Find the real before and after. After = the current code. Before = `git log` / `git show <sha>` / the old branch, or the files as they were. For every edge, find the actual import, package.json dependency, copy script or drift check, and note `file:line`.
2. `title` = the change in a few words; `subtitle` = one sentence of what moved where.
3. Write `docs/diagrams/<slug>.json`:
   - `nodes` (2-12): apps and packages (one per app, package or repo, NOT per file). `icon`: desktop = web app, mobiledevice = mobile app, laptop = separate/partner repo, package-module = shared package, server = backend.
   - `before` / `after`, each: `note` (<=140 chars, one plain sentence), `owns` (`{ nodeId: [up to 4 items, <=24 chars each] }`, what code lives there), `edges` (`{ from, to, kind, ref, label? }`). `from` USES/COPIES `to`, so arrows point at the code's owner. `kind`: `uses` = imports it, `copies` = vendored copy kept in sync, `drift` = a stale copy that diverged. `ref` = the `file:line` that proves the edge (REQUIRED). `label` <=18 chars, optional.
   - The generator animates removed edges -> ownership moves -> added edges. Before and after must differ.

BOTH, then:
4. Run `node "$SKILL_DIR"/gen.mjs docs/diagrams/<slug>.json > docs/diagrams/<slug>.html`. A `lint:` error says exactly what to fix. Fix the spec and rerun until it prints `ok:`.
5. Run `$SKILL_DIR/shot.sh docs/diagrams/<slug>.html`, then Read every PNG it prints. Check: no overlapping labels, no orphan or duplicate-looking nodes, and each note makes sense to someone who hasn't seen the code. Fix the spec and repeat 4-5 if anything is off.
6. Open `docs/diagrams/<slug>.html` in the browser (`xdg-open` on Linux, `open` on macOS).
7. Reply with: the `ok:` line, the html path, and one line per node (flow) or per edge (deps): `label - file:line`. Nothing else.

FLOW EXAMPLE (SKILL_DIR/specs/serving.json):
```json
{
  "title": "DeepSeek serving path",
  "subtitle": "pi -> router -> IAP tunnel -> on-box Bifrost :8080 -> SGLang :8000",
  "nodes": [
    { "id": "pi", "icon": "laptop", "label": "pi", "sub": "coding agent" },
    { "id": "router", "icon": "router", "label": "router", "sub": "picks profile" },
    { "id": "iap", "icon": "firewall", "label": "IAP tunnel", "sub": "self-signed JWT" },
    { "id": "bifrost", "icon": "loadbalancer", "label": "Bifrost", "sub": ":8080" },
    { "id": "s0", "icon": "server", "label": "SGLang", "sub": ":8000 flash" }
  ],
  "steps": [
    { "from": "pi", "to": "router", "label": "POST /v1/messages", "note": "pi sends an Anthropic-shaped request." },
    { "from": "router", "to": "iap", "label": "+ IAP JWT", "color": "auth", "note": "router signs a JWT and opens the IAP tunnel." },
    { "from": "iap", "to": "bifrost", "label": "tunnel :8080", "note": "IAP verifies the token and forwards to Bifrost." },
    { "from": "bifrost", "to": "s0", "label": "deepseek-v4-flash", "note": "Bifrost maps the model name to the :8000 slot." },
    { "from": "s0", "to": "bifrost", "label": "SSE tokens", "color": "res", "note": "SGLang streams tokens back." },
    { "from": "bifrost", "to": "iap", "label": "SSE", "color": "res" },
    { "from": "iap", "to": "router", "label": "SSE", "color": "res" },
    { "from": "router", "to": "pi", "label": "200 stream", "color": "res", "note": "pi renders the stream." }
  ]
}
```

DEPS EXAMPLE (SKILL_DIR/specs/deps-example.json; real specs put `file:line` in every `ref`):
```json
{
  "kind": "deps",
  "title": "Shared chat core",
  "subtitle": "Each app had its own chat parts; now one core package, web owns the UI, partner copies it.",
  "nodes": [
    { "id": "partner", "icon": "laptop", "label": "Partner app", "sub": "separate repo" },
    { "id": "web", "icon": "desktop", "label": "Web", "sub": "apps/web" },
    { "id": "mobile", "icon": "mobiledevice", "label": "Mobile", "sub": "apps/mobile" },
    { "id": "core", "icon": "package-module", "label": "core", "sub": "packages/core" }
  ],
  "before": {
    "note": "Each app had its own chat row format and bubble; the partner's copy had drifted.",
    "owns": { "web": ["chat rows", "bubble"], "mobile": ["chat rows", "bubble"], "partner": ["chat rows (old)"] },
    "edges": [ { "from": "partner", "to": "web", "kind": "drift", "ref": "partner/src/chat/Row.tsx:1" } ]
  },
  "after": {
    "note": "core owns the chat model; web owns the screen parts; partner copies them under a drift check.",
    "owns": { "core": ["chat model", "history"], "web": ["renderer registry", "bubble"], "partner": ["own rows only"] },
    "edges": [
      { "from": "web", "to": "core", "kind": "uses", "ref": "apps/web/package.json:14" },
      { "from": "mobile", "to": "core", "kind": "uses", "ref": "apps/mobile/package.json:12" },
      { "from": "partner", "to": "web", "kind": "copies", "label": "copies + check", "ref": "partner/scripts/sync-chat.sh:3" }
    ]
  }
}
```
