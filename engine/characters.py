"""Characters (Trial, 2026-12-11, the owner: "we need a category only for MPC to switch, like Mandy to switch it to Lucia or
whatever, all his characters"; NPC is meant): Lucia or Jason takes the look of another character of the game, or gets the
own look back. Women on Lucia, men on Jason. 33 looks at first; since 2026-12-14 (the owner: "Yes, add them") every
character look of Save Garage 1.61.0 too, see THE NEW LOOKS below.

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
           they are, because that save may have clothes that this one does not own. After Niko Bellic the own tattoos and
           the like come from it too (his recipe takes the place of whole records).
  'start'  no copy (a save that came with a look): the face, hair and body the game starts with (Save Garage's 'own' look),
           and the Hand piece 343c3d48, which his look does not name and Mandy's takes out. The clothes stay.
  A copy is only used when it is whole (copy_ok): its checksum, the game's own text form, her own head and no piece of a look
  in it. A record the game filled with the look's face meanwhile gets her own face, hair and body from the copy; a pointer to
  an outfit that is empty now goes to 9d26590d; the times ($0x3d5b2169) go back only while they are still Mandy's.

THE NEW LOOKS (2026-12-14, Save Garage 1.61.0 by NotHGM: engine/sgx161, seven of his files copied as they are)
  His list has the story's people (one face each, with body and skin) and the people of the streets (kind 'people': face and
  hair only). All but the nudists and the sexual or rude names are here (_more): the ones his older list did not have keep his ids.
  THE BODY SLIDERS of his program are not here, only their table (bodysliders.py): a slider set there counts as body.
  THE WRITER is his newer one, for the first 33 too. Players told him that the looks the older one wrote mostly did not show in
  the game: only the look records had them. The newer one also puts the face, hair and skin pieces into the outfit worn, with
  the game's drawing data for them, as the saves that work do; it leaves the character's own skin marks and hair colours, takes
  the own beard and the shop's face piercings off, and the barber's hairstyle row (below). Mandy with her clothes stays the
  block the owner tested (play_as.py).
  'seen' says what is known: 'ps5' the owner's test, 'saves' working saves, 'players' two or more players saw it on a PS5,
  'one' one player did, 'part' players saw it with something wrong (Cal's hair colour, Viper's skin), '' nobody told.
  CLOTHES ('clothes', 'try', 'whole' of looks()): the looks of working saves have clothes that are known to show; Kodak brings
  his chain; Niko Bellic is one recipe, clothes and all ('whole'). The clothes of the other story people are pieces of their own
  that the game may leave out ('try': one such piece showed for a player, six did not), so the page offers them apart. The
  clothes of the people of the streets did not show at all: none are offered.

WHAT ELSE IN THE SAVE (2026-12-14)
  * the barber's hairstyle: the game keeps a row for it in the inventory, and while it is there the bought hairstyle comes back
    over the look's hair. A look takes that one row out (barber.cut_style). "Back" puts the same row back where the kept copy
    has it ('more'); when things were bought meanwhile it goes to the nearest place (_put_row). A hairstyle bought while the
    look was on stays instead. A save that came with a look has no copy of its own: what a look of now would take out of it is
    kept alone (rest, own_looks.py) and goes back the same way.
  * Niko Bellic only: three values of Jason's entry (armour, sweat and dirt: CL.RECIPE_FIELDS) and the game's director rows
    (section 20c37cf5), as the recipe players use holds them. "Back" with the copy puts both back.

CHECKED BEFORE ANYTHING IS RETURNED (apply)
  Only PlayerAppearance differs (and the two parts of WHAT ELSE IN THE SAVE); in it only the parts named above, and only in
  the entry of a character who was asked for:
  everything else is compared as bytes (_check); each character reads as asked; the same edit again changes nothing. A
  refusal writes nothing. A save whose entry is not laid out as play_as knows it, whose kits are not in the game's text
  form, or that does not say which game it is of, offers no look for that character (read: 'problem').

Errors are play_as.PlayAsError with its codes ('layout' | 'unknown' | 'verify_failed'): money.patch and the page already know
them, and the rules with saved outfits (playas_with_outfits, playas_look_on) are the same for every look.
"""
import hashlib
import json
import re
import threading

import money
import play_as as PA
from play_as import PlayAsError
from sgx import charlooksdata as CD, featurelib as fl, guns, items, jsonedit as je
from sgx161 import barber as BB, bodysliders, charlooks as CL

# His table of the body sliders (a file of his next to charlooks.py; here a module, so that every build has it): which kits are
# a body shape. A slider somebody set with Save Garage goes out with the rest of the body then, as in his own program.
CL.SLIDERS.extend(bodysliders.DATA['sliders'])
CL.SHAPE_LAYER.update(bodysliders.DATA['layers'])
CL.SLIDER_KITS.update({k: s['id'] for s in CL.SLIDERS for _, k in s['opts']})
for _k in CL.SHAPE_LAYER:
    CL.ROLES.setdefault(_k, 'shape')

