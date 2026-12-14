# Contains material adapted from Save Garage: Copyright (C) 2026 NotHGM (Save Garage, GPL-3.0, with the
# additional terms in NOTICE-SaveGarage), https://github.com/NotHGM/save-garage
# Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)
# Modified by Astra XO (JazzBuzz), 2026-12. This is a modified version, not the official Save Garage;
# NotHGM does not make, check or support it. See NOTICE.md.
# From Save Garage 1.61.0, engine/garage.py BULLETPROOF (issue #370; pull request #397 by LeeXDA21, with #395 by RH-J3).
"""Bulletproof cars (Trial, 2026-12-14; the owner: "add this from save garage the bulletproof for the cars!", "credit him").

The game's own armour parts are words of a car's record, as every part is. Each kind has grades:
  glass  cmn_windows_statmod_bulletproof_01      b8f23806  on the Windsor Drop, Landstalker XL, '92 Patriot, Stallion ...
  tyres  cmn_tyre_armour_statmod_bulletproof_01  814a5969  run-flats, on the same cars and the Tsunami Zorrusso
                                          ..._02  701436fd
  body   cmn_body_armour_statmod_bulletproof_01  cdfb47ab  the factory armour of the Windsor Drop: bullets go through
                                          ..._02  db37e224  bullets go through as well (not tried alone)
                                          ..._03  f9951ee2  the one that stops bullets
                                          ..._04  06f8b9a9  Beast Chino, Ridgway; does not stop bullets by itself
What players tested (not this editor, and not the owner's PS5 yet):
  RH-J3, Xbox Series X: glass 01 + tyres 01 + body 03 on 16 cars, also after a save, a reload, dying and calling the car.
  LeeXDA21, PS5: all five (both tyre grades, body 03 and 04) on an Itali RSX, a Zorrusso and a Thrax, also after a reload;
  on that Zorrusso one grade of each was not enough. Hence two levels here: 1 the three parts, 2 all five.
  A shot window cannot be closed again once it is opened, and a hard crash still throws people out of the windscreen.

put(words, level, factory): the same list with the armour of that level, every other word where it was. Nothing the car
has from the factory is taken off (RH-J3's rule): level 0 goes back to the factory's armour, a lower body grade that
level 1 or 2 replaced included."""
GLASS = 0xb8f23806
TYRES = (0x814a5969, 0x701436fd)
BODY = (0xf9951ee2, 0x06f8b9a9)
LOW = (0xcdfb47ab, 0xdb37e224)
WORDS = frozenset((GLASS,) + TYRES + BODY + LOW)
MAX = (GLASS,) + TYRES + BODY
LEVELS = (0, 1, 2)


def words(parts):
    """The armour words of a parts list, in its order."""
    return [p & 0xffffffff for p in parts or () if (p & 0xffffffff) in WORDS]


def ok(parts):
    """True when the armour in `parts` is of a shape the game or this module writes: no word twice, at most one lower body
    grade, and both tyre grades only with all five parts."""
    ws = words(parts)
    return len(ws) == len(set(ws)) and sum(w in LOW for w in ws) < 2 and (
        set(MAX) <= set(ws) or sum(w in TYRES for w in ws) < 2)


def read(parts):
    """{'glass', 'tyres', 'body' (one that stops bullets), 'weak' (a body grade that does not), 'level' (0, 1, 2), 'ok'}.
    level 1: all three kinds stop bullets; 2: all five parts; 0: anything less."""
    ws = set(words(parts))
    g, t, b = GLASS in ws, any(w in ws for w in TYRES), BODY[0] in ws
    return {'glass': g, 'tyres': t, 'body': b, 'weak': not b and bool(ws & set(LOW + BODY[1:])),
            'level': 2 if set(MAX) <= ws else 1 if g and t and b else 0, 'ok': ok(parts)}


def put(parts, level, factory=()):
    """`parts` with the armour of `level` (see above); `factory`: the armour words the car's own build has. None when the
    level is not one of LEVELS or the list's armour is of no known shape (ok)."""
    if type(level) is not int or level not in LEVELS or not ok(parts):
        return None
    own = set(words(factory))
    out = [p & 0xffffffff for p in parts]
    if level == 0:
        low = next((w for w in LOW if w in own), None) if not any(w in LOW for w in out) else None
        back = low is not None and BODY[0] in out and BODY[0] not in own
        return [low if back and w == BODY[0] else w for w in out
                if w not in WORDS or w in own or back and w == BODY[0]]
    if BODY[0] not in out:                              # body 03 stands where the lower grade stood
        at = next((i for i, w in enumerate(out) if w in LOW), None)
        if at is not None:
            out[at] = BODY[0]
    out = [w for w in out if w not in LOW]
    if level == 1 and set(MAX) <= set(out):             # from all five back to three: the second tyre grade goes (the one
        last = [w for w in out if w in TYRES][-1]       # put later), and body 04 unless the car came with it
        second = next((w for w in TYRES if w not in own), last) if own & set(TYRES) else last
        out = [w for w in out if w != second and (w != BODY[1] or w in own)]
    have = read(out)
    for kind, w in (('glass', GLASS), ('tyres', TYRES[0]), ('body', BODY[0])):
        if not have[kind]:
            out.append(w)
    if level == 2:
        out += [w for w in MAX if w not in out]
    return out
