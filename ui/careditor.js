'use strict';
// Car Editor (Trial, 1.2.0, 2026-12-14). Astra XO, GPL-3.0. A page of its own for cars: every part list of a car, parts of every
// other car, one-click looks, paint finishes, presets with codes, the car in 3D beside it.
//
// Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage, GPL-3.0 with the additional terms in NOTICE-SaveGarage):
// its Car Editor Studio, Merge Cars, one-click looks and wheel fitment are by expcodes (https://github.com/expcodes/save-garage).
// MODIFIED and written anew here; not the official Save Garage. See NOTICE.md. Its preset codes (SGP) work in both editors.
//
// The page lies over the editor in an element of its own (document.body), so a redraw of the editor never touches the 3D stage;
// a click here redraws only the list, the head or the open tab. What is picked is the Car Studio's own pick of the car (ui/app.js
// `studio`), with three more: f {place: part} parts on, d {place: part} parts off, t the paint finish (engine/car_editor.py).
//
// API (window.CarEditor): open(host, id, own) / close() / isOpen() / tile(host) the category's page / after(host) after a redraw
// of the editor / _test the pure parts. host: ui/app.js carEditorHost.
(function () {
  if (window.CarEditor) return;
  const HEX = /^[0-9a-f]{8}$/, NONE = '00000000', chunk = x => String(x || '').match(/[0-9a-f]{8}/g) || [];
  const PRE = 'astra.careditor.presets', ONE_PAGE = 60;
  const NOT_FOREIGN = /^(chassis|rims(_front|_rear)?$|paint\d|manufacturer_paint|plate_|tracker$|wear|dirt$)/, NEVER = /^(paint\d|tracker$|rims$)/;
  const HIDE = /^(tracker|dirt|wear.*|paint\d_\w+|manufacturer_paint_type|rims|chassis_damage|engine_wear)$/;      // not a choice of their own here
  const SHELLS = ['bodyshell', 'heli_body'], OWN_ONLY = ['boat', 'bicycle'], AIR = ['plane', 'helicopter'];
  const PAINT3 = ['paint1_type', 'paint2_type', 'paint3_type'];
  const FIT = ['wheel_width', 'wheel_width_front', 'wheel_width_rear', 'wheel_size', 'wheel_size_rear', 'wheel_rim_size_front', 'wheel_rim_size_rear', 'wheel_rim_offset', 'wheel_spacing', 'wheel_spacing_front', 'wheel_spacing_rear', 'wheel_camber', 'wheel_camber_front', 'wheel_camber_rear'];
  const HANDLING = ['steer', 'profile', 'traction', 'engine', 'intake', 'induction', 'susp', 'suspFront', 'suspRear'];
  const STATS = [['mass', 'Weight', ' kg', 0], ['steer', 'Steering angle', '°', 1], ['torque', 'Pulling power', '', 0], ['gears', 'Gears', '', 0], ['rpm', 'Engine revs to', ' rpm', 0], ['brake', 'Brake force', '', 2], ['handbrake', 'Handbrake', '', 2], ['drag', 'Air drag', '', 1], ['tank', 'Fuel tank', ' L', 0]];
  const FULL_CARBON = /^respray_ext_(bonnet|roof|mirrors|mirror_detail|bumper_[fr](_detail)?|diffuser|skirts|skirt_detail|skirt_splitter|splitter_f|spoiler_(body|arms|tips)|trim[12]|wings|doors|grill|grill_detail|boot|arch_covers)$/;
  // the names of the places, after Save Garage's list (English, as the names of the parts); the words of the Car Studio go first
  const NAMES = {aerials: 'Aerial', aero: 'Aero', arch_covers: 'Arch covers', badges: 'Badges', badges_sticker: 'Badge stickers', bike_forks: 'Forks', bike_handlebars: 'Handlebars', bike_windshield: 'Windshield', bike_fairing_front: 'Front fairing', bike_fairing_rear: 'Rear fairing', bike_mudguard_f: 'Front mudguard', bike_mudguard_r: 'Rear mudguard', bike_handguards: 'Hand guards',
    bodyshell: 'Body shell', bonnet: 'Hood', bonnet_accessories: 'Hood accessories', bonnet_catches: 'Hood catches', boost: 'Nitrous', boot: 'Trunk', boot_accessories: 'Trunk accessories', boot_catches: 'Trunk catches', boot_lip_spoiler: 'Trunk lip spoiler', brakediscs: 'Brake discs', brakediscs_rear: 'Rear brake discs', bullbars: 'Bull bars', bumper_f: 'Front bumper', bumper_f_accessories: 'Front bumper accessories', bumper_f_canards: 'Canards',
    bumper_r: 'Rear bumper', bumper_r_accessories: 'Rear bumper accessories', calipers: 'Brake calipers', calipers_front: 'Front brake calipers', calipers_rear: 'Rear brake calipers', calipers_sticker: 'Caliper stickers', curbfeelers: 'Curb feelers', doorcard: 'Door cards', doors_front: 'Front doors', doors_rear: 'Rear doors', exhaust_vfx: 'Exhaust flames', grill: 'Grille', heli_body: 'Body shell', indicator_tint_front: 'Front indicator tint', indicator_tint_rear: 'Rear indicator tint',
    intakes: 'Air intake', interior_boot: 'Trunk interior', interior_rollcage: 'Roll cage', interior_shifter_arm: 'Shifter arm', interior_shifter_head: 'Shifter', light_tint_front: 'Headlight tint', light_tint_rear: 'Tail light tint', lights_rims: 'Rim lights', lights_rims_rear: 'Rear rim lights', livery: 'Paint job', livery_roof: 'Roof paint job', manufacturer_paint: 'Factory color', mudflaps_f: 'Front mud flaps', mudflaps_r: 'Rear mud flaps', paint_window_mounts: 'Window mount paint', plate_front_rear: 'Plate design', plate_base: 'Plate base', plate_position: 'Plate position',
    respray_eng_cage: 'Cage finish', respray_eng_exh_muffler: 'Muffler finish', respray_eng_exh_tips: 'Exhaust tip finish', respray_eng_cover: 'Engine cover finish', respray_ext_bedliner: 'Truck bed liner', respray_int_carpet: 'Carpet color', respray_int_roof_lining: 'Roof lining', respray_int_stitching: 'Stitching', respray_wheel_brake_caliper: 'Brake caliper color', respray_wheel_rim_lip: 'Rim lip finish', respray_ext_roof_colour: 'Roof colour', respray_ext_roof_vinyl: 'Vinyl roof', respray_ext_roof_softtop: 'Soft top color', respray_ext_spoiler_body: 'Spoiler finish',
    seat_lf: 'Driver seat', seat_rf: 'Passenger seat', sidestep_l: 'Left side step', sidestep_r: 'Right side step', sidesteps: 'Side steps', sign_mesh: 'Sign', sirens_ext: 'Sirens', skidplate: 'Skid plate', skirts: 'Side skirts', steering: 'Steering wheel', sticker: 'Stickers', stickers_body_main: 'Body stickers', tyres: 'Tires', tyres_rear: 'Rear tires', tyres_sidewall_sticker: 'Tire lettering', wheel_camber: 'Camber', wheel_camber_front: 'Front camber', wheel_camber_rear: 'Rear camber', wheel_rim_offset: 'Rim offset', wheel_rim_size: 'Rim size',
    wheel_rim_size_front: 'Front rim size', wheel_rim_size_rear: 'Rear rim size', wheel_size: 'Whole wheel size', wheel_size_rear: 'Rear wheel size', wheel_spacing: 'Wheel spacing', wheel_spacing_front: 'Front wheel spacing', wheel_spacing_rear: 'Rear wheel spacing', wing_l: 'Left fender', wing_r: 'Right fender', wings: 'Fenders', wing_mirrors: 'Mirrors', rims_front: 'Front rims', rims_rear: 'Rear rims', towing: 'Towing', truckbed: 'Truck bed',
    '3b15e7e2': 'Police light bar', '2964c66a': 'Police lights', '6bb95519': 'Police siren', '4c41a65e': 'Steering angle', fb1f80ff: 'Grip and drag', '40665bb5': 'Tire grip type', '46268fee': 'Stripes and stickers', '050257b2': 'Hitch ornament', '7bd41e6f': 'Sissy bar', '11480fe5': 'Sump guard', '8fa5bfc6': 'Window tint', '90c4ff07': 'Bike tires', '983ba8fd': 'Bike rear', '707a6c65': 'Propeller'};
  const cap = s => s.charAt(0).toUpperCase() + s.slice(1);
  const placeName = s => NAMES[s] || (HEX.test(s) ? '' : cap(s.replace(/^respray_(ext|int|eng|chs|wheel|truckbed)_/, (m, k) => ({int: 'interior ', chs: 'chassis ', truckbed: 'truck bed ', wheel: 'wheel '}[k] || '')).replace(/bumper_f/, 'front bumper').replace(/bumper_r/, 'rear bumper').replace(/bonnet/, 'hood').replace(/\bboot/, 'trunk').replace(/grill/, 'grille').replace(/_/g, ' ')) + (/^respray_/.test(s) ? ' finish' : ''));
  // a place -> [tab, group]
  const WHERE = [[/^livery/, 'paint', 'livery'], [/^respray_int_/, 'interior', 'intcol'], [/^respray_wheel_/, 'wheels', 'wheels'], [/^(respray_|paint_|manufacturer_paint|main_trim)/, 'paint', 'finish'], [/^(4c41a65e|fb1f80ff|40665bb5)$/, 'car', 'handling'], [/^(engine|intakes|induction|boost|transmission|suspension|aero$|subframe)/, 'car', 'handling'],
    [/^wheel_/, 'wheels', 'fit'], [/^(rims|tyres|calipers|brakediscs|lights_rims|spare_wheels|sprocket|90c4ff07)/, 'wheels', 'wheels'], [/^(bike_|fuel_tank|7bd41e6f|983ba8fd|11480fe5)/, 'body', 'bike'], [/^(seat|interior|steering|doorcard|plaques|radio|horn)/, 'interior', 'interior'],
    [/^(3b15e7e2|2964c66a|6bb95519|lights|headlights|sirens|searchlight|exhaust_vfx|light_tint|indicator)/, 'lights', 'lights'], [/^plate/, 'plate', 'plate'], [/^(bumper|splitter|diffuser|grill|bullbars|skidplate|spoiler|050257b2)/, 'body', 'front'], [/^(roof|bonnet|snorkel|aerial|windows|8fa5bfc6)/, 'body', 'top'],
    [/^(truckbed|towing|exhaust|cargo|utility|turret|drag_chute|wheelie_bar|707a6c65)/, 'body', 'rear'], [/^(doors|boot|bodyshell|heli_body|wing|sidestep|mudflaps|arch_covers|curbfeelers|badges|sticker|flag|kits|body_kit|chassis|skirt|sign_mesh|46268fee)/, 'body', 'sides']];
  const whereOf = s => { const x = WHERE.find(([re]) => re.test(s)); return x ? [x[1], x[2]] : ['more', 'other']; };
  const TABS = [['car', 'car'], ['presets', 'star'], ['paint', 'brush'], ['wheels', 'wheel'], ['body', 'body'], ['lights', 'bulb'], ['interior', 'seat'], ['plate', 'plate'], ['merge', 'merge'], ['more', 'more']];
  const GROUPS = {paint: ['livery', 'finish'], wheels: ['wheels', 'fit'], body: ['front', 'sides', 'top', 'rear', 'bike'], lights: ['lights'], interior: ['interior', 'intcol'], plate: ['plate'], car: ['handling'], more: ['other', 'unseen']};
  const LOOK_GROUPS = ['work', 'police', 'air', 'road'];
  const LOOK_NAMES = {tow: ['Tow truck', "'70 Reclaimer Tow: the tow rig"], mixer: ['Cement mixer', 'Rubble: the cement drum'], tanker: ['Fuel tanker', 'Fuel trailer: the whole tank'], police: ['Police car', "'19 Buffalo: light bar, siren, push bar, police paint job"], slicktop: ['Unmarked police', "'19 Buffalo: hidden lights and siren, no light bar"], searchlight: ['Police spotlight', 'Stanier G2: the spotlight on the pillar'],
    clarion: ['Clarion top part', 'Clarion: its top part'], mast: ['Sailboat mast', 'Marquis: the mast and its ropes'], airboat: ['Airboat fan', 'Airgator: the big fan in its cage'], rollcage: ['Roll cage', 'V-STR: the cage'], swamproof: ['Swamp buggy roof', 'Swamp buggy: the roof'], snorkel: ['Snorkel (big)', 'Sandking XL'], snorkel2: ['Snorkel (Rancher)', "'86 Rancher"], snorkel3: ['Snorkel (Bison)', 'Bison 1800'],
    stacks: ['Smoke stacks (monster truck)', 'Marshall: two tall pipes'], stacks2: ['Smoke stacks in the bed', 'Kamacho: two pipes'], stack1: ['One tall smoke stack', "'82 Crawler"], mammatus1: ['Glitched tires 1', 'Mammatus paint job 1'], mammatus2: ['Glitched tires 2', 'Mammatus paint job 2'], mammatus3: ['Glitched tires 3', 'Mammatus paint job 3'], mammatus4: ['Glitched tires 4', 'Mammatus paint job 4'], mammatus5: ['Glitched tires 5', 'Mammatus paint job 5']};
  const I = d => `<svg class="ce-i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const IC = {car: I('<path d="M3 16.5v-4l2.4-.9L8 7.5h7l3.5 4 2.5 1v4h-2"/><path d="M9.3 16.5h5.4M3 16.5h1.7"/><circle cx="7" cy="16.7" r="2"/><circle cx="17" cy="16.7" r="2"/>'), star: I('<path d="m12 4 2.4 5 5.6.7-4.1 3.8 1.1 5.5-5-2.8L7 19l1.1-5.5L4 9.7 9.6 9z"/>'), brush: I('<path d="M19.5 4.5c-4 1-8 4.6-10 8.5l2 2c3.900-2 7.2-6.3 8-10.5z"/><path d="M9 14c-2.600 0-3.3 1.8-3.5 4-.1.9-.9 1.5-1.5 1.5 3 1 7.3.2 7-3.5"/>'),
    wheel: I('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="5.4"/><circle cx="12" cy="12" r="1.3"/><path d="M12 6.6v4M17 10.3l-3.8 1.300M15.2 16.3l-2.4-3.2M8.8 16.3l2.4-3.2M7 10.300l3.800 1.300"/>'), body: I('<path d="M4 17v-4.500l2-5A2.400 2.400 0 0 1 8.200 6h7.600A2.400 2.400 0 0 1 18 7.500l2 5V17M4 12.500h16M4 17h16"/><path d="M7 14.800h1.500M15.500 14.800H17"/>'), bulb: I('<path d="M4 7c5-2.500 9 0 9 5s-4 7.500-9 5z"/><path d="M16 8.500l4-1M16.500 12H21M16 15.500l4 1"/>'),
    seat: I('<path d="M8 4c2 0 2.500 1 2.700 3l.8 6h3.500c1.600 0 2 .8 2 2v1.500H9.500C8 16.500 7.300 15.800 7 14.500L5.800 7C5.500 5 6.300 4 8 4z"/><path d="M9 16.500V20M15.500 16.500V20M7.500 20h10"/>'), plate: I('<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M7 14v-4l2 2.500L11 10v4M14 10h3l-3 4h3"/>'), merge: I('<path d="M12 5v14M5 12h14"/>'), more: I('<path d="M4 7h9M17 7h3M4 12h3M11 12h9M4 17h11M19 17h1"/><circle cx="15" cy="7" r="1.800"/><circle cx="9" cy="12" r="1.800"/><circle cx="17" cy="17" r="1.800"/>'),
    x: I('<path d="m6 6 12 12M18 6 6 18"/>'), undo: I('<path d="M8 5 4 9l4 4"/><path d="M4 9h10a5 5 0 0 1 0 10H9"/>'), redo: I('<path d="m16 5 4 4-4 4"/><path d="M20 9H10a5 5 0 0 0 0 10h5"/>'), down: I('<path d="m7 10 5 5 5-5"/>'), check: I('<path d="m5 12.500 4.500 4.500L19 7.500"/>'), search: I('<circle cx="11" cy="11" r="6"/><path d="m20 20-4.500-4.500"/>'), copy: I('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h8"/>'), bin: I('<path d="M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13"/>'), room: I('<path d="M3 20V9l9-5 9 5v11M7 20v-7h10v7M7 16.500h10"/>'), parts: I('<path d="M14.500 6.500a4 4 0 0 0-5 5L4 17l3 3 5.500-5.500a4 4 0 0 0 5-5L15 12l-3-3z"/>')};

  // ---- the data: one answer for every save, kept for this page
  let D = null, busy = null, why = '';
  const pairs = b => { const out = []; for (let i = 0; i < b.length; i += 2) out.push(parseInt(b.slice(i, i + 2), 16)); return out; };
  function index(raw) {
    const home = new Map(), cars = raw.cars || {};
    for (const m of Object.keys(cars)) for (const [s, x] of Object.entries(cars[m])) { cars[m][s] = Array.isArray(x) ? x : chunk(x); for (const w of cars[m][s]) home.set(w, s); }
    const kinds = {};
    for (const [k, x] of Object.entries(raw.handling || {})) { const all = [...chunk(x.w), ...chunk(x.x)]; kinds[k] = {s: x.s, w: all}; for (const w of all) if (!home.has(w)) home.set(w, x.s); }
    for (const [s, x] of Object.entries(raw.ours || {})) for (const w of chunk(x)) if (!home.has(w)) home.set(w, s);
    const mount = new Map(); for (const [b, x] of Object.entries(raw.mounts || {})) for (const w of chunk(x)) mount.set(w, pairs(b));
    const ids = raw.ids || {}, byHash = new Map(); for (const [id, [h]] of Object.entries(ids)) if (!byHash.has(h)) byHash.set(h, id);
    const bikes = new Set(raw.bikes || []), bikeWords = new Set(), carWords = new Set(); for (const m of Object.keys(cars)) for (const ws of Object.values(cars[m])) for (const w of ws) (bikes.has(m) ? bikeWords : carWords).add(w);
    const names = Object.assign({}, raw.names); for (const [w, x] of Object.entries(raw.hwords || {})) names[w] = x[1];
    return {home, cars, kinds, mount, ids, byHash, bikes, bikeWords, carWords, names, hwords: raw.hwords || {}, places: raw.places || {}, bones: raw.bones || {}, finishes: (raw.finishes || []).map(f => ({...f, n: f.n.replace('Colour', 'Color')})).sort((a, b) => a.n.localeCompare(b.n, 'en', {numeric: true})), looks: raw.looks || [], ready: raw.ready || {}, stats: raw.stats || {}, draws: new Set(chunk(raw.draws)), models: raw.models || {}, donors: new Map()};
  }
  function load(h) {
    if (D) return Promise.resolve();
    return busy ||= (async () => {
      try { const raw = await h.request('careditor', {}); if (!raw || !raw.ok) throw new Error(raw?.error || 'data'); D = index(raw); why = ''; }
      catch (e) { why = String(e?.detail || e?.message || e); }
      busy = null;
    })();
  }
  // the models that have a part, those of our car list first
  function donorsOf(w) {
    const s = D.home.get(w);
    if (!D.donors.has(s)) { const m = new Map(); for (const h of Object.keys(D.cars)) for (const x of D.cars[h][s] || []) { if (!m.has(x)) m.set(x, []); m.get(x).push(h); } for (const l of m.values()) l.sort((a, b) => !D.byHash.has(a) - !D.byHash.has(b)); D.donors.set(s, m); }
    return D.donors.get(s).get(w) || (D.hwords[w]?.[0] ? [D.hwords[w][0]] : []);
  }
  // 'own' the car's own list, 'fits' the car has every point the part hangs on, 'set' a setting without a shape, 'maybe' not known or not there
  function gradeOf(hash, w) {
    const s = D.home.get(w);
    if ((D.cars[hash]?.[s] || []).includes(w)) return 'own';
    const need = D.mount.get(w), have = D.bones[hash];
    if (!D.draws.has(w) && !need) return 'set';
    if (!need || !have) return 'maybe';
    const bit = i => { const k = have.length - 1 - (i >> 2); return k >= 0 && (parseInt(have[k], 16) >> (i & 3) & 1) === 1; };
    return need.every(bit) ? 'fits' : 'maybe';
  }
  // engine/car_editor.py may(), the same answers: '' when the part may go on
  function mayNot(c, w, at) {
    const s = D.home.get(w);
    if (!s) return 'unknown';
    if (NEVER.test(s)) return 'never';
    if (c.factory.get(s) === w) return '';
    if (AIR.includes(c.kind)) return 'own_only';
    if ((D.cars[c.hash]?.[s] || []).includes(w)) return '';
    if (OWN_ONLY.includes(c.kind)) return 'own_only';
    if (NOT_FOREIGN.test(s)) return 'not_foreign';
    if (SHELLS.includes(s) && SHELLS.some(x => at.has(x) && at.get(x) !== w)) return 'shell';
    const bike = D.bikes.has(c.hash), bw = D.bikeWords.has(w), cw = D.carWords.has(w) || !bw;
    return bike !== bw && (bike || !cw) ? 'bike' : '';
  }
  const axle = s => /^(wheel_(?:width|size|rim_size|spacing|camber))(_front|_rear)?$/.exec(s);
  const clash = (a, b) => { const x = axle(a), y = axle(b); return !!x && !!y && a !== b && x[1] === y[1] && (!x[2] || !y[2]); };

  // ---- the car that is open
  const E = {h: null, el: null, id: '', own: '', tab: 'car', open: '', q: '', page: 1, side: 'mine', sideQ: '', fit: true, donor: '', foreign: '', hist: [], redo: [], base: new Map(), stage: null, stageEl: null, only: false, colour: '', code: '', focusWas: null, down: ''};
  const key = () => (E.own ? 'own:' + E.own : E.id);
  const T = (k, v) => { const all = window.CAREDITOR_COPY || {}, s = (all[E.h?.lang] || {})[k] ?? (all.en || {})[k] ?? k; return v ? String(s).replace(/\{(\w+)\}/g, (m, x) => (x in v ? v[x] : m)) : s; };
  const esc = s => E.h.esc(s);
  const itemOf = id => E.h.items().find(x => x.id === id) || null;
  // everything the page needs of the open car: what is on it (now), what the factory put there, what is picked (at: with the picks)
  function car() {
    const item = itemOf(E.id), own = (E.own && (item?.own || []).find(x => x.k === E.own)) || null, meta = D?.ids[E.id];
    if (!item || !meta || (E.own && !own)) return null;
    const words = own ? chunk(own.w) : chunk(E.base.get(E.id)), now = new Map();
    for (const w of words) { const s = D.home.get(w); if (s && !now.has(s)) now.set(s, w); }
    const factory = new Map(now);
    for (const [s, w] of Object.entries(own?.fd || {})) { if (w) factory.set(s, w); else factory.delete(s); }
    const s = E.h.studio.get(key()) || {}, c = {item, own, hash: meta[0], kind: meta[1], words, now, factory, s, air: AIR.includes(meta[1])};
    c.at = new Map(now);
    if (s.x) { c.at = new Map(); for (const w of chunk(s.x)) { const p = D.home.get(w); if (p) c.at.set(p, w); } }
    for (const [k, w] of Object.entries(s.m || {})) { const p = D.home.get(w) || D.places[k]; if (p) c.at.set(p, w); }
    for (const p of Object.keys(s.d || {})) { if (factory.has(p)) c.at.set(p, factory.get(p)); else c.at.delete(p); }
    for (const [p, w] of Object.entries(s.f || {})) { for (const x of [...c.at.keys()]) if (clash(x, p) && !isOwn(c, c.at.get(x))) c.at.delete(x); c.at.set(p, w); }
    if (s.l) { if (s.l === NONE) c.at.delete('livery'); else c.at.set('livery', s.l); }
    if (s.r) c.at.set('rims', s.r);
    // the places of the car with something to pick, and which of them the Car Studio has (place -> [its name there, its list])
    c.ours = new Map(); for (const [k, d] of Object.entries(item.studio?.mods || {})) { const p = D.places[k] || (d.opts[0] && D.home.get(d.opts[0][0])); if (p && !c.ours.has(p)) c.ours.set(p, [k, d]); }
    c.places = [...new Set(c.air ? c.ours.keys() : [...Object.keys(D.cars[c.hash] || {}), ...c.ours.keys(), ...Object.keys(s.f || {}), ...[...now.keys()].filter(p => !isOwn(c, now.get(p)) && donorsOf(now.get(p)).length)])].filter(p => !HIDE.test(p));
    // a list with nothing to change is no choice: its one part is on the car, and no other car's may go there
    c.places = c.places.filter(p => canOther(c, p) || (D.cars[c.hash]?.[p] || []).some(w => w !== c.now.get(p)) || (c.ours.get(p)?.[1].opts || []).some(o => o[0] !== c.now.get(p)) || c.at.get(p) !== c.factory.get(p));
    return c;
  }
  const isOwn = (c, w) => (D.cars[c.hash]?.[D.home.get(w)] || []).includes(w);
  // the car's own part, or one of the Car Studio's lists for this car (the upgrades every car may have)
  const isMine = (c, w) => isOwn(c, w) || (c.ours.get(D.home.get(w))?.[1].opts || []).some(o => o[0] === w);
  // a long carbon name, short: the weave and the shine
  const carbon = n => cap(String(n || '').replace(/(^| )(histr|offr)\b ?/gi, '$1').replace(/\b(Large )?(Twill Weave |Plain |Forged )?(Gloss|Dry|Matte) Carbon\b/gi, (m, big, weave, fin) => { const x = String(weave || '').trim().toLowerCase(); return `${x === 'forged' ? 'Forged carbon' : x === 'plain' ? 'Plain carbon' : 'Carbon'}${big ? ', large' : ''}, ${/gloss/i.test(fin) ? 'gloss' : 'matte'}`; }).trim());
  const nameOf = (c, w) => (c && E.h.partOf(c.item, w)) || carbon(D.names[w]) || (c && isOwn(c, w) ? T('option', {n: D.cars[c.hash][D.home.get(w)].indexOf(w) + 1}) : '');
  const carName = h => { if (!D.called) { const by = new Map(E.h.items().map(i => [i.id, i.game || i.name])); D.called = new Map([...Object.entries(D.models), ...[...D.byHash].filter(([, id]) => by.get(id)).map(([x, id]) => [x, by.get(id)])]); } return D.called.get(h) || ''; };
  const fullName = (c, w) => nameOf(c, w) || (carName(donorsOf(w)[0]) ? T('fromCar', {car: carName(donorsOf(w)[0])}) : T('otherPart'));
  function sorted(c, ws) {                                            // numbers in order, the rest as the game lists them
    const rows = ws.map((w, i) => { const n = String(nameOf(c, w) || ''); return {w, i, k: n.replace(/[-+]?\d+(\.\d+)?/g, '#'), v: (n.match(/[-+]?\d+(\.\d+)?/g) || []).map(Number)}; }), first = new Map(); for (const r of rows) if (!first.has(r.k)) first.set(r.k, r.i);
    return rows.sort((a, b) => first.get(a.k) - first.get(b.k) || a.v.reduce((r, x, i) => r || x - (b.v[i] || 0), 0) || a.i - b.i).map(x => x.w);
  }
  const placeText = (c, p) => { if (c && !c.called) { c.called = new Map(); const n = new Map(); for (const [x, k] of c.ours) { const s = E.h.slotName(k[0], k[1]); c.called.set(x, s); n.set(s, (n.get(s) || 0) + 1); } for (const [x, s] of c.called) if (n.get(s) > 1 && placeName(x)) c.called.delete(x); }      // two places, one name: the longer one
    return (c && c.called.get(p)) || placeName(p) || T('list', {n: p.slice(0, 4).toUpperCase()}); };

  // ---- a change: one step back and forth each
  const put = (k, v) => { if (v) E.h.studio.set(k, v); else E.h.studio.delete(k); };
  function edit(fn, {focus = '', whole = false} = {}) {
    const k = key(), was = JSON.stringify(E.h.studio.get(k) || null), s = JSON.parse(was) || {}, only = Object.keys(s).length;
    const shared = s.x; if (shared) s.x = shared;
    fn(s);
    // as the Car Studio: a pick of your own replaces a shared build; Bulletproof goes with it
    if (shared && s.x && (Object.keys(s).some(x => !['x', 'b'].includes(x)))) { if (s.b === '0' && !E.own) delete s.b; delete s.x; }
    for (const x of ['m', 'f', 'd']) if (s[x] && !Object.keys(s[x]).length) delete s[x];
    const now = Object.keys(s).length ? s : null, txt = JSON.stringify(now);
    if (txt === was || (!only && !now)) return false;
    if (Object.keys(s.f || {}).length > 60 || Object.keys(s.d || {}).length > 60) { say(T('tooMany')); return false; }
    put(k, now); E.hist.push([k, was, txt]); if (E.hist.length > 200) E.hist.shift(); E.redo = [];
    changed(focus, whole);
    return true;
  }
  function step(back) {
    const x = (back ? E.hist : E.redo).pop(); if (!x) return;
    E.h.plateClear(x[0]);
    (back ? E.redo : E.hist).push(x); put(x[0], JSON.parse(back ? x[1] : x[2]));
    const own = x[0].startsWith('own:') ? x[0].slice(4) : '', id = own ? E.h.items().find(i => (i.own || []).some(o => o.k === own))?.id : x[0];
    if (id && x[0] !== key()) { void pickCar(id, own); return; }
    changed('', true);
  }
  // a part on a place: w, null as it is on the car now, '' what the factory had. A part of the Car Studio's lists becomes its pick
  function setPart(c, p, w, s) {
    const now = c.now.get(p) || '', fac = c.factory.get(p) || '', k = c.ours.get(p);
    for (const [sl, x] of Object.entries(s.m || {})) if ((D.home.get(x) || D.places[sl]) === p) delete s.m[sl];
    for (const x of ['f', 'd']) if (s[x]) delete s[x][p];
    if (p === 'livery') delete s.l;
    if (w === null || w === now) return;
    if (w === '') { if (!now || now === fac) return; if (!fac) { (s.d ||= {})[p] = now; return; } w = fac; }
    if (p === 'livery' && (w === NONE || (c.item.studio?.paints || []).includes(w))) { s.l = w; return; }
    for (const x of Object.keys(s.f || {})) if (clash(x, p)) delete s.f[x];   // one size for both axles, or one each: the last click stays
    for (const [sl, x] of Object.entries(s.m || {})) if (clash(D.home.get(x) || D.places[sl] || '', p)) delete s.m[sl];
    if (k && k[1].opts.some(o => o[0] === w)) { (s.m ||= {})[k[0]] = w; return; }
    (s.f ||= {})[p] = w;
  }
  const changes = k => { const s = E.h.studio.get(k); return !s ? 0 : s.x ? 1 : ['r', 'l', 'p', 'b', 't'].filter(x => s[x]).length + ['m', 'f', 'd'].reduce((n, x) => n + Object.keys(s[x] || {}).length, 0); };
  const keys = () => [...E.h.studio.keys()].filter(k => changes(k) && (!k.startsWith('own:') || E.h.mine().some(m => 'own:' + m.k === k)));

  // ---- one-click looks: click on, click off
  const lookWords = L => chunk(L[3]);
  const lookOn = (c, L) => lookWords(L).every(w => c.at.get(D.home.get(w)) === w);
  const lookCan = (c, L) => lookWords(L).every(w => !mayNot(c, w, c.at));
  function toggleLook(c, L) {
    const on = lookOn(c, L), ws = lookWords(L);
    return edit(s => { for (const w of ws) { const p = D.home.get(w); setPart(c, p, on ? (c.now.get(p) === w ? '' : null) : w, s); } }, {focus: on || ws.length > 1 ? '' : ws.find(w => D.draws.has(w)) || '', whole: ws.length > 1});
  }
  // gloss carbon on every outside panel that can have it, from the car's own list and the Car Studio's; the same weave where there is one
  function carbonOf(c) {
    const todo = [];
    for (const p of c.places) if (FULL_CARBON.test(p)) {
      const l = [...(D.cars[c.hash]?.[p] || []).map(w => [w, D.names[w] || '']), ...(c.ours.get(p)?.[1].opts || []).map(o => [o[0], String(o[2] || '')])];
      const w = [/^(twill weave )?gloss carbon/i, /^large (twill weave )?gloss carbon/i, /gloss carbon/i].map(re => l.find(x => re.test(x[1]))).find(Boolean); if (w) todo.push([p, w[0]]);
    }
    return todo;
  }
  function carbonAll(c) {
    const todo = carbonOf(c);
    if (todo.length) edit(s => { for (const [p, w] of todo) setPart(c, p, w, s); }, {whole: true});
    return todo.length;
  }
  // everything back to what the car had from the factory (the plate stays)
  function stock(c) {
    const fixed = p => NEVER.test(p) || /^(plate_|manufacturer_paint_type|rims)/.test(p);
    return edit(s => {
      if (s.x && s.b === '0' && !E.own) delete s.b;                     // Off belongs to the shared build that goes
      delete s.r; delete s.t; delete s.l; delete s.x; s.m = {}; s.f = {}; s.d = {};
      for (const [p, w] of c.now) if (w !== c.factory.get(p) && !fixed(p)) setPart(c, p, '', s);
      for (const [p, w] of c.factory) if (!c.now.has(p) && !fixed(p)) setPart(c, p, w, s);
      const r = c.factory.get('rims'); if (r && r !== c.now.get('rims') && rimOn(c) && E.h.rims().some(q => q.h === r)) s.r = r;
    }, {whole: true});
  }
  // ---- presets: the parts that are not the factory's, under a name, in this browser; as a code of Save Garage (SGP)
  const presets = () => { try { const j = JSON.parse(localStorage.getItem(PRE) || '[]'); return Array.isArray(j) ? j.filter(p => p && typeof p.name === 'string' && HEX.test(p.model || '') && Array.isArray(p.w) && p.w.length && p.w.every(w => HEX.test(w))) : []; } catch { return []; } };
  const keepPresets = l => { try { localStorage.setItem(PRE, JSON.stringify(l.slice(0, 200))); return true; } catch { return false; } };
  const rimOn = c => (c.own ? c.own.rim : c.item.studio?.rim);       // a car without a wheel gets none (the engine's rule)
  const presetOf = c => [...c.at].filter(([p, w]) => w && w !== c.factory.get(p) && (p === 'rims' || !HIDE.test(p)) && !/^plate_/.test(p)).map(([, w]) => w).slice(0, 60);
  function applyWords(c, ws, whole = true) {                          // {n on, out left out}
    let out = 0; const rims = E.h.rims(), seen = new Set(), todo = [], at = new Map(c.at);
    for (const w of ws) {
      const p = D.home.get(w), own = p === 'livery' && (c.item.studio?.paints || []).includes(w);
      if (p === 'rims') { if (rimOn(c) && rims.some(r => r.h === w)) todo.push(['rims', w]); else out++; continue; }
      if (!p || seen.has(p) || [...seen].some(x => clash(x, p)) || (mayNot(c, w, at) && !own)) { out++; continue; }
      seen.add(p); at.set(p, w); todo.push([p, w]);
    }
    if (todo.length) edit(s => { for (const [p, w] of todo) if (p === 'rims') s.r = w; else setPart(c, p, w, s); }, {whole});
    return {n: todo.length, out};
  }
  async function codes() {
    if (window.SGShareCode && window.SGShareData) return window.SGShareCode;
    for (const f of ['sg3d/sharecode2-data.js', 'sg3d/sharecode2.js']) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = f; s.onload = ok; s.onerror = no; document.head.append(s); });
    return window.SGShareCode;
  }
  const crc = u8 => { let c = 0xffffffff; for (const b of u8) { c ^= b; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; } return (c ^ 0xffffffff) >>> 0; };
  // a pasted SGP1, 2 or 3 code -> {name, model, w: [parts]} or {err}
  function readCode(text, api) {
    const t = String(text || '').replace(/[\u00ad\u200b-\u200d\u2060\ufeff\s]/g, '').replace(/[\u2010-\u2015\u2212]/g, '-').replace(/^[`'"<\u201c\u201d]+|[`'">\u201c\u201d]+$/g, ''), m = /^SGP(\d{1,2})-([A-Za-z0-9_-]{8,6000})$/i.exec(t);
    if (!m || !/^[123]$/.test(m[1])) return {err: 'codeNot'};
    try {
      if (m[1] === '3') { const d = api.presetDecode(m[2]); return {name: d.name, model: d.model, w: d.items.map(x => x[1]).filter(w => HEX.test(w) && w !== NONE)}; }
      const u8 = Uint8Array.from(atob(m[2].replace(/-/g, '+').replace(/_/g, '/')), x => x.charCodeAt(0)), body = [...u8.slice(0, -4)], sum = [...u8.slice(-4)].reduce((a, b) => a * 256 + b, 0);
      if (crc([...('SGP' + m[1])].map(x => x.charCodeAt(0)).concat(body)) !== sum || body[0] !== Number(m[1])) return {err: 'codeBad'};
      let o = 1; const b = () => { if (o >= body.length) throw new Error('short'); return body[o++]; }, hx = () => [b(), b(), b(), b()].map(x => x.toString(16).padStart(2, '0')).join('');
      const nl = b(), name = new TextDecoder('utf-8', {fatal: true}).decode(Uint8Array.from(body.slice(o, o + nl))); o += nl;
      const model = hx(), w = [];
      if (m[1] === '1') for (let n = b(); n > 0; n--) { hx(); w.push(hx()); } else { for (let n = b(); n > 0; n--) w.push(hx()); for (let n = b(); n > 0; n--) { hx(); w.push(hx()); } }
      return {name: name.slice(0, 40), model, w: w.filter(x => x !== NONE)};
    } catch { return {err: 'codeBad'}; }
  }

  // ---- drawing: text for each part of the page
  const pic = (item, big = false) => E.h.pic(item, big);
  const chip = () => `<em class="trial-chip">${esc(E.h.trial)}</em>`;
  const btn = (act, ic, label, cls = '', more = '') => `<button type="button" class="ce-btn${cls}" data-ce="${act}" ${more}>${IC[ic] || ''}<span>${esc(label)}</span></button>`;
  function headHtml(c) {
    const l = keys(), n = l.reduce((a, k) => a + changes(k), 0), m = c && E.own && E.h.mine().find(x => x.k === E.own);
    return `<button type="button" class="ce-x" data-ce="close" aria-label="${esc(T('close'))}" title="${esc(T('close'))}">${IC.x}</button><h1 id="ce-title">${esc(T('title'))} ${chip()}</h1>
      <div class="ce-now">${c ? `<b>${esc(m?.name || c.item.game || c.item.name)}</b><small>${esc(E.own ? m?.where || '' : T('newCar'))}</small>${changes(key()) ? `<em class="ce-edited">${esc(T('edited'))}</em>` : ''}` : ''}</div>
      <div class="ce-count" role="status">${esc(T('changes', {n}))}<i></i>${esc(T('cars', {n: l.length}))}</div>${btn('undo', 'undo', T('undo'), '', E.hist.length ? '' : 'disabled')}${btn('redo', 'redo', T('redo'), '', E.redo.length ? '' : 'disabled')}${btn('done', 'check', T('done'), ' go')}`;
  }
  function listHtml() {
    const mine = E.h.mine(), q = E.h.norm(E.sideQ), all = E.side === 'all';
    const row = (item, own, name, sub) => { const k = own ? 'own:' + own : item.id, on = k === key(); return `<button type="button" class="ce-car${on ? ' on' : ''}" data-ce="car" data-id="${esc(item.id)}" data-own="${esc(own)}" aria-pressed="${on}"><span class="ce-pic">${pic(item)}</span><span class="ce-txt"><b>${esc(name)}</b><small>${esc(sub)}</small></span>${changes(k) ? `<i class="ce-dot" title="${esc(T('edited'))}"></i>` : ''}</button>`; };
    const cars = all ? E.h.items().filter(x => x.studio && (!q || E.h.norm(`${x.game || ''} ${x.name} ${x.maker || ''}`).includes(q))) : mine.filter(m => !q || E.h.norm(`${m.name} ${m.plate} ${m.where}`).includes(q));
    const rows = all ? cars.slice(0, 80).map(x => row(x, '', x.game || x.name, [E.h.cls(x.cls), x.maker].filter(Boolean).join(' · '))).join('') : cars.map(m => row(m.item, m.k, m.name, [/^BOB +RU *$/.test(m.plate || '') ? '' : m.plate, m.where].filter(Boolean).join(' · '))).join('');
    return `<div class="ce-side-tabs" role="tablist"><button type="button" role="tab" id="ce-s-mine" data-ce="side" data-v="mine" aria-selected="${!all}">${esc(T('yourCars'))} <small>${mine.length}</small></button><button type="button" role="tab" id="ce-s-all" data-ce="side" data-v="all" aria-selected="${all}">${esc(T('allCars'))}</button></div>
      <label class="ce-find">${IC.search}<input id="ce-side-q" type="search" value="${esc(E.sideQ)}" placeholder="${esc(T('findCar'))}" aria-label="${esc(T('findCar'))}" autocomplete="off" spellcheck="false"></label>${all ? `<p class="ce-hint">${esc(T('allNote'))}</p>` : ''}
      <div class="ce-cars" id="ce-cars">${rows || `<p class="ce-none">${esc(T(all || q ? 'noneFound' : 'noCars'))}</p>`}${cars.length > 80 && all ? `<p class="ce-none">${esc(T('typeMore', {n: cars.length - 80}))}</p>` : ''}</div>`;
  }
  const gradeChip = g => (!g || g === 'own' ? '' : `<em class="ce-g ${g}">${esc(T(g === 'fits' ? 'gFits' : g === 'set' ? 'gSet' : 'gMaybe'))}</em>`);
  const optBtn = (p, w, label, sub, on, g = '') => `<button type="button" class="ce-opt${on ? ' on' : ''}" data-ce="part" data-p="${esc(p)}" data-w="${esc(w)}" aria-pressed="${on}"><b>${esc(label)}</b>${sub || (g && g !== 'own') ? `<small>${sub ? `<span>${esc(sub)}</span>` : ''}${gradeChip(g)}</small>` : ''}</button>`;
  const rowBox = (id, p, label, value, small, open, set, body) => `<section class="ce-row${open ? ' open' : ''}${set ? ' set' : ''}"><button type="button" class="ce-row-b" id="ce-r-${esc(id)}" data-ce="open" data-p="${esc(p)}" aria-expanded="${open}"><b>${esc(label)}</b><span>${esc(value)}${small ? `<small>${esc(small)}</small>` : ''}</span><i aria-hidden="true">${IC.down}</i></button>${open ? body() : ''}</section>`;
  const finder = label => `<label class="ce-find">${IC.search}<input id="ce-q" type="search" value="${esc(E.q)}" placeholder="${esc(label)}" aria-label="${esc(label)}" autocomplete="off" spellcheck="false"></label>`;
  const moreBtn = n => (n > 0 ? `<button type="button" class="ce-more" data-ce="page">${IC.down}<span>${esc(T('showMore', {n}))}</span></button>` : '');
  const none = k => `<p class="ce-none">${esc(T(k))}</p>`, hint = (k, v) => `<p class="ce-hint">${esc(T(k, v))}</p>`;
  // the parts of other cars for one place, the ones that fit first
  function foreignOf(c, p) {
    const out = [], seen = new Set(D.cars[c.hash]?.[p] || []), kind = Object.values(D.kinds).find(k => k.s === p);
    for (const ws of [...Object.keys(D.cars).map(h => D.cars[h][p] || []), kind ? kind.w : []]) for (const w of ws) if (!seen.has(w)) { seen.add(w); if (!mayNot(c, w, c.at)) out.push([w, gradeOf(c.hash, w)]); }
    const rank = {fits: 0, set: 1, maybe: 2};
    return out.sort((a, b) => rank[a[1]] - rank[b[1]]);
  }
  const canOther = (c, p) => !c.air && !OWN_ONLY.includes(c.kind) && !NOT_FOREIGN.test(p);
  function rowHtml(c, p) {
    const w = c.at.get(p) || '', now = c.now.get(p) || '', fac = c.factory.get(p) || '', away = w && w !== fac && !isMine(c, w);
    const text = !w ? T('nothing') : w === fac ? [T('factory'), nameOf(c, w)].filter(Boolean).join(' · ') : fullName(c, w);
    return rowBox(p, p, placeText(c, p), text, away && nameOf(c, w) ? carName(donorsOf(w)[0]) : '', E.open === p, w !== now, () => {
      const own = sorted(c, c.air ? (c.ours.get(p)?.[1].opts || []).map(o => o[0]) : D.cars[c.hash]?.[p] || []), first = [];
      if (fac) first.push(optBtn(p, '', T('factory'), nameOf(c, fac), w === fac));
      else first.push(optBtn(p, now ? '' : '-', T('nothing'), T('factory'), !w));
      if (now && now !== fac) first.push(optBtn(p, '-', T('asItIs'), fullName(c, now), w === now));
      const names = own.map(x => nameOf(c, x)), list = own.filter(x => x !== fac && x !== now), other = E.foreign === p && canOther(c, p) ? foreignOf(c, p) : null;
      const q = E.h.norm(E.q), hits = other && other.filter(([x]) => !q || E.h.norm(`${nameOf(null, x)} ${donorsOf(x).slice(0, 6).map(carName).join(' ')}`).includes(q));
      return `<div class="ce-opts" role="group" aria-label="${esc(placeText(c, p))}">${first.join('')}${list.map(x => optBtn(p, x, nameOf(c, x), names.filter(n => n === nameOf(c, x)).length > 1 ? T('option', {n: own.indexOf(x) + 1}) : '', w === x)).join('')}</div>
        ${[...own, w].some(x => D.draws.has(x)) || /^respray_ext_(bonnet|roof|mirrors|bumper_[fr]|spoiler_body)$|exh_tips|brake_caliper|^suspension/.test(p) ? '' : hint('noDraw')}
        ${canOther(c, p) ? `<button type="button" class="ce-more${other ? ' on' : ''}" data-ce="foreign" data-p="${esc(p)}" aria-expanded="${!!other}">${IC.merge}<span>${esc(T('fromOthers'))}</span></button>` : ''}
        ${other ? `${finder(T('findPart'))}<div class="ce-opts" id="ce-hits">${hits.slice(0, E.page * ONE_PAGE).map(([x, g]) => { const n = nameOf(null, x), from = carName(donorsOf(x)[0]); return optBtn(p, x, n || from || T('otherPart'), n ? from : '', w === x, g); }).join('') || none('noneFound')}</div>${moreBtn(hits.length - E.page * ONE_PAGE)}` : ''}`;
    });
  }
  const GROUP_NOTE = {other: 'otherNote', unseen: 'unseenNote', fit: 'fitNote', handling: 'handNote'};
  function groupsHtml(c, tab) {
    const all = c.places.filter(p => whereOf(p)[0] === tab), extra = [];
    if (!c.air && !OWN_ONLY.includes(c.kind)) for (const p of tab === 'wheels' ? FIT : tab === 'car' ? HANDLING.map(k => D.kinds[k]?.s) : []) if (p && !all.includes(p)) extra.push(p);
    const group = p => { const g = whereOf(p)[1]; return g === 'other' && !placeName(p) && !(D.cars[c.hash]?.[p] || []).some(w => D.draws.has(w) || D.names[w]) ? 'unseen' : g; };
    return GROUPS[tab].map(g => { const ps = [...all, ...extra].filter(p => group(p) === g && p !== 'livery').sort((a, b) => !placeName(a) - !placeName(b) || placeText(c, a).localeCompare(placeText(c, b)));
      return ps.length ? `<h3>${esc(T('g_' + g))}<small>${ps.length}</small></h3>${GROUP_NOTE[g] ? hint(GROUP_NOTE[g]) : ''}${ps.map(p => rowHtml(c, p)).join('')}` : ''; }).join('');
  }
  const finishNow = c => D.finishes.find(f => f.p === PAINT3.map(p => c.now.get(p)).join('')) || null;
  const ball = n => (/chrome/i.test(n) ? 'chrome' : /brushed/i.test(n) ? 'brushed' : /flip|shift/i.test(n) ? 'flip' : /pearl/i.test(n) ? 'pearl' : /glitter/i.test(n) ? 'glit' : /matte/i.test(n) ? 'matte' : /satin/i.test(n) ? 'satin' : /metallic/i.test(n) ? 'metal' : 'gloss');
  const TAB = {
    car(c) {
      const st = D.stats[c.hash] || {}, rank = (k, v) => { const l = (D.rank ||= {})[k] ||= Object.values(D.stats).map(x => x[k]).filter(x => typeof x === 'number').sort((a, b) => a - b); return Math.max(3, Math.round(100 * l.filter(x => x < v).length / Math.max(1, l.length - 1))); };
      const bars = STATS.filter(([k]) => typeof st[k] === 'number').map(([k, n, u, d]) => `<div class="ce-bar"><span>${esc(n)}</span><i><b style="width:${Math.min(100, rank(k, st[k]))}%"></b></i><em>${esc(Number(st[k].toFixed(d)).toLocaleString('en-US') + u)}</em></div>`).join('');
      const a = E.h.armour(E.id, E.own), on = c.s.b || (a ? String(a.level) : '');
      const arm = a ? `<h3>${esc(T('armour'))}</h3><div class="ce-seg" role="group" aria-label="${esc(T('armour'))}">${[['0', 'armOff'], ['1', 'armOn'], ['2', 'armMax']].map(([v, l]) => `<button type="button" data-ce="arm" data-v="${v}" aria-pressed="${on === v}">${esc(T(l))}</button>`).join('')}</div>` : '';
      return `<div class="ce-card ce-sum"><span class="ce-pic">${pic(c.item)}</span><div><b>${esc(c.item.game || c.item.name)}</b><small>${esc([E.h.cls(c.item.cls), c.item.maker].filter(Boolean).join(' · '))}</small><small>${esc(T('lists', {n: c.places.length}))}</small></div></div>
        <div class="ce-acts">${btn('carbon', 'brush', T('carbonAll'), '', c.air || !carbonOf(c).length ? 'disabled' : '')}${btn('stock', 'car', T('allFactory'), '', c.air ? 'disabled' : '')}${btn('reset', 'undo', T('resetCar'), '', changes(key()) ? '' : 'disabled')}</div>
        ${arm}${bars ? `<h3>${esc(T('drives'))}</h3><div class="ce-card">${bars}${hint('drivesNote')}</div>` : ''}${groupsHtml(c, 'car')}`;
    },
    presets(c) {
      const mine = presets(), n = presetOf(c).length, can = !c.air && !OWN_ONLY.includes(c.kind);
      const look = L => { const on = lookOn(c, L), ok = on || lookCan(c, L), [name, text] = LOOK_NAMES[L[0]] || [L[0], '']; return `<button type="button" class="ce-look${on ? ' on' : ''}" data-ce="look" data-v="${esc(L[0])}" aria-pressed="${on}" ${ok ? '' : `disabled title="${esc(T('notThisCar'))}"`}><b>${esc(name)}</b><small>${esc(ok ? text : T('notThisCar'))}</small><i aria-hidden="true">${IC.check}</i></button>`; };
      const looks = can ? [...LOOK_GROUPS, 'glitch'].map(g => { const l = D.looks.filter(L => (LOOK_GROUPS.includes(L[1]) ? L[1] : 'glitch') === g); return l.length ? `<h4>${esc(T('l_' + g))}</h4><div class="ce-looks">${l.map(look).join('')}</div>` : ''; }).join('') : '';
      const R = readyOf(c), ready = [R.elegy.length ? ['elegy', 'rElegy', T('rElegyD', {n: R.elegy.length})] : 0, R.steer.length ? ['steer', 'rSteer', T('rSteerD')] : 0].filter(Boolean).map(([v, a, b]) => `<button type="button" class="ce-look" data-ce="ready" data-v="${v}"><b>${esc(T(a))}</b><small>${esc(b)}</small></button>`).join('');
      return `<h3>${esc(T('myPresets'))}</h3>${hint('presetNote')}<div class="ce-line"><input id="ce-pre-name" maxlength="40" placeholder="${esc(T('presetName'))}" aria-label="${esc(T('presetName'))}" autocomplete="off">${btn('preSave', 'star', T('save'), '', n ? '' : `disabled title="${esc(T('presetNone'))}"`)}</div>
        ${mine.map((p, i) => `<div class="ce-pre"><div><b>${esc(p.name)}</b><small>${esc([carName(p.model), T('parts', {n: p.w.length})].filter(Boolean).join(' · '))}</small></div>${btn('preUse', '', T('apply'), '', `data-i="${i}"`)}<button type="button" class="ce-ic" data-ce="preCode" data-i="${i}" aria-label="${esc(T('copyCode'))}" title="${esc(T('copyCode'))}">${IC.copy}</button><button type="button" class="ce-ic" data-ce="preDel" data-i="${i}" aria-label="${esc(T('remove'))}" title="${esc(T('remove'))}">${IC.bin}</button></div>`).join('')}
        ${E.code ? `<textarea class="ce-code" id="ce-code-out" readonly rows="2" aria-label="${esc(T('copyCode'))}">${esc(E.code)}</textarea>` : ''}<div class="ce-line"><input id="ce-code" placeholder="SGP3-…" aria-label="${esc(T('pasteCode'))}" autocomplete="off" spellcheck="false">${btn('preIn', '', T('import'))}</div>
        ${ready ? `<h3>${esc(T('ready'))}</h3><div class="ce-looks">${ready}</div>` : ''}${looks ? `<h3>${esc(T('looks'))}</h3>${hint('looksNote')}${looks}` : ''}`;
    },
    paint(c) {
      const ps = c.item.studio?.paints || [], cur = c.at.get('livery') || '', now = c.now.get('livery') || '', text = w => (!w ? T('noPaintJob') : ps.includes(w) ? E.h.paintName(c.item, w) : fullName(c, w));
      const own = ps.length || now ? rowBox('livery', 'livery', T('paintJob'), text(cur), '', E.open === 'livery', cur !== now, () => `<div class="ce-opts">${optBtn('livery', '-', T('asItIs'), text(now), cur === now)}${now ? optBtn('livery', NONE, T('noPaintJob'), '', !cur) : ''}${ps.filter(w => w !== now).map(w => optBtn('livery', w, text(w), '', cur === w)).join('')}</div>`) : none('noPaints');
      const can = !c.air && !c.own?.spray && PAINT3.every(p => c.now.has(p)), pick = c.s.t || finishNow(c)?.h || '', f = D.finishes.find(x => x.h === pick);
      const fin = l => `<div class="ce-opts">${l.map(x => `<button type="button" class="ce-opt ce-fin${pick === x.h ? ' on' : ''}" data-ce="finish" data-w="${x.h}" aria-pressed="${pick === x.h}"><i class="ce-ball ${ball(x.n)}"></i><b>${esc(x.n)}</b></button>`).join('')}</div>`;
      return `${own}${rowBox('fin', '#finish', T('finish'), f?.n || T('asItIs'), '', E.open === '#finish', !!c.s.t, () => (can ? `${hint('finishNote')}${fin(D.finishes.filter(x => !x.shift))}<h4>${esc(T('finishShift'))}</h4>${fin(D.finishes.filter(x => x.shift))}` : none(c.own?.spray ? 'finishSpray' : 'finishNo')))}${c.air ? '' : hint('colourNote')}${groupsHtml(c, 'paint')}`;
    },
    wheels(c) {
      const rims = E.h.rims(), cur = c.s.r || '', name = r => r.n || r.l, atR = rims.find(r => r.h === c.at.get('rims')), q = E.h.norm(E.q);
      return rowBox('rims', '#rims', T('rims'), atR ? name(atR) : T('asItIs'), String(rims.length || ''), E.open === '#rims', !!cur, () => { if (!rimOn(c)) return none('noRims');
        const l = rims.filter(r => !q || E.h.norm(`${r.n || ''} ${r.l} ${r.f}`).includes(q));
        return `${finder(T('findRim'))}<div class="ce-rims" id="ce-hits"><button type="button" class="ce-rim${cur ? '' : ' on'}" data-ce="rim" data-w="" aria-pressed="${!cur}"><span class="ce-pic">${IC.undo}</span><b>${esc(T('asItIs'))}</b></button>${l.slice(0, E.page * ONE_PAGE).map(r => `<button type="button" class="ce-rim${cur === r.h ? ' on' : ''}" data-ce="rim" data-w="${esc(r.h)}" aria-pressed="${cur === r.h}"><span class="ce-pic">${E.h.rimPic(r)}</span><b>${esc(name(r))}</b><small>${esc(r.f)}</small></button>`).join('')}</div>${moreBtn(l.length - E.page * ONE_PAGE)}`; }) + groupsHtml(c, 'wheels');
    },
    plate(c) { return E.h.plateHtml(E.id, E.own) + groupsHtml(c, 'plate'); },
    merge(c) {
      if (c.air || OWN_ONLY.includes(c.kind)) return none('ownOnly');
      const on = [...c.at].filter(([p, w]) => !isMine(c, w) && w !== c.factory.get(p) && !NEVER.test(p) && donorsOf(w).length);
      const mine = `<h3>${esc(T('onThis'))}<small>${on.length}</small></h3>${on.map(([p, w]) => `<div class="ce-pre"><div><b>${esc(placeText(c, p))}</b><small>${esc([nameOf(null, w), carName(donorsOf(w)[0])].filter(Boolean).join(' · '))}</small></div>${btn('off', '', T('takeOff'), '', `data-p="${esc(p)}"`)}</div>`).join('') || none('onNone')}`;
      if (E.donor) {
        const d = D.cars[E.donor] || {}, x = itemOf(D.byHash.get(E.donor)), ps = Object.keys(d).filter(p => !HIDE.test(p) && !NOT_FOREIGN.test(p)).sort((a, b) => !placeName(a) - !placeName(b) || placeText(c, a).localeCompare(placeText(c, b)));
        const rows = ps.map(p => { const l = d[p].filter(w => !isOwn(c, w) && (!mayNot(c, w, c.at) || c.at.get(p) === w)).map(w => [w, gradeOf(c.hash, w)]).filter(([, g]) => !E.fit || g !== 'maybe'); if (!l.length) return ''; const k = 'm:' + p, on1 = l.find(([w]) => c.at.get(p) === w);
          return rowBox(k, k, placeText(c, p), on1 ? nameOf(null, on1[0]) || T('onIt') : String(l.length), '', E.open === k, !!on1, () => `<div class="ce-opts">${l.map(([w, g], i) => optBtn(p, c.at.get(p) === w ? '-' : w, nameOf(null, w) || T('option', {n: i + 1}), '', c.at.get(p) === w, g)).join('')}</div>`); }).join('');
        return `${mine}<h3><button type="button" class="ce-back" data-ce="donor" data-v="">${esc(T('back'))}</button></h3>${x ? `<div class="ce-card ce-sum"><span class="ce-pic">${pic(x)}</span><div><b>${esc(x.game || x.name)}</b><small>${esc(E.h.cls(x.cls))}</small></div></div>` : ''}<button type="button" class="ce-sw" role="switch" data-ce="fit" aria-checked="${E.fit}"><span>${esc(T('onlyFits'))}</span><i></i></button>${rows || none('noneFound')}`;
      }
      const q = E.h.norm(E.q), all = donorCars(c), l = all.filter(x => !q || E.h.norm(x.name).includes(q));
      return `${mine}<h3>${esc(T('takeFrom', {n: all.length}))}</h3>${hint('mergeNote')}${finder(T('findCar'))}<div class="ce-cars wide" id="ce-hits">${l.slice(0, E.page * 40).map(x => `<button type="button" class="ce-car" data-ce="donor" data-v="${x.h}"><span class="ce-pic">${pic(x.item)}</span><span class="ce-txt"><b>${esc(x.name)}</b><small>${esc(T('fitN', {n: x.n}))}</small></span></button>`).join('') || none('noneFound')}</div>${moreBtn(l.length - E.page * 40)}`;
    },
  };
  const readyOf = c => ({elegy: chunk(D.ready.elegy?.w).filter(w => D.home.has(w) && !mayNot(c, w, c.at)), steer: chunk(D.ready.steer?.w).filter(w => D.home.has(w) && !mayNot(c, w, c.at)).slice(-1)});
  // the cars to take parts from, the ones with the most parts that fit this car first
  let donorMemo = {h: '', l: []};
  function donorCars(c) {
    if (donorMemo.h !== c.hash) { const c0 = {...c, at: c.now}; donorMemo = {h: c.hash, l: Object.keys(D.cars).filter(h => h !== c.hash && D.byHash.has(h)).map(h => { let n = 0; for (const [p, ws] of Object.entries(D.cars[h])) if (!HIDE.test(p) && !NOT_FOREIGN.test(p)) for (const w of ws) if (!isOwn(c, w) && !mayNot(c0, w, c.now) && gradeOf(c.hash, w) === 'fits') n++; const item = itemOf(D.byHash.get(h)); return {h, n, item, name: item ? item.game || item.name : ''}; }).filter(x => x.item && x.n).sort((a, b) => b.n - a.n || a.name.localeCompare(b.name))}; }
    return donorMemo.l;
  }
  const tabHtml = c => (TAB[E.tab] ? TAB[E.tab](c) : groupsHtml(c, E.tab)) || none('emptyTab');
  const moved = (c, t) => [...new Set([...c.at.keys(), ...c.now.keys()])].some(p => whereOf(p)[0] === t && !HIDE.test(p) && c.at.get(p) !== c.now.get(p));
  const tabSet = (c, t) => (t === 'plate' && !!c.s.p) || (t === 'car' && !!c.s.b) || (t === 'paint' && !!c.s.t) || (t === 'wheels' && !!c.s.r) || (t === 'merge' ? Object.entries(c.s.f || {}).some(([p, w]) => !isMine(c, w) && w !== c.factory.get(p)) : moved(c, t));

  // ---- the page itself
  const box = sel => E.el.querySelector(sel);
  function fill(sel, html) {                                          // new text in one part of the page; the scroll, the focus and the caret stay
    const el = box(sel); if (!el || el.__ce === html) return;
    const a = document.activeElement, inside = el.contains(a) && a !== el, id = inside ? a.id : '', ce = inside && !id ? {...a.dataset} : null, sel2 = id && typeof a.selectionStart === 'number' ? [a.selectionStart, a.selectionEnd] : null, top = el.scrollTop, keep = {};
    for (const x of ['ce-pre-name', 'ce-code']) { const n = document.getElementById(x); if (n && n.value && el.contains(n)) keep[x] = n.value; }
    el.innerHTML = html; el.__ce = html; el.scrollTop = top;
    for (const [x, v] of Object.entries(keep)) { const n = document.getElementById(x); if (n) n.value = v; }
    const back = id ? document.getElementById(id) : ce?.ce ? [...el.querySelectorAll(`[data-ce="${ce.ce}"]`)].find(x => ['p', 'w', 'v', 'i', 'id', 'own'].every(k => x.dataset[k] === ce[k])) : null;
    if (back) { back.focus({preventScroll: true}); if (sel2) try { back.setSelectionRange(...sel2); } catch { /* no text */ } } else if (inside) E.el.focus({preventScroll: true});
  }
  function draw(what = 'all') {
    if (!E.el) return;
    const c = D ? car() : null, ready = c && (E.own || E.base.has(E.id));
    if (what !== 'list') fill('.ce-head', headHtml(c));
    if (what !== 'body') { const top = box('#ce-cars')?.scrollTop || 0; fill('.ce-side', listHtml()); const n = box('#ce-cars'); if (n) n.scrollTop = top; }
    if (what === 'list') return;
    fill('.ce-tabs', TABS.map(([k, ic]) => `<button type="button" role="tab" id="ce-t-${k}" data-ce="tab" data-v="${k}" aria-selected="${E.tab === k}">${IC[ic]}<span>${esc(T('t_' + k))}</span>${ready && tabSet(c, k) ? '<i></i>' : ''}</button>`).join(''));
    fill('.ce-body', why ? `<p class="ce-none">${esc(T('noData'))} ${esc(why)}</p>${btn('again', '', T('again'))}` : !E.id ? none('pickCar') : !ready ? '<div class="ce-wait"><i></i><i></i><i></i></div>' : (c.s.x ? `<p class="ce-hint warn">${esc(T('sharedBuild'))}</p>` : '') + tabHtml(c));
  }
  function say(text) { const el = E.el && box('.ce-say'); if (!el) return; el.textContent = text; el.classList.add('on'); clearTimeout(E.sayT); E.sayT = setTimeout(() => el.classList.remove('on'), 4200); }
  function changed(focus, whole) { draw('pick'); show(focus, whole); clearTimeout(E.syncT); E.syncT = setTimeout(() => E.h?.sync(), 700); }

  // ---- the 3D car: one stage for as long as the page is open
  function show(focus = '', whole = false) {
    const c = E.el && D && car(), mid = c && box('.ce-3d'); if (!mid || !c || (!E.own && !E.base.has(E.id))) return;
    if (!E.h.in3d() || E.down) {
      if (E.stage) { E.stage.dispose(); E.stage = null; E.stageEl = null; }
      mid.innerHTML = `<div class="ce-flat">${pic(c.item, true)}${E.h.can3d() ? `${E.down === 'none' ? '' : btn('on3d', 'car', T(E.down ? 'again' : 'show3d'), ' go')}<small>${esc(T(E.down === 'none' ? 'no3d' : E.down ? 'bad3d' : 'ask3d'))}</small>` : ''}</div>`;
      return tools();
    }
    if (!E.stage) {
      mid.innerHTML = ''; E.stageEl = document.createElement('div'); E.stageEl.className = 'ce-stage'; mid.append(E.stageEl);
      const st = E.stage = window.Car3D.mount(E.stageEl, {lang: E.h.lang});
      st.on('failed', d => { if (E.stage !== st) return; E.down = d.reason === 'none' || d.reason === 'missing' ? 'none' : 'bad'; show(); });
      st.on('off', () => { if (E.stage !== st) return; E.h.off3d(); show(); });
      st.on('colour', d => { E.colour = d.colour; });
      st.on('ready', () => { if (E.stage === st) tools(); });
    }
    if (E.only) { E.only = false; E.stage.v?.only?.(false); }
    void E.stage.show(lookOf(c, focus, whole));
    tools();
  }
  // what the stage draws: the car's words, the Studio's picks with the parts of other cars among them, the finishes and the height
  function lookOf(c, focus, whole) {
    const s = c.s, m = {}, nowM = {}, finish = [], off = new Set(Object.values(s.d || {}));
    for (const [k, w] of Object.entries(s.m || {})) m[k] = w;
    for (const [p, w] of Object.entries(s.f || {})) if (D.draws.has(w)) m[p] = w;
    for (const [p, w] of c.now) if (p !== 'livery' && p !== 'rims' && !off.has(w) && D.draws.has(w) && c.at.get(p) === w) nowM[p] = w;
    for (const [p, w] of c.at) if (/^respray_/.test(p)) { const n = E.h.partOf(c.item, w, true) || D.names[w]; if (n) finish.push({place: p, part: w, name: n, picked: c.now.get(p) !== w}); }
    let ride = ''; for (const p of ['suspension', 'suspension_front', 'suspension_rear']) { const w = c.at.get(p), n = String((w && E.h.partOf(c.item, w, true)) || D.names[w] || ''), y = /^(lower|rais)\w* ([\d.]+)$/i.exec(n); if (y && !ride) ride = `${/^l/i.test(y[1]) ? 'Lowered' : 'Raised'} ${Math.round(y[2].includes('.') ? y[2] * 100 : Number(y[2]))}`; }
    const drop = new Set([...c.now].filter(([p, w]) => c.at.get(p) !== w && !c.at.has(p)).map(([, w]) => w));
    return {id: E.id, kind: c.item.cls, words: c.words.filter(w => !off.has(w) && !drop.has(w)), pick: {x: s.x || '', r: s.r || '', l: s.f?.livery ? '' : s.l || '', m}, rims: new Set(E.h.rims().map(r => r.h)), now: {m: nowM, l: s.f?.livery ? '' : c.now.get('livery') || ''}, finish, ride, coat: (s.t ? D.finishes.find(f => f.h === s.t) : finishNow(c))?.n || '', colour: c.air ? '' : E.colour, fixed: c.air ? E.h.airColour : '',
      focus, whole, names: w => (D.home.has(w) ? `${placeText(c, D.home.get(w))}: ${fullName(c, w)}` : ''), place: p => placeText(c, D.places[p] || p)};
  }
  function tools() {
    const el = box('.ce-tools'); if (!el) return;
    const on = !!E.stage?.v, room = !!E.stage?.opt?.room, c = D && car();
    el.innerHTML = on ? `<button type="button" data-ce="only" aria-pressed="${E.only}" ${c && Object.keys(c.s).length ? '' : 'disabled'}>${IC.parts}<span>${esc(T('partsOnly'))}</span></button><button type="button" data-ce="room" aria-pressed="${room}">${IC.room}<span>${esc(T('workshop'))}</span></button>` : '';
  }
  const VIEW = {wheels: 'wheels', interior: 'inside', plate: 'back', lights: 'front', body: 'front', paint: 'front'};

  async function pickCar(id, own) {
    Object.assign(E, {id, own, open: '', q: '', page: 1, donor: '', foreign: '', colour: '', down: E.down === 'none' ? '' : E.down, code: ''});
    draw();
    if (!D) { await load(E.h); if (!E.el) return; draw(); }
    if (D && !own && !E.base.has(id)) {
      try { const r = await E.h.request('careditor_car', {id}); E.base.set(id, r?.ok ? r.w : ''); } catch (e) { why = String(e?.message || e); }
      if (!E.el || E.id !== id || E.own) return;
      draw();
    }
    if (E.el && E.id === id && E.own === own) show('', true);
  }
  function open(h, id = '', own = '') {
    E.h = h; why = '';
    if (!E.el) {
      E.focusWas = document.activeElement?.id || '';
      E.el = document.createElement('div'); E.el.id = 'ce-root'; E.el.className = 'ce'; E.el.setAttribute('role', 'dialog'); E.el.setAttribute('aria-modal', 'true'); E.el.setAttribute('aria-labelledby', 'ce-title'); E.el.tabIndex = -1;
      E.el.innerHTML = '<header class="ce-head"></header><div class="ce-grid"><aside class="ce-side"></aside><main class="ce-mid"><div class="ce-3d"></div><div class="ce-tools" role="group"></div><div class="ce-say" role="status"></div></main><section class="ce-right"><div class="ce-tabs" role="tablist"></div><div class="ce-body" role="tabpanel"></div></section></div>';
      document.body.append(E.el); document.documentElement.classList.add('ce-on');
      E.el.addEventListener('click', click); E.el.addEventListener('input', input); E.el.addEventListener('keydown', keydown);
    }
    E.hist = []; E.redo = []; E.sideQ = '';
    const mine = h.mine(), m = own ? mine.find(x => x.k === own) : id ? null : mine[0];
    E.side = m ? 'mine' : 'all';
    const at = m ? [m.item.id, m.k] : [id || h.items().find(x => x.studio)?.id || '', ''];
    E.el.focus({preventScroll: true});
    h.loadRims().then(() => { if (E.el) draw('body'); });
    h.render();
    return pickCar(...at);
  }
  function close() {
    if (!E.el) return;
    E.stage?.dispose(); E.stage = null; E.stageEl = null;
    clearTimeout(E.syncT); E.el.remove(); E.el = null; document.documentElement.classList.remove('ce-on');
    E.h.sync(); E.h.render(); (document.getElementById(E.focusWas) || document.getElementById('ce-open'))?.focus?.({preventScroll: true});
  }
  function done() {
    const bad = E.h.plateBad();
    if (bad) {                                                          // the car whose plate is not finished comes back
      const k = bad.k, own = k.startsWith('own:') ? k.slice(4) : '', id = own ? E.h.items().find(i => (i.own || []).some(o => o.k === own))?.id : k; E.tab = 'plate';
      if (id && k !== key()) void pickCar(id, own); else draw();
      say(bad.text); return;
    }
    // a new car somebody took off the list earlier stays off: only those worked on now go on it
    const now = new Set([...E.hist, ...E.redo].map(x => x[0])), l = keys().filter(k => k.startsWith('own:') || now.has(k) || E.h.listed(k)), out = l.filter(k => !k.startsWith('own:') && !E.h.add(k));
    close();
    if (out.length) E.h.toast(T('noRoom', {n: out.length}), 'error'); else if (l.length) E.h.toast(T('saved', {n: l.length}));
  }
  let typing = 0;
  function input(e) {
    const t = e.target, later = fn => { clearTimeout(typing); typing = setTimeout(() => E.el && fn(), 140); };
    if (t.id === 'ce-side-q') { E.sideQ = t.value; later(() => draw('list')); }
    else if (t.id === 'ce-q') { E.q = t.value; E.page = 1; later(() => draw('body')); }
    else if (t.id === 'ce-plate') {
      t.value = t.value.toUpperCase().replace(/[^A-Z0-9 ]/g, '').slice(0, 8);
      const v = E.h.plateSend(E.id, E.own, t.value), x = E.h.plateSay(E.id, E.own, t.value), el = box('#ce-plate-say'), look = box('#ce-plate-show'), k = key(), was = JSON.stringify(E.h.studio.get(k) || null), s = JSON.parse(was) || {};
      if (v) { if (s.x) { delete s.x; if (s.b === '0' && !E.own) delete s.b; } s.p = v; } else delete s.p;
      put(k, Object.keys(s).length ? s : null);
      const last = E.hist[E.hist.length - 1], now = JSON.stringify(E.h.studio.get(k) || null);       // one step back for the whole word
      if (now !== was) { if (last && last[3] === 'plate' && last[0] === k) last[2] = now; else E.hist.push([k, was, now, 'plate']); E.redo = []; }
      if (look) look.innerHTML = E.h.plateLook(E.id, E.own, t.value);
      if (el) { el.textContent = x.text; el.className = 'ce-hint ' + x.cls; }
      fill('.ce-head', headHtml(car()));
    }
  }
  function keydown(e) {
    if (e.defaultPrevented) return;
    const id = e.target.id || '', text = /^(INPUT|TEXTAREA)$/.test(e.target.tagName || '');
    e.stopPropagation();
    if (e.key === 'Escape') { e.preventDefault(); if (E.open) { const p = E.open; E.open = ''; draw('body'); document.getElementById('ce-r-' + ({'#rims': 'rims', '#finish': 'fin'}[p] || p))?.focus?.({preventScroll: true}); } else close(); return; }
    if ((e.ctrlKey || e.metaKey) && !text && /^[zy]$/i.test(e.key)) { e.preventDefault(); step(!(e.shiftKey || /y/i.test(e.key))); return; }
    if (e.key === 'Enter' && id === 'ce-code') { box('[data-ce="preIn"]')?.click(); return; }
    if (e.key === 'Enter' && id === 'ce-pre-name') { box('[data-ce="preSave"]')?.click(); return; }
    if (e.target.getAttribute?.('role') === 'tab' && /^Arrow(Left|Right)$/.test(e.key)) { const l = [...e.target.parentElement.querySelectorAll('[role=tab]')], n = l[(l.indexOf(e.target) + (e.key === 'ArrowRight' ? 1 : -1) + l.length) % l.length], to = n.id; e.preventDefault(); n.focus(); n.click(); document.getElementById(to)?.focus(); return; }
    if (e.key === 'Tab') { const l = [...E.el.querySelectorAll('button:not(:disabled),input,textarea,[tabindex="0"]')].filter(x => x.offsetParent), a = document.activeElement; if (e.shiftKey && (a === l[0] || a === E.el)) { e.preventDefault(); l[l.length - 1]?.focus(); } else if (!e.shiftKey && a === l[l.length - 1]) { e.preventDefault(); l[0]?.focus(); } }
  }
  const told = r => say(r.n ? T(r.out ? 'someLeft' : 'putOn', {n: r.n, m: r.out}) : T('noneFit'));
  function click(e) {
    const b = e.target.closest?.('[data-ce]'); if (!b || b.disabled || !E.el.contains(b)) return;
    const a = b.dataset.ce, v = b.dataset.v || '', w = b.dataset.w || '', p = b.dataset.p || '';
    if (a === 'close') return close();
    if (a === 'done') return done();
    if (a === 'undo' || a === 'redo') return step(a === 'undo');
    if (a === 'again') { why = ''; return void pickCar(E.id, E.own); }
    if (a === 'side') { E.side = v; E.sideQ = ''; return draw('list'); }
    if (a === 'car') { if ((b.dataset.own ? 'own:' + b.dataset.own : b.dataset.id) !== key()) void pickCar(b.dataset.id, b.dataset.own || ''); return; }
    if (a === 'on3d') { E.down = ''; E.h.on3d(); return show('', true); }
    const c = D && car(); if (!c) return;
    if (a === 'tab') { const was = E.tab; Object.assign(E, {tab: v, open: '', q: '', page: 1, donor: '', foreign: ''}); draw('body'); box('.ce-body').scrollTop = 0; if (E.stage?.shown && v !== was) { if (VIEW[v]) E.stage.view(VIEW[v]); else if (VIEW[was]) E.stage.view('front'); } return; }
    if (a === 'open') {
      Object.assign(E, {open: E.open === p ? '' : p, foreign: '', q: '', page: 1}); draw('body'); if (!E.open) return;
      const el = document.getElementById(b.id), y = box('.ce-body'), r = el?.getBoundingClientRect(), z = y.getBoundingClientRect(); if (r && (r.top > z.bottom - 180 || r.top < z.top)) y.scrollTop += r.top - z.top - 8;
      if (E.stage?.shown) E.stage.view(p === '#rims' ? 'wheels' : p === '#finish' ? 'front' : window.Car3D.placeView(p.replace(/^m:/, '')));
      return;
    }
    if (a === 'foreign') { Object.assign(E, {foreign: E.foreign === p ? '' : p, q: '', page: 1}); return draw('body'); }
    if (a === 'page') { E.page++; return draw('body'); }
    if (a === 'donor') { Object.assign(E, {donor: v, open: '', q: '', page: 1}); draw('body'); box('.ce-body').scrollTop = 0; return; }
    if (a === 'fit') { E.fit = !E.fit; return draw('body'); }
    if (a === 'part') { const x = w === '-' ? null : w; return void edit(s => setPart(c, p, x, s), {focus: x && x !== NONE && D.draws.has(x) ? x : ''}); }
    if (a === 'off') return void edit(s => setPart(c, p, c.at.get(p) === c.now.get(p) ? '' : null, s), {whole: true});
    if (a === 'rim') return void edit(s => { if (w && w !== c.now.get('rims')) s.r = w; else delete s.r; }, {focus: w});
    if (a === 'finish') return void edit(s => { if (w === finishNow(c)?.h || s.t === w) delete s.t; else s.t = w; });
    if (a === 'arm') { const x = E.h.armour(E.id, E.own); return void edit(s => { if (x && v === String(x.level)) delete s.b; else s.b = v; }); }
    if (a === 'look') { const L = D.looks.find(x => x[0] === v); if (L) toggleLook(c, L); return; }
    if (a === 'ready') return told(applyWords(c, readyOf(c)[v] || []));
    if (a === 'carbon') return told({n: carbonAll(c), out: 0});
    if (a === 'stock') { if (!stock(c)) say(T('isFactory')); return; }
    if (a === 'reset') return void edit(s => { for (const x of Object.keys(s)) delete s[x]; E.h.plateClear(key()); }, {whole: true});
    if (a === 'keep') return void edit(s => { if (s.p === w) delete s.p; else s.p = w; });
    if (a === 'only') { E.only = !E.only; E.stage?.v?.only?.(E.only); return tools(); }
    if (a === 'room') { E.stage?.set({room: !E.stage.opt.room}); return tools(); }
    const i = Number(b.dataset.i), mine = presets();
    if (a === 'preSave') { const n = box('#ce-pre-name'), x = {name: String(n?.value || '').trim().slice(0, 40) || (c.item.game || c.item.name).slice(0, 40), model: c.hash, w: presetOf(c)}; if (!x.w.length) return; if (n) n.value = ''; say(keepPresets([x, ...mine]) ? T('presetKept', {name: x.name}) : T('presetFull')); return draw('body'); }
    if (a === 'preUse' && mine[i]) return told(applyWords(c, mine[i].w));
    if (a === 'preDel' && mine[i]) { mine.splice(i, 1); keepPresets(mine); E.code = ''; return draw('body'); }
    if (a === 'preCode' && mine[i]) return void codes().then(api => { E.code = api.presetEncode({name: mine[i].name, model: mine[i].model, items: mine[i].w.map(x => ['', x])}); draw('body'); box('#ce-code-out')?.select(); return navigator.clipboard?.writeText(E.code).then(() => say(T('copied')), () => {}); }).catch(() => say(T('codeBad')));
    if (a === 'preIn') return void codes().then(api => {
      const el = box('#ce-code'), r = readCode(el?.value, api); if (r.err) return say(T(r.err));
      const ok = r.w.filter(x => D.home.has(x)).slice(0, 60); if (!ok.length) return say(T('codeBad'));
      el.value = ''; keepPresets([{name: r.name || T('presetShared'), model: r.model, w: ok}, ...presets()]); told(applyWords(car(), ok)); draw('body');
    }).catch(() => say(T('codeBad')));
  }

  // the category's own page in the editor: what it is, one button, your cars
  function tile(h) {
    E.h = h;
    const mine = h.mine(), n = keys().length, off = h.ready() ? '' : 'disabled';
    return `<div class="ce-intro"><div class="ce-intro-pic" aria-hidden="true"></div><div class="ce-intro-t"><h2>${esc(T('title'))} ${chip()}</h2><p>${esc(T('intro'))}</p><ul>${['i1', 'i2', 'i3', 'i4'].map(k => `<li>${IC.check}<span>${esc(T(k))}</span></li>`).join('')}</ul><div class="ce-acts"><button type="button" class="ce-btn go big" id="ce-open" data-action="carEditor" ${off}>${IC.car}<span>${esc(T('openIt'))}</span></button>${n ? `<em class="ce-edited">${esc(T('carsChanged', {n}))}</em>` : ''}</div></div></div>
      ${mine.length ? `<h3 class="ce-h">${esc(T('yourCars'))} <small>${mine.length}</small></h3><div class="ce-mine">${mine.map(m => `<button type="button" class="ce-card-b${changes('own:' + m.k) ? ' set' : ''}" id="ce-m-${esc(m.k)}" data-action="carEditor" data-id="${esc(m.item.id)}" data-own="${esc(m.k)}" ${off}><span class="ce-pic">${h.pic(m.item)}</span><b>${esc(m.name)}</b><small>${esc([m.plate, m.where].filter(Boolean).join(' · '))}</small></button>`).join('')}</div>` : ''}<p class="ce-hint">${esc(T('credit'))}</p>`;
  }
  // the words of the picks f, d and t for the Review list
  function summary(h, s) {
    E.h = E.h || h;
    if (!D) { const n = Object.keys(s.f || {}).length + Object.keys(s.d || {}).length + (s.t ? 1 : 0); return n ? [T('parts', {n})] : []; }
    const at = p => placeName(p) || T('list', {n: p.slice(0, 4).toUpperCase()});
    return [...Object.entries(s.f || {}).map(([p, w]) => { const n = carbon(D.names[w]) || carName(donorsOf(w)[0]); return at(p) + (n ? ': ' + n : ''); }), ...Object.keys(s.d || {}).map(p => `${at(p)}: ${T('takeOff')}`), ...(s.t ? [`${T('finish')}: ${D.finishes.find(f => f.h === s.t)?.n || ''}`] : [])];
  }
  // the place of a slot of the Car Studio; one without a name of its own there (Wheelie Bar): where its first part goes
  const placeOf = slot => { if (!D) return ''; if (D.places[slot] || slot === 'livery') return D.places[slot] || slot;
    for (const i of E.h?.items() || []) { const o = i.studio?.mods?.[slot]?.opts?.[0], p = o && D.home.get(o[0]); if (p) return p; } return ''; };
  window.CarEditor = {open, close, isOpen: () => !!E.el, tile, summary, placeOf, words: h => { E.h = h; return {name: T('title'), hint: T('hint')}; },
    _test: {index, set: d => { D = d; donorMemo = {h: '', l: []}; }, data: () => D, E, T, car, setPart, edit, step, mayNot, gradeOf, readCode, placeName, whereOf, clash, applyWords, presetOf, lookOf, toggleLook, carbonAll, stock, foreignOf, donorCars, donorsOf, TAB, TABS, GROUPS, LOOK_NAMES, tabHtml, FIT}};
})();
