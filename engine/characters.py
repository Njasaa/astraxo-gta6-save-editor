"""Characters (Trial, 2026-12-11, the owner: "we need a category only for MPC to switch, like Mandy to switch it to Lucia or
whatever, all his characters"; NPC is meant): Lucia or Jason takes the look of another character of the game, or gets the
own look back. 12 looks for Lucia and 21 for Jason, women on Lucia, men on Jason. Only in the owner's build, like
engine/play_as.py.

WHERE THE LOOKS ARE FROM
  mandy with her clothes    engine/play_as.py, as it is: the bytes the owner loaded on his PS5 (his test: the look shows, and it
                            stays after a save and a load). This module calls it and changes nothing in it.
  the other 32, and Mandy   Save Garage 1.57.0 by NotHGM, "Character looks": engine/sgx/charlooks.py with its data
  without her clothes       charlooksdata.py and charlooksworn.py, copied as they are (NOTICE.md). This module is ours.
  NOT one of them is his picture or his text: names are the game's, ids and marks are ours.

WHAT IS KNOWN, AND WHAT IS NOT ('seen' of each look)
  'ps5'     Mandy with her clothes: tested by the owner on his PS5.
  'saves'   Vicki, Sexyy Red, Valentina: they get exactly the kits that community saves hold which players report working
            on PS5 and Xbox (his charlooksworn.py). Not loaded on a PS5 by us.
  ''        the other 29 (and Mandy without her clothes is not tried either): no working save is known. The pieces are the
            character's own in the game's files and fit the same body, but nobody has seen the game show them.
  The voice, the story and the player model stay Lucia's and Jason's: only the look in PlayerAppearance changes.

WHAT IT WRITES, in the character's one entry of PlayerAppearance (section 9653b39d) and nowhere else
  * the look records that hold a face (3db5f65a, 2750d0b2, 13cbed55, a714bf1a when it is filled): face, hair, body;
  * for Mandy, Vicki, Sexyy Red and Valentina also the outfit she wears (9d26590d: the look's drawn pieces), the render cache
    $0xcabbe057 and the two outfit pointers, as the working saves hold them; with "their clothes" the outfit's kits too.
    Without them she keeps her own outfit: where the pointers name another one, its kits go into 9d26590d first, because
    the look needs the pointers there. An outfit that is on for a while only (a mission's: the Active pointer names it, the
    Preferred one does not) never goes into it (_wear);
  * for the other looks their clothes go into 9d26590d, every kit at BASE, with both pointers on it: the place and the
    state in which all four working saves hold clothes. Save Garage's page puts them into a free saved outfit instead;
    ours was chosen so that the look and the clothes come and go together. Not tried on a PS5 (_dress). The render cache
    stays as the game wrote it, as with every "wear it now" of this editor; only a piece that a working save holds too
    (one: Andrea's 335d8185, from Valentina's) gets its entry from there.
  One look to another: the one that is on comes off first (the kept copy, else the start look), because the four
  looks above keep some of her own pieces (teeth, skin) that the other looks take out.

WHEN IT IS THE OWN LOOK ('now' of read)
  The own head, and no piece of a look anywhere in the records above. A head alone does not say it: where only the head went
  back to her own, the rest of the look is still on her. So every face, hair and body kit that a look puts in counts, less
  what the start look has and what the barber and the salon sell (_MARKS): 'mixed' then, as with two faces.

THE WAY BACK
  own(b, inv) is a copy of the parts above as the save holds them, only while the own look is on; app.py keeps it in the data
  folder before the first look is written (own_looks.py) and hands it to apply(). It names the game it is of (game), and a
  save of another game never gets it. "Back" is one of three; the log says which ('back'):
  'copy'   this save slot's own copy: the same bytes go back, the clothes too. Also while an own look is on that is another
           one by now: then the kept one takes its place.
  'part'   the copy of another slot of the same game ('here': False): her face, hair and body from it. Her clothes stay as
           they are, because that save may have clothes that this one does not own.
  'start'  no copy (a save that came with a look): the face, hair and body the game starts with (Save Garage's 'own' look),
           and the Hand piece 343c3d48, which his look does not name and Mandy's takes out. The clothes stay.
  A copy is only used when it is whole (copy_ok): its checksum, the game's own text form, her own head and no piece of a look
  in it. A record the game filled with the look's face meanwhile gets her own face, hair and body from the copy; a pointer to
  an outfit that is empty now goes to 9d26590d; the times ($0x3d5b2169) go back only while they are still Mandy's.

CHECKED BEFORE ANYTHING IS RETURNED (apply)
  Only PlayerAppearance differs; in it only the parts named above, and only in the entry of a character who was asked for:
  everything else is compared as bytes (_check); each character reads as asked; the same edit again changes nothing. A
  refusal writes nothing. A save whose entry is not laid out as play_as knows it, whose kits are not in the game's text
  form, or that does not say which game it is of, offers no look for that character (read: 'problem').

Errors are play_as.PlayAsError with its codes ('layout' | 'unknown' | 'verify_failed'): money.patch and the page already know
them, and the rules with saved outfits (playas_with_outfits, playas_look_on) are the same for every look.
"""
import hashlib
import json
import re

