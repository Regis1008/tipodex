#!/usr/bin/env python3
"""Genera dex/<pokemon_id>.json con los datos de la ficha completa (Pokédex).

Uso: python3 build_dex.py <carpeta_csv> <carpeta_app>
Necesita data.json y maps.json ya generados en <carpeta_app>.
CSV de https://raw.githubusercontent.com/PokeAPI/pokeapi/master/data/v2/csv
"""
import csv, json, os, re, sys
from collections import defaultdict

CSV, APP = sys.argv[1], sys.argv[2]
ES, EN = '7', '9'


def rows(name):
    with open(os.path.join(CSV, name + '.csv'), newline='', encoding='utf-8') as f:
        yield from csv.DictReader(f)


def clean(t):
    t = re.sub(r'[\s­\x0c]+', ' ', t.replace('­', '')).strip()
    return t.replace('POKéMON', 'Pokémon').replace('POKÉMON', 'Pokémon')


def names(file, key, extra=None):
    es, en = {}, {}
    for r in rows(file):
        if r['local_language_id'] == ES:
            es[r[key]] = r['name']
        elif r['local_language_id'] == EN:
            en[r[key]] = r['name']
    return {**en, **es}


D = json.load(open(os.path.join(APP, 'data.json'), encoding='utf-8'))
M = json.load(open(os.path.join(APP, 'maps.json'), encoding='utf-8'))
LOCNAME = {}
for reg in M['regions'].values():
    for l in reg:
        LOCNAME[str(l['id'])] = l['name']

pokemon = {r['id']: r for r in rows('pokemon')}
species = {r['id']: r for r in rows('pokemon_species')}
default_of = {r['species_id']: r['id'] for r in pokemon.values() if r['is_default'] == '1'}
spname = names('pokemon_species_names', 'pokemon_species_id')
genus = {}
for r in rows('pokemon_species_names'):
    if r['local_language_id'] == ES and r['genus']:
        genus[r['pokemon_species_id']] = r['genus']
    elif r['local_language_id'] == EN and r['genus'] and r['pokemon_species_id'] not in genus:
        genus.setdefault('en' + r['pokemon_species_id'], r['genus'])

# Texto Pokédex: la versión más reciente en español
flavor = {}
for r in rows('pokemon_species_flavor_text'):
    if r['language_id'] != ES:
        continue
    v = int(r['version_id'])
    if r['species_id'] not in flavor or v >= flavor[r['species_id']][0]:
        flavor[r['species_id']] = (v, clean(r['flavor_text']))
vername = M['versions']

# Habilidades con descripción
abname = names('ability_names', 'ability_id')
abdesc = {}
for r in rows('ability_flavor_text'):
    if r['language_id'] == ES:
        vg = int(r['version_group_id'])
        if r['ability_id'] not in abdesc or vg >= abdesc[r['ability_id']][0]:
            abdesc[r['ability_id']] = (vg, clean(r['flavor_text']))
pab = defaultdict(list)
for r in rows('pokemon_abilities'):
    pab[r['pokemon_id']].append((int(r['slot']), r['ability_id'], r['is_hidden'] == '1'))

ev = defaultdict(lambda: [0] * 6)
for r in rows('pokemon_stats'):
    ev[r['pokemon_id']][int(r['stat_id']) - 1] = int(r['effort'])

# ---- Evoluciones ----
item = names('item_names', 'item_id')
move = names('move_names', 'move_id')
tname = {str(t['id']): t['name'] for t in D['types']}
itemid = {r['id']: r['identifier'] for r in rows('items')}
evo = defaultdict(list)
for r in rows('pokemon_evolution'):
    evo[r['evolved_species_id']].append(r)

