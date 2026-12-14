"""Hair pictures (2026-12-14, Trial): engine/rims/hair.json names every picture with its sha256 (Game8's list of all
hairstyles, on the terms of its tattoo pictures); each file is there, a real WebP of its bytes, named by a barber's style or
beard of Save Garage's Barber; /pic/h takes only 8 hex; /api/barber gives a barber's style its picture and credit, never a
story look; the link opens Game8's hairstyles page only; both builds carry the files. No save, PS5 or network needed."""
import hashlib, json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import app
from sgx import barber as B

ok = bad = 0
def check(c, what, detail=''):
    global ok, bad
    if c: ok += 1; print('PASS', what)
    else: bad += 1; print('FAIL', what, detail)

d = json.load(open(os.path.join(here, 'rims', 'hair.json'), encoding='utf-8'))
pics = d['pics']
check('game8.co' in d['source']['page'] and 'Game8' in d['source']['site'] and d['source'].get('permission'), 'hair.json names Game8, its page and the permission')
barber = {x['id'] for o in B.OFFER.values() for k in ('style', 'beard') for x in o.get(k, []) if x['source'] == 'barber'}
check(len(pics) == 203 and set(pics) <= barber, 'hair.json: 203 pictures, each named by a barber\'s style or beard (no story look)', (len(pics), sorted(set(pics) - barber)[:5]))
folder = os.path.join(here, 'rims', 'hair')
check(set(os.listdir(folder)) == {f + '.webp' for f in pics} | {'CREDITS.txt'}, 'the folder holds exactly the pictures hair.json names, and CREDITS.txt')
wrong = [k for k, h in pics.items() if hashlib.sha256(open(os.path.join(folder, k + '.webp'), 'rb').read()).hexdigest() != h]
check(not wrong, 'every picture\'s bytes are the ones hair.json pins (sha256)', wrong[:5])
heads = [k for k in pics if (lambda b: not (b[:4] == b'RIFF' and b[8:12] == b'WEBP' and 200 < len(b) < 65536))(open(os.path.join(folder, k + '.webp'), 'rb').read())]
check(not heads, 'every picture is a WebP of 0.2 to 64 KB', heads[:5])
credits = open(os.path.join(folder, 'CREDITS.txt'), encoding='utf-8').read()
check('"via Game8.co"' in credits and 'NOT covered by this project\'s GPL' in credits and '640779' in credits, 'CREDITS.txt: Game8\'s page, its terms ("via Game8.co" on each picture) and that the pictures are not GPL')
check(app.credit_url('h', 'game8') == 'https://game8.co/games/GTA-6/archives/640779' and app.credit_url('h', 'x') is None and app.credit_url('h', None) is None,
      'the Hair editor\'s link opens Game8\'s hairstyles page, and only that (Game8\'s terms)')
check(app.hair_pics() == pics, 'app.hair_pics() loads the same pictures')
same = d['same']
story = {x['id']: w for w, o in B.OFFER.items() for k in ('style', 'beard') for x in o.get(k, []) if x['source'] != 'barber'}
owner = {x['id']: w for w, o in B.OFFER.items() for k in ('style', 'beard') for x in o.get(k, []) if x['source'] == 'barber'}
check(len(same) == 18 and all(k in story and v in pics and owner.get(v) == story[k] for k, v in same.items()) and app.hair_same() == same,
      'hair.json same: 18 story looks, each to a barber style of the same character that has a picture', same)
from sgx.featurelib import joaat
from sgx import storyhair as SH
import re as _re
model = {i: _re.sub(r'^(player_story000_0[01]_|cs_jason_|cs_lucia_)', '', _re.sub(r'\s*\(.*\)$', '', m).strip()) for i, _, m, _ in SH.STYLES + SH.JASON_STYLES + SH.BEARDS + tuple((i, n, m, 0) for i, n, m, _ in SH.NPC_STYLES)}
check(all('%08x' % joaat('groom_s01_%s_000' % model[k]) == v for k, v in same.items()),
      'hair.json same: each barber style is the plain one (_000) of that story look\'s own hair model (checked again here)', [k for k, v in same.items() if '%08x' % joaat('groom_s01_%s_000' % model[k]) != v])
check(app.HAIR_ROUTE.fullmatch('/pic/h/1db87671.webp') and not app.HAIR_ROUTE.fullmatch('/pic/h/../x.webp')
      and not app.HAIR_ROUTE.fullmatch('/pic/h/1DB87671.webp') and not app.HAIR_ROUTE.fullmatch('/pic/h/1db876710.webp'), 'the route takes only 8 lower-case hex')

some = next(iter(pics))
fake = {'offer': {'jason': {'style': [{'id': some, 'source': 'barber'}], 'beard': [{'id': 'dd236196', 'source': 'story'}]}}, 'characters': []}
r = app._barber_pics(fake)
a, z = r['offer']['jason']['style'][0], r['offer']['jason']['beard'][0]
check(a.get('pic') == some and a.get('credit') == 'via Game8.co', '/api/barber: a barber\'s style with a picture gets pic and the credit "via Game8.co"', a)
check('pic' not in z and 'credit' not in z, '/api/barber: a story look gets no picture', z)
check('pic' not in fake['offer']['jason']['style'][0], '/api/barber: Save Garage\'s own offer is left as it is (a copy gets the pictures)')
fh = {'offer': {'jason': {'style': [{'id': '7d4f9f5e', 'name': 'Faux Hawk', 'source': 'barber'}, {'id': 'f9b3548c', 'name': 'Faux hawk', 'source': 'story'}]},
               'lucia': {'style': [{'id': 'f9b3548c', 'name': 'x', 'source': 'story'}]}}}
s1, s2 = app._barber_pics(fh)['offer']['jason']['style']
check(s2.get('pic') == '7d4f9f5e' and s2.get('picOf') == 'Faux Hawk' and s2.get('credit') == 'via Game8.co' and 'picOf' not in s1,
      '/api/barber: Jason\'s story Faux hawk shows the barber\'s Faux Hawk picture, and says so (picOf)', s2)
check('pic' not in app._barber_pics(fh)['offer']['lucia']['style'][0], '/api/barber: never another character\'s barber picture')

root = os.path.dirname(here)
ps1 = open(os.path.join(root, 'update_app.ps1'), encoding='utf-8').read()
unix = open(os.path.join(root, 'tools', 'build_unix.sh'), encoding='utf-8').read()
check(all(x in ps1 for x in ('engine\\rims\\hair.json;engine\\rims', 'engine\\rims\\hair\\CREDITS.txt;engine\\rims\\hair', 'engine\\rims\\hair\\*.webp;engine\\rims\\hair'))
      and all(x in unix for x in ('engine/rims/hair.json:engine/rims', 'engine/rims/hair/CREDITS.txt:engine/rims/hair', 'engine/rims/hair/*.webp:engine/rims/hair')),
      'the Windows and the Mac/Linux builds carry hair.json, CREDITS.txt and the pictures')

print('%d passed, %d failed' % (ok, bad))
sys.exit(1 if bad else 0)
