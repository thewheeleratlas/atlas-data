"""Derive the 1942 map, the Axis at its height, from the 1938 map.
Usage: python3 make_1942.py <site folder>     (writes <site>/eras/1942.json and updates <site>/data/*.json)

The map shows the world in October 1942, before the Allied landings in North Africa (8 November), the occupation of
Vichy France (11 November) and the encirclement at Stalingrad (19 November). Changes from 1938, all lines approximate:

Europe
  - Germany: the Protectorate of Bohemia and Moravia; all of prewar Poland (the annexed western provinces, the General
    Government and the eastern lands, drawn as one); Reichskommissariat Ostland (the Baltic states and Belarus);
    Reichskommissariat Ukraine; the military zone of occupied Soviet Russia up to the front of autumn 1942 (Leningrad,
    the Rzhev salient, Voronezh, the Don, Stalingrad, the Kalmyk steppe and the northern Caucasus); Luxembourg and
    Alsace-Lorraine annexed; occupied northern and western France, Belgium, the Netherlands, Denmark and Norway;
    occupied Serbia.
  - Vichy France keeps the unoccupied south of France (and the empire, under the realm France).
  - Italy: Albania (from 1939) with Kosovo and western Macedonia, the Governorate of Dalmatia, the Province of Ljubljana,
    Montenegro, most of occupied Greece, and Axis-held western Egypt up to El Alamein. Italian East Africa was lost in
    1941: Ethiopia is independent again, Eritrea and Italian Somaliland are under British administration.
  - The Independent State of Croatia (Croatia and Bosnia); Slovakia; Hungary with Carpathian Ruthenia, northern
    Transylvania and the Bačka; Romania with Transnistria but without northern Transylvania and southern Dobruja;
    Bulgaria with southern Dobruja, most of Vardar Macedonia and Greek Thrace and eastern Macedonia; Finland with
    occupied East Karelia.
Asia and the Pacific
  - Japan: Burma, Malaya, Singapore, British Borneo and Brunei, the Dutch East Indies and Timor, the Philippines, Hong
    Kong, Guam, the Gilbert Islands, French Indochina (occupied, still run by Vichy officials), the north coast of New
    Guinea, New Britain, New Ireland, Bougainville and the northern Solomons, and more of China (Hainan, Nanchang and
    Yichang).
  - Thailand (Siam renamed in 1939) with the parts of Laos and Cambodia it took in 1941.
Everything else is the 1938 map's. The faith, culture and development layers are the 1938 map's (ASSET_ALIAS in
atlas.js). Borders, areas and labels are re-traced with era_tools.py. Run from data-source/scripts/derive-2026/."""
import os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import era_tools as T, cold_war as C

SITE = sys.argv[1]
D = T.Derive(SITE, '1938')
j26, i26 = C.era_ids(SITE, '2026')
j45, i45 = C.era_ids(SITE, '1945')
LAT = T.LATR[:, None] * np.ones((1, T.EW))
LON = ((np.arange(T.EW) + 0.5) / T.EW * 360 - 180)[None, :] * np.ones((T.EH, 1))
M26 = lambda n: C.ent_mask(j26, i26, n)
P = T.geo_mask
R = D.realm
n = {}


def own(*names):
    return np.isin(D.ids, [D.ent(x) for x in names])


def fill(name, realm, mask, kind=0):
    """Unclaimed land pixels inside mask go to entity name (created if new)."""
    m = mask & (D.ids == 0) & D.LAND
    if not m.any():
        return 0
    try: i = D.ent(name)
    except AssertionError:
        D.js['ents'].append({'n': name, 'r': realm, 'k': kind, 'p': 1, 'a': 0, 'x': 1}); i = len(D.js['ents'])
    D.ids[m] = i; D.touched.add(i)
    return int(m.sum())


def absorb(old, into):
    """Pixels still held by entity old go to the nearest of the entities into."""
    o = D.ent(old); m = D.ids == o
    if not m.any(): return 0
    cand = np.isin(D.ids, [D.ent(x) for x in into])
    _, (iy, ix) = ndimage.distance_transform_edt(~cand, return_indices=True)
    D.ids[m] = D.ids[iy[m], ix[m]]; D.touched.add(o)
    return int(m.sum())


