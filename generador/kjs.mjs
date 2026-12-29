// Simula los scripts de KubeJS (etiquetas + recetas), las condiciones y AlmostUnified, y normaliza cada receta.
import fs from 'fs'; import path from 'path'; import vm from 'vm'
const [,,rawF,outF]=process.argv, INST=process.env.ATM_INSTANCE, K=INST+'/kubejs/'
const raw=JSON.parse(fs.readFileSync(rawF,'utf8')); const mods=new Set(raw.mods), items=new Set(raw.items), litems=new Set(raw.langitems), bees=new Set(raw.bees)
const R=new Map(Object.entries(raw.recipes)), log={}; const errs=[], made={}
const known=i=>items.has(i)||litems.has(i)
// ---------- entorno
const dummy=()=>{const f=function(){}; const p=new Proxy(f,{get:(t,k)=>k===Symbol.toPrimitive?()=>'':k===Symbol.iterator?function*(){}:k==='toString'?()=>'':k==='isEmpty'?()=>true:k==='length'?0:k==='then'?undefined:p,apply:()=>p,construct:()=>p,set:()=>true,has:()=>true}); return p}
const D=dummy(); const ST=a=>({map:f=>ST(a.map(f)),filter:f=>ST(a.filter(f)),forEach:f=>a.forEach(f),toList:()=>a,toArray:()=>a})
class IS{constructor(id,n=1,comp){Object.assign(this,parse(id));if(n!==1)this.count=n;if(comp)this.comp=1}
 withCount(n){const c=new IS(this.id,1);c.tag=this.tag;c.count=n;return c} copyWithCount(n){return this.withCount(n)} toJson(){return this.tag?{tag:this.tag,count:this.count}:{[this.ing?'item':'id']:this.id,count:this.count}}
 get idLocation(){const [n,p]=this.id.split(':');return{namespace:n,path:p,toString:()=>this.id}} toString(){return (this.count>1?this.count+'x ':'')+(this.tag?'#'+this.tag:this.id)} isEmpty(){return !this.tag&&!known(this.id)} enchant(){return this} strongNBT(){return this} weakNBT(){return this} getId(){return this.id} set(){return this} withChance(c){this.chance=c;return this} or(o){this.alts=(this.alts||[]).concat(o);return this} except(){return this}}
