#!/usr/bin/env python3
"""Genera items.json (objetos en español) a partir de los CSV de PokeAPI.

Uso: python3 build_items.py <carpeta_csv> items.json
Cada objeto: [id, nombre, identificador (para el icono), bolsillo, descripción]
"""
import csv, json, os, re, sys

CSV, OUT = sys.argv[1], sys.argv[2]


def rows(name):
    with open(os.path.join(CSV, name + '.csv'), newline='', encoding='utf-8') as f:
        yield from csv.DictReader(f)


def clean(t):
    t = re.sub(r'[\s­\x0c]+', ' ', t.replace('­', '')).strip()
    return t.replace('POKéMON', 'Pokémon').replace('POKÉMON', 'Pokémon')


items = {r['id']: r for r in rows('items')}
cat_pocket = {r['id']: r['pocket_id'] for r in rows('item_categories')}
pockets = {r['item_pocket_id']: r['name'] for r in rows('item_pocket_names') if r['local_language_id'] == '7'}
pockets['3'] = 'Poké Balls'
name = {r['item_id']: r['name'] for r in rows('item_names') if r['local_language_id'] == '7'}
desc = {}
for r in rows('item_flavor_text'):
    if r['language_id'] == '7':
        vg = int(r['version_group_id'])
        if r['item_id'] not in desc or vg >= desc[r['item_id']][0]:
            desc[r['item_id']] = (vg, clean(r['flavor_text']))
out, seen = [], set()
for iid, it in items.items():
    pk = cat_pocket.get(it['category_id'])
    if iid not in name or pk == '4':
        continue
    key = (name[iid], pk)
    if key in seen:
        continue
    seen.add(key)
    out.append([int(iid), name[iid], it['identifier'], int(pk or 1), desc.get(iid, (0, ''))[1]])
out.sort(key=lambda x: x[1].lower())
json.dump({'pockets': pockets, 'items': out}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'objetos')
