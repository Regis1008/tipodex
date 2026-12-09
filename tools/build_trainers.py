"""Genera trainers/<juego>.json: combates importantes (líderes, rivales, villanos, Alto Mando...)
de cada juego oficial, en orden de aparición.

Fuente: nuzlocke.app (https://github.com/domtronn/nuzlocke.app, BSD-3), ficheros
src/lib/data/{games,routes,league}.json. Nombres en español: PokeAPI + tools/trainers_es.py.

Uso: python3 tools/build_trainers.py <nuzlocke.app/src/lib/data> <pokeapi/data/v2/csv> <carpeta app> [location_names_es.tsv]
"""
import csv, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from trainers_es import GAMES, NAMES, CITIES, PLACES, TITANS

NZ, CSV, OUT = sys.argv[1:4]
games = json.load(open(f'{NZ}/games.json'))
routes = json.load(open(f'{NZ}/routes.json'))
league = json.load(open(f'{NZ}/league.json'))

def rows(f): return list(csv.DictReader(open(f'{CSV}/{f}.csv', encoding='utf-8')))
poke = {r['identifier']: int(r['id']) for r in rows('pokemon')}
for r in rows('pokemon_forms'): poke.setdefault(r['identifier'], int(r['pokemon_id']))
for r in rows('pokemon_species'): poke.setdefault(r['identifier'], int(r['id']))
moves = {r['identifier']: int(r['id']) for r in rows('moves')}
ab_id = {r['identifier']: r['id'] for r in rows('abilities')}
ab_es = {r['ability_id']: r['name'] for r in rows('ability_names') if r['local_language_id'] == '7'}
items = {x[2]: x[1] for x in json.load(open(f'{OUT}/items.json'))['items']}
_data = json.load(open(f'{OUT}/data.json'))
types = {t['key']: t['id'] for t in _data['types']}
for k, i in TITANS.items(): NAMES[k] = next(p['name'] for p in _data['pokemon'] if p['id'] == i)

# lugares que no son poblaciones: nombre en español de location_names_es.tsv (WikiDex)
TSV = {}
_tsv = os.path.join(os.path.dirname(__file__), 'location_names_es.tsv')
if len(sys.argv) > 4: _tsv = sys.argv[4]
if os.path.exists(_tsv):
    es = dict(l.rstrip('\n').split('\t') for l in open(_tsv, encoding='utf-8'))
    for r in rows('location_names'):
        if r['local_language_id'] == '9' and r['location_id'] in es and not re.search(r' (City|Town)$', r['name']):
            TSV.setdefault(r['name'], es[r['location_id']])

def place(n):
    if n in PLACES: return PLACES[n]
    if n in TSV: return TSV[n]
    m = re.match(r'^(?:Sea )?Routes? (\d+)$', n)
    if m: return 'Ruta ' + m.group(1)
    m = re.match(r'^(.*?)(?: City| Town| Island)?(?: Gym)$', n)
    if m and m.group(1) in CITIES: return 'Gimnasio de ' + CITIES[m.group(1)]
    m = re.match(r'^(.*?)(?: City| Town| Island| Village)?$', n)
    if m and m.group(1) in CITIES: return CITIES[m.group(1)]
    return None

# poblaciones y lugares de PokeAPI ya traducidos para las rutas (mapas)
GENERIC = {'Rival', 'Rival (optional)', 'Team Rocket', 'Totem Trial', 'Totem trial', 'Team skull'}
CLS = {'gym-leader': 'L', 'rival': 'R', 'evil-team': 'V', 'elite-four': 'E', 'mini-boss': 'J', 'titan': 'T', '': 'O', 'Dulse': 'R'}
missing = set()

def mon(p):
    pid = poke[p['name']]
    mv = [moves[m] for m in p.get('moves', []) if m in moves]
    a = p.get('ability') or (p.get('abilities') or [None])[0]
    o = {'id': pid, 'lv': int(str(p['level']).strip('+') or 0)}
    if mv: o['m'] = mv
    if a: o['a'] = ab_es.get(ab_id.get(a), a)
    h = p.get('held')
    if h and h in items: o['i'] = [items[h], h]
    if p.get('starter') in ('grass', 'fire', 'water'): o['s'] = p['starter'][0]
    if p.get('tera') in types: o['t'] = types[p['tera']]
    return o

index = []
os.makedirs(f'{OUT}/trainers', exist_ok=True)
for pid, (gname, region) in GAMES.items():
    g = games[pid]; lid = g.get('lid', pid); L = league[lid]
    alola = region == 'Alola'
    out = []; last_route = None
    for e in routes[pid]:
        if e['type'] == 'route':
            pl = place(e['name'])
            if pl: last_route = pl
            continue
        b = L[e['value']]
        name = NAMES.get(b['name'])
        if name is None: missing.add(('name', b['name'])); name = b['name']
        if e['name'] in GENERIC and last_route:
            loc = ('Cerca de ' if 'rial' in e['name'] else '') + last_route or place(e['name'])
        else:
            loc = place(e['name'])
        if loc is None: missing.add(('loc', e['name'])); loc = e['name']
        c = CLS.get(e.get('group', ''), 'O')
        if c == 'E' and (e['value'].startswith('c') or 'Campe' in loc): c = 'C'
        if c == 'L' and alola: c = 'P'
        if c == 'L' and region == 'Kanto' and b['name'] == 'Giovanni' and 'Gym' not in e['name']: c = 'V'
        bt = {'n': name, 'c': c, 'l': loc, 'p': [mon(p) for p in b['pokemon']]}
        if b.get('speciality') in types: bt['ty'] = types[b['speciality']]
        if b.get('doubleBattle'): bt['d'] = 1
        # modo Desafío de Negro 2 / Blanco 2
        ck = e['value'][:-1] + 'c'
        if g.get('difficulty') and e['value'].endswith('n') and ck in L:
            bt['pc'] = [mon(p) for p in L[ck]['pokemon']]
        out.append(bt)
    starters = sorted({p['s'] for b in out for p in b['p'] + b.get('pc', []) if 's' in p})
    doc = {'g': gname, 'region': region, 'b': out}
    if pid == 'yel':  # Amarillo: el equipo de Azul depende de cómo evolucione su Eevee
        doc['sl'] = {}
        for s in starters:
            ev = {p['id'] for b in out for p in b['p'] if p.get('s') == s} & {134, 135, 136}
            doc['sl'][s] = {134: 'Vaporeon', 135: 'Jolteon', 136: 'Flareon'}[ev.pop()] if ev else s
    if g.get('difficulty'): doc['ch'] = 1
    json.dump(doc, open(f'{OUT}/trainers/{pid}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    index.append({'k': pid, 'n': gname, 'r': region, 'gen': g['gen'], 'b': len(out)})

json.dump(index, open(f'{OUT}/trainers/index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for m in sorted(missing): print('FALTA', *m)
print(len(index), 'juegos')