import money
import play_as as PA
from play_as import PlayAsError
from sgx import charlooks as CL, charlooksdata as CD, charlooksworn as CW, featurelib as fl, jsonedit as je

SEC = PA.SEC                                                 # PlayerAppearance
WHO, NAME = PA.WHO, ('Lucia', 'Jason')                       # inv 0 = Lucia, 1 = Jason
FIVE = (PA.BASE, PA.LOOK2, PA.BOTH, PA.LOOK3, PA.MAIN)       # the records play_as and charlooks write
HEX = re.compile(r'[0-9a-f]{8}')
# (inv, our id, Save Garage's preset id, the name on the card, what is known: see the module text)
_TABLE = (
    (0, 'mandy', 'mandy', 'Mandy', 'ps5'),
    (0, 'vicki', 'vicki', 'Vicki', 'saves'),
    (0, 'sexyy_red', 'tal_sr', 'Sexyy Red', 'saves'),
    (0, 'valentina', 'valentina', 'Valentina', 'saves'),
    (0, 'andrea', 'andrea', 'Andrea', ''),
    (0, 'andy', 'andy', 'Andy', ''),
    (0, 'annabelle', 'annabelle', 'Annabelle', ''),
    (0, 'bailey', 'bailey', 'Bailey', ''),
    (0, 'briana', 'briana', 'Lucia Big Booty 🍑', ''),     # 2026-12-12 the owner's name for Briana's look; his picture: ui/characters/briana.webp
    (0, 'celine', 'hotel_widow', 'Celine', ''),
    (0, 'jaylah', 'jaylah', 'Jaylah', ''),
    (0, 'story_face_36', 'story_d5a7889f', 'Story face 36', ''),
    (1, 'andres', 'andres_deleon', 'Andrés', ''),
    (1, 'billy', 'billy', 'Billy', ''),
    (1, 'bledar', 'bledar', 'Bledar', ''),
    (1, 'bush', 'bush', 'Bush', ''),
    (1, 'cal', 'cal', 'Cal', ''),
    (1, 'castro', 'castro', 'Castro', ''),
    (1, 'cesar', 'cesar_navarro', 'César', ''),
    (1, 'chester', 'chester', 'Chester', ''),
    (1, 'danny', 'danny', 'Danny', ''),
    (1, 'dj_tipdollaz', 'dj_tipdollaz', 'DJ TipDollaz', ''),
    (1, 'donnie', 'donnie', 'Donnie', ''),
    (1, 'dook', 'dook', 'Dook', ''),
    (1, 'doug', 'doug', 'Doug', ''),
    (1, 'drequan', 'drequan', 'Dre’Quan', ''),
    (1, 'dwnply', 'dwnply', 'DWNPLY', ''),
    (1, 'elonzo', 'elonzo', 'Elonzo', ''),
    (1, 'erjon', 'erjon', 'Erjon', ''),
    (1, 'gustavo', 'gustavo_herrera', 'Gustavo', ''),
    (1, 'halifax', 'benedict_halifax', 'Halifax', ''),
    (1, 'older_jason', 'jason_old', 'Older Jason', ''),
    (1, 'story_face_35', 'story_76ecf0d2', 'Story face 35', ''),
)
_SG = {(inv, i): sg for inv, i, sg, _, _ in _TABLE}          # our id -> his preset id
_OURS = {(inv, sg): i for inv, i, sg, _, _ in _TABLE}
# Three kits of the player whose save Mandy's block came from (his charlooks.py: "a tattoo, unknown kits"). They are in no
# group, so the start look alone would leave them on Lucia. Other players can have the first one too (it is in 111 of the 572
# saves with her own look on the development machine), so they go only where one of the other two is: those came with the block.
_MANDY_LEFT = frozenset({'4f23a9d1', 'dd500b66', '1da907af'})
_MANDY_ONLY = _MANDY_LEFT - {'4f23a9d1'}
# Her second Hand piece (play_as.py, WHAT A MANDY SAVE HOLDS): Mandy's block takes it out, and it has no role in Save Garage's
# data, so his start look does not name it. Every record with her own face has it (those 572 saves), before her other body kits.
_HAND = '343c3d48'