TIME = {'day': 'de día', 'night': 'de noche', 'dusk': 'al atardecer', 'full-moon': 'con luna llena'}
TRIG = {'4': 'Al evolucionar Nincada, con hueco libre en el equipo y una Poké Ball',
        '5': 'Girar con un dulce equipado', '6': 'Entrenar en la Torre del Puño',
        '7': 'Entrenar en la Torre del Agua', '8': 'Asestar 3 golpes críticos en un combate',
        '9': 'Pasar por el Arco Sombrío tras recibir 49 de daño', '10': 'Subir de nivel en combate',
        '11': 'Usar un movimiento en estilo rápido', '12': 'Usar un movimiento en estilo fuerte',
        '13': 'Recibir 294 de daño por retroceso', '14': 'Usar un movimiento',
        '15': 'Derrotar a 3 Bisharp con Distintivo de Líder', '16': 'Reunir 999 monedas de Gimmighoul',
        '17': 'Dar 400 caramelos Meltan en Pokémon GO', '18': 'Especial'}


def evo_text(r):
    t = r['evolution_trigger_id']
    parts = []
    if t == '1':
        parts.append('Nivel ' + r['minimum_level'] if r['minimum_level'] else 'Subir de nivel')
    elif t == '2':
        parts.append('Intercambio')
    elif t == '3':
        parts.append(item.get(r['trigger_item_id'], 'Objeto'))
    else:
        txt = TRIG.get(t, 'Especial')
        if t in ('14', '11', '12') and r['used_move_id']:
            txt = 'Usar ' + move.get(r['used_move_id'], '') + (
                ' ' + r['minimum_move_count'] + ' veces' if r['minimum_move_count'] else '')
        parts.append(txt)
        if t == '10' and r['minimum_level']:
            parts[-1] = 'Nivel ' + r['minimum_level'] + ' (en combate)'
    if r['minimum_happiness']:
        parts.append('con amistad alta')
    if r['minimum_affection']:
        parts.append('con afecto alto')
    if r['minimum_beauty']:
        parts.append('con belleza alta')
    if r['held_item_id']:
        parts.append('llevando ' + item.get(r['held_item_id'], 'objeto'))
    if r['known_move_id']:
        parts.append('sabiendo ' + move.get(r['known_move_id'], ''))
    if r['known_move_type_id']:
        parts.append('con un movimiento de tipo ' + tname.get(r['known_move_type_id'], ''))
    if r['time_of_day'] in TIME:
        parts.append(TIME[r['time_of_day']])
    if r['location_id']:
        parts.append('en ' + LOCNAME.get(r['location_id'], 'un lugar especial'))
    if r['gender_id'] == '1':
        parts.append('(hembra)')
    elif r['gender_id'] == '2':
        parts.append('(macho)')
    if r['party_species_id']:
        parts.append('con ' + spname.get(r['party_species_id'], '') + ' en el equipo')
    if r['party_type_id']:
        parts.append('con un Pokémon de tipo ' + tname.get(r['party_type_id'], '') + ' en el equipo')
    if r['trade_species_id']:
        parts.append('por ' + spname.get(r['trade_species_id'], ''))
    if r['relative_physical_stats'] == '1':
        parts.append('(Ataque > Defensa)')
    elif r['relative_physical_stats'] == '-1':
        parts.append('(Ataque < Defensa)')
    elif r['relative_physical_stats'] == '0':
        parts.append('(Ataque = Defensa)')
    if r['needs_overworld_rain'] == '1':
        parts.append('lloviendo')
    if r['turn_upside_down'] == '1':
        parts.append('con la consola boca abajo')
    if r['minimum_steps']:
        parts.append('tras andar ' + r['minimum_steps'] + ' pasos')
    s = ' '.join(parts)
    return s[0].upper() + s[1:]


def evo_method(sid):
    rs = evo.get(sid, [])
    out = []
    top = max((int(r['version_group_id'] or 0) for r in rs), default=0)
    for r in [r for r in rs if int(r['version_group_id'] or 0) == top]:
        t = evo_text(r)
        if t not in out:
            out.append(t)
    return ' · '.join(out[:3])


