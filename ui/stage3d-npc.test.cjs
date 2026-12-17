'use strict';
// Astra XO by JazzBuzz (https://github.com/jazzbuzz/astraxo-gta6-save-editor) - Discord: https://discord.gg/vmpcVMerAN
// Page test of another person's look on the 3D figure (ui/stage3d.js, 2026-12-17, the Look builder): node ui/stage3d-npc.test.cjs
// The real stage3d.js in a vm with a stand-in viewer, three.js and server (its two module imports pointed at the stand-ins, as
// ui/selftest.cjs does): the index read and checked again (readNpc), the base and hair swap (charFor), the body skin pieces left
// out (underSkin), setLook(who, pieces, {npc}) end to end (which body, mesh layers and hair the viewer gets, npc in the result
// and the 'ready' event, the player's own model for an unknown look, a look the site hasn't and a look whose body fails, the
// latest call wins, redraws keep the look), npcLooks / hasNpc / npcInfo, and the faces (faceUrl at once, face() as a Promise,
// 'stage3d-faces' on window; blob: URLs, two at a time, the newest first). No browser, WebGL, network or packages.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const here = __dirname;
const SRC = fs.readFileSync(path.join(here, 'stage3d.js'), 'utf8');
let ok = 0, bad = 0;
const check = (x, what) => { if (x) ok++; else { bad++; console.log('  FAIL', what); } };
const wait = ms => new Promise(r => setTimeout(r, ms));
const until = async (f, n = 800) => { for (let i = 0; i < n && !f(); i++) await wait(2); return f(); };

// the player's index of a character (GET /api/stage3d/index/<who>) and the looks of other people (npc/<who>)
const ITEM = {top: '00000001', strand: '00000002', skin: '00000003'};
const INDEX = who => ({format: 'astra-stage3d/1', who, base: {web: {file: `body_${who}.glb`}, hd: {file: `hd_body_${who}.glb`}},
  hair: {web: {file: `hair_${who}.glb`}, hd: null}, layers: {aaaaaaaaaaaaaaaa: '11111111'}, shapes: [],
  items: {[ITEM.top]: {src: {web: {file: `${who}_top.glb`}}, slot: 'top', layer: '', hides: [], hair: false, similar: false},
    [ITEM.strand]: {src: {web: {file: `${who}_strand.glb`}}, slot: 'hair', layer: '', hides: [], hair: true, similar: false},
    [ITEM.skin]: {src: {web: {file: `${who}_skinup.glb`}}, slot: 'body upper', layer: '', hides: [], hair: false, similar: false}}});
const NPC = who => ({format: 'astra-npc3d/1', who, source: {}, looks: {
  vicki: {hash: '13ee48c8', kind: 'cast', base: {web: {file: `npc/${who}/vicki.n1.glb`, bytes: 10}, hd: {file: `npc/hd/${who}/vicki.n1.glb`, bytes: 20}},
    hair: {web: {file: `npc/${who}/vicki_hair.glb`, bytes: 5}}, layers: {bbbbbbbbbbbbbbbb: '22222222'}, skin: ['lower', 'upper'], own: ['eyecaps']},
  bald: {hash: '0000abcd', kind: 'people', base: {web: {file: `npc/${who}/bald.n1.glb`, bytes: 10}, hd: null}, hair: null, layers: {}, skin: [], own: ['upper']},
  broken: {hash: '0000beef', kind: 'people', base: {web: {file: `npc/${who}/broken.n1.glb`, bytes: 10}, hd: null},
    hair: {web: {file: `npc/${who}/broken_hair.glb`, bytes: 5}}, layers: {}, skin: [], own: []}}});

