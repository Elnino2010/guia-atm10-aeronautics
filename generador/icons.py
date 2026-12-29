"""Dibuja el icono de cada objeto (plano o cubo isometrico) y los agrupa en laminas WebP."""
import sys,os,re,json,math,io,pickle,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from vfs import *
from multiprocessing import Pool
import numpy as np
from PIL import Image
N=32; V=None
def rl(x,d='minecraft'):
    return x if ':' in x else d+':'+x
def tex(p,_c={}):
    if p not in _c:
        a,b=rl(p).split(':',1)
        try:
            im=Image.open(io.BytesIO(V.read(f'assets/{a}/textures/{b}.png'))).convert('RGBA')
            w,h=im.size
            if h>w and f'assets/{a}/textures/{b}.png.mcmeta' in V.f: im=im.crop((0,0,w,w))
            if im.size[0]>128: im=im.resize((64,max(1,64*im.size[1]//im.size[0])),Image.BOX)
        except Exception: im=None
        if len(_c)>4000: _c.clear()
        _c[p]=im
    return _c[p]
def model(p,depth=0,_c={}):
    p=rl(p)
    if p in _c: return _c[p]
    a,b=p.split(':',1); r={'textures':{},'elements':None,'gui':None,'gen':b in('builtin/generated','item/generated'),'ent':b=='builtin/entity'}
    try: j=V.js(f'assets/{a}/models/{b}.json') if not b.startswith('builtin/') else {}
    except Exception: j={}
    if j.get('parent') and depth<12:
        q=model(j['parent'],depth+1); r={**q,'textures':dict(q['textures'])}
    for k,x in (j.get('textures') or {}).items():
        if isinstance(x,dict): x=x.get('sprite')
        if isinstance(x,str): r['textures'][k]=x
    if isinstance(j.get('elements'),list): r['elements']=j['elements']; r['gen']=False
    ch=j.get('children') or j.get('parts')
    if isinstance(ch,dict) and not r['elements']:
        E=[]
        for i,c in enumerate(ch.values()):
            m=None
            if isinstance(c,dict):
                m=model(c['parent'],depth+1) if c.get('parent') else None
                tx={**(m['textures'] if m else {}),**{k:x for k,x in (c.get('textures') or {}).items() if isinstance(x,str)}}
                els=c.get('elements') or (m and m['elements']) or []
                for e in els:
                    e=json.loads(json.dumps(e))
                    for f in e.get('faces',{}).values():
                        t=f.get('texture','').lstrip('#'); f['texture']='#c%d_%s'%(i,t)
                    E.append(e)
                for k,x in tx.items(): r['textures']['c%d_%s'%(i,k)]=('#c%d_%s'%(i,x[1:]) if x.startswith('#') else x)
        if E: r['elements']=E; r['gen']=False
    for k in('base','model'):
        if isinstance(j.get(k),dict) and not r['elements'] and j[k].get('parent'):
            q=model(j[k]['parent'],depth+1); r={**q,'textures':{**q['textures'],**r['textures']}}
    g=(j.get('display') or {}).get('gui')
    if g: r['gui']=g
    if len(_c)>20000: _c.clear()
    _c[p]=r; return r
def res(t,k):
    for _ in range(10):
        if not isinstance(k,str): return None
        if not k.startswith('#'): return k
        k=t.get(k[1:])
def rot(ax,d):
    a=math.radians(d); c,s=math.cos(a),math.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
FACE={ # esquinas en orden uv (0,0)(1,0)(1,1)(0,1)
'up':lambda a,b:[(a[0],b[1],a[2]),(b[0],b[1],a[2]),(b[0],b[1],b[2]),(a[0],b[1],b[2])],
'down':lambda a,b:[(a[0],a[1],b[2]),(b[0],a[1],b[2]),(b[0],a[1],a[2]),(a[0],a[1],a[2])],
'north':lambda a,b:[(b[0],b[1],a[2]),(a[0],b[1],a[2]),(a[0],a[1],a[2]),(b[0],a[1],a[2])],
'south':lambda a,b:[(a[0],b[1],b[2]),(b[0],b[1],b[2]),(b[0],a[1],b[2]),(a[0],a[1],b[2])],
'west':lambda a,b:[(a[0],b[1],a[2]),(a[0],b[1],b[2]),(a[0],a[1],b[2]),(a[0],a[1],a[2])],
'east':lambda a,b:[(b[0],b[1],b[2]),(b[0],b[1],a[2]),(b[0],a[1],a[2]),(b[0],a[1],b[2])]}
UV={'up':lambda a,b:[a[0],a[2],b[0],b[2]],'down':lambda a,b:[a[0],16-b[2],b[0],16-a[2]],'north':lambda a,b:[16-b[0],16-b[1],16-a[0],16-a[1]],
'south':lambda a,b:[a[0],16-b[1],b[0],16-a[1]],'west':lambda a,b:[a[2],16-b[1],b[2],16-a[1]],'east':lambda a,b:[16-b[2],16-b[1],16-a[2],16-a[1]]}
SH={'up':1,'down':.5,'north':.8,'south':.8,'west':.6,'east':.6}
def shade(im,k,tint=None):
    a=np.asarray(im).astype(np.float32); a=a.copy(); a[...,:3]*=k
    if tint: a[...,:3]*=np.array(tint)/255.
    return Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA')
GREEN=(124,189,107)
def iso(m,item):
    g=m['gui'] or {}; r=g.get('rotation',[30,225,0]); sc=(g.get('scale') or [.625]*3); tr=g.get('translation') or [0,0,0]
    R=rot('x',r[0])@rot('y',r[1])@rot('z',r[2]); S=N*2; out=Image.new('RGBA',(S,S)); F=[]
    for e in m['elements'][:400]:
        try: a,b=[float(x) for x in e['from']],[float(x) for x in e['to']]
        except Exception: continue
        er=e.get('rotation')
        for fn,f in (e.get('faces') or {}).items():
            if fn not in FACE: continue
            P=np.array(FACE[fn](a,b))
            if er and 'axis' in er:
                o=np.array(er.get('origin',[8,8,8]),float); P=(P-o)@rot(er['axis'],er.get('angle',0)).T+o
            Q=((P-8)/16*np.array(sc,float))@R.T; Q=Q+np.array(tr,float)/16
            X=(Q[:,0]+.5)*S; Y=(.5-Q[:,1])*S
            area=(X[1]-X[0])*(Y[3]-Y[0])-(X[3]-X[0])*(Y[1]-Y[0])
            if area<=.05: continue
            F.append((Q[:,2].mean(),X,Y,fn,f,a,b))
    F.sort(key=lambda x:x[0]); any_=False
    for _,X,Y,fn,f,a,b in F:
        t=res(m['textures'],f.get('texture')); im=t and tex(t)
        if not im: continue
        uv=f.get('uv') or UV[fn](a,b); W,H=im.size
        c=[(uv[0],uv[1]),(uv[2],uv[1]),(uv[2],uv[3]),(uv[0],uv[3])]; k=int(f.get('rotation',0)//90)%4; c=c[-k:]+c[:-k] if k else c
        c=[(x*W/16,y*H/16) for x,y in c]
        M=np.array([[X[i],Y[i],1] for i in(0,1,3)])
        try: A=np.linalg.solve(M,np.array([c[i][0] for i in(0,1,3)])); B=np.linalg.solve(M,np.array([c[i][1] for i in(0,1,3)]))
        except np.linalg.LinAlgError: continue
        u0,u1=sorted((c[0][0],c[2][0])); v0,v1=sorted((c[0][1],c[2][1]))
        yy,xx=np.mgrid[max(0,int(Y.min())):min(S,int(Y.max())+2),max(0,int(X.min())):min(S,int(X.max())+2)]
        if not xx.size: continue
        U=A[0]*(xx+.5)+A[1]*(yy+.5)+A[2]; Vv=B[0]*(xx+.5)+B[1]*(yy+.5)+B[2]; ok=(U>=u0-1e-3)&(U<=u1+1e-3)&(Vv>=v0-1e-3)&(Vv<=v1+1e-3)
        px=np.asarray(im)[np.clip(Vv,0,H-1).astype(int)if H>1 else np.zeros_like(xx),np.clip(U,0,W-1).astype(int)].astype(np.float32)
        px=px.copy(); px[...,:3]*=SH[fn]
        if f.get('tintindex',-1)>=0 and re.search('leav|grass|fern|vine|lily|stem|bush|clover',item): px[...,:3]*=np.array(GREEN)/255.
        px[...,3]*=ok; L=Image.fromarray(px.clip(0,255).astype(np.uint8),'RGBA')
        out.alpha_composite(L,(int(xx[0,0]),int(yy[0,0]))); any_=True
    return out.resize((N,N),Image.BOX) if any_ else None
def flat(ts,item):
    out=None
    for i,t in enumerate(ts):
        im=tex(t)
        if not im: continue
        if i==0 and re.search(r'leaves|grass$|fern$|vine$|lily_pad',item): im=shade(im,1,GREEN)
        w,h=im.size; k=N/max(w,h); im=im.resize((max(1,round(w*k)),max(1,round(h*k))),Image.NEAREST if k>=1 else Image.BOX)
        out=out or Image.new('RGBA',(N,N)); out.alpha_composite(im,((N-im.size[0])//2,(N-im.size[1])//2))
    return out
TX=None
def fuzzy(a,b):
    """objetos con modelo especial: modelo del blockstate o textura de nombre parecido"""
    global TX
    if TX is None:
        TX={}
        for n in V.f:
            m=re.match(r'assets/([^/]+)/textures/((?:item|block|items|blocks|machines|parts)/.*|models/item/.*)\.png$',n)
            if m: TX.setdefault(m[1],[]).append(m[2])
    n=b.split('/')[-1]; g=n
    for w in('basic_','advanced_','elite_','ultimate_','creative_','_block','_unit','module_','component_','part_'): g=g.replace(w,'')
    r=[]
    for x in TX.get(a,()):
        k=x.split('/')[-1]; full=x.replace('/','_')
        if k==n: s=0
        elif k in(n+'_front',n+'_side',n+'_0',n+'_off',n+'_icon',n+'_all',n+'_top',n+'_active',n+'_gui',n+'_inventory'): s=1
        elif x.split('/')[-2]==n and re.search('front|side|icon|base|all',k): s=2
        elif k.startswith(n) : s=3
        elif g and len(g)>3 and (k==g or x.split('/')[-2]==g): s=4
        elif g and len(g)>4 and k.startswith(g): s=5
        elif len(k)>5 and n.startswith(k): s=6
        elif g and len(g)>5 and g in full: s=7
        else: continue
        if re.search('emissive|overlay|_e$|glow|_n$|_s$|mask|particle|_led|ctm',x): s+=5
        r.append((s,len(x),x))
    return f'{a}:{min(r)[2]}' if r else None
def bstate(a,b):
    p=f'assets/{a}/blockstates/{b}.json'
    if p not in V.f: return None
    j=V.js(p); out=[]
    def w(o):
        if isinstance(o,dict):
            if isinstance(o.get('model'),str): out.append(o['model'])
            for x in o.values(): w(x)
        elif isinstance(o,list): [w(x) for x in o]
    w(j)
    return out[:4]
def icon(arg):
    it,mt=arg; a,b=it.split(':',1); im=None; how='-'
    try:
        m=model(f'{a}:item/{b}'); T=m['textures']
        if m['elements'] and not m['ent']: im=iso(m,it); how='iso'
        if not im:
            ls=[res(T,T[k]) for k in sorted((k for k in T if re.fullmatch(r'layer\d+',k)),key=lambda k:int(k[5:]))]
            ls=[x for x in ls if x]
            if ls: im=flat(ls,it); how='flat'
        if not im:
            c=[mt] if mt else []
            c+=[res(T,T[k]) for k in('all','side','front','texture','0','particle','cross','base') if k in T]+[res(T,x) for x in T.values()]
            if b.endswith('_bucket'): c.append('minecraft:item/bucket' if 'lava' not in b else 'minecraft:item/lava_bucket')
            if a=='mysticalagriculture': c+=['mysticalagriculture:item/mystical_essence','mysticalagriculture:item/inferium_essence'] if b.endswith('_essence') else ['mysticalagriculture:item/mystical_seeds','mysticalagriculture:item/inferium_seeds'] if b.endswith('_seeds') else []
            c+=[f'{a}:item/{b}',f'{a}:block/{b}',f'{a}:block/{b}_front',f'{a}:block/{b}_side',f'{a}:block/{b}_top']
            for t in c:
                if t and tex(t): im=flat([t],it); how='aprox'; break
        if im and not np.asarray(im)[...,3].any(): im=None
        if not im:
            for mm in bstate(a,b) or ():
                try:
                    m=model(mm if ':' in mm else 'minecraft:'+mm)
                    if m['elements']: im=iso(m,it); how='estado'
                except Exception: im=None
                if im and np.asarray(im)[...,3].any(): break
                im=None
        if not im:
            z=fuzzy(a,b)
            if z and tex(z): im=flat([z],it); how='parecido'
            if im and not np.asarray(im)[...,3].any(): im=None
    except Exception as e: how='err '+type(e).__name__
    return it,(im.tobytes() if im else None),how
def ini():
    global V; V=VFS()
if __name__=='__main__':
    q=json.load(open(sys.argv[1])); items=q['items'] if isinstance(q,dict) else q; MADE=q.get('made',{}) if isinstance(q,dict) else {}
    items=[(i,MADE.get(i,{}).get('tex')) for i in items]
    with Pool(10,ini) as p: R=p.map(icon,items,chunksize=200)
    import collections; print(collections.Counter(h if i else 'sin icono:'+h for _,i,h in R))
    pickle.dump({i:b for i,b,_ in R if b},open(sys.argv[2],'wb'),-1)
    print('sin icono ej',[i for i,b,_ in R if not b][:40]); print('aprox',[i for i,b,h in R if h=='aprox'][::60][:40])