SEC = PA.SEC                                                 # PlayerAppearance
WHO, NAME = PA.WHO, ('Lucia', 'Jason')                       # inv 0 = Lucia, 1 = Jason
FIVE = (PA.BASE, PA.LOOK2, PA.BOTH, PA.LOOK3, PA.MAIN)       # the records play_as and charlooks write
HEX = re.compile(r'[0-9a-f]{8}')
INV, DIRECTOR = money.SEC_INV, CL.DIRECTOR                   # the two other sections (module text, WHAT ELSE IN THE SAVE)
# (inv, our id, Save Garage's preset id, the name on the card, what is known: see the module text)
_TABLE = (
    (0, 'mandy', 'mandy', 'Mandy', 'ps5'),
    (0, 'vicki', 'vicki', 'Vicki', 'saves'),
    (0, 'sexyy_red', 'tal_sr', 'Sexyy Red', 'saves'),
    (0, 'valentina', 'valentina', 'Valentina', 'saves'),
    (0, 'andrea', 'andrea', 'Andrea', 'players'),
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
    (1, 'cal', 'cal', 'Cal', 'part'),
    (1, 'castro', 'castro', 'Castro', ''),
    (1, 'cesar', 'cesar_navarro', 'César', ''),
    (1, 'chester', 'chester', 'Chester', ''),
    (1, 'danny', 'danny', 'Danny', ''),
    (1, 'dj_tipdollaz', 'dj_tipdollaz', 'DJ TipDollaz', ''),
    (1, 'donnie', 'donnie', 'Donnie', ''),
    (1, 'dook', 'dook', 'Dook', ''),
    (1, 'doug', 'doug', 'Doug', ''),
    (1, 'drequan', 'drequan', 'Dre’Quan', 'players'),
    (1, 'dwnply', 'dwnply', 'DWNPLY', ''),
    (1, 'elonzo', 'elonzo', 'Elonzo', ''),
    (1, 'erjon', 'erjon', 'Erjon', ''),
    (1, 'gustavo', 'gustavo_herrera', 'Gustavo', ''),
    (1, 'halifax', 'benedict_halifax', 'Halifax', ''),
    (1, 'older_jason', 'jason_old', 'Older Jason', ''),
    (1, 'story_face_35', 'story_76ecf0d2', 'Story face 35', ''),
)
# What players told of the new looks, by his id (Save Garage 1.61.0's own list, charlooks.PLAYER_CONFIRMED and the text above
# it, and github.com/NotHGM/save-garage/issues/312, 11 to 14 Dec 2026; a PS5, and Cal's on an Xbox): two or more of them, one, or with a fault.
_TOLD = {(0, 'nicole'): 'players', (1, 'hitman'): 'players',
         (1, 'ped_a701323b'): 'one', (1, 'ped_62e3ca83'): 'one', (0, 'nastydimez_roxyrashad'): 'one',
         (1, 'raul'): 'part', (1, 'tal_kb'): 'part', (1, 'bones'): 'part', (0, 'viper'): 'part'}
_FIRST = len(_TABLE)                                         # the looks of before 2026-12-14


# left out: the nudists, and the looks with a sexual name or a swear word for one
_NOT = re.compile(r'nudist|naked|porn|\bdick\b|\bfap\b|douche|sugar (?:baby|daddy)|strip ?club|\bsexy\b', re.I)


def _more():
    """The looks of Save Garage 1.61.0 that the table above does not name: (inv, his id, his id, the name on the card, what is
    known), the story's people first, each kind by name. Those of _NOT are left out. The people of the streets have the game's
    names for them, without its marks for woman, man, age and gay; the second one of a name gets a 2."""
    have, used, out = {(inv, sg) for inv, _, sg, _, _ in _TABLE}, {}, []
    for (who, sg), p in CL.PRESETS.items():
        inv = WHO.index(who)
        if sg == 'own' or (inv, sg) in have or _NOT.search(p['name']):
            continue
        name = re.sub(r'\s*\((?:F|M)(?:, \w+)?\)|\s*#\d+(?: \([0-9a-f]{8}\))?$|\bGay\b', '', p['name']).replace('Finalchapter', 'Final Chapter')
        out.append((p.get('kind') == 'people', re.sub(r'\s+', ' ', name).strip().replace("'", '’'), inv, sg))
    rows = []
    for _, name, inv, sg in sorted(out, key=lambda x: (x[0], x[1].lower(), x[2], x[3])):
        n = used[inv, name.lower()] = used.get((inv, name.lower()), 0) + 1
        rows.append((inv, sg, sg, name if n == 1 else '%s %d' % (name, n), _TOLD.get((inv, sg), '')))
    return tuple(rows)


_TABLE += _more()
_SG = {(inv, i): sg for inv, i, sg, _, _ in _TABLE}          # our id -> his preset id
_OURS = {(inv, sg): i for inv, i, sg, _, _ in _TABLE}
# Three kits of the player whose save Mandy's block came from (his charlooks.py: "a tattoo, unknown kits"). The last two are in
# no group, so the start look alone would leave them on Lucia. Other players can have the first one too (it is in 111 of the
# 572 saves with her own look on the development machine; by his table of body sliders it is a body shape), so they go only
# where one of the other two is: those came with the block.
_MANDY_LEFT = frozenset({'4f23a9d1', 'dd500b66', '1da907af'})
_MANDY_ONLY = _MANDY_LEFT - {'4f23a9d1'}
# Her second Hand piece (play_as.py, WHAT A MANDY SAVE HOLDS): Mandy's block takes it out, and it has no role in Save Garage's
# data, so his start look does not name it. Every record with her own face has it (those 572 saves), before her other body kits.
_HAND = '343c3d48'


def _preset(inv, look):
    return CL.PRESETS[(WHO[inv], _SG[(inv, look)])]


def _worn_too(inv, look):
    """The clothes a look can bring, as [[kit, state]] (module text, CLOTHES); [] for none. Four outfits have a piece of the
    face among them (Dre'Quan's and Big Mike's beard, the eyelashes of two women): the writer sees to those with the face."""
    p = _preset(inv, look)
    if p.get('pieces'):
        return p['pieces']
    return [] if p.get('kind') == 'people' else [x for x in p['outfit'] if _known(p) or CL.group_of(WHO[inv], x[0]) is None]


def _known(p):
    """Its clothes are known to show in the game: from a working save, or the piece such saves wear."""
    return bool(p.get('cw') or p.get('pieces'))


def _dressed(inv, look, asked):
    """Whether the look goes on with clothes: asked for and it has some, or it always comes with them."""
    return bool(_worn_too(inv, look)) and bool(asked or _preset(inv, look).get('whole'))


_DRAWN = ('head', 'eyes', 'hair', 'hands', 'feet')


