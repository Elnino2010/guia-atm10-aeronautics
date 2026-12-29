"""Libros y guias (Patchouli, Modonomicon, GuideME, Immersive Engineering, Oracle, Herbs) -> JSON por libro."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from markdown_it import MarkdownIt
MD=MarkdownIt('commonmark',{'html':False}).enable(['table','strikethrough'])
def main(cache,out,comm):
    c=Ctx(cache,out,comm); v=c.v; rid={r['id'] for r in c.q['recipes']}; B=[]; st=collections.Counter(); refs=set(); by=collections.defaultdict(list)
    for n in v.names:
        p=n.split('/')
        if len(p)>2: by[p[0]+'/'+p[1]+'/'+p[2]].append(n)
    def ref(x): # devuelve id de objeto
        if isinstance(x,list): x=x[0] if x else ''
        if isinstance(x,dict): x=x.get('item') or x.get('id') or ('#'+x['tag'] if x.get('tag') else '')
        x=re.sub(r'[\[{].*$','',str(x)).split('#')[0] if not str(x).startswith('#') else str(x); x=x.split(',')[0].strip()
        if x.startswith('tag:'): x='#'+x[4:]
        if x and x[0]!='#':
            if ':' not in x: x='minecraft:'+x
            refs.add(x)
        return x
    def rec(r):
        r=str(r); return f'<div class=rc data-r="{esc(r)}"></div>' if r in rid else ''
    def im(p,w=None):
        a,b=(p.split(':',1) if ':' in p else('minecraft',p)); b=b if b.endswith('.png') else (b if b.startswith('textures/') else 'textures/'+b)+'.png'
        i=c.img(f'assets/{a}/{b}'); return f'<img class=bi loading=lazy src="{i[0]}" alt="">' if i else ''
    def tr(key,t):
        if not isinstance(t,str) or not t.strip(): return t or ''
        if re.fullmatch(r'[a-z0-9_]+(\.[a-z0-9_/-]+)+',t) and t in c.en:
            if t in c.es: st['es']+=1; return c.es[t]
            t=c.en[t]
        d=c.C.get(key,{}).get(norm(t))
        if d: st['es']+=1; return d
        st['en']+=1; return t
    # ---------- Patchouli
    PM={'br':'\n','br2':'\n\n','p':'\n\n','li':'\n • ','2br':'\n\n'}
    def pat(s,ns,book,mac):
        for _ in range(4):
            for a,b in mac.items(): s=s.replace(a,b)
        o=[];sp=False;cl=set();sty='';a_=False
        def rs():
            nonlocal sp
            if sp: o.append('</span>'); sp=False
        def op():
            nonlocal sp
            rs()
            if cl or sty: o.append(f'<span class="{" ".join(sorted(cl))}"'+(f' style="color:{sty}"' if sty else '')+'>'); sp=True
        for t in re.split(r'(\$\([^)]*\)|/\$)',s):
            m=re.fullmatch(r'\$\(([^)]*)\)',t)
            if t=='/$': m=re.match('()','')
            if not m: o.append(mc(t)); continue
            k=m[1]
            if k=='': cl=set();sty='';op()
            elif k in PM: o.append(PM[k].replace('\n','<br>'))
            elif re.fullmatch(r'li\d',k): o.append('<br>'+'&emsp;'*(int(k[2])-1)+' • ')
            elif k.startswith('l:'):
                rs(); u=k[2:]
                if u.startswith('http'): o.append(f'<a href="{esc(u)}" target=_blank rel=noopener>')
                else:
                    u=u.split('#')[0]; u=u.split(':',1)[1] if ':' in u else u; o.append(f'<a href="#/b/{esc(ns+"."+book)}/{esc(u)}">')
                a_=True
            elif k=='/l':
                rs()
                if a_: o.append('</a>'); a_=False
                op()
            elif k.startswith('k:'): o.append(f'<kbd>{esc(c.T(k[2:]) or c.T("key."+k[2:]) or pretty(k[2:].split(".")[-1]))}</kbd>')
            elif k.startswith('t:'): pass
            elif k in('/t','/c','playername'): o.append('Jugador' if k=='playername' else '')
            elif k.startswith('c:'): pass
            elif re.fullmatch('#[0-9a-fA-F]{3,6}',k): sty=k;op()
            elif re.fullmatch('[0-9a-f]',k): cl={x for x in cl if x[0]=='f'}|{'c'+k};sty='';op()
            elif k in('l','bold'): cl|={'fl'};op()
            elif k in('o','italic','italics'): cl|={'fo'};op()
            elif k in('n','underline'): cl|={'fn'};op()
            elif k in('m','strike'): cl|={'fm'};op()
            elif k in('item','thing','obf','nocolor','reset'): cl={'c6'} if k=='item' else {'c2'} if k=='thing' else set();op()
        rs(); 
        if a_: o.append('</a>')
        return ''.join(o)
    ROOT=collections.defaultdict(lambda:{'e':{},'c':{}})
    for n in v.names:
        m=re.match(r'(?:assets|data)/([^/]+)/patchouli_books/([^/]+)/(book\.json|en_us/(categories|entries)/(.+)\.json)$',n)
        if m:
            b=ROOT[(m[1],m[2])]
            try: j=v.js(n)
            except Exception: st['roto']+=1; continue
            if m[3]=='book.json': b['b']=j
            else: b['c' if m[4]=='categories' else 'e'][m[5]]=j
    IG={'type','advancement','flag','anchor','border','url','link_text','title','text','heading','name','header'}
    def ppage(p,key,ns,book,mac):
        if isinstance(p,str): return f'<p>{pat(tr(key,p),ns,book,mac)}</p>'
        ty=str(p.get('type','text')).split(':')[-1]; h=[]
        t=p.get('title') or p.get('heading') or (p.get('name') if ty not in('entity',) else '') or p.get('header')
        if isinstance(t,str) and t: h.append(f'<h3>{pat(tr(key,t),ns,book,mac)}</h3>')
        for k,x in p.items():
            if k in IG or x in(None,'',[]): continue
            if k in('images','image','texture') or k.startswith('image'):
                h+= [im(y) for y in(x if isinstance(x,list) else [x]) if isinstance(y,str)]
            elif re.match(r'recipes?\d*$',k) or k.startswith('recipe'):
                L=x if isinstance(x,list) else [x]; g=[rec(y) for y in L if isinstance(y,str)]; h+=g
            elif k in('item','items','input','output','icon','inputs','outputs') or re.match(r'item\d',k):
                if isinstance(x,str): x=[x] if x.startswith('tag') or '{' in x or '[' in x else x.split(',')
                xs=[ref(y) for y in(x if isinstance(x,list) else [x])]; h.append('<div class=its>'+''.join(ispan(y) for y in xs if y)+'</div>')
            elif k=='entries' and isinstance(x,list): h.append(''.join(f'<p><b>{esc(tr(key,y[0]))}</b>: {pat(tr(key,y[1]),ns,book,mac)}</p>' for y in x if isinstance(y,list) and len(y)>1))
            elif k=='entity': h.append(f'<p class=mut>Criatura: {esc(ent(str(x)))}</p>')
            elif isinstance(x,str) and k in('subtitle','description','text2','bottom_text','caption','flavor','footer'): h.append(f'<p>{pat(tr(key,x),ns,book,mac)}</p>')
            elif k=='multiblock' and isinstance(x,dict): h.append(mb(x))
            elif k=='multiblock_id': h.append('')
        if isinstance(p.get('text'),str): h.append(f'<p>{pat(tr(key,p["text"]),ns,book,mac)}</p>')
        if p.get('url'): h.append(f'<p><a href="{esc(p["url"])}" target=_blank rel=noopener>{esc(tr(key,p.get("link_text") or p["url"]))}</a></p>')
        return ''.join(h)
    def ent(x): x=re.sub(r'\{.*','',x); a=x.split(':'); return c.T(f'entity.{a[0]}.{a[-1]}') or pretty(a[-1])
    def mb(x):
        pt=x.get('pattern'); mp=x.get('mapping') or {}
        if not pt: return ''
        cnt=collections.Counter(ch for L in pt for r in (L if isinstance(L,list) else [L]) for ch in r); h='<div class=mb><b>Estructura (capas de arriba abajo)</b><div class=mbl>'
        for L in pt: h+='<pre>'+esc('\n'.join(L if isinstance(L,list) else [L]))+'</pre>'
        h+='</div><ul>'
        for k,b in mp.items():
            b=b if isinstance(b,str) else (b.get('block') or b.get('tag') or b.get('display') or '') if isinstance(b,dict) else ''
            b=re.sub(r'[\[{].*','',str(b))
            if b and b not in('ANY','AIR','air','minecraft:air'): h+=f'<li><code>{esc(k)}</code> ×{cnt[k]} {ispan(ref(b)) if b[0]!="#" else esc(b)}</li>'
        return h+'</ul></div>'
    def save(bid,name,sub,icon,cats,ents,intro='',mod=''):
        cats=[x for x in cats if any(e['c']==x['i'] for e in ents) or any(y.get('p')==x['i'] for y in cats)]
        json.dump({'n':name,'u':sub,'in':intro,'c':cats,'e':ents},open(f'{out}/data/b/{bid}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
        B.append([bid,name,sub,icon,len(ents),mod,[[e['i'],plain(e['n'])] for e in ents]])
    os.makedirs(out+'/data/b',exist_ok=True)
    for (ns,book),b in sorted(ROOT.items()):
        if not b['e']: continue
        key=f'@patchouli__{ns}__{book}'; bj=b.get('b',{}); mac={'$(obf)':'','<br>':'$(br)',**{k:str(x) for k,x in(bj.get('macros') or {}).items() if k.isascii()}}
        cid=lambda x:(x or '').split(':',1)[-1]
        cats=[{'i':k,'n':pat(tr(key,j.get('name','')),ns,book,mac),'d':pat(tr(key,j.get('description','')),ns,book,mac),'ic':ref(j.get('icon','')),'p':cid(j.get('parent')) or None,'s':j.get('sortnum',0)} for k,j in b['c'].items()]
        ents=[]
        for k,j in b['e'].items():
            ents.append({'i':k,'n':pat(tr(key,j.get('name','')),ns,book,mac),'ic':ref(j.get('icon','')),'c':cid(j.get('category')),'s':j.get('sortnum',0),'h':''.join(f'<section>{ppage(p,key,ns,book,mac)}</section>' for p in j.get('pages',[]) if ppage(p,key,ns,book,mac))})
        ents.sort(key=lambda e:(e['s'],plain(e['n']))); cats.sort(key=lambda e:e['s'])
        nm=c.T(bj.get('name','')) or tr(key,bj.get('name','')) or c.mn.get(ns,ns); 
        nm={'allthemodium_book':'Guía de Allthemodium'}.get(nm,nm); nm=clean(nm) if not re.fullmatch(r'[\w.]+\.[\w.]+',nm) else c.mn.get(ns,ns)
        md=c.mn.get(ns,ns); save(f'{ns}.{book}',nm,md,ref(ents[0]['ic']) if ents else '',cats,ents,pat(tr(key,bj.get('landing_text','')),ns,book,mac),ns)
    # ---------- Modonomicon
    def mdn(s,bid):
        s=re.sub(r'\[([^\]]*)\]\((entry|category|item|book|command)://([^)]*)\)',lambda m:(f'\ue000{m[3].split(":",1)[-1] if ":" in m[3] else m[3]}\ue001{m[1]}\ue002' if m[2]=='entry' else f'\ue003{m[3]}\ue001{m[1]}\ue002' if m[2]=='item' else m[1]),s)
        s=re.sub(r'\[#\]\(([0-9a-fA-F]*)\)','',s); s=s.replace('\\\n','  \n').replace('++','')
        h=MD.render(s)
        h=re.sub('\ue000([^\ue001]*)\ue001([^\ue002]*)\ue002',lambda m:f'<a href="#/b/{bid}/{m[1].split("/",1)[1] if m[1].split("/",1)[0]==bid.split(".",1)[1] and "/" in m[1] else m[1]}">{m[2]}</a>',h)
        return re.sub('\ue003([^\ue001]*)\ue001([^\ue002]*)\ue002',lambda m:ispan(ref(m[1]),html.unescape(m[2]) or None),h)
    MO=collections.defaultdict(lambda:{'e':{},'c':{}})
    for n in v.names:
        m=re.match(r'data/([^/]+)/modonomicon/books/([^/]+)/(book\.json|(categories|entries)/(.+)\.json)$',n)
        if m: MO[(m[1],m[2])][{'b':'b','c':'c','e':'e'}[m[3][0]]] = v.js(n) if m[3]=='book.json' else {**MO[(m[1],m[2])][m[3][0]],m[5]:v.js(n)}
    for (ns,book),b in MO.items():
        bid=f'{ns}.{book}'; key=f'@modonomicon__{ns}__{book}'; X=lambda t:(X(t.get('translate') or t.get('text','')) if isinstance(t,dict) else tr(key,t))
        cats=[{'i':k,'n':esc(X(j.get('name',''))),'d':'','ic':ref(j.get('icon') if not isinstance(j.get('icon'),dict) or 'item' in j['icon'] or 'id' in j['icon'] else ''),'p':None,'s':j.get('sort_number',0)} for k,j in b['c'].items()]; ents=[]
        for k,j in b['e'].items():
            H=[]
            for p in j.get('pages',[]):
                h=''; t=p.get('title') or p.get('title1')
                if t and X(t).strip(): h+=f'<h3>{mdn(X(t),bid)[3:-5]}</h3>'
                if p.get('item'): r=ref(p['item']); h+=f'<div class=its>{ispan(r)}</div>' if r else ''
                for i in p.get('images',[]): h+=im(i)
                for q in p: 
                    if q.startswith('recipe_id') and p[q]: h+=rec(p[q])
                if p.get('multiblock_id'):
                    a,z=(p['multiblock_id'] if ':' in p['multiblock_id'] else ns+':'+p['multiblock_id']).split(':',1); f=f'data/{a}/modonomicon/multiblocks/{z}.json'
                    if f in v.f: x=v.js(f); h+=mb({'pattern':x.get('pattern'),'mapping':x.get('mapping')})
                if p.get('entity_id'): h+=f'<p class=mut>Criatura: {esc(ent(p["entity_id"]))}</p>'
                if p.get('text') and X(p['text']).strip(): h+=mdn(X(p['text']),bid)
                if h: H.append(f'<section>{h}</section>')
            i=j.get('icon'); ents.append({'i':k,'n':esc(X(j.get('name',''))),'ic':ref(i) if isinstance(i,str) or isinstance(i,dict) and('item' in i or 'id' in i) else '','c':str(j.get('category','')).split(':')[-1],'s':j.get('sort_number',0),'h':''.join(H)})
        ents.sort(key=lambda e:e['s']); cats.sort(key=lambda e:e['s']); bn=X((b.get('b') or {}).get('name','')) if isinstance(b.get('b'),dict) else book
        save(bid,clean(bn),c.mn.get(ns,ns),next((i for i in(f'{ns}:{book}',) if i in c.items),ents[0]['ic']),cats,ents,'',ns)
    # ---------- Markdown (GuideME y Oracle)
    def front(t):
        m=re.match(r'\s*---\s*\n(.*?)\n---\s*(?:\n|$)',t,re.S); d={}
        if m:
            t=t[m.end():]
            for k in('title','parent','icon','position','id'):
                x=re.search(rf'^\s*{k}:\s*(.+?)\s*$',m[1],re.M)
                if x: d[k]=x[1].strip('\'"')
        return d,t
    def guide(t,key,ns,base,link,imgf):
        t=re.sub(r'<!--.*?-->|\{/\*.*?\*/\}','',t,flags=re.S); T=[]
        def tok(h): T.append(h); return f'\ue010{len(T)-1}\ue011'
        idn=lambda x:x if ':' in x else ns+':'+x
        at=lambda s,k:(re.search(rf'\b{k}=(?:"([^"]*)"|\'([^\']*)\'|\{{([^}}]*)\}})',s) or [None]*4)
        def ga(s,*ks):
            for k in ks:
                m=at(s,k)
                if m[0]: return next(x for x in m.groups() if x is not None)
        def tag(m):
            n,a=m[1],m[2] or ''; i=ga(a,'id','location')
            if n in('ItemImage','BlockImage') and i: return tok('<span class=its>'+ispan(ref(idn(i)))+'</span>')
            if n in('ItemLink','ItemIcon','BlockLink') and i: return tok(ispan(ref(idn(i))))
            if n in('Recipe',) and i: return tok(rec(idn(i)))
            if n in('RecipeFor','RecipesFor','CraftingRecipe') and i: return tok(f'<div class=rc data-f="{esc(ref(idn(i)))}"></div>')
            if n=='ModAsset' and i: return tok(imgf(i))
            if n in('FloatingImage','Image','img') and ga(a,'src'): return tok(imgf(ga(a,'src')))
            if n=='ImportStructure': return tok('')
            if n in('Asset',) and i: return tok(imgf(i))
            if n in('KeyBind',) and i: return tok(f'<kbd>{esc(c.T(i) or i)}</kbd>')
            if n=='br': return '  \n'
            if n in('SubPages','CategoryIndex'): return ''
            if n in('PrefabObtaining','CommandLink'): return ''
            return ''
        t=re.sub(r'<GameScene.*?(?:</GameScene>|/>\s*$)',lambda m:tok('<p class=mut>(Escena 3D interactiva: solo se ve dentro del juego)</p>'),t,flags=re.S|re.M)
        t=re.sub(r'<(?:Callout|callout)([^>]*)>(.*?)</(?:Callout|callout)>',lambda m:'\n\n> '+re.sub(r'\n\s*','\n> ',m[2].strip())+'\n\n',t,flags=re.S)
        t=re.sub(r'<([A-Za-z]+)((?:\s+[\w:.-]+(?:=(?:"[^"]*"|\'[^\']*\'|\{[^}]*\}))?)*)\s*/?>',tag,t); t=re.sub(r'</[A-Za-z]+>','',t)
        # traduccion por bloques
        D=c.C.get(key,{})
        if D:
            R=[]
            for blk in re.split(r'(\n\s*\n)',t):
                L=[];cur=None
                for ln in blk.split('\n'):
                    m=re.match(r'^(\s*(?:[-*+]|\d+[.)]|#+|>)?\s*)(.*)$',ln)
                    if cur is not None and not re.match(r'\s*(?:[-*+] |\d+[.)] |#|>|\|)',ln) and ln.strip(): cur[1]+=' '+ln.strip()
                    else: cur=[m[1],m[2].strip()]; L.append(cur)
                o=[]
                for a,x in L:
                    d=D.get(norm(x)) or marks(x,key,D)
                    if x and re.search('[A-Za-z]{3}',re.sub('\ue010\\d+\ue011','',x)): st['es' if d else 'en']+=1
                    o.append(a+(d or x))
                R.append('\n'.join(o))
            t=''.join(R)
        else: st['en']+=1
        h=MD.render(t)
        h=re.sub(r'<img src="([^"]*)" alt="[^"]*"[^>]*>',lambda m:imgf(html.unescape(m[1])) if not m[1].startswith('http') else '',h)
        h=re.sub(r'<a href="([^"]*)"',lambda m:f'<a href="{m[1]}" target=_blank rel=noopener' if m[1].startswith('http') else f'<a href="{link(html.unescape(m[1]))}"',h)
        return re.sub('\ue010(\\d+)\ue011',lambda m:T[int(m[1])],h)
    NN={}; TK=re.compile('\ue010\\d+\ue011|`[^`]+`|!\\[[^\\]]*\\]\\([^)]*\\)|\\[([^\\]]*)\\]\\(([^)]*)\\)')
    def marks(x,key,D):
        """las traducciones guardan enlaces como <l1>..</l1> y objetos o codigo como <t2>"""
        if key not in NN:
            NN[key]={}
            for k,y in D.items(): NN[key].setdefault(re.sub(r'<(/?[lt])\d+>',r'<\1>',k),(k,y))
        tk=[]
        def sub(m):
            if m[1] is not None: tk.append(('l',m[2])); return f'<l>{m[1]}</l>'
            tk.append(('t',m[0])); return '<t>'
        q=NN[key].get(norm(TK.sub(sub,x)))
        if not q or not tk: return None
        ids=re.findall(r'<([lt]\d+)>',q[0]); M=dict(zip(ids,tk))
        if len(ids)!=len(tk) or set(re.findall(r'<([lt]\d+)>',q[1]))!=set(ids): return None
        r=re.sub(r'<(l\d+)>\s*(.*?)\s*</\1>',lambda m:f'[{m[2]}]({M[m[1]][1]})',q[1],flags=re.S)
        r=re.sub(r'<(t\d+)>',lambda m:M[m[1]][1],r)
        return None if re.search(r'</?l\d+>',r) else r
    def rel(base,p):
        if p.startswith('/'): return p[1:]
        return os.path.normpath(os.path.join(os.path.dirname(base),p)).replace('\\','/')
    G=collections.defaultdict(dict)
    for n in v.names:
        if not n.endswith(('.md','.mdx')): continue
        m=re.match(r'assets/([^/]+)/(ae2guide|mi_guidebook|guides/[^/]+/[^/]+)/(.+)\.md$',n)
        if m and not re.match(r'_[a-z]{2}_[a-z]{2}/',m[3]): G[(m[1],m[2])][m[3]]=n
        m=re.match(r'assets/oracle_index/books/([^/]+)/(.+)\.mdx$',n)
        if m and '/translated/' not in '/'+m[2]: G[(m[1],'oracle')][re.sub(r'^\.?content/','',m[2])]=n
    AE={k:x for (ns,k0),d in G.items() if k0=='ae2guide' for k,x in d.items()}
    names={'mi_guidebook':'Guía de Modern Industrialization'}
    for (ns,k0),d in sorted(G.items()):
        bid=f'{ns}.guia'; key='@guideme__'+ns+'__'+k0.replace('/','__'); 
        if k0=='mi_guidebook': key='@guideme__modern_industrialization__mi_guidebook'
        P={}; root=f'assets/{ns}/{k0}/' if k0!='oracle' else f'assets/oracle_index/books/{ns}/'
        for k,n in d.items():
            f,t=front(v.read(n).decode('utf-8','replace')); P[k]=(f,t)
        def link(u,k=None): 
            u=u.split('#')[0]
            if u.startswith('@'): return '#/i/'+u[1:]
            if ':' in u and not u.startswith('http'):
                a,z=u.split(':',1); return f'#/b/{a}.guia/{re.sub(chr(92)+".mdx?$","",z)}'
            q=re.sub(r'\.mdx?$','',rel(cur,u)); 
            if q in d or k0!='ae2guide': return f'#/b/{bid}/{q}'
            o=next((a for (a,b),e in G.items() if b=='ae2guide' and q in e),None); return f'#/b/{o or ns}.guia/{q}'
        def imgf(u):
            if ':' in u:
                a,z=u.split(':',1); cand=[f'assets/oracle_index/books/{a}/.assets/{z}.png',f'assets/oracle_index/books/{a}/.assets/item/{z}.png',f'assets/oracle_index/books/{a}/.assets/{a}/{z}.png',f'assets/{a}/{k0}/{z}',f'assets/{a}/textures/{z}.png']
            else: cand=[root+rel(cur,u),root+u.lstrip('/')]
            f=next((x for x in cand if x in v.f),None)
            if not f:
                e=re.sub(r'^.*:','',u).split('/')[-1]; e=e if '.' in e else e+'.png'; f=next((x for x in by.get(f'assets/oracle_index/books' if k0=='oracle' else f'assets/{ns}/{k0.split("/")[0]}',[]) if x.endswith('/'+e) and x.startswith(root)),None)
            i=c.img(f) if f else None; return f'<img class=bi loading=lazy src="{i[0]}" alt="">' if i else ''
        ents=[]; cats={}
        for k,(f,t) in P.items():
            cur=k; ti=f.get('title') or (re.search(r'^#\s+(.+)$',t,re.M) or [0,pretty(k)])[1]; ti=c.C.get(key,{}).get(norm(ti),ti)
            pa=f.get('parent'); ca=re.sub(r'\.md$','',pa) if pa else ('/'.join(k.split('/')[:-1]) if '/' in k else '')
            if ca not in cats:
                pt=P.get(ca,({},''))[0].get('title') if ca else 'Inicio'; pt=c.C.get(key,{}).get(norm(pt or ''),pt) or pretty(ca); cats[ca]={'i':ca or '.','n':esc(pt),'d':'','ic':'','p':None,'s':float(re.sub('[^0-9.-]','',P.get(ca,({},''))[0].get('position','0')) or 0) if ca else -1e9}
            ic=f.get('icon') or f.get('id') or ''; ic=ic if ':' in ic or not ic else ns+':'+ic
            ents.append({'i':k,'n':esc(ti),'ic':ref(ic) if ic else '','c':ca or '.','s':float(re.sub('[^0-9.-]','',f.get('position','0')) or 0),'h':guide(t,key,ns,k,link,imgf)})
        ents.sort(key=lambda e:(e['s'],e['n'])); md=c.mn.get(ns) or c.mn.get(ns.replace('_','')) or pretty(ns)
        save(bid,names.get(k0,'Guía de '+md),md,next((e['ic'] for e in ents if e['ic']),''),sorted(cats.values(),key=lambda x:x['s']),ents,'',ns)
    # ---------- Immersive Engineering
    R0='assets/immersiveengineering/manual/'; A=v.js(R0+'autoload.json'); cats=[];ents=[];key='@manual__immersiveengineering__manual'
    def ie(k,cat,s):
        if f'{R0}en_us/{k}.txt' not in v.f: return
        L=v.read(f'{R0}en_us/{k}.txt').decode('utf-8','replace').replace('\r','').split('\n',2)+['','']; J=v.js(f'{R0}{k}.json') if f'{R0}{k}.json' in v.f else {}
        D=c.C.get(key,{})
        def bl(m):
            j=J.get(m[1]) or {}; h=''
            def w(x):
                nonlocal h
                if isinstance(x,dict):
                    if isinstance(x.get('recipe'),str): r=x['recipe']; h+=rec(r if ':' in r else 'immersiveengineering:'+r)
                    elif isinstance(x.get('item'),(str,dict)): h+='<div class=its>'+ispan(ref(x['item']))+'</div>'
                    elif isinstance(x.get('location') or x.get('image'),str): h+=im(str(x.get('location') or x.get('image')))
                    else: [w(y) for y in x.values()]
                elif isinstance(x,list): [w(y) for y in x]
            w(j); 
            if isinstance(j,dict) and j.get('type')=='multiblock': h+=f'<p class=mut>(Multibloque: {esc(pretty(str(j.get("name","")).split("/")[-1]))}; el plano 3D solo se ve en el juego)</p>'
            return f'\ue020{h}\ue021'
        t=re.sub(r'<config;[^>]*>','(valor de configuración)',L[2]); o=[]
        for q in t.split('\n'):
            y=D.get(norm(q)) ; z=re.sub(r'^(<&[^>]+>)+','',q); 
            if not y and z!=q and norm(z) in D: y=q[:len(q)-len(z)]+D[norm(z)]
            if q.strip(): st['es' if y else 'en']+=1
            o.append(y or q)
        t='\n'.join(o); parts=re.split(r'(<&[^>]+>)',t); h=''
        for p in parts:
            m=re.fullmatch(r'<&([^>]+)>',p)
            if m: h+=bl(m)[1:-1]; continue
            p=re.sub(r'<link;([^;>]+);([^;>]+)[^>]*>',lambda m:f'\ue030{m[1].split(":")[-1]}\ue031{m[2]}\ue032',p); p=re.sub(r'<keybind;([^>]+)>',lambda m:c.T(m[1]) or m[1],p); p=p.replace('<br>','\n').replace('<np>','\n')
            h+=re.sub('\ue030([^\ue031]*)\ue031([^\ue032]*)\ue032',lambda m:f'<a href="#/b/immersiveengineering.manual/{m[1]}">{m[2]}</a>',mc(p))
        ents.append({'i':k,'n':esc(D.get(norm(L[0]),L[0])),'ic':'','c':cat,'s':s,'h':(f'<p class=mut>{esc(D.get(norm(L[1]),L[1]))}</p>' if L[1] else '')+f'<section>{h}</section>'})
    def walk(d,cat):
        for i,e in enumerate(d.get('entry_list',[])):
            if isinstance(e,dict): e=e.get('source') or e.get('name') or ''
            ie(e.split(':')[-1],cat,i)
    walk(A,'.'); cats.append({'i':'.','n':'Inicio','d':'','ic':'','p':None,'s':-1})
    CN={'resources':'Recursos','tools':'Herramientas','storage_transport':'Almacenamiento y transporte','heavy_machines':'Maquinaria pesada','simple_machines':'Máquinas simples','electricity':'Electricidad','construction':'Construcción','energy':'Energía'}
    def sub(d,par):
        for k,x in d.items():
            if isinstance(x,dict) and k not in('entry_list',):
                i=(par+'/' if par else '')+k; cats.append({'i':i,'n':CN.get(k) or esc(c.T(f'manual.immersiveengineering.{k}') or pretty(k)),'d':'','ic':'','p':par or None,'s':x.get('category_weight',0)}); walk(x,i); sub(x,i)
    sub(A,''); save('immersiveengineering.manual','Manual del ingeniero','Immersive Engineering','immersiveengineering:manual',cats,ents,'','immersiveengineering')
    # ---------- Herbs & Harvest
    ents=[]
    for n in sorted(x for x in v.names if x.startswith('assets/herbsandharvest/books/chapters/') and x.endswith('.json')):
        k=n.split('/')[-1][:-5]
        try: j=v.js(n)
        except Exception: continue
        def X(t): return clean(tr('@herbs',t))
        def he(x):
            if isinstance(x,list): return ''.join(map(he,x))
            if not isinstance(x,dict): return ''
            h=''; 
            for q in('title','heading'):
                if isinstance(x.get(q),str): h+=f'<h3>{esc(X(x[q]))}</h3>'
            for q in('summary','literal_text','text','caption','translatable_text','translation_key','description'):
                if isinstance(x.get(q),str): h+=f'<p{" class=mut" if q=="caption" else ""}>{mc(X(x[q]))}</p>'
            if isinstance(x.get('image_path'),str): h+=im('herbsandharvest:'+x['image_path'])
            for q in('item','item_id','block'):
                if isinstance(x.get(q),str): h+='<div class=its>'+ispan(ref(x[q]))+'</div>'
            if isinstance(x.get('items'),list): h+='<div class=its>'+''.join(ispan(ref(y)) for y in x['items'] if isinstance(y,(str,dict)))+'</div>'
            for q in('recipe','recipe_id'):
                if isinstance(x.get(q),str): h+=rec(x[q])
            for q in('elements','pages','content','sections','children','entries'): h+=he(x.get(q))
            return h
        ents.append({'i':k,'n':esc(c.T(f'herbsandharvest.book.{k}.title') or pretty(k)),'ic':'','c':'.','s':0,'h':''.join(f'<section>{he(p)}</section>' for p in j.get('pages',[]))})
    if ents: save('herbsandharvest.guia','Guía de Herbs & Harvest',c.mn.get('herbsandharvest','Herbs & Harvest'),'',[{'i':'.','n':'Capítulos','d':'','ic':'','p':None,'s':0}],ents,'','herbsandharvest')
    B.sort(key=lambda b:b[2].lower()); json.dump(B,open(out+'/data/b/index.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); json.dump(sorted(refs),open(cache+'/brefs.json','w'))
    print('libros',len(B),'entradas',sum(b[4] for b in B),dict(st),dict(c.miss)); print([(b[0],b[1],b[4]) for b in B])
if __name__=='__main__': main(*sys.argv[1:4])
