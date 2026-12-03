"""Genera maps.json: lugares de cada región y Pokémon que aparecen en ellos (CSV de PokeAPI)."""
import csv, json, sys, os, re
D=sys.argv[1]; OUT=sys.argv[2]
def rd(n): return list(csv.DictReader(open(os.path.join(D,n+'.csv'),encoding='utf-8')))
METH={'walk':'Hierba/cueva','old-rod':'Caña vieja','good-rod':'Caña buena','super-rod':'Supercaña','surf':'Surf','rock-smash':'Golpe roca',
 'headbutt':'Golpe cabeza','dark-grass':'Hierba oscura','grass-spots':'Hierba que se mueve','cave-spots':'Polvo en cueva','bridge-spots':'Sombra en puente',
 'super-rod-spots':'Supercaña (burbujas)','surf-spots':'Surf (burbujas)','yellow-flowers':'Flores amarillas','purple-flowers':'Flores moradas','red-flowers':'Flores rojas',
 'rough-terrain':'Terreno abrupto','gift':'Regalo','gift-egg':'Huevo regalado','static':'Encuentro fijo','pokeflute':'Poké Flauta','headbutt-low':'Golpe cabeza',
 'headbutt-normal':'Golpe cabeza','headbutt-high':'Golpe cabeza','squirt-bottle':'Regadera','wailmer-pail':'Regadera Wailmer','seaweed':'Algas',
 'roaming-grass':'Errante (hierba)','roaming-water':'Errante (agua)','devon-scope':'Devonscopio','feebas-tile-fishing':'Pesca (Feebas)','island-scan':'Escáner isla',
 'sos':'Llamada SOS','bubbling-spots':'Burbujas','berry-trees':'Árbol de bayas','npc-trade':'Intercambio','sos-from-bubbling-spot':'SOS (burbujas)',
 'overworld':'Visible en el mapa','overworld-water':'Visible en el agua'}
REG={'1':'kanto','2':'johto','3':'hoenn','4':'sinnoh','5':'teselia','6':'kalos','7':'alola','8':'galar','9':'hisui','10':'paldea'}
ln={}
for r in rd('location_names'):
    if r['local_language_id'] in('7','9'):
        if r['location_id'] not in ln or r['local_language_id']=='7': ln[r['location_id']]=r['name']
vn={r['version_id']:r['name'] for r in rd('version_names') if r['local_language_id']=='7'}
mid={r['id']:r['identifier'] for r in rd('encounter_methods')}
slot={r['id']:r['encounter_method_id'] for r in rd('encounter_slots')}
area={r['id']:r['location_id'] for r in rd('location_areas')}
locs={r['id']:r for r in rd('locations')}
agg={}
for e in rd('encounters'):
    lid=area.get(e['location_area_id']); 
    if not lid: continue
    k=(lid,int(e['pokemon_id']))
    a=agg.setdefault(k,{'lo':99,'hi':0,'m':set(),'v':set()})
    a['lo']=min(a['lo'],int(e['min_level'])); a['hi']=max(a['hi'],int(e['max_level']))
    a['m'].add(METH.get(mid.get(slot.get(e['encounter_slot_id'],''),''),'Otro')); a['v'].add(int(e['version_id']))
methods=sorted({m for a in agg.values() for m in a['m']}); mi={m:i for i,m in enumerate(methods)}
TR=[(r'^(?:Kanto |Johto |Hoenn |Sinnoh |Unova |Kalos |Alola |Galar |Paldea )?Sea Route (\d+)$',r'Ruta marítima \1'),
    (r'^(?:Kanto |Johto |Hoenn |Sinnoh |Unova |Kalos |Alola |Galar |Paldea )?Route (\d+)$',r'Ruta \1'),
    (r'^Victory Road$','Calle Victoria'),(r'^Safari Zone$','Zona Safari'),(r'^Pokemon Tower$|^Pokémon Tower$','Torre Pokémon'),
    (r'^Pokemon Mansion$|^Pokémon Mansion$','Mansión Pokémon'),(r'^Power Plant$','Central Energía'),(r'^Seafoam Islands$','Islas Espuma'),
]
CITY={'Pallet':'Paleta','Viridian':'Verde','Pewter':'Plateada','Cerulean':'Celeste','Vermilion':'Carmín','Lavender':'Lavanda','Celadon':'Azulona',
 'Fuchsia':'Fucsia','Saffron':'Azafrán','Cinnabar':'Canela','New Bark':'Primavera','Cherrygrove':'Cerezo','Violet':'Malva','Azalea':'Azalea',
 'Goldenrod':'Trigal','Ecruteak':'Iris','Olivine':'Olivo','Cianwood':'Orquídea','Mahogany':'Caoba','Blackthorn':'Endrino'}
def es(n):
    for a,b in TR: n=re.sub(a,b,n)
    m=re.match(r'^(.+) (City|Town)$',n)
    if m: n=('Ciudad ' if m.group(2)=='City' else 'Pueblo ')+CITY.get(m.group(1),m.group(1))
    return n
def nat(n): return [int(t) if t.isdigit() else t.lower() for t in re.split(r'(\d+)',n)]
out={'versions':vn,'methods':methods,'regions':{}}
for lid,l in locs.items():
    rg=REG.get(l['region_id'])
    if not rg: continue
    enc=[[pid,a['lo'],a['hi'],sorted(mi[m] for m in a['m']),sorted(a['v'])] for (L,pid),a in agg.items() if L==lid]
    enc.sort(key=lambda x:x[0])
    name=ln.get(lid) or l['identifier'].replace('-',' ').title()
    name=es(name)
    out['regions'].setdefault(rg,[]).append({'id':int(lid),'name':name,'e':enc})
for rg in out['regions']: out['regions'][rg].sort(key=lambda x:(not x['e'], nat(x['name'])))
json.dump(out,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({k:(len(v),sum(1 for x in v if x['e'])) for k,v in out['regions'].items()})