def _marks(inv, every=False):
    """The kits that only a look puts on this character (module text, WHEN IT IS THE OWN LOOK): not one of them is in the 608
    saves with Lucia's own look, or in the 632 with Jason's, on the development machine. The two hair colours of Lucia's looks
    and the two beard kits of Jason's that a barber has too are left out: anybody can have those. Of the looks of 2026-12-14
    only the drawn pieces count (four of their skin marks and brows are in saves with the own look), and nothing that the
    character has in the game's own data; a body slider's kit (Save Garage sells them to the own look too) never does. every:
    all the kits of all looks, for what has to come off (_start, look_kits)."""
    who = WHO[inv]
    start = {x for g in CL.GROUPS for x in CL.OWN_LOOK[who][g]}
    sold = CL._HAIR | CL._FACE | CL._BEARD
    return frozenset(x for k, (n, i, *_) in enumerate(_TABLE) if n == inv for g in CL.GROUPS for x, _ in _preset(inv, i)[g]
                     if x not in start and int(x, 16) not in sold and (every or x not in CL.SLIDER_KITS)
                     and (k < _FIRST or x not in CD.OWN[who] and (every or CL.ROLES.get(x) in _DRAWN)))


_MARKS = (_marks(0), _marks(1))
_LOOK_KITS = (_marks(0, True), _marks(1, True))


# Pieces of the looks of 2026-12-14 that saves with the own look have too, in some outfit (609 of Lucia's and 633 of Jason's,
# every save of the development machine): the story's costumes, brows, skin, a T-shirt. They are no sign of a look.
_OWN_TOO = (frozenset('''bc6fec64 e6c064f9 814ac328 11a1bdcf 5981b546 375af2f1 f612b169 e5690c42 17a43eea 4c8626cc e3f0b72f e6756d72
                         a9de4911 ad9d1171 8820ed70 50b58792 56d51673 c616dc84 bad36614 0ce3804e bc212d39 07cca3dd 7ea5ddb2 021504f5
                         33355c07'''.split()),
            frozenset('''c8c73da0 b2024167 404d9e19 4efa7dce fffc9516 afec22c6 7714ce5e 82c4094b 89174c8c 54c397b0 53a416ea 2a7b538b
                         a2a8f72c 03b49e0f 37936b80 6ce0ddaa ec49906c 6ae6ac93 54c2f03c eac6dd23 7b5b5658 d4d4a60c ca49803a 3d087751
                         6527af78 01f714f7 09561c2f ac6b0b9b b7c5501d 7b3dc03d a2793f3a 32d06f51 de72c037 bd527351 1aca4373 95abba1e
                         1193fb76 2219dcc4 343ab304 c016cb2f 29cc4614 24844eac 181537d9 4c847c9e aaf13f8a 32502521 9ce0fb76 1106ef81
                         aea95cf0 e3570f00'''.split()))


def look_kits(inv, now=None):
    """Every kit that only another character's look puts on this character, its clothes too, as ints (app.py's Outfit editor).
    now: the look that is on: its own pieces count also where own looks have them too (_OWN_TOO); 'mixed': every such piece."""
    who = WHO[inv]
    start = {x for g in CL.GROUPS for x in CL.OWN_LOOK[who][g]}
    worn = {k for (w, i), p in CL.PRESETS.items() if w == who and i != 'own' for part in ('outfit', 'worn') for k, _ in p.get(part) or ()}
    out = _OWN_TOO[inv] if now != 'mixed' else frozenset()
    if (inv, now) in _SG:
        p = _preset(inv, now)
        out = out - {k for part in (*CL.GROUPS, 'outfit', 'worn') for k, _ in p.get(part) or ()}
    return frozenset(int(x, 16) for x in (_LOOK_KITS[inv] | (worn - start)) - out)


SEEN = ('ps5', 'saves', 'players', 'one', 'part', '')        # what is known of a look, the best first


def looks():
    """Every look: [{'id', 'inv' (0 on Lucia, 1 on Jason), 'name', 'seen' (one of SEEN), 'clothes' (it can bring clothes),
    'body' (False: face and hair only), 'kind' ('story' | 'people'), and where it is so 'try': True (its clothes are not known
    to show), 'whole': True (the clothes always come with it), 'aka' (another name to find it by)}], the best known first."""
    out = []
    for inv, i, sg, name, seen in sorted(_TABLE, key=lambda x: SEEN.index(x[4])):        # (the order of the table within one)
        p, clothes = _preset(inv, i), bool(_worn_too(inv, i))
        lk = {'id': i, 'inv': inv, 'name': name, 'seen': seen, 'clothes': clothes, 'body': bool(p['body']),
              'kind': 'people' if p.get('kind') == 'people' else 'story'}
        if clothes and not _known(p):
            lk['try'] = True
        if p.get('whole'):
            lk['whole'] = True
        aka = CL.LOOK_NOTES.get((WHO[inv], sg), {}).get('aka')
        out.append(dict(lk, aka=aka) if aka else lk)
    return out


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
    return CD.OWN[who].get(kit) or CL.ROLES.get(kit)


_HEADS = tuple({x: i for n, i in _SG if n == inv for x, _ in _preset(inv, i)['face'] if _role(WHO[inv], x) == 'head'}
               for inv in (0, 1))                            # no two looks have the same head (engine/test_characters.py)