chain_members = defaultdict(list)
for s in species.values():
    chain_members[s['evolution_chain_id']].append(s['id'])


ITEMS_ID = {v: k for k, v in itemid.items()}
MEGA_ITEMS = [i for i in itemid.values() if re.search(r'ite(-[xyz])?$', i) and i not in ('meteorite', 'eviolite', 'black-augurite')]
in_app = {str(p['id']) for p in D['pokemon']}
megas = defaultdict(list)
for r in pokemon.values():
    m = re.match(r'(.+?)-mega(?:-([xyz]))?$', r['identifier'])
    if not m or r['id'] not in in_app:
        continue
    base, suf = m.group(1), m.group(2)
    best, bl = None, 3
    for it in MEGA_ITEMS:
        isuf = re.search(r'-([xyz])$', it)
        if (isuf.group(1) if isuf else None) != suf:
            continue
        n = 0
        b2 = base.split('-')[0]
        while n < min(len(it), len(b2)) and it[n] == b2[n]:
            n += 1
        if n > bl:
            best, bl = it, n
    how = item.get(ITEMS_ID[best], 'Megapiedra') if best else ('Ascenso Dragón' if base == 'rayquaza' else 'Megaevolución')
    megas[r['species_id']].append([int(r['id']), how])


def chain(sid):
    mem = chain_members[species[sid]['evolution_chain_id']]
    if len(mem) < 2 and not megas.get(mem[0]):
        return []
    out = []
    for m in sorted(mem, key=lambda x: int(species[x]['order'] or 0)):
        fr = species[m]['evolves_from_species_id']
        out.append([int(default_of[m]), int(default_of[fr]) if fr else 0, evo_method(m) if fr else ''])
        for mid, how in megas.get(m, []):
            out.append([mid, int(default_of[m]), how, 1])
    return out


# ---- Movimientos ----
VG_PREF = [25, 20, 23, 18, 17, 16, 15, 14, 11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 30, 24, 19]
VG_NAME = {25: 'Escarlata y Púrpura', 20: 'Espada y Escudo', 23: 'Diamante Brillante y Perla Reluciente',
           18: 'Ultrasol y Ultraluna', 17: 'Sol y Luna', 16: 'Rubí Omega y Zafiro Alfa', 15: 'X e Y',
           14: 'Negro 2 y Blanco 2', 11: 'Negro y Blanco', 10: 'Oro HeartGold y Plata SoulSilver',
           9: 'Platino', 8: 'Diamante y Perla', 7: 'Rojo Fuego y Verde Hoja', 6: 'Esmeralda',
           5: 'Rubí y Zafiro', 4: 'Cristal', 3: 'Oro y Plata', 2: 'Amarillo', 1: 'Rojo y Azul',
           30: 'Leyendas: Z-A', 24: 'Leyendas: Arceus', 19: "Let's Go"}
pm = defaultdict(lambda: defaultdict(list))  # pid -> vg -> [(move, method, level, order)]
for r in rows('pokemon_moves'):
    vg = int(r['version_group_id'])
    if vg not in VG_NAME or r['pokemon_move_method_id'] not in ('1', '2', '3', '4'):
        continue
    pm[r['pokemon_id']][vg].append((int(r['move_id']), int(r['pokemon_move_method_id']),
                                    int(r['level'] or 0), int(r['order'] or 0)))
mach = {}
for r in rows('machines'):
    vg = int(r['version_group_id'])
    ident = itemid.get(r['item_id'], '')
    m = re.match(r'(tm|tr|hm)(\d+)', ident)
    if m:
        lab = {'tm': 'MT', 'tr': 'DT', 'hm': 'MO'}[m.group(1)] + m.group(2).zfill(2)
        mach[(vg, int(r['move_id']))] = lab


def pick_vg(pid):
    d = pm.get(pid)
    if not d:
        return None
    for vg in VG_PREF:
        if any(x[1] == 1 for x in d.get(vg, [])):
            return vg
    return None


