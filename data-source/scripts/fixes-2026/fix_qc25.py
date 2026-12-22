"""Realm QC pass 25 (22 Dec 2026): misfiled pieces in India and Sistan, 1530 to 1650.
Usage: python3 fix_qc25.py <site folder> [year,year,...]

FIX-278 1530: pieces of "Ahom, Tripura and hill states" (a north-east India name) lay far from the north-east. The
        Sistan piece joins the Baloch tribes; slivers on the edges of Malwa, Rajputana and Gujarat join those states;
        Berar (north of about 19 N, west of 78.8 E) becomes the Berar Sultanate (the Imad Shahis, 1490-1574), the Gond
        country east of it joins the Gond kingdoms, and Telangana (south of 19 N)
        joins Golkonda.
FIX-279 1600: "Gond kingdoms" covered Berar, Telangana and a piece of Sistan. Berar (west of about 78.8 E, the Wardha
        river, north of 19 N) joins the Mughal Empire (ceded by Ahmadnagar in 1596), Telangana (south of 19 N, west of 81 E) joins
        Golkonda, the Sistan piece goes to the Baloch tribes, and two slivers by Khandesh join the Mughals.
FIX-280 1650: the same Berar and Telangana lines as 1600, and coastal Orissa (east of 84.5 E, south of 22.5 N), Mughal
        since 1592, joins the Mughal Empire.
The Gond lands between about 78.8 and 84 E (Deogarh-Nagpur, Chanda, Garha) stay Gond. All lines are approximate.

Afterwards: python3 scripts/build_realm_index.py, scripts/build-here-tiles.py and scripts/build_content_pages.py."""
import collections, json, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'derive-2026'))
import era_tools as T

SITE = sys.argv[1]
J = lambda p: json.load(open(p, encoding='utf-8'))
ORDER = ['n', 'r', 'k', 'p', 'a', 'b', 'l', 'w', 'a3', 'x', 'c']
EMETA = J(f'{SITE}/data/eras.json')
F = {e['y']: e['f'] for e in EMETA['eras']}
G = EMETA['realms']
SEEN = {}
for f in F.values():
    for r in J(f'{SITE}/eras/{f}.json')['realms']:
        SEEN.setdefault(r['n'], r['g'])
LAT = T.LATR[:, None] * np.ones((1, T.EW))
LON = ((np.arange(T.EW) + 0.5) / T.EW * 360 - 180)[None, :] * np.ones((T.EH, 1))
ALL = np.ones((T.EH, T.EW), bool)




COLOUR = {'Berar Sultanate': '#8a9a5b'}


def gid(name, like=None):
    for i, g in enumerate(G):
        if g['n'] == name: return i
    if name in SEEN: return SEEN[name]
    c = COLOUR.get(name) or (G[like]['c'] if like is not None else '#948a70')
    G.append({'k': name.lower(), 'c': c, 't': 1, 'n': name}); SEEN[name] = len(G) - 1; return SEEN[name]


def realm_of(js, name, like=None):
    for i, r in enumerate(js['realms']):
        if r['n'] == name: return i
    js['realms'].append({'g': gid(name, like), 'n': name}); return len(js['realms']) - 1


OPS = []
def R(fix, old, new, y0, y1, realm=None, k=None):
    OPS.append((fix, 'rename', y0, y1, old, dict(new=new, realm=realm, k=k)))
def S(fix, old, new, y0, y1, mask, realm=None, k=None):
    OPS.append((fix, 'split', y0, y1, old, dict(new=new, mask=mask, realm=realm, k=k)))
def A(fix, old, y0, y1, mask=None):
    OPS.append((fix, 'absorb', y0, y1, old, dict(mask=mask)))

def box(la0, la1, lo0, lo1):
    return (LAT >= la0) & (LAT <= la1) & (LON >= lo0) & (LON <= lo1)

def F_(fix, new, y0, y1, mask):
    """fill: unclaimed land pixels (id 0) inside mask go to the existing realm-piece named new"""
    OPS.append((fix, 'fill', y0, y1, new, dict(new=new, mask=mask)))


def mask_of(year, name):
    js = J(f'{SITE}/eras/{F[year]}.json'); ids = T.read_ids(js)
    return np.isin(ids, [i for i, e in enumerate(js['ents'], 1) if e['n'] == name])