g = lambda key, name: C.g_of(SITE, key, name)
GER, ITA, JAP, HUN, ROM, BUL, FIN = R('Germany'), R('Italy'), R('Empire of Japan'), R('Hungary'), R('Romania'), R('Bulgaria'), R('Finland')
UK = R('United Kingdom')

# --- Germany -------------------------------------------------------------------------------------------------------
n['Bohemia-Moravia'] = D.take('Protectorate of Bohemia and Moravia', GER, M26('Czechia'), ['Czechoslovakia'])
n['Ruthenia'] = D.take('Hungary', HUN, M26('Ukraine'), ['Czechoslovakia'])
D.rename('Czechoslovakia', 'Slovakia', realm=R('Slovakia', g=g('1994', 'Slovakia')))
D.rename('Poland', 'German-occupied Poland', realm=GER)
OSTLAND = own('Lithuania', 'Latvia', 'Estonia') | (M26('Belarus') & own('USSR'))
n['Ostland'] = D.take('Reichskommissariat Ostland', GER, OSTLAND, ['Lithuania', 'Latvia', 'Estonia', 'USSR'])
TRANSNISTRIA = P([[27.7, 48.45], [28.8, 48.6], [29.9, 48.4], [30.85, 48.05], [31.4, 47.5], [31.95, 46.95], [31.9, 46.45],
                  [30.25, 46.25], [29.6, 46.55], [29.2, 47.2], [28.4, 47.9]])
n['Transnistria'] = D.take('Transnistria', ROM, TRANSNISTRIA, ['USSR'])
n['RK Ukraine'] = D.take('Reichskommissariat Ukraine', GER, M26('Ukraine'), ['USSR'])
# the front in autumn 1942, from the Gulf of Finland to the Black Sea; everything west of it was held by the Axis
FRONT = P([[28.0, 59.6], [29.4, 59.75], [30.2, 59.78], [30.9, 59.85], [31.1, 59.95], [31.5, 59.85], [32.1, 59.5],
           [31.4, 58.6], [31.4, 58.1], [32.6, 57.6], [33.4, 57.3], [32.3, 56.9], [31.4, 56.6], [30.6, 56.2], [32.2, 55.9],
           [33.3, 56.2], [34.3, 56.4], [35.0, 56.0], [35.2, 55.4], [34.8, 54.7], [34.3, 54.2], [34.7, 53.7], [36.1, 53.5],
           [36.8, 53.1], [37.4, 52.5], [38.3, 52.1], [39.25, 51.7], [39.5, 51.0], [40.1, 50.4], [41.0, 49.9], [41.7, 49.6],
           [42.7, 49.55], [43.3, 49.2], [44.3, 48.95], [44.6, 48.7], [44.4, 48.3], [44.6, 47.8], [45.6, 46.6], [45.6, 45.6],
           [44.8, 44.4], [44.6, 43.7], [43.6, 43.45], [42.4, 43.25], [41.0, 43.55], [39.9, 44.05], [39.3, 44.35],
           [38.4, 44.6], [37.8, 44.65], [36.5, 44.0], [30.0, 43.0], [20.0, 45.0], [20.0, 62.0], [28.0, 62.0]])
n['Occupied Russia'] = D.take('German-occupied Soviet territory', GER, FRONT, ['USSR'])
n['Luxembourg'] = D.take('Luxembourg (annexed)', GER, own('Luxembourg'), ['Luxembourg'])
ALSACE = P([[5.9, 49.45], [6.4, 49.5], [8.25, 49.0], [7.6, 47.55], [6.85, 47.45], [7.1, 48.1], [6.8, 48.6], [6.2, 48.9]])
n['Alsace-Lorraine'] = D.take('Alsace-Lorraine (annexed)', GER, ALSACE, ['France'])
OCC_FRANCE = P([[-6.0, 49.0], [-5.0, 51.6], [9.0, 51.6], [8.3, 47.6], [5.95, 46.15], [5.0, 46.8], [3.33, 46.56], [2.4, 47.05],
                [1.0, 46.9], [0.6, 46.5], [0.3, 45.7], [0.0, 45.2], [-0.2, 44.5], [-0.4, 43.9], [-1.25, 43.1], [-2.5, 43.4], [-6.0, 46.0]])
