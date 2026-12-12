"""Characters (Trial, 2026-12-11, engine/characters.py): every look on and off, on the 8 real saves, both characters.
Uses the saves of testdata/learn read only (or the folder given with --saves); nothing is written back or sent.

PART 1, the engine, in several processes. For each of the 33 looks, with and without the look's clothes:
  apply() changes PlayerAppearance only; the other character's entry keeps its bytes; in the character's own entry only
  the look records with a face, the outfit worn, the two pointers, the cache and the times may differ; the kits are the
  ones the copied data names (compared here with charlooksworn / charlooksdata, not with the module's own helpers); read()
  says the look is on; the same again changes nothing; "back" with the kept copy gives the WHOLE save back byte for byte;
  "back" without a copy reads as the own look again and leaves no piece of the look, and Lucia has her six body kits that
  Mandy's block takes out (engine/play_as.py names them). Mandy with her clothes is byte for byte play_as.apply().
  Without the look's clothes she keeps her own outfit, not one that is on for a while only (save03 was made in one).
  One look to another, with and without a copy. Both characters in one edit.
  A look that is only half gone (her own head back, the rest of the look still on): not the own look, no copy is taken of it,
  and both ways back work.
  What the game may have changed while a look was on (a look record filled, clothes changed, the times moved on, an outfit
  emptied): "back" still puts the own look in every record with a face, and no pointer on an empty outfit.
PART 2, the refusals: an unknown look, the other character's look, two choices for one character; a save laid out another
  way offers nothing for that character and refuses every look; a copy that is damaged, of the other character, of another
  game or not a copy of an own look is never used; the self-check made to fail on purpose (verify_failed, nothing given back).
  The copy of another slot (save05 and save06 are two saves of one game): only its face, hair and body come back, never its
  clothes. The own look that is on and another one that is kept: the kept one takes its place.
  The editor's own readers and Save Doctor read every save with a look as they read it before, the other character's
  outfits and the wardrobe exactly so.
PART 3, the editor, on every save (money.py): the two rows, only where the policy has them; a change writes what apply()
  writes; a change made on another look, or not in the page's form, is stale. The rules with saved outfits, for Lucia and
  for Jason, each with its control (the same change goes through without the look): a saved outfit, the same one worn now,
  "wear the main outfit again" in one edit with a look (playas_with_outfits, either order), and while a look is on
  (playas_look_on); the other character's outfits go through.
  The editor's own path (app.py, the import stood in, a data folder of its own): a users' build and the library editor have
  no rows, no table and refuse the change by name; the owner's build keeps the own look in a file BEFORE the new save is
  made, and puts exactly that back; a friend's save swapped into the slot (app._use_base): both Lucias are kept, each save
  gets its own back, and a save of a third game gets neither; the copy of another slot, no copy, a damaged file, a copy sent
  by the page, a folder that cannot be written, a refused Prepare; what the page is told about the copy.

Run: python -B engine/test_characters.py            (about 5 minutes)
     python -B engine/test_characters.py --all      (also reads every save on this PC: which look does each one have?)"""
import functools
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import characters as C  # noqa: E402
import money  # noqa: E402
import play_as as PA  # noqa: E402
from sgx import charlooks as CL, charlooksdata as CD, charlooksworn as CW, jsonedit as je  # noqa: E402

PASS, FAIL = [], []
T0 = time.time()
SEC_KEY = '$0x%08x' % PA.SEC
MAY = (PA.K_RECS, PA.K_ACTIVE, PA.K_PREF, PA.K_HEAD, PA.K_TIMERS)
PROVEN = {'mandy': 'mandy', 'vicki': 'vicki', 'sexyy_red': 'tal_sr', 'valentina': 'valentina'}    # our id -> his
# the copied files (Save Garage 1.57.0): nobody edits them here; a newer copy changes these on purpose
# 2026-12-11: the whole of 1.57.0 is in engine/sgx now (tools/vendor_savegarage.py): the same code, only the copy's header
# line is new, charlooks.py imports storyhair.py again, and storyhair157.py (1.57.0's storyhair.py under another name) is
# gone, as storyhair.py is 1.57.0's itself
COPIED = {'charlooks.py': 'a0e98037c33d1ce5b6fb3a6098a92e3721a1ac94f2e16de1878047e2ec897ddd',
          'charlooksdata.py': 'cd97db9c202eb1091f65bc906aa1503048467dea382cf6a25bedf9a12b2ecc3a',
          'charlooksworn.py': 'd73eccfc07289963b21708f50fc36478067473e18f0412cf71660179bd46d49d',
          'storyhair.py': 'dd24b53d256939aaeca62827740929b93d5745ea98f7d0435aa24d1b45812c47'}


