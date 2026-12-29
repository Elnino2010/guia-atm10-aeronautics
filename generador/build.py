"""Empaqueta objetos, recetas, etiquetas, iconos e indices para la web."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
import pickle
NT={'crafting_shaped':'Mesa de trabajo','crafting_shapeless':'Mesa de trabajo (sin forma)','smelting':'Horno','blasting':'Alto horno','smoking':'Ahumador','campfire_cooking':'Hoguera','stonecutting':'Cortapiedras','smithing_transform':'Mesa de herrería','smithing_trim':'Mesa de herrería (adornos)'}
IT={'crafting_shaped':'crafting_table','crafting_shapeless':'crafting_table','smelting':'furnace','blasting':'blast_furnace','smoking':'smoker','campfire_cooking':'campfire','stonecutting':'stonecutter','smithing_transform':'smithing_table','smithing_trim':'smithing_table'}
TN={'salvaging':'Reciclaje','salvaging/gear':'Reciclaje de equipo','alloy':'Horno de aleación','packer':'Empaquetadora','unpacker':'Desempaquetadora','assembler':'Ensambladora','macerator':'Macerador','mixer':'Mezcladora','compressor':'Compresor','cutting_machine':'Cortadora','forge_hammer':'Martillo de forja','chemical_reactor':'Reactor químico','centrifuge':'Centrifugadora','electrolyzer':'Electrolizador','distillery':'Destilería','wiremill':'Trefiladora','polarizer':'Polarizador','quarry':'Cantera','vacuum_freezer':'Congelador de vacío','blast_furnace':'Alto horno industrial','heat_exchanger':'Intercambiador de calor','coke_oven':'Horno de coque','fusion_reactor':'Reactor de fusión','implosion_compressor':'Compresor de implosión','pressurizer':'Presurizador','auto_forge':'Forja automática','bending_machine':'Dobladora','alloy_smelter':'Fundidora de aleaciones','canning_machine':'Enlatadora','oil_drilling_rig':'Perforadora de petróleo','distillation_tower':'Torre de destilación','runic_enchanter':'Encantador rúnico','crusher':'Trituradora','crushing':'Trituración','milling':'Molienda','enriching':'Enriquecimiento','sawing':'Serrado','combining':'Combinación','injecting':'Inyección','purifying':'Purificación','dissolution':'Disolución','oxidizing':'Oxidación','washing':'Lavado','crystallizing':'Cristalización','nucleosynthesizing':'Nucleosíntesis','metallurgic_infusing':'Infusión metalúrgica','painting':'Pintado','pigment_extracting':'Extracción de pigmento','compressing':'Compresión','reaction':'Reacción','rotary':'Condensación','smithing':'Herrería','enchanting':'Encantamiento','cutting':'Corte','cooking':'Cocina','melting':'Fundición','item_melting':'Fundición','repairing':'Reparación','freezing':'Congelación','infusion':'Infusión','ritual':'Ritual','sawmill':'Aserradero','grinder':'Molino','squeezer':'Exprimidora','fermenter':'Fermentador','refinery':'Refinería','mining_lens':'Lente minera','altar':'Altar','armor_upgrade':'Mejora de armadura','dye':'Teñido','conversion':'Conversión','upgrade':'Mejora','laser':'Láser','mek_data':'Mesa de trabajo (conserva datos)','shaped_transfer_damage':'Mesa de trabajo (conserva daño)','storage_cell_upgrade':'Mejora de celda','storage_cell_disassembly':'Desmontar celda','recoloring':'Cambio de color','keep_paintbrush':'Mesa de trabajo (conserva el pincel)','market':'Mercado','planting':'Plantación','stamper':'Estampadora','rolling':'Laminado','rolling_mill':'Laminadora','lathe':'Torno','fuel_generator':'Combustible de generador','bio_generator':'Combustible biológico','workbench':'Banco de trabajo','framing_saw':'Sierra de marcos','frame':'Sierra de marcos'}
def dump(p,o): 
    os.makedirs(os.path.dirname(p),exist_ok=True); json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
def main(cache,out,comm):
    c=Ctx(cache,out,comm); q=c.q; items=json.load(open(cache+'/allitems.json',encoding='utf-8'))['items']; ix={i:n for n,i in enumerate(items)}
    ic=pickle.load(open(cache+'/icons.pkl','rb'))
    # iconos: sin repetir, en mosaicos de 32x32 casillas
    seen={}; order=[]; idx=[]
    for i in items:
        b=ic.get(i)
        if not b: idx.append(-1); continue
        if b not in seen: seen[b]=len(order); order.append(b)
        idx.append(seen[b])
    PP=1024; os.makedirs(out+'/ico',exist_ok=True)
    for a in range(0,len(order),PP):
        S=Image.new('RGBA',(1024,1024))
        for k,b in enumerate(order[a:a+PP]): S.paste(Image.frombytes('RGBA',(32,32),b),(k%32*32,k//32*32))
        S.save(f'{out}/ico/{a//PP}.webp','WEBP',lossless=True,quality=60,method=3)
    M={}; IN={}
    for n,i in enumerate(items):
        ns,p=i.split(':',1); e,s=c.name(i,'en'),c.name(i); M.setdefault(ns,[]).append([p,s,0 if e==s else e,idx[n]])
    dump(out+'/data/items.json',[[ns,c.mn.get(ns) or c.mn.get(ns.replace('-','_')) or pretty(ns),L] for ns,L in M.items()]); assert [f'{ns}:{x[0]}' for ns,L in M.items() for x in L]==items
    # recetas, agrupadas por tipo
    def tname(t):
        a,b=t.split(':',1); d=b.replace('/','.')
        if a=='minecraft' and b in NT: return NT[b]
        for k in(f'emi.category.{a}.{d}',f'jei.{a}.recipe.{d}',f'{a}.jei.category.{d}',f'{a}.jei.{d}',f'gui.jei.category.{a}.{d}',f'jei.{a}.{d}',f'jei_category.{a}.{d}',f'{a}.recipe.{d}',f'recipe.{a}.{d}',f'jei.category.{a}.{d}',f'rei_tiers.{a}.{d}',f'block.{a}.{d}',f'item.{a}.{d}',f'recipe_type.{a}.{d}',f'{a}.recipe_type.{d}',f'gui.{a}.jei.{d}',f'{a}.gui.jei.category.{d}'):
            v=c.T(k)
            if v and len(v)<60 and '%' not in v: return clean(v)
        return TN.get(b) or TN.get(b.split('/')[-1]) or pretty(b)
    def ticon(t):
        a,b=t.split(':',1)
        if a=='minecraft' and b in IT: return ix.get('minecraft:'+IT[b],-1)
        if a=='modern_industrialization': pass
        for k in(b,b+'_block',b.replace('_recipe',''),b+'_machine','electric_'+b,'steam_'+b,'bronze_'+b,b.split('/')[0],re.sub('ing$','er',b),re.sub('ing$','or',b),re.sub('(.)ing$',r'\1e',b)):
            if f'{a}:{k}' in ix: return ix[f'{a}:{k}']
        X={'mekanism:crushing':'crusher','mekanism:enriching':'enrichment_chamber','mekanism:sawing':'precision_sawmill','mekanism:painting':'painting_machine','mekanism:pigment_extracting':'pigment_extractor','mekanism:injecting':'chemical_injection_chamber','mekanism:combining':'combiner','mekanism:purifying':'purification_chamber','mekanism:metallurgic_infusing':'metallurgic_infuser','create:deploying':'deployer','create:mixing':'mechanical_mixer','create:compacting':'mechanical_press','create:pressing':'mechanical_press','create:crushing':'crushing_wheel','create:milling':'millstone','create:splashing':'encased_fan','create:haunting':'encased_fan','create:cutting':'mechanical_saw','create:mechanical_crafting':'mechanical_crafter','create:sequenced_assembly':'precision_mechanism','create:filling':'spout','create:emptying':'item_drain','botanypots:crop':'terracotta_botany_pot','botanypots:block_derived_crop':'terracotta_botany_pot','productivebees:bee_breeding':'bee_cage','ars_nouveau:glyph':'scribes_table','ars_nouveau:enchanting_apparatus':'enchanting_apparatus','mysticalagriculture:infusion':'infusion_altar','farmersdelight:cutting':'cutting_board','farmersdelight:cooking':'cooking_pot','enderio:sag_milling':'sag_mill','enderio:alloy_smelting':'alloy_smelter','ae2:transform':'fluix_crystal','oritech:pulverizer':'pulverizer_block','oritech:grinder':'fragment_forge_block','occultism:ritual':'golden_sacrificial_bowl','powah:energizing':'energizing_orb','draconicevolution:fusion_crafting':'crafting_core','immersiveengineering:arc_furnace':'arc_furnace','apothic_enchanting:infusion':'hellshelf'}
        return ix.get(a+':'+X.get(t,'-'),-1)
    R=q['recipes']; R.sort(key=lambda r:(r['t'],(r['o'] or [''])[0].lstrip('#~!@').split(':')[0],r['id'])); TY=[]; last=None
    for n,r in enumerate(R):
        if r['t']!=last: last=r['t']; TY.append([n,r['t'],tname(r['t']),ticon(r['t'])])
    names={}
    def pn(x):
        k=x[0]; a=x[1:].lstrip('#').split(':'); a=a if len(a)>1 else ['minecraft',a[0]]; ns,b=a[0],a[1]; d=b.replace('/','.')
        if x[1:2]=='#': return pretty(b.split('/')[-1])
        if k=='~': 
            v=c.T(f'fluid_type.{ns}.{d}') or c.T(f'fluid.{ns}.{d}') or c.T(f'block.{ns}.{d}')
            if not v and f'item.{ns}.{d}_bucket' in c.en: v=re.sub(r'^(Cubo|Cubeta|Balde) (de |con )?| Bucket$','',c.T(f'item.{ns}.{d}_bucket')).capitalize()
            return clean(v or pretty(b))
        if k=='!': return clean(next((c.T(z) for z in(f'chemical.{ns}.{d}',f'gas.{ns}.{d}',f'infuse_type.{ns}.{d}',f'pigment.{ns}.{d}',f'slurry.{ns}.{d}') if c.T(z)),None) or pretty(b))
        return clean(c.T(f'entity.{ns}.{d}_bee') or c.T(f'entity.{ns}.{d}') or c.T(f'entity.{ns}.bee_configurable') and pretty(b)+' (abeja)' or pretty(b))
    def base(s): return re.sub(r'\*\d+$','',re.sub(r'%[\d.]+$','',s))
    MB=collections.defaultdict(lambda:[[],[]]); TU=collections.defaultdict(lambda:[[],[]]); PU=collections.defaultdict(lambda:[[],[]]); used_tags=set()
    def enc(s,n,side):
        if not s or s=='0': return 0
        o=[]
        for a in s.split('|'):
            b=base(a); suf=a[len(b):]
            if b[0]=='#': used_tags.add(b[1:]); TU[b[1:]][side].append(n); o.append(a)
            elif b[0] in'~!@':
                if b not in names: names[b]=[pn(b),ix.get(b[1:]+'_bucket',-1) if b[0]=='~' else ix.get('productivebees:spawn_egg_configurable_bee',-1) if b[0]=='@' else -1]
                PU[b][side].append(n); o.append(a)
            elif b in ix: MB[ix[b]][side].append(n); o.append(str(ix[b])+suf)
            else: c.miss['ranura']+=1
        return '|'.join(o) if len(o)!=1 or '*' in o[0] or '%' in o[0] or not o[0].isdigit() else int(o[0])
    XN={'cookingtime','duration','time','energy','eu','experience','ticks','processing_time','sourceCost','mercuryFlux','grow_time','level','minimum_temperature','maximum_temperature','heat_requirement','pressure','tier','techLevel','totalEnergy','power','syphon','drain','minDrain','aura','entity','block','entity_to_summon','xp','bloodNeeded','minTier','enchantment','effect','source','upgradeLevel','damage','repairTime','processingTime','fe_per_tick','exp','speed','dimension','biome'}
    CK=256; buf=[]
    ID={r['id']:n for n,r in enumerate(R)}
    for n,r in enumerate(R):
        g=r['g']; G=[g[0]]+[enc(s,n,1) for s in g[1:]] if g else 0
        x={k:v for k,v in r['x'].items() if k in XN and v not in(0,'',None,False) and not isinstance(v,(dict,list))}
        for k in('entity','block','entity_to_summon'):
            if isinstance(x.get(k),str) and ':' in x[k]: a,b=x[k].lstrip('#').split(':',1); b=re.sub(r'[\[{].*','',b); x[k]=clean(c.T(f'entity.{a}.{b}') or c.T(f'block.{a}.{b}') or pretty(b))
        o=[r['id'],G,[enc(s,n,1) for s in r['i']],[enc(s,n,0) for s in r['o']]]; o+= [x] if x else []
        buf.append(o)
    for a in range(0,len(buf),CK): dump(f'{out}/data/r/{a//CK}.json',buf[a:a+CK])
    # etiquetas usadas: miembros + recetas
    TG={}; import glob
    for f in glob.glob(out+'/data/[qb]/*.json'): used_tags|={x for x in re.findall(r'"#([a-z0-9_.-]+:[a-z0-9_/.-]+)"|data-i=\\"#([a-z0-9_.-]+:[a-z0-9_/.-]+)',open(f,encoding='utf-8').read()) for x in x if x in c.tags}
    for t in sorted(used_tags): TG[t]=[[ix[m] for m in c.tags.get(t,[]) if m in ix],sorted(set(TU[t][1])),sorted(set(TU[t][0]))]
    IG=collections.defaultdict(list); tl=list(TG)
    for k,t in enumerate(tl):
        for m in TG[t][0]: IG[m].append(k)
    ES={'ingots':'Lingotes','nuggets':'Pepitas','dusts':'Polvos','gems':'Gemas','plates':'Placas','rods':'Varillas','gears':'Engranajes','storage_blocks':'Bloques','ores':'Menas','raw_materials':'Material en bruto','wires':'Cables','dyes':'Tintes','glass_blocks':'Vidrio','glass_panes':'Paneles de vidrio','planks':'Tablones','logs':'Troncos','wooden_slabs':'Losas de madera','cobblestones':'Roca','stones':'Piedras','chests':'Cofres','seeds':'Semillas','crops':'Cultivos','rods/wooden':'Palos','strings':'Hilo','leathers':'Cuero','slabs':'Losas','stairs':'Escaleras','wool':'Lana'}
    def tn(t):
        k=c.es.get('tag.item.'+t.replace(':','.').replace('/','.')); 
        if k: return clean(k)
        p=t.split(':')[-1]; h,_,z=p.partition('/'); return (ES.get(p) or (ES[h]+(': '+pretty(z).lower() if z else '') if h in ES else pretty(p.replace('/',' '))))
    dump(out+'/data/tags.json',[[t,tn(t),*TG[t]] for t in tl])
    # donde sale cada objeto: misiones y libros
    QI=collections.defaultdict(list); BI=collections.defaultdict(list); qidx=json.load(open(out+'/data/q/index.json',encoding='utf-8'))
    for g in qidx['g']:
        for ch in g['c']:
            for z in json.load(open(f'{out}/data/q/{ch[0]}.json',encoding='utf-8'))['q']:
                for kind,L in((0,z['t']),(1,z['r'])):
                    for k in L:
                        v=k.get('i'); 
                        for i in(v if isinstance(v,list) else [v]):
                            if i in ix and [z['i'],kind] not in QI[ix[i]]: QI[ix[i]].append([z['i'],kind])
    BL=json.load(open(out+'/data/b/index.json',encoding='utf-8')); EN={b[0]:{e[0] for e in b[6]} for b in BL}; dead=0
    for bn,b in enumerate(BL):
        p=f'{out}/data/b/{b[0]}.json'; j=json.load(open(p,encoding='utf-8'))
        def fix(m):
            nonlocal dead
            bk,en=m[1],html.unescape(m[2]).rstrip('/')
            if bk in EN:
                if en in EN[bk]: return m[0]
                e2=re.sub(r'\$[^/]*/','',en); z=e2.split('/')[-1]; cand=[x for x in EN[bk] if x.split('/')[-1]==z] or [x for x in EN[bk] if x.split('/')[-1].endswith(z)]
                if cand: return f'<a href="#/b/{bk}/{esc(sorted(cand)[0])}"'
            dead+=1; return f'<a href="#/b/{b[0]}"'
        for en,e in enumerate(j['e']):
            e['h']=re.sub(r'<a href="#/b/([^/"]+)/([^"]*)"',fix,e['h'])
            def lnk(m): 
                k=ix.get(m[1]); return f'<a href="#/i/{m[1]}"' if k is not None else '<a'
            e['h']=re.sub(r'<a href="#/i/([^"]+)"',lnk,e['h'])
            e['h']=re.sub(r'<div class=rc data-r="([^"]*)"></div>',lambda m:f'<div class=rc data-r="{ID[m[1]]}"></div>' if m[1] in ID else '',e['h'])
            for i in {html.unescape(x) for x in re.findall(r'data-[if]="([^"]+)"',e['h'])}|{e.get('ic','')}:
                if i in ix and [bn,en] not in BI[ix[i]] and len(BI[ix[i]])<12: BI[ix[i]].append([bn,en])
        dump(p,j)
    SH=256
    for a in range(0,len(items),SH):
        o={}
        for n in range(a,min(a+SH,len(items))):
            z=[sorted(set(MB[n][0])),sorted(set(MB[n][1])),IG.get(n,[]),QI.get(n,[]),BI.get(n,[])] if (n in MB or n in IG or n in QI or n in BI) else None
            if z: o[n-a]=z
        dump(f'{out}/data/i/{a//SH}.json',o)
    dump(out+'/data/meta.json',{'types':TY,'n':len(R),'ck':CK,'sh':SH,'pseudo':names,'ni':len(items),'nq':len(qidx['s']),'nb':sum(b[4] for b in BL)})
    dump(out+'/data/pseudo.json',{k:[sorted(set(x[0])),sorted(set(x[1]))] for k,x in PU.items()})
    noR=sum(1 for n in range(len(items)) if not MB[n][0]); print('objetos',len(items),'iconos',len(order),'recetas',len(R),'tipos',len(TY),'etiquetas',len(tl),'enlaces muertos',dead,'sin receta',noR,dict(c.miss)); print([(t[2],t[3]>=0) for t in TY[::9]])
if __name__=='__main__': main(*sys.argv[1:4])
