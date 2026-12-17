# Astra XO. GPL-3.0.
"""Homes (neon_properties.HOMES): the story's safehouses, listed and given one at a time once the story is finished. On a
small made-up save (no real save needed): the rows a home gets, what is refused, and that garages stay as they were.
Run: python engine/test_homes.py"""
import json, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import money
import neon_properties as P
import timemachine
from sgx import garagedata

PASS, FAIL = [], []
def check(ok, name, detail=''):
    (PASS if ok else FAIL).append(name)
    print('PASS' if ok else 'FAIL', name, '' if ok else detail)

def refused(code, b, ids):
    try:
        P.apply(b, ids)
    except P.PropertyError as e:
        return str(e) == code
    return False

M32, PREFIX = 0xffffffff, 0x1234
guid = lambda n: PREFIX << 32 | n
def save(props=()):
    """A save with the property storage and the given (id, containers) under it, as the game writes them."""
    rows, parents = [(guid(1), 0, P.PROPERTY_STORAGE, 1)], [guid(99)]
    def add(g, parent, item, slot):
        if parent not in parents:
            parents.append(parent)
        rows.append((g, parents.index(parent), item, slot))
    n = 10
    for pid, conts in props:
        add(guid(n), guid(1), pid, P.S_PROPERTY)
        for j, (c, cslot, g) in enumerate(conts):
            add(guid(n + 1 + 2 * j), guid(n), c, cslot); add(guid(n + 2 + 2 * j), guid(n + 1 + 2 * j), g, P.S_GARAGE)
        n += 10
    d = lambda x: {'$type': 'a', '$data': list(x)}
    cols = [money.K_GUID, money.K_PARENT, money.K_ITEM, money.K_SLOT]
    inv = lambda rs, ps: {money.K_MAIN: dict({k: d(r[i] for r in rs) for i, k in enumerate(cols)}, **{money.K_QTY: d(1 for _ in rs), money.K_FLAG: d(False for _ in rs)}),
                          money.K_ITEMS: d(k << 4 | 1 for k in range(len(rs))), money.K_PARENTS: d(ps)}
    stat = lambda owned: {money.T_BASE: d([P.PROPERTIES_OWNED]), money.T_QUAL: d([0]), money.T_OWNER: d([money.STORY]),
                          money.G_INT32: {money.K_ST_BASE: d([0]), money.K_ST_QUAL: d([0]), money.K_ST_OWNER: d([0]), money.K_ST_VAL: d([owned])}}
    sec = lambda h, body: (h, json.dumps({money.CODE: {'$0x%08x' % h: body}}, separators=(',', ':')).encode())
    secs = [sec(money.SEC_INV, {'$0x789bdd41': [inv(rows, parents), inv([(guid(500), 0, 5, 5)], [guid(501)])]}), sec(money.SEC_STAT, stat(len(props)))]
    head = b'JSAV' + struct.pack('<III', 0, len(secs), 0) + b'\0' * 20 * len(secs) + b'{"a":['
    return money._rebuild(head, [[h, 0, 0, 0, 0] for h, _ in secs], [s for _, s in secs], [b','] * (len(secs) - 1), money.TAIL)

PENT, MOTEL, GARAGE = '01c675fb', '2bfc1c7d', '3ce76600'
real = timemachine.story
try:
    # the layouts are the ones Save Garage read in game-written saves
    sg = {p[0]: [c[:2] + (c[3],) for c in p[5]] for p in garagedata.PROPERTIES if p[1] == 'safehouse'}
    check({k: list(v[1]) for k, v in P.HOMES.items()} == sg, 'every safehouse of garagedata, with its own layout')
    check(not set(P.HOMES) & set(P.GARAGES), 'no home is a garage too')

    b = save([(0x85e736e9, P.HOMES[0x85e736e9][1])])
    timemachine.story = lambda _: {'done': set(), 'chapter': 3, 'next': 'ft_amuco'}
    r = P.read(b)
    check(r['state'] == 'ok' and [h['id'] for h in r['homes'] if h['owned']] == ['85e736e9'], "Jason's safehouse is read as owned", r)
    check(all(h.get('wait') for h in r['homes'] if not h['owned']) and refused('story_first', b, [PENT]), 'mid-story: every other home waits and is refused')
    timemachine.story = lambda _: None
    check(all(h.get('wait') for h in P.read(b)['homes'] if not h['owned']) and refused('story_first', b, [PENT]), 'a story that does not read: refused too')
    check(len(P.apply(b, [GARAGE])[1]) == 2, 'a garage can still be given mid-story')

    timemachine.story = lambda _: {'done': set(), 'chapter': 5, 'next': None}
    r = P.read(b)
    check(not any(h.get('wait') for h in r['homes']) and r['owned'] == 0 and len(r['garages']) == len(P.GARAGES), 'story finished: homes open, garages counted as before')
    check('5c9c70e7' not in [h['id'] for h in r['homes']] and refused('unknown', b, ['5c9c70e7']), 'the home without a name is not offered')
    check(refused('one_home', b, [PENT, MOTEL]), 'two homes at once are refused')
    check(P.apply(b, ['85e736e9']) == (b, []), 'an owned home is skipped, nothing written')

    out, log = P.apply(b, [PENT])
    ents, secs, *_ = money._load(out)
    i0 = money._invs(money._load(b)[1][0]); i1 = money._invs(secs[0])
    m0, m1, par = money._rows(i0[0], money.K_MAIN), money._rows(i1[0], money.K_MAIN), money._data(i1[0][money.K_PARENTS])
    new = m1[len(m0):]
    tree = [(x[money.K_ITEM] & M32, x[money.K_SLOT] & M32, par[x[money.K_PARENT]]) for x in new]
    g = new[0][money.K_GUID]
    want = [(0x01c675fb, P.S_PROPERTY, guid(1))]
    for j, (c, cslot, gi) in enumerate(P.HOMES[0x01c675fb][1]):
        want += [(c, cslot, g), (gi, P.S_GARAGE, g + 1 + 2 * j)]
    check(m1[:len(m0)] == m0 and i1[1] == i0[1], "the old rows and Jason's inventory are unchanged")
    check(tree == want and [x[money.K_GUID] for x in new] == [g + k for k in range(5)], 'the penthouse gets the five rows the game writes', (tree, want))
    check(secs[1] == money._load(b)[1][1] and [x['what'] for x in log] == ['property'], 'propertiesowned does not count a home')
    check([h['id'] for h in P.read(out)['homes'] if h['owned']] == ['85e736e9', PENT] and P.apply(out, [PENT]) == (out, []), 'it reads back as owned; a second time changes nothing')
    both, log = P.apply(b, [PENT, GARAGE])
    val = money._stat_table(money._load(both)[1][1])[(money.G_INT32, P.PROPERTIES_OWNED, 0, money.STORY)][1]
    check(val == 2 and P.read(both)['owned'] == 1, 'a garage with a home: only the garage is counted', val)

    row = money.property_items(b)[0]
    check([h['id'] for h in row['homes']] == [h['id'] for h in P.read(b)['homes']] and row['max'] == len(P.GARAGES) - 1, "the editor's row lists the homes and still counts garages only")
finally:
    timemachine.story = real
print('%d passed, %d failed' % (len(PASS), len(FAIL)))
sys.exit(1 if FAIL else 0)