def _faces(inv, kits):
    """(the looks whose head is among the kits, whether a head of her own is, whether another one is). Her own: from the
    character's own data in the game and no look's here (the heads of the two story faces are in that data too)."""
    heads = {x for x in kits if _role(WHO[inv], x) == 'head'}
    rest = heads - set(_HEADS[inv])
    own = {x for x in rest if CD.OWN[WHO[inv]].get(x) == 'head'}
    return {_HEADS[inv][x] for x in heads - rest}, bool(own), bool(rest - own)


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
        out = {x for x, _ in _worn_too(inv, now)}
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
    | 'layout'), 'game' (game() or None), 'own' (mark() of the own look that is on, else None), 'again' (another look is on,
    and putting the same one on once more would change something: an older version wrote it, or the game changed it since)}]
    for Lucia and Jason. A character with a problem can take no look in this save. [] when the save has no readable
    PlayerAppearance at all."""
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
                        'own': mark(_look(s)) if s['now'] == 'own' else None, 'again': _again(b, inv, s)})
        except PlayAsError:
            out.append({'inv': inv, 'who': who, 'now': None, 'clothes': False, 'problem': 'layout', 'game': g, 'own': None, 'again': False})
    return out


_AGAIN = {}                                                  # (checksum of a save, character) -> _again(): it takes most of a second,
                                                             # and one save is read many times
_AGAIN_LOCK = threading.Lock()


def _again(b, inv, s):
    if s['now'] in ('own', 'mixed'):
        return False
    if _preset(inv, s['now']).get('whole'):                  # his recipe is the only way he was ever written; other clothes, or
        return any(not _has(s['kits'].get(k, []), CL.NK.RECORDS['%08x' % k]) for k in (PA.BASE, PA.LOOK2))     # a new tattoo: no fault
    key = hashlib.sha256(b).digest(), inv
    with _AGAIN_LOCK:
        got = _AGAIN.get(key)
    if got is None:
        try:
            got = bool(_edit(b, _wants(b, [{'inv': inv, 'look': s['now'], 'clothes': s['clothes']}]))[1])
        except PlayAsError:
            got = False
        with _AGAIN_LOCK:
            while len(_AGAIN) >= 64:
                del _AGAIN[next(iter(_AGAIN))]
            _AGAIN[key] = got
    return got


def _has(kits, ids):
    return set(ids) <= {k for k, _ in kits}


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
    the save's own text}, 'active', 'last' (the two outfit pointers), 'cache', 'times' (the save's own text), 'sum', and since
    2026-12-14 'more' (_rest_of_it)}; None while another look (or a part of one) is on, or when the entry is not laid out as
    known."""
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

    c = dict(_look(s), who=WHO[inv], game=g, cache=raw(PA.K_HEAD), times=raw(PA.K_TIMERS), more=_rest_of_it(b, t, inv))
    c['sum'] = _sum(c)
    return c


def _text_of(b, sec):
    """The text of another section of the save, or None without one."""
    ents, secs, *_ = money._load(b)
    return next((bytes(x) for e, x in zip(ents, secs) if e[0] == sec), None)


def _row(b, who):
    """The barber's hairstyle row of the character (barber.style_row), or None: none, several, or an inventory laid out
    another way."""
    t = _text_of(b, INV)
    return _style(t, who) if t else None


def _style(t, who):
    """The same from the inventory's text."""
    try:
        return BB.style_row(t, who)[0]
    except (fl.FeatureError, money.SaveError, KeyError, ValueError, IndexError, TypeError):
        return None


def _rest_of_it(b, t, inv):
    """The copy's 'more' (module text, WHAT ELSE IN THE SAVE): 'row', and for Jason 'fields' and 'director', each where the
    save has it in a form that can be put back."""
    who, more = WHO[inv], {}
    row = _row(b, who)
    if row:
        more['row'] = row
    try:
        whole = CL.recipe_copy(t, who, b, []) or {}          # None for Lucia: no recipe of hers
    except (fl.FeatureError, KeyError, ValueError, IndexError, TypeError):
        whole = {}
    return dict(more, **{k: whole[k] for k in ('fields', 'director') if whole.get(k)})


def rest(b, inv, had=None):
    """The same of a save that has another look on: what a look written by an older version, or by another program, left as it
    was; for Jason also 'records' {record: its kits, the save's own text}, the ones that Niko Bellic's recipe replaces whole:
    tattoos and the like are in them (_before_him). had: what was kept of this save before; what the save has now comes over
    it, but while Niko is on, or a part of him, those parts of the save are his."""
    had = had or {}
    try:
        t = _section(b)
        s = _state(t, inv)
    except money.SaveError:
        return had
    if _niko(inv, s['now']):
        return had
    got = {}
    if inv == 1:
        got['records'] = {'%08x' % k: CL._text(s['kits'][k]).decode() for k in s['recs'] if k in _HIS_RECS or k in s['faces']}
        if _part_of_him(inv, s):
            return dict(got, **had)
    return dict(had, **_rest_of_it(b, t, inv), **got)


def _part_of_him(inv, s):
    """Niko Bellic's look is on, or a part of it (only his head gone, say)."""
    return _niko(inv, s['now']) or inv == 1 and s['now'] == 'mixed' and any(x in _HIS_ONLY for k in _HIS_RECS for x, _ in s['kits'][k])


_HIS_RECS = {int(k, 16) for k in CL.NK.RECORDS} - {PA.MAIN}  # the look records his recipe writes whole
_HIS = {x for v in CL.NK.RECORDS.values() for x in v}
_HIS_ONLY = {x for x in CL.NK.RECORDS[CL.NK.COPY] if x in _LOOK_KITS[1]} - {
    x for n, i in _SG if n == 1 and not _preset(n, i).get('whole') for g in CL.GROUPS for x, _ in _preset(n, i)[g]}


def rest_ok(more, inv):
    """A kept rest() is whole: it comes from a file, and what it holds goes into a save."""
    if not isinstance(more, dict) or not more:
        return False
    recs = more.get('records', {})
    try:
        if 'records' in more and (inv != 1 or not recs or any(not HEX.fullmatch(k) or int(k, 16) == PA.MAIN
                                                              or CL._text(_kits({PA.K_KITS: json.loads(v)})) != v.encode() for k, v in recs.items())):
            return False
    except (TypeError, ValueError, AttributeError, PlayAsError):
        return False
    return _more_ok({k: v for k, v in more.items() if k != 'records'}, WHO[inv])


def with_rest(c, b, inv):
    """A copy kept before 2026-12-14 has no 'more'. While a look of an older version is on, the save still has all of it (those
    looks changed nothing but PlayerAppearance): the copy with it; else None."""
    more = {k: v for k, v in rest(b, inv).items() if k != 'records'} if 'more' not in c else {}
    if not more:
        return None
    c = dict({k: v for k, v in c.items() if k != 'sum'}, more=more)
    return dict(c, sum=_sum(c))