# Padres compatibles para movimientos huevo: especies que comparten grupo huevo y lo aprenden por nivel
sp_eg = {k: v['eg'] for k, v in D['species'].items()}
eg_members = defaultdict(set)
for sid, egs in sp_eg.items():
    for g in egs:
        if g not in (13, 15):  # Ditto y Desconocido
            eg_members[g].add(sid)
learn_lvl = defaultdict(set)  # (vg, move) -> species ids that learn by level-up (default form)
for sid, pid in default_of.items():
    for vg, lst in pm.get(pid, {}).items():
        for mv, meth, lv, o in lst:
            if meth == 1:
                learn_lvl[(vg, mv)].add(sid)


# ---- Ubicaciones ----
ver_gen = {}
vg_gen = {r['id']: int(r['generation_id']) for r in rows('version_groups')}
for r in rows('versions'):
    ver_gen[r['id']] = vg_gen[r['version_group_id']]
locs = defaultdict(lambda: defaultdict(set))  # pid -> version -> loc names
for reg in M['regions'].values():
    for l in reg:
        for e in l['e']:
            for v in e[4]:
                locs[str(e[0])][str(v)].add(l['name'])

out = os.path.join(APP, 'dex')
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    os.remove(os.path.join(out, f))
count = 0
for p in D['pokemon']:
    pid = str(p['id'])
    pr = pokemon[pid]
    sid = pr['species_id']
    sp = species[sid]
    o = {}
    o['g'] = genus.get(sid) or genus.get('en' + sid, '')
    if sid in flavor:
        o['f'] = flavor[sid][1]
        o['fv'] = vername.get(str(flavor[sid][0]), '')
    o['ab'] = [[abname.get(a, ''), h, abdesc.get(a, (0, ''))[1]] for _, a, h in sorted(pab[pid])]
    o['ev'] = ev[pid]
    o['cr'] = int(sp['capture_rate'] or 0)
    o['hp'] = int(sp['base_happiness']) if sp['base_happiness'] else None
    o['bx'] = int(pr['base_experience']) if pr['base_experience'] else None
    o['evo'] = chain(sid)
    mpid = pid if pick_vg(pid) else default_of[sid]
    vg = pick_vg(mpid)
    if vg:
        lst = pm[mpid][vg]
        o['vg'] = VG_NAME[vg]
        lv = sorted({(x[2], x[0]) for x in lst if x[1] == 1}, key=lambda x: (x[0], move.get(str(x[1]), '')))
        tut = sorted({x[0] for x in lst if x[1] == 3}, key=lambda m: move.get(str(m), ''))
        o['lv'] = [[l, m] for l, m in lv] + [['T', m] for m in tut if m not in {m2 for _, m2 in lv}]
        mm = sorted({(mach.get((vg, x[0]), ''), x[0]) for x in lst if x[1] == 4},
                    key=lambda t: ('MO MT DT'.find(t[0][:2]) if t[0] else 99, int(t[0][2:] or 0) if t[0] else 0))
        o['mt'] = [[lab, m] for lab, m in mm]
        egg = sorted({x[0] for x in lst if x[1] == 2}, key=lambda m: move.get(str(m), ''))
        eg = []
        mine = set(sp_eg.get(sid, []))
        pool = set().union(*[eg_members[g] for g in mine]) if mine else set()
        for m in egg:
            par = sorted((int(s) for s in pool & learn_lvl[(vg, m)] if s != sid))
            eg.append([m, [int(default_of[str(s)]) for s in par]])
        o['eg'] = eg
    L = locs.get(pid, {})
    o['loc'] = [[ver_gen[v], vername.get(v, v), sorted(n)] for v, n in sorted(L.items(), key=lambda kv: int(kv[0]))]
    with open(os.path.join(out, pid + '.json'), 'w', encoding='utf-8') as f:
        json.dump(o, f, ensure_ascii=False, separators=(',', ':'))
    count += 1
print('fichas', count)