n['Occupied France'] = D.take('German-occupied France', GER, OCC_FRANCE, ['France'])
D.rename('France', 'Vichy France')
for c in ('Belgium', 'Netherlands'):
    n[c] = D.take(f'German-occupied {c}', GER, own(c), [c])
n['Denmark'] = D.take('German-occupied Denmark', GER, M26('Denmark') & (LAT < 58.0), ['Denmark'])   # not Greenland or the Faroes
n['Norway'] = D.take('German-occupied Norway', GER, (LAT < 72.0) & (LON < 32.0), ['Norway'])        # not Svalbard
# --- Yugoslavia, Greece, Albania -----------------------------------------------------------------------------------
NDH = R('Independent State of Croatia', colour='#7a8fb5')
DALMATIA = P([[14.9, 44.2], [15.6, 44.25], [16.1, 43.85], [16.55, 43.55], [16.45, 43.35], [15.8, 43.45], [15.0, 43.9]])
n['Dalmatia'] = D.take('Governorate of Dalmatia', ITA, DALMATIA, ['Yugoslavia'])
n['Croatia'] = D.take('Independent State of Croatia', NDH, M26('Croatia') | M26('Bosnia and Herzegovina'), ['Yugoslavia'])
n['Slovenia N'] = D.take('Lower Styria and Upper Carniola (annexed)', GER, M26('Slovenia') & (LAT >= 46.05), ['Yugoslavia'])
n['Ljubljana'] = D.take('Province of Ljubljana', ITA, M26('Slovenia'), ['Yugoslavia'])
n['Backa'] = D.take('Hungary', HUN, M26('Serbia') & (LAT > 45.2) & (LON < 20.1), ['Yugoslavia'])
n['Serbia'] = D.take('German-occupied Serbia', GER, M26('Serbia'), ['Yugoslavia'])
n['Montenegro'] = D.take('Italian-occupied Montenegro', ITA, M26('Montenegro'), ['Yugoslavia'])
D.rename('Albania', 'Albania (Italian protectorate)', realm=ITA)
n['Kosovo'] = D.take('Albania (Italian protectorate)', ITA, M26('Kosovo') | (M26('North Macedonia') & (LON < 21.0)), ['Yugoslavia'])
n['Macedonia'] = D.take('Bulgaria', BUL, M26('North Macedonia'), ['Yugoslavia'])
n['Yugoslavia rest'] = absorb('Yugoslavia', ['Independent State of Croatia', 'German-occupied Serbia', 'Italian-occupied Montenegro',
                                             'Bulgaria', 'Albania (Italian protectorate)', 'Hungary', 'Province of Ljubljana'])
n['Thrace'] = D.take('Bulgaria', BUL, own('Greece') & (LAT > 40.6) & (LON > 23.6), ['Greece'])
D.rename('Greece', 'Axis-occupied Greece', realm=ITA)
# --- Romania, Hungary, Bulgaria, Finland ---------------------------------------------------------------------------
N_TRANSYLVANIA = P([[22.0, 48.1], [22.5, 48.2], [24.9, 47.95], [26.2, 47.75], [26.3, 47.3], [25.9, 46.6], [25.3, 46.2], [24.1, 46.6],
                    [23.6, 46.5], [22.9, 46.85], [22.0, 46.6], [21.5, 46.65], [21.0, 47.0]])
n['N Transylvania'] = D.take('Hungary', HUN, N_TRANSYLVANIA, ['Romania'])
n['S Dobruja'] = D.take('Bulgaria', BUL, (LAT < 44.15) & (LON > 26.4), ['Romania'])
EAST_KARELIA = P([[32.9, 60.45], [35.5, 60.95], [35.6, 62.0], [35.0, 63.0], [32.8, 63.9], [31.5, 65.0], [31.3, 66.0], [30.8, 67.0],
                  [31.3, 68.5], [31.6, 69.6], [28.0, 70.5], [28.0, 60.0]])