def _more_ok(more, who):
    if not isinstance(more, dict) or set(more) - {'row', 'fields', 'director'} or 'row' in more and not CL._row_copy_ok(who, more['row']):
        return False
    rest = {k: v for k, v in more.items() if k != 'row'}
    try:
        return not rest or bool(CL._whole_copy(who, rest))
    except fl.FeatureError:
        return False


def copy_ok(c, inv):
    """The copy is whole and holds only what own() writes: it comes from a file, and what it holds goes into a save."""
    try:
        who = WHO[inv]
        if set(c) - {'more'} != {'who', 'game', 'active', 'last', 'records', 'cache', 'times', 'sum'} or c['who'] != who or c['sum'] != _sum(c) \
                or not _more_ok(c.get('more', {}), who):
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
    """The save b with the section text t (or {section: its text} for more than one)."""
    ents, secs, gaps, head, tail = money._load(b)
    new = False
    for sec, x in (t.items() if isinstance(t, dict) else ((SEC, t),)):
        i = money._sec(ents, sec)
        if secs[i] != x:
            secs[i], new = x, True
    return money._rebuild(head, [list(e) for e in ents], secs, gaps, tail) if new else b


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


def _mine(c, inv, rec=PA.BASE):
    """{group: its kits} of the copy's record rec (her base look where that one has no face): the own face, hair and body. With
    the id 'own' CL.reskin puts all of it back; for another character's look it leaves the own skin marks that are there."""
    base = _kits({PA.K_KITS: json.loads(c['records'].get('%08x' % rec, '[]'))})
    if not any(CL.is_head(WHO[inv], x) for x, _ in base):
        base = _kits({PA.K_KITS: json.loads(c['records']['%08x' % PA.BASE])})
    return dict({g: [x for x in base if CL.group_of(WHO[inv], x[0]) == g] for g in CL.GROUPS}, id='own')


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
    return _write(t, s['li'], todo + _values(t, inv, s['now'], c.get('more', {})))


def _from_copy(inv, c, k, kits, worn):
    """The look record k after Niko Bellic's look, from the copy c of another slot: its own kits there (its base look where it has
    no face there), less the clothes of that slot, and what is in the record now and not his (clothes, a new tattoo). worn: a
    pointer names the record."""
    def of(rec):
        return _kits({PA.K_KITS: json.loads(c['records'].get('%08x' % rec, '[]'))})
    own_ = of(k)
    if not own_ and '%08x' % k in CL.NK.RECORDS and not worn:
        return []                                            # the game keeps it empty there
    if not any(CL.is_head(WHO[inv], x) for x, _ in own_):
        own_ = of(PA.BASE)
    own_ = [x for x in own_ if items.ITEMS.get(int(x[0], 16), {}).get('k') != 'clothing']
    his = {x for x, _ in own_} | set(CL.NK.RECORDS[CL.NK.COPY])
    return own_ + [x for x in kits if x[0] not in his and CL.group_of(WHO[inv], x[0]) is None]


def _values(t, inv, was, more):
    """Niko Bellic's three values back to the kept ones, where the save still has his: the writes for _write."""
    out = []
    for k, (_, tok) in CL.field_spans(t, WHO[inv]).items() if _niko(inv, was) else ():
        v = more.get('fields', {}).get(k)
        if v is not None and tok == CL.RECIPE_FIELDS[k].encode() and tok != v.encode():
            out.append(([k] if k == CL.NK.ARMOUR[0] else [CL.K_RPG, k], v.encode()))
    return out


def _before_him(t, inv, s, recs):
    """Niko Bellic is on, and the look records of this very save from before him were kept (rest): they go back as they were,
    with the look they had, and what was put on since (a tattoo). What comes off then is that look, not his. Clothes put
    into a record since stay, in the place of the kept ones of that kind (a top for a top, a cap for a cap): never two of one."""
    def kind(x):
        x = items.ITEMS.get(int(x[0], 16), {})
        return x.get('cat', '') if x.get('k') == 'clothing' else None
    todo = []
    for k in sorted(_HIS_RECS | set(s['faces'])):
        kits = _kits({PA.K_KITS: json.loads(recs.get('%08x' % k, '[]'))})
        worn = k in (PA._hash(s['ent'][PA.K_ACTIVE]), PA._hash(s['ent'][PA.K_PREF]))
        if k in s['recs'] and k != PA.MAIN and (kits or '%08x' % k in recs and not worn):
            since = [x for x in s['kits'][k] if x[0] not in _HIS and CL.group_of(WHO[inv], x[0]) is None]
            new = {kind(x) for x in since} - {None}
            rest_ = [x for x in kits if kind(x) not in new or x in since]
            have = {x for x, _ in rest_}
            todo.append(_set(s, k, kits and rest_ + [x for x in since if x[0] not in have]))
    return _write(t, s['li'], todo)


def _start(b, t, inv, c=None, more=None):
    """No copy of this save: the face, hair and body the game starts with (Save Garage's 'own' look), or the ones of c, the copy
    of another save of the same game. Her clothes stay. A piece of a look in a record without a face goes out. Niko Bellic's
    recipe took the place of whole records: there the kept ones of this save (_before_him), else c, give the own tattoos and
    the like too. more: the kept rest (_kept)."""
    was = _state(t, inv)
    niko, recs = _part_of_him(inv, was), (more or {}).get('records')
    if niko and recs:
        t = _before_him(t, inv, was, recs)
    t = _charlooks(b, t, inv, 'own')                         # it also puts the outfit worn and the cache right after a look
    s, mine = _state(t, inv), _mine(c, inv) if c else CL.PRESETS[(WHO[inv], 'own')]
    whole = c and niko and not recs
    todo = []
    for k in dict.fromkeys(FIVE + tuple(s['faces'])):
        kits = s['kits'][k]
        if not any(CL.is_head(WHO[inv], x) for x, _ in kits):
            new = [x for x in kits if x[0] not in _LOOK_KITS[inv]]
        elif whole and k != PA.MAIN:
            new = _from_copy(inv, c, k, kits, k in (PA._hash(s['ent'][PA.K_ACTIVE]), PA._hash(s['ent'][PA.K_PREF])))
        else:
            new = _as_own(inv, kits, mine)
        if new != kits:
            todo.append(_set(s, k, new))
    return _write(t, s['li'], todo + _values(t, inv, was['now'], more or {}))


