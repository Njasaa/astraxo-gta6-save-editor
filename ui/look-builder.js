'use strict';
// 2.0.1 Look builder (Trial; the owner, 2026-12-17: "exactly the same, just in our theme", "very clean, very organized, very
// smooth", the figure "not a cheap dummy, something really really nice"). Astra XO by JazzBuzz, GPL-3.0. A sub tab of Looks.
// The page and its flow follow another look tool's, with its maker's permission (credits: NOTICE.md and README, on GitHub
// only; no names in the page). Restyled to this app: ui/look-builder.css.
//
// FOUR PANELS. The slot rail (sections and their slots, each with a count and a dot when picked), the shelf (search every
// part, All / Favourites / On the figure, three cards a row, Show more), the figure (3D, the camera bar at the bottom:
// Body, Head, Top, Legs, Feet, Back, Spin) and Your look (Undo, Redo, Clear, the hair colour row, one row a piece with its
// style stepper, colour dots, lock, remove and heart, Save this look). The bar on top: Lucia | Jason, Start from now,
// Surprise me, Non-stop, Wild ideas, My looks, Look # (a ready-made look by its number), Photo, Put in my save, How it works.
//
// WHAT IS OFFERED is what this editor can show and write: Faces & heads and Bodies & monsters are Characters looks
// (engine/characters.py), on the figure with their own head, body and hair (Stage3D's npc option); hair, beards, brows and
// lashes from the barber (Hair editor) and from other characters (ui/look-parts.js); the tattoos the parlours sell, by body part,
// to put on and take off (the Tattoo editor's list, read through ui/body-tattoos.js, on the figure by ui/stage3d-ink.js); tattoos and
// skin of other characters;
// clothes from the Fitting room's catalogue (ui/outfit-catalog.js), costume pieces of other characters too. Nothing 18+.
// The ready-made look numbers: ui/look-builder-data.js (tools/gen_look_builder_data.py).
//
// It keeps a DRAFT and writes nothing itself. "Put in my save" hands each part to the writer that already does it, so Prepare
// changes writes them with the existing, tested code:
//   a face, an alien or a monster   Characters' own pick (as a click on its card), "with their clothes" as its own switch
//   barber hair, beard, brows, lashes   the Hair editor's basket (basket.hair)
//   tattoos                         the Tattoo editor's picks (basket.tatAdd, tatOff)
//   other characters' parts         ui/look-parts.js (LookParts.set: the same rules as a click on its card)
//   clothes                         ONE free outfit place: the Outfits page's free place (ten at most), the Outfit editor's
//                                   own check (/api/outfit_editor_check), then the Outfits page's put (as Share codes)
// The engine's rules are kept on the page: with a face, no hair or parts for that character in the same upload (a face brings
// its own); barber hair and another character's hair never together.
//
//   window.LookBuilder.pane(h)   the category's HTML        .after(root, h)   mount and feed the figure after each draw
//   .action(name, el, h) -> bool  its lkb* buttons          .input(el, h) -> bool  the search and the Look # box
//   .reset()  another save: drafts and reads go             .words()  its English words (ui/selftest.cjs)
(() => {
  const WHO_KEY = ['lucia', 'jason'], HEX8 = /^[0-9a-f]{8}$/, GENERIC = 'cbe62f7c', BASE = '44e21c90', MAX_LOOK = 60, SHOW = 45, HIST = 80;
  const FAV = 'axo.lookBuilder.favs.v1', MINE = 'axo.lookBuilder.mine.v1', MINE_MOST = 40;
  const PIC = /^(?:playas-mandy|characters\/[a-z0-9_]{2,24})\.webp$/, CREDIT = 'via six.mics.dev (Mic Scripts)';
  const ADULT = /\b(nud(e|ist)|naked|g-?string|thong|lingerie|strip(per|tease)|pasties|topless|bra|bikini|underwear|briefs|panties|boxers)\b/i;
  const ALLOWED = ['unwritten_garment', 'untested_state'];       // what the Outfit editor writes when a place allows costume pieces
  const EN = {name:'Look builder', hint:'Build a look piece by piece on the 3D figure',
    trial:'Trial: keep a backup of your save. Nobody has tried every mix in the game yet.',
    lucia:'Lucia', jason:'Jason', fromNow:'Start from now', surprise:'Surprise me', nonstop:'Non-stop', ideas:'Wild ideas', mine:'My looks',
    lookNo:'Look #', lookNoHelp:'Start from a ready-made look by its number', go:'Go', photo:'Photo', put:'Put in my save', help:'How it works',
    search:'Search every part (press /)', all:'All', favs:'Favourites', fig:'On the figure', more:'Show more ({n})',
    costume:'Costume pieces', costumeHelp:'Pieces only other characters wear. They go in the save, but the game may not show them on you.',
    sec_head:'Head', sec_headgear:'Masks & headgear', sec_tops:'Tops', sec_legs:'Bottoms & feet', sec_hands:'Hands & jewellery', sec_gear:'Armour & gear',
    sec_skin:'Skin & tattoos', sec_npc:'Other characters’ clothes', sec_bodies:'Bodies & monsters',
    s_face:'Faces & heads', s_hair:'Hair', s_beard:'Beards', s_brows:'Brows', s_lashes:'Lashes', s_tattoos:'Others’ tattoos', s_tat:'Tattoo: {place}', s_skin:'Skin details', s_monster:'Aliens & monsters',
    other:'Other', results:'Search results', styles:'{n} styles', worn:'Worn by {list}',
    cam_full:'Body', cam_face:'Head', cam_top:'Top', cam_legs:'Legs', cam_feet:'Feet', cam_back:'Back', cam_spin:'Spin',
    yours:'Your look', undo:'Undo', redo:'Redo', clear:'Clear', save:'Save this look', count:'{n} pieces on', countOne:'1 piece on', empty:'Pick parts on the left, or press Surprise me.',
    style:'style {k} of {n}', colour:'colour {k} of {n}', prev:'Previous', next:'Next', take:'Remove', lock:'Lock: keep it through Surprise me and Clear', unlock:'Locked: stays through Surprise me and Clear',
    favAdd:'Add to favourites', favDel:'Remove from favourites', hairColour:'Hair colour', beardColour:'Beard colour', minec:'Mine', minecHelp:'Keep the colour the save has',
    tagSave:'goes in your save', tagNoFig:'goes in your save · not on the figure', tagCostume:'costume piece: may not show', tagFace:'face, hair and body',
    dressed:'With their clothes', faceRule:'A face brings its own hair: hair, beards, brows, lashes, tattoos and skin of others stay as that face has them.',
    nothingHere:'Nothing here for {who}.', noneQ:'Nothing found for “{q}”.', noneFav:'Tap the star on any part to keep it here.', loading:'Loading…', failed:'This list could not be read.', retry:'Try again',
    noHair:'The hair of this save can’t be changed here.',
    show3d:'Show {who} in 3D', ask3d:'The 3D figure downloads its models from savegarage.dev.', failed3d:'The 3D figure could not be shown here.', figHelp:'{who}: drag to turn, wheel to zoom.',
    tatBare:'Clothes are off the figure while you pick tattoos. They stay in your look.', tatUnder:'Tattoos under clothes can’t be seen.',
    no3d:'Not on the figure: {list}', faceNo3d:'{name}: not on the figure yet', saved:'Saved in My looks (on this PC only).', mineNone:'No saved looks yet. Press Save this look.',
    use:'Use', del:'Delete', close:'Close', ideasHead:'Wild ideas', ideasNote:'A monster or an alien with clothes of a theme. Press one, then change what you like.',
    lookNoBad:'No ready-made look {n} for {who}. Try another number.', lookNoOk:'Look {n}: {name}.',
    putHead:'Put this look in your save', putNote:'Then press {button} and upload, as always.', putIn:'Goes in your save', putWarn:'Good to know',
    w_face:'Faces can fall off on the first load: in the game, load the save twice before you save.', w_legs:'No trousers, shorts or skirt: the game may put the own ones on.',
    w_costume:'Costume pieces of other characters may not show in the game.', w_trial:'Nobody has tried this exact look in the game yet. Keep your original save.',
    putGo:'Put it in', putting:'Checking the clothes…', putFace:'the look of {name}', putDress:'with their clothes', putHair:'the hair', putTat:'{n} tattoo change(s)', putParts:'{n} part(s) of other characters', putOutfit:'the clothes (outfit place {k})',
    ok:'Done. In your changes now: {list}. Press {button}, then upload.', okWear:'In the game: open the wardrobe, Outfits, and wear “Outfit” (place {k}).',
    nothing:'Pick a piece first.', same:'Nothing new: this look is in your changes already.', full:'All outfit places of {who} are taken. Empty one in Outfits, then try again.',
    checkNo:'The clothes can’t be saved like this: {why}', wait:'Please wait until the save is ready.', faceNo:'This face can’t be put on now: it may be on already. See Characters.',
    oeNo:'The outfits of {who} can’t be read in this save.', partsNo:'The parts of other characters could not be read.',
    helpHead:'How it works', help1:'Pick Lucia or Jason. Choose a slot on the left, then a part in the middle: the figure wears it at once.',
    help2:'Change a part’s style and colour in Your look. Lock what you like: Surprise me and Clear leave it on.',
    help3:'Faces & heads and Bodies & monsters change the face, hair and body together. Clothes go into one free outfit place.',
    help4:'Press Put in my save, then Prepare changes and upload. In the game, wear the new outfit from the wardrobe.',
    help5:'Everything here is a Trial: keep a backup of your save.'};
  const fill = (s, o) => String(s ?? '').replace(/\{(\w+)\}/g, (m, k)=>k in o ? String(o[k]) : m);
  const w = (k, o) => fill(EN[k] ?? k, o || {});
  const THEME_WORD = {formal:'in a suit', heist:'commando', western:'cowboy', beach:'at the beach', biker:'biker', gym:'at the gym', winter:'in winter gear'};
  // Wild ideas: a monster or an alien that keeps the player's clothes, with a theme of the Fitting room's collections; the
  // monsters with clothes of their own come dressed
  const IDEAS = [['alien', 'formal'], ['alien', 'heist'], ['alien', 'western'], ['alien', 'beach'], ['demon_boss', 'formal'], ['demon_boss', 'biker'],
    ['demon_slow', 'gym'], ['demon_exploder', 'winter'], ['beelzebub', ''], ['the_destroyer', ''], ['merman', ''], ['mister_mangrove', ''], ['ghost', ''],
    ['kyle_monster', ''], ['firewitch', ''], ['swamp_witch', ''], ['demon_fast', ''], ['farm_monster', '']];
  const CAMS = ['full', 'face', 'top', 'legs', 'feet', 'back'];
  const HAIR_PARTS = [['hair', 'style', 'colour'], ['beard', 'beard', 'beardColour'], ['brows', 'brows', ''], ['lashes', 'lashes', '']];   // slot, barber kind, its colour kind
  const SET_KINDS = ['tattoos', 'skin'];
  const TAT_VIEW = {head:'face', torso:'top', back:'back', larm:'top', rarm:'top', lleg:'legs', rleg:'legs', legs:'legs'};   // the body parts of a tattoo, each with its camera
  const VIEW = {face:'face', hair:'face', beard:'face', brows:'face', lashes:'face', tattoos:'top', skin:'face', monster:'full', hats:'face', masks:'face', glasses:'face',
    tops:'top', jackets:'top', full:'full', bottoms:'legs', shoes:'feet', gloves:'top', jewellery:'top', gear:'full'};
  const SEC_OF = {hats:'headgear', masks:'headgear', glasses:'headgear', tops:'tops', jackets:'tops', full:'tops', bottoms:'legs', shoes:'legs', gloves:'hands', jewellery:'hands', gear:'gear'};
  const SECTIONS = ['head', 'headgear', 'tops', 'legs', 'hands', 'gear', 'skin', 'npc', 'bodies'];
  const SEC_ICON = {head:'user', headgear:'cap', tops:'shirt', legs:'trousers', hands:'glove', gear:'shield', skin:'edit', npc:'users', bodies:'sparkle'};
  const blank = () => ({face:'', dressed:false, hair:{}, parts:{}, sets:{tattoos:[], skin:[]}, ink:{add:[], off:[]}, wear:[]});
  const S = {n:0, slot:'hair', q:'', filt:'all', more:0, look:[blank(), blank()], locks:[new Set(), new Set()], hist:[[], []], redo:[[], []], put:[{}, {}],
    wear:[null, null], lp:null, lpWait:null, msg:null, busy:false, pop:'', h:null, st:null, el3d:null, failed3d:false, key3d:'', spin:false, cam:'full', board:null, card:'',
    npc:[null, null], npcAsk:[false, false], favs:null, mine:null, nonstop:0, thumbs:new Map(), t3busy:false, lookNo:'', miss3d:[], missInk:[], keyInk:'', names:new Map(), costume:false};
  function reset() {
    stopNonstop(); S.look = [blank(), blank()]; S.locks = [new Set(), new Set()]; S.hist = [[], []]; S.redo = [[], []]; S.put = [{}, {}];
    S.wear = [null, null]; S.lp = null; S.lpWait = null; S.msg = null; S.busy = false; S.pop = ''; S.q = ''; S.more = 0; S.lookNo = '';
  }

  // ---- storage (this PC only) ------------------------------------------------------------------------------------------------
  const store = {get(k, d) { try { const v = JSON.parse(localStorage.getItem(k)); return v ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* full or off */ } }};
  const favs = () => S.favs || (S.favs = new Set((store.get(FAV, []) || []).filter(x=>typeof x === 'string').slice(-800)));
  const mine = () => S.mine || (S.mine = (store.get(MINE, []) || []).filter(x=>x && (x.who === 0 || x.who === 1) && x.look && typeof x.name === 'string').slice(0, MINE_MOST));

  // ---- the data ---------------------------------------------------------------------------------------------------------------
  const OC = () => window.OutfitCatalog || null;
  const onPage = h => !!h.find?.('#lkb-app');
  const paint = h => { if (!h.paint?.()) h.render(); };
  // clothes: the Fitting room's answer for one character, opened by its catalogue (colours, collections, Surprise me)
  function wearData(h, n) {
    const x = S.wear[n], sel = h.selected();
    if (x && x.for === sel) return x;
    const me = S.wear[n] = {for:sel, loading:true, d:null, C:null, error:''};
    void (async ()=>{
      await null;
      try {
        const d = h.MOCK ? h.demo(n) : await h.request('outfit_studio', {slot:sel, who:n});
        if (S.wear[n] !== me) return;
        for (const t of d?.tiles || []) if (t.pic) for (const v of t.v) v.pic = t.pic;
        me.d = d; me.C = OC()?.open(d, {}) || null; me.loading = false;
      } catch (e) { if (S.wear[n] !== me) return; me.loading = false; me.error = String(e?.detail || e?.code || e); }
      if (onPage(h)) paint(h);
    })();
    return me;
  }
  const C = (h, n) => wearData(h, n).C;
  // the parlours' tattoos: the Body Editor's reading of them (ui/body-tattoos.js), with this draft in place of the basket's picks
  const inkHost = (h, n) => ({...h, tatSnap:()=>S.look[n].ink});
  function tatList(h, n) {   // what the parlours sell this character, and what they wear besides
    const T = window.BodyTattoos; if (!T || !h.tats) return [];
    if (!h.tats()) h.loadTats();
    if (!T.ready(h)) return [];
    const who = h.tats().data.characters[WHO_KEY[n]]; if (!who || who.problem) return [];
    const worn = {...who.have, ...who.otherHave}, sold = h.tats().data.offer.filter(o=>o.who === WHO_KEY[n] && HEX8.test(o.id));
    return [...sold, ...Object.entries(who.otherHave || {}).filter(([id, x])=>x.worn && HEX8.test(id) && !sold.some(o=>o.id === id)).map(([id, x])=>({id, name:x.name}))]
      .map(o=>({o, zone:TAT_VIEW[o.zone] ? o.zone : '', worn:!!worn[o.id]?.worn, fig:!!(TAT_VIEW[o.zone] && o.pic && o.credit), name:T.name(h, n, o.id)}));
  }
  // the draft's tattoos that still change something: put on and not worn, taken off and worn
  function tatPicks(h, n) {
    const m = new Map(tatList(h, n).map(x=>[x.o.id, x])), L = S.look[n].ink;
    return {add:L.add.filter(id=>m.has(id) && !m.get(id).worn), off:L.off.filter(id=>m.get(id)?.worn)};
  }
  const figInk = (h, n) => window.BodyTattoos?.ink(inkHost(h, n), n) || [];
  const tatPic = (h, o) => o.pic && o.credit ? h.picBox('t', o) + `<span class="tt-credit">${h.esc(o.credit)}</span>` : '';
  const tatLink = h => `<button type="button" class="tt-src" data-action="openCredit" data-kind="t" data-id="game8">${h.esc(h.t('ttG8Link'))}</button>`;
  const barber = h => { const b = h.barber?.(); if (!b && h.loadBarber) h.loadBarber(); return b; };
  const bbChar = (b, n) => (b?.data?.characters || []).find(c=>c.key === WHO_KEY[n]) || null;
  const bbOffer = (b, n, kind) => kind ? (b?.data?.offer?.[WHO_KEY[n]]?.[kind] || []).filter(o=>o && HEX8.test(o.id) && !ADULT.test(o.name || '')) : [];
  const bbNow = (b, n, kind) => bbChar(b, n)?.current?.[kind]?.id || '';
  // brows and lashes of the barber only change places: a save whose look has none can't get one (the engine refuses it)
  const bbHas = (b, n, kind) => kind !== 'brows' && kind !== 'lashes' || !!bbNow(b, n, kind);
  // parts of other characters (engine/look_parts.py), read once through ui/look-parts.js
  function lpData(h) {
    const L = h.lp?.(); if (!L?.ensure) return null;
    if (S.lp && S.lp.for === h.selected()) return S.lp;
    if (!S.lpWait) {
      const sel = h.selected();
      S.lpWait = L.ensure(h.lpHost()).then(r=>{ S.lpWait = null; if (h.selected() !== sel) return; S.lp = {for:sel, d:r?.data || null, error:r?.error || ''}; if (onPage(h)) paint(h); },
        ()=>{ S.lpWait = null; S.lp = {for:sel, d:null, error:'failed'}; if (onPage(h)) paint(h); });
    }
    return null;
  }
  const lpOffer = (h, n, kind) => (lpData(h)?.d?.offer?.[WHO_KEY[n]] || []).filter(e=>e && e.kind === kind && typeof e.id === 'string' && Array.isArray(e.names) && !ADULT.test(e.names.join(' ')));
  const lpById = (h, n, id) => (lpData(h)?.d?.offer?.[WHO_KEY[n]] || []).find(e=>e.id === id) || null;
  const lpName = e => !e ? '' : e.names.length > 1 ? `${e.names[0]} +${e.names.length - 1}` : e.names[0] || e.id;
  // Characters looks (faces, bodies, monsters), as the Characters page has them
  const looks = (h, n) => (h.ch?.() ? h.chLooks?.() || [] : []).filter(l=>l && l.inv === n && !ADULT.test(l.name || ''));
  const lookOf = (h, n, id) => id ? looks(h, n).find(l=>l.id === id) || null : null;
  const isMonster = l => l?.kind === 'monster';
  // the figure's models of the characters' looks (through engine/stage3d.py), read once per character while 3D is on
  function npcMap(n) {
    const S3 = window.Stage3D;
    if (S.npc[n] || S.npcAsk[n] || !S3?.npcLooks || !on3dNow()) return S.npc[n];
    S.npcAsk[n] = true;
    S3.npcLooks(WHO_KEY[n]).then(m=>{ S.npc[n] = m instanceof Map ? m : new Map(); if (S.h && onPage(S.h)) paint(S.h); }, ()=>{ S.npc[n] = new Map(); });
    return null;
  }
  const npcHas = (n, id) => !!npcMap(n)?.has(id);

  // ---- the catalogue: sections, slots, cards -----------------------------------------------------------------------------------
  const okIds = v => !!v && HEX8.test(v.id) && HEX8.test(v.state || '');
  const plainV = v => okIds(v) && !v.why && !v.allow;                 // goes in and shows as the save has it
  const costumeV = v => okIds(v) && !!v.allow;                         // goes in only with "allow": the game may not show it
  const canV = v => plainV(v) || costumeV(v);                          // a piece already picked: its row, its styles, its writing
  const offerV = v => plainV(v) || (S.costume && costumeV(v));         // what the shelf offers: costume pieces only with their chip
  const tileOk = t => t && !ADULT.test(t.name || '') && t.v.some(offerV) && (!t.npc || S.costume);
  function subName(h, n, t) {
    const d = S.wear[n]?.d, X = C(h, n), p = X?.place(t) || {cat:t.cat, sub:t.sub};
    if (p.sub === 'more') return `${catName(h, n, p.cat)}: ${w('other')}`;
    return (d?.subs?.[t.cat] || []).find(s=>s.id === p.sub)?.n || catName(h, n, p.cat);
  }
  const catName = (h, n, cat) => (S.wear[n]?.d?.cats || []).find(c=>c.id === cat)?.n || ({masks:'Masks', jackets:'Jackets', gloves:'Gloves', gear:'Bags & gear', hats:'Hats', glasses:'Glasses'})[cat] || cat;
  // every slot of a character: {key, sec, label, kind, view, tiles?}; wardrobe slots by the catalogue's own kinds
  function slots(h, n) {
    const out = [], b = barber(h), X = C(h, n), face = !!S.look[n].face;
    out.push({key:'face', sec:'head', label:w('s_face'), kind:'look', view:'face'});
    for (const [slot, kind] of HAIR_PARTS) {
      if (slot === 'beard' && n !== 1) continue;
      if (slot === 'lashes' && n !== 0) continue;
      out.push({key:slot, sec:'head', label:w('s_' + slot), kind:'hair', bb:bbHas(b, n, kind) ? kind : '', view:'face'});
    }
    if (X) {
      const seen = new Map();
      for (const t of X.order) {
        if (!tileOk(t)) continue;
        const p = X.place(t), npc = !!t.npc;
        if (!npc && !SEC_OF[p.cat]) continue;
        const key = npc ? 'n:' + p.cat : `w:${p.cat}:${p.sub || ''}`;
        if (!seen.has(key)) seen.set(key, {key, sec:npc ? 'npc' : SEC_OF[p.cat], label:npc ? catName(h, n, p.cat) : subName(h, n, t), kind:'wear', cat:p.cat, view:VIEW[p.cat] || 'full', tiles:[]});
        seen.get(key).tiles.push(t);
      }
      const cats = Object.keys(SEC_OF);
      out.push(...[...seen.values()].sort((a, c)=>SECTIONS.indexOf(a.sec) - SECTIONS.indexOf(c.sec) || cats.indexOf(a.cat) - cats.indexOf(c.cat) || a.label.localeCompare(c.label)));
    }
    const ink = tatList(h, n);
    for (const z of [...Object.keys(TAT_VIEW), '']) { const tats = ink.filter(x=>x.zone === z); if (tats.length) out.push({key:'tt:' + (z || 'none'), sec:'skin', label:h.t('ttZ' + (z || 'none')), kind:'tat', view:TAT_VIEW[z] || 'full', tats}); }
    for (const kind of SET_KINDS) if (lpOffer(h, n, kind).length) out.push({key:kind, sec:'skin', label:w('s_' + kind), kind:'set', view:VIEW[kind]});
    out.push({key:'monster', sec:'bodies', label:w('s_monster'), kind:'look', view:'full'});
    return out.filter(s=>s.kind !== 'look' || looks(h, n).some(l=>(s.key === 'monster') === isMonster(l))).map(s=>({...s, locked:face && (s.kind === 'hair' || s.kind === 'set')}));
  }
  // the cards of a slot: {key, name, find, on, act, data, fav, pic, t3, badge, costume, tag, noFig}
  function cards(h, n, s) {
    const L0 = S.look[n], b = barber(h), e = h.esc;
    if (s.kind === 'look') return looks(h, n).filter(l=>(s.key === 'monster') === isMonster(l)).map(l=>({key:'ch:' + l.id, name:l.name, find:`${l.name} ${l.aka || ''} ${l.kind}`, on:L0.face === l.id, act:'lkbLook',
      data:`data-id="${e(l.id)}"`, fav:'ch:' + l.id, l, look:l.id, tag:l.seen && ['ps5', 'saves', 'players'].includes(l.seen) ? '✓' : ''}));
    if (s.kind === 'hair') {
      const hp = HAIR_PARTS.find(x=>x[0] === s.key), cur = L0.hair[s.key];
      const bb = bbOffer(b, n, s.bb).map(o=>({key:'bb:' + o.id, name:o.name, find:o.name, on:cur?.src === 'bb' && cur.id === o.id, act:'lkbHair', data:`data-slot="${s.key}" data-src="bb" data-id="${e(o.id)}"`,
        fav:`bb:${hp[1]}:${o.id}`, o, kind:hp[1], t3:o.model || '', now:bbNow(b, n, hp[1]) === o.id}));
      const lp = lpOffer(h, n, s.key).map(x=>({key:'lp:' + x.id, name:lpName(x), find:x.names.join(' '), on:cur?.src === 'lp' && cur.id === x.id, act:'lkbHair', data:`data-slot="${s.key}" data-src="lp" data-id="${e(x.id)}"`,
        fav:'lp:' + x.id, noFig:true}));
      return [...bb, ...lp];
    }
    if (s.kind === 'tat') return s.tats.map(x=>({key:'tt-' + x.o.id, name:x.name, find:`${x.name} ${s.label}`, on:x.worn ? !L0.ink.off.includes(x.o.id) : L0.ink.add.includes(x.o.id), act:'lkbTat', data:`data-id="${e(x.o.id)}"`,
      fav:'tt:' + x.o.id, tat:x, now:x.worn}));
    if (s.kind === 'set') return lpOffer(h, n, s.key).map(x=>({key:'lp:' + x.id, name:lpName(x), find:x.names.join(' '), on:L0.sets[s.key].includes(x.id), act:'lkbSet', data:`data-slot="${s.key}" data-id="${e(x.id)}"`,
      fav:'lp:' + x.id, noFig:true}));
    return (s.tiles || []).map(t=>{ const on = wornOf(h, n, t), v = on ? t.v.find(x=>x.id === on[0]) : t.v.find(offerV), vs = t.v.filter(offerV);
      return {key:'w:' + (t.k || t.name), name:t.name, find:[t.name, t.sub, ...(t.words || []), ...(t.by || []), ...t.v.map(x=>x.tone || '')].join(' '), on:!!on, act:'lkbWear', data:`data-id="${e(v.id)}"`,
        fav:'w:' + (t.k || t.name), t, v, t3:v.item3d || v.id, badge:vs.length > 1 ? w('styles', {n:vs.length}) : '', costume:!!t.npc || costumeV(v)}; });
  }
  const norm = s => OC()?.norm ? OC().norm(s) : String(s || '').toLowerCase();
  const hit = (text, q) => { const t = ' ' + norm(text); return norm(q).split(' ').filter(Boolean).every(x=>t.includes(x)); };
  function shelfList(h, n, s) {
    const q = S.q.trim(), all = q ? slots(h, n).flatMap(x=>cards(h, n, x).map(c=>({...c, slot:x}))) : s ? cards(h, n, s).map(c=>({...c, slot:s})) : [];
    const figOk = c => c.tat ? c.tat.fig : c.look ? npcHas(n, c.look) : !c.noFig && (window.Stage3D?.hasModel?.(WHO_KEY[n], c.t3) ?? true);
    const favOnly = S.filt === 'fav';
    return (favOnly && !q ? slots(h, n).flatMap(x=>cards(h, n, x).map(c=>({...c, slot:x}))) : all)
      .filter(c=>(!q || hit(c.find, q)) && (!favOnly || favs().has(WHO_KEY[n] + ':' + c.fav)) && (S.filt !== 'fig' || figOk(c)));
  }

  // ---- pictures ---------------------------------------------------------------------------------------------------------------
  const letters = name => String(name || '?').split(/\s+/).filter(Boolean).slice(0, 2).map(x=>x[0]).join('').toUpperCase();
  function facePic(h, n, l) {
    const e = h.esc, info = on3dNow() ? window.Stage3D?.npcInfo?.(WHO_KEY[n], l.id) : null, url = info?.hash ? window.Stage3D.faceUrl?.(info.hash) || '' : '';
    const pic = url || (PIC.test(l.pic || '') ? l.pic : '');
    return `<span class="lkb-face"><b>${e(letters(l.name))}</b>${pic ? `<svg viewBox="0 0 64 64" aria-hidden="true"><image href="${e(pic)}" width="64" height="64" preserveAspectRatio="xMidYMid slice"/></svg>` : ''}</span>`;
  }
  function wearPic(h, n, t, v) {
    const sg = v.sg ? `${WHO_KEY[n]}/${v.id}` : '';
    if (v.pic || (sg && h.sgPic?.(sg) === true)) return h.picBox('g', {pic:v.pic || '', credit:CREDIT, icon:'shirt', sg}, '', '', true);
    return '';
  }
  // a card's picture, made only for the cards drawn: a face, the barber's picture, the clothes' picture
  function cardPic(h, n, c) {
    if (c.pic !== undefined) return c.pic;
    if (c.l) return facePic(h, n, c.l);
    if (c.tat) return tatPic(h, c.tat.o);
    if (c.o) return h.hairPic && (c.o.pic || c.o.alike?.length) ? h.hairPic(c.o, c.kind) : '';
    if (c.t && c.v) return wearPic(h, n, c.t, c.v);
    return '';
  }
  // a card without a picture: one drawn from its 3D model while 3D is on (Stage3D.thumb, one at a time), else its icon
  function art(h, n, c, ico) {
    const pic = cardPic(h, n, c);
    if (pic) return pic;
    const t3 = String(c.t3 || ''), k = WHO_KEY[n] + ':' + t3, url = t3 && on3dNow() ? S.thumbs.get(k) : undefined;
    if (url && url !== 'x' && window.Stage3D?.thumbImg) return window.Stage3D.thumbImg(url, 'lkb-t3');
    const want = HEX8.test(t3) && on3dNow() && url === undefined && window.Stage3D?.hasModel?.(WHO_KEY[n], t3) !== false;
    return `<span class="lkb-ph" aria-hidden="true"${want ? ` data-t3="${h.esc(t3)}"` : ''}>${h.icon(ico || 'hanger')}</span>`;
  }
  function thumbs(root, h) {
    if (S.t3busy || !on3dNow() || typeof window.Stage3D?.thumb !== 'function') return;
    const who = WHO_KEY[S.n], el = [...(root.querySelectorAll?.('#lkb-grid [data-t3]') || [])].find(x=>!S.thumbs.has(who + ':' + x.dataset.t3));
    if (!el) return;
    const id = el.dataset.t3, k = who + ':' + id;
    S.thumbs.set(k, ''); S.t3busy = true;
    window.Stage3D.thumb(who, id, 192, {alive:()=>!!S.h && onPage(S.h)}).then(url=>{ S.thumbs.set(k, url || 'x'); }, ()=>{ S.thumbs.set(k, 'x'); })
      .finally(()=>{ S.t3busy = false; const H = S.h; if (!H || !onPage(H)) return; const ph = H.find(`#lkb-grid [data-t3="${id}"]`), u = S.thumbs.get(k); if (ph && u && u !== 'x') ph.outerHTML = window.Stage3D.thumbImg(u, 'lkb-t3'); thumbs(root, H); });
  }

  // ---- the draft -----------------------------------------------------------------------------------------------------------------
  function step(fn) {   // one change of the draft, with its Undo
    const n = S.n, before = JSON.stringify(S.look[n]);
    fn(S.look[n]);
    if (JSON.stringify(S.look[n]) === before) return false;
    S.hist[n].push(before); if (S.hist[n].length > HIST) S.hist[n].shift(); S.redo[n] = []; S.msg = null;
    return true;
  }
  // a piece on: what sits at its wardrobe place (or one the game never wears with it) goes; at most MAX_LOOK pieces
  function wearOn(h, n, look, id, state) {
    const X = C(h, n), x = X?.map.get(id), slot = x?.t.slot || null, never = X?.fit?.never || [];
    const clash = (a, c) => a && c && never.some(y=>y && ((y.a === a && y.b === c) || (y.a === c && y.b === a)));
    look.wear = look.wear.filter(([k])=>{ const y = X?.map.get(k), s = y?.t.slot || null; return k !== id && !(slot && s === slot) && !(x && y && y.t === x.t) && !clash(slot, s); });
    if (look.wear.length < MAX_LOOK) look.wear.push([id, state]);
  }
  const wornOf = (h, n, t) => S.look[n].wear.find(([id])=>t.v.some(v=>v.id === id)) || null;
  const tileOf = (h, n, id) => { const x = C(h, n)?.map.get(id); return x && canV(x.v) ? x : null; };
  // a face drops what it brings itself: hair, beard, brows, lashes and the sets of other characters
  const faceOn = (l, id) => { l.face = id; if (id) { l.hair = {}; l.parts = {}; l.sets = {tattoos:[], skin:[]}; } };

  // ---- drawing ---------------------------------------------------------------------------------------------------------------
  function pane(h) {
    S.h = h;
    const n = S.n, all = slots(h, n), e = h.esc;
    if (!all.some(s=>s.key === S.slot)) S.slot = all.find(s=>s.key === 'hair')?.key || all[0]?.key || '';
    const s = all.find(x=>x.key === S.slot);
    return `<div class="lkb" id="lkb-app" data-who="${WHO_KEY[n]}">${bar(h, n)}<div class="lkb-warn"><p role="note">${h.icon('alert')}<span>${e(w('trial'))}</span></p>`
      + `<button type="button" class="lkb-btn small" id="lkb-help" data-action="lkbHelp"><b class="lkb-q-mark" aria-hidden="true">?</b><span>${e(w('help'))}</span></button></div>`
      + `<div class="lkb-main"><nav class="lkb-rail" id="lkb-rail" aria-label="${e(w('name'))}">${rail(h, n, all)}</nav>`
      + `<section class="lkb-shelf" id="lkb-shelf" aria-label="${e(s?.label || w('name'))}">${shelf(h, n, s)}</section>`
      + `<section class="lkb-stagebox" id="lkb-stagebox" aria-label="${e(w('cam_full'))}">${stage(h, n)}</section>`
      + `<aside class="lkb-build" id="lkb-build" aria-label="${e(w('yours'))}">${build(h, n)}</aside></div>${pop(h, n)}</div>`;
  }
  function bar(h, n) {
    const e = h.esc, off = h.blocked(), b = (id, act, label, ic, cls = '', more = '') => `<button type="button" class="lkb-btn${cls}" id="${id}" data-action="${act}"${more}>${ic ? h.icon(ic) : ''}<span>${e(label)}</span></button>`;
    const who = k => `<button type="button" class="lkb-seg${k === n ? ' on' : ''}" id="lkb-who-${k}" data-action="lkbWho" data-who="${k}" aria-pressed="${k === n}">${h.face(k)}<span>${e(w(WHO_KEY[k]))}</span></button>`;
    const mineN = mine().filter(x=>x.who === n).length;
    return `<header class="lkb-bar"><h2 class="lkb-title">${h.icon('sparkle')}<span>${e(w('name'))}</span><em class="trial-chip">${e(h.trial())}</em></h2>`
      + `<div class="lkb-segs" role="group" aria-label="${e(w('name'))}">${who(0)}${who(1)}</div>`
      + b('lkb-fromnow', 'lkbFromNow', w('fromNow'), 'refresh', '', off ? ' disabled' : '')
      + `<span class="lkb-grow"></span>`
      + b('lkb-surprise', 'lkbSurprise', w('surprise'), 'sparkle', '', off ? ' disabled' : '')
      + b('lkb-nonstop', 'lkbNonstop', w('nonstop'), '', S.nonstop ? ' on' : '', ` aria-pressed="${!!S.nonstop}"${off ? ' disabled' : ''}`)
      + b('lkb-ideas', 'lkbIdeas', w('ideas'), '', '', off ? ' disabled' : '')
      + `<button type="button" class="lkb-btn" id="lkb-mine" data-action="lkbMine">${h.icon('folder')}<span>${e(w('mine'))}</span>${mineN ? `<b class="lkb-badge">${mineN}</b>` : ''}</button>`
      + `<span class="lkb-lookno" title="${e(w('lookNoHelp'))}"><input id="lkb-lookno" type="number" min="1" inputmode="numeric" placeholder="${e(w('lookNo'))}" aria-label="${e(w('lookNoHelp'))}" value="${e(S.lookNo)}"><button type="button" class="lkb-btn" id="lkb-lookgo" data-action="lkbLookNo"${off ? ' disabled' : ''}>${e(w('go'))}</button></span>`
      + b('lkb-photo', 'lkbPhoto', w('photo'), 'camera', '', use3d(h) ? '' : ' disabled')
      + `<button type="button" class="btn primary lkb-make" id="lkb-make" data-action="lkbMake"${off || S.busy ? ' disabled' : ''}>${h.icon('check')}<span>${e(w('put'))}</span></button></header>`;
  }
  function rail(h, n, all) {
    const e = h.esc, L0 = S.look[n], picked = s => s.kind === 'look' ? !!L0.face && (s.key === 'monster') === isMonster(lookOf(h, n, L0.face))
      : s.kind === 'hair' ? !!L0.hair[s.key] : s.kind === 'set' ? L0.sets[s.key].length > 0 : s.kind === 'tat' ? s.tats.some(x=>L0.ink.add.includes(x.o.id) || L0.ink.off.includes(x.o.id)) : (s.tiles || []).some(t=>wornOf(h, n, t));
    let sec = '', out = '';
    const favN = slots(h, n).flatMap(s=>cards(h, n, s)).filter(c=>favs().has(WHO_KEY[n] + ':' + c.fav)).length;
    if (favN) out += `<button type="button" class="lkb-slot special${S.filt === 'fav' && !S.q ? ' on' : ''}" id="lkb-s-favs" data-action="lkbFilt" data-filt="fav"><span class="lkb-ico">${star(true)}</span><span class="lkb-sl">${e(w('favs'))}</span><span class="lkb-n">${favN}</span></button>`;
    for (const s of all) {
      if (s.sec !== sec) { sec = s.sec; out += `<h3 class="lkb-sec">${e(w('sec_' + sec))}</h3>`; }
      const k = s.tiles ? s.tiles.length : cards(h, n, s).length, on = s.key === S.slot && !S.q && S.filt !== 'fav';
      out += `<button type="button" class="lkb-slot${on ? ' on' : ''}${s.locked ? ' locked' : ''}" id="lkb-s-${e(s.key.replace(/[^a-z0-9_-]/gi, '-'))}" data-action="lkbSlot" data-slot="${e(s.key)}" aria-current="${on}">`
        + `<span class="lkb-ico${picked(s) ? ' dot' : ''}">${h.icon(s.kind === 'look' ? (s.key === 'monster' ? 'sparkle' : 'user') : s.kind === 'hair' ? 'user' : SEC_ICON[s.sec] || 'hanger')}</span>`
        + `<span class="lkb-sl">${e(s.label)}</span><span class="lkb-n">${k}</span></button>`;
    }
    return out;
  }
  const star = on => `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.6l2.6 5.3 5.8.8-4.2 4.1 1 5.8L12 16.9l-5.2 2.7 1-5.8-4.2-4.1 5.8-.8z"${on ? ' fill="currentColor"' : ''}/></svg>`;
  function shelf(h, n, s) {
    const e = h.esc, chip = (id, label) => `<button type="button" class="lkb-chip${S.filt === id ? ' on' : ''}" id="lkb-f-${id}" data-action="lkbFilt" data-filt="${id}" aria-pressed="${S.filt === id}">${e(label)}</button>`;
    const q = S.q.trim();
    let note = '', more = '';
    const title = q ? w('results') : S.filt === 'fav' ? w('favs') : s?.label || '';
    if (s?.kind === 'wear' || q) { const x = wearData(h, n); if (x.loading) note = w('loading'); else if (x.error && s?.kind === 'wear') note = w('failed'); }
    if (!q && s?.locked) note = w('faceRule');
    else if (!q && s?.kind === 'hair' && !barber(h)?.data && !lpData(h)) note = w('loading');
    else if (!q && s?.kind === 'hair' && bbChar(barber(h), n)?.problem) note = w('noHair');
    const list = shelfList(h, n, s), shown = list.slice(0, SHOW + S.more), left = list.length - shown.length;
    if (!list.length && !note) note = S.filt === 'fav' ? w('noneFav') : q ? w('noneQ', {q}) : w('nothingHere', {who:w(WHO_KEY[n])});
    if (left > 0) more = `<button type="button" class="lkb-btn lkb-more" id="lkb-more" data-action="lkbMore">${e(w('more', {n:left}))}</button>`;
    const inkNote = shown.some(c=>c.tat) ? `<p class="lkb-note">${s?.kind === 'tat' && !q ? e(window.BodyPage?.words?.(h, 'btSpot') || '') + ' ' : ''}${tatLink(h)}</p>` : '';
    return `<input type="search" id="lkb-q" class="lkb-q" value="${e(S.q)}" placeholder="${e(w('search'))}" aria-label="${e(w('search'))}" autocomplete="off">`
      + `<div class="lkb-chips" role="group">${chip('all', w('all'))}${chip('fav', w('favs'))}${on3dNow() ? chip('fig', w('fig')) : ''}`
      + `<button type="button" class="lkb-chip lkb-cos${S.costume ? ' on' : ''}" id="lkb-f-cos" data-action="lkbCostume" aria-pressed="${S.costume}" title="${e(w('costumeHelp'))}">✦ ${e(w('costume'))}</button></div>`
      + (S.costume ? `<p class="lkb-note">${e(w('costumeHelp'))}</p>` : '')
      + `<h3 class="lkb-shelf-h">${e(title)} <small>(${list.length})</small></h3>${note ? `<p class="lkb-note" role="status">${e(note)}</p>` : ''}${inkNote}`
      + `<div class="lkb-grid" id="lkb-grid">${shown.map(c=>tile(h, n, c, c.slot)).join('')}</div>${more}`;
  }
  function tile(h, n, c, s) {
    const e = h.esc, fk = WHO_KEY[n] + ':' + c.fav, fav = favs().has(fk), dis = h.blocked() || (s.locked && !c.on);
    const ico = s.kind === 'look' || s.kind === 'hair' ? 'user' : SEC_ICON[s.sec] || 'hanger';
    return `<div class="lkb-tile${c.on ? ' chosen' : ''}${c.now ? ' now' : ''}"><button type="button" class="lkb-pick" id="lkb-c-${e(c.key.replace(/[^a-z0-9_-]/gi, '-'))}" data-action="${c.act}" ${c.data} aria-pressed="${!!c.on}"${dis ? ' disabled' : ''} title="${e(c.name)}">`
      + `<span class="lkb-art">${art(h, n, c, ico)}</span><small>${e(c.name)}</small></button>`
      + `<button type="button" class="lkb-heart${fav ? ' on' : ''}" data-action="lkbFav" data-key="${e(fk)}" aria-pressed="${fav}" title="${e(w(fav ? 'favDel' : 'favAdd'))}" aria-label="${e(w(fav ? 'favDel' : 'favAdd') + ': ' + c.name)}">${star(fav)}</button>`
      + `${c.badge ? `<span class="lkb-versions">${e(c.badge)}</span>` : ''}${c.costume ? `<span class="lkb-costume" title="${e(w('tagCostume'))}">✦</span>` : ''}${c.tag ? `<span class="lkb-seen" title="${e(c.tag)}">${e(c.tag)}</span>` : ''}</div>`;
  }

  // ---- Your look ---------------------------------------------------------------------------------------------------------------
  function rows(h, n) {
    const look = S.look[n], X = C(h, n), b = barber(h), out = [];
    if (look.face) { const l = lookOf(h, n, look.face); out.push({lock:'face', slot:isMonster(l) ? w('s_monster') : w('s_face'), name:l?.name || look.face, pic:l ? facePic(h, n, l) : '', act:'lkbOffLook', data:'', tag:w('tagFace'), dress:!!l?.clothes, fav:'ch:' + look.face}); }
    for (const [slot, kind] of HAIR_PARTS) {
      const cur = look.hair[slot]; if (!cur) continue;
      if (cur.src === 'bb') { const o = bbOffer(b, n, kind).find(x=>x.id === cur.id); out.push({lock:slot, slot:w('s_' + slot), name:o?.name || cur.id, pic:o && h.hairPic && (o.pic || o.alike?.length) ? h.hairPic(o, kind) : '', t3:o?.model || '', act:'lkbOffHair', data:`data-slot="${slot}"`, tag:w('tagSave'), fav:`bb:${kind}:${cur.id}`}); }
      else { const x = lpById(h, n, cur.id); out.push({lock:slot, slot:w('s_' + slot), name:lpName(x) || cur.id, act:'lkbOffHair', data:`data-slot="${slot}"`, tag:w('tagNoFig'), fav:'lp:' + cur.id}); }
    }
    const tats = look.ink.add.length + look.ink.off.length ? new Map(tatList(h, n).map(x=>[x.o.id, x])) : null;
    for (const way of ['add', 'off']) for (const id of look.ink[way]) { const x = tats.get(id);
      out.push({lock:'tt:' + id, slot:w('s_tat', {place:h.t('ttZ' + (x?.zone || 'none'))}), name:x?.name || id, pic:x ? tatPic(h, x.o) : '', act:'lkbOffTat', data:`data-id="${h.esc(id)}"`, tag:way === 'off' ? h.t('ttGone') : w(x?.fig ? 'tagSave' : 'tagNoFig'), fav:'tt:' + id}); }
    for (const kind of SET_KINDS) for (const id of look.sets[kind]) { const x = lpById(h, n, id); out.push({lock:'set:' + id, slot:w('s_' + kind), name:lpName(x) || id, act:'lkbOffSet', data:`data-slot="${kind}" data-id="${h.esc(id)}"`, tag:w('tagNoFig'), fav:'lp:' + id}); }
    for (const [id] of look.wear) {
      const x = X?.map.get(id), vs = x ? x.t.v.filter(canV) : [], k = vs.findIndex(v=>v.id === id);
      out.push({lock:'w:' + (x?.t.k || id), slot:x ? (x.t.npc ? catName(h, n, X.place(x.t).cat) : subName(h, n, x.t)) : w('other'), name:x?.t.name || id, pic:x ? wearPic(h, n, x.t, x.v) : '', t3:x?.v.item3d || id,
        act:'lkbOffWear', data:`data-id="${h.esc(id)}"`, tag:x?.v.allow || x?.t.npc ? w('tagCostume') : w('tagSave'), fav:'w:' + (x?.t.k || x?.t.name || id),
        step:vs.length > 1 ? {k, total:vs.length, act:'lkbStyle', data:`data-id="${h.esc(id)}"`} : null, sw:vs.length > 1 ? vs : null, id});
    }
    return out;
  }
  function build(h, n) {
    const e = h.esc, R = rows(h, n), off = h.blocked(), look = S.look[n];
    const row = r => {
      const locked = S.locks[n].has(r.lock), fk = WHO_KEY[n] + ':' + r.fav, fav = favs().has(fk);
      const stepper = r.step ? `<div class="lkb-step"><button type="button" class="lkb-arrow" data-action="${r.step.act}" data-dir="-1" ${r.step.data} aria-label="${e(w('prev'))}"${off ? ' disabled' : ''}>‹</button><span>${e(w('style', {k:r.step.k + 1, n:r.step.total}))}</span><button type="button" class="lkb-arrow" data-action="${r.step.act}" data-dir="1" ${r.step.data} aria-label="${e(w('next'))}"${off ? ' disabled' : ''}>›</button></div>` : '';
      const sw = r.sw ? `<div class="lkb-swatches" role="group" aria-label="${e(r.name)}">${r.sw.slice(0, 24).map((v, i)=>`<button type="button" class="lkb-sw${v.id === r.id ? ' on' : ''}" data-action="lkbTone" data-id="${e(r.id)}" data-to="${e(v.id)}" aria-pressed="${v.id === r.id}" title="${e(v.tone || w('colour', {k:i + 1, n:r.sw.length}))}" aria-label="${e(v.tone || w('colour', {k:i + 1, n:r.sw.length}))}" style="--sw:${swatch(v)}"${off ? ' disabled' : ''}></button>`).join('')}</div>` : '';
      const dress = r.dress ? `<label class="lkb-dress"><input type="checkbox" id="lkb-dress" data-action="lkbDress"${look.dressed ? ' checked' : ''}${off ? ' disabled' : ''}><span>${e(w('dressed'))}</span></label>` : '';
      return `<li class="lkb-row"><span class="lkb-rart">${r.pic || art(h, n, {t3:r.t3}, 'hanger')}</span><div class="lkb-rtext"><div class="lkb-rslot">${e(r.slot)}</div><div class="lkb-rname">${e(r.name)}</div>${stepper}${sw}${dress}<span class="lkb-tag">${e(r.tag)}</span></div>`
        + `<div class="lkb-acts"><button type="button" class="lkb-lock${locked ? ' on' : ''}" data-action="lkbLock" data-key="${e(r.lock)}" aria-pressed="${locked}" title="${e(w(locked ? 'unlock' : 'lock'))}" aria-label="${e(w(locked ? 'unlock' : 'lock') + ': ' + r.name)}">${locked ? '🔒' : '🔓'}</button>`
        + `<button type="button" class="lkb-x" data-action="${r.act}" ${r.data} title="${e(w('take'))}" aria-label="${e(w('take') + ': ' + r.name)}"${off ? ' disabled' : ''}>×</button>`
        + `<button type="button" class="lkb-heart small${fav ? ' on' : ''}" data-action="lkbFav" data-key="${e(fk)}" aria-pressed="${fav}" aria-label="${e(w(fav ? 'favDel' : 'favAdd') + ': ' + r.name)}">${star(fav)}</button></div></li>`;
    };
    const m = S.msg && S.msg.n === n && !S.pop ? `<p class="lkb-msg ${S.msg.kind}" id="lkb-msg" role="${S.msg.kind === 'bad' ? 'alert' : 'status'}">${e(S.msg.text)}</p>` : '';
    return `<div class="lkb-buildhead"><h3>${e(w('yours'))}</h3><div class="lkb-headacts"><button type="button" class="lkb-btn small" id="lkb-undo" data-action="lkbUndo"${off || !S.hist[n].length ? ' disabled' : ''}>${e(w('undo'))}</button>`
      + `<button type="button" class="lkb-btn small" id="lkb-redo" data-action="lkbRedo"${off || !S.redo[n].length ? ' disabled' : ''}>${e(w('redo'))}</button><button type="button" class="lkb-btn small" id="lkb-clear" data-action="lkbClear"${off || !R.length ? ' disabled' : ''}>${e(w('clear'))}</button></div></div>`
      + `<p class="lkb-count">${e(R.length ? (R.length === 1 ? w('countOne') : w('count', {n:R.length})) : w('empty'))}</p>${m}${figInk(h, n).length || look.ink.off.length ? `<p class="lkb-note">${tatLink(h)}</p>` : ''}${colours(h, n)}<ul class="lkb-picks" id="lkb-picks">${R.map(row).join('')}</ul>`
      + `<button type="button" class="lkb-btn lkb-keep" id="lkb-save" data-action="lkbSave"${!R.length ? ' disabled' : ''}>${e(w('save'))}</button>`;
  }
  const swatch = v => String(OC()?.colour ? OC().colour(v) : '#888').replace(/[^#(),.%\w\s-]/g, '');
  // the hair colour rows (the barber's colours; "Mine" keeps the save's own): with barber hair or none picked, and no face
  function colours(h, n) {
    const look = S.look[n], b = barber(h), e = h.esc, off = h.blocked();
    if (look.face || !b?.data || bbChar(b, n)?.problem) return '';
    return HAIR_PARTS.filter(([slot, , tone])=>tone && (slot !== 'beard' || n === 1) && look.hair[slot]?.src !== 'lp' && (look.hair[slot] || slot === 'hair')).map(([slot, , tone])=>{
      const list = bbOffer(b, n, tone); if (!list.length) return '';
      const cur = look.hair[tone] || '', dot = o => { const s = (b.data.swatches?.[o.id] || []).filter(c=>/^#[0-9a-f]{6}$/i.test(c || '')); return s.length > 1 ? `linear-gradient(135deg,${s[0]} 50%,${s[1]} 50%)` : s[0] || '#777'; };
      const word = w(slot === 'beard' ? 'beardColour' : 'hairColour');
      return `<div class="lkb-hairrow" id="lkb-hc-${tone}" role="group" aria-label="${e(word)}"><span>${e(word)}</span>`
        + `<button type="button" class="lkb-mine${cur ? '' : ' on'}" data-action="lkbColour" data-kind="${tone}" data-id="" aria-pressed="${!cur}" title="${e(w('minecHelp'))}"${off ? ' disabled' : ''}>${e(w('minec'))}</button>`
        + list.map(o=>`<button type="button" class="lkb-dot${cur === o.id ? ' on' : ''}" data-action="lkbColour" data-kind="${tone}" data-id="${e(o.id)}" aria-pressed="${cur === o.id}" aria-label="${e(o.name)}" title="${e(o.name)}" style="--c:${dot(o)}"${off ? ' disabled' : ''}></button>`).join('') + `</div>`;
    }).join('');
  }

  // ---- the figure --------------------------------------------------------------------------------------------------------------
  const has3d = () => typeof window.Stage3D?.create === 'function';
  const on3dNow = () => has3d() && window.Stage3D.choice?.() === true && !S.failed3d;
  const on3d = h => { if (!has3d()) return false; const c = window.Stage3D.choice?.(); return c === true || (c == null && h.owner?.() === true); };
  const use3d = h => !S.failed3d && on3d(h);
  // what the figure wears: the draft's clothes; its hair, beard, brows and lashes (barber ones with a model), else the save's own
  // bare: without the clothes, as at the game's tattoo parlour (the stage draws its plain vest and shorts); the draft keeps them
  const atParlour = () => S.slot.startsWith('tt:') && !S.q && S.filt !== 'fav';
  function pieces(h, n, bare = false) {
    const X = C(h, n), b = barber(h), look = S.look[n], out = [];
    for (const [id, state] of bare ? [] : look.wear) { const x = X?.map.get(id); out.push({item:x?.v.item3d || id, code:x?.v.code || null, slot:x?.t.slot || null, place:x?.t.place || 'extras', name:x?.t.name || id, pic:x?.v.pic || null, state}); }
    if (!look.face) for (const [slot, kind] of HAIR_PARTS) {
      const cur = look.hair[slot]; if (cur?.src === 'lp') continue;
      const id = cur?.id || bbNow(b, n, kind), o = id && bbOffer(b, n, kind).find(x=>x.id === id), m = o?.model || null;
      if (m && HEX8.test(m) && (cur || kind === 'style' || kind === 'beard')) out.push({item:m, code:null, slot:null, place:'head', name:o.name, pic:null, state:BASE});
    }
    return out.slice(0, MAX_LOOK);
  }
  function stage(h, n) {
    const e = h.esc, look = S.look[n], l = lookOf(h, n, look.face), on = use3d(h);
    const cams = CAMS.map(c=>`<button type="button" class="lkb-cam${S.cam === c ? ' on' : ''}" id="lkb-cam-${c}" data-action="lkbCam" data-cam="${c}" aria-pressed="${S.cam === c}"${on ? '' : ' disabled'}>${e(w('cam_' + c))}</button>`).join('')
      + `<button type="button" class="lkb-cam${S.spin ? ' on' : ''}" id="lkb-cam-spin" data-action="lkbSpin" aria-pressed="${S.spin}"${on ? '' : ' disabled'}>${e(w('cam_spin'))}</button>`;
    const chip = l ? `<div class="lkb-facechip">${facePic(h, n, l)}<span><strong>${e(l.name)}</strong>${on && npcMap(n) && !npcHas(n, l.id) ? `<small>${e(w('faceNo3d', {name:l.name}))}</small>` : ''}</span></div>` : '';
    const gone = [...S.miss3d, ...S.missInk.map(id=>window.BodyTattoos?.name(h, n, id) || id)];
    const under = !look.wear.length ? '' : atParlour() ? w('tatBare') : figInk(h, n).length ? w('tatUnder') : '';
    const lines = [under, gone.length ? w('no3d', {list:gone.slice(0, 5).join(', ') + (gone.length > 5 ? ` +${gone.length - 5}` : '')}) : ''].filter(Boolean);
    const miss = on && lines.length ? `<p class="lkb-miss" id="lkb-miss" role="status">${lines.map(e).join('<br>')}</p>` : '';
    if (on) return `<div class="lkb-stage d3"><div class="lkb-stage-host" id="lkb-stage-host" data-who="${WHO_KEY[n]}" title="${e(w('figHelp', {who:w(WHO_KEY[n])}))}"></div>${chip}${miss}<div class="lkb-views" role="group" aria-label="${e(w('cam_full'))}">${cams}</div></div>`;
    const W3 = window.Stage3D?.words?.() || {};
    const card = `<div class="lkb-3d-card"><span class="lkb-3d-face">${h.face(n)}</span><strong>${e(w(WHO_KEY[n]))}</strong>${has3d() ? `<small>${e(S.failed3d ? W3.failed || w('failed3d') : W3.askNote ? fill(W3.askNote, {who:w(WHO_KEY[n])}) : w('ask3d'))}</small><button type="button" class="btn primary" id="lkb-3d-go" data-action="lkb3d">${e(S.failed3d ? w('retry') : w('show3d', {who:w(WHO_KEY[n])}))}</button>` : ''}</div>`;
    let flat = card; S.card = card;
    if (window.OutfitStage) {
      S.board ||= window.OutfitStage.create({esc:h.esc, label:p=>(S.h || h).t('ostPlace_' + p) || p, pic:(stem, x)=>x.pic ? (S.h || h).picBox('g', {pic:x.pic, credit:CREDIT, icon:'shirt'}, '', '', true) : '', center:()=>S.card || ''});
      S.board.setLook(WHO_KEY[n], pieces(h, n)); S.board.setFocus('');
      flat = S.board.html();
    }
    return `<div class="lkb-stage flat">${flat}${chip}<div class="lkb-views" role="group">${cams}</div></div>`;
  }
  function drop3d() { stopSpin(); try { S.st?.dispose?.(); } catch { /* gone */ } S.st = null; S.el3d = null; S.key3d = S.keyInk = ''; S.missInk = []; }
  function after(root, h) {
    S.h = h;
    if (!root?.querySelector?.('#lkb-app')) { stopNonstop(); if (S.st) drop3d(); return; }   // another page: the figure and its WebGL context go
    keys();
    if (!use3d(h)) return;
    const host = root.querySelector('#lkb-stage-host'); if (!host) return;
    try {
      if (!S.st) {
        if (window.Stage3D.choice?.() == null) window.Stage3D.setEnabled(true);   // on here as in the Fitting room: kept like a click
        S.st = window.Stage3D.create({tier:'face', notes:false, ink:{load:()=>import('./stage3d-ink.js'), url:id=>(S.h || h).tatUrl(id)}});
        S.st.on?.('failed', ()=>{ S.failed3d = true; drop3d(); (S.h || h).render(); });
        S.st.on?.('ready', d=>{ const H = S.h || h; S.miss3d = (d?.missing || []).map(m=>S.names.get(m?.item || m) || String(m?.item || m)); if (onPage(H)) paint(H); });
        // tattoos the figure has no room for (a body part holds a few); one without a picture says so in Your look
        S.st.on?.('ink', d=>{ const H = S.h || h, more = d?.who === WHO_KEY[S.n] ? d.more || [] : []; if (more.join() === S.missInk.join()) return; S.missInk = more; if (onPage(H)) paint(H); });
        S.el3d = document.createElement('div'); S.el3d.className = 'lkb-3d'; S.st.mount(S.el3d);
      }
      if (S.el3d && S.el3d.parentNode !== host) host.appendChild(S.el3d);
      const n = S.n, list = pieces(h, n, atParlour()), face = S.look[n].face, npc = face && npcHas(n, face) ? face : '';
      const key = WHO_KEY[n] + '|' + npc + '|' + list.map(p=>p.item + ':' + p.state).join(',');
      if (key !== S.key3d) { S.key3d = key; S.names = new Map(list.map(p=>[p.item, p.name])); S.miss3d = []; void S.st.setLook(WHO_KEY[n], list.map(({place, name, pic, ...p})=>p), {npc}); }
      const ink = figInk(h, n), inkKey = WHO_KEY[n] + '|' + ink.map(x=>x.id).join();
      if (inkKey !== S.keyInk) { S.keyInk = inkKey; void S.st.setInk?.(WHO_KEY[n], ink); }
    } catch { S.failed3d = true; drop3d(); h.render(); return; }
    thumbs(root, h);
  }
  function cam(name) { S.cam = name; stopSpin(); try { S.st?.view?.(name); } catch { /* the stage's own problem */ } }
  function stopSpin() { if (!S.spin) return; S.spin = false; try { S.st?.stage?.spinEnd?.(); } catch { /* gone */ } }
  async function photo() {
    try {
      const blob = await S.st?.photo?.({w:900, h:1200});
      if (!blob) return;
      const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = `${w(WHO_KEY[S.n])}-look.png`; document.body.append(a); a.click(); a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href), 4000);
    } catch { /* the stage's own words say why */ }
  }
  // "/" puts the cursor in the search, as in the other tool; Escape closes a panel. Face pictures come a moment later
  // (Stage3D.faceUrl answers '' first and fetches): the page draws again when they arrive ('stage3d-faces', at most every 150 ms)
  let keyed = false;
  function keys() {
    if (keyed || typeof document === 'undefined' || !document.addEventListener) return;
    keyed = true;
    window.addEventListener?.('stage3d-faces', ()=>{ const H = S.h; if (H && onPage(H)) paint(H); });
    document.addEventListener('keydown', ev=>{
      const H = S.h; if (!H || !onPage(H)) return;
      if (ev.key === 'Escape' && S.pop) { S.pop = ''; paint(H); return; }
      if (ev.key === 'Enter' && ev.target?.id === 'lkb-lookno') { ev.preventDefault?.(); S.lookNo = String(ev.target.value || '').replace(/\D/g, '').slice(0, 5); action('lkbLookNo', ev.target, H); return; }
      if (ev.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(ev.target?.tagName || '')) { ev.preventDefault?.(); H.find('#lkb-q')?.focus?.(); }
    });
  }

  // ---- panels: Wild ideas, My looks, How it works, Put in my save ----------------------------------------------------------------
  function pop(h, n) {
    if (!S.pop) return '';
    const e = h.esc, head = t => `<div class="lkb-pophead"><h3>${e(t)}</h3><button type="button" class="lkb-btn lkb-round" id="lkb-close" data-action="lkbClose" aria-label="${e(w('close'))}">×</button></div>`;
    let body = '';
    if (S.pop === 'ideas') {
      const list = ideas(h, n);
      body = head(w('ideasHead')) + `<p class="lkb-popnote">${e(w('ideasNote'))}</p><div class="lkb-cards">${list.map((x, i)=>`<button type="button" class="lkb-card" id="lkb-idea-${i}" data-action="lkbIdea" data-i="${i}"${h.blocked() ? ' disabled' : ''}>${facePic(h, n, x.l)}<strong>${e(x.name)}</strong></button>`).join('') || `<p>${e(w('nothingHere', {who:w(WHO_KEY[n])}))}</p>`}</div>`;
    } else if (S.pop === 'mine') {
      const M = mine().filter(x=>x.who === n);
      body = head(w('mine')) + (M.length ? `<div class="lkb-cards">${M.map(x=>`<div class="lkb-card"><strong>${e(x.name)}</strong><small>${e(summary(x.look))}</small><div class="lkb-cardrow"><button type="button" class="lkb-btn small" data-action="lkbUse" data-at="${x.at}"${h.blocked() ? ' disabled' : ''}>${e(w('use'))}</button><button type="button" class="lkb-btn small" data-action="lkbDel" data-at="${x.at}" aria-label="${e(w('del') + ': ' + x.name)}">${e(w('del'))}</button></div></div>`).join('')}</div>` : `<p class="lkb-popnote">${e(w('mineNone'))}</p>`);
    } else if (S.pop === 'help') {
      body = head(w('helpHead')) + `<ol class="lkb-helplist">${['help1', 'help2', 'help3', 'help4', 'help5'].map(k=>`<li>${e(w(k))}</li>`).join('')}</ol>`;
    } else if (S.pop === 'put') {
      const P = plan(h, n), warn = warnings(h, n);
      body = head(w('putHead')) + `<h4>${e(w('putIn'))}</h4><ul class="lkb-putlist">${P.map(x=>`<li>${e(x)}</li>`).join('') || `<li>${e(w('nothing'))}</li>`}</ul>`
        + (warn.length ? `<h4>${e(w('putWarn'))}</h4><ul class="lkb-warnlist">${warn.map(x=>`<li>${e(x)}</li>`).join('')}</ul>` : '')
        + `<p class="lkb-popnote">${e(w('putNote', {button:h.t('generate')}))}</p><div class="lkb-cardrow"><button type="button" class="btn primary" id="lkb-put" data-action="lkbPut"${h.blocked() || S.busy || !P.length ? ' disabled' : ''}>${h.icon(S.busy ? 'refresh' : 'check')}<span>${e(S.busy ? w('putting') : w('putGo'))}</span></button></div>`
        + (S.msg && S.msg.n === n ? `<p class="lkb-msg ${S.msg.kind}" id="lkb-msg" role="${S.msg.kind === 'bad' ? 'alert' : 'status'}">${e(S.msg.text)}</p>` : '');
    }
    return `<div class="lkb-pop" id="lkb-pop" role="dialog" aria-modal="true" aria-labelledby="lkb-pop-h"><div class="lkb-popbox">${body.replace('<h3>', '<h3 id="lkb-pop-h">')}</div></div>`;
  }
  function ideas(h, n) {
    return IDEAS.map(([id, theme])=>({l:lookOf(h, n, id), theme})).filter(x=>x.l && (!x.theme || x.l.ownBody)).map(x=>({...x, name:x.theme ? `${x.l.name} ${THEME_WORD[x.theme]}` : x.l.name}));
  }
  function summary(look) {
    const k = (look.face ? 1 : 0) + HAIR_PARTS.filter(([slot])=>look.hair?.[slot]).length + (look.sets?.tattoos?.length || 0) + (look.sets?.skin?.length || 0) + (look.ink?.add?.length || 0) + (look.ink?.off?.length || 0) + (look.wear?.length || 0);
    return k === 1 ? w('countOne') : w('count', {n:k});
  }
  // what "Put in my save" will hand on, in words, and what is good to know
  function plan(h, n) {
    const look = S.look[n], out = [], l = lookOf(h, n, look.face);
    if (l) out.push(w('putFace', {name:l.name}) + (look.dressed && l.clothes ? ` (${w('putDress')})` : ''));
    if (!look.face) {
      if (HAIR_PARTS.some(([slot, , tone])=>look.hair[slot]?.src === 'bb' || (tone && look.hair[tone]))) out.push(w('putHair'));
      const parts = HAIR_PARTS.filter(([slot])=>look.hair[slot]?.src === 'lp').length + look.sets.tattoos.length + look.sets.skin.length;
      if (parts) out.push(w('putParts', {n:parts}));
    }
    const ink = tatPicks(h, n), k = ink.add.length + ink.off.length;
    if (k) out.push(w('putTat', {n:k}));
    if (look.wear.length) out.push(w('putOutfit', {k:S.put[n].k || '…'}));
    return out;
  }
  function warnings(h, n) {
    const look = S.look[n], X = C(h, n), out = [w('w_trial')];
    if (look.face) out.push(w('w_face'));
    const most = Math.max(h.tats?.()?.data?.seenMost || 17, tatList(h, n).filter(x=>x.worn).length);
    if (tatPicks(h, n).add.length && window.BodyTattoos.after(inkHost(h, n), n).length > most) out.push(h.tv('ttMany', {most}));
    if (look.wear.length) {
      const cats = look.wear.map(([id])=>X?.map.get(id)).filter(Boolean).map(x=>X.place(x.t).cat);
      if (!cats.some(c=>c === 'bottoms' || c === 'full')) out.push(w('w_legs'));
      if (look.wear.some(([id])=>{ const x = X?.map.get(id); return x?.t.npc || x?.v.allow; })) out.push(w('w_costume'));
    }
    return out;
  }

  // ---- Surprise me, Non-stop, Wild ideas, Look #, Start from now ---------------------------------------------------------------------
  const pick = a => a[Math.floor(Math.random() * a.length)];
  function surpriseClothes(h, n, lockIds, theme) {
    const X = C(h, n); if (!X || !OC()?.surprise) return null;
    const lock = [...lockIds];
    if (theme) { const t = X.order.filter(t=>!t.npc && !ADULT.test(t.name || '') && t.v.some(plainV) && (t.col || []).includes(theme)); if (t.length) { const x = pick(t), v = pick(x.v.filter(plainV)); if (v) lock.push(v.id); } }
    const keep = S.look[n].wear.filter(([id])=>lockIds.includes(id));
    return OC().surprise(X, {lock, keep}).filter(([id])=>{ const x = X.map.get(id); return x && (plainV(x.v) || lockIds.includes(id)) && !ADULT.test(x.t.name || ''); });
  }
  function surprise(h) {
    const n = S.n, locks = S.locks[n], b = barber(h);
    step(l=>{
      const X = C(h, n), wearLock = l.wear.filter(([id])=>locks.has('w:' + (X?.map.get(id)?.t.k || id))).map(([id])=>id);
      const clothes = surpriseClothes(h, n, wearLock, '');
      if (clothes) { const keep = l.wear.filter(([id])=>wearLock.includes(id)); l.wear = []; for (const [id, st] of [...keep, ...clothes]) wearOn(h, n, l, id, st); }
      if (!l.face && b?.data && !bbChar(b, n)?.problem) for (const [slot, kind, tone] of HAIR_PARTS) {
        if (locks.has(slot) || (slot === 'beard' && n !== 1) || (kind !== 'style' && kind !== 'beard')) continue;
        const list = bbOffer(b, n, kind).filter(o=>o.model && window.Stage3D?.hasModel?.(WHO_KEY[n], o.model) !== false);
        if (list.length) { l.hair[slot] = {src:'bb', id:pick(list).id}; const tones = bbOffer(b, n, tone); if (tones.length) l.hair[tone] = pick(tones).id; }
      }
    });
  }
  function stopNonstop() { if (S.nonstop) { clearInterval(S.nonstop); S.nonstop = 0; } }
  function idea(h, i) {
    const n = S.n, x = ideas(h, n)[i]; if (!x) return;
    step(l=>{ faceOn(l, x.l.id); l.dressed = !x.theme && !!x.l.clothes;
      if (x.theme) { const c = surpriseClothes(h, n, [], x.theme); if (c) { l.wear = []; for (const [id, st] of c) wearOn(h, n, l, id, st); } } });
  }
  function lookNumber(h) {
    const n = S.n, num = String(S.lookNo || '').trim(), id = /^\d{1,5}$/.test(num) ? window.LOOK_BUILDER_DATA?.numbers?.[WHO_KEY[n]]?.[num] : null, l = lookOf(h, n, id);
    if (!l) { S.msg = {n, kind:'bad', text:w('lookNoBad', {n:num || '?', who:w(WHO_KEY[n])})}; return; }
    step(x=>{ faceOn(x, l.id); x.dressed = !!l.clothes && !l.try; });
    S.msg = {n, kind:'ok', text:w('lookNoOk', {n:num, name:l.name})};
  }
  function fromNow(h) {
    const n = S.n, d = wearData(h, n).d;
    step(l=>{ l.face = ''; l.dressed = false; l.hair = {}; l.parts = {}; l.sets = {tattoos:[], skin:[]}; l.ink = {add:[], off:[]}; l.wear = [];
      for (const [id, st] of d?.now?.kits || []) { const x = C(h, n)?.map.get(id); if (x && plainV(x.v) && !ADULT.test(x.t.name || '')) wearOn(h, n, l, id, st); } });
  }

  // ---- "Put in my save": each part to its own writer ---------------------------------------------------------------------------
  async function put(h) {
    const n = S.n, look = JSON.parse(JSON.stringify(S.look[n])), b = barber(h), done = [], sel = h.selected(), P = S.put[n], X = C(h, n);
    const say = (kind, text) => { S.msg = {n, kind, text}; S.busy = false; if (onPage(h)) paint(h); };
    if (h.blocked()) return say('bad', w('wait'));
    if (!plan(h, n).length) return say('bad', w('nothing'));
    const ch = h.ch?.(), tap = id => ch.click('chPick', {dataset:{who:String(n), look:id}});
    if (look.face && (!ch || !lookOf(h, n, look.face))) return say('bad', w('faceNo'));
    S.busy = true; S.msg = null; paint(h);
    // 1. the clothes first (they can be refused): the Outfit editor's own check, then the Outfits page's rules for a place
    if (look.wear.length) {
      await h.oeLoad();
      const a = h.oeState(), c = a?.data?.characters?.[n];
      if (h.selected() !== sel || !a || a.loading || a.for !== sel) return say('bad', w('wait'));   // the list is still read (another page asked first)
      if (a.error || !c || c.problem) return say('bad', w('oeNo', {who:w(WHO_KEY[n])}));
      const list = c.slots || [], worn = c.current?.slot, allow = look.wear.some(([id])=>{ const x = X?.map.get(id); return !!(x?.v.allow || x?.t.npc); });
      const next = {kits:look.wear.map(k=>[String(k[0]), String(k[1])]), label:GENERIC, ...(allow ? {allow:true} : {})};
      let s = P.slot && h.oedit[n].has(P.slot) ? list.find(x=>x.slot === P.slot) : null;   // a second time: the same place again
      if (!s) {
        const at = await h.freePlace(n);
        if (h.selected() !== sel) return say('bad', w('wait'));
        // the game lists 10 outfits: without the Outfits page's own answer (at undefined) count as it does (engine list_full)
        const busy = x => (x.kits || []).length > 0 || x.label === GENERIC, listed = list.filter(x=>x.listed !== false).length;
        if (at === undefined && list.filter(busy).length >= listed) return say('bad', w('full', {who:w(WHO_KEY[n])}));
        s = list.find(x=>x.slot !== worn && x.listed !== false && HEX8.test(String(x.slot)) && !h.oedit[n].has(x.slot) && (at === undefined ? !(x.kits || []).length : x.slot === at)) || null;
      }
      if (!s) return say('bad', w('full', {who:w(WHO_KEY[n])}));
      let probs = [];
      if (!h.MOCK) {
        try {
          const r = await h.request('outfit_editor_check', {slot:sel, edit:{[WHO_KEY[n]]:{slots:{[s.slot]:{kits:next.kits, label:next.label, ...(allow ? {allowUnwritten:true} : {})}}}}, soft:true});
          probs = r?.refused ? [String(r.refused.text || r.refused.code || 'refused')] : Array.isArray(r?.problems?.[WHO_KEY[n]]?.[s.slot]) ? r.problems[WHO_KEY[n]][s.slot].map(String) : ['no answer'];
          if (allow) probs = probs.filter(x=>!ALLOWED.includes(x));
        } catch (e) { probs = [String(e?.detail || e?.code || e)]; }
      }
      if (h.selected() !== sel || h.blocked()) return say('bad', w('wait'));
      if (probs.length) return say('bad', w('checkNo', {why:[...new Set(probs.map(x=>{ const t = h.t('ostWhy_' + x); return t && t !== 'ostWhy_' + x ? fill(t, {who:w(WHO_KEY[n]), code:x}) : x; }))].join(' ').slice(0, 300)}));
      if (h.putOutfit(n, s, next)) return say('bad', w('full', {who:w(WHO_KEY[n])}));
      P.slot = s.slot; P.k = (list.filter(x=>x.listed !== false).indexOf(s) + 1) || '?'; done.push(w('putOutfit', {k:P.k}));
    }
    // 2. a face, alien or monster: Characters' own pick (a click on its card) and its clothes switch; ours goes when the draft has none
    let bad = '';
    if (look.face) {
      if (ch.pick(n) !== look.face) tap(look.face);
      if (ch.pick(n) !== look.face) bad = w('faceNo');
      else {
        P.look = look.face; const l = lookOf(h, n, look.face);
        if (l?.clothes) try { ch.toggled({dataset:{chClothes:String(n)}, checked:!!look.dressed}); } catch { /* the switch stays as it is */ }
        done.push(w('putFace', {name:l?.name || look.face}) + (look.dressed && l?.clothes ? ` (${w('putDress')})` : ''));
      }
    } else if (ch && P.look && ch.pick(n) === P.look) { tap(P.look); P.look = ''; }
    // 3. without a face: the barber's hair (only the kinds this page set: a pick of the Hair editor stays) and the parts of others
    if (!look.face) {
      P.hair ||= {}; let k = 0;
      const lpHair = new Set(HAIR_PARTS.filter(([slot])=>look.hair[slot]?.src === 'lp').map(([slot])=>slot));
      if (b?.data) for (const [slot, kind, tone] of HAIR_PARTS) {
        for (const [kk, id] of [[kind, look.hair[slot]?.src === 'bb' ? look.hair[slot].id : ''], [tone, tone && !lpHair.has(slot) ? look.hair[tone] || '' : '']]) {
          if (!kk) continue;
          if (id) { const now = bbNow(b, n, kk); h.hairSet(n, kk, id === now ? null : id); P.hair[kk] = id; if (id !== now) k++; }
          else if (P.hair[kk] && h.hair(n)?.get(kk) === P.hair[kk]) { h.hairSet(n, kk, null); delete P.hair[kk]; }
        }
      }
      if (k) done.push(w('putHair'));
      const LP = h.lp?.();
      if (LP?.set) {
        const want = [...HAIR_PARTS.filter(([slot])=>look.hair[slot]?.src === 'lp').map(([slot])=>look.hair[slot].id), ...look.sets.tattoos, ...look.sets.skin];
        if (want.length) { const r = await LP.ensure(h.lpHost()); if (!r?.data) bad = bad || w('partsNo'); }
        let j = 0;
        for (const id of P.parts || []) if (!want.includes(id)) LP.set(n, id, false);
        for (const id of want) if (LP.set(n, id, true, 'its')) j++;
        P.parts = want.slice();
        if (j) done.push(w('putParts', {n:j}));
        h.synced?.();
      }
    }
    // 4. the tattoos, on the look worn after this: the Tattoo editor's own picks stay, only what this page set before goes
    const ink = tatPicks(h, n);
    if (window.BodyTattoos?.ready(h) && (ink.add.length || ink.off.length || P.ink)) {
      const was = P.ink || {add:[], off:[]}, snap = h.tatSnap(n), other = {add:'off', off:'add'};
      const next = way => [...new Set([...snap[way].filter(id=>!was[way].includes(id) && !ink[other[way]].includes(id)), ...ink[way]])];
      const ours = way => ink[way].filter(id=>was[way].includes(id) || !snap[way].includes(id));
      P.ink = {add:ours('add'), off:ours('off')};
      h.tatAll(n, {add:next('add'), off:next('off')});
      if (ink.add.length + ink.off.length) done.push(w('putTat', {n:ink.add.length + ink.off.length}));
    }
    if (!done.length) return say(bad ? 'bad' : 'ok', bad || w('same'));
    say(bad ? 'bad' : 'ok', [bad, w('ok', {list:done.join(', '), button:h.t('generate')}), look.wear.length ? w('okWear', {k:P.k}) : ''].filter(Boolean).join(' '));
    h.render();
  }

  // ---- clicks and typing ----------------------------------------------------------------------------------------------------------
  function action(name, el, h) {
    if (!/^lkb[A-Z0-9]/.test(name || '')) return false;
    S.h = h;
    const n = S.n, d = el?.dataset || {}, redraw = () => paint(h), blocked = h.blocked();
    if (name !== 'lkbNonstop') stopNonstop();
    switch (name) {
      case 'lkbWho': { const k = Number(d.who) === 1 ? 1 : 0; if (k !== S.n) { S.n = k; S.more = 0; S.msg = null; S.key3d = ''; } redraw(); return true; }
      case 'lkbSlot': { S.slot = String(d.slot || ''); S.q = ''; S.more = 0; if (S.filt === 'fav') S.filt = 'all'; const s = slots(h, n).find(x=>x.key === S.slot); if (s?.view) cam(s.view); redraw(); return true; }
      case 'lkbFilt': S.filt = ['all', 'fav', 'fig'].includes(d.filt) ? d.filt : 'all'; S.more = 0; redraw(); return true;
      case 'lkbCostume': S.costume = !S.costume; S.more = 0; if (!S.costume && S.slot.startsWith('n:')) S.slot = 'hair'; redraw(); return true;
      case 'lkbMore': S.more += SHOW * 2; redraw(); return true;
      case 'lkbFav': { const k = String(d.key || ''); if (k) { const f = favs(); if (f.has(k)) f.delete(k); else f.add(k); store.set(FAV, [...f].slice(-800)); } redraw(); return true; }
      case 'lkbLock': { const k = String(d.key || ''); if (k) { if (S.locks[n].has(k)) S.locks[n].delete(k); else S.locks[n].add(k); } redraw(); return true; }
      case 'lkb3d': window.Stage3D?.setEnabled?.(true); S.failed3d = false; h.render(); return true;
      case 'lkbCam': if (CAMS.includes(d.cam)) cam(d.cam); redraw(); return true;
      case 'lkbSpin': { const st = S.st?.stage; if (S.spin) stopSpin(); else { try { st?.spinStart?.(1); S.spin = typeof st?.spinStart === 'function'; } catch { S.spin = false; } } redraw(); return true; }
      case 'lkbPhoto': void photo(); return true;
      case 'lkbIdeas': S.pop = 'ideas'; redraw(); return true;
      case 'lkbMine': S.pop = 'mine'; redraw(); return true;
      case 'lkbHelp': S.pop = 'help'; redraw(); return true;
      case 'lkbMake': S.pop = 'put'; S.msg = null; redraw(); return true;
      case 'lkbClose': S.pop = ''; redraw(); return true;
      case 'lkbDel': S.mine = mine().filter(y=>String(y.at) !== String(d.at)); store.set(MINE, S.mine); redraw(); return true;
      case 'lkbSave': { if (!rows(h, n).length) return true;
        const M = mine(), at = Date.now(), k = M.filter(x=>x.who === n).length + 1;
        M.unshift({who:n, at, name:`${w(WHO_KEY[n])} · ${w('name')} ${k}`, look:JSON.parse(JSON.stringify(S.look[n]))}); S.mine = M.slice(0, MINE_MOST); store.set(MINE, S.mine);
        S.msg = {n, kind:'ok', text:w('saved')}; redraw(); return true; }
    }
    if (blocked) return true;
    switch (name) {
      case 'lkbNonstop': if (S.nonstop) stopNonstop(); else { surprise(h); S.nonstop = setInterval(()=>{ const H = S.h; if (!H || !onPage(H) || H.blocked()) { stopNonstop(); return; } surprise(H); paint(H); }, 3500); } redraw(); return true;
      case 'lkbSurprise': surprise(h); cam('full'); redraw(); return true;
      case 'lkbFromNow': fromNow(h); redraw(); return true;
      case 'lkbIdea': idea(h, Number(d.i)); S.pop = ''; cam('full'); redraw(); return true;
      case 'lkbLookNo': lookNumber(h); cam('full'); redraw(); return true;
      case 'lkbUse': { const x = mine().find(y=>String(y.at) === String(d.at) && y.who === n);
        if (x) step(l=>{ const v = x.look, ok = k => Array.isArray(k) && HEX8.test(k[0]) && HEX8.test(k[1]);
          l.face = typeof v.face === 'string' ? v.face : ''; l.dressed = !!v.dressed; l.hair = v.hair && typeof v.hair === 'object' ? JSON.parse(JSON.stringify(v.hair)) : {}; l.parts = {};
          l.sets = {tattoos:(v.sets?.tattoos || []).filter(x=>typeof x === 'string'), skin:(v.sets?.skin || []).filter(x=>typeof x === 'string')};
          l.ink = {add:(v.ink?.add || []).filter(x=>HEX8.test(x)), off:(v.ink?.off || []).filter(x=>HEX8.test(x))}; l.wear = (v.wear || []).filter(ok).slice(0, MAX_LOOK); });
        S.pop = ''; redraw(); return true; }
      case 'lkbLook': { const id = String(d.id || ''), l = lookOf(h, n, id); if (!l) return true; step(x=>{ faceOn(x, x.face === id ? '' : id); x.dressed = false; }); redraw(); return true; }
      case 'lkbOffLook': step(x=>{ x.face = ''; x.dressed = false; }); redraw(); return true;
      case 'lkbDress': step(x=>{ x.dressed = !!el.checked; }); redraw(); return true;
      case 'lkbHair': { const slot = String(d.slot || ''), src = d.src === 'lp' ? 'lp' : 'bb', id = String(d.id || ''), hp = HAIR_PARTS.find(x=>x[0] === slot);
        if (!hp || S.look[n].face || (src === 'bb' && !HEX8.test(id))) return true;
        step(l=>{ const cur = l.hair[slot]; if (cur && cur.src === src && cur.id === id) { delete l.hair[slot]; if (hp[2]) delete l.hair[hp[2]]; } else { l.hair[slot] = {src, id}; if (src === 'lp' && hp[2]) delete l.hair[hp[2]]; } });
        redraw(); return true; }
      case 'lkbOffHair': { const hp = HAIR_PARTS.find(x=>x[0] === d.slot); step(l=>{ delete l.hair[d.slot]; if (hp?.[2]) delete l.hair[hp[2]]; }); redraw(); return true; }
      case 'lkbColour': { const kind = String(d.kind || ''), id = String(d.id || ''); if (!['colour', 'beardColour'].includes(kind) || S.look[n].face) return true;
        step(l=>{ if (id && HEX8.test(id)) l.hair[kind] = id; else delete l.hair[kind]; }); redraw(); return true; }
      case 'lkbSet': { const kind = String(d.slot || ''), id = String(d.id || ''); if (!SET_KINDS.includes(kind) || S.look[n].face) return true;
        step(l=>{ const a = l.sets[kind]; l.sets[kind] = a.includes(id) ? a.filter(x=>x !== id) : [...a, id]; }); redraw(); return true; }
      case 'lkbTat': { const id = String(d.id || ''), x = tatList(h, n).find(y=>y.o.id === id); if (!x) return true;
        step(l=>{ const way = x.worn ? 'off' : 'add', a = l.ink[way]; l.ink[way] = a.includes(id) ? a.filter(y=>y !== id) : [...a, id]; });
        if (S.q && TAT_VIEW[x.zone]) cam(TAT_VIEW[x.zone]);
        redraw(); return true; }
      case 'lkbOffTat': step(l=>{ l.ink = {add:l.ink.add.filter(x=>x !== d.id), off:l.ink.off.filter(x=>x !== d.id)}; }); redraw(); return true;
      case 'lkbOffSet': step(l=>{ if (SET_KINDS.includes(d.slot)) l.sets[d.slot] = l.sets[d.slot].filter(x=>x !== d.id); }); redraw(); return true;
      case 'lkbWear': { const id = String(d.id || ''), x = tileOf(h, n, id); if (!x) return true;
        const on = wornOf(h, n, x.t); step(l=>{ if (on) l.wear = l.wear.filter(k=>k[0] !== on[0]); else wearOn(h, n, l, id, x.v.state); });
        if (!on && !S.q) { const v = VIEW[C(h, n)?.place(x.t).cat]; if (v && v !== S.cam) cam(v); }
        redraw(); return true; }
      case 'lkbOffWear': step(l=>{ l.wear = l.wear.filter(k=>k[0] !== d.id); }); redraw(); return true;
      case 'lkbStyle': { const id = String(d.id || ''), x = tileOf(h, n, id); if (!x) return true;
        const vs = x.t.v.filter(canV), k = vs.findIndex(v=>v.id === id), v = vs[(k + (Number(d.dir) < 0 ? vs.length - 1 : 1)) % vs.length];
        if (v && v.id !== id) step(l=>{ const i = l.wear.findIndex(q=>q[0] === id); if (i >= 0) l.wear[i] = [v.id, v.state]; });
        redraw(); return true; }
      case 'lkbTone': { const id = String(d.id || ''), to = String(d.to || ''), x = tileOf(h, n, id), v = x?.t.v.find(y=>y.id === to && canV(y)); if (!v) return true;
        step(l=>{ const i = l.wear.findIndex(q=>q[0] === id); if (i >= 0) l.wear[i] = [v.id, v.state]; }); redraw(); return true; }
      case 'lkbUndo': if (S.hist[n].length) { S.redo[n].push(JSON.stringify(S.look[n])); S.look[n] = JSON.parse(S.hist[n].pop()); S.msg = null; } redraw(); return true;
      case 'lkbRedo': if (S.redo[n].length) { S.hist[n].push(JSON.stringify(S.look[n])); S.look[n] = JSON.parse(S.redo[n].pop()); S.msg = null; } redraw(); return true;
      case 'lkbClear': { const lk = S.locks[n]; step(l=>{ const X = C(h, n);
        if (!lk.has('face')) { l.face = ''; l.dressed = false; }
        for (const [slot, , tone] of HAIR_PARTS) if (!lk.has(slot)) { delete l.hair[slot]; if (tone) delete l.hair[tone]; }
        for (const kind of SET_KINDS) l.sets[kind] = l.sets[kind].filter(id=>lk.has('set:' + id));
        l.ink = {add:l.ink.add.filter(id=>lk.has('tt:' + id)), off:l.ink.off.filter(id=>lk.has('tt:' + id))};
        l.wear = l.wear.filter(([id])=>lk.has('w:' + (X?.map.get(id)?.t.k || id))); }); redraw(); return true; }
      case 'lkbPut': void put(h); return true;
    }
    return false;
  }
  function input(el, h) {
    if (el?.id === 'lkb-q') { S.q = String(el.value || '').slice(0, 60); S.more = 0; paint(h); return true; }
    if (el?.id === 'lkb-lookno') { S.lookNo = String(el.value || '').replace(/\D/g, '').slice(0, 5); return true; }
    return false;
  }
  window.LookBuilder = Object.freeze({pane, after, action, input, reset, words:()=>EN, _state:S});
})();