n['East Karelia'] = D.take('Finnish-occupied East Karelia', FIN, EAST_KARELIA, ['USSR'])
# --- Africa -------------------------------------------------------------------------------------------------------
D.rename('Ethiopia (Italy)', 'Ethiopia', realm=R('Ethiopia', g=g('1945', 'Ethiopia')))
D.rename('Eritrea (Italy)', 'Eritrea (British administration)', realm=UK)
D.rename('Italian Somaliland', 'Somalia (British administration)', realm=UK)
n['W Egypt'] = D.take('Axis-held western Egypt', ITA, (LON < 28.95) & (LAT > 29.0), ['Egypt'])
# --- Asia and the Pacific -----------------------------------------------------------------------------------------
n['Burma'] = D.take('Japanese-occupied Burma', JAP, M26('Myanmar'), ['British Raj'])
THAI = R('Thailand', g=g('1960', 'Thailand'))
n['W Cambodia'] = D.take('Siam', R('Siam'), (LON < 104.0) & (LAT > 12.3), ['Cambodia'])
n['W Laos'] = D.take('Siam', R('Siam'), ((LON < 101.9) & (LAT > 17.5)) | ((LON < 105.9) & (LAT < 15.5)), ['Laos'])
D.rename('Siam', 'Thailand', realm=THAI)
for old in ('French Indo-China', 'Laos', 'Cambodia', 'Cochin China'):
    n[old] = D.take('French Indochina (Japanese-occupied)', JAP, own(old), [old])
D.rename('British Malaya', 'Japanese-occupied Malaya and British Borneo', realm=JAP)
D.rename('Brunei', 'Brunei (Japanese-occupied)', realm=JAP)
D.rename('Dutch East Indies', 'Japanese-occupied Dutch East Indies', realm=JAP)
D.rename('Philippines', 'Japanese-occupied Philippines', realm=JAP)
D.rename('Hong Kong', 'Hong Kong (Japanese-occupied)', realm=JAP)
D.rename('Guam', 'Guam (Japanese-occupied)', realm=JAP)
D.rename('Gilbert and Ellice Islands', 'Gilbert Islands (Japanese-occupied)', realm=JAP)
NEW_GUINEA_N = P([[141.0, -2.5], [145.0, -3.5], [147.0, -5.5], [148.0, -6.2], [148.6, -8.5], [148.0, -8.9], [147.0, -7.2],
                  [146.5, -6.5], [145.5, -5.6], [143.5, -4.3], [141.0, -3.3]])
ISLANDS = M26('Papua New Guinea') & (LON > 148.8)
n['New Guinea'] = D.take('Japanese-occupied New Guinea and the Bismarck Islands', JAP, NEW_GUINEA_N | ISLANDS, ['Australia'])
n['Solomons'] = fill('Japanese-occupied Solomon Islands', JAP, M26('Solomon Islands') & (LAT > -9.0))
MORE_CHINA = P([[111.0, 30.3], [112.8, 29.8], [114.2, 28.7], [116.6, 28.2], [117.3, 29.4], [116.0, 29.6], [114.5, 29.3], [113.1, 29.3],
                [113.4, 30.6], [112.0, 31.2], [111.0, 31.0]])
HAINAN = (LON > 108.4) & (LON < 111.3) & (LAT > 17.9) & (LAT < 20.3)
n['China'] = D.take('Japanese-occupied China', JAP, MORE_CHINA | HAINAN, ['Republic of China'])

notes = ['Built from the 1938 map, adjusted to October 1942, the height of the Axis advance. All front lines and zones are approximate.',
         'Germany ruled most of Europe directly or through occupation: the annexed lands, the General Government in Poland, Reichskommissariat Ostland and Ukraine, military zones in Russia, France, Belgium, Serbia and Greece, and occupied Denmark, Norway and the Netherlands. The Holocaust was at its height.',
         'In November 1942 the Allies landed in French North Africa, Germany occupied Vichy France, the British won at El Alamein and the Soviet army surrounded the German Sixth Army at Stalingrad.',
         'Japan held South-East Asia and the western Pacific, from Burma to the Solomon Islands; the battles of Midway (June 1942) and Guadalcanal (from August) had begun to turn the war.',
         'Iran was occupied by Britain and the Soviet Union in 1941, and Iceland by Britain and the United States; both are drawn as before.']
out, ix = D.save(1942, '1942', 'The Axis at its height', notes, 1938)
print('1942 written:', ', '.join(f'{k} {v:,} px' for k, v in n.items()), f"| {ix['n']} states, {ix['m']} peoples, {len(out['borders'])} border lines")