def _wear(t, s):
    """Before a look that needs both pointers on 9d26590d and leaves the clothes: her own outfit, a record of her own that the
    Preferred pointer names, goes into it, so she keeps it. Nothing to do when 9d26590d is her own outfit already or is what
    she has on (the Active pointer names what is on now; where the two differ that is an outfit for a while, a mission's),
    or when the pointer names an empty record or one with a face (a whole look, no outfit)."""
    at = PA._hash(s['ent'][PA.K_PREF])
    if PA.MAIN in (at, PA._hash(s['ent'][PA.K_ACTIVE])) or not s['kits'].get(at) or at in s['faces']:
        return t
    return _write(t, s['li'], [_set(s, PA.MAIN, s['kits'][at])])


def _dress(t, inv, s, outfit):
    """The clothes of a look that no working save shows: into the outfit she wears, every kit at BASE as in the four working
    saves; a piece of the look itself that is in there (one game save has the face in it) stays, her clothes go out."""
    out = [k for k, _ in outfit]
    kits = [(k, st) for k, st in s['kits'][PA.MAIN] if CL.group_of(WHO[inv], k) and k not in out] + [(k, CL.BASE) for k in out]
    slot = b'{"$data":"0x%08x"}' % PA.MAIN
    return _write(t, s['li'], [_set(s, PA.MAIN, kits), ([PA.K_ACTIVE], slot), ([PA.K_PREF], slot)])


def _put_on(b, t, inv, look, clothes):
    """The look on the section t, whose character has the own look or this one."""
    p = _preset(inv, look)
    if look == 'mandy' and clothes:
        return _section(PA.apply(_file(b, t), ['mandy'])[0])     # the writer the owner tested on his PS5, unchanged
    if p.get('whole'):
        s = _state(t, inv)                                   # his recipe names four records; a fifth with Jason's face (filled in a
        also = [k for k in s['faces'] if '%08x' % k not in CL.NK.RECORDS]      # mission) gets the list of the look records too
        t, look_, todo = _charlooks(b, t, inv, p['id']), CL.NK.RECORDS[CL.NK.COPY], []
        for k in [PA.BASE, PA.LOOK2] + also:                 # he is on already: what was put on him since (a tattoo) stays
            more = [x for x in s['kits'][k] if x[0] not in look_ and CL.group_of(WHO[inv], x[0]) is None
                    and (_has(s['kits'][k], look_) or items.ITEMS.get(int(x[0], 16), {}).get('k') == 'tattoo')] if s['now'] == look else []
            if k in also or more:
                todo.append(_set(s, k, [(x, CL.NK.STATE) for x in look_] + more))
        return _write(t, s['li'], todo) if todo else t
    if _known(p):
        if not clothes or not p.get('cw'):
            t = _wear(t, _state(t, inv))
        return _charlooks(b, t, inv, p['id'], list(CL.GROUPS) + (['outfit'] if clothes else []))
    if clothes:                                              # first: charlooks then also writes the cache entry of a piece that
        t = _dress(t, inv, _state(t, inv), _worn_too(inv, look))     # one of the four working saves holds too (Andrea's 335d8185)
    elif p.get('worn'):
        t = _wear(t, _state(t, inv))                         # the look's drawn pieces go into 9d26590d, and that one is worn then
    return _charlooks(b, t, inv, p['id'], list(CL.GROUPS))


def _put_row(t, who, row):
    """The inventory text with the kept hairstyle row back, or t: where another hairstyle is there now it stays."""
    try:
        return BB.put_style(t, who, row)                     # the very same place: nothing was bought since
    except fl.FeatureError:
        pass
    try:
        invs = guns._inventories(t)[1]
        inv, home = invs[guns.NTH[who]], BB._state(invs, who).wardrobe
        size = lambda v: len(v if isinstance(v, list) else v['$data'])                   # noqa: E731
        n, n_items = size(next(iter(inv[guns.LISTS[0]].values()))), size(inv[money.K_ITEMS])
        pos, toks = min(row['pos'], n), list(row['row'])
        # the row names the wardrobe by its place in the list of parents, and the game moves that one between two saves
        toks[list(inv[guns.LISTS[0]]).index(money.K_PARENT)] = str(money._inventory(t, guns.NTH[who])['parents'].index(home))
        return BB.put_style(t, who, dict(row, row=toks, n=n + 1, items=n_items + 1, pos=pos, at=min(row['at'], n_items), entry='%d' % (pos << 4 | 1)))
    except (fl.FeatureError, KeyError, ValueError, IndexError, TypeError, StopIteration):
        return t


def _kept(w):
    """What was kept of the other parts (rest): the copy's, and over another slot's copy what was kept of this very save."""
    more = (w['own'] or {}).get('more', {})
    return dict(w['rest'], **more) if w['here'] else dict(more, **w['rest'])