AH, GO = 'Ahom, Tripura and hill states', 'Gond kingdoms'
SIS = box(24.5, 29.0, 60.0, 63.5)
BERAR = (LAT >= 19.0) & (LON < 78.8) & (LON >= 76.0) & (LAT < 22.5)
TEL = (LAT < 19.0) & (LON < 81.0) & (LON >= 76.0) & (LAT >= 16.5)
# FIX-278
S('FIX-278', AH, 'Baloch tribes', 1530, 1530, SIS)
S('FIX-278', AH, 'Malwa Sultanate', 1530, 1530, box(23.9, 25.8, 74.8, 77.4))
S('FIX-278', AH, 'Rajputana', 1530, 1530, box(23.1, 24.9, 73.4, 74.8))
S('FIX-278', AH, 'Gujarat Sultanate', 1530, 1530, box(19.8, 22.0, 72.6, 74.3))
S('FIX-278', AH, 'Berar Sultanate', 1530, 1530, box(19.0, 22.0, 76.0, 78.8))
S('FIX-278', AH, GO, 1530, 1530, box(19.0, 22.0, 78.8, 82.0))
S('FIX-278', AH, 'Golkonda', 1530, 1530, box(16.5, 19.0, 76.0, 82.0))
# FIX-279
S('FIX-279', GO, 'Mughal Empire', 1600, 1600, BERAR)
S('FIX-279', GO, 'Golkonda', 1600, 1600, TEL)
S('FIX-279', GO, 'Baloch tribes', 1600, 1600, SIS)
S('FIX-279', GO, 'Mughal Empire', 1600, 1600, box(19.8, 22.0, 72.6, 74.3))
# FIX-280
S('FIX-280', GO, 'Mughal Empire', 1650, 1650, BERAR)
S('FIX-280', GO, 'Golkonda', 1650, 1650, TEL)
S('FIX-280', GO, 'Mughal Empire', 1650, 1650, (LON >= 84.5) & (LAT < 22.5))

NOTE = {
    'FIX-278': 'Pieces of the north-east hill states were drawn in Sistan, Berar, Telangana and on the edges of Malwa and Gujarat; they now belong to the Baloch tribes, the Berar Sultanate, Golkonda and the states around them. Lines approximate.',
    'FIX-279': 'Berar was ceded to the Mughals in 1596 and Telangana was Golkonda\'s; the Gond kingdoms lay further east. Lines approximate.',
    'FIX-280': 'Berar was Mughal, Telangana was Golkonda\'s, and coastal Orissa had been Mughal since 1592; the Gond kingdoms lay inland. Lines approximate.',
}
NEED_IDS = {'split', 'absorb', 'clear', 'paint', 'fill'}


def ents_named(js, name):
    return [i + 1 for i, e in enumerate(js['ents']) if e.get('a') and e['n'] == name]