def _preset(inv, look):
    return CL.PRESETS[(WHO[inv], _SG[(inv, look)])]


def _marks(inv):
    """The kits that only a look puts on this character (module text, WHEN IT IS THE OWN LOOK): not one of them is in the 572
    saves with Lucia's own look, or in the 577 with Jason's, on the development machine. The two hair colours of Lucia's looks
    and the two beard kits of Jason's that a barber has too are left out: anybody can have those."""
    start = {x for g in CL.GROUPS for x in CL.OWN_LOOK[WHO[inv]][g]}
    sold = CL._HAIR | CL._FACE | CL._BEARD
    return frozenset(x for n, i in _SG if n == inv for g in CL.GROUPS for x, _ in _preset(inv, i)[g]
                     if x not in start and int(x, 16) not in sold)


_MARKS = (_marks(0), _marks(1))


def looks():
    """Every look: [{'id', 'inv' (0 on Lucia, 1 on Jason), 'name', 'seen' ('ps5' | 'saves' | ''), 'clothes' (it has an
    outfit of its own), 'body' (False: face and hair only)}], the best known first."""
    return [{'id': i, 'inv': inv, 'name': name, 'seen': seen, 'clothes': bool(_preset(inv, i)['outfit']),
             'body': bool(_preset(inv, i)['body'])} for inv, i, _, name, seen in _TABLE]


# ---- reading ----

def _section(b):
    ents, secs, *_ = money._load(b)
    return secs[money._sec(ents, SEC)]


def _dump(v):
    """The compact text the game writes for the look records (no float in them, no name twice; the cache and the times have
    both, so those two are only ever moved as the save's own text)."""
    return json.dumps(v, separators=(',', ':'), ensure_ascii=False).encode()


def _kits(rec):
    """[(kit, state)] of a look record, as hex; 'layout' when one is not in the form the game writes."""
    try:
        got = [(k[PA.K_KIT]['$data'][2:], k[PA.K_STATE]['$data'][2:]) for k in rec[PA.K_KITS]]
        if all(HEX.fullmatch(k) and HEX.fullmatch(s) for k, s in got) and CL._text(got) == _dump(rec[PA.K_KITS]):
            return got
    except (KeyError, TypeError, AttributeError):
        pass
    raise PlayAsError('layout')


def _role(who, kit):
    return CD.OWN[who].get(kit) or CD.ROLES.get(kit)


def _faces(inv, kits):
    """(the looks whose head is among the kits, whether a head of her own is). Her own: from the character's own data in the
    game and no look's here (the heads of the two story faces are in that data too)."""
    heads = {x for x in kits if _role(WHO[inv], x) == 'head'}
    found = {i: {x for x, _ in _preset(inv, i)['face']} & heads for n, i in _SG if n == inv}
    found = {i: x for i, x in found.items() if x}
    rest = heads - {x for v in found.values() for x in v}
    return set(found), any(CD.OWN[WHO[inv]].get(x) == 'head' for x in rest), any(CD.OWN[WHO[inv]].get(x) != 'head' for x in rest)