def _side(b, txt, w, was):
    """The other sections (module text, WHAT ELSE IN THE SAVE) after the look of one character went into txt[SEC]: into txt.
    was: what the save had on before. -> whether a kept hairstyle row could not go back."""
    inv, look, who = w['inv'], w['look'], WHO[w['inv']]
    kept, lost = _kept(w), False

    def text(sec):
        if txt.get(sec) is None:
            txt[sec] = _text_of(b, sec)
        return txt[sec]

    if look != 'own':
        p = _preset(inv, look)
        # every look of Jason's with hair: his bald ones wear Jason's own shaved hair, and the bought hairstyle came back over it
        # (players; Save Garage 1.61.0 leaves the row for those and for the story face)
        if (CL.cuts_style(who, p, list(CL.GROUPS)) or inv == 1 and p['hair']) and not (look == 'mandy' and w['clothes']) and text(INV):
            try:                                             # only the one row that "Back" can put back (no save here has two)
                if BB.style_row(txt[INV], who)[0]:
                    txt[INV] = BB.cut_style(txt[INV], who, CL.look_styles(who, p))[0]
            except (fl.FeatureError, KeyError, ValueError, IndexError, TypeError):
                pass                                         # an inventory laid out another way keeps its row
    elif was != 'own' and kept.get('row') and text(INV):
        s = _state(txt[SEC], inv)                            # this save's own row: as it was, also beside other hair (3 of 635 real
        if w['here'] or 'row' in w['rest'] or CL.wears_row(who, {k: s['kits'][k] for k in s['faces']}, kept['row']['item']):     # saves are so)
            new = _put_row(txt[INV], who, kept['row'])
            lost = new == txt[INV] and not _style(new, who)
            txt[INV] = new
    nk = CL.recipe_of(_preset(inv, look)) if look != 'own' else None
    old = CL.recipe_of(_preset(inv, was)) if was not in ('own', 'mixed', look) else None
    if (nk or old and kept.get('director')) and text(DIRECTOR):
        owner = PA.PEDS[inv]
        try:
            if nk:
                rows = [r.encode() for r in nk.DIRECTOR_ROWS]
                new = CL.director_put(txt[DIRECTOR], owner, rows)
            else:
                d = CL._whole_copy(who, {'director': kept['director']})['director']
                rows, new = [r for _, r in d['rows']], CL.director_back(txt[DIRECTOR], owner, d, old)[0]
        except fl.FeatureError:
            new = txt[DIRECTOR]                              # laid out another way: the rows stay, the look is written
        if new != txt[DIRECTOR] and not CL.director_check(txt[DIRECTOR], new, owner, rows):
            raise PlayAsError('verify_failed')
        txt[DIRECTOR] = new
    for sec in [k for k, v in txt.items() if v is None]:
        del txt[sec]
    return lost


def _one(b, t, w):
    """(new section text, log line or None) for one character's choice. A look's line is there also when the section is as it
    was: the other sections may differ (_edit)."""
    inv, look, copy = w['inv'], w['look'], w['own']
    mine = copy if w['here'] else None                       # this save's own copy: only that one brings everything back
    s = _state(t, inv)
    off = ((lambda: _restore(t, inv, s, mine)) if mine else (lambda: _start(b, t, inv, copy, _kept(w))))
    line = {'what': 'characters', 'who': WHO[inv], 'look': look, 'was': s['now'], 'trial': True}
    if look == 'own':
        if s['now'] == 'own' and (not mine or mark(mine) == mark(_look(s))):
            return t, None                                   # it is on already
        new = off()
        return new, dict(line, name=NAME[inv], clothes=bool(mine), back='copy' if mine else 'part' if copy else 'start') if new != t else None
    clothes = w['clothes'] = _dressed(inv, look, w['clothes'])
    if s['now'] == look and s['clothes'] and not clothes and not mine:
        clothes = w['clothes'] = True                        # her own clothes are not known here (a wardrobe in the game has them):
    new = t                                                  # the look's stay on, and a look of an older version is still repaired
    if s['now'] != 'own' and not (s['now'] == look and clothes >= s['clothes']):
        new = off()                                          # another look (or this one's clothes) comes off first
    out = _put_on(b, new, inv, look, clothes)
    if s['now'] == look and new == t != out and copy:        # written by an older version, which took the own skin marks out: they
        new = _write(t, s['li'], [_set(s, k, _as_own(inv, s['kits'][k], _mine(copy, inv, k))) for k in s['faces']])     # come back first
        out = _put_on(b, new, inv, look, clothes)
    return out, dict(line, name=_NAMES[(inv, look)], clothes=clothes)


_NAMES = {x[:2]: x[3] for x in _TABLE}


def _edit(b, todo):
    """({section: its text}, the log lines, {character: the look before}) with every choice of todo (_wants) written."""
    txt, log, before = {SEC: _section(b)}, [], {}
    for w in todo:
        w, had = dict(w), dict(txt)
        was = before[w['inv']] = _state(txt[SEC], w['inv'])['now']
        txt[SEC], line = _one(b, txt[SEC], w)
        if line and _side(b, txt, w, was):
            line['lost'] = 'hairstyle'
        if line and any((had[k] if k in had else _text_of(b, k)) != v for k, v in txt.items()):
            log.append(line)
    return txt, log, before


def _wants(b, wants):
    """The choices, checked: [{'inv', 'look', 'clothes', 'own' (a whole copy of this very game, or None), 'here'}], one per
    character; 'rest': what was kept of the other parts of this very save (rest), {} without."""
    out = []
    for w in wants:
        if not isinstance(w, dict) or w.get('inv') not in (0, 1) or type(w['inv']) is not int \
                or any(type(w.get(k, True)) is not bool for k in ('clothes', 'here')) or w.get('rest') and not rest_ok(w['rest'], w['inv']):
            raise PlayAsError('unknown')
        look = w.get('look')
        if not isinstance(look, str) or look != 'own' and (w['inv'], look) not in _SG or any(x['inv'] == w['inv'] for x in out):
            raise PlayAsError('unknown')
        g, copy = game(b, w['inv']), w.get('own')
        if not g:
            raise PlayAsError('layout')
        if not copy_ok(copy, w['inv']) or copy['game'] != g:
            copy = None
        out.append({'inv': w['inv'], 'look': look, 'clothes': w.get('clothes', True), 'own': copy, 'here': w.get('here', True),
                    'rest': w.get('rest') or {}})
    return out


_MAY = (PA.K_RECS, PA.K_ACTIVE, PA.K_PREF, PA.K_HEAD, PA.K_TIMERS)       # the parts of an entry a look may change
_NIKO = (CL.NK.ARMOUR[0], CL.K_RPG)                          # ... and the two with Niko Bellic's three values