// a fresh page with the real stage3d.js. S: what the stand-in server answers (S.npc 'ok' | 'none' | 'offline' | 'odd'; S.bad:
// files that are broken; S.faces: hash -> 'ok' | 'none' | 'offline'); net.calls: every /api/stage3d path asked; net.hold:
// paths whose answer waits until released
function page(S = {}) {
  S = Object.assign({npc: 'ok', bad: new Set(), faces: {}}, S);
  const store = new Map([['astra.stage3d.on', '1']]), made = [], gates = new Map(), net = {calls: [], open: 0, most: 0, hold: new Map()};
  const any = () => new Proxy(function () {}, {get: (t, k) => k === 'then' || typeof k === 'symbol' ? undefined : k in t ? t[k] : (t[k] = any()), apply: () => any(), construct: () => any()});
  const el = () => { const kids = new Map(), e = {style: {}, dataset: {}, children: [], events: [], textContent: '', className: '', classList: {add() {}, remove() {}, toggle() {}, contains: () => false},
    setAttribute() {}, getAttribute: () => null, addEventListener() {}, removeEventListener() {}, append(...a) { e.children.push(...a); }, remove() { e.removed = true; },
    querySelector: s => { if (!kids.has(s)) kids.set(s, el()); return kids.get(s); }, querySelectorAll: () => [], dispatchEvent(ev) { e.events.push(ev); return true; }, getContext: () => any(), clientWidth: 400, clientHeight: 600};
    return e; };
  class Viewer {
    constructor(host) { made.push(this); this.host = host; this.slots = new Map(); this.base = null; this.ground = null; this.loads = [];
      this.renderer = {setPixelRatio() {}, setSize() {}, domElement: {toBlob: cb => cb({size: 1})}};
      return new Proxy(this, {get: (t, k) => k in t || k === 'then' || typeof k === 'symbol' ? t[k] : (t[k] = any())}); }
    async parse(buf) { const o = any(); o.file = buf.file; return o; }
    async loadBase(src, opts = {}) {
      this.loads.push({file: src.file, layers: opts.meshLayers, state: 'start'});
      await (gates.get(src.file) || Promise.resolve());
      if (S.bad.has(src.file + '#parse')) throw new Error('parse');
      this.slots.clear(); const root = any(); root.file = src.file; this.base = {root, bones: new Map(), rest: new Map()};
      this.loads[this.loads.length - 1].state = 'done';
      return root;
    }
    putSlot(k, obj) { this.slots.set(k, {root: obj, file: obj.file}); }
    removeSlot(k) { this.slots.delete(k); }
    clear() {}
    dispose() { this.disposed = true; }
  }
  const json = (status, obj) => ({ok: status === 200, status, json: async () => obj, arrayBuffer: async () => { throw new Error('json'); }, blob: async () => { throw new Error('json'); }});
  function answer(p) {
    if (p.startsWith('index/')) return json(200, INDEX(p.slice(6)));
    if (p.startsWith('npc/')) {
      const who = p.slice(4);
      return S.npc === 'ok' ? json(200, NPC(who)) : S.npc === 'none' ? json(404, {error: 'stage3d_missing'})
        : S.npc === 'odd' ? json(200, {format: 'astra-npc3d/2', who, looks: NPC(who).looks}) : json(502, {error: 'stage3d_offline'});
    }
    if (p.startsWith('face/')) {
      const f = S.faces[p.slice(5)] || 'none';
      return f === 'ok' ? {ok: true, status: 200, blob: async () => ({size: 26, type: 'image/webp', face: p.slice(5)})}
        : f === 'offline' ? json(502, {error: 'stage3d_offline'}) : json(404, {error: 'stage3d_missing'});
    }
    if (p.startsWith('file/')) {
      const f = p.slice(5);
      if (S.bad.has(f)) return json(502, {error: 'stage3d_bad'});
      return {ok: true, status: 200, arrayBuffer: async () => Object.assign(new ArrayBuffer(8), {file: f})};
    }
    return json(404, {error: 'not_found'});
  }
  const fetch = (url, o = {}) => {
    const p = String(url).replace(/^.*\/api\/stage3d\//, '');
    net.calls.push(p); net.open++; net.most = Math.max(net.most, net.open);
    const end = () => { net.open--; };
    return new Promise((resolve, reject) => {
      if (o.signal && o.signal.aborted) { end(); return reject(Object.assign(new Error('aborted'), {name: 'AbortError'})); }
      const go = () => { end(); resolve(answer(p)); };
      if (net.hold.has(p)) { net.hold.get(p).push(go); return; }
      setTimeout(go, p.startsWith('file/') ? 3 : 1);
    });
  };
  const said = [];                                                        // the events on window
  let blobs = 0;
  const sb = {console, Promise, Error, TypeError, JSON, Map, Set, Math, Object, Array, String, Number, Date, ArrayBuffer, Proxy, Symbol, RegExp,
    setTimeout, clearTimeout, setImmediate, queueMicrotask, performance, AbortController, fetch,
    URL: class extends URL { static createObjectURL(b) { return 'blob:test/' + (++blobs) + '/' + (b && b.face || ''); } static revokeObjectURL() {} },
    requestAnimationFrame: f => setTimeout(f, 16), cancelAnimationFrame: clearTimeout, ResizeObserver: class { observe() {} disconnect() {} },
    localStorage: {getItem: k => store.get(k) ?? null, setItem: (k, v) => store.set(k, v), removeItem: k => store.delete(k)}, location: {href: 'http://127.0.0.1/ui/index.html'},
    document: {currentScript: {src: 'http://127.0.0.1/ui/stage3d.js'}, querySelectorAll: () => [], createElement: () => el(), head: el(), body: el(), documentElement: {lang: 'en'}, addEventListener() {}, getElementById: () => null},
    CustomEvent: class { constructor(t, o) { this.type = t; this.detail = o && o.detail; } }, dispatchEvent(ev) { said.push(ev); return true; }, addEventListener() {}};
  sb.window = sb; sb.__imp = spec => Promise.resolve(spec === 'three' ? any() : {Viewer});
  vm.createContext(sb);
  new vm.Script(SRC.replace(/\bimport\(/g, '__imp('), {filename: 'stage3d.js'}).runInContext(sb);
  const T = sb.Stage3D;
  const mount = opts => { const host = el(), st = T.mount(host, Object.assign({pose: 'rest'}, opts)); return {st, host, v: () => made[made.length - 1]}; };
  const slots = v => Object.fromEntries([...v.slots].map(([k, s]) => [k, s.file]));
  const asked = p => net.calls.filter(c => c === p).length;
  return {T, S, sb, store, net, gates, made, el, mount, slots, asked, until, said};
}
const ready = host => host.events.filter(e => e.type === 'stage3d-ready').map(e => e.detail);
const failed = host => host.events.filter(e => e.type === 'stage3d-failed');

(async () => {
  // 0. the file's own rules stay: one request function (the editor's route), its two module imports
  check((SRC.match(/fetch\(/g) || []).length === 1 && SRC.includes('fetch(API + path') && (SRC.match(/\bimport\(/g) || []).length === 2,
    'stage3d.js still asks only through api() (one fetch) and has its two module imports');
  check(/Based on Save Garage by NotHGM \(https:\/\/github\.com\/NotHGM\/save-garage\), GPL-3\.0 with the\s*\/\/\s*additional terms in NOTICE-SaveGarage/.test(SRC),
    'the ported part names its source (Save Garage by NotHGM, GPL-3.0, NOTICE-SaveGarage)');

  // 1. readNpc: the editor's answer checked again
  {
    const {T} = page(), R = T._npc.read;
    const m = R(NPC('lucia'), 'lucia');
    check(m instanceof Map && [...m.keys()].join() === 'vicki,bald,broken', 'readNpc: the looks by id, in order', m && [...m.keys()]);
    const vk = m.get('vicki');
    check(JSON.stringify(vk) === JSON.stringify({hash: '13ee48c8', kind: 'cast', base: {web: {file: 'npc/lucia/vicki.n1.glb', bytes: 10},
      hd: {file: 'npc/hd/lucia/vicki.n1.glb', bytes: 20}}, hair: {web: {file: 'npc/lucia/vicki_hair.glb', bytes: 5}}, layers: {bbbbbbbbbbbbbbbb: '22222222'},
    skin: ['lower', 'upper']}), 'readNpc: a look keeps its hash, kind, base (web, hd), hair, mesh layers and whole skins', JSON.stringify(vk));
    check(m.get('bald').hair === null && m.get('bald').base.hd === null, 'readNpc: no hair, no hd: null');
    const j = NPC('lucia'), f = (file, bytes = 10) => ({web: {file, bytes}, hd: null}), L = j.looks;
    Object.assign(L, {Vicki: L.vicki, 'a-b': L.vicki, ['x'.repeat(65)]: L.vicki, other: {base: f('npc/jason/o.glb')}, climb: {base: f('npc/lucia/../x.glb')},
      deeper: {base: f('npc/lucia/sub/d.glb')}, web: {base: f('https://evil.example/npc/lucia/w.glb')}, zero: {base: f('npc/lucia/z.glb', 0)},
      text: {base: f('npc/lucia/t.glb', '10')}, half: {base: f('npc/lucia/h.glb', 1.5)}, none: {base: null}, num: 5,
      odd: {hash: 'XYZ', kind: 'Cast <b>', base: {web: {file: 'npc/lucia/odd.glb', bytes: 3}, hd: {file: 'npc/hd/jason/odd.glb', bytes: 3}},
        hair: {web: {file: 'npc/jason/odd_hair.glb', bytes: 3}}, layers: {short: '22222222', bbbbbbbbbbbbbbbb: 'XYZ', cccccccccccccccc: '33333333'},
        skin: ['upper', 'toString', 'upper', 'constructor', 5]}});
    const m2 = R(j, 'lucia'), o = m2.get('odd');
    check([...m2.keys()].join() === 'vicki,bald,broken,odd', 'readNpc: bad ids, files outside the look\'s own folder, sizes that are not whole numbers: left out',
      [...m2.keys()]);
    check(o && o.hash === '' && o.kind === '' && o.base.hd === null && o.hair === null && JSON.stringify(o.layers) === '{"cccccccccccccccc":"33333333"}'
      && JSON.stringify(o.skin) === '["upper"]', 'readNpc: odd fields cleaned (no hash, no kind, files of another folder, hex pairs only, upper once, no toString)', JSON.stringify(o));
    check(R(Object.assign(NPC('lucia'), {format: 'astra-npc3d/2'}), 'lucia') === null && R(NPC('jason'), 'lucia') === null && R(null, 'lucia') === null
      && R(Object.assign(NPC('lucia'), {looks: []}), 'lucia') === null && R({format: 'astra-npc3d/1', who: 'lucia'}, 'lucia') === null,
    'readNpc: another format, another character, no looks: not an index (null)');
    const lots = {format: 'astra-npc3d/1', who: 'jason', looks: {}};
    for (let i = 0; i < 4010; i++) lots.looks['p' + i] = {base: {web: {file: `npc/jason/p${i}.glb`, bytes: 1}}};
    check(R(lots, 'jason').size === 4000, 'readNpc: at most 4,000 looks a character');
  }

  // 2. charFor and underSkin: the swap decision
  {
    const {T} = page(), {read, charFor, underSkin} = T._npc;
    const idx = INDEX('lucia'), m = read(NPC('lucia'), 'lucia'), C = charFor(idx, m.get('vicki'), 'vicki');
    check(C && C.base.web.file === 'npc/lucia/vicki.n1.glb' && C.base.hd.file === 'npc/hd/lucia/vicki.n1.glb' && C.hair.web.file === 'npc/lucia/vicki_hair.glb'
      && JSON.stringify(C.layers) === '{"bbbbbbbbbbbbbbbb":"22222222"}' && C.items === idx.items && C.npc === 'vicki',
    'charFor: the look\'s base, hd base, hair and mesh layers in place; the clothes stay the player\'s');
    check(idx.base.web.file === 'body_lucia.glb' && idx.hair.web.file === 'hair_lucia.glb', 'charFor: the player\'s own index is left as it was');
    const B = charFor(idx, m.get('bald'), 'bald');
    check(B && B.hair === null && B.base.hd === null, 'charFor: a look without hair has none (never the player\'s)');
    check(charFor(idx, undefined, 'x') === null && charFor(idx, {base: {}}, 'x') === null && charFor(null, m.get('vicki'), 'vicki') === null, 'charFor: no look, no model: null');
    const g = idx.items;
    check(underSkin(C, g[ITEM.skin]) && !underSkin(C, g[ITEM.top]) && !underSkin(B, g[ITEM.skin]) && !underSkin(idx, g[ITEM.skin]) && !underSkin(C, null)
      && underSkin(C, {slot: 'body lower'}) && !underSkin(charFor(idx, Object.assign({}, m.get('vicki'), {skin: ['lower']}), 'v'), g[ITEM.skin]),
    'underSkin: a body skin piece is left out only under a look with that whole skin');
  }

  // 3. setLook without opts: exactly as before (no look index asked); with {npc}: that look's base, layers and hair
  {
    const P = page(), {st, host, v} = P.mount();
    const r0 = await st.setLook('lucia', [{item: ITEM.top}]);
    check(r0.ok && r0.npc === false && v().loads.map(x => x.file).join() === 'body_lucia.glb' && JSON.stringify(v().loads[0].layers) === '{"aaaaaaaaaaaaaaaa":"11111111"}'
      && JSON.stringify(P.slots(v())) === JSON.stringify({[ITEM.top]: 'lucia_top.glb', 'base-hair': 'hair_lucia.glb'}) && !P.net.calls.some(c => c.startsWith('npc/')),
    'without opts: the player\'s body, mesh layers and hair, no request for the looks of other people', JSON.stringify({r0, slots: P.slots(v()), calls: P.net.calls}));
    check(ready(host).length === 1 && ready(host)[0].npc === false && Array.isArray(ready(host)[0].underSkin), "'ready' says npc false");
    check(P.T.hasNpc('lucia', 'vicki') === null && P.T.npcInfo('lucia', 'vicki') === null, 'hasNpc / npcInfo: null while that character\'s looks are not loaded');
    const r1 = await st.setLook('lucia', [{item: ITEM.top}], {npc: 'vicki'});
    const last = v().loads[v().loads.length - 1];
    check(r1.ok && r1.npc === true && last.file === 'npc/lucia/vicki.n1.glb' && JSON.stringify(last.layers) === '{"bbbbbbbbbbbbbbbb":"22222222"}'
      && JSON.stringify(P.slots(v())) === JSON.stringify({[ITEM.top]: 'lucia_top.glb', 'base-hair': 'npc/lucia/vicki_hair.glb'}),
    'npc vicki: her base with her own mesh layers, her hair in place of the player\'s, the clothes on her', JSON.stringify({r1, last, slots: P.slots(v())}));
    check(ready(host).length === 2 && ready(host)[1].npc === true, "'ready' says npc true");
    check(P.asked('npc/lucia') === 1 && P.asked('file/npc/lucia/vicki.n1.glb') === 1 && P.asked('file/npc/lucia/vicki_hair.glb') === 1,
      'the looks of Lucia asked once, then the look\'s base and hair files', P.net.calls);
    check(P.T.hasNpc('lucia', 'vicki') === true && P.T.hasNpc('lucia', 'nobody') === false && P.T.hasNpc('jason', 'vicki') === null
      && JSON.stringify(P.T.npcInfo('lucia', 'vicki')) === '{"hash":"13ee48c8","kind":"cast"}' && P.T.npcInfo('lucia', 'nobody') === null,
    'hasNpc / npcInfo answer at once from the loaded looks');
    const r2 = await st.setLook('lucia', [{item: ITEM.strand}, {item: ITEM.top}], {npc: 'vicki'});
    check(r2.ok && r2.npc && JSON.stringify(P.slots(v())) === JSON.stringify({[ITEM.top]: 'lucia_top.glb', [ITEM.strand]: 'lucia_strand.glb'}),
      'a strand hair piece worn replaces the look\'s own hair', JSON.stringify(P.slots(v())));
    const r3 = await st.setLook('lucia', [{item: ITEM.skin}, {item: ITEM.top}], {npc: 'vicki'});
    check(r3.ok && JSON.stringify(r3.underSkin) === JSON.stringify([ITEM.skin]) && !r3.missing.length && JSON.stringify(r3.shown) === JSON.stringify([ITEM.top])
      && !P.slots(v())[ITEM.skin], 'a body skin piece under the look\'s own whole skin: not drawn, listed in underSkin, not missing', JSON.stringify(r3));
    const r4 = await st.setLook('lucia', [{item: ITEM.skin}], {npc: 'bald'});
    check(r4.ok && r4.npc && v().loads[v().loads.length - 1].file === 'npc/lucia/bald.n1.glb' && JSON.stringify(P.slots(v())) === JSON.stringify({[ITEM.skin]: 'lucia_skinup.glb'})
      && !r4.underSkin.length, 'a look without hair: no hair at all (never the player\'s); its body skin piece is drawn (no whole skin of its own)', JSON.stringify(P.slots(v())));
    const r5 = await st.setLook('lucia', [{item: ITEM.top}], {npc: 'nobody'});
    check(r5.ok && r5.npc === false && v().loads[v().loads.length - 1].file === 'body_lucia.glb' && P.slots(v())['base-hair'] === 'hair_lucia.glb' && P.asked('npc/lucia') === 1,
      'an unknown look: the player\'s own model and hair, npc false; the looks are not asked again', JSON.stringify({r5, calls: P.asked('npc/lucia')}));
    const n = v().loads.length;
    await st.setLook('lucia', [{item: ITEM.top}], {npc: 'Bad Id!'});
    await st.setLook('lucia', [{item: ITEM.top}], {npc: 5});
    check(v().loads.length === n && P.asked('npc/lucia') === 1, 'an id that is not one, or not text: the player\'s own (already on show, nothing loaded again)');
    const r6 = await st.setLook('jason', [], {npc: 'vicki'});
    check(r6.ok && r6.npc && v().loads[v().loads.length - 1].file === 'npc/jason/vicki.n1.glb' && P.asked('npc/jason') === 1, 'Jason\'s looks are his own (npc/jason)');
    st.dispose();
  }

  // 4. the stage's tier: 'face' and Sharp take the look's hd base; redraws (Sharp, hidden hair) keep the look
  {
    const P = page(), {st, v} = P.mount({tier: 'face'});
    await st.setLook('lucia', [{item: ITEM.strand}], {npc: 'vicki'});
    check(v().loads[v().loads.length - 1].file === 'npc/hd/lucia/vicki.n1.glb', 'tier face: the look\'s hd base');
    st.hide([ITEM.strand]);
    check(await P.until(() => P.slots(v())['base-hair'] === 'npc/lucia/vicki_hair.glb'), 'the worn hair hidden: the look\'s own hair comes back, not the player\'s',
      JSON.stringify(P.slots(v())));
    st.dispose();
    const Q = page(), q = Q.mount();
    await q.st.setLook('lucia', [], {npc: 'vicki'});
    const n = q.v().loads.length;
    q.st.set({quality: 'sharp'});
    check(await Q.until(() => q.v().loads.length > n && q.v().loads[q.v().loads.length - 1].state === 'done') && q.v().loads[q.v().loads.length - 1].file === 'npc/hd/lucia/vicki.n1.glb',
      'View settings, Sharp: the look is drawn again with its hd base', JSON.stringify(q.v().loads));
    q.st.dispose();
  }

  // 5. the latest call wins: the look's body still loading, the player's own asked for: the player's own is left on show
  {
    const P = page(), {st, v} = P.mount();
    await st.setLook('lucia', []);
    let open; P.gates.set('npc/lucia/vicki.n1.glb', new Promise(r => { open = r; }));
    const p1 = st.setLook('lucia', [], {npc: 'vicki'});
    check(await P.until(() => v().loads.some(x => x.file === 'npc/lucia/vicki.n1.glb')), 'the look\'s body is loading');
    const p2 = st.setLook('lucia', [{item: ITEM.top}]);
    await wait(30); open();
    const [r1, r2] = await Promise.all([p1, p2]);
    check(r1.reason === 'stale' && r2.ok && r2.npc === false && v().base.root.file === 'body_lucia.glb' && P.slots(v())['base-hair'] === 'hair_lucia.glb',
      'the look, then the player\'s own quickly: the player\'s body and hair end on show', JSON.stringify({r1: r1.reason, r2: r2.npc, base: v().base.root.file, slots: P.slots(v())}));
    const p3 = st.setLook('lucia', []), p4 = st.setLook('lucia', [], {npc: 'vicki'});
    const [r3, r4] = await Promise.all([p3, p4]);
    check(r3.reason === 'stale' && r4.ok && r4.npc && v().base.root.file === 'npc/lucia/vicki.n1.glb', 'and the other way round: the look ends on show');
    st.dispose();
  }

  // 6. a look whose body can't be had: the player's own (npc false), the stage stays; not tried again for a minute
  for (const how of ['file', 'parse']) {
    const P = page(), {st, host, v} = P.mount();
    if (how === 'file') P.S.bad.add('file/npc/lucia/broken.n1.glb'.slice(5)); else P.S.bad.add('npc/lucia/broken.n1.glb#parse');
    const r = await st.setLook('lucia', [{item: ITEM.top}], {npc: 'broken'});
    check(r.ok && r.npc === false && v().base && v().base.root.file === 'body_lucia.glb' && P.slots(v())['base-hair'] === 'hair_lucia.glb' && !failed(host).length && !st.failed
      && ready(host).length === 1 && ready(host)[0].npc === false,
    `a look whose body is broken (${how}): the player's own model and hair, npc false, the stage stays`, JSON.stringify({r, loads: v().loads, failed: failed(host).length}));
    const n = P.asked('file/npc/lucia/broken.n1.glb'), m = v().loads.length;
    const r2 = await st.setLook('lucia', [{item: ITEM.top}], {npc: 'broken'});
    check(r2.ok && r2.npc === false && P.asked('file/npc/lucia/broken.n1.glb') === n && v().loads.length === m, 'asked again within the minute: not tried, nothing loaded');
    const r3 = await st.setLook('lucia', [{item: ITEM.top}], {npc: 'vicki'});
    check(r3.ok && r3.npc === true, 'another look still comes');
    st.dispose();
  }

  // 7. the looks can't be had: the player's own; none on the site: kept (hasNpc false); offline or odd: asked again (null)
  for (const [how, kept] of [['none', true], ['offline', false], ['odd', false]]) {
    const P = page({npc: how}), {st, host, v} = P.mount();
    const r = await st.setLook('lucia', [{item: ITEM.top}], {npc: 'vicki'});
    await st.setLook('lucia', [{item: ITEM.top}], {npc: 'vicki'});
    check(r.ok && r.npc === false && v().base.root.file === 'body_lucia.glb' && !failed(host).length && P.asked('npc/lucia') === (kept ? 1 : 2)
      && P.T.hasNpc('lucia', 'vicki') === (kept ? false : null),
    `the looks ${how === 'none' ? 'not on the site' : how === 'odd' ? 'in another format' : 'offline'}: the player's own, the stage stays; ${kept ? 'not asked again' : 'asked again'}`,
    JSON.stringify({r: r.npc, asked: P.asked('npc/lucia'), has: P.T.hasNpc('lucia', 'vicki')}));
    const m = await P.T.npcLooks('lucia');
    check(m instanceof P.sb.Map && m.size === 0, 'npcLooks: an empty Map then');
    st.dispose();
  }

  // 8. create() passes the look through; npcLooks, its own Map each time; nothing asked while the switch is off
  {
    const P = page(), c = P.T.create({pose: 'rest'}), host = P.el();
    c.mount(host);
    const r = await c.setLook('lucia', [], {npc: 'vicki'});
    check(r.ok && r.npc === true, 'create(): setLook(who, pieces, {npc}) reaches the stage');
    const m = await P.T.npcLooks('lucia');
    check(m.size === 3 && JSON.stringify(m.get('vicki')) === '{"hash":"13ee48c8","kind":"cast"}' && m.has('bald') && !m.has('nobody') && P.asked('npc/lucia') === 1,
      'npcLooks: id -> {hash, kind}, from the looks already loaded', JSON.stringify([...m]));
    m.delete('vicki');
    check(P.T.hasNpc('lucia', 'vicki') === true && (await P.T.npcLooks('lucia')).has('vicki'), 'npcLooks: a Map of its own each time (changing it changes nothing here)');
    c.dispose();
    const Q = page();
    Q.T.setEnabled(false);
    const off = await Q.T.npcLooks('lucia'), bad = await Q.T.npcLooks('michael');
    check(off.size === 0 && bad.size === 0 && !Q.net.calls.length, 'npcLooks with the switch off (or another name): an empty Map, nothing asked');
    Q.T.setEnabled(true);
    check((await Q.T.npcLooks('jason')).size === 3 && Q.asked('npc/jason') === 1 && Q.T.hasNpc('jason', 'bald') === true, 'npcLooks loads a character\'s looks once');
  }

  // 9. faces: faceUrl answers at once (the URL when the picture is here, else '' and the download starts), 'stage3d-faces' on
  // window when pictures came; face() is the same answer as a Promise. A blob: URL of this page, only while the switch is on
  {
    const P = page({faces: {'13ee48c8': 'ok', '0000abcd': 'ok', 'aaaaaaa1': 'offline'}}), T = P.T;
    check(T.faceUrl('13ee48c8') === '' && P.T._npc.FACE.batch > 0, "faceUrl: '' at once while the picture is on its way (asking starts it)");
    const u1 = await T.face('13ee48c8');
    check(/^blob:test\/\d+\/13ee48c8$/.test(u1) && P.asked('face/13ee48c8') === 1, 'face(): the picture as a blob: URL', u1);
    check(T.faceUrl('13ee48c8') === u1 && T.faceUrl('0x13EE48C8') === u1 && await T.face('13ee48c8') === u1 && P.asked('face/13ee48c8') === 1,
      'then faceUrl gives it at once (0x and capitals too), no request again');
    const told = () => P.said.filter(e => e.type === 'stage3d-faces').map(e => e.detail.hashes.join());
    check(await P.until(() => told().length === 1) && told()[0] === '13ee48c8', "'stage3d-faces' {hashes} on window: the page draws its cards again", told());
    T.faceUrl('0000abcd'); T.faceUrl('ffffffff');
    await T.face('0000abcd'); await T.face('ffffffff');
    await P.until(() => told().length === 2);
    await wait(200);
    check(told().length === 2 && told()[1] === '0000abcd', 'pictures that came at about the same time: one event; none for a face that has no picture', told());
    check(T.faceUrl('ffffffff') === '' && await T.face('ffffffff') === '' && P.asked('face/ffffffff') === 1, "a face not on the site's list: '', not asked again");
    T._npc.FACE.again = 40;
    check(await T.face('aaaaaaa1') === '' && T.faceUrl('aaaaaaa1') === '' && await T.face('aaaaaaa1') === '' && P.asked('face/aaaaaaa1') === 1, "trouble: '', not asked again at once");
    await wait(80);
    await T.face('aaaaaaa1');
    check(P.asked('face/aaaaaaa1') === 2, 'trouble: asked again after a while (FACE.again)');
    const n = P.net.calls.length;
    check(T.faceUrl('xyz') === '' && T.faceUrl('') === '' && T.faceUrl(null) === '' && T.faceUrl('13ee48c') === '' && await T.face('xyz') === '' && P.net.calls.length === n,
      "not a hash: '', nothing asked");
    T.setEnabled(false);
    check(T.faceUrl('13ee48c8') === '' && T.faceUrl('0000beef') === '' && await T.face('0000beef') === '' && P.net.calls.length === n,
      "the switch off: '' (even for a picture already here), nothing asked");
    T.setEnabled(true);
    check(T.faceUrl('13ee48c8') === u1, 'the switch on again: the picture kept');
    check(T.thumbImg(u1).includes(`src="${u1}"`), "a face URL works with thumbImg (the page's markup for blob: pictures)");
  }
  {
    const hs = Array.from({length: 6}, (_, i) => 'f000000' + i), P = page({faces: Object.fromEntries(hs.map(h => [h, 'ok']))}), T = P.T;
    for (const h of hs) P.net.hold.set('face/' + h, []);
    T._npc.FACE.wait = 3;
    const got = {};
    hs.forEach(h => T.face(h).then(u => { got[h] = u; }));
    await P.until(() => P.net.open === 2);
    await wait(20);
    const first = P.net.calls.filter(c => c.startsWith('face/'));
    check(P.net.open === 2 && first.join() === 'face/f0000000,face/f0000001', 'faces: two at a time', first);
    check(got.f0000002 === '' && Object.keys(got).length === 1 && T.faceUrl('f0000003') === '', "faces: past FACE.wait waiting, the oldest waiting is dropped ('')", JSON.stringify(got));
    for (const h of hs) for (const go of P.net.hold.get('face/' + h).splice(0)) go();            // the first two answer
    const order = () => P.net.calls.filter(c => c.startsWith('face/'));
    await until(() => order().length >= 4);
    check(order().slice(2, 4).join() === 'face/f0000005,face/f0000004' && P.net.most <= 2, 'faces: then the newest asked first (the cards on screen now)', order());
    const held = [...P.net.hold.values()].flat();
    P.net.hold.clear();                                                                            // from now on every face answers
    held.forEach(go => go());
    await until(() => Object.keys(got).length === 6);
    check(Object.keys(got).length === 6 && hs.filter(h => h !== 'f0000002').every(h => /^blob:/.test(got[h])) && P.net.most <= 2,
      'faces: the others come, never more than two at a time', JSON.stringify(got));
    check(T.faceUrl('f0000002') === '' && /^blob:/.test(await T.face('f0000002')) && P.asked('face/f0000002') === 1 && /^blob:/.test(T.faceUrl('f0000002')),
      'faces: the one dropped is asked again when drawn again');
  }
  {
    const P = page({faces: {'13ee48c8': 'ok'}}), T = P.T;
    await T.npcLooks('lucia');
    const u = await T.face('13ee48c8');
    T.forget();
    check(T.hasNpc('lucia', 'vicki') === null && /^blob:/.test(u) && T.faceUrl('13ee48c8') === '' && /^blob:/.test(await T.face('13ee48c8')) && P.asked('face/13ee48c8') === 2,
      'forget(): the looks and faces are asked again');
  }

  console.log(`${ok} of ${ok + bad} passed`);
  process.exitCode = bad ? 1 : 0;
})().catch(e => { console.error(e); process.exitCode = 1; });