function parse(s){ if(s instanceof IS) return {id:s.id,tag:s.tag,count:s.count}; if(s&&typeof s==='object'){return {id:s.id||s.item,tag:s.tag,count:s.count||1}}
 s=String(s).trim(); let n=1,m=/^(\d+)x\s*/.exec(s); if(m){n=+m[1];s=s.slice(m[0].length)} s=s.replace(/[\[{].*$/s,''); if(s[0]==='#')return{tag:s.slice(1),count:n}; return{id:s.includes(':')?s:'minecraft:'+s,count:n}}
const toJ=(x)=>{ if(x==null)return null; if(x instanceof RegExp)return{item:[...items].find(i=>x.test(i))}; if(Array.isArray(x))return x.map(toJ); if(x instanceof IS)return x.alts?[x,...x.alts].map(y=>y===x?{...x.toJson()}:toJ(y)):x.toJson(); if(typeof x==='object')return x; const p=parse(x); return p.tag?{tag:p.tag,count:p.count}:{item:p.id,count:p.count}}
const H={tags:[],recipes:[],reg:[],tweaks:[]}; const g={}
const chain=()=>{const p=new Proxy(function(){},{get:(t,k)=>k===Symbol.toPrimitive?()=>'':(...a)=>{if(k==='displayName')t.o.name=String(a[0]);if(k==='texture')t.o.tex=String(a[a.length-1]);if(k==='color')t.o.color=a[a.length-1];return p}});return p}
class HS extends Set{contains(x){return this.has(x)} isEmpty(){return !this.size} addAll(a){for(const x of a||[])this.add(x)}}
class HM extends Map{putIfAbsent(k,v){if(!this.has(k))this.set(k,v)} put(k,v){this.set(k,v)} containsKey(k){return this.has(k)} forEach(f){for(const [k,v] of this)f(k,v)} entrySet(){return [...this].map(([key,value])=>({key,value,getKey:()=>key,getValue:()=>value}))}}
const ctx=vm.createContext({console:{log(){},info(){},warn(){},error(){}},global:g,
 Platform:{isLoaded:m=>mods.has(m),isClientEnvironment:()=>true,isForge:()=>false,getMods:()=>D,mods:D},
 Java:{loadClass:c=>c==='java.util.HashSet'?HS:c==='java.util.ArrayList'?Array:D,cast:(a,b)=>b,type:()=>D,tryLoadClass:()=>null},
 Item:{of:(a,b,c)=>new IS(a,typeof b==='number'?b:1,c||typeof b==='object'),exists:i=>known(String(i)),empty:null,getItem:i=>new IS(i),EMPTY:null},
 Ingredient:{of:(a,n)=>{if(Array.isArray(a)){const x=new IS(a[0]);x.alts=a.slice(1).map(y=>new IS(y));return x}const x=new IS(a,n||1);x.ing=1;const M=x.tag?members(x.tag):[x.id];x.displayStacks={stream:()=>ST(M.map(i=>new IS(i)))};x.itemIds=M;x.stacks=M.map(i=>new IS(i));return x}},
 SizedIngredient:{of:(a,n)=>new IS(a,n)},
 Fluid:{of:(a,n)=>({fluid:parse(a).id,amount:n||parse(a).count||1000,toJson(){return{fluid:this.fluid,amount:this.amount}}}),ingredientOf:(a,n)=>{const p=parse(a);return p.tag?{fluid_tag:p.tag,amount:n||p.count}:{fluid:p.id,amount:n||p.count}},sizedIngredientOf:(a,n)=>({fluid:parse(a).id,amount:n||1000})},
 JsonIO:{read:p=>{try{return JSON.parse(fs.readFileSync(path.join(INST,p),'utf8'))}catch{return null}},write(){},toObject:x=>x,toString:JSON.stringify,parse:JSON.parse},
 Utils:{newList:()=>[],newMap:()=>new HM(),newCountingMap:()=>({})},RecipeResult:{of:(a,n)=>new IS(a,n||1)},OutputItem:{of:(a,n)=>new IS(a,n||1)},Text:D,Component:D,Color:D,KMath:D,NBT:D,TagInternal:D,
 AlmostUnified:{getTagTargetItem:t=>{const i=auTarget(String(t).replace(/^#/,''));const x=new IS(i||'minecraft:air');return i?x:null},getPreferredItemForTag:t=>new IS(auTarget(t)||'minecraft:air')},
 ServerEvents:new Proxy({},{get:(_,k)=>k==='tags'?(t,f)=>H.tags.push([t,f]):k==='recipes'?f=>H.recipes.push(f):()=>{}}),
 StartupEvents:new Proxy({},{get:(_,k)=>k==='registry'?(t,f)=>H.reg.push([t,f]):()=>{}}),
 KubeJSTweaks:new Proxy({},{get:(_,k)=>f=>k==='beforeRecipes'&&H.tweaks.push(f)}),
 ...Object.fromEntries('BlockEvents ItemEvents LevelEvents PlayerEvents NativeEvents MMREvents EntityEvents NetworkEvents CommonAddedEvents MIMachineEvents MIRecipeEvents MIMaterialEvents MIRegistrationEvents ClientEvents FTBQuestsEvents AEStartupEvents MekanismEvents'.split(' ').map(k=>[k,new Proxy({},{get:()=>()=>{}})]))})
vm.runInContext(`String.prototype.getAsString=function(){return this.toString()};Array.prototype.contains=function(x){return this.includes(x)};Array.prototype.isEmpty=function(){return !this.length};Array.prototype.add=function(x){this.push(x)};Array.prototype.addAll=function(x){for(const y of x||[])this.push(y)}`,ctx)
function load(dir){const L=[];(function w(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=d+'/'+e.name;if(e.isDirectory())w(p);else if(e.name.endsWith('.js'))L.push(p)}})(K+dir)
 const S=L.map(p=>{const t=fs.readFileSync(p,'utf8');return{p,t,pr:+(/^\/\/\s*priority:?\s*(-?\d+)/m.exec(t)||[0,0])[1],ig:/^\/\/\s*(ignored:\s*true)/m.test(t)}}).filter(s=>!s.ig).sort((a,b)=>b.pr-a.pr||(a.p<b.p?-1:1))
 for(const s of S){try{vm.runInContext(`{${s.t.replace(/^(let|const) (config|bannedBlockEntities)\\b/gm,'var $2')}\n}`,ctx,{filename:s.p,timeout:20000})}catch(e){try{vm.runInContext(s.t,ctx,{filename:s.p,timeout:20000})}catch(e2){errs.push(s.p.replace(K,'')+': '+e2.message)}}}}
// ---------- AlmostUnified
const auC=JSON.parse(fs.readFileSync(INST+'/config/almostunified/unification/materials.json','utf8').replace(/,(\s*[\]}])/g,'$1')), auP=JSON.parse(fs.readFileSync(INST+'/config/almostunified/placeholders.json','utf8'))
const auTags=auC.tags.flatMap(t=>{let L=[t];for(const m of t.matchAll(/\{(\w+)\}/g))L=L.flatMap(x=>(auP[m[1]]||[]).map(v=>x.replace(m[0],v)));return L}).filter(t=>!t.startsWith('c:ores/'))
let IT=raw.tags.item; const memo=new Map()
function members(t,seen=new Set()){ if(memo.has(t))return memo.get(t); if(seen.has(t))return[]; seen.add(t); const o=new Set(); for(let v of IT[t]||[]){v=v.replace(/\?$/,''); if(v[0]==='#')for(const x of members(v.slice(1),seen))o.add(x); else if(known(v))o.add(v)} const r=[...o]; if(seen.size===1)memo.set(t,r); return r}
function auTarget(t){const M=members(t).filter(i=>!auC.ignored_items.includes(i)); if(!M.length)return null; for(const p of auC.mod_priorities){const x=M.find(i=>i.startsWith(p+':'));if(x)return x} return M.sort()[0]}
// ---------- arranque: objetos de kubejs
load('startup_scripts')
for(const [t,f] of H.reg)if(/item|block|fluid/.test(String(t)))try{f(new Proxy({},{get:(_,k)=>k==='create'?(id)=>{id=String(id);if(!id.includes(':'))id='kubejs:'+id;const o={type:String(t)};if(!/fluid/.test(t)){made[id]=o;items.add(id)}const c=chain();const q=new Proxy(function(){},{get:(_,m)=>m===Symbol.toPrimitive?()=>'':(...a)=>{if(m==='displayName')o.name=String(a[0]);if(m==='texture'||m==='textureAll')o.tex=String(a[a.length-1]);if(m==='color'||m==='tint')o.color=Number(a[a.length-1]);return q}});return q}:()=>D}))}catch(e){errs.push('registro '+t+': '+e.message)}
load('server_scripts')
// ---------- etiquetas
const listing=[...items,...litems]
for(const [t,f] of H.tags){ const key=String(t).replace(/^minecraft:/,'').replace(/^mekanism:chemical$/,'mekanism/chemical'); const T=raw.tags[key]||(raw.tags[key]={})
 const ex=x=>Array.isArray(x)?x.flatMap(ex):x instanceof RegExp?listing.filter(i=>x.test(i)):x instanceof IS?[x.tag?'#'+x.tag:x.id]:typeof x==='string'&&x[0]==='@'?listing.filter(i=>i.startsWith(x.slice(1)+':')):[String(x)]
 const nt=t=>{t=String(t).replace(/^#/,'');return t.includes(':')?t:'minecraft:'+t}
 const ev={add:(t,...v)=>{const L=T[nt(t)]||(T[nt(t)]=[]);L.push(...ex(v))},remove:(t,...v)=>{const s=new Set(ex(v));if(T[nt(t)])T[nt(t)]=T[nt(t)].filter(x=>!s.has(x))},removeAll:t=>{T[nt(t)]=[]},removeAllTagsFrom:(...v)=>{const s=new Set(ex(v));for(const k in T)T[k]=T[k].filter(x=>!s.has(x))},get:t=>({getObjectIds:()=>members(nt(t)),objectIds:members(nt(t))})}
 try{f(new Proxy(ev,{get:(o,k)=>o[k]||(()=>D)}))}catch(e){errs.push('tags '+t+': '+e.message)}}
memo.clear()
// ---------- condiciones
const tagHas=(t,reg='item')=>{const T=raw.tags[reg]||{};return reg==='item'?members(t).length>0:!!(T[t]&&T[t].length)}
function cond(c){ if(!c||typeof c!=='object')return true; const t=String(c.type||c.condition||'').replace(/^neoforge:|^forge:/,'')
 switch(t){case'mod_loaded':return mods.has(c.modid);case'not':return !cond(c.value);case'and':return(c.values||c.children||[]).every(cond);case'or':return(c.values||c.children||[]).some(cond);case'item_exists':return known(c.item);case'tag_empty':{const T=raw.tags;return !tagHas(c.tag)&&!(T.fluid[c.tag]||[]).length}case'false':case'xycraft_machines:forgecraft':return false;case'mekanism:mod_version_loaded':return mods.has(c.modid);case'modern_industrialization:ae_compat_loaded':return mods.has('ae2');case'productivebees:bee_exists':return bees.has(c.bee)||mods.has('productivebees')&&bees.has('productivebees:'+String(c.bee).split(':')[1]);case'bookshelf:block_exists':case'bookshelf:item_exists':return(c.values||[]).every(i=>known(i)||mods.has(i.split(':')[0]));case'bookshelf:mod_loaded':return(c.values||[]).every(m=>mods.has(m))}
 if(/:lazy$/.test(t))return Object.values(c).flat().filter(x=>x&&typeof x==='object').every(cond); return true}
const n0=R.size; for(const [id,j] of R){const L=[].concat(j['neoforge:conditions']||[],j['bookshelf:load_conditions']||[]); let ok=true; try{ok=L.every(cond)}catch{} if(!ok||!mods.has(id.split(':')[0])&&!mods.has(String(j.type).split(':')[0]))R.delete(id)}
log.condiciones=n0-R.size
// ---------- normalizacion
const OUT=/^(result|results|output|outputs|.*[_]?outputs?(_items?|_fluids?|_item|_fluid)?|output.*|secondary|tertiary|secondaries|slag|offspring|drops|byproducts?|cell_disassembly_items|result_?item|produce.*|resultItem|item_result|fluid_result)$/i
const SKIP=/^(type|category|group|icon|display|sound|.*conditions?|render_options|preset|sortIndex|ritual_dummy|show_notification|particle.*|color|colors|mirrored|pattern|key|components|transfer_components|keepNbtOfReagent|fabric:.*|categories|spirit.*|.*[cC]hance|.*Amount|.*[wW]eight|hidden|valid_directions|consume_cast|crop_id|entity_nbt|author|title|description|priority|texture|biomes?|biome_predicates|dimension.*|structure.*|tooltip|name|parent|width|height|progress.*)$/
const FL=x=>typeof x==='string'&&x.includes(':')&&!/empty/.test(x)
const num=o=>+(o.count??o.amount??o.Count??o.qty??1)||1
function S(o,h='i',d=0){ // -> cadena o null
 if(o==null||d>7)return null
 if(typeof o==='string'){let n=1,m=/^(\d+)x\s*/.exec(o);if(m){n=+m[1];o=o.slice(m[0].length)}o=o.replace(/\[.*$/s,'');if(o[0]==='#'){const t=o.slice(1);return h==='f'?'~#'+t+(n>1?'*'+n:''):(IT[t]?'#'+t:null)&&'#'+t+(n>1?'*'+n:'')} if(h==='f')return FL(o)?'~'+o+(n>1?'*'+n:''):null; if(h==='c')return FL(o)?'!'+o+(n>1?'*'+n:''):null; if(known(o))return o==='minecraft:air'?null:o+(n>1?'*'+n:''); if(bees.has(o))return '@'+o; return null}
 if(typeof o!=='object')return null
 if(Array.isArray(o)){const L=[...new Set(o.map(x=>S(x,h,d+1)).filter(Boolean))];return L.length?L.join('|'):null}
 const n=num(o); const wn=(s,k=n)=>s&&(/\*/.test(s)||k===1?s:s.split('|').map(x=>x+'*'+(+k.toFixed(3))).join('|')); const ch=o.chance??o.probability??o.outputChance; const wc=s=>s&&typeof ch==='number'&&ch<1&&ch>0&&!/%/.test(s)?s.split('|').map(x=>x+'%'+(+(ch*100).toFixed(2))).join('|'):s
 const ty=String(o.type||'')
 let r=null
 if(/fluid/.test(ty)&&!o.item)h='f'
 if(ty.endsWith(':compound')||ty.endsWith(':either'))r=S(o.children||o.ingredients||o.values,h,d+1)
 else if(ty.endsWith(':difference'))r=S(o.base,h,d+1); else if(ty.endsWith(':intersection'))r=S((o.children||[])[0],h,d+1)
 else if(o.fluid_tag||o.fluidTag)r='~#'+(o.fluid_tag||o.fluidTag); else if(typeof o.fluid==='string')r=(o.fluid[0]==='#'?'~#'+o.fluid.slice(1):FL(o.fluid)?'~'+o.fluid:null); else if(o.fluid&&typeof o.fluid==='object')r=S(o.fluid,'f',d+1)
 else if(typeof o.chemical==='string'||typeof o.gas==='string')r='!'+(o.chemical||o.gas)
 else if(typeof o.tag==='string')r=h==='f'?'~#'+o.tag:h==='c'?'!#'+o.tag:'#'+o.tag
 else if(o.item!=null)r=S(o.item,h,d+1); else if(o.items!=null)r=S(typeof o.items==='string'?o.items:o.items,h,d+1); else if(typeof o.id==='string')r=S(o.id,h,d+1)
 else for(const k of['ingredient','base_ingredient','basePredicate','base','stack','itemStack','item_stack','result','output','value','block','fluids','fluid_type','ing','input','bee'])if(o[k]!=null){r=S(o[k],/fluid/.test(k)?'f':h,d+1);if(r)break}
 return wc(wn(r))}
const lists=(v,h)=>Array.isArray(v)?v.map(x=>S(x,h)).filter(Boolean):v&&typeof v==='object'&&!['item','id','tag','fluid','chemical','ingredient','items','type','basePredicate','stack','fluid_tag','base_ingredient','result','output','block','bee'].some(k=>k in v)?Object.values(v).map(x=>S(x,h)).filter(Boolean):[S(v,h)].filter(Boolean)
const loot=raw.loot||{}
function norm(id,j){ const t=String(j.type).includes(':')?String(j.type):'minecraft:'+j.type; let src=j, grid=null, IN=[],O=[],X={}
 const inner=j.pattern&&!Array.isArray(j.pattern)&&j.pattern.pattern?j.pattern:j.recipe&&j.recipe.pattern?j.recipe:null; const pt=inner?inner.pattern:j.pattern, ky=inner?inner.key:j.key
 if(Array.isArray(pt)&&ky&&typeof pt[0]==='string'){const w=Math.max(...pt.map(r=>r.length)); const c={}; for(const k in ky)c[k]=S(ky[k])||'?'; grid=[w,...pt.flatMap(r=>[...r.padEnd(w)].map(ch=>ch===' '?0:c[ch]??0))]; if(inner&&j.recipe)src={...j.recipe,...j}}
 for(const k in src){ if(SKIP.test(k))continue; const v=src[k]; const h=/fluid/i.test(k)?'f':/chemical|gas/i.test(k)?'c':'i'
  if(v===null)continue
  if(typeof v==='number'){if(k!=='count')X[k]=v;continue} if(typeof v==='boolean')continue
  if(k==='drops'){for(const x of[].concat(v)){if(x&&x.table_id){for(const i of loot[x.table_id]||[])O.push(i)}else{const s=S(x&&(x.output||x.item||x.items||x.id?x:x),h);if(s)O.push(s)}}continue}
  const single=/^(ingredient|input|base|addition|template|item|tool|catalyst|reagent|material)$/.test(k)&&Array.isArray(v)&&!/neovitae|occultism:spirit_trade/.test(t)
  const L=single?[S(v,h)].filter(Boolean):lists(v,h); if(!L.length){if(typeof v==='string'&&v.length<60)X[k]=v;continue}
  if(OUT.test(k)){if(k==='result'&&typeof j.count==='number'&&!/\*/.test(L[0]))L[0]=L[0]+(j.count>1?'*'+j.count:'');O.push(...L)}else IN.push(...L)}
 for(const p of['fluidInput','fluidOutput'])if(src[p+'Variant']){const s=S(src[p+'Variant'],'f');if(s)(p==='fluidInput'?IN:O).push(s+(src[p+'Amount']>1?'*'+src[p+'Amount']:''))}
 if(/block_derived_crop$/.test(t)&&!O.length&&j.block)O.push(j.block)
 return{id,t,g:grid,i:IN,o:O,x:X}}
const N=new Map(); const nz=id=>{let x=N.get(id);if(!x){x=norm(id,R.get(id));N.set(id,x)}return x}
const ids=s=>s.split('|').map(x=>x.replace(/[*%].*$/,'')); const inS=n=>[...(n.g?n.g.slice(1).filter(Boolean):[]),...n.i].flatMap(ids), outS=n=>n.o.flatMap(ids)
const mt=(f,L,exp)=>{ if(f instanceof RegExp)return L.some(i=>f.test(i.replace(/^[~!@]/,'')));f=f instanceof IS?(f.tag?'#'+f.tag:f.id):String(f&&f.id||f); if(f[0]==='@')return L.some(i=>i.startsWith(f.slice(1)+':')); return L.some(i=>i===f||exp&&i[0]==='#'&&f[0]!=='#'&&members(i.slice(1)).includes(f)||f[0]==='#'&&i[0]!=='#'&&members(f.slice(1)).includes(i))}
function match(f,id,j){ if(Array.isArray(f))return f.some(x=>match(x,id,j)); if(f instanceof RegExp)return f.test(id); if(typeof f==='string')return id===f; if(!f)return true
 if(f.id!=null&&!(f.id instanceof RegExp?f.id.test(id):[].concat(f.id).includes(id)))return false; if(f.mod&&!id.startsWith(f.mod+':'))return false; if(f.type&&![].concat(f.type).includes(j.type.includes(':')?j.type:'minecraft:'+j.type))return false
 if(f.output!=null&&!mt(f.output,outS(nz(id))))return false; if(f.input!=null&&!mt(f.input,inS(nz(id)),1))return false; if(f.not&&match(f.not,id,j))return false; return true}
const find=f=>{const s=typeof f==='string'?f:f&&typeof f.id==='string'&&Object.keys(f).length===1?f.id:null; if(s)return R.has(s)?[s]:[]; if(f&&Array.isArray(f.id)&&Object.keys(f).length===1)return f.id.flatMap(x=>find({id:x})); const o=[];for(const [id,j] of R)if(match(f,id,j))o.push(id);return o}
// ---------- scripts de recetas
let auto=0,rem=0,add=0,rep=0
const put=(j,id)=>{id=id||'kubejs:auto_'+(++auto);R.set(id,j);N.delete(id);add++;let cur=id
 const w=new Proxy(j,{get:(o,k)=>{ if(k==='id')return x=>{const J=R.get(cur);R.delete(cur);cur=String(x);if(!cur.includes(':'))cur='kubejs:'+cur;R.set(cur,J);N.delete(cur);return w}
  if(k==='getId')return()=>cur; if(typeof k==='symbol')return undefined
  return(...a)=>{ if(/^(item|fluid)(In|Out)$/.test(k)){const f=k.startsWith('f');const key=(f?'fluid':'item')+(k.endsWith('In')?'_inputs':'_outputs');const v=f?(()=>{const p=typeof a[0]==='object'?a[0]:parse(a[0]);return p.tag?{fluid_tag:p.tag,amount:p.count}:{fluid:p.fluid||p.id,amount:p.amount||p.count||a[1]||1}})():{...[].concat(toJ(a[0]))[0]};const c=a[a.length-1];if(a.length>1&&typeof c==='number'&&c<=1){if(c===0&&k.endsWith('In'))(o._keep=o._keep||[]).push(1);else if(c<1)v.chance=c}(o[key]=o[key]||[]).push(v)}
   else if(/^(require|produce)(Item|Fluid|Chemical)$/.test(k)){const pr=k.startsWith('p'),kd=k.replace(/^require|^produce/,'').toLowerCase();const p=parse(a[0]);const am=typeof a[1]==='number'&&!/^\d+x/.test(String(a[0]))&&a.length>3?a[1]:p.count;const v=kd==='item'?{...(p.tag?{tag:p.tag}:{item:p.id}),count:p.count}:kd==='fluid'?{...(p.tag?{fluid_tag:p.tag}:{fluid:p.id}),amount:am}:{chemical:p.id||p.tag,amount:am};const key=kd+(pr?'_outputs':'_inputs');(o[key]=o[key]||[]).push(v)}
   else if(k==='requireEnergy')o.energy=a[0]; else if(k==='requireSource')o.source=a[0]; else if(k==='time'||k==='cookingTime')o.time=a[0]
   return w}}}); return w}
const cook=t=>(o,i,xp,tm)=>put({type:'minecraft:'+t,ingredient:toJ(i),result:toJ(o),...(tm?{cookingtime:tm}:{})})
const shaped=(o,p,k)=>put({type:'minecraft:crafting_shaped',pattern:[...p],key:Object.fromEntries(Object.entries(k).map(([a,b])=>[a,toJ(b)])),result:toJ(o)}), shapeless=(o,i)=>put({type:'minecraft:crafting_shapeless',ingredients:[].concat(i).flatMap(x=>{const p=x instanceof IS||typeof x==='string'?parse(x):null;return p&&p.count>1?Array(p.count).fill(toJ(p.tag?'#'+p.tag:p.id)):[toJ(x)]}),result:toJ(o)})
const swap=(f,a,b,out)=>{const A=parse(a),B=toJ(b);const an=A.tag?'#'+A.tag:A.id;for(const id of find(f)){let c=0;const w=(o,k,isO)=>{if(Array.isArray(o))return o.map(x=>w(x,k,isO));if(o&&typeof o==='object'){const me=o.tag?'#'+o.tag:(typeof o.item==='string'?o.item:o.id);if(me===an&&(out?isO:!isO)){c++;const n={...o};delete n.tag;delete n.item;delete n.id;return B.tag?{...n,tag:B.tag}:{...n,[out||'id' in o?'id':'item']:B.item||B.id}}return Object.fromEntries(Object.entries(o).map(([q,v])=>[q,w(v,q,isO||OUT.test(q))]))}return o};const J=w(R.get(id),'',false);if(c){R.set(id,J);N.delete(id);rep++}}}
const ev={remove:f=>{for(const id of find(f)){R.delete(id);N.delete(id);rem++}},shaped,shapeless,custom:j=>put(j),smelting:cook('smelting'),blasting:cook('blasting'),smoking:cook('smoking'),campfireCooking:cook('campfire_cooking'),
 stonecutting:(o,i)=>put({type:'minecraft:stonecutting',ingredient:toJ(i),result:toJ(o)}),smithing:(o,t,b,a)=>put({type:'minecraft:smithing_transform',template:toJ(t),base:toJ(b),addition:toJ(a),result:toJ(o)}),
 replaceInput:(f,a,b)=>swap(f,a,b,false),replaceOutput:(f,a,b)=>swap(f,a,b,true),countRecipes:f=>find(f).length,containsRecipe:f=>find(f).length>0,forEachRecipe:(f,cb)=>{for(const id of find(f)){const J=R.get(id);try{cb({getId:()=>id,id,json:J,get:k=>J[k],originalRecipeResult:new IS(nz(id).o[0]?ids(nz(id).o[0])[0]:'minecraft:air'),originalRecipeIngredients:inS(nz(id)).map(i=>new IS(i))})}catch(e){errs.push('forEach '+e.message)}}},
 findRecipeIds:f=>find(f),
 recipes:new Proxy({},{get:(_,ns)=>new Proxy({},{get:(_,ty)=>(...a)=>{ const t=ns+':'+ty; if(ns==='kubejs'&&ty==='shaped'||t==='minecraft:crafting_shaped')return shaped(...a); if(ns==='kubejs'&&ty==='shapeless'||t==='minecraft:crafting_shapeless')return shapeless(...a)
  if(ns==='modern_industrialization')return put({type:t,eu:a[0],duration:a[1]}); if(ns==='modular_machinery_reborn')return put({type:String(a[0]),time:a[1]})
  const sl=a.filter(x=>typeof x!=='number'), nm=a.filter(x=>typeof x==='number'); return put({type:t,result:toJ(sl[0]),ingredients:sl.slice(1).map(x=>x&&x.fluid?x:toJ(x)),...(nm.length?{value:nm[0]}:{})})}})})}
for(const f of H.tweaks)try{f(new Proxy({},{get:(_,k)=>k==='disable'?x=>[].concat(x).forEach(i=>ev.remove({id:i})):k==='getEntry'?()=>[]:()=>D}))}catch(e){errs.push('tweaks '+e.message)}
for(const f of H.recipes)try{f(new Proxy(ev,{get:(o,k)=>k in o?o[k]:(...a)=>{errs.push('metodo '+String(k));return D}}))}catch(e){errs.push('receta: '+e.message+' '+String(e.stack).split('\n').find(l=>l.includes('server_scripts'))?.trim())}
Object.assign(log,{quitadas:rem,anadidas:add,sustituidas:rep})
// ---------- unificacion y salida
const uni=new Map(), utag=new Map(); for(const t of auTags){const M=members(t);if(M.length<2&&!M.length)continue;const x=auTarget(t);for(const i of M)if(!auC.ignored_items.includes(i)){if(!uni.has(i)){uni.set(i,x);utag.set(i,t)}}}
const conv=(s,out)=>s&&s!=='?'?s.split('|').map(x=>{const m=/^([^*%]+)(.*)$/.exec(x);return uni.has(m[1])&&uni.get(m[1])?(out?uni.get(m[1]):'#'+utag.get(m[1]))+m[2]:x}).filter((x,i,a)=>a.indexOf(x)===i).join('|'):s
const DQ={},DT={},DM={}; const seen=new Set(), F=[]; let vac=0,dup=0,noOut=0
for(const [id,j] of R){ let n;try{n=norm(id,j)}catch(e){errs.push('norm '+id+' '+e.message);continue}
 n.o=n.o.map(s=>conv(s,1)); if(!auC.ignored_recipe_types.includes(n.t)){n.i=n.i.map(s=>conv(s));if(n.g)n.g=n.g.map((s,k)=>k&&s?conv(s):s)}
 const dead=s=>s==='?'||ids(s).every(x=>x[0]==='#'&&!members(x.slice(1)).length)
 if(process.env.DBG&&n.g&&n.g.includes('?')&&(DQ[n.t]=(DQ[n.t]||0)+1)<3&&mods.has(id.split(':')[0]))console.log('?',id,JSON.stringify(j.key).slice(0,260)); if([...(n.g?n.g.slice(1).filter(Boolean):[]),...n.i].some(dead)){vac++;for(const s of[...(n.g?n.g.slice(1).filter(Boolean):[]),...n.i].filter(dead)){DT[s]=(DT[s]||0)+1;(DM[id.split(':')[0]]=(DM[id.split(':')[0]]||0)+1)}continue}
 if(!n.o.length&&!n.i.length&&!n.g){noOut++;continue} if(n.g&&!n.o.length){noOut++;continue}
 const k=n.t+JSON.stringify([n.g,n.i,n.o]);if(seen.has(k)){dup++;continue}seen.add(k);F.push(n)}
const used=new Set();for(const n of F)for(const s of[...inS(n)])if(s[0]==='#')used.add(s.slice(1))
const tags={};for(const t of used)tags[t]=members(t)
const all=new Set(items);for(const n of F)for(const s of[...inS(n),...outS(n)])if(!/^[#~!@]/.test(s))all.add(s)
fs.writeFileSync(outF,JSON.stringify({recipes:F,tags,made,items:[...all].sort(),unified:Object.fromEntries([...uni].filter(([a,b])=>a!==b))}))
console.log(log,{final:F.length,sinIngredientes:vac,duplicadas:dup,sinSalida:noOut,etiquetas:used.size,objetos:all.size,creados:Object.keys(made).length,unificados:[...uni].filter(([a,b])=>a!==b).length})
const ec={};for(const e of errs)ec[e]=(ec[e]||0)+1;console.log(Object.entries(ec).slice(0,40)); const nt={};for(const n of F)if(!n.o.length)nt[n.t]=(nt[n.t]||0)+1;console.log('sin salida por tipo',Object.entries(nt).sort((a,b)=>b[1]-a[1]).slice(0,25))
console.log('muertos',Object.entries(DT).sort((a,b)=>b[1]-a[1]).slice(0,45).map(x=>x.join(' ')).join(' ; '));console.log(Object.entries(DM).sort((a,b)=>b[1]-a[1]).slice(0,20).join(' '));
for(const q of['minecraft:furnace','buildinggadgets2:gadget_building','mininggadgets:upgrade_empty','alltheores:steel_ingot','create:andesite_alloy','ae2:controller'])console.log(q,F.filter(n=>outS(n).includes(q)).slice(0,3).map(n=>JSON.stringify(n)).join('\n  '))