def _state(t, inv):
    """What the looks need of the character's entry: {'li' (its index), 'ent', 'recs' {record: index}, 'kits' {record:
    [(kit, state)]}, 'faces' (the records that hold a face; the game's saved outfits are never one of them), 'now'
    ('own' | a look's id | 'mixed'), 'clothes' (that look's clothes are on)}. PlayAsError('layout') for anything the
    module text does not describe."""
    who = WHO[inv]
    li, ent, recs = PA._where(t, inv)                        # play_as's own strict gate; it holds for Jason's entry too
    if _dump(ent[PA.K_RECS]) not in t or len(ent[PA.K_HEAD]) < CL.CACHE_N:
        raise PlayAsError('layout')                          # not the game's own text form: the writers could not be exact
    kits = {k: _kits(ent[PA.K_RECS][i]) for k, i in recs.items()}
    faces = [k for k in recs if k not in CL.OUTFIT_SLOTS and k != PA.MAIN and any(CL.is_head(who, x) for x, _ in kits[k])]
    if not any(_role(who, x) == 'head' for x, _ in kits[PA.BASE]):
        raise PlayAsError('layout')                          # a base look without a head this knows: nothing to change
    have = {x for r in dict.fromkeys(FIVE + tuple(faces)) for x, _ in kits[r]}
    found, mine, other = _faces(inv, have)
    if found or other:
        now = next(iter(found)) if len(found) == 1 and not mine and not other else 'mixed'
    else:
        now = 'mixed' if have & _MARKS[inv] else 'own'       # her own head, but pieces of a look are left
    clothes = False
    if now not in ('own', 'mixed'):
        out = {x for x, _ in _preset(inv, now)['outfit']}
        clothes = bool(out) and out <= {x for x, _ in kits[PA.MAIN]} and PA._hash(ent[PA.K_ACTIVE]) == PA.MAIN
    return {'li': li, 'ent': ent, 'recs': recs, 'kits': kits, 'faces': faces, 'now': now, 'clothes': clothes}