def fix_era(y, LAND):
    key = F[y]; p = f'{SITE}/eras/{key}.json'; js = J(p)
    log = collections.Counter(); notes = []
    todo = [op for op in OPS if op[2] <= y <= op[3] and (op[1] == 'paint' or ents_named(js, op[4]))]
    if not todo:
        return None
    ids = orig = None
    ov = J(f'{SITE}/data/ovmain.json'); rows = ov['eras'][key]
    if any(op[1] in NEED_IDS for op in todo):
        same, bad = T.check_roundtrip(js, LAND)
        assert same and all(x[1] == x[2] and x[3] == x[4] for x in bad), f'tracing does not reproduce the {key} map; stop'
        ids = T.read_ids(js); orig = ids.copy()
    for fix, kind, y0, y1, old, o in OPS:
        if not (y0 <= y <= y1): continue
        if kind == 'paint':
            hit = [i for i, e in enumerate(js['ents'], 1) if e.get('a') and e['k'] == 1 and e['n'] != o['new']]
        else:
            hit = ents_named(js, old)
        if not hit: continue
        if kind == 'rename':
            for i in hit:
                e = js['ents'][i - 1]; rn = js['realms'][e['r']]['n'] if e['r'] >= 0 else None
                like = js['realms'][e['r']]['g'] if e['r'] >= 0 else None
                target = o['realm'] or (o['new'] if rn == old or rn is None else None)
                if target: e['r'] = realm_of(js, target, like)
                for e2 in js['ents']:                      # the rest of a realm of that name follows it
                    if e2 is not e and e2['r'] >= 0 and rn == old and js['realms'][e2['r']]['n'] == old and target:
                        e2['r'] = e['r']
                e['n'] = o['new']; e['x'] = 1
                if o['k'] is not None: e['k'] = o['k']
                log[fix] += 1
        elif kind in ('split', 'paint'):
            o = dict(o, realm=o.get('realm'), k=o.get('k'))
            m = np.isin(ids, hit) & o['mask']
            if not m.any(): continue
            src = js['ents'][hit[0] - 1]
            like = js['realms'][src['r']]['g'] if src['r'] >= 0 else None
            ex = [i for i in ents_named(js, o['new']) if i not in hit] or [i for i, e in enumerate(js['ents'], 1) if e['n'] == o['new'] and i not in hit]
            if ex:
                ni = ex[0]
            else:
                js['ents'].append({'n': o['new'], 'r': realm_of(js, o['realm'] or o['new'], like), 'k': src['k'] if o['k'] is None else o['k'],
                                   'p': 1, 'a': 1, 'x': 1})
                ni = len(js['ents'])
                while len(rows) < ni: rows.append(list(rows[int(np.bincount(orig[m]).argmax()) - 1]))
            ids[m] = ni; log[fix + ' px'] += int(m.sum())
        elif kind == 'fill':
            m = (ids == 0) & LAND & o['mask']
            if not m.any(): continue
            ids[m] = hit[0]; log[fix + ' filled px'] += int(m.sum())
            notes.append(NOTE[fix]); continue
        elif kind == 'clear':
            m = np.isin(ids, hit) & (ALL if o['mask'] is None else o['mask'])
            ids[m] = 0; log[fix + ' cleared px'] += int(m.sum())
        elif kind == 'absorb':
            m = np.isin(ids, hit) & (ALL if o['mask'] is None else o['mask'])
            lab, n = ndimage.label(m)
            for c in range(1, n + 1):
                cm = lab == c
                ring = ndimage.binary_dilation(cm) & ~cm & (ids > 0) & ~np.isin(ids, hit)
                if ring.any():
                    ids[cm] = np.bincount(ids[ring]).argmax()
                else:
                    near = ndimage.binary_dilation(cm, iterations=12) & ~cm & (ids > 0) & ~np.isin(ids, hit)
                    if near.any(): ids[cm] = np.bincount(ids[near]).argmax()
                log[fix + ' joined'] += 1
        notes.append(NOTE[fix])
        if ids is not None:                                 # names later ops look up must reflect pixels now
            for i in hit:
                if not (ids == i).any(): js['ents'][i - 1]['a'] = 0
    if ids is not None:
        changed = ids != orig
        touched = set(np.unique(orig[changed]).tolist()) | set(np.unique(ids[changed]).tolist()); touched.discard(0)
        for i in touched:
            e = js['ents'][i - 1]; a, b, l = T.stats(ids, i)
            e['a'] = a
            for k, v in (('b', b), ('l', l)):
                if v is None: e.pop(k, None)
                else: e[k] = v
        js['borders'] = T.borders(ids, LAND)
        js['_png'] = T.write_ids(ids)
        assert (T.read_ids(js) == ids).all()
    open(f'{SITE}/data/ovmain.json', 'w', encoding='utf-8').write(json.dumps(ov, ensure_ascii=True, separators=(',', ':')))
    used = sorted({e['r'] for e in js['ents'] if e['r'] >= 0})
    remap = {r: k for k, r in enumerate(used)}
    js['realms'] = [js['realms'][r] for r in used]
    for e in js['ents']:
        if e['r'] >= 0: e['r'] = remap[e['r']]
    js['ents'] = [{k: e[k] for k in ORDER if k in e} for e in js['ents']]
    js['notes'] += [n for n in dict.fromkeys(notes) if n not in js['notes']]
    open(p, 'w', encoding='utf-8').write(json.dumps(js, ensure_ascii=False, separators=(',', ':')))
    return dict(log)


LAND = T.land_mask(f'{SITE}/eras', list(F.values()))
for y in sorted(y for y in F if len(sys.argv) < 3 or str(y) in sys.argv[2].split(',')):
    r = fix_era(y, LAND)
    if r: print(y, r, flush=True)
for ix in EMETA['eras']:
    js = J(f"{SITE}/eras/{ix['f']}.json")
    ix['c'] = len(js['notes'])
    ix['n'] = sum(1 for e in js['ents'] if e.get('a') and e['k'] == 0)
    ix['m'] = sum(1 for e in js['ents'] if e.get('a') and e['k'] == 1)
open(f'{SITE}/data/eras.json', 'w', encoding='utf-8').write(json.dumps(EMETA, ensure_ascii=True, separators=(',', ':')))
