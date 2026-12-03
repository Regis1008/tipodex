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
ESID=set()
for r in rd('location_names'):
    if r['local_language_id'] in('7','9'):
        if r['location_id'] not in ln or r['local_language_id']=='7': ln[r['location_id']]=r['name']
        if r['local_language_id']=='7': ESID.add(r['location_id'])
# Nombres en español sacados de WikiDex (id de PokeAPI -> nombre) y traducciones a mano para el resto
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'location_names_es.tsv'),encoding='utf-8'):
    i,n=line.rstrip('\n').split('\t'); ln[i]=n; ESID.add(i)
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
MAN={'Mt. Coronet':'Monte Corona','Ruin Maniac Cave':'Cueva del Ruinamaníaco','Galactic HQ':'Edificio Galaxia','Verity Cavern':'Caverna Veraz',
 'Valor Cavern':'Caverna Valor','Acuity Cavern':'Caverna Agudeza','Pokétch Co.':'Poké Reloj S.A.','GTS':'Centro GTS','Trainers’ School':'Escuela de Entrenadores',
 'Mining Museum':'Museo Minero','Flower Shop':'Floristería','Cycle Shop':'Tienda de bicis','Foreign Building':'Catedral','Veilstone Store':'Centro Comercial Rocavelo',
 'Vista Lighthouse':'Faro Panorama','Sunyshore Market':'Mercado de Ciudad Marina','Footstep House':'Casa de las Huellas','Café':'Café','Grand Lake':'Gran Lago',
 'Restaurant':'Restaurante','Battle Factory':'Fábrica Batalla','ROTOM\'s Room':'Habitación de Rotom','T.G. Eterna Bldg':'Edificio Galaxia de Vetusta',
 'Lighthouse':'Faro de Olivo','Mt. Silver Cave':'Cueva del Monte Plateado','Mystery Zone':'Zona misteriosa','Faraway place':'Lugar lejano',
 'Gear Station':'Estación Engranaje','Musical Theater':'Teatro Musical','Rumination Field':'Claro Filosofía','Shopping Mall':'Centro Comercial R9',
 'Trial Chamber':'Cámara de Pruebas','Guidance Chamber':'Cámara Guía','Entree Forest':'Bosque Nexo','Accumula Gate':'Puerta de Terracota',
 'Undella Gate':'Puerta de Arenisca','Nacrene Gate':'Puerta de Esmalte','Castelia Gate':'Puerta de Porcelana','Nimbasa Gate':'Puerta de Mayólica',
 'Opelucid Gate':'Puerta de Caolín','Black Gate':'Puerta Negra','White Gate':'Puerta Blanca','Bridge Gate':'Puerta del Puente','Route Gate':'Puerta de la ruta',
 'Virbank Gate':'Puerta de Hormigón','Aspertia Gate':'Puerta de Engobe','Nature Sanctuary':'Reserva Natural','Medal Secretariat':'Oficina de Medallas',
 'Rocky Mountain Room':'Sala Roca','Glacier Room':'Sala Glaciar','Iron Room':'Sala Hierro','Underwater':'Bajo el agua',
 'Monean Chamber':'Cámara Monean','Liptoo Chamber':'Cámara Liptoo','Weepth Chamber':'Cámara Weepth','Dilford Chamber':'Cámara Dilford',
 'Scufib Chamber':'Cámara Scufib','Rixy Chamber':'Cámara Rixy','Viapos Chamber':'Cámara Viapos','Roaming Kanto':'Errante por Kanto',
 'Roaming Johto':'Errante por Johto','Roaming Hoenn':'Errante por Hoenn','Roaming Sinnoh':'Errante por Sinnoh','Unova (Roaming)':'Errante por Teselia',
 'Kalos (Roaming)':'Errante por Kalos','Hoenn Battle Frontier':'Frente Batalla','Coastlands Base Camp':'Campamento de Costa Cobalto',
 'Heights Base Camp':'Campamento de Ladera Corona','Ice Column Chamber':'Sala de la Columna de Hielo','Uva Academy':'Academia Uva','Polar Plaza':'Plaza Polar',
 'Kanto Underground Path':'Paso subterráneo','Random caves across the Isle of Armor':'Cuevas de la Isla de la Armadura',
 'Roaming Galar Wild Areas':'Errante por el Área Silvestre','Roaming the Isle of Armor':'Errante por la Isla de la Armadura',
 'Roaming the Crown Tundra':'Errante por las Nieves de la Corona','Max Dens in the Galar Wild Area':'Nidos Dinamax del Área Silvestre',
 'Unknown; all Poliwag':'Desconocido (Poliwag)','Unknown; all Rattata':'Desconocido (Rattata)','Unknown; all bugs':'Desconocido (bichos)'}
IDN={'hoenn-pokemart':'Tienda Pokémon','hoenn-pokecenter':'Centro Pokémon','kanto-pokemart':'Tienda Pokémon','kanto-pokecenter':'Centro Pokémon',
 'sinnoh-pokemart':'Tienda Pokémon','johto-pokemart':'Tienda Pokémon','mirage-island':'Isla Espejismo','kalos-berry-fields':'Campos de bayas'}
def es(n):
    if n in MAN: return MAN[n]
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
    if lid in ESID: name=ln[lid]
    elif l['identifier'] in IDN: name=IDN[l['identifier']]
    else: name=es(ln.get(lid) or l['identifier'].replace('-',' ').title())
    out['regions'].setdefault(rg,[]).append({'id':int(lid),'name':name,'e':enc})
for rg in out['regions']: out['regions'][rg].sort(key=lambda x:(not x['e'], nat(x['name'])))
json.dump(out,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({k:(len(v),sum(1 for x in v if x['e'])) for k,v in out['regions'].items()})
