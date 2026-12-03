import csv, json, sys, os
D=sys.argv[1]; OUT=sys.argv[2]; ES=7
def rd(n): return list(csv.DictReader(open(os.path.join(D,n+'.csv'),encoding='utf-8')))
types=[t for t in rd('types') if int(t['id'])<=18]
tn={r['type_id']:r['name'] for r in rd('type_names') if r['local_language_id']=='7'}
T=[{'id':int(t['id']),'key':t['identifier'],'name':tn.get(t['id'],t['identifier'])} for t in types]
eff={}
for r in rd('type_efficacy'): eff[(int(r['damage_type_id']),int(r['target_type_id']))]=int(r['damage_factor'])
chart=[[eff.get((a['id'],d['id']),100)//50 for d in T] for a in T]  # 0,1,2,4 -> x0, x0.5, x1, x2
spn={r['pokemon_species_id']:r['name'] for r in rd('pokemon_species_names') if r['local_language_id']=='7'}
forms=rd('pokemon_forms'); fn={}
for r in rd('pokemon_form_names'):
    if r['local_language_id']=='7': fn[r['pokemon_form_id']]=r
deffn={}  # pokemon_id -> form names
for f in forms:
    if f['is_default']=='1': deffn[f['pokemon_id']]=(f, fn.get(f['id']))
ptypes={}
for r in rd('pokemon_types'): ptypes.setdefault(r['pokemon_id'],[]).append((int(r['slot']),int(r['type_id'])))
stats={}
for r in rd('pokemon_stats'): stats.setdefault(r['pokemon_id'],{})[int(r['stat_id'])]=int(r['base_stat'])
an={r['ability_id']:r['name'] for r in rd('ability_names') if r['local_language_id']=='7'}
pab={}
for r in rd('pokemon_abilities'):
    pab.setdefault(r['pokemon_id'],[]).append((int(r['slot']),an.get(r['ability_id'],'?'),r['is_hidden']=='1'))
P=[]
for p in rd('pokemon'):
    pid=p['id']; sid=p['species_id']
    if sid not in spn: continue
    f,n=deffn.get(pid,(None,None))
    name=spn[sid]
    if p['is_default']!='1':
        if n and n['pokemon_name']: name=n['pokemon_name']
        elif n and n['form_name']:
            fnm=n['form_name']
            name=fnm if name in fnm else f"{name} ({fnm})"
        else:
            suf=p['identifier'].split('-',1)[-1]
            name=f"{name} Gigamax" if suf=='gmax' else f"{name} ({suf.replace('-',' ').title()})"
    st=stats.get(pid,{}); s=[st.get(i,0) for i in range(1,7)]
    if not any(s): continue
    P.append({'id':int(pid),'n':int(sid),'name':name,'t':[t for _,t in sorted(ptypes.get(pid,[]))],
      's':s,'h':int(p['height']),'w':int(p['weight']),'mega':1 if (f and f['is_mega']=='1') else 0,
      'gmax':1 if 'gmax' in p['identifier'] else 0,
      'ab':[[a,h] for _,a,h in sorted(pab.get(pid,[]))], 'def':1 if p['is_default']=='1' else 0})
P.sort(key=lambda x:(x['n'],x['id']))
mn={r['move_id']:r['name'] for r in rd('move_names') if r['local_language_id']=='7'}
mf={}
for r in rd('move_flavor_text'):
    if r['language_id']=='7':
        vg=int(r['version_group_id'])
        if r['move_id'] not in mf or vg>mf[r['move_id']][0]: mf[r['move_id']]=(vg,' '.join(r['flavor_text'].split()))
M=[]
for m in rd('moves'):
    if int(m['id'])>=10000 or m['id'] not in mn: continue
    i=lambda k:int(m[k]) if m[k] else None
    M.append({'id':i('id'),'name':mn[m['id']],'t':i('type_id'),'c':i('damage_class_id'),'p':i('power'),'pp':i('pp'),'a':i('accuracy'),'pr':i('priority'),'g':i('generation_id'),'d':mf.get(m['id'],(0,''))[1]})
nn={r['nature_id']:r['name'] for r in rd('nature_names') if r['local_language_id']=='7'}
N=[{'id':int(r['id']),'name':nn.get(r['id'],r['identifier']),'up':int(r['increased_stat_id'])-1,'down':int(r['decreased_stat_id'])-1,
    'likes':int(r['likes_flavor_id']),'hates':int(r['hates_flavor_id'])} for r in rd('natures')]
N.sort(key=lambda x:x['name'])
egn={r['egg_group_id']:r['name'] for r in rd('egg_group_prose') if r['local_language_id']=='7'}
EG=[{'id':int(r['id']),'key':r['identifier'],'name':egn.get(r['id'],r['identifier'])} for r in rd('egg_groups')]
spe={}
for r in rd('pokemon_egg_groups'): spe.setdefault(r['species_id'],[]).append(int(r['egg_group_id']))
SP={r['id']:{'eg':sorted(spe.get(r['id'],[])),'gr':int(r['gender_rate']),'hc':int(r['hatch_counter'] or 0)} for r in rd('pokemon_species')}
json.dump({'types':T,'chart':chart,'pokemon':P,'moves':M,'natures':N,'eggGroups':EG,'species':SP},open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(T),len(P),len(M))
