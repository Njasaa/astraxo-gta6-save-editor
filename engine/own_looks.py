"""The own looks the Characters category keeps on this PC (Trial, 2026-12-11; engine/characters.py writes the looks).

Before another character's look goes into a save, Lucia's or Jason's own look is kept here, so that "Back to Lucia" puts the
very same bytes back, also weeks later, when the save on the PS5 has long had the other look. One small file per save account
and character in the app's data folder (app.DATA / 'own_looks'):

    <account>-<lucia|jason>.json = {"v": 2, "copies": [{"at": <unix time>, "slot": "<the slot's file>",
                                                        "look": characters.own()}, ...]}      the newest last

WHOSE COPY IT IS
  Two saves of one account can hold two different Lucias, and the slot's name does not say which: Save Swap puts a friend's
  game, or another one of the user's own, into the same slot. So a copy also names the game it is of (look['game'],
  characters.game), and only a save of that very game gets it back (find):
    this slot's newest copy of the game       everything comes back, the clothes too ('here')
    else the newest one of another slot       the game was saved into another slot while the look was on: only the face, hair
                                              and body come back, because that save may have clothes this one does not own
    else none                                 the look the game starts with
  No copy takes another one's place: each look that differs stays in the file, up to COPIES (_trim says which go first).

Never sent anywhere: the page gets only the time and the slot (app._characters_view), and a copy that comes from the page is
thrown away (with_copies). A copy holds what the save holds of the look (characters.own), nothing about a person; the file's
name has the account number, as the folders of the saves here have it. The save's backup stays as always: this is a second,
smaller way back.
"""
import json
import os
import re
import time
from pathlib import Path

import characters

COPIES = 40                             # copies kept in one file, 20 to 35 KB each
_SEEN = {}                              # file -> ((time, size), its copies): the page's state asks every second


def _file(folder, account, inv):
    return Path(folder) / ('%s-%s.json' % (re.sub(r'[^0-9A-Za-z_-]', '_', str(account or 'unknown'))[:64], characters.WHO[inv]))


def _save(x):
    return x['slot'], x['look']['game']


def copies(folder, account, inv):
    """[{'at', 'slot', 'look', 'mark' (characters.mark)}] of the whole copies in the file (characters.copy_ok), the newest
    last; [] without a readable file."""
    p = _file(folder, account, inv)
    try:
        st = p.stat()
        key = (st.st_mtime_ns, st.st_size)
        if p not in _SEEN or _SEEN[p][0] != key:
            d = json.loads(p.read_text('utf-8'))
            _SEEN[p] = (key, [{'at': x['at'], 'slot': x['slot'], 'look': x['look'], 'mark': characters.mark(x['look'])} for x in d['copies']
                              if type(x['at']) is int and isinstance(x['slot'], str) and characters.copy_ok(x['look'], inv)])
        return _SEEN[p][1]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return []


def find(folder, account, slot, inv, game):
    """The copy for the save of this game (characters.game) in this slot: {'slot' (whose it is), 'at', 'look', 'mark', 'here'
    (it is this slot's own)}: its own newest, else the newest of another slot; None without one of this game."""
    got = [x for x in copies(folder, account, inv) if x['look']['game'] == game]
    mine = [x for x in got if x['slot'] == slot]
    return dict((mine or got)[-1], here=bool(mine)) if got else None


def with_copies(folder, account, slot, raw, changes):
    """(the changes with the kept copy in each 'characters' change: 'own' and 'here', [(inv, own look)] to keep before the new
    save is made). raw is the save the edit starts from: its own look is taken only while no other look is on."""
    out, new = [], []
    for c in changes:
        if isinstance(c, dict) and c.get('src') == 'characters':
            c = {k: v for k, v in c.items() if k not in ('own', 'here')}
            inv = c.get('inv')
            if type(inv) is int and inv in (0, 1):
                mine = characters.own(raw, inv) if c.get('look') != 'own' else None
                if mine:
                    new.append((inv, mine))
                kept = find(folder, account, slot, inv, characters.game(raw, inv))
                if kept:
                    c.update(own=kept['look'], here=kept['here'])
        out.append(c)
    return out, new


def _but_times(look):
    """What makes a copy another one: everything but the times, which the game moves on by itself."""
    return {k: v for k, v in look.items() if k not in ('times', 'sum')}


def _trim(both):
    """At most COPIES: the oldest one that has a newer one of the same save (slot and game) goes first, then the oldest."""
    while len(both) > COPIES:
        saves = [_save(x) for x in both]
        del both[next((i for i, s in enumerate(saves) if s in saves[i + 1:]), 0)]
    return both


def keep(folder, account, slot, new, now=None):
    """Write the copies of with_copies for this slot, each file in one go (a new file, then it takes the old one's place),
    and read them again. OSError when that did not work: then no look goes into the save."""
    for inv, look in new:
        old = copies(folder, account, inv)
        mine = {'at': int(time.time() if now is None else now), 'slot': slot, 'look': look}
        if [x['look'] for x in old if _save(x) == _save(mine)][-1:] == [look]:
            continue                                         # the same look is kept already
        both = [{k: x[k] for k in mine} for x in old if _save(x) != _save(mine) or _but_times(x['look']) != _but_times(look)]
        p = _file(folder, account, inv)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + '.tmp')
        tmp.write_text(json.dumps({'v': 2, 'copies': _trim(both + [mine])}), 'utf-8')
        os.replace(tmp, p)
        if [x['look'] for x in copies(folder, account, inv)][-1:] != [look]:
            raise OSError('the kept look does not read back')