def _rest(x, y, may=()):
    """Two JSON texts, objects or lists: the same names or places in the same order, and every value outside `may` the same
    bytes, with the same bytes around them."""
    mx, my = je.members(x), je.members(y)
    return [k for k, _ in mx] == [k for k, _ in my] and all(p == q for (k, p), (_, q) in zip(mx, my) if k not in may) \
        and len(x) - sum(len(v) for _, v in mx) == len(y) - sum(len(v) for _, v in my)


def _niko(inv, *looks_):
    return any(x not in ('own', 'mixed') and CL.recipe_of(_preset(inv, x)) for x in looks_)


def _main_rows(invs, inv):
    """(a character's main inventory list as rows, without the hairstyles; how many hairstyle rows it has)"""
    cols = [v if isinstance(v, list) else v['$data'] for v in invs[guns.NTH[WHO[inv]]][guns.LISTS[0]].values()]
    style = {r['pos'] for r in BB._rows(BB._state(invs, WHO[inv]), CL.STYLE_SLOT)}
    return [[c[n] for c in cols] for n in range(len(cols[0])) if n not in style], len(style)


def _check_side(old, new, sec, wants, before):
    """The other sections: only a hairstyle row gone (or back, with the own look), only the director rows of Niko Bellic's look.
    What the code that wrote them checks itself (every column, every number of the list) is not done again here."""
    if sec == DIRECTOR:
        return any(_niko(w['inv'], w['look'], before[w['inv']]) for w in wants)
    if sec != INV:
        return False
    a, z = guns._inventories(old)[1], guns._inventories(new)[1]
    mine = {guns.NTH[WHO[w['inv']]] for w in wants}
    if len(a) != len(z) or any(x != y for n, (x, y) in enumerate(zip(a, z)) if n not in mine):
        return False
    for w in wants:
        (r0, n0), (r1, n1) = _main_rows(a, w['inv']), _main_rows(z, w['inv'])
        if r0 != r1 or not (n1 <= n0 if w['look'] != 'own' else n1 == n0 or (n0, n1) == (0, 1)):
            return False
    return True


def _check(b, out, wants, before):
    """The module text's checks on the finished save."""
    e1, s1, *_ = money._load(b)
    e2, s2, *_ = money._load(out)
    i = money._sec(e1, SEC)
    if [e[0] for e in e1] != [e[0] for e in e2] or any(
            x != y and not _check_side(x, y, e1[k][0], wants, before) for k, (x, y) in enumerate(zip(s1, s2)) if k != i):
        raise PlayAsError('verify_failed')
    old, new = s1[i], s2[i]
    (a0, a1), (z0, z1) = je.find(old, PA._PATH), je.find(new, PA._PATH)
    ents, now = dict(je.members(old[a0:a1])), dict(je.members(new[z0:z1]))
    mine = {}
    for w in wants:
        was, s = _state(old, w['inv']), _state(new, w['inv'])
        dressed = w['look'] != 'own' and _dressed(w['inv'], w['look'], w['clothes'])
        if s['now'] != w['look'] or dressed and not s['clothes'] or (was['li'], was['recs']) != (s['li'], s['recs']):
            raise PlayAsError('verify_failed')               # it must read as asked
        # the look records are in the game's compact text in both (_state), so equal values are equal bytes there
        free = {was['recs'][k] for k in {*FIVE, *was['faces'], *s['faces']}}
        for n, (r, q) in enumerate(zip(was['ent'][PA.K_RECS], s['ent'][PA.K_RECS])):
            if {k: v for k, v in r.items() if k != PA.K_KITS or n not in free} != {k: v for k, v in q.items() if k != PA.K_KITS or n not in free}:
                raise PlayAsError('verify_failed')
        mine[was['li']] = _MAY
        if _niko(w['inv'], w['look'], before[w['inv']]):
            mine[was['li']] += _NIKO
            rpg0, rpg1 = (dict(je.members(x[was['li']])).get(CL.K_RPG) for x in (ents, now))
            if rpg0 != rpg1 and not _rest(rpg0, rpg1, CL.NK.FIELDS):
                raise PlayAsError('verify_failed')
    if old[:a0] != new[:z0] or old[a1:] != new[z1:] or not _rest(old[a0:a1], new[z0:z1], mine) \
            or not all(_rest(ents[li], now[li], may) for li, may in mine.items()):
        raise PlayAsError('verify_failed')                   # the rest of the section keeps its bytes, the other character too


def apply(b, wants):
    """b, [{'inv' (0 Lucia, 1 Jason), 'look' (a look's id, or 'own': the own look back), 'clothes' (with the look's clothes;
    default True), 'own' (the kept copy, own(), or None), 'here' (it is this save slot's own copy; default True. False: of
    another slot, then only its face, hair and body are used), 'rest' (what own_looks.py kept of the other parts of this very
    save, where it has no own copy: rest())}] -> (new bytes, log). One choice per character. A choice that
    is in the save already changes nothing and has no log line; with no line at all the save comes back as it is. A copy that
    is not whole, or of another game, counts as none.
    A log line: {'what': 'characters', 'who', 'look', 'name', 'was', 'clothes', 'trial', and for the own look 'back':
    'copy' | 'part' | 'start' (module text, THE WAY BACK), and 'lost': 'hairstyle' when the kept row could not go back}."""
    todo = _wants(b, wants)
    txt, log, before = _edit(b, todo)
    if not log:
        return b, []
    out = _file(b, txt)
    done = {x['who']: x['clothes'] for x in log}             # a repair can leave the look's clothes on (_one): then they must be
    _check(b, out, [dict(w, clothes=done[WHO[w['inv']]]) for w in todo if WHO[w['inv']] in done], before)
    if _edit(out, todo)[1]:                                  # settled: the same choices again change nothing
        raise PlayAsError('verify_failed')
    return out, log
