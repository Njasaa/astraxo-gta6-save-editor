"""2026-12-14 Hair editor (Trial): Save Garage's Barber (engine/sgx/barber.py, by NotHGM, unchanged) through the app.
Part A needs no save, PS5 or network (it runs on GitHub, CI_TESTS): every refusal of the Barber has words, a broken or
wrong request is refused as barber_refused and never dropped, the library editor refuses hair, both /api/patch routes
hand it on, /api/barber is there. Part B runs only where the editor's own downloads are in this home folder (the
maintainer's PC): on each real save, a story hairstyle and a story beard go on, are read back worn, twice = once, and
nothing but the looks and the inventory changes; one of the 56 more beards (barber_more.py, six.mics.dev's ids) goes on,
is read back by name, and the story beard goes back on over it."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import app

ok = bad = 0
def check(c, what, detail=''):
    global ok, bad
    if c: ok += 1; print('PASS', what)
    else: bad += 1; print('FAIL', what, detail)

def refused(fn):
    try:
        fn()
    except app.Fail as e:
        return e
    return None

# A. no save needed
BB, FE = app._barber_mod()
codes = {'bad_request', 'not_offered', 'barber_layout', 'barber_no_hair', 'several_rows', 'items_layout', 'item_limit', 'guid_overflow', 'verify_failed'}
check(all(c in (BB.__doc__ or '') for c in codes) and codes <= set(app.BARBER_SAY), 'every refusal the Barber names has words in BARBER_SAY', sorted(codes - set(app.BARBER_SAY)))
check(app._barber_apply(b'x', None) == (b'x', 0) and app._barber_apply(b'x', {}) == (b'x', 0), 'no hair asked: the save as it was, 0')
e = refused(lambda: app._barber_apply(b'x', {'mandy': {'style': '04978c49'}}))
check(e is not None and e.code == 'barber_refused' and e.detail == 'Hair: the change was not understood.', 'a character the Barber does not know: refused as barber_refused', e and e.detail)
e = refused(lambda: app._barber_apply(b'x', {'lucia': {'beard': 'dd236196'}}))
check(e is not None and e.code == 'barber_refused' and 'not offered' in e.detail and 'Lucia' in e.detail, 'a beard for Lucia: refused, and the reason names her', e and e.detail)
e = refused(lambda: app._barber_apply(b'x', {'jason': {'style': '9b3c1601'}}))
check(e is not None and e.code == 'barber_refused' and 'not offered' in e.detail, 'Lucia’s other-character hair for Jason: refused (not his to wear)', e and e.detail)
check(BB.BY_ID['jason']['beard'].get('dd236196', {}).get('source') == 'story' and BB.BY_ID['lucia']['style'].get('9b3c1601', {}).get('source') == 'npc',
      'the offer has Jason’s story beards and Lucia’s other-character hair')
e = refused(lambda: app.job_patch(app.LIBEDIT_FILE, [], barber={'jason': {'beard': 'dd236196'}}))
check(e is not None and e.code == 'bad_request', 'hair for the library editor’s save: bad_request, not dropped', e and e.code)
e = refused(lambda: app.barber_read('no such slot'))
check(e is not None and e.code == 'bad_slot', '/api/barber for a slot that is not there: bad_slot', e and e.code)
src = open(os.path.join(HERE, 'app.py'), encoding='utf-8').read()
check("path == '/api/barber'" in src and src.count("bb = body.get('barber') or None") == 1 and 'job_patch(slot, changes, oe, pk, cp, tr, tt, bb)' in src
      and 'job_patch(LIBEDIT_FILE, changes, oe, pk, cp, tr, tt, bb)' in src, 'H: /api/barber is there and both /api/patch routes hand the hair on')

import barber_more
more = [o for o in BB.OFFER['jason']['beard'] if o['source'] == 'more']
app._barber_mod()
check(len(more) == 56 and len(BB.OFFER['jason']['beard']) == 70 and len({o['name'] for o in more}) == 56, 'more beards: 56 offered once (asked twice), each with its own name', len(more))
check(all(int(o['id'], 16) in BB.BEARD_KITS and not o['row'] and o['wears'] == o['id'] and o['group'] for o in more),
      'more beards: only kits the Barber already reads as Jason\'s beards, worn as a story beard is (no inventory row), each with its group')
check(not set(barber_more.BEARDS) & set(BB.BEARD_WORN.values()) and BB.BY_ID['jason']['beard']['dd236196']['source'] == 'story',
      'more beards: none of the barber\'s 6 worn kits or the story beards twice')
check(BB._norm({'jason': {'beard': '9690ea0f'}})[0][2]['name'] == 'Goatee 04 · straight' and BB.name(0x0e44a60a) == "Billy's goatee",
      'more beards: the Barber takes one (Goatee 04) and names a worn one (Billy\'s goatee)')
e = refused(lambda: app._barber_apply(b'x', {'lucia': {'beard': '9690ea0f'}}))
check(e is not None and e.code == 'barber_refused', 'more beards: never for Lucia', e and e.detail)

# B. real saves, where this PC has them (not on GitHub)
saves = sorted(glob.glob(os.path.join(os.path.expanduser('~'), 'GTA6SaveEditor', 'consoles', '*', 'sessions', '*', 'dec', 'sdimg_SAVEDATASARC*', 'SARC*')),
               key=os.path.getmtime, reverse=True)[:12]
tried = 0
for f in saves:
    b = open(f, 'rb').read()
    try:
        r = BB.read(b)
    except FE:
        continue
    ch = {c['key']: c for c in r['characters']}
    if any(c['problem'] for c in ch.values()):
        continue
    name = os.path.basename(f)
    pick = {'lucia': {'style': 'a187dec1'}, 'jason': {'beard': 'dd236196', 'style': 'f9b3548c'}}
    new, n = app._barber_apply(b, pick)
    after = {c['key']: c['current'] for c in BB.read(new)['characters']}
    check(n == 3 and after['lucia'].get('style', {}).get('id') == 'a187dec1' and after['jason'].get('beard', {}).get('id') == 'dd236196'
          and after['jason'].get('style', {}).get('id') == 'f9b3548c', '%s: a story hairstyle for each and Jason’s full beard, read back worn' % name, after)
    again, n2 = app._barber_apply(new, pick)
    check(again == new and n2 == 0, '%s: the same picks again change nothing' % name)
    from sgx import featurelib as fl, money as sg_money
    s0, s1 = fl.Save(b), fl.Save(new)
    keep = {s0.index(BB.LOOKS), s0.index(sg_money.SEC_INV)}
    check(len(s0.secs) == len(s1.secs) and all(x == y for i, (x, y) in enumerate(zip(s0.secs, s1.secs)) if i not in keep), '%s: only the looks and the inventory change' % name)
    g, n3 = app._barber_apply(new, {'jason': {'beard': '9690ea0f'}})
    cur = {c['key']: c['current'] for c in BB.read(g)['characters']}['jason'].get('beard', {})
    back, n4 = app._barber_apply(g, {'jason': {'beard': 'dd236196'}})
    check(n3 == 1 and cur.get('id') == '9690ea0f' and cur.get('name') == 'Goatee 04 · straight' and n4 == 1 and back == new,
          '%s: a more beard (Goatee 04) goes on and reads back by name; the full beard goes back on to the same bytes' % name, cur)
    tried += 1
    if tried >= 4:
        break
print('B: %d real saves tried%s' % (tried, '' if tried else ' (none in this home folder: part B is for the maintainer’s PC)'))
print('%d passed, %d failed' % (ok, bad))
sys.exit(1 if bad else 0)
