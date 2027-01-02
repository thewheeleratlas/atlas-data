"""Realm QC pass 33 (2 Jan 2027): Russia's borders, 1650-1800.
Usage: python3 fix_qc33.py <site folder> [year,year,...]

FIX-297 1783, 1800: the Kazakh Khanate was drawn across the South Caucasus and the Russian Empire across the whole North
        Caucasus and western Georgia. Georgia becomes the Kingdom of Kartli-Kakheti (a Russian protectorate from 1783,
        annexed 1801) and the Kingdom of Imereti (annexed 1810); the khanates of the rest of the South Caucasus join
        Persia; the mountains south of the Kuban and the Terek go back to the Caucasian highland peoples.
FIX-298 1783, 1800: the Kazakh Khanate also covered the Turkmen lands east of the Caspian down to Iran. Using the 1815
        map, that land becomes Turkmen tribes, Persia or the Khanate of Khiva.
FIX-299 1650, 1715, 1783: Pskov was drawn as Swedish in 1650 and 1715 (the Swedish siege of 1615 failed); by 1715 Peter
        the Great held Ingria, St Petersburg, Narva, Estonia, Livonia with Riga, and Vyborg (1703-1710); and Riga was drawn
        as Polish and the Estonian islands as Finnic tribes in 1783. Using the 1700 and 1750 maps, that land joins Russia. Finland, occupied 1714-21, stays Swedish.
FIX-300 1700, 1750-1800: Nerchinsk (Russian from 1658, kept by the Treaty of Nerchinsk in 1689) was native land in 1700;
        using the 1715 map it joins the Tsardom. Omsk, a Russian fort from 1716 on the Irtysh line, was Kazakh or Dzungar;
        the land north of 54.3 N between 68 and 78 E joins the Russian Empire. Lines approximate.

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




COLOUR = {'Kingdom of Kartli-Kakheti': '#9c3f5a', 'Kingdom of Imereti': '#7a5a9a'}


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
_E = json.load(open(os.path.join(SITE, 'data', 'eras.json'))); _F = {e['y']: e['f'] for e in _E['eras']}
def _tmpl(y):
    j = json.load(open(os.path.join(SITE, 'eras', _F[y] + '.json'))); return j, T.read_ids(j)
_j17, _i17 = _tmpl(1700); _j1715, _i1715 = _tmpl(1715); _j175, _i175 = _tmpl(1750); _j1815, _i1815 = _tmpl(1815)   # read before any change
def WAS(j, i, n): return np.isin(i, [k for k, e in enumerate(j['ents'], 1) if e['n'] == n])
RU, TS, KZ, HL = 'Russian Empire', 'Tsardom of Russia', 'Kazakh Khanate (three juzes)', 'Caucasian highland peoples'
KK, IM = 'Kingdom of Kartli-Kakheti', 'Kingdom of Imereti'
SOUTH = LAT < 43.4 - (LON - 40.0) * 0.25                    # south of the main Caucasus ridge, roughly
CAU = box(38.0, 44.0, 39.0, 50.6)                           # west of the Caspian
GEO = SOUTH & box(40.9, 43.4, 41.5, 46.6)
# FIX-297
S('FIX-297', RU, KK, 1783, 1800, GEO & (LON >= 43.5))
S('FIX-297', RU, IM, 1783, 1800, GEO & (LON < 43.5))
KT = np.interp(LON, [36.5, 38.5, 41.5, 49.5], [44.9, 44.9, 43.6, 43.6])   # the Kuban and Terek line, roughly
S('FIX-297', RU, HL, 1783, 1800, box(40.0, 45.0, 36.5, 49.5) & (LAT < KT))
S('FIX-297', KZ, KK, 1783, 1800, CAU & GEO & (LON >= 43.5))
S('FIX-297', KZ, IM, 1783, 1800, CAU & GEO & (LON < 43.5))
S('FIX-297', KZ, HL, 1783, 1800, CAU & ~SOUTH & ~((LON >= 47.8) & (LAT < 42.6)))
S('FIX-297', KZ, 'Persia', 1783, 1800, CAU)
# FIX-298
E45 = (LAT < 45.0) & (LON >= 50.0) & (LON < 70.0)
S('FIX-298', KZ, 'Turkmen tribes', 1783, 1800, E45 & WAS(_j1815, _i1815, 'Turkmen tribes'), k=1)
S('FIX-298', KZ, 'Persia', 1783, 1800, E45 & WAS(_j1815, _i1815, 'Persia'))
S('FIX-298', KZ, 'Khanate of Khiva', 1783, 1800, E45 & WAS(_j1815, _i1815, 'Khanate of Khiva'))
# FIX-299
S('FIX-299', 'Sweden', TS, 1650, 1650, WAS(_j17, _i17, TS))
S('FIX-299', 'Sweden', TS, 1715, 1715, WAS(_j175, _i175, RU) & ~((LAT > 60.3) & (LON < 27.8)))
S('FIX-299', 'Polish\u2013Lithuanian Commonwealth', RU, 1783, 1783, WAS(_j175, _i175, RU))
S('FIX-299', 'Finnic tribes', RU, 1783, 1783, box(57.5, 59.5, 21.0, 24.5))           # Saaremaa and Hiiumaa, Russian since 1710
# FIX-300
S('FIX-300', 'Buryat and Evenk peoples', TS, 1700, 1700, WAS(_j1715, _i1715, TS))
OMSK = box(54.3, 58.0, 68.0, 78.0)
S('FIX-300', 'Dzungar Khanate', RU, 1750, 1750, OMSK)
S('FIX-300', KZ, RU, 1783, 1800, OMSK)

NOTE = {
    'FIX-297': 'Georgia was the kingdoms of Kartli-Kakheti (a Russian protectorate from 1783, annexed 1801) and Imereti (annexed 1810); the khanates of the rest of the South Caucasus looked to Persia, and the mountain peoples of the North Caucasus were not yet under Russian rule. Lines approximate.',
    'FIX-298': 'The land east of the Caspian belonged to Turkmen tribes, Khiva and Persia, not the Kazakhs. Lines approximate.',
    'FIX-299': 'Pskov was never Swedish, and Peter the Great took Ingria, Estonia and Livonia, with Riga, from Sweden in 1703-1710. Lines approximate.',
    'FIX-300': 'Nerchinsk was Russian from 1658, and Omsk was a Russian fort on the Irtysh from 1716. Lines approximate.',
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
