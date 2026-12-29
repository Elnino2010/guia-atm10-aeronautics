import sys,time,re,collections; sys.path.insert(0,sys.argv[1]); sys.stdout.reconfigure(encoding='utf-8')
from vfs import *
t=time.time(); v=VFS(); print('vfs',len(v.f),time.time()-t,'mods',len(v.mods)); en,es=langs(v); print(len(en),len(es),time.time()-t)
it=set()
for n in v.names:
    m=re.match(r'assets/([^/]+)/models/item/(.+)\.json$',n)
    if m and (f'item.{m[1]}.{m[2]}'.replace('/','.') in en or f'block.{m[1]}.{m[2]}'.replace('/','.') in en): it.add(m[1]+':'+m[2])
print('items',len(it)); par=collections.Counter(); ld=collections.Counter()
json.dump(sorted(it),open(sys.argv[2],"w"))
for i in it:
    a,b=i.split(':'); j=v.js(f'assets/{a}/models/item/{b}.json'); par[str(j.get('parent'))[:40]]+=1
    if 'loader' in j: ld[str(j['loader'])]+=1


