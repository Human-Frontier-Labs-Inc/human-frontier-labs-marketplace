// spec.json -> self-contained animated HTML. Zero deps.
//   kind "flow" (default): one request's lifecycle, network + sequence views, packets hop node to node.
//   kind "deps": who uses/copies whose code, before -> after; nodes fixed, arrows morph.
// usage: node gen.mjs spec.json > out.html      (prints "ok: ..." or "lint: ..." to stderr)
import { readFileSync, readdirSync } from 'node:fs';

const spec = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const iconDir = new URL('./vendor/isoflow/icons/', import.meta.url).pathname;
const ICONS = readdirSync(iconDir).map(f => f.replace('.svg', ''));
const fail = m => { process.stderr.write(`lint: ${m}\n`); process.exit(1); };
const kind = spec.kind || 'flow';
if (!['flow', 'deps'].includes(kind)) fail(`kind must be "flow" or "deps", got "${kind}"`);

// ---- shared node lint ----
const nodes = spec.nodes;
if (!spec.title) fail('missing "title"');
if (!Array.isArray(nodes) || nodes.length < 2 || nodes.length > (kind === 'flow' ? 10 : 12)) fail(`need 2-${kind === 'flow' ? 10 : 12} nodes, got ${nodes?.length}. Merge minor components or split the diagram.`);
const byId = {};
for (const n of nodes) {
  if (!/^[a-z0-9_-]+$/i.test(n.id || '')) fail(`node id "${n.id}" must be a simple word`);
  if (byId[n.id]) fail(`duplicate node id "${n.id}"`);
  if (!n.label) fail(`node "${n.id}" has no label`);
  if (n.label.length > 16) fail(`node "${n.id}" label "${n.label}" is over 16 chars; put detail in "sub"`);
  if (n.sub && n.sub.length > 22) fail(`node "${n.id}" sub "${n.sub}" is over 22 chars`);
  if (!ICONS.includes(n.icon)) fail(`node "${n.id}": no icon "${n.icon}". Pick one of: ${ICONS.join(' ')}`);
  byId[n.id] = n;
}
const textW = n => Math.max(n.label.length * 8.2, (n.sub || '').length * 6.9, ...(n.ownsMax || []).map(s => s.length * 6.9));
// a straight segment drawn through another node reads as a relationship that isn't there
function throughCheck(segs, P, hint) {
  for (const [a, b, A, B] of segs) {
    const d = [B[0] - A[0], B[1] - A[1]];
    for (const n of nodes) {
      if (n.id === a || n.id === b) continue;
      const p = P(n), t = ((p[0] - A[0]) * d[0] + (p[1] - A[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2);
      if (t > 0 && t < 1 && Math.hypot(A[0] + t * d[0] - p[0], A[1] + t * d[1] - p[1]) < 60) fail(`link ${a} <-> ${b} passes through "${n.id}". ${hint(n)}`);
    }
  }
}

let data, summary;
if (kind === 'flow') {
  const { steps } = spec;
  if (!Array.isArray(steps) || steps.length < 4 || steps.length > 20) fail(`need 4-20 steps, got ${steps?.length}. Show one request lifecycle per diagram.`);
  const reached = new Set([steps[0].from]);
  steps.forEach((s, k) => {
    const at = `step ${k + 1} ("${s.label}")`;
    for (const f of ['from', 'to']) if (!byId[s[f]]) fail(`${at}: unknown node "${s[f]}"`);
    if (s.from === s.to) fail(`${at}: from and to are both "${s.from}"; internal work goes in a note`);
    if (!s.label || s.label.length > 24) fail(`${at}: label must be 1-24 chars; move detail to "note"`);
    if (!reached.has(s.from)) fail(`${at}: starts at "${s.from}" but nothing has reached it yet. Every step must start where an earlier step ended (or at "${steps[0].from}").`);
    if (s.color && !/^(req|res|err|auth)$/.test(s.color)) fail(`${at}: color must be req|res|err|auth`);
    reached.add(s.to);
  });
  const unused = nodes.filter(n => !reached.has(n.id));
  if (unused.length) fail(`nodes never touched by a step: ${unused.map(n => n.id).join(', ')}. Remove them or add the hops.`);
  if (!steps.some(s => s.color === 'res')) fail('no "res" step. Show the response coming back.');
  // layout: layer = BFS depth from the origin, siblings stacked
  const adj = {};
  for (const s of steps) { (adj[s.from] ||= new Set()).add(s.to); (adj[s.to] ||= new Set()).add(s.from); }
  const depth = { [steps[0].from]: 0 }, q = [steps[0].from];
  while (q.length) { const a = q.shift(); for (const b of adj[a]) if (depth[b] == null) { depth[b] = depth[a] + 1; q.push(b); } }
  const first = id => steps.findIndex(s => s.from === id || s.to === id);
  const layers = [];
  for (const n of [...nodes].sort((a, b) => first(a.id) - first(b.id))) (layers[depth[n.id]] ||= []).push(n);
  // ponytail: siblings ordered by first appearance, no crossing minimisation; set "L"/"S" on a node by hand if one tangles
  layers.forEach((ns, L) => ns.forEach((n, j) => { n.L ??= L; n.S ??= j - (ns.length - 1) / 2; }));
  const widest = Math.max(...nodes.map(textW));
  const UX = Math.max(190, Math.ceil(widest + 56)), UY = 190, CW = Math.max(134, Math.ceil(widest + 28));
  const links = [...new Set(steps.map(s => [s.from, s.to].sort().join('|')))].map(k => k.split('|'));
  const P = n => [n.L * UX, n.S * UY];
  throughCheck(links.map(([a, b]) => [a, b, P(byId[a]), P(byId[b])]), P, n => `Route those steps through "${n.id}", or set "S" on a node to move it off the line.`);
  data = { UX, UY, CW, links, steps };
  summary = `${nodes.length} nodes, ${steps.length} steps, ${layers.length} layers`;
} else {
  const KINDS = ['uses', 'copies', 'drift'];
  const st = {};
  for (const name of ['before', 'after']) {
    const s = spec[name];
    if (!s || !Array.isArray(s.edges)) fail(`missing "${name}": { note, edges: [...], owns: {...} }`);
    if (!s.note || s.note.length > 140) fail(`"${name}.note" must be one sentence, 1-140 chars: what was true ${name === 'before' ? 'before' : 'after'} the change`);
    const seen = new Set();
    s.edges.forEach((e, k) => {
      const at = `${name}.edges[${k}] (${e.from} -> ${e.to})`;
      for (const f of ['from', 'to']) if (!byId[e[f]]) fail(`${at}: unknown node "${e[f]}"`);
      if (e.from === e.to) fail(`${at}: an edge needs two different nodes`);
      if (!KINDS.includes(e.kind)) fail(`${at}: kind must be ${KINDS.join('|')} ("from" uses/copies "to"; drift = a stale copy of "to")`);
      if (!e.ref) fail(`${at}: missing "ref", the import line or check that proves this edge (file:line)`);
      if (e.label && e.label.length > 18) fail(`${at}: label over 18 chars`);
      const key = `${e.from}|${e.to}|${e.kind}`;
      if (seen.has(key)) fail(`${at}: duplicate edge`);
      seen.add(key);
    });
    const owns = s.owns || {};
    for (const [id, list] of Object.entries(owns)) {
      if (!byId[id]) fail(`${name}.owns: unknown node "${id}"`);
      if (!Array.isArray(list) || list.length > 4 || list.some(x => typeof x !== 'string' || !x || x.length > 24)) fail(`${name}.owns.${id}: 0-4 strings, each 1-24 chars`);
    }
    st[name] = { note: s.note, edges: s.edges, owns };
  }
  const key = e => `${e.from}|${e.to}|${e.kind}`;
  const bk = new Set(st.before.edges.map(key)), ak = new Set(st.after.edges.map(key));
  const removed = st.before.edges.filter(e => !ak.has(key(e))), added = st.after.edges.filter(e => !bk.has(key(e)));
  const ownsChanged = nodes.filter(n => JSON.stringify(st.before.owns[n.id] || []) !== JSON.stringify(st.after.owns[n.id] || [])).map(n => n.id);
  if (!removed.length && !added.length && !ownsChanged.length) fail('before and after are identical. A deps diagram must show a change.');
  const touched = new Set([...st.before.edges, ...st.after.edges].flatMap(e => [e.from, e.to]).concat(Object.keys(st.before.owns), Object.keys(st.after.owns)));
  const unused = nodes.filter(n => !touched.has(n.id));
  if (unused.length) fail(`nodes with no edges and no owns in either state: ${unused.map(n => n.id).join(', ')}. Remove them.`);
  // layout: height = longest path down to a leaf package; consumers on top, shared code at the bottom
  const out = {};
  for (const e of [...st.before.edges, ...st.after.edges]) (out[e.from] ||= new Set()).add(e.to);
  const h = {}, onPath = new Set();
  const height = id => {
    if (h[id] != null) return h[id];
    if (onPath.has(id)) fail(`dependency cycle through "${id}". A deps diagram must flow one way; drop the back edge or split the diagram.`);
    onPath.add(id);
    h[id] = Math.max(0, ...[...(out[id] || [])].map(t => height(t) + 1));
    onPath.delete(id);
    return h[id];
  };
  nodes.forEach(n => height(n.id));
  const top = Math.max(...Object.values(h)), layers = [];
  for (const n of nodes) (layers[top - h[n.id]] ||= []).push(n);
  // ponytail: siblings keep spec order, no crossing minimisation; set "L"/"S" on a node by hand if one tangles
  layers.forEach((ns, L) => ns.forEach((n, j) => { n.L ??= L; n.S ??= j - (ns.length - 1) / 2; }));
  for (const n of nodes) n.ownsMax = [...(st.before.owns[n.id] || []), ...(st.after.owns[n.id] || [])];
  const maxOwns = Math.max(0, ...nodes.map(n => Math.max((st.before.owns[n.id] || []).length, (st.after.owns[n.id] || []).length)));
  const UX = Math.max(200, Math.ceil(Math.max(...nodes.map(textW)) + 60)), UY = 96 + 44 + 15 * maxOwns + 84;
  const P = n => [n.S * UX, n.L * UY];
  const all = [...st.before.edges, ...st.after.edges];
  throughCheck(all.map(e => [e.from, e.to, P(byId[e.from]), P(byId[e.to])]), P, n => `Set "S" on "${n.id}" (its slot in the row, e.g. 1.5) to move it out of the way.`);
  const stepsOut = [];
  if (removed.length) stepsOut.push({ t: 'del', edges: removed.map(key), note: removed.map(e => e.note || `${byId[e.from].label} ${e.kind === 'drift' ? 'stops keeping a drifted copy of' : 'stops ' + (e.kind === 'uses' ? 'using' : 'copying')} ${byId[e.to].label}`).join('. ') + '.' });
  if (ownsChanged.length) stepsOut.push({ t: 'owns', nodes: ownsChanged, note: spec.ownsNote || ownsChanged.map(id => { const b = st.before.owns[id] || [], a = st.after.owns[id] || [], gain = a.filter(x => !b.includes(x)), drop = b.filter(x => !a.includes(x)); return byId[id].label + [gain.length && ` gains ${gain.join(', ')}`, drop.length && ` drops ${drop.join(', ')}`].filter(Boolean).join(';'); }).join('. ') + '.' });
  for (const e of added) stepsOut.push({ t: 'add', edge: key(e), note: e.note || `${byId[e.from].label} ${e.kind === 'uses' ? 'uses' : e.kind === 'copies' ? 'copies' : 'keeps a drifted copy of'} ${byId[e.to].label}.` });
  data = { UX, UY, before: st.before, after: st.after, steps: stepsOut, edges: [...new Map(all.map(e => [key(e), e])).values()].map(e => ({ ...e, lb: (st.before.edges.find(b => key(b) === key(e)) || e).label })) };
  summary = `${nodes.length} nodes, ${removed.length} removed / ${added.length} added edges, ${ownsChanged.length} ownership changes, ${layers.length} layers`;
}

const symbols = [...new Set(nodes.map(n => n.icon))].map(name =>
  readFileSync(`${iconDir}${name}.svg`, 'utf8').replace(/<svg[^>]*viewBox="([^"]+)"[^>]*>/, `<symbol id="i-${name}" viewBox="$1">`).replace(/<\/svg>\s*$/, '</symbol>')).join('\n');
const esc = s => String(s).replace(/[&<>"]/g, c => `&#${c.charCodeAt(0)};`);
const S = { kind, title: spec.title, nodes: nodes.map(({ id, icon, label, sub, L, S }) => ({ id, icon, label, sub, L, S })), ...data };
process.stderr.write(`ok: ${kind}: ${summary}\n`);

const tabs = kind === 'flow' ? '<button data-v="net" aria-pressed="true">Network</button><button data-v="seq" aria-pressed="false">Sequence</button>'
  : '<button data-v="before" aria-pressed="true">Before</button><button data-v="after" aria-pressed="false">After</button>';
const views = kind === 'flow' ? '<section class="view" id="net"></section><section class="view" id="seq" hidden></section>'
  : '<section class="view" id="net"></section><div class="legend"><span><i class="lg uses"></i>uses</span><span><i class="lg copies"></i>copies</span><span><i class="lg drift"></i>drifted copy</span></div>';

process.stdout.write(`<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>${esc(spec.title)}</title>
<style>
:root{--bg:#f7f8fc;--paper:#fff;--ink:#1a3a9c;--shade:#7d93d1;--face:#dde5f8;--text:#13204a;--muted:#6b7398;--rule:#c9d3ef;--grid:#dfe5f4;
--req:#1a3a9c;--res:#0e8a5f;--err:#c2410c;--auth:#7c3aed;color-scheme:light}
:root[data-theme=dark]{--bg:#0a0f1e;--paper:#111a33;--ink:#93b2ff;--shade:#4562b5;--face:#1c2a55;--text:#e2e8ff;--muted:#8a94bd;--rule:#26345f;--grid:#1e2a50;
--req:#93b2ff;--res:#4fd1a1;--err:#fb923c;--auth:#c4a5ff;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font:13px/1.4 Iosevka,"Iosevka Term","JetBrains Mono",ui-monospace,Menlo,monospace}
header{display:flex;flex-wrap:wrap;gap:8px 16px;align-items:baseline;padding:16px 16px 8px;max-width:1200px;margin:0 auto}
h1{font-size:15px;margin:0;letter-spacing:.04em;text-transform:uppercase}
header p{margin:0;color:var(--muted);flex:1 1 220px}
button,select{font:inherit;color:var(--text);background:var(--paper);border:1px solid var(--rule);border-radius:4px;padding:6px 10px;cursor:pointer}
button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.tabs{display:flex;gap:4px;padding:0 16px;max-width:1200px;margin:0 auto}
.tabs button{text-transform:uppercase;letter-spacing:.08em;font-size:11px}
main{padding:8px 16px;max-width:1200px;margin:0 auto}
.view{background:radial-gradient(circle,var(--grid) 1.1px,transparent 1.5px) 0 0/24px 13.86px,radial-gradient(circle,var(--grid) 1.1px,transparent 1.5px) 12px 6.93px/24px 13.86px,var(--paper);border:1px solid var(--rule);border-radius:6px;overflow-x:auto}
.view[hidden]{display:none}
svg.stage{display:block;width:100%;height:auto}
#net svg.stage{max-height:${kind === 'flow' ? '70vh' : 'calc(100vh - 250px)'}}#net svg.stage.v{max-height:none}
#seq svg.stage{min-width:${nodes.length * 112}px;max-width:${nodes.length * 230}px;margin:0 auto}
.lbl{fill:var(--text);font-weight:700;font-size:13px;transition:fill .25s}.sub{fill:var(--muted);font-size:11px}
.own{fill:var(--text);font-size:12px;font-weight:600}.own tspan.b{fill:var(--shade)}
.node use{transition:transform .25s}.node.hot use{transform:translateY(-5px)}.node.hot .lbl{fill:var(--ink)}
.link{stroke:var(--rule);stroke-width:1.5;stroke-dasharray:5 5;fill:none}
.link.on{stroke:var(--ink);stroke-width:2;animation:march .6s linear infinite}
@keyframes march{to{stroke-dashoffset:-10}}
.edge path{fill:none;stroke-width:1.8}.edge.uses path{stroke:var(--ink)}.edge.copies path{stroke:var(--ink);stroke-dasharray:6 5}
.edge.drift path{stroke:var(--err);stroke-dasharray:3 4}.edge text{font-size:10.5px;fill:var(--muted)}.edge.drift text{fill:var(--err)}
.edge.dying path{stroke:var(--err)}
.legend{display:flex;gap:16px;flex-wrap:wrap;padding:8px 2px 0;color:var(--muted);font-size:11px}
.lg{display:inline-block;width:26px;height:0;border-top:2px solid var(--ink);vertical-align:middle;margin-right:6px}.lg.copies{border-top-style:dashed}.lg.drift{border-top:2px dotted var(--err)}
.life{stroke:var(--rule);stroke-dasharray:3 4}
.row{opacity:.14;transition:opacity .3s}.row.seen{opacity:1}.row.cur text{font-weight:700}
.row text{fill:var(--text);font-size:11px}
.pkt text{fill:var(--paper);font-size:10.5px;font-weight:700}
.bar{position:sticky;bottom:0;z-index:1;background:var(--bg);display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:12px 16px;max-width:1200px;margin:0 auto}
#count{color:var(--muted);min-width:5ch}
#note{padding:0 16px 24px;max-width:1200px;margin:0 auto;min-height:3em;color:var(--muted)}
#note b{color:var(--text)}
@media (prefers-reduced-motion:reduce){.link.on{animation:none}.node use{transition:none}}
</style></head><body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true">${symbols}</svg>
<header><h1>${esc(spec.title)}</h1><p>${esc(spec.subtitle || '')}</p><button id="theme" aria-label="Toggle theme">theme</button></header>
<nav class="tabs">${tabs}</nav>
<main>${views}</main>
<div class="bar"><button id="reset">reset</button><button id="prev">prev</button><button id="play">play</button><button id="next">next</button>
<select id="speed" aria-label="Speed"><option value=".5">0.5x</option><option value="1" selected>1x</option><option value="2">2x</option><option value="4">4x</option></select><span id="count"></span></div>
<div id="note" aria-live="polite"></div>
<script>
const S=${JSON.stringify(S)};
const NS='http://www.w3.org/2000/svg',$=q=>document.querySelector(q),ICON=96;
const el=(tag,attrs={},parent)=>{const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);parent&&parent.append(e);return e};
const col=c=>'var(--'+(c||'req')+')',esc=t=>String(t).replace(/</g,'&lt;');
let i=-1,playing=false,anims=[],speed=1,vertical,net,pos={},nodeEl={};
// ponytail: finished can stall when no frame is scheduled (seen headless); a timer of the same length backs it up
const track=an=>{an.playbackRate=speed;anims.push(an);const t=an.effect.getTiming();return Promise.race([an.finished.catch(()=>{}),new Promise(r=>setTimeout(r,(t.duration+(t.delay||0))/speed+60))])};
function pill(parent,text,color){const g=el('g',{class:'pkt'},parent);const w=text.length*6.6+14;
  el('rect',{x:-w/2,y:-9,width:w,height:18,rx:4,fill:col(color)},g);el('text',{'text-anchor':'middle',y:4},g).textContent=text;g.style.opacity=0;return g}
function flyPts(g,pts,dur){g.style.opacity=1;const o={duration:dur,easing:'cubic-bezier(.45,0,.55,1)',fill:'forwards'};
  track(g.animate([{opacity:0},{opacity:1,offset:.1},{opacity:1,offset:.9},{opacity:0}],{duration:dur,fill:'forwards'}));
  return track(g.animate(pts.map(p=>({transform:\`translate(\${p[0]}px,\${p[1]}px)\`})),o))}
const fly=(g,a,b,dur)=>flyPts(g,[a,b],dur);
function stage(host,x0,y0,w,h,label){const s=el('svg',{class:vertical?'stage v':'stage',viewBox:\`\${x0} \${y0} \${w} \${h}\`,role:'img','aria-label':S.title+' '+label},host);
  el('defs',{},s).innerHTML='<marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker>';return s}
function drawNode(parent,n,x,y){const g=nodeEl[n.id]=el('g',{class:'node'},parent);
  el('ellipse',{cx:x,cy:y+6,rx:ICON*.52,ry:ICON*.4,fill:'var(--paper)'},g);
  el('use',{href:'#i-'+n.icon,x:x-ICON/2,y:y-ICON/2,width:ICON,height:ICON},g);
  el('text',{class:'lbl',x,y:y+ICON/2+16,'text-anchor':'middle'},g).textContent=n.label;
  if(n.sub)el('text',{class:'sub',x,y:y+ICON/2+31,'text-anchor':'middle'},g).textContent=n.sub;return g}
${kind === 'flow' ? FLOW() : DEPS()}
async function play(){if(playing){playing=false;setPlay();return}playing=true;setPlay();if(i>=N-1)go(-1);
  while(playing&&i<N-1){await go(i+1);await new Promise(r=>setTimeout(r,(S.kind==='deps'?600:250)/speed))}playing=false;setPlay()}
const setPlay=()=>$('#play').textContent=playing?'pause':'play';
const pause=()=>{playing=false;setPlay()};
$('#play').onclick=play;$('#next').onclick=()=>{pause();go(i+1)};$('#prev').onclick=()=>{pause();go(i-1)};$('#reset').onclick=()=>{pause();go(-1)};
addEventListener('keydown',e=>{if(e.target.tagName==='SELECT')return;if(e.key===' '){e.preventDefault();play()}else if(e.key==='ArrowRight')$('#next').click();else if(e.key==='ArrowLeft')$('#prev').click()});
$('#speed').onchange=e=>{speed=+e.target.value;anims.forEach(a=>a.playbackRate=speed)};
const root=document.documentElement,q=new URLSearchParams(location.search);
root.dataset.theme=q.get('theme')||(matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light');
$('#theme').onclick=()=>{const f=()=>root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';document.startViewTransition?document.startViewTransition(f):f()};
draw();render();addEventListener('resize',()=>{if(($('main').clientWidth<640)!==vertical){pause();stop();draw();render()}});
if(q.get('view'))document.querySelector('[data-v='+q.get('view')+']')?.click();
if(q.has('step')){const k=+q.get('step');go(k);anims.forEach(a=>{a.pause();a.currentTime=a.effect.getTiming().duration*.5})}
</script></body></html>
`);

function FLOW() { return `
const N=S.steps.length,CW=S.CW,HEAD=118,RH=46;let seq,colX={};
function drawNet(){const host=$('#net');host.textContent='';vertical=$('main').clientWidth<640;
  for(const n of S.nodes)pos[n.id]=vertical?[n.S*S.UX,n.L*170]:[n.L*S.UX,n.S*S.UY];
  const xs=Object.values(pos).map(p=>p[0]),ys=Object.values(pos).map(p=>p[1]);
  const x0=Math.min(...xs)-S.UX/2,y0=Math.min(...ys)-ICON/2-30;
  net=stage(host,x0,y0,Math.max(...xs)+S.UX/2-x0,Math.max(...ys)+ICON/2+56-y0,'network view');
  net.linkEls={};for(const [a,b] of S.links)net.linkEls[a+'|'+b]=el('path',{class:'link',d:\`M\${pos[a]} L\${pos[b]}\`},net);
  for(const n of S.nodes)drawNode(net,n,...pos[n.id]);
  net.pkt=el('g',{},net)}
function drawSeq(){const host=$('#seq');host.textContent='';const order=[...S.nodes].sort((a,b)=>a.L-b.L||a.S-b.S),W=order.length*CW,H=HEAD+N*RH+24;
  seq=el('svg',{class:'stage',viewBox:\`0 0 \${W} \${H}\`,role:'img','aria-label':S.title+' sequence view'},host);
  el('defs',{},seq).innerHTML='<marker id="ah2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="context-stroke"/></marker>';
  order.forEach((nd,k)=>{const x=colX[nd.id]=k*CW+CW/2;el('line',{class:'life',x1:x,x2:x,y1:HEAD-6,y2:H-8},seq);
    el('use',{href:'#i-'+nd.icon,x:x-30,y:6,width:60,height:60},seq);
    el('text',{class:'lbl',x,y:84,'text-anchor':'middle'},seq).textContent=nd.label;
    if(nd.sub)el('text',{class:'sub',x,y:99,'text-anchor':'middle'},seq).textContent=nd.sub});
  seq.rows=S.steps.map((s,k)=>{const y=HEAD+k*RH+RH/2+6,a=colX[s.from],b=colX[s.to],g=el('g',{class:'row'},seq);
    el('line',{x1:a,x2:b+(b>a?-3:3),y1:y,y2:y,stroke:col(s.color),'stroke-width':1.5,'marker-end':'url(#ah2)','stroke-dasharray':s.color==='res'?'5 4':''},g);
    el('text',{x:(a+b)/2,y:y-14,'text-anchor':'middle'},g).textContent=(k+1)+'. '+s.label;g.y=y;return g});
  seq.pkt=el('g',{},seq)}
function draw(){drawNet();drawSeq()}
const linkOf=s=>net.linkEls[[s.from,s.to].sort().join('|')];
function render(){for(const l of Object.values(net.linkEls))l.classList.remove('on');for(const g of Object.values(nodeEl))g.classList.remove('hot');
  seq.rows.forEach((r,k)=>{r.classList.toggle('seen',k<=i);r.classList.toggle('cur',k===i)});
  $('#count').textContent=(i+1)+'/'+N;const s=S.steps[i];
  $('#note').innerHTML=s?'<b>'+(i+1)+'. '+esc(s.label)+'</b>'+(s.note?' &mdash; '+esc(s.note):''):'Press play, or use the arrow keys.'}
function stop(){anims.forEach(a=>a.cancel());anims=[];net.pkt.textContent='';seq.pkt.textContent=''}
function go(k){stop();i=Math.max(-1,Math.min(N-1,k));render();if(i<0)return Promise.resolve();
  const s=S.steps[i],dur=s.dur||1100,l=linkOf(s);l.classList.add('on');nodeEl[s.from].classList.add('hot');nodeEl[s.to].classList.add('hot');
  return Promise.all([fly(pill(net.pkt,s.label,s.color),pos[s.from],pos[s.to],dur),
    fly(pill(seq.pkt,s.label,s.color),[colX[s.from],seq.rows[i].y],[colX[s.to],seq.rows[i].y],dur)]).then(()=>l.classList.remove('on'))}
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{document.querySelectorAll('.tabs button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  $('#net').hidden=b.dataset.v!=='net';$('#seq').hidden=b.dataset.v!=='seq'});
`; }

function DEPS() { return `
const N=S.steps.length,key=e=>e.from+'|'+e.to+'|'+e.kind;let edgeEl={},ownEl={};
const ownsAt=(id,k)=>((k>=S.steps.findIndex(s=>s.t==='owns')&&S.steps.some(s=>s.t==='owns'))?S.after:S.before).owns[id]||[];
function visibleAt(k){const v=new Set(S.before.edges.map(key));S.steps.forEach((s,j)=>{if(j>k)return;if(s.t==='del')s.edges.forEach(e=>v.delete(e));if(s.t==='add')v.add(s.edge)});return v}
function box(n){const [x,y]=pos[n.id],h=Math.max((S.before.owns[n.id]||[]).length,(S.after.owns[n.id]||[]).length);return {top:y-ICON/2-6,bot:y+ICON/2+(n.sub?40:26)+h*15,x,y}}
function draw(){const host=$('#net');host.textContent='';vertical=false;edgeEl={};
  for(const n of S.nodes)pos[n.id]=[n.S*S.UX,n.L*S.UY];
  const xs=Object.values(pos).map(p=>p[0]),ys=Object.values(pos).map(p=>p[1]),maxOwn=Math.max(0,...S.nodes.map(n=>Math.max((S.before.owns[n.id]||[]).length,(S.after.owns[n.id]||[]).length)));
  const x0=Math.min(...xs)-S.UX/2,y0=Math.min(...ys)-ICON/2-24;
  net=stage(host,x0,y0,Math.max(...xs)+S.UX/2-x0,Math.max(...ys)+ICON/2+56+maxOwn*15-y0,'dependency view');
  const byId=Object.fromEntries(S.nodes.map(n=>[n.id,n]));
  for(const e of S.edges){const a=box(byId[e.from]),b=box(byId[e.to]);let p0,p1,d;
    if(Math.abs(a.y-b.y)<1){const s=Math.sign(b.x-a.x);p0=[a.x+s*(ICON/2+6),a.y];p1=[b.x-s*(ICON/2+6),b.y];d=\`M\${p0} L\${p1}\`}
    else{const down=b.y>a.y;p0=[a.x,down?a.bot:a.top];p1=[b.x,down?b.top:b.bot];const m=(p0[1]+p1[1])/2;d=\`M\${p0} C\${p0[0]},\${m} \${p1[0]},\${m} \${p1}\`}
    const g=edgeEl[key(e)]=el('g',{class:'edge '+e.kind},net),p=el('path',{d,'marker-end':'url(#ah)'},g);g.path=p;
    const L=p.getTotalLength(),mid=p.getPointAtLength(L/2);g.e=e;g.mid=mid;
    el('rect',{y:mid.y-8,height:16,rx:3,fill:'var(--paper)'},g);el('text',{x:mid.x,y:mid.y+4,'text-anchor':'middle'},g);setLabel(g,e.label);
    g.pts=Array.from({length:24},(_,j)=>{const q=p.getPointAtLength(L*j/23);return [q.x,q.y]})}
  for(const n of S.nodes){const g=drawNode(net,n,...pos[n.id]);const [x,y]=pos[n.id];
    ownEl[n.id]=el('text',{class:'own',x,y:y+ICON/2+(n.sub?47:33),'text-anchor':'middle'},g)}
  net.pkt=el('g',{},net)}
function setLabel(g,l){const t=l||(g.e.kind==='drift'?'drifted copy':g.e.kind),w=t.length*6.3+10;g.querySelector('text').textContent=t;const r=g.querySelector('rect');r.setAttribute('x',g.mid.x-w/2);r.setAttribute('width',w)}
// a kept edge shows its before label until the first non-delete step
const flip=()=>S.steps.findIndex(s=>s.t!=='del');
function setOwns(k){for(const n of S.nodes){const t=ownEl[n.id];t.textContent='';const [x]=pos[n.id];
  ownsAt(n.id,k).forEach((s,j)=>{const ts=el('tspan',{x,dy:j?15:0},t);ts.textContent=s})}}
function render(){const v=visibleAt(i);for(const [k,g] of Object.entries(edgeEl)){g.style.opacity=v.has(k)?1:0;g.classList.remove('dying')}
  for(const g of Object.values(nodeEl))g.classList.remove('hot');setOwns(i);for(const g of Object.values(edgeEl))setLabel(g,i<flip()?g.e.lb:g.e.label);
  document.querySelectorAll('.tabs button').forEach(b=>b.setAttribute('aria-pressed',(b.dataset.v==='before'&&i===-1)||(b.dataset.v==='after'&&i===N-1)));
  $('#count').textContent=(i+1)+'/'+N;const s=S.steps[i];
  $('#note').innerHTML=i<0?'<b>BEFORE</b> &mdash; '+esc(S.before.note):'<b>'+(i+1)+'.</b> '+esc(s.note)+(i===N-1?'<br><b>AFTER</b> &mdash; '+esc(S.after.note):'')}
function stop(){anims.forEach(a=>a.cancel());anims=[];net.pkt.textContent=''}
function go(k){stop();const prev=Math.max(-1,Math.min(N-1,k))-1;i=prev;render();i=prev+1;if(i<0){render();return Promise.resolve()}
  const s=S.steps[i],done=()=>render();
  if(s.t==='del')return Promise.all(s.edges.map(k=>{const g=edgeEl[k];g.classList.add('dying');return track(g.animate([{opacity:1},{opacity:1,offset:.4},{opacity:0}],{duration:1400,fill:'forwards'}))})).then(done);
  if(s.t==='owns'){render();return Promise.all(s.nodes.map(id=>{nodeEl[id].classList.add('hot');return track(ownEl[id].animate([{opacity:0},{opacity:1}],{duration:900,fill:'forwards'}))})).then(()=>new Promise(r=>setTimeout(r,500/speed))).then(done)}
  const g=edgeEl[s.edge],[f,t]=s.edge.split('|');nodeEl[f].classList.add('hot');nodeEl[t].classList.add('hot');
  return flyPts(pill(net.pkt,g.querySelector('text').textContent,t&&s.edge.endsWith('drift')?'err':'req'),g.pts,1500)
    .then(()=>track(g.animate([{opacity:0},{opacity:1}],{duration:500,fill:'forwards'}))).then(done)}
document.querySelectorAll('.tabs button').forEach(b=>b.onclick=()=>{pause();if(b.dataset.v==='before')go(-1);else{stop();i=N-1;render()}});
`; }
