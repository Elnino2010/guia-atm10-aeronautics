"""Libro de misiones -> JSON por capitulo."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import glob
class SN:
    R=re.compile(r'\s*(?:([{}\[\]:,;])|"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\'|([^\s{}\[\]:,;"]+))',re.S)
    def __init__(s,t): s.t=[m for m in s.R.finditer(t)]; s.i=0
    def nx(s): m=s.t[s.i]; s.i+=1; return m
    def pk(s): return s.t[s.i][1] if s.i<len(s.t) else None
    def val(s):
        m=s.nx()
        if m[1]=='{':
            d={}
            while s.pk()!='}':
                if s.pk()==',': s.i+=1; continue
                k=s.nx(); k=k[2] if k[2] is not None else k[4] if k[4] else k[3]
                assert s.nx()[1]==':'; d[k]=s.val()
            s.i+=1; return d
        if m[1]=='[':
            a=[]
            if s.t[s.i][4] in('I','B','L') and s.t[s.i+1][1]==';': s.i+=2
            while s.pk()!=']':
                if s.pk()==',': s.i+=1; continue
                a.append(s.val())
            s.i+=1; return a
        if m[2] is not None or m[3] is not None: 
            t=m[2] if m[2] is not None else m[3]
            return re.sub(r'\\(.)',lambda x:{'n':'\n','t':'\t'}.get(x[1],x[1] if x[1] in'"\\\'' else '\\'+x[1]),t)
        t=m[4]
        if t in('true','false'): return t=='true'
        n=re.fullmatch(r'([-+]?[\d.]+(?:[eE][-+]?\d+)?)[bslfdBSLFD]?',t); 
        return (float(n[1]) if '.' in n[1] or 'e' in n[1].lower() else int(n[1])) if n and n[1] not in'.+-' else t
def main(cache,out,comm):
    c=Ctx(cache,out,comm); Q=INST+'/config/ftbquests/quests/'; rd=lambda p:SN(open(p,encoding='utf-8').read()).val()
    en=rd(Q+'lang/en_us.snbt'); es=rd(Q+'lang/es_es.snbt'); st=collections.Counter()
    def L(k):
        a,b=es.get(k),en.get(k)
        if a and a!=[''] : 
            if b is not None: st['es']+=1
            return a,0
        if b: st['en']+=1; return b,1
        return None,0
    refs=set(); ALLI=set()
    def comp(j):
        if isinstance(j,str): return mc(j)
        if isinstance(j,list): return ''.join(comp(x) for x in j)
        if not isinstance(j,dict): return esc(j)
        t=j.get('text'); h=mc(str(t)) if t is not None else mc(c.T(j.get('translate','')) or j.get('fallback') or j.get('translate',''))
        cl=[('f'+x) for k,x in(('bold','l'),('italic','o'),('underlined','n'),('strikethrough','m')) if j.get(k)]
        NC=dict(zip('black dark_blue dark_green dark_aqua dark_red dark_purple gold gray dark_gray blue green aqua red light_purple yellow white'.split(),'0123456789abcdef'))
        if j.get('color') in NC: cl.append('c'+NC[j['color']])
        sty=f' style="color:{j["color"]}"' if re.fullmatch('#[0-9a-fA-F]{6}',str(j.get('color'))) else ''
        ev=j.get('clickEvent') or {}; v=str(ev.get('value',''))
        h=f'<span class="{" ".join(cl)}"{sty}>{h}</span>' if cl or sty else h
        if ev.get('action')=='open_url' and v.startswith('http'): h=f'<a href="{esc(v)}" target=_blank rel=noopener>{h}</a>'
        elif ev.get('action')=='change_page': h=f'<a href="#/q/{esc(v)}">{h}</a>'
        return h+''.join(comp(x) for x in j.get('extra',[]))
    def line(s):
        if not isinstance(s,str): return comp(s)
        t=s.strip()
        if t=='{@pagebreak}': return '<hr>'
        m=re.fullmatch(r'\{image:([^ }]+)((?: [^}]*)?)\}',t)
        if m:
            i=c.img(img_path(m[1])); a=dict(re.findall(r'(\w+):(\S+)',m[2])); 
            return f'<img class=qi loading=lazy src="{i[0]}" style="width:{int(float(a.get("width",i[1])))*1.6:.0f}px" alt="">' if i else ''
        if t[:1] in'[{' and t[-1:] in']}':
            try: return comp(json.loads(t,strict=False))
            except ValueError: pass
        s=re.sub(r'\{([a-z0-9_.]+)\}',lambda m:c.T(m[1]) or m[0],s)
        return mc(s)
    def img_path(p): a,b=(p.split(':',1) if ':' in p else('minecraft',p)); return f'assets/{a}/{b}' if b.endswith('.png') else f'assets/{a}/textures/{b}.png'
    def item(o):
        """-> [id,n] o [[ids],n] segun filtro"""
        if isinstance(o,str): return [o,1]
        i=o.get('id') or 'minecraft:air'; ALLI.add(i); n=o.get('count',1); f=(o.get('components') or {}).get('ftbfiltersystem:filter')
        if f:
            ids=re.findall(r'(?<![a-z_])item\(([^)]+)\)',f); 
            for t in re.findall(r'item_tag\(([^)]+)\)',f): ids+=['#'+t]
            if ids: return [ids[:60],n]
        return [i,n]
    G=[]; groups={g['id']:{'n':clean(re.sub(r'&.','',one(L(f'chapter_group.{g["id"]}.title')[0]) or '')),'c':[]} for g in rd(Q+'chapter_groups.snbt')['chapter_groups']}; order=list(groups); groups['']={'n':'','c':[]}
    tab={}
    for f in glob.glob(Q+'reward_tables/*.snbt'):
        t=rd(f); tab[t['id']]={'n':clean(re.sub(r'&.','',one(L(f'reward_table.{t["id"]}.title')[0]) or 'Recompensa aleatoria')),'r':[[*(item(r['item']) if r.get('item') else ['',1]),r.get('count',1),r.get('weight',1),r.get('type','item')]+([r.get('xp') or r.get('xp_levels') or r.get('command')] if not r.get('item') else []) for r in t.get('rewards',[])]}
    where={}; CH=[]
    for f in glob.glob(Q+'chapters/*.snbt'):
        ch=rd(f); CH.append(ch)
        for q in ch.get('quests',[]): where[q['id']]=ch['filename']
    os.makedirs(out+'/data/q',exist_ok=True); nq=0; bad=0; sq=[]
    TT={'checkmark':'Marcar como hecho','kill':'Matar','structure':'Encontrar estructura','biome':'Visitar bioma','dimension':'Visitar dimensión','advancement':'Conseguir logro','observation':'Observar','location':'Ir a un lugar','xp':'Experiencia','xp_levels':'Niveles','command':'Efecto especial','toast':'Aviso','forge_energy':'Energía','choice':'A elegir','random':'Al azar','loot':'Botín','stat':'Estadística','fluid':'Fluido'}
    for ch in CH:
        R=[]
        for q in ch.get('quests',[]):
            nq+=1; i=q['id']; t,e1=L(f'quest.{i}.title'); sub,_=L(f'quest.{i}.quest_subtitle'); d,e2=L(f'quest.{i}.quest_desc')
            tasks=[]
            for k in q.get('tasks',[]):
                ty=k['type'].split(':')[-1]; o={'t':ty}; tt=one(L(f'task.{k["id"]}.title')[0])
                if tt: o['n']=line(tt)
                if k.get('item'): o['i'],n=item(k['item']); o['c']=int(k.get('count',1))*(n if isinstance(n,int) else 1); refs.update([o['i']] if isinstance(o['i'],str) else [])
                else:
                    o.setdefault('n',TT.get(ty,ty)); 
                    for z in('entity','structure','biome','dimension','advancement','to_observe','fluid'):
                        if k.get(z) and z!=('fluid' if isinstance(k.get('fluid'),dict) else ''): 
                            r=str(k[z]); a=r.lstrip('#').split(':'); nm=next((c.T(f'{p}.{a[0]}.{a[-1]}') for p in('entity','structure','biome','dimension','block') if c.T(f'{p}.{a[0]}.{a[-1]}')),None) or pretty(a[-1]); o['d']=clean(nm)
                    if k.get('value'): o['c']=int(k['value'])
                if k.get('icon'): o['ic']=item(k['icon'])[0] if isinstance(k['icon'],dict) else k['icon']
                if k.get('optional_task'): o['o']=1
                if k.get('consume_items'): o['u']=1
                tasks.append(o)
            rew=[]
            for k in q.get('rewards',[]):
                ty=k['type'].split(':')[-1]; o={'t':ty}
                if k.get('item'): o['i'],n=item(k['item']); o['c']=int(k.get('count',1))*(n if isinstance(n,int) else 1)
                elif k.get('table_id') is not None or k.get('table'):
                    x=k.get('table_id'); x=('%016X'%(x&(2**64-1))) if isinstance(x,int) else str(x or ''); 
                    if x in tab: o['tb']=x
                    o['n']=TT.get(ty,ty)
                else: o['n']=TT.get(ty,ty); o['c']=k.get('xp') or k.get('xp_levels') or 0
                rt=one(L(f'reward.{k["id"]}.title')[0]); 
                if rt: o['n']=line(rt)
                rew.append(o)
            ic=q.get('icon'); ic=item(ic)[0] if ic else next((x['i'] for x in tasks if x.get('i')),None) or next((x['ic'] for x in tasks if x.get('ic')),None)
            pic=None
            if q.get('icon') and isinstance(q['icon'],dict) and q['icon'].get('id')=='ftbquests:custom_icon':
                pv=(q['icon'].get('components') or {}).get('ftbquests:icon'); pic=c.img(img_path(pv)) if pv else None
            if not t:
                fi=next((x for x in tasks),None); n0=fi and (fi.get('n') if not fi.get('i') else None); ii=fi and fi.get('i'); ii=ii[0] if isinstance(ii,list) else ii
                th=n0 or (esc(c.name(ii)) if ii and ii[0]!='#' else esc(pretty(ii.split(':')[-1])) if ii else 'Misión')
            else: th=line(one(t))
            o={'i':i,'n':th,'x':q.get('x',0),'y':q.get('y',0),'s':q.get('size') or 1,'h':q.get('shape') or ch.get('default_quest_shape') or 'circle','t':tasks,'r':rew}
            ic=ic[0] if isinstance(ic,list) else ic
            if ic and ic[0]=='#': ic=next(iter(c.tags.get(ic[1:],[])),None)
            if not ic and tasks and not pic:
                k0=q['tasks'][0]; e0=str(k0.get('entity','')); ic=e0+'_spawn_egg' if e0+'_spawn_egg' in c.items else {'kill':'minecraft:iron_sword','advancement':'minecraft:writable_book','dimension':'minecraft:ender_eye','location':'minecraft:compass','structure':'minecraft:compass','biome':'minecraft:grass_block'}.get(tasks[0]['t']); 
                if not ic: o['ck']=1
            if ic: o['ic']=ic
            if pic: o['pi']=pic[0]
            if sub: o['u']=line(one(sub))
            if d: o['d']=''.join(f'<p>{x or "&nbsp;"}</p>' if not x.startswith(('<hr','<img')) else x for x in map(line,d if isinstance(d,list) else [d])); 
            if (d and e2) or (t and e1): o['e']=1
            dep=[x for x in q.get('dependencies',[]) if x in where]; 
            if dep: o['p']=[x if where[x]==ch['filename'] else [x,where[x]] for x in dep]
            if q.get('hide_dependency_lines',ch.get('default_hide_dependency_lines')): o['hl']=1
            if q.get('optional'): o['o']=1
            R.append(o); sq.append([i,ch['filename'],plain(th),o.get('ic','')])
        IM=[]
        for m in sorted(ch.get('images',[]),key=lambda m:m.get('order',0)):
            i=c.img(img_path(str(m.get('image','')))) if not re.match('#|color:',str(m.get('image',''))) else None
            if i: IM.append([i[0],m['x'],m['y'],m['width'],m['height'],m.get('rotation',0),m.get('alpha',255)]+([re.sub(r'^.*?:','',m['click_action'])] if str(m.get('click','')) or re.match(r'(https?|open_url)',str(m.get('click_action',''))) else []))
        LK=[[l['x'],l['y'],l['linked_quest'],where[l['linked_quest']],l.get('size') or 1,l.get('shape') or ch.get('default_quest_shape') or 'circle'] for l in ch.get('quest_links',[]) if l.get('linked_quest') in where]
        ti=line(one(L(f'chapter.{ch["id"]}.title')[0]) or pretty(ch['filename'])); su=L(f'chapter.{ch["id"]}.chapter_subtitle')[0]
        json.dump({'n':ti,'u':'<br>'.join(map(line,su if isinstance(su,list) else [su])) if su else '','q':R,'im':IM,'l':LK},open(f'{out}/data/q/{ch["filename"]}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
        i=ch.get('icon'); i=item(i)[0] if i else (R[0].get('ic') if R else ''); i=i[0] if isinstance(i,list) else i
        groups.get(ch.get('group',''),groups[''])['c'].append((ch.get('order_index',0),ch['filename'],plain(ti),i,len(R),ch['id']))
    idx=[{'n':groups[g]['n'],'c':[list(x[1:]) for x in sorted(groups[g]['c'])]} for g in ['']+order if groups[g]['c']]
    json.dump({'g':idx,'t':tab,'s':sq},open(out+'/data/q/index.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    json.dump(sorted(ALLI),open(cache+'/qrefs.json','w'))
    print('misiones',nq,'capitulos',len(CH),dict(st),'imagenes',len(c.imgs),dict(c.miss),'objetos no conocidos',[x for x in refs if x not in c.items][:30],len([x for x in refs if x not in c.items]))
def one(x): return x[0] if isinstance(x,list) and x else x if isinstance(x,str) else ''
if __name__=='__main__': main(*sys.argv[1:4])
