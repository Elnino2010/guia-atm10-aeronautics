"""Vista unificada de assets/ y data/ de vanilla + mods + kubejs + paquete de idioma."""
import zipfile,glob,json,re,io,os,sys,pickle
INST=os.environ['ATM_INSTANCE']; SKL=os.path.dirname(os.path.dirname(INST.rstrip('/')))
CACHE=os.environ.get('ATM_CACHE','')
_open={}
def zopen(ref):
    if ref not in _open:
        jar,nest=ref; z=zipfile.ZipFile(jar)
        for n in nest: z=zipfile.ZipFile(io.BytesIO(z.read(n)))
        _open[ref]=z
    return _open[ref]
class VFS:
    def __new__(c):
        s=object.__new__(c)
        if CACHE and os.path.exists(CACHE+'/vfs.pkl'): s.__dict__.update(pickle.load(open(CACHE+'/vfs.pkl','rb')))
        else:
            s.build()
            if CACHE: pickle.dump(s.__dict__,open(CACHE+'/vfs.pkl','wb'),-1)
        return s
    def build(s):
        s.f={}; s.multi={}; s.tagsrc={}; s.mods=set(['minecraft','neoforge','c']); s.modname={}
        for j in glob.glob(SKL+'/**/1.21.1*.jar',recursive=True):
            z=zipfile.ZipFile(j)
            if 'assets/minecraft/lang/en_us.json' in z.namelist(): s.add(z,(j.replace('\\','/'),())); break
        else: raise SystemExit('sin vanilla')
        nf=sorted(glob.glob(SKL+'/libraries/net/neoforged/neoforge/21.1.*/neoforge-*-universal.jar'),key=lambda p:int(re.search(r'21\.1\.(\d+)',p)[1]))
        if not nf: raise SystemExit('sin neoforge')
        s.add(zipfile.ZipFile(nf[-1]),(nf[-1].replace('\\','/'),()))
        for j in sorted(glob.glob(INST+'/mods/*.jar')): s.add(zipfile.ZipFile(j),(j.replace('\\','/'),()))
        for sub in('assets','data'):
            for d,_,fs in os.walk(INST+'/kubejs/'+sub):
                for x in fs:
                    p=os.path.join(d,x).replace('\\','/'); s.f[p[len(INST+'/kubejs/'):]]=(None,p)
        s.names=list(s.f)
    def add(s,z,ref):
        for n in z.namelist():
            if n.endswith('/'): continue
            if n.startswith(('assets/','data/')):
                if '/lang/' in n and n in s.f: s.multi.setdefault(n,[]).append(s.f[n])
                if re.match(r'data/[^/]+/tags/',n): s.tagsrc.setdefault(n,[]).append((ref,n))
                s.f[n]=(ref,n)
            elif n in('META-INF/neoforge.mods.toml','META-INF/mods.toml'):
                t=z.read(n).decode('utf-8','replace')
                for b in t.split('[[mods]]')[1:]:
                    b=b.split('[[')[0]
                    i=re.search(r'modId\s*=\s*["\']([^"\']+)',b); d=re.search(r'displayName\s*=\s*["\']([^"\']+)',b)
                    if i: s.mods.add(i[1]); s.modname[i[1]]=d[1] if d else i[1]
            elif n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
                try: s.add(zipfile.ZipFile(io.BytesIO(z.read(n))),(ref[0],ref[1]+(n,)))
                except zipfile.BadZipFile: pass
    def read(s,p):
        return rd(s.f[p])
    def js(s,p): return loads(s.read(p))
def rd(src): return zopen(src[0]).read(src[1]) if src[0] else open(src[1],'rb').read()
def loads(b):
    t=b.decode('utf-8-sig','replace') if isinstance(b,bytes) else b
    try: return json.loads(t,strict=False)
    except ValueError:
        t=re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/',lambda m:m[1] or '',t,flags=re.S); t=re.sub(r',(\s*[}\]])',r'\1',t)
        return json.JSONDecoder(strict=False).raw_decode(t.lstrip())[0]
def langs(v):
    en,es={},{}
    for d,l in((en,'en_us'),(es,'es_es')):
        for n in v.names:
            if re.match(r'assets/[^/]+/lang/'+l+r'\.json$',n):
                for src in v.multi.get(n,[])+[v.f[n]]:
                    try: j=loads(rd(src))
                    except Exception: continue
                    d.update({k:x for k,x in j.items() if isinstance(x,str)})
    ix=json.load(open(glob.glob(SKL+'/assets/indexes/17.json')[0]))['objects']['minecraft/lang/es_es.json']['hash']
    es={**json.load(open(f'{SKL}/assets/objects/{ix[:2]}/{ix}',encoding='utf-8')),**es}
    z=zipfile.ZipFile(INST+'/resourcepacks/ATM10Aero-Espanol-2.zip')
    for n in z.namelist():
        if n.endswith('es_es.json'): es.update(json.loads(z.read(n)))
    return en,es
