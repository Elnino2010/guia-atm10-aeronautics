import json,re,html,os,sys,hashlib,io,zipfile,collections
from vfs import *
from voz import es as voz
from PIL import Image
esc=lambda s:html.escape(str(s),quote=True)
class Ctx:
    def __init__(s,cache,out,comm):
        s.v=VFS(); L=json.load(open(cache+'/lang.json',encoding='utf-8')); s.en,s.es,s.mn=L['en'],L['es'],L['modname']; s.out=out; s.imgs={}; s.q=json.load(open(cache+'/recipes.json',encoding='utf-8')); s.items=set(s.q['items']); s.tags=s.q['tags']; s.miss=collections.Counter()
        z=zipfile.ZipFile(comm); s.C=collections.defaultdict(dict)
        for var in('es_ar','es_uy','es_ve','es_ec','es_cl','es_mx','es_es'): # el ultimo gana
            for n in z.namelist():
                p=n.split('/')
                if len(p)==3 and p[1]==var and p[2].startswith('@'):
                    for sec in('ia','revisadas'):
                        for a,b in json.loads(z.read(n)).get(sec,{}).items():
                            if isinstance(b,str) and b.strip(): s.C[p[2][:-5]][norm(a)]=voz(b) if var=='es_ar' else b
    def name(s,i,l='es'):
        a,b=i.split(':',1); p=b.replace('/','.'); D=s.es if l=='es' else s.en
        for k in(f'item.{a}.{p}',f'block.{a}.{p}'):
            if l=='es' and k in s.es: return clean(s.es[k])
            if k in s.en: return clean(s.en[k])
        m=s.q['made'].get(i)
        if m and m.get('name'): return clean(m['name'])
        for suf,k in(('_essence','item.mysticalagriculture.mystical_essence'),('_seeds','item.mysticalagriculture.mystical_seeds'),('_augment','item.mysticalagriculture.augment')):
            if a.startswith('mystical') and b.endswith(suf):
                c=b[:-len(suf)]; n=D.get(f'crop.{a}.{c}') or s.en.get(f'crop.{a}.{c}') or D.get(f'augment.{a}.{c}') or pretty(c); return clean((D.get(k) or s.en.get(k,'%s')).replace('%s',n))
        c=re.sub(r'^(module|component|part)_','',b); c2=re.sub(r'_unit$','',c)
        for k in(f'{a}.glyph_name.{b}',f'module.{a}.{c}',f'module.{a}.{c2}',f'item.{a}.{c}',f'parttype.{a}.{c}',f'fluid_type.{a}.{b}',f'fluid.{a}.{b}',f'block.{a}.{b}_horizontal',f'item.{a}.{b}.name',f'{a}.{b}'):
            if k in D: return clean(D[k])
            if k in s.en: return clean(s.en[k])
        for col in COL:
            for t in(b.replace(col+'_','',1),b.replace('_'+col,'',1)):
                if t!=b:
                    for k in(f'item.{a}.{t}',f'block.{a}.{t}'):
                        if k in s.en: return clean(D.get(k) or s.en[k])+f' ({(D.get("color.minecraft."+col) or s.en.get("color.minecraft."+col,col)).lower()})'
        return pretty(b)
    def T(s,k): return s.es.get(k) or s.en.get(k)
    def img(s,p,maxw=900):
        """copia una textura a img/ y devuelve su ruta (o None)"""
        if p in s.imgs: return s.imgs[p]
        r=None
        if p in s.v.f:
            try:
                b=s.v.read(p); im=Image.open(io.BytesIO(b)); im=im.convert('RGBA'); 
                if p+'.mcmeta' in s.v.f and im.size[1]>im.size[0]: im=im.crop((0,0,im.size[0],im.size[0]))
                if im.size[0]>maxw: im=im.resize((maxw,im.size[1]*maxw//im.size[0]),Image.LANCZOS)
                o=io.BytesIO(); big=im.size[0]*im.size[1]>90000; im.save(o,'WEBP',quality=80 if big else 100,lossless=not big,method=4); d=o.getvalue(); h=hashlib.sha1(d).hexdigest()[:14]; f=f'img/{h}.webp'
                os.makedirs(s.out+'/img',exist_ok=True); open(s.out+'/'+f,'wb').write(d); r=(f,im.size[0],im.size[1])
            except Exception as e: s.miss['img '+type(e).__name__]+=1
        else: s.miss['img no existe']+=1
        s.imgs[p]=r; return r
COL='light_blue light_gray white orange magenta yellow lime pink gray cyan purple blue brown green red black'.split()
pretty=lambda b:b.split('/')[-1].replace('_',' ').strip().capitalize()
clean=lambda t:re.sub(r'§.','',t).strip()
norm=lambda t:re.sub(r'\s+',' ',t).strip()
def ispan(i,n=None): return f'<a class=it data-i="{esc(i)}">{esc(n) if n else ""}</a>'
def icon(i): return f'<i class=ic data-i="{esc(i)}"></i>'
def mc(s,links=True):
    """codigos & y § -> html seguro"""
    s=s.replace('\\n','\n'); out=[];o=False;st=set();col=None
    def cls(): return ' '.join(sorted(st)+([col] if col else []))
    for t in re.split(r'(\\&|[&§]#[0-9a-fA-F]{6}|[&§][0-9a-fk-orA-FK-OR]|\n)',s):
        if not t: continue
        if t=='\\&': t='&'
        elif t=='\n': out.append('<br>'); continue
        elif re.fullmatch(r'[&§]#[0-9a-fA-F]{6}',t): col='';out.append(f'</span><span style="color:{t[1:]}">' if o else f'<span style="color:{t[1:]}">');o=True;continue
        elif re.fullmatch(r'[&§][0-9a-fk-orA-FK-OR]',t):
            c=t[1].lower()
            if c=='r': st=set();col=None
            elif c in'0123456789abcdef': col='c'+c;st=set()
            elif c!='k': st=st|{'f'+c}
            if o: out.append('</span>');o=False
            if cls(): out.append(f'<span class="{cls()}">');o=True
            continue
        h=esc(t)
        if links: h=re.sub(r'https?://[^\s<&]+',lambda m:f'<a href="{m[0]}" target=_blank rel=noopener>{m[0]}</a>',h)
        out.append(h)
    r=''.join(out)+('</span>' if o else ''); return re.sub(r'<span[^>]*></span>','',r)
plain=lambda h:html.unescape(re.sub('<[^>]+>','',h))