def check(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    if not ok:
        print('FAIL', name, str(detail)[:300], flush=True)


def raised(fn, *args, **kw):
    """The code of the SaveError fn raises, 'none' when it raises nothing, or the class name of anything else."""
    try:
        fn(*args, **kw)
    except money.SaveError as e:
        return str(e)
    except Exception as e:                            # noqa: BLE001
        return type(e).__name__
    return 'none'


def learn():
    """The 8 real saves: --saves <folder>, testdata/learn here, else the main tree's (a worktree has no testdata)."""
    at = [Path(sys.argv[sys.argv.index('--saves') + 1])] if '--saves' in sys.argv else []
    for d in at + [HERE / 'testdata' / 'learn', Path.home() / 'Desktop' / 'gta6-save-editor-main' / 'engine' / 'testdata' / 'learn']:
        got = sorted(d.glob('save0[1-8].dat')) if d.is_dir() else []
        if len(got) == 8:
            return got
    return []


# ---- the save as this test reads it (its own reading, not the module's) ----

@functools.lru_cache(maxsize=12)
def sections(b):
    ents, secs, *_ = money._load(b)
    return [e[0] for e in ents], secs


def appearance(b):
    ids, secs = sections(b)
    return secs[ids.index(PA.SEC)]


@functools.lru_cache(maxsize=24)
def entry(b, inv):
    """(index, raw text, parsed entry, {record: [(kit, state)]}) of a character. Kept for the last saves asked for: read only."""
    t = appearance(b)
    ents = json.loads(t)[PA.CODE][SEC_KEY][PA.K_ENTS]
    li = next(i for i, e in enumerate(ents) if int(e['$key'], 16) == PA.PEDS[inv])
    recs = {int(r['$key'], 16): [(k[PA.K_KIT]['$data'][2:], k[PA.K_STATE]['$data'][2:]) for k in r[PA.K_KITS]] for r in ents[li][PA.K_RECS]}
    return li, je.get(t, PA._PATH + [li]), ents[li], recs


def rebuilt(b, txt):
    ents, secs, gaps, head, tail = money._load(b)
    secs[money._sec(ents, PA.SEC)] = txt
    return money._rebuild(head, [list(e) for e in ents], secs, gaps, tail)


def role(who, k):
    return CD.OWN[who].get(k) or CD.ROLES.get(k)


def with_face(inv, recs):
    """The look records that hold a face: 3db5f65a always; 2750d0b2, 13cbed55 and a714bf1a only where the game filled them."""
    return [k for k in recs if k not in CL.OUTFIT_SLOTS and k != PA.MAIN and any(role(C.WHO[inv], x) in ('head', 'eyes') for x, _ in recs[k])]


def same_but(b, out, inv, name, where):
    """Everything a look must not touch, compared as bytes; the records of the character that did change."""
    ids0, s0 = sections(b)
    ids1, s1 = sections(out)
    i = ids0.index(PA.SEC)
    check(ids0 == ids1 and all(x == y for k, (x, y) in enumerate(zip(s0, s1)) if k != i) and s0[i] != s1[i],
          '%s: only PlayerAppearance changes' % name, where)
    check(entry(b, 1 - inv)[1] == entry(out, 1 - inv)[1], '%s: the other character’s entry keeps its bytes' % name, where)
    _, raw0, ent0, r0 = entry(b, inv)
    _, raw1, ent1, r1 = entry(out, inv)
    m0, m1 = je.members(raw0), je.members(raw1)
    check([k for k, _ in m0] == [k for k, _ in m1] and all(x == y for (k, x), (_, y) in zip(m0, m1) if k not in MAY),
          '%s: every other field of the entry keeps its bytes' % name, where)
    check(list(r0) == list(r1) and all({k: v for k, v in x.items() if k != PA.K_KITS} == {k: v for k, v in y.items() if k != PA.K_KITS}
                                       for x, y in zip(ent0[PA.K_RECS], ent1[PA.K_RECS])), '%s: the look records are the same ones, only kits differ' % name, where)
    return {k for k in r0 if r0[k] != r1[k]}


def kits_right(b, out, inv, look, clothes, name, where):
    """The kits written, against the copied data itself."""
    who, p = C.WHO[inv], C._preset(inv, look)
    _, _, e0, r0 = entry(b, inv)
    _, _, e1, r1 = entry(out, inv)
    faces = with_face(inv, r0)
    keep = CL.KEEP_KITS if look in PROVEN else frozenset()      # the working saves keep her upper-body skin (and two hair strands)
    if look in PROVEN:
        src = CW.LOOKS[PROVEN[look]]
        want = [tuple(x) for g in ('face', 'hair', 'body') for x in src[g]]
        gone = {'head', 'eyes', 'brows', 'lashes', 'hands', 'feet'}
    else:
        want = [tuple(x) for g in ('face', 'hair', 'body') for x in p[g]]
        gone = {'head', 'eyes', 'brows', 'lashes'} | ({'hands', 'feet'} if p['body'] else set())
    names = {x for x, _ in want}
    check(PA.BASE in faces and all(r1[f].count(x) == 1 for f in faces for x in want), '%s: every record with a face holds each kit of the look once' % name, where)
    left = {x for f in faces for x, _ in r1[f] if CD.OWN[who].get(x) in gone and x not in names | keep}
    check(not left, '%s: no head, eyes, brows, hands or feet of %s’s own are left beside it' % (name, who), (where, left))
    if look in PROVEN and clothes and look != 'mandy':
        src = CW.LOOKS[PROVEN[look]]
        check(r1[PA.MAIN] == [tuple(x) for x in src['worn']] and {tuple(x) for x in src['outfit']} <= set(r1[PA.MAIN]),
              '%s: the outfit worn is exactly the one the working save holds' % name, where)
    if look in PROVEN and look != 'mandy':
        cache = je.get(appearance(out), PA._PATH + [entry(out, inv)[0], PA.K_HEAD])
        used = {x for x, _ in r1[PA.MAIN]}
        check(all(v.encode() in cache for k, v in CW.LOOKS[PROVEN[look]]['cache'].items() if k in used), '%s: the cache holds the working save’s own entries' % name, where)
    if look not in PROVEN and clothes and p['outfit']:
        own = [x for x in r1[PA.MAIN] if x[0] not in {k for k, _ in p['outfit']}]
        check([x for x in r1[PA.MAIN] if x not in own] == [(k, CL.BASE) for k, _ in p['outfit']] and all(CL.group_of(who, k) for k, _ in own),
              '%s: the outfit worn is the look’s outfit, every kit at BASE' % name, where)
    if clothes and p['outfit'] or look in PROVEN:
        check(all(int(e1[f]['$data'], 16) == PA.MAIN for f in (PA.K_ACTIVE, PA.K_PREF)), '%s: both pointers are on the outfit worn' % name, where)
    else:
        check(all(e1[f] == e0[f] for f in (PA.K_ACTIVE, PA.K_PREF)) and (r1[PA.MAIN] == r0[PA.MAIN] or PA.MAIN in faces),
              '%s: what %s wears stays as it is' % (name, who), where)


def own_clothes_kept(b, out, inv, name, where):
    """A proven look without its clothes: her own outfit is in the outfit worn. Her own is the one the Preferred pointer names;
    the one the Active pointer names is on now, and where the two differ it is there for a while only (save03: a mission's)."""
    who = C.WHO[inv]
    _, _, e0, r0 = entry(b, inv)
    r1 = entry(out, inv)[3]
    on, pref = (int(e0[f]['$data'], 16) for f in (PA.K_ACTIVE, PA.K_PREF))
    other = PA.MAIN not in (on, pref) and r0.get(pref) and not any(role(who, x) in ('head', 'eyes') for x, _ in r0[pref])
    had = r0[pref] if other else r0[PA.MAIN]
    check([x for x in had if not CL.group_of(who, x[0])] == [x for x in r1[PA.MAIN] if not CL.group_of(who, x[0])], '%s: she keeps her own outfit' % name, where)


SIX = {'07d27af3', '343c3d48', '492eee75', '144e6ee3', '5ba5864b', '9b098d4e'}      # her own body kits that Mandy's block takes out (play_as.py)
BLOCK = {'dd500b66', '1da907af'}                                                    # two kits that only Mandy's block brings


def start_right(b, start, inv, look, name, where):
    """The save b had a look and got "back" without a copy: the start look is in every record with a face, nothing of the look is left."""
    who, r0, r1 = C.WHO[inv], entry(b, inv)[3], entry(start, inv)[3]
    head = next(k for k in CL.OWN_LOOK[who]['face'] if role(who, k) == 'head')
    want = {k for g in CL.GROUPS for k in CL.OWN_LOOK[who][g]}
    faces = with_face(inv, r0)
    r = C.read(start)[inv]
    check(r['now'] == 'own' and all(head in [k for k, _ in r1[f]] for f in faces) and want <= {k for k, _ in r1[PA.BASE]},
          '%s: back without a copy gives the face, hair and body the game starts with' % name, (where, r))
    look_kits = {k for g in CL.GROUPS for k, _ in C._preset(inv, look)[g]} - want - {k for k, _ in r0[PA.BASE]}
    left = {k for f in faces + [PA.MAIN] for k, _ in r1[f]} & (look_kits | BLOCK)
    check(not left, '%s: back without a copy leaves no kit of the look in a record with a face or in the outfit worn' % name, (where, left))
    if inv == 0:
        gone = {'%08x' % f: sorted(k for k in SIX if [x for x, _ in r1[f]].count(k) != 1) for f in faces if {k for k, _ in r0[f]} >= SIX}
        check(len(gone) == len(faces) and not any(gone.values()), '%s: back without a copy gives Lucia her six body kits back, in every record with a face' % name, (where, gone))


def own_head(b, on, inv):
    """The save `on` with only the head back to the character's own (b's), in every record that has another one."""
    who, t, (li, _, ent, recs) = C.WHO[inv], appearance(on), entry(on, inv)
    head = next(k for k, _ in entry(b, inv)[3][PA.BASE] if role(who, k) == 'head')
    for i, r in enumerate(ent[PA.K_RECS]):
        kits = recs[int(r['$key'], 16)]
        new = [(head, s) if role(who, k) == 'head' else (k, s) for k, s in kits]
        if new != kits:
            t = je.put(t, PA._PATH + [li, PA.K_RECS, i, PA.K_KITS], CL._text(new))
    return rebuilt(on, t)


def one_save(job):
    """Part 1 on one save and every third look from `first` on; in its own process. -> (PASS, FAIL, looks done, the save ends
    as the game writes it)"""
    path, first = job
    PASS.clear()
    FAIL.clear()                                       # a process takes several jobs
    b, n = Path(path).read_bytes(), Path(path).stem
    sha = hashlib.sha1(b).hexdigest()
    rows = C.read(b)
    whole = rebuilt(b, appearance(b))                  # this save with the zero bytes at its end as the game writes them: 7 of the 8
    check(whole.rstrip(b'\0') == b.rstrip(b'\0'), 'the engine’s own writer gives the save back, but for zero bytes at the end', n)
    check([(r['inv'], r['who'], r['now'], r['clothes'], r['problem']) for r in rows] == [(0, 'lucia', 'own', False, None), (1, 'jason', 'own', False, None)],
          'read: both characters have the own look', (n, rows))
    sg = CL.read(b)['characters']
    check(all(sg[w]['now'] == 'own' and sg[w]['problem'] is None for w in C.WHO), 'Save Garage’s reader says the same', n)
    copies = [C.own(b, inv) for inv in (0, 1)]
    check(all(C.re.fullmatch('[0-9a-f]{16}', x) for r in rows for x in (r['game'], r['own'])) and [(r['game'], r['own']) for r in rows] == [(c['game'], C.mark(c)) for c in copies],
          'read: which game the save is of, and the mark of the own look that is on', (n, rows))
    for inv in (0, 1):
        check(copies[inv] and C.copy_ok(copies[inv], inv) and not C.copy_ok(copies[inv], 1 - inv), 'own: a whole copy, and only for its own character', n)
        check(C.copy_ok(json.loads(json.dumps(copies[inv])), inv), 'own: the copy is the same after a trip through a JSON file', n)
    done = 0
    for lk in C.looks()[first::3]:
        inv, look = lk['inv'], lk['id']
        for clothes in (True, False):
            name = '%s %s' % (look, 'with clothes' if clothes else 'without')
            out, log = C.apply(b, [{'inv': inv, 'look': look, 'clothes': clothes}])
            on = clothes and lk['clothes']
            check(len(log) == 1 and log[0] == {'what': 'characters', 'who': C.WHO[inv], 'look': look, 'was': 'own', 'trial': True, 'name': lk['name'], 'clothes': on},
                  '%s: the log line' % name, (n, log))
            changed = same_but(b, out, inv, name, n)
            check(changed <= set(C.FIVE), '%s: only the five known look records change here' % name, (n, ['%08x' % k for k in changed]))
            kits_right(b, out, inv, look, clothes, name, n)
            if look in PROVEN and not clothes:
                own_clothes_kept(b, out, inv, name, n)
            r = C.read(out)
            check(r[inv] == dict(rows[inv], now=look, clothes=on, own=None) and r[1 - inv] == rows[1 - inv], '%s: the save reads as having it on, and as the same game' % name, (n, r))
            check(CL.read(out)['characters'][C.WHO[inv]]['now'] == C._SG[(inv, look)], '%s: Save Garage’s reader sees the same look' % name, n)
            check(C.own(out, inv) is None and C.own(out, 1 - inv) == copies[1 - inv], '%s: no copy of an own look is taken from it' % name, n)
            if look == 'mandy' and clothes:
                check(out == PA.apply(b, ['mandy'])[0], 'mandy with clothes: byte for byte what play_as writes', n)
            again, log2 = C.apply(out, [{'inv': inv, 'look': look, 'clothes': clothes}])
            check(again == out and log2 == [], '%s: the same again changes nothing' % name, (n, log2))
            if clothes:
                readers(b, out, inv, name, n)
            back, log3 = C.apply(out, [{'inv': inv, 'look': 'own', 'own': copies[inv]}])
            check(back == whole, '%s: back with the kept copy gives the whole save back, byte for byte' % name, (n, len(back), len(b)))
            check(len(log3) == 1 and (log3[0]['look'], log3[0]['was'], log3[0]['back']) == ('own', look, 'copy'), '%s: back says it used the copy' % name, (n, log3))
            start, log4 = C.apply(out, [{'inv': inv, 'look': 'own'}])
            same_but(out, start, inv, name + ', back without a copy', n)
            r = C.read(start)
            check(log4[0]['back'] == 'start' and r[inv] == dict(rows[inv], own=r[inv]['own']) and r[1 - inv] == rows[1 - inv], '%s: back without a copy: it reads as the own look, and says it used none' % name, (n, log4))
            start_right(b, start, inv, look, name, n)
            done += 1
    if first:
        return list(PASS), list(FAIL), done, whole == b
    # one look to another: first the kept copy, else the start look, comes back
    for inv, first, then in ((0, 'mandy', 'vicki'), (0, 'mandy', 'andrea'), (0, 'mandy', 'celine'), (0, 'andrea', 'valentina'), (0, 'vicki', 'mandy'), (0, 'story_face_36', 'jaylah'), (1, 'billy', 'bush'), (1, 'erjon', 'story_face_35')):
        on = C.apply(b, [{'inv': inv, 'look': first}])[0]
        direct = C.apply(b, [{'inv': inv, 'look': then}])[0]
        got, log = C.apply(on, [{'inv': inv, 'look': then, 'own': copies[inv]}])
        check(got == direct and log[0]['was'] == first, '%s, then %s with the copy: the same bytes as %s on the own look' % (first, then, then), n)
        got, log = C.apply(on, [{'inv': inv, 'look': then}])
        kits = {k for k, _ in entry(got, inv)[3][PA.BASE]}
        check(C.read(got)[inv]['now'] == then and C.apply(got, [{'inv': inv, 'look': then}]) == (got, []), '%s, then %s without a copy: it reads as %s, and is settled' % (first, then, then), n)
        if inv == 0 and then != 'mandy':             # Mandy's block takes her second Hand piece out; the other looks keep it
            check(all('343c3d48' in [k for k, _ in entry(x, 0)[3][f]] for x in (direct, got) for f in with_face(0, entry(b, 0)[3])), '%s, then %s without a copy: her second Hand piece is there, as with %s at once' % (first, then, then), n)
        if then in PROVEN and then != 'mandy':       # the looks of the working saves keep her own teeth, eye caps and skin
            check({k for k, r in CD.OWN['lucia'].items() if r in ('teeth', 'eyecaps') and k in CL.OWN_LOOK['lucia']['face']} | {'c4a50ff5'} <= kits,
                  '%s, then %s without a copy: the own teeth, eye caps and skin the look builds on are there' % (first, then), n)
    # a look that is only half gone: her own head is back, the rest of the look is not
    for inv, look, then in ((0, 'vicki', 'celine'), (0, 'andrea', 'mandy'), (0, 'mandy', 'vicki'), (0, 'story_face_36', 'andrea'), (1, 'billy', 'bush')):
        name, half = '%s but for the head' % look, own_head(b, C.apply(b, [{'inv': inv, 'look': look}])[0], inv)
        r = C.read(half)
        check(r[inv] == dict(rows[inv], now='mixed', own=None) and C.own(half, inv) is None, '%s: not the own look, and no copy of an own look is taken from it' % name, (n, r[inv]))
        back, log = C.apply(half, [{'inv': inv, 'look': 'own', 'own': copies[inv]}])
        check(back == whole and (log[0]['was'], log[0]['back']) == ('mixed', 'copy'), '%s: back with the kept copy gives the whole save back' % name, (n, log))
        start, log = C.apply(half, [{'inv': inv, 'look': 'own'}])
        check((log[0]['was'], log[0]['back']) == ('mixed', 'start'), '%s: back without a copy says so' % name, (n, log))
        start_right(b, start, inv, look, name, n)
        check(C.apply(half, [{'inv': inv, 'look': then, 'own': copies[inv]}])[0] == C.apply(b, [{'inv': inv, 'look': then}])[0], '%s, then %s with the copy: the same bytes as %s on the own look' % (name, then, then), n)
    # the same look, its clothes on and off
    on = C.apply(b, [{'inv': 0, 'look': 'vicki', 'clothes': True}])[0]
    bare = C.apply(b, [{'inv': 0, 'look': 'vicki', 'clothes': False}])[0]
    check(C.apply(on, [{'inv': 0, 'look': 'vicki', 'clothes': False, 'own': copies[0]}])[0] == bare, 'vicki’s clothes off again, with the copy: as if they were never on', n)
    check(C.apply(on, [{'inv': 0, 'look': 'vicki', 'clothes': False}]) == (on, []), 'vicki’s clothes off again without a copy: nothing to do (her own are not known)', n)
    check(entry(C.apply(bare, [{'inv': 0, 'look': 'vicki', 'clothes': True}])[0], 0)[3] == entry(on, 0)[3], 'vicki’s clothes on later: the same kits as at once', n)
    # both characters in one edit
    both, log = C.apply(b, [{'inv': 0, 'look': 'vicki'}, {'inv': 1, 'look': 'billy', 'clothes': False}])
    check([x['who'] for x in log] == ['lucia', 'jason'] and entry(both, 0)[1] == entry(on, 0)[1]
          and entry(both, 1)[1] == entry(C.apply(b, [{'inv': 1, 'look': 'billy', 'clothes': False}])[0], 1)[1], 'both characters in one edit: each as alone', n)
    back, log = C.apply(both, [{'inv': 1, 'look': 'own', 'own': copies[1]}, {'inv': 0, 'look': 'own', 'own': copies[0]}])
    check(back == whole and len(log) == 2, 'both back in one edit: the whole save again', n)
    meanwhile(b, copies, n)
    check(hashlib.sha1(Path(path).read_bytes()).hexdigest() == sha, 'the save on disk is as it was', n)
    return list(PASS), list(FAIL), done, whole == b


def readers(b, out, inv, name, where):
    """The editor's own pages and Save Doctor read the save with the look as they read it before."""
    import neon_outfits as NO
    import save_doctor as SD
    for what, fn, more in (('read', NO.read, ()), ('outfits', NO.outfits, (inv,)), ('outfit_list', NO.outfit_list, (inv,)),
                           ('wardrobe_list', NO.wardrobe_list, (inv,)), ('Save Doctor', SD.scan, ())):
        check(raised(fn, out, *more) == raised(fn, b, *more) == 'none', '%s: the editor’s %s reads the save' % (name, what), where)
    check(NO.outfits(out, 1 - inv) == NO.outfits(b, 1 - inv) and NO.outfit_list(out, 1 - inv) == NO.outfit_list(b, 1 - inv), '%s: the other character’s outfits read the same' % name, where)
    check(NO.garments(out, inv) == NO.garments(b, inv), '%s: the wardrobe reads the same' % name, where)
    d0, d1 = SD.scan(b), SD.scan(out)
    check((d0['ok'], d0['score'], [f.get('id') for f in d0['problems']]) == (d1['ok'], d1['score'], [f.get('id') for f in d1['problems']]),
          '%s: Save Doctor finds the same as before' % name, (where, d0['score'], d1['score']))


def meanwhile(b, copies, n):
    """The game was played with the look on: what it may have changed, and the way back then."""
    on = C.apply(b, [{'inv': 0, 'look': 'mandy'}])[0]
    t = appearance(on)
    li, _, ent, recs = entry(on, 0)
    at = {int(r['$key'], 16): i for i, r in enumerate(ent[PA.K_RECS])}
    put = lambda txt, path, tok: je.put(txt, PA._PATH + [li] + path, tok)          # noqa: E731
    full = je.get(t, PA._PATH + [li, PA.K_RECS, at[PA.BASE], PA.K_KITS])
    spare = next(k for k in at if k not in C.FIVE and k not in CL.OUTFIT_SLOTS and not recs[k])     # a look record nobody filled
    t = put(t, [PA.K_RECS, at[PA.LOOK3], PA.K_KITS], full)                          # the game filled two more look records
    t = put(t, [PA.K_RECS, at[spare], PA.K_KITS], full)
    t = put(t, [PA.K_RECS, at[PA.MAIN], PA.K_KITS], CL._text([('f3922468', CL.BASE)]))   # other clothes
    times = je.get(t, PA._PATH + [li, PA.K_TIMERS]).replace(b'1567323769', b'1570000000')
    t = put(t, [PA.K_TIMERS], times)
    then = rebuilt(on, t)
    check(C.read(then)[0]['now'] == 'mandy' and not C.read(then)[0]['clothes'], 'played on: still Mandy, her clothes changed', (n, C.read(then)[0]))
    back, log = C.apply(then, [{'inv': 0, 'look': 'own', 'own': copies[0]}])
    li2, _, e2, r2 = entry(back, 0)
    _, _, e0, r0 = entry(b, 0)
    check(C.read(back)[0]['now'] == 'own' and all(r2[k] == r0[k] for k in C.FIVE), 'played on, then back: the five records are the copy’s, kit for kit', n)
    own = [x for x in r0[PA.BASE] if CL.group_of('lucia', x[0])]
    check([x for x in r2[spare] if CL.group_of('lucia', x[0])] == own or {x for x in r2[spare] if CL.group_of('lucia', x[0])} == set(own),
          'played on, then back: a record the game filled meanwhile has her own face, hair and body', n)
    check(je.get(appearance(back), PA._PATH + [li2, PA.K_TIMERS]) == times, 'played on, then back: the game’s newer times stay', n)
    check(all(e2[f] == e0[f] for f in (PA.K_ACTIVE, PA.K_PREF)), 'played on, then back: the pointers are hers again', n)
    # the outfit a pointer of the copy names was emptied meanwhile
    old = int(e0[PA.K_ACTIVE]['$data'], 16)
    if old not in C.FIVE:
        t = put(t, [PA.K_RECS, at[old], PA.K_KITS], b'[]')
        back = C.apply(rebuilt(on, t), [{'inv': 0, 'look': 'own', 'own': copies[0]}])[0]
        check(int(entry(back, 0)[2][PA.K_ACTIVE]['$data'], 16) == PA.MAIN, 'back never points at an empty outfit', n)


def part2(b):
    """The refusals."""
    look = lambda **kw: [dict({'inv': 0, 'look': 'vicki'}, **kw)]                    # noqa: E731
    check(raised(C.apply, b, look(look='nobody')) == raised(C.apply, b, look(look='billy')) == raised(C.apply, b, look(inv=1)) == 'unknown'
          == raised(C.apply, b, look(inv=2)) == raised(C.apply, b, look(inv=True)) == raised(C.apply, b, look(look=['vicki']))
          == raised(C.apply, b, look(clothes=1)) == raised(C.apply, b, ['vicki']), 'an unknown look, the other character’s, a made-up choice: refused')
    check(raised(C.apply, b, look() + look(look='mandy')) == 'unknown', 'two looks for one character in one go: refused')
    check(C.apply(b, []) == (b, []) and C.apply(b, look(look='own')) == (b, []), 'no choice, or back while the own look is on: nothing')
    t = appearance(b)
    li, _, ent, recs = entry(b, 0)
    at = {int(r['$key'], 16): i for i, r in enumerate(ent[PA.K_RECS])}
    put = lambda path, tok: je.put(t, PA._PATH + [li] + path, tok)                   # noqa: E731
    kits = je.get(t, PA._PATH + [li, PA.K_RECS, at[PA.BASE], PA.K_KITS])
    cases = {
        'the third look record is missing': t.replace(b'"$key":"0xa714bf1a"', b'"$key":"0xa714bf1b"'),
        'a look record has a label': put([PA.K_RECS, at[PA.BASE], PA.K_LABEL], b'{"$data":"0x12345678"}'),
        'a kit in another text form': put([PA.K_RECS, at[PA.BASE], PA.K_KITS], kits.replace(b'},{', b'}, {', 1)),
        'a kit with one more name': put([PA.K_RECS, at[PA.BASE], PA.K_KITS], kits.replace(b'{"$0x65121749"', b'{"x":0,"$0x65121749"', 1)),
        'a base look without a face': put([PA.K_RECS, at[PA.BASE], PA.K_KITS], b'[]'),
        'a short cache': put([PA.K_HEAD], b'[]'),
    }
    for name, txt in cases.items():
        bad = rebuilt(b, txt)
        r = C.read(bad)
        mine = r if 'missing' in name else r[:1]                                    # that one is gone from both entries
        check(txt != t and all((x['now'], x['problem']) == (None, 'layout') for x in mine) and ('missing' in name or r[1]['problem'] is None),
              'laid out another way (%s): that character can take no look, the other one can' % name, r)
        check(all(raised(C.apply, bad, [{'inv': x['inv'], 'look': x['id']}]) == 'layout' for x in C.looks() if x['inv'] == 0)
              and raised(C.apply, bad, look(look='own', own=C.own(b, 0))) == 'layout' and C.own(bad, 0) is None, 'laid out another way (%s): every look and the way back are refused' % name)
    gone = rebuilt(b, t.replace(b'"$key":"0xd058819f"', b'"$key":"0xd058819e"'))
    check([x['problem'] for x in C.read(gone)] == ['layout', None], 'no entry for Lucia: no look for her, Jason’s stay')
    check(C.read(b'not a save') == [] and C.own(b'not a save', 0) is None, 'not a save: nothing is offered')
    # a copy that is not whole is never used, and never written
    c = C.own(b, 0)
    on = C.apply(b, look())[0]
    start = C.apply(on, look(look='own'))[0]

    def signed(**kw):
        x = json.loads(json.dumps(dict(c, **kw)))
        x['sum'] = C._sum(x)
        return x
    foreign = dict(c['records'], **{'%08x' % PA.BASE: CL._text([tuple(x) for x in C._preset(0, 'andy')['face']]).decode()})
    hands = next(k for k, _ in CW.LOOKS['vicki']['body'] if role('lucia', k) == 'hands')
    piece = dict(c['records'], **{'%08x' % PA.MAIN: CL._text([*recs[PA.MAIN], (hands, CL.BASE)]).decode()})
    bad = {'a changed byte': dict(c, active='00000000'), 'no checksum': {k: v for k, v in c.items() if k != 'sum'}, 'not a copy': 'own', 'a list': [c],
           'a record missing': signed(records={k: v for k, v in c['records'].items() if k != '%08x' % PA.MAIN}),
           'text after a list': signed(cache=c['cache'] + ',1'), 'kits that are no kits': signed(records=dict(c['records'], **{'%08x' % PA.MAIN: '[1]'})),
           'an empty base look': signed(records=dict(c['records'], **{'%08x' % PA.BASE: '[]'})), 'another one’s face in it': signed(records=foreign),
           'a pointer that is no record': signed(active='"}'), 'one more field': signed(extra=1), 'a short cache': signed(cache='[]'),
           'no game': signed(game=''), 'a piece of a look in it': signed(records=piece)}
    check(C.copy_ok(signed(), 0) and all(not C.copy_ok(x, 0) for x in bad.values()), 'copy_ok: a copy that is not whole is refused', [k for k, x in bad.items() if C.copy_ok(x, 0)])
    check(all(C.apply(on, look(look='own', own=x)) == (start, [dict(C.apply(on, look(look='own'))[1][0])]) for x in (bad['a changed byte'], bad['text after a list'])),
          'a damaged copy: back gives the start look, as without one')
    # a save that does not say which game it is of: its own look could not be told from another game's
    real_root, money._character_root = money._character_root, lambda inv, nth: None
    try:
        got = [(x['now'], x['problem'], x['game'], x['own']) for x in C.read(b)], C.own(b, 0), raised(C.apply, b, look()), raised(C.apply, on, look(look='own', own=c))
    finally:
        money._character_root = real_root
    check(got == ([(None, 'layout', None, None)] * 2, None, 'layout', 'layout'), 'a save without its game’s number: no look is offered, none is written', got)
    # Mandy's clothes off: an outfit that is on for a while only never gets into her own one
    while_only, own_at = 0x1116fccb, int(ent[PA.K_PREF]['$data'], 16)
    check(recs[while_only] and own_at not in (PA.MAIN, while_only) and recs[own_at] and recs[own_at] != recs[while_only], 'control: this save has another outfit of her own on', '%08x' % own_at)
    passing = rebuilt(b, put([PA.K_ACTIVE], b'{"$data":"0x%08x"}' % while_only))
    for who in ('vicki', 'mandy'):
        own_clothes_kept(passing, C.apply(passing, look(look=who, clothes=False))[0], 0, who + ', in an outfit for a while', 'save01')
        check(entry(C.apply(passing, look(look=who, clothes=False))[0], 0)[3] == entry(C.apply(b, look(look=who, clothes=False))[0], 0)[3],
              '%s without clothes, in an outfit for a while: the same kits as in her own outfit' % who)
    # a tattoo that Mandy's block has too, on a Lucia who had it herself: only Mandy's way back takes it out
    hers = rebuilt(b, put([PA.K_RECS, at[PA.BASE], PA.K_KITS], CL._text([*recs[PA.BASE], ('4f23a9d1', CL.BASE)])))
    for who, stays in (('vicki', True), ('andrea', True), ('mandy', False)):
        back = C.apply(C.apply(hers, look(look=who))[0], look(look='own'))[0]
        check(('4f23a9d1' in [k for k, _ in entry(back, 0)[3][PA.BASE]]) is stays, 'a tattoo of her own after %s and back without a copy: %s' % (who, 'it stays' if stays else 'Mandy’s block has no place for it'))
    # the self-check, made to fail on purpose
    real_on, real_file = C._put_on, C._file
    others = next(i for i, s in enumerate(sections(b)[1]) if i != sections(b)[0].index(PA.SEC) and b'true' in s)

    def other_entry(b_, t_, inv, *a):                  # the writer also touches Jason's entry
        out = real_on(b_, t_, inv, *a)
        j = entry(b, 1)[0]
        return je.put(out, PA._PATH + [j, PA.K_PREF], b'{"$data":"0x00000001"}')

    def other_field(b_, t_, inv, *a):                  # ... or a field of her entry that is not a look's
        out = real_on(b_, t_, inv, *a)
        k = next(k for k in ent if k not in MAY and k != '$key')
        return je.put(out, PA._PATH + [li, k], b'0')

    def wrong_look(b_, t_, inv, look_, clothes):       # ... or writes another look
        return real_on(b_, t_, inv, 'andy', clothes)

    def other_section(b_, t_):                         # ... or the file gets another section changed
        ents, secs, gaps, head, tail = money._load(real_file(b_, t_))
        secs[others] = secs[others].replace(b'true', b'false', 1)
        return money._rebuild(head, [list(e) for e in ents], secs, gaps, tail)
    for name, attr, fake in (('the other character', '_put_on', other_entry), ('another field', '_put_on', other_field), ('another look', '_put_on', wrong_look),
                             ('another section', '_file', other_section)):
        setattr(C, attr, fake)
        try:
            code = raised(C.apply, b, look())
        finally:
            C._put_on, C._file = real_on, real_file
        check(code == 'verify_failed', 'the self-check made to fail (%s changed too): refused' % name, code)
    check(C.apply(b, look())[0] == on, 'after that the real writer works again')


def other_saves(saves):
    """Part 2, the copies of other saves: another slot of the same game, another game, and an own look that is on while another
    one is kept."""
    b1, b5, b6 = (saves[i].read_bytes() for i in (0, 4, 5))
    check([C.game(b5, i) for i in (0, 1)] == [C.game(b6, i) for i in (0, 1)] and len({C.game(x, i) for x in (b1, b5) for i in (0, 1)}) == 4,
          'save05 and save06 are two saves of one game, save01 is of another one')
    theirs_wears = {k for k, _ in entry(b6, 0)[3][PA.MAIN]}
    check({'33c695c7', '84054c40'} <= theirs_wears and {0x33c695c7, 0x84054c40} <= money.STORY_GARMENTS, 'control: in save06 she wears two pieces that only the story gives')
    for inv, look, then in ((0, 'vicki', 'andrea'), (0, 'mandy', 'vicki'), (0, 'andrea', 'vicki'), (1, 'billy', 'bush')):
        who, theirs, src = C.WHO[inv], C.own(b6, inv), entry(b6, inv)[3]
        grouped, rest = ([lambda kits, g=g: [x for x in kits if bool(CL.group_of(who, x[0])) is g] for g in (True, False)])
        for clothes in (True, False):
            name = '%s%s, back with the copy of another slot' % (look, '' if clothes else ' without clothes')
            on = C.apply(b5, [{'inv': inv, 'look': look, 'clothes': clothes}])[0]
            start = C.apply(on, [{'inv': inv, 'look': 'own'}])[0]
            part, log = C.apply(on, [{'inv': inv, 'look': 'own', 'own': theirs, 'here': False}])
            (_, _, e0, r0), (_, _, e1, r1) = entry(start, inv), entry(part, inv)
            faces = with_face(inv, r1)
            check([(x['back'], x['clothes']) for x in log] == [('part', False)] and C.read(part)[inv]['now'] == 'own', '%s: it says that it is a part' % name, log)
            check(faces == with_face(inv, r0) and all(sorted(grouped(r1[f])) == sorted(grouped(src[PA.BASE])) for f in faces) and part != start, '%s: her face, hair and body are the ones of that save' % name)
            check(all(rest(r1[k]) == rest(r0[k]) for k in r0) and r1[PA.MAIN] == r0[PA.MAIN] and all(e0[k] == e1[k] for k in e0 if k != PA.K_RECS),
                  '%s: the clothes and all the rest are as without a copy' % name, {'%08x' % k for k in r0 if rest(r1[k]) != rest(r0[k])})
            check(clothes or rest(r1[PA.MAIN]) == rest(entry(b5, inv)[3][PA.MAIN]), '%s: what this save wore is still on' % name)
            check(not {k for k, _ in r1[PA.MAIN]} & {k for k, _ in rest(src[PA.MAIN])}, '%s: not one piece of that save’s clothes' % name)
            check(C.apply(on, [{'inv': inv, 'look': look, 'clothes': False, 'own': theirs, 'here': False}]) == (on, []), '%s: the look’s clothes off needs this save’s own copy' % look)
            got = C.apply(on, [{'inv': inv, 'look': then, 'own': theirs, 'here': False}])[0]
            check(C.read(got)[inv]['now'] == then and C.apply(got, [{'inv': inv, 'look': then, 'own': theirs, 'here': False}]) == (got, []), '%s, then %s with the copy of another slot: it reads as %s, and is settled' % (look, then, then))
            whole = entry(C.apply(on, [{'inv': inv, 'look': 'own', 'own': theirs}])[0], inv)[3]
            check(all(whole[f] == src[f] for f in C.FIVE), 'control: the very same copy as this slot’s own brings the clothes too')
            check(all(C.apply(on, [{'inv': inv, 'look': 'own', 'own': C.own(b1, inv), 'here': h}])[0] == start for h in (True, False)), '%s: a copy of another game is not used' % look)
        # her own look is on, and this slot has another own look kept
        back, log = C.apply(b5, [{'inv': inv, 'look': 'own', 'own': theirs}])
        r = entry(back, inv)[3]
        check([(x['was'], x['back'], x['clothes']) for x in log] == [('own', 'copy', True)] and all(r[f] == src[f] for f in C.FIVE) and C.read(back)[inv]['own'] == C.mark(theirs),
              'back while %s has an own look on: the kept one takes its place' % C.NAME[inv], log)
        check(C.apply(back, [{'inv': inv, 'look': 'own', 'own': theirs}]) == (back, []) and C.apply(b5, [{'inv': inv, 'look': 'own', 'own': C.own(b5, inv)}]) == (b5, [])
              and C.apply(b5, [{'inv': inv, 'look': 'own', 'own': theirs, 'here': False}]) == (b5, []), '... and nothing to do when it is on already, or is another slot’s')
    check(raised(C.apply, b1, [{'inv': 0, 'look': 'own', 'here': 1}]) == 'unknown', 'a made-up "here": refused')


# ---- part 3: the editor ----
ROWS = {'characters': True}                                  # the policy that has the rows (app.money_policy, the owner's build)
OUTFITS = dict(ROWS, playas=True, presets=True, outfitwear=True, garments=True, preset_kinds=None, body_sets=True)
KINDS = ('presets', 'outfitwear', 'named')                   # the rows of a character's outfits


def pick(inv, look, now='own', **kw):
    """A choice as the page sends it."""
    return dict({'src': 'characters', 'inv': inv, 'idx': 0, 'value': 0, 'newValue': 1, 'now': now, 'look': look, 'clothes': True}, **kw)


def rows_of(b, kind, policy=ROWS):
    return [x for x in money.scan(b, policy)['items'] if x['kind'] == kind]


def edited(b, changes, policy=OUTFITS):
    """(new save, log), or (None, the code of the refusal)."""
    try:
        return money.patch(b, changes, policy)
    except money.SaveError as e:
        return None, str(e)


def editor_save(path):
    """Part 3 on one save, in its own process -> (PASS, FAIL, {what was seen: how often})."""
    PASS.clear()
    FAIL.clear()
    b, n, seen = Path(path).read_bytes(), Path(path).stem, dict.fromkeys(NEED, 0)
    plain = money.scan(b)['items']
    with_rows = money.scan(b, ROWS)['items']
    rows = [x for x in with_rows if x['kind'] == 'characters']
    check([x for x in with_rows if x['kind'] != 'characters'] == plain and not any(x['kind'] == 'characters' for x in plain + money.scan(b, {'playas': True, 'characters': 1})['items']),
          'scan: the two rows only with the policy on, and no other row differs', n)
    copies = [C.own(b, i) for i in (0, 1)]
    check(rows == [{'src': 'characters', 'inv': i, 'idx': 0, 'kind': 'characters', 'name': 'Look of ' + C.NAME[i], 'value': 0, 'max': 1, 'now': 'own', 'clothes': False, 'problem': None,
                    'game': C.game(b, i), 'own': C.mark(copies[i])}
                   for i in (0, 1)], 'scan: one row for Lucia and one for Jason', (n, rows))
    both = [pick(0, 'vicki'), pick(1, 'billy', clothes=False)]
    on, log = edited(b, both, ROWS)
    want = C.apply(b, [{'inv': 0, 'look': 'vicki'}, {'inv': 1, 'look': 'billy', 'clothes': False}])
    check((on, log) == want, 'patch: both choices write what apply() writes', (n, log))
    after = money.scan(on, ROWS)['items']
    check([(x['now'], x['clothes'], x['value']) for x in after if x['kind'] == 'characters'] == [('vicki', True, 0), ('billy', False, 0)], 'scan after: the rows name the looks', n)
    diff = [(x['kind'], x['inv']) for x, y in zip(with_rows, after) if x != y and x['kind'] != 'characters']
    check(len(after) == len(with_rows) and all(k in KINDS for k, _ in diff), 'scan after: no other row changes but the outfit rows', (n, diff))
    back, log = edited(on, [pick(i, 'own', now, own=copies[i]) for i, now in ((0, 'vicki'), (1, 'billy'))], ROWS)
    check(back == rebuilt(b, appearance(b)) and [x['back'] for x in log] == ['copy', 'copy'], 'patch: both own looks back, the whole save again', (n, log))
    armour = next(x for x in plain if x['kind'] == 'armour' and x['inv'] == 1 and x['value'] < x['max'])      # another field of the very same entry
    more = {'src': 'armour', 'inv': 1, 'idx': armour['idx'], 'value': armour['value'], 'newValue': armour['max']}
    mixed = edited(b, [more, pick(1, 'billy')], ROWS)[0]
    check(mixed and mixed == edited(b, [pick(1, 'billy'), more], ROWS)[0] == C.apply(edited(b, [more], ROWS)[0], [{'inv': 1, 'look': 'billy'}])[0]
          and rows_of(mixed, 'armour')[1]['value'] == armour['max'], 'patch: a look and body armour for Jason in one edit, in either order: both are written', n)
    if n == 'save01':
        stale = {'no policy': (pick(0, 'vicki'), None), 'another look is on by now': (pick(0, 'vicki', 'mandy'), ROWS), 'the row says nothing about the look': (pick(0, 'vicki', None), ROWS),
                 'a value the row never has': (pick(0, 'vicki', value=1), ROWS), 'no look named': (pick(0, None), ROWS), 'a list': (pick(0, ['vicki']), ROWS), 'a third character': (pick(2, 'vicki'), ROWS)}
        got = {k: edited(b, [ch], pol)[1] for k, (ch, pol) in stale.items()}
        check(set(got.values()) == {'stale_item'}, 'patch: a choice that does not fit the save is stale', got)
        got = [edited(b, [ch], ROWS)[1] for ch in (pick(0, 'nobody'), pick(0, 'billy'), pick(0, 'vicki', clothes=1))] + [edited(b, [pick(0, 'vicki'), pick(0, 'mandy')], ROWS)[1]]
        check(got == ['playas_unknown'] * 4, 'patch: an unknown look, Jason’s on Lucia, a made-up switch, two looks for one character: refused', got)
        check(edited(b, [pick(0, 'vicki', newValue=0)], ROWS) == (b, []), 'patch: 0 -> 0 writes nothing')
        mandy = {'src': 'playas', 'inv': 0, 'idx': 0, 'value': 0, 'newValue': 1}         # the older row (engine/play_as.py) is still in money.py
        got = [edited(b, x)[1] for x in ([mandy, pick(0, 'vicki')], [pick(0, 'vicki'), mandy])]
        check(got == ['playas_unknown'] * 2, 'patch: the older "Play as" row and a look for Lucia in one edit: refused, in either order', got)
        check(edited(b, [mandy, pick(1, 'billy')])[0] == edited(b, [pick(0, 'mandy'), pick(1, 'billy')])[0], 'patch: ... and with a look for Jason: both are written')
        bad = rebuilt(b, appearance(b).replace(b'"$key":"0xa714bf1a"', b'"$key":"0xa714bf1b"'))
        check([x['problem'] for x in rows_of(bad, 'characters')] == ['layout'] * 2 and edited(bad, [pick(0, 'vicki', None)], ROWS)[1] == 'playas_layout', 'a save laid out another way: the rows say so, a look is refused')
        real = sys.modules.pop('characters')
        sys.modules['characters'] = None
        try:
            gone = rows_of(b, 'characters'), edited(b, [pick(0, 'vicki')], ROWS)[1]
        finally:
            sys.modules['characters'] = real
        check(gone == ([], 'stale_item'), 'a build without the module: no rows, no error', gone)
    for inv, look in ((0, 'vicki'), (1, 'billy')):
        outfit_rules(b, inv, look, n, seen)
    return list(PASS), list(FAIL), seen


NEED = tuple('%s %s' % (what, who) for who in C.WHO for what in ('saved outfit', 'worn now', 'main again', 'other character'))


def outfit_rules(b, inv, look, n, seen):
    """Saved outfits and "wear it now" write the records a look fills: never on a character with a look, never in one edit."""
    who, name = C.WHO[inv], C.NAME[inv]
    on = C.apply(b, [{'inv': inv, 'look': look}])[0]
    row, row_on = ([x for x in rows_of(s, 'presets', OUTFITS) if x['inv'] == inv] for s in (b, on))
    if not row or not row_on or row[0]['max'] <= row[0]['value']:
        return
    v, v_on = row[0]['value'], row_on[0]['value']
    put = lambda i, at, **kw: dict({'src': 'preset', 'inv': inv, 'idx': 0, 'value': at, 'newValue': at + 1, 'pick': [i]}, **kw)      # noqa: E731
    i = next((i for i in range(56) if edited(b, [put(i, v)])[0]), None)
    if i is None:
        return

    def rule(what, chg, chg_on):
        fine, code = edited(b, [chg])
        check(fine and fine != b, 'control: %s for %s goes through without a look' % (what, name), (n, code))
        got = [edited(b, x)[1] for x in ([chg, pick(inv, look)], [pick(inv, look), chg], [chg, pick(inv, 'own', own=C.own(b, inv))])]
        check(got == ['playas_with_outfits'] * 3, '%s for %s in one edit with a look, or with the own look back: refused, in either order' % (what, name), (n, got))
        check(edited(on, [chg_on])[1] == 'playas_look_on', '%s for %s while a look is on: refused' % (what, name), (n, edited(on, [chg_on])[1]))
        seen['%s %s' % (what, who)] += 1
        return fine
    rule('saved outfit', put(i, v), put(i, v_on))
    if edited(b, [put(i, v, wear=i)])[0]:
        worn = rule('worn now', put(i, v, wear=i), put(i, v_on, wear=i))
        if [x['value'] for x in rows_of(worn, 'outfitwear', OUTFITS) if x['inv'] == inv] == [1]:
            main = {'src': 'outfitwear', 'inv': inv, 'idx': 0, 'value': 1, 'newValue': 0}
            fine = edited(worn, [main])[0]
            got = [edited(worn, x)[1] for x in ([main, pick(inv, look)], [pick(inv, look), main])]
            check(fine and got == ['playas_with_outfits'] * 2, '“wear the main outfit again” for %s in one edit with a look: refused, in either order' % name, (n, got))
            seen['main again ' + who] += 1
            # the look takes the outfit worn off the pointers, and "back" puts them on it again
            dressed = C.apply(worn, [{'inv': inv, 'look': look}])[0]
            check(C.apply(dressed, [{'inv': inv, 'look': 'own', 'own': C.own(worn, inv)}])[0] == worn, 'a saved outfit worn now, then a look for %s, then back: it is worn again, the whole save back' % name, n)
    chg = put(i, v)
    other = dict(look='billy' if inv == 0 else 'vicki', inv=1 - inv)
    got = edited(b, [chg, pick(other['inv'], other['look'])])[0]
    check(got and got == C.apply(edited(b, [chg])[0], [other])[0], 'a saved outfit for %s goes with a look for the other character' % name, n)
    seen['other character ' + who] += 1


def part3_app(path):
    """The editor's own path, with a data folder of its own; nothing is sent and no other program is asked."""
    import shutil
    import tempfile
    import app
    import own_looks as OL
    b = Path(path).read_bytes()
    tmp = Path(tempfile.mkdtemp(prefix='characters-'))
    keep = (app.DATA, app.OWNER_BUILD, app._import_slot, app.tested_doc, dict(app.STATE), app.same_subnet)
    app.DATA, made, kept_first = tmp / 'data', [], []
    app.DATA.mkdir()
    app.same_subnet = lambda host: True                       # public_state() looks up no route to the PS5 port
    folder = app.DATA / 'own_looks'
    app._import_slot = lambda s, data, changes, *a, **k: (made.append((data, changes)), kept_first.append(sorted(x.name for x in folder.glob('*')) if folder.is_dir() else []))
    app.tested_doc = lambda: {}                               # nothing released, as tested.json is today

    def slot_of(data, file='sdimg_SAVEDATASARC0001', account='1234567890', mp=None):
        d = tmp / ('%s-%d' % (file, len(list(tmp.iterdir()))))
        d.mkdir()
        (d / 'SARC').write_bytes(data)
        mp = mp or app.money_policy(app.policy_now())
        return {'file': file, 'inner': 'SARC', 'dir': str(d), 'items': app.scan_save(data, mp)['items'], 'locked': False, 'modified': False, 'changes': [],
                'policySig': app.policy_sig(mp), 'account': account, 'subtitle': '', 'revision': '', 'ledger': None, 'garageFree': 0}

    def job(slot, *changes):
        """(the Fail code of Prepare or 'none', the save it made or None)."""
        del made[:], kept_first[:]
        lib = slot['file'] == app.LIBEDIT_FILE
        app.STATE.update(console={'host': '127.0.0.1', 'name': 'PS5', 'hostId': 'TESTHOST', 'firmware': '0'}, session=str(tmp), user={'id': 'ABCD1234', 'name': 'user'},
                         slots=[] if lib else [slot], libedit=slot if lib else None)
        try:
            app.job_patch(slot['file'], list(changes))
        except app.Fail as e:
            return e.code, (made or [(None,)])[0][0]
        return 'none', made[0][0] if len(made) == 1 else None
    vicki, start = C.apply(b, [{'inv': 0, 'look': 'vicki'}])[0], None
    whole = rebuilt(b, appearance(b))
    one, acct, her = 'sdimg_SAVEDATASARC0001', '1234567890', C.own(b, 0)

    def kept_for(slot):
        """What the page is told about Lucia's kept copy for this slot (state.characters.kept)."""
        app.STATE.update(slots=[slot])
        return app.public_state()['characters']['kept'][slot['file']][0]
    try:
        # a users' build: since 1.0.5 (2026-12-12, the owner: "Yes, open it") the Characters category is there as in the
        # owner's build (a trial, on wherever trials are open), while the "Play as Mandy" card stays the owner's
        app.OWNER_BUILD = False
        us = slot_of(b)
        mp = app.money_policy(app.policy_now())
        check(mp['characters'] is True and mp['playas'] is False and [x['now'] for x in us['items'] if x['kind'] == 'characters'] == ['own', 'own'],
              'a users’ build: the policy is on (Play as Mandy stays off), two rows', (mp['characters'], mp['playas']))
        app.STATE.update(slots=[us])
        ul = app.public_state()['characters']
        check(ul is not None and [x['id'] for x in ul['looks']] == [x['id'] for x in C.looks()] and ul['kept'] == {us['file']: [None, None]},
              'a users’ build: the page gets the 33 looks, nothing kept yet', ul and ul['kept'])
        got = job(us, pick(0, 'vicki'))
        check(got == ('none', vicki) and made[0][1] == [{'kind': 'characters', 'from': 0, 'to': 1}] and kept_first == [['1234567890-lucia.json']],
              'a users’ build: Prepare writes the look, with the own one kept first', (got[0], made and made[0][1], kept_first))
        shutil.rmtree(folder)                                     # the owner's part below starts with nothing kept
        app.OWNER_BUILD = True
        # the owner's library editor (its copies can go to any PS5 user): as if it were not there
        app.tested_doc = lambda: {'trials_for_users': True}
        lmp = app.money_policy(app.policy_now(test=False))
        lib = dict(slot_of(b, app.LIBEDIT_FILE, None, lmp), library={'mode': 'new', 'user': 'u', 'subtitle': 's', 'file': 'SARC', 'progress': None, 'name': '', 'saved': None, 'savedName': None})
        check(lmp['characters'] is False and not [x for x in lib['items'] if x['kind'] == 'characters'] and job(lib, pick(0, 'vicki')) == ('trial_not_allowed', None),
              'the library editor: no rows, and the change is refused by name, also the day trials are open for users')
        app.tested_doc = lambda: {}
        # the owner's build: a look, with the own one kept first
        own = slot_of(b)
        check(app.money_policy(app.policy_now())['characters'] is True and [x['now'] for x in own['items'] if x['kind'] == 'characters'] == ['own', 'own'], 'the owner’s build: the policy is on, two rows')
        check(app._trial_picks([pick(0, 'vicki')]) == ['play as look'], 'the change counts as a trial')
        check(job(own, pick(0, 'nobody')) == ('save_playas_unknown', None) and not folder.exists(), 'a refused Prepare keeps nothing')
        got = job(own, pick(0, 'vicki'))
        f = folder / '1234567890-lucia.json'
        check(got == ('none', vicki) and made[0][1] == [{'kind': 'characters', 'from': 0, 'to': 1}], 'Prepare writes what apply() writes and names the change', (got[0], made and made[0][1]))
        check(kept_first == [['1234567890-lucia.json']], 'the own look is in its file before the new save is made, and nothing else is there', kept_first)
        d = json.loads(f.read_text('utf-8'))
        check(d['v'] == 2 and [(x['slot'], x['look']) for x in d['copies']] == [(one, her)], 'the file holds exactly the own look of that slot')
        app.STATE.update(slots=[own])
        items = json.dumps(own['items'])
        st = app.public_state()
        kept, said = st['characters']['kept'], json.dumps(st)
        check(kept == {one: [{'at': d['copies'][0]['at'], 'slot': one, 'here': True, 'same': True}, None]}, 'the page is told when, for which slot, and that this save has it now', kept)
        check(not [x for x in (her['sum'], her['game'], C.mark(her)) if x in said] and [set(x) for x in st['slots'][0]['items'] if x['kind'] == 'characters']
              == [{'src', 'inv', 'idx', 'kind', 'name', 'value', 'max', 'now', 'clothes', 'problem'}] * 2, '... not the copy, and not which game it is of')
        check('kept' not in json.dumps(st['slots']) and json.dumps(own['items']) == items, 'the rows of the save stay as they were (the page drops its picks when they change)')
        check([x['id'] for x in st['characters']['looks']] == [x['id'] for x in C.looks()] and st['characters']['looks'][0]['pic'] == 'playas-mandy.webp'
              and all(x['pic'] is None or (app.UI / x['pic']).is_file() for x in st['characters']['looks']), 'the page gets the 33 looks, each with its picture only when the file is there')
        # the save with the look is on the PS5 by now and was downloaded again
        on = slot_of(vicki)
        kept = kept_for(on)
        check((kept['slot'], kept['here'], kept['same']) == (one, True, False), 'the page is told that the kept copy is not the look this save has now', kept)
        check(job(on, pick(0, 'own', 'vicki')) == ('none', whole), 'back, from the kept copy: the whole save again, byte for byte')
        b5, b6 = (Path(learn()[i]).read_bytes() for i in (4, 5))       # two saves of one game, and not b's
        fake = C.own(b5, 0)
        check(fake and fake != her and job(on, pick(0, 'own', 'vicki', own=fake, here=False)) == ('none', whole) == job(on, pick(0, 'own', 'vicki', own=dict(fake, game=her['game']), here=False)),
              'a copy sent with the change is thrown away, and whose it is: the kept one is used')
        first = f.read_bytes()
        check(job(on, pick(0, 'mandy', 'vicki')) == ('none', C.apply(b, [{'inv': 0, 'look': 'mandy'}])[0]) and f.read_bytes() == first, 'from one look to another: as from the own look, and the file stays as it is')
        # only the head went back to her own (an older editor, another tool): this look is not kept in place of the good copy
        half = slot_of(own_head(b, vicki, 0))
        kept = kept_for(half)
        check([x['now'] for x in half['items'] if x['kind'] == 'characters'] == ['mixed', 'own'] and (kept['here'], kept['same']) == (True, False), 'a half-gone look: the save says so, and the kept copy is offered', kept)
        check(job(half, pick(0, 'andrea', 'mixed')) == ('none', C.apply(b, [{'inv': 0, 'look': 'andrea'}])[0]) and f.read_bytes() == first, 'the next look on a half-gone one: as from the own look, and the good copy stays the only one')
        check(job(half, pick(0, 'own', 'mixed')) == ('none', whole), 'back from a half-gone look: the whole save again, byte for byte')
        # Save Swap: a friend's save comes into the slot, and gets a look too
        b4 = Path(learn()[3]).read_bytes()
        theirs, friend = C.own(b4, 0), tmp / 'friend'
        friend.write_bytes(b4)
        app._use_base(on, friend, {'user': 'friend', 'subtitle': 'theirs'})
        check(theirs['game'] != her['game'] and kept_for(on) is None, 'a friend’s save in the slot: no copy of the user’s own Lucia is offered for it')
        got = job(on, pick(0, 'andrea'))
        check(got == ('none', C.apply(b4, [{'inv': 0, 'look': 'andrea'}])[0]) and [c['kind'] for c in made[0][1]] == ['swap', 'characters'], 'the friend’s save gets a look: from the friend’s save')
        check([(x['slot'], x['look']) for x in OL.copies(folder, acct, 0)] == [(one, her), (one, theirs)], 'both Lucias are kept for the slot, the user’s own one as it was')
        app._use_base(on, None)
        kept = kept_for(on)
        check((kept['at'], kept['here'], kept['same']) == (d['copies'][0]['at'], True, False) and job(on, pick(0, 'own', 'vicki')) == ('none', whole), 'the user’s own save again, then back: her own Lucia, the whole save byte for byte', kept)
        back = slot_of(got[1])
        check(kept_for(back)['here'] and job(back, pick(0, 'own', 'andrea')) == ('none', rebuilt(b4, appearance(b4))), 'and the friend’s save gets the friend’s Lucia back')
        third = C.apply(Path(learn()[6]).read_bytes(), [{'inv': 0, 'look': 'vicki'}])[0]
        check(kept_for(slot_of(third)) is None and job(slot_of(third), pick(0, 'own', 'vicki')) == ('none', C.apply(third, [{'inv': 0, 'look': 'own'}])[0]),
              'a third game that came with a look: neither of the two Lucias, but the one the game starts with')
        # another slot of the same account: the face, hair and body of the newest copy of the same game; its own one as soon as it has one
        two = 'sdimg_SAVEDATASARC0002'
        kept, part = kept_for(slot_of(vicki, two)), C.apply(vicki, [{'inv': 0, 'look': 'own', 'own': her, 'here': False}])[0]
        check((kept['slot'], kept['here'], kept['same']) == (one, False, False) and part not in (whole, start) and job(slot_of(vicki, two), pick(0, 'own', 'vicki')) == ('none', part),
              'another slot of the account gets the face, hair and body of the newest copy of its game, and the page says whose it is', kept)
        check(job(slot_of(b5, two), pick(0, 'andrea'))[0] == 'none' and OL.find(folder, acct, two, 0, C.game(b5, 0))['look'] == C.own(b5, 0) and OL.find(folder, acct, one, 0, her['game'])['look'] == her
              and OL.find(folder, acct, two, 0, her['game'])['look'] == her, 'each save keeps its own look')
        # the slot has another own look by now (a save from before, another haircut): the kept one is offered, and comes back exactly
        older = slot_of(b6, two)
        kept = kept_for(older)
        check((kept['here'], kept['same']) == (True, False), 'an own look is on, and it is not the kept one: the page is told', kept)
        check(job(older, pick(0, 'own')) == ('none', C.apply(b6, [{'inv': 0, 'look': 'own', 'own': C.own(b5, 0)}])[0]) and all(entry(made[0][0], 0)[3][k] == entry(b5, 0)[3][k] for k in C.FIVE), 'back then: the kept look, its clothes too')
        check(job(older, pick(0, 'vicki'))[0] == 'none' and [x['look'] for x in OL.copies(folder, acct, 0) if x['slot'] == two] == [C.own(b5, 0), C.own(b6, 0)]
              and OL.find(folder, acct, two, 0, C.game(b5, 0))['look'] == C.own(b6, 0), 'a look on that one: both own looks are kept, the newest is the way back')
        # no copy: another account, a damaged file
        start = C.apply(vicki, [{'inv': 0, 'look': 'own'}])[0]
        check(start not in (whole, part) and job(slot_of(vicki, account='99'), pick(0, 'own', 'vicki')) == ('none', start), 'without a copy: the look the game starts with')
        good = f.read_text('utf-8')
        for what, text in (('cut off', good[:-40]), ('changed', good.replace('3db5f65a', '3db5f65b')), ('a list', '[]'), ('empty', ''), ('the form before', json.dumps({'v': 1, 'copies': {one: {'at': 1, 'look': her}}}))):
            f.write_text(text, 'utf-8')
            check(OL.copies(folder, acct, 0) == [] and job(on, pick(0, 'own', 'vicki')) == ('none', start), 'a damaged file (%s) is not used' % what)
        check(job(own, pick(0, 'vicki')) == ('none', vicki) and [x['look'] for x in OL.copies(folder, acct, 0)] == [her], 'a damaged file is written anew with the next look')
        # no way back kept, no look
        at = OL.copies(folder, acct, 0)[0]['at']
        OL.keep(folder, acct, one, [(0, her)], at + 500)
        check([x['at'] for x in OL.copies(folder, acct, 0)] == [at], 'the same look again: the file stays as it is')
        later = dict(her, times=her['times'].replace(']', ',0]', 1) if her['times'] != '[]' else '[0]')
        later['sum'] = C._sum(later)
        OL.keep(folder, acct, one, [(0, later)], at + 900)
        check([(x['at'], x['look']) for x in OL.copies(folder, acct, 0)] == [(at + 900, later)], 'the same look with the game’s newer times: one copy, the newer one')
        shutil.rmtree(folder)
        folder.write_text('in the way')
        check(job(own, pick(0, 'vicki')) == ('look_not_kept', None), 'the copy cannot be written: no look goes into the save')
        folder.unlink()
        # how many are kept: the older looks of one save go first, then the oldest
        his = [C.own(x, 1) for x in (b5, b6)]
        for k, (slot, look) in enumerate([('a', his[0]), ('b', his[0]), ('b', his[1])] + [('slot%02d' % k, C.own(b, 1)) for k in range(OL.COPIES - 3)]):
            OL.keep(folder, 'a/b:c', slot, [(1, look)], 1000 + k)
        full = [(x['at'], x['slot']) for x in OL.copies(folder, 'a/b:c', 1)]
        OL.keep(folder, 'a/b:c', 'c', [(1, his[0])], 2000)
        more = [(x['at'], x['slot']) for x in OL.copies(folder, 'a/b:c', 1)]
        OL.keep(folder, 'a/b:c', 'd', [(1, his[0])], 2001)
        check(len(full) == OL.COPIES and full[:3] == [(1000, 'a'), (1001, 'b'), (1002, 'b')] and more == [full[0]] + full[2:] + [(2000, 'c')]
              and [(x['at'], x['slot']) for x in OL.copies(folder, 'a/b:c', 1)] == more[1:] + [(2001, 'd')], 'a full file: first the older look of a save that has a newer one goes, then the oldest')
        check([x.name for x in folder.iterdir()] == ['a_b_c-jason.json'], 'one file for an account and character, with a name Windows takes', [x.name for x in folder.iterdir()])
        # Jason, and a saved outfit on a character with a look
        jason = slot_of(b, account='7')
        check(job(jason, pick(1, 'bush', clothes=False)) == ('none', C.apply(b, [{'inv': 1, 'look': 'bush', 'clothes': False}])[0]) and C.copy_ok(OL.find(folder, '7', 'x', 1, C.game(b, 1))['look'], 1), 'Jason the same way')
        worn = slot_of(vicki)
        row = next(x for x in worn['items'] if x['kind'] == 'presets' and x['inv'] == 0)
        code = job(worn, {'src': 'preset', 'inv': 0, 'idx': 0, 'value': row['value'], 'newValue': row['value'] + 1, 'pick': [0]})
        check(code == ('save_playas_look_on', None), 'a saved outfit while a look is on: refused with the code the page knows', code)
    finally:
        app.DATA, app.OWNER_BUILD, app._import_slot, app.tested_doc = keep[:4]
        app.same_subnet = keep[5]
        app.STATE.clear()
        app.STATE.update(keep[4])
        shutil.rmtree(tmp, ignore_errors=True)


def every_save():
    """--all: what read() says about every distinct save on this PC (config.json is never opened)."""
    import collections
    seen, got, why = set(), collections.Counter(), collections.Counter()
    t = time.time()
    for root in (Path.home() / 'GTA6SaveEditor', Path.home() / 'Documents', HERE / 'testdata'):
        for dp, _, fn in os.walk(root):
            if '.secrets' in dp:
                continue
            for f in fn:
                p = Path(dp) / f
                try:
                    if f.lower() == 'config.json' or p.stat().st_size < 100000 or p.open('rb').read(4) != b'JSAV':
                        continue
                    b = p.read_bytes()
                    money._load(b)
                except (OSError, money.SaveError):
                    continue
                h = hashlib.sha1(b).hexdigest()
                if h in seen:
                    continue
                seen.add(h)
                rows = C.read(b)
                sg = CL.read(b)['characters'] if len(seen) % 20 == 1 or any(r['now'] != 'own' for r in rows) else None
                for r in rows:
                    got[(r['who'], r['now'])] += 1
                    if sg and r['now'] not in (None, 'mixed', 'own') and C._OURS.get((r['inv'], sg[r['who']]['now'])) != r['now']:
                        why[(r['who'], r['now'], sg[r['who']]['now'])] += 1
                if not rows:
                    got[('no PlayerAppearance', None)] += 1
    print('every save: %d distinct, %s   (%.0f s)' % (len(seen), dict(got), time.time() - t))
    check(len(seen) > 8 and not why, '--all: Save Garage’s reader names the same look wherever one is on', dict(why))


def main():
    looks = C.looks()
    check(len(looks) == 33 and [sum(x['inv'] == i for x in looks) for i in (0, 1)] == [12, 21] and len({x['id'] for x in looks}) == 33, '33 looks: 12 for Lucia, 21 for Jason')
    check({(C.WHO[i], s) for (i, _), s in C._SG.items()} == {k for k in CL.PRESETS if k[1] != 'own'} and len(CL.PRESETS) == 35, 'every look of Save Garage 1.57.0 is there')
    check({x['id']: x['seen'] for x in looks if x['seen']} == {'mandy': 'ps5', 'vicki': 'saves', 'sexyy_red': 'saves', 'valentina': 'saves'}, 'only Mandy is marked as tested on the PS5, only three as seen in working saves')
    check({x['id'] for x in looks if C._preset(x['inv'], x['id']).get('confirmed')} == set(PROVEN) and set(CW.LOOKS) == set(PROVEN.values()), 'the four looks with a working save behind them are those four')
    check([x['id'] for x in looks if not x['clothes']] == [x['id'] for x in looks if not x['body']] == ['story_face_36', 'story_face_35'], 'the two story faces have no body and no clothes')
    check(all(C.re.fullmatch(r'[a-z0-9_]{2,24}', x['id']) for x in looks), 'ids that suit a file name (the pictures: ui/characters/<id>.webp)')
    sums = {n: hashlib.sha256((HERE / 'sgx' / n).read_bytes().replace(b'\r\n', b'\n')).hexdigest() for n in COPIED}
    check(sums == COPIED, 'the four copied files are the ones that were copied', sums)
    saves = learn()
    check(len(saves) == 8, 'the 8 real saves were found')
    if saves:
        jobs = [(str(p), first) for p in saves for first in (0, 1, 2)]
        with ProcessPoolExecutor(max_workers=min(len(jobs), max(2, (os.cpu_count() or 4) - 4))) as ex:
            done = exact = 0
            for ok, bad, n, same in ex.map(one_save, jobs):
                PASS.extend(ok)
                FAIL.extend(bad)
                done, exact = done + n, exact + same
            print('part 1: %d looks put on and taken back on %d saves   (%.0f s)' % (done, len(saves), time.time() - T0), flush=True)
            seen = dict.fromkeys(NEED, 0)
            for ok, bad, got in ex.map(editor_save, [str(p) for p in saves]):
                PASS.extend(ok)
                FAIL.extend(bad)
                seen = {k: seen[k] + got[k] for k in seen}
        print('part 3: the editor on %d saves; outfit rules seen: %s   (%.0f s)' % (len(saves), ', '.join('%s %d' % x for x in seen.items()), time.time() - T0), flush=True)
        check(done == 66 * len(saves), 'every look, with and without clothes, ran on every save', done)
        check(exact == 7 * 3, 'on 7 of the 8 saves "the whole save back" is the file itself (save08 ends in fewer zero bytes than the game writes)', exact)
        check(all(seen.values()), 'every outfit rule really ran, for Lucia and for Jason', seen)
        part2(saves[0].read_bytes())
        other_saves(saves)
        part3_app(saves[0])
        print('part 2: refusals, part 3: the editor’s own path   (%.0f s)' % (time.time() - T0), flush=True)
    if '--all' in sys.argv:
        every_save()
    print('test_characters: %d/%d passed   (%.0f s)' % (len(PASS), len(PASS) + len(FAIL), time.time() - T0))
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main())