def game(b, inv):
    """Which game a save is of: a short hash of the number the game gave this character's own place in the inventory
    (money._character_root). Read on the 577 saves of the development machine: 82 numbers, each the same through one game (up
    to 62 downloads of it, in up to 8 slots, edited or not) and another one in every other game; Lucia's, Jason's and their
    two wardrobes' numbers always change together. None when the save has none."""
    try:
        ents, secs, *_ = money._load(b)
        root = money._character_root(money._invs(secs[money._sec(ents, money.SEC_INV)])[inv], inv)
    except (money.SaveError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        return None
    return hashlib.sha256(b'%d' % root).hexdigest()[:16] if type(root) is int else None


def read(b):
    """[{'inv', 'who', 'now' ('own' | a look's id | 'mixed' | None), 'clothes' (the look's clothes are on), 'problem' (None
    | 'layout'), 'game' (game() or None), 'own' (mark() of the own look that is on, else None)}] for Lucia and Jason. A
    character with a problem can take no look in this save. [] when the save has no readable PlayerAppearance at all."""
    try:
        t = _section(b)
    except money.SaveError:
        return []
    out = []
    for inv, who in enumerate(WHO):
        g = game(b, inv)
        try:
            if not g:
                raise PlayAsError('layout')                  # its own look could not be told from another game's: no look
            s = _state(t, inv)
            out.append({'inv': inv, 'who': who, 'now': s['now'], 'clothes': s['clothes'], 'problem': None, 'game': g,
                        'own': mark(_look(s)) if s['now'] == 'own' else None})
        except PlayAsError:
            out.append({'inv': inv, 'who': who, 'now': None, 'clothes': False, 'problem': 'layout', 'game': g, 'own': None})
    return out


# ---- the copy of the own look ----

def _sum(c):
    return hashlib.sha256(json.dumps({k: v for k, v in c.items() if k != 'sum'}, sort_keys=True).encode()).hexdigest()


def _look(s):
    """The look itself in a copy, from _state(), which has checked that the kits are in the save as this text."""
    return {'active': '%08x' % PA._hash(s['ent'][PA.K_ACTIVE]), 'last': '%08x' % PA._hash(s['ent'][PA.K_PREF]),
            'records': {'%08x' % k: CL._text(s['kits'][k]).decode() for k in dict.fromkeys(FIVE + tuple(s['faces']))}}


def mark(c):
    """A short checksum of the look itself in a copy: its records and the two pointers, not the cache and the times, which the
    game keeps up to date by itself. Equal marks, the same look: so a kept copy can be compared with what a save has on."""
    return hashlib.sha256(json.dumps([c['active'], c['last'], c['records']], sort_keys=True).encode()).hexdigest()[:16]


def own(b, inv):
    """The character's own look as this save holds it, for the way back: {'who', 'game' (game()), 'records' {record: its kits,
    the save's own text}, 'active', 'last' (the two outfit pointers), 'cache', 'times' (the save's own text), 'sum'}; None
    while another look (or a part of one) is on, or when the entry is not laid out as known."""
    g = game(b, inv)
    try:
        t = _section(b)
        s = _state(t, inv)
    except money.SaveError:
        return None
    if s['now'] != 'own' or not g:
        return None

    def raw(key):
        return je.get(t, PA._PATH + [s['li'], key]).decode()

    c = dict(_look(s), who=WHO[inv], game=g, cache=raw(PA.K_HEAD), times=raw(PA.K_TIMERS))
    c['sum'] = _sum(c)
    return c


def copy_ok(c, inv):
    """The copy is whole and holds only what own() writes: it comes from a file, and what it holds goes into a save."""
    try:
        who = WHO[inv]
        if set(c) != {'who', 'game', 'active', 'last', 'records', 'cache', 'times', 'sum'} or c['who'] != who or c['sum'] != _sum(c):
            return False
        if not re.fullmatch(r'[0-9a-f]{16}', c['game']):
            return False
        if not all(HEX.fullmatch(k) for k in (c['active'], c['last'], *c['records'])) or {'%08x' % k for k in FIVE} - set(c['records']):
            return False
        recs = {k: _kits({PA.K_KITS: json.loads(v)}) for k, v in c['records'].items()}
        if any(CL._text(recs[k]) != v.encode() for k, v in c['records'].items()):
            return False
        have = {x for kits in recs.values() for x, _ in kits}
        if _faces(inv, have) != (set(), True, False) or have & _MARKS[inv] or not any(_role(who, x) == 'head' for x, _ in recs['%08x' % PA.BASE]):
            return False
        cache, times = json.loads(c['cache']), json.loads(c['times'])    # one whole value each, or this raises
        return isinstance(cache, list) and len(cache) >= CL.CACHE_N and isinstance(times, list)
    except (KeyError, TypeError, ValueError, AttributeError, PlayAsError):
        return False


# ---- writing: every step takes the section's text and gives the new text ----

def _file(b, t):
    """The save b with the section text t."""
    ents, secs, gaps, head, tail = money._load(b)
    i = money._sec(ents, SEC)
    if secs[i] == t:
        return b
    secs[i] = t
    return money._rebuild(head, [list(e) for e in ents], secs, gaps, tail)


def _write(t, li, todo):
    """t with each (path in the entry, new text) written; parsed it is the old section with exactly these values."""
    exp = json.loads(t)
    try:
        for path, token in todo:
            t = je.put(t, PA._PATH + [li] + path, token)
            node = exp[PA.CODE]['$0x%08x' % SEC][PA.K_ENTS][li]
            for step in path[:-1]:
                node = node[step]
            node[path[-1]] = json.loads(token)
    except (je.PathError, ValueError):
        raise PlayAsError('layout')
    if json.loads(t) != exp:
        raise PlayAsError('verify_failed')
    return t


def _set(s, key, kits):
    return [PA.K_RECS, s['recs'][key], PA.K_KITS], CL._text(kits)


def _charlooks(b, t, inv, preset, parts=None):
    """Save Garage's writer on the section t: it checks what it wrote itself. Only its section text is taken, so the file
    keeps the size the game gives it (money._rebuild)."""
    try:
        out, _ = CL.apply(_file(b, t), {'experimental': True, WHO[inv]: dict({'preset': preset}, **({'parts': parts} if parts else {}))})
    except fl.FeatureError as e:
        raise PlayAsError({'looks_layout': 'layout', 'no_look': 'layout', 'verify_failed': 'verify_failed'}.get(str(e), 'unknown'))
    return _section(out)


def _mine(c, inv):
    """{group: its kits} of the copy's base look: the own face, hair and body."""
    base = _kits({PA.K_KITS: json.loads(c['records']['%08x' % PA.BASE])})
    return {g: [x for x in base if CL.group_of(WHO[inv], x[0]) == g] for g in CL.GROUPS}


def _as_own(inv, kits, mine):
    """The kits of a record with a face, with the face, hair and body of `mine` in place of the ones there. What else Mandy's
    block brought goes out, and the Hand piece it took comes back (_MANDY_LEFT, _HAND)."""
    who = WHO[inv]
    if any(x in _MANDY_ONLY for x, _ in kits):
        kits = [x for x in kits if x[0] not in _MANDY_LEFT]
    kits = CL.reskin(who, kits, mine, CL.GROUPS)
    if who == 'lucia' and _HAND not in {x for x, _ in kits}:
        at = next((n for n, (x, _) in enumerate(kits) if CL.group_of(who, x) == 'body'), len(kits))
        kits.insert(at, (_HAND, CL.BASE))
    return kits


def _restore(t, inv, s, c):
    """This save's own copy back into the entry (module text, THE WAY BACK)."""
    back = {int(k, 16): v for k, v in c['records'].items() if int(k, 16) in s['recs']}
    todo = [([PA.K_RECS, s['recs'][k], PA.K_KITS], v.encode()) for k, v in back.items()]
    todo += [_set(s, k, _as_own(inv, s['kits'][k], _mine(c, inv))) for k in s['faces'] if k not in back]
    full = {k for k in s['recs'] if (back[k] != '[]' if k in back else s['kits'][k])}
    for field, at in ((PA.K_ACTIVE, int(c['active'], 16)), (PA.K_PREF, int(c['last'], 16))):
        todo.append(([field], b'{"$data":"0x%08x"}' % (at if at in full else PA.MAIN)))
    todo.append(([PA.K_HEAD], c['cache'].encode()))
    if je.get(t, PA._PATH + [s['li'], PA.K_TIMERS]) in {x['timers'] for x in PA.looks()}:
        todo.append(([PA.K_TIMERS], c['times'].encode()))
    return _write(t, s['li'], todo)


def _start(b, t, inv, c=None):
    """No copy of this save: the face, hair and body the game starts with (Save Garage's 'own' look), or the ones of c, the copy
    of another save of the same game. Her clothes stay. A piece of a look in a record without a face goes out."""
    t = _charlooks(b, t, inv, 'own')                         # it also puts the outfit worn and the cache right after a look
    s, mine = _state(t, inv), _mine(c, inv) if c else CL.PRESETS[(WHO[inv], 'own')]
    todo = []
    for k in dict.fromkeys(FIVE + tuple(s['faces'])):
        kits = s['kits'][k]
        new = _as_own(inv, kits, mine) if any(CL.is_head(WHO[inv], x) for x, _ in kits) else [x for x in kits if x[0] not in _MARKS[inv]]
        if new != kits:
            todo.append(_set(s, k, new))
    return _write(t, s['li'], todo)


def _wear(t, s):
    """Before a look that needs both pointers on 9d26590d and leaves the clothes: her own outfit, a record of her own that the
    Preferred pointer names, goes into it, so she keeps it. Nothing to do when 9d26590d is her own outfit already or is what
    she has on (the Active pointer names what is on now; where the two differ that is an outfit for a while, a mission's),
    or when the pointer names an empty record or one with a face (a whole look, no outfit)."""
    at = PA._hash(s['ent'][PA.K_PREF])
    if PA.MAIN in (at, PA._hash(s['ent'][PA.K_ACTIVE])) or not s['kits'].get(at) or at in s['faces']:
        return t
    return _write(t, s['li'], [_set(s, PA.MAIN, s['kits'][at])])


def _dress(t, inv, s, preset):
    """The clothes of a look that no working save shows: into the outfit she wears, every kit at BASE as in the four working
    saves; a piece of the look itself that is in there (one game save has the face in it) stays, her clothes go out."""
    out = [k for k, _ in preset['outfit']]
    kits = [(k, st) for k, st in s['kits'][PA.MAIN] if CL.group_of(WHO[inv], k) and k not in out] + [(k, CL.BASE) for k in out]
    slot = b'{"$data":"0x%08x"}' % PA.MAIN
    return _write(t, s['li'], [_set(s, PA.MAIN, kits), ([PA.K_ACTIVE], slot), ([PA.K_PREF], slot)])


def _put_on(b, t, inv, look, clothes):
    """The look on the section t, whose character has the own look or this one."""
    p = _preset(inv, look)
    if look == 'mandy' and clothes:
        return _section(PA.apply(_file(b, t), ['mandy'])[0])     # the writer the owner tested on his PS5, unchanged
    if p.get('confirmed'):
        if not clothes:
            t = _wear(t, _state(t, inv))
        return _charlooks(b, t, inv, p['id'], list(CL.GROUPS) + (['outfit'] if clothes else []))
    if clothes:
        t = _dress(t, inv, _state(t, inv), p)                # first: charlooks then also writes the cache entry of a piece that
    return _charlooks(b, t, inv, p['id'])                    # one of the four working saves holds too (Andrea's 335d8185)


def _one(b, t, w):
    """(new section text, log line or None) for one character's choice."""
    inv, look, copy = w['inv'], w['look'], w['own']
    mine = copy if w['here'] else None                       # this save's own copy: only that one brings everything back
    s = _state(t, inv)
    off = ((lambda: _restore(t, inv, s, mine)) if mine else (lambda: _start(b, t, inv, copy)))
    line = {'what': 'characters', 'who': WHO[inv], 'look': look, 'was': s['now'], 'trial': True}
    if look == 'own':
        if s['now'] == 'own' and (not mine or mark(mine) == mark(_look(s))):
            return t, None                                   # it is on already
        new = off()
        return new, dict(line, name=NAME[inv], clothes=bool(mine), back='copy' if mine else 'part' if copy else 'start') if new != t else None
    clothes = w['clothes'] and bool(_preset(inv, look)['outfit'])
    if s['now'] == look and s['clothes'] and not clothes and not mine:
        return t, None                                       # her own clothes are not known here: a wardrobe in the game has them
    new = t
    if s['now'] != 'own' and not (s['now'] == look and clothes >= s['clothes']):
        new = off()                                          # another look (or this one's clothes) comes off first
    new = _put_on(b, new, inv, look, clothes)
    name = next(x[3] for x in _TABLE if x[:2] == (inv, look))
    return new, dict(line, name=name, clothes=clothes) if new != t else None


def _wants(b, wants):
    """The choices, checked: [{'inv', 'look', 'clothes', 'own' (a whole copy of this very game, or None), 'here'}], one per
    character."""
    out = []
    for w in wants:
        if not isinstance(w, dict) or w.get('inv') not in (0, 1) or type(w['inv']) is not int \
                or any(type(w.get(k, True)) is not bool for k in ('clothes', 'here')):
            raise PlayAsError('unknown')
        look = w.get('look')
        if not isinstance(look, str) or look != 'own' and (w['inv'], look) not in _SG or any(x['inv'] == w['inv'] for x in out):
            raise PlayAsError('unknown')
        g, copy = game(b, w['inv']), w.get('own')
        if not g:
            raise PlayAsError('layout')
        if not copy_ok(copy, w['inv']) or copy['game'] != g:
            copy = None
        out.append({'inv': w['inv'], 'look': look, 'clothes': w.get('clothes', True), 'own': copy, 'here': w.get('here', True)})
    return out


_MAY = (PA.K_RECS, PA.K_ACTIVE, PA.K_PREF, PA.K_HEAD, PA.K_TIMERS)       # the parts of an entry a look may change


def _rest(x, y, may=()):
    """Two JSON texts, objects or lists: the same names or places in the same order, and every value outside `may` the same
    bytes, with the same bytes around them."""
    mx, my = je.members(x), je.members(y)
    return [k for k, _ in mx] == [k for k, _ in my] and all(p == q for (k, p), (_, q) in zip(mx, my) if k not in may) \
        and len(x) - sum(len(v) for _, v in mx) == len(y) - sum(len(v) for _, v in my)


def _check(b, out, wants):
    """The module text's checks on the finished save."""
    e1, s1, *_ = money._load(b)
    e2, s2, *_ = money._load(out)
    i = money._sec(e1, SEC)
    if [e[0] for e in e1] != [e[0] for e in e2] or any(x != y for k, (x, y) in enumerate(zip(s1, s2)) if k != i):
        raise PlayAsError('verify_failed')
    old, new = s1[i], s2[i]
    (a0, a1), (z0, z1) = je.find(old, PA._PATH), je.find(new, PA._PATH)
    ents, now = dict(je.members(old[a0:a1])), dict(je.members(new[z0:z1]))
    mine = {}
    for w in wants:
        was, s = _state(old, w['inv']), _state(new, w['inv'])
        dressed = w['look'] != 'own' and w['clothes'] and bool(_preset(w['inv'], w['look'])['outfit'])
        if s['now'] != w['look'] or dressed and not s['clothes'] or (was['li'], was['recs']) != (s['li'], s['recs']):
            raise PlayAsError('verify_failed')               # it must read as asked
        # the look records are in the game's compact text in both (_state), so equal values are equal bytes there
        free = {was['recs'][k] for k in {*FIVE, *was['faces'], *s['faces']}}
        for n, (r, q) in enumerate(zip(was['ent'][PA.K_RECS], s['ent'][PA.K_RECS])):
            if {k: v for k, v in r.items() if k != PA.K_KITS or n not in free} != {k: v for k, v in q.items() if k != PA.K_KITS or n not in free}:
                raise PlayAsError('verify_failed')
        mine[was['li']] = True
    if old[:a0] != new[:z0] or old[a1:] != new[z1:] or not _rest(old[a0:a1], new[z0:z1], mine) \
            or not all(_rest(ents[li], now[li], _MAY) for li in mine):
        raise PlayAsError('verify_failed')                   # the rest of the section keeps its bytes, the other character too


def apply(b, wants):
    """b, [{'inv' (0 Lucia, 1 Jason), 'look' (a look's id, or 'own': the own look back), 'clothes' (with the look's clothes;
    default True), 'own' (the kept copy, own(), or None), 'here' (it is this save slot's own copy; default True. False: of
    another slot, then only its face, hair and body are used)}] -> (new bytes, log). One choice per character. A choice that
    is in the save already changes nothing and has no log line; with no line at all the save comes back as it is. A copy that
    is not whole, or of another game, counts as none.
    A log line: {'what': 'characters', 'who', 'look', 'name', 'was', 'clothes', 'trial', and for the own look 'back':
    'copy' | 'part' | 'start' (module text, THE WAY BACK)}."""
    todo = _wants(b, wants)
    t0 = t = _section(b)
    log = []
    for w in todo:
        t, line = _one(b, t, w)
        if line:
            log.append(line)
    if t == t0:
        return b, []
    out = _file(b, t)
    done = [w for w in todo if any(x['who'] == WHO[w['inv']] for x in log)]
    _check(b, out, done)
    for w in todo:                                           # settled: the same choices again change nothing
        if _one(b, t, w)[0] != t:
            raise PlayAsError('verify_failed')
    return out, log
