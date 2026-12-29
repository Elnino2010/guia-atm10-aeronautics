"""Vuelca recetas, etiquetas y nombres en bruto para que kjs.mjs aplique los scripts del modpack."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vfs import *
v=VFS(); out=sys.argv[1]; R={}; bees=set(); T={}
for n in v.names:
    m=re.match(r'data/([^/]+)/recipe/(.+)\.json$',n)
    if m:
        try: j=v.js(n)
        except Exception: continue
        if isinstance(j,dict) and j.get('type'): R[m[1]+':'+m[2]]=j
        continue
    m=re.match(r'data/([^/]+)/productivebees/(.+)\.json$',n)
    if m: bees.add(m[1]+':'+m[2].split('/')[-1])
    m=re.match(r'data/([^/]+)/tags/(item|fluid|block|mekanism/chemical|entity_type|worldgen/biome|worldgen/structure)/(.+)\.json$',n)
    if m:
        src=v.tagsrc.get(n,[])+([v.f[n]] if v.f[n][0] is None else [])
        cur=[]
        for s in src or [v.f[n]]:
            try: j=loads(rd(s))
            except Exception: continue
            if j.get('replace'): cur=[]
            cur+=[x if isinstance(x,str) else x.get('id') for x in j.get('values',[])]
            rm={x if isinstance(x,str) else x.get('id') for x in j.get('remove',[]) or []}
            cur=[x for x in cur if x not in rm]
        T.setdefault(m[2],{})[m[1]+':'+m[3]]=list(dict.fromkeys(x for x in cur if x))
en,es=langs(v); items=set(json.load(open(sys.argv[2]))); extra=set()
for k in en:
    m=re.match(r'(?:item|block)\.([a-z0-9_.-]+?)\.([a-z0-9_/-]+)$',k)
    if m and m[1] in v.mods: extra.add(m[1]+':'+m[2])
# objetos citados en recetas que se registran por codigo (sin nombre estandar)
kn=items|extra; ref=set(); res=set()
def walk(o,k='',out=False):
    if isinstance(o,dict):
        for a,b in o.items():
            if 'condition' not in a: walk(b,a,out or bool(re.match('result|output|.*output',a)))
    elif isinstance(o,list):
        for x in o: walk(x,k,out)
    elif isinstance(o,str) and k in('item','id') and re.fullmatch(r'[a-z0-9_.-]+:[a-z0-9_/.-]+',o) and o not in kn and o.split(':')[0] in v.mods and 'fluid' not in o:
        ref.add(o)
        if out: res.add(o)
for j in R.values(): walk(j)
for o in ref:
    a,b=o.split(':'); f=v.f
    if f'assets/{a}/models/item/{b}.json' in f or f'assets/{a}/textures/item/{b}.png' in f or f'assets/{a}/blockstates/{b}.json' in f or o in res or f'crop.{a}.{b.rsplit("_",1)[0]}' in en: items.add(o)
json.dump({'recipes':R,'tags':T,'mods':sorted(v.mods),'items':sorted(items),'langitems':sorted(extra-items),'bees':sorted(bees)},open(out,'w',encoding='utf-8'))
json.dump({'en':en,'es':es,'modname':v.modname},open(sys.argv[3],'w',encoding='utf-8'))
print(len(R),{k:len(x) for k,x in T.items()},'langitems',len(extra-items),'bees',len(bees))
# tablas de botin que usan las macetas
def items_of(j,o):
    if isinstance(j,dict):
        if j.get('type')=='minecraft:item' and j.get('name'):
            n=''; c=j.get('conditions') or []; f=next((x for x in j.get('functions',[]) if 'set_count' in str(x.get('function')) and isinstance(x.get('count'),(int,float))),None)
            ch=next((x.get('chance') for x in c if 'random_chance' in str(x.get('condition')) and isinstance(x.get('chance'),(int,float))),None)
            o.append(j['name']+(f'*{int(f["count"])}' if f and f['count']>1 else '')+(f'%{round(ch*100,2)}' if ch and ch<1 else ''))
        for x in j.values(): items_of(x,o)
    elif isinstance(j,list):
        for x in j: items_of(x,o)
    return o
L={}
for r in R.values():
    for d in r.get('drops') or []:
        t=isinstance(d,dict) and d.get('table_id')
        if t and t not in L:
            a,b=t.split(':'); p=f'data/{a}/loot_table/{b}.json'; L[t]=list(dict.fromkeys(items_of(v.js(p),[]))) if p in v.f else []
j=json.load(open(out,encoding='utf-8')); j['loot']=L; json.dump(j,open(out,'w',encoding='utf-8')); print('loot',len(L))
