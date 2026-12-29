'use strict';
const $=(s,e=document)=>e.querySelector(s),$$=(s,e=document)=>[...e.querySelectorAll(s)],M=$('#m');
const E=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const N=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const cache=new Map(),J=u=>{if(!cache.has(u))cache.set(u,fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.json()}).catch(e=>{cache.delete(u);throw e}));return cache.get(u)};
const nf=n=>Number(n).toLocaleString('es');
let IT,IX,MODS,META,TAGS,TI;
/* ---------- datos base ---------- */
let basep;
const base=()=>basep??=(async()=>{const [a,m]=await Promise.all([J('data/items.json'),J('data/meta.json')]);IT=[];IX=new Map();MODS=[];META=m;
  for(const [ns,name,L] of a){MODS.push([ns,name,IT.length,L.length]);for(const x of L){IX.set(ns+':'+x[0],IT.length);IT.push({id:ns+':'+x[0],n:x[1],e:x[2]||x[1],k:x[3],m:name})}}})().catch(e=>{basep=null;throw e});
const tags=async()=>{if(!TAGS){TAGS=await J('data/tags.json');const mc=i=>IT[i]?.id.startsWith('minecraft:')?0:1;TAGS.forEach(t=>t[2].sort((a,b)=>mc(a)-mc(b)));TI=new Map(TAGS.map((t,i)=>[t[0],i]))}return TAGS};
const icoN=(k,c='')=>k==null||k<0?`<i class="ic no ${c}"></i>`:`<i class="ic ${c}" style="background-image:url(ico/${k>>10}.webp);background-position:${(k%32)/31*100}% ${((k%1024)>>5)/31*100}%"></i>`;
const ico=(n,c)=>icoN(typeof n=='string'?IT[IX.get(n)]?.k:IT[n]?.k,c);
const nm=i=>IX.has(i)?IT[IX.get(i)].n:i.split(':').pop().replace(/[_/]/g,' ');
const tag=t=>TAGS[TI.get(t)];
/* ---------- recetas ---------- */
const RT=n=>{const T=META.types;let a=0,b=T.length-1;while(a<b){const m=a+b+1>>1;T[m][0]<=n?a=m:b=m-1}return a};
const rec=async n=>(await J(`data/r/${n/META.ck|0}.json`))[n%META.ck];
const XL={cookingtime:['Tiempo',v=>v/20+' s'],duration:['Duración',v=>v/20+' s'],time:['Tiempo',v=>v],ticks:['Tiempo',v=>v/20+' s'],processing_time:['Tiempo',v=>v/20+' s'],processingTime:['Tiempo',v=>v],grow_time:['Crecimiento',v=>v/20+' s'],energy:['Energía',nf],totalEnergy:['Energía',nf],power:['Potencia',nf],eu:['EU/t',nf],fe_per_tick:['FE/t',nf],experience:['Experiencia'],exp:['Experiencia'],xp:['Experiencia'],sourceCost:['Fuente mágica',nf],source:['Fuente mágica'],mercuryFlux:['Flujo de mercurio'],level:['Nivel'],minimum_temperature:['Temp. mín.'],maximum_temperature:['Temp. máx.'],heat_requirement:['Calor'],pressure:['Presión'],tier:['Nivel'],minTier:['Nivel mín.'],techLevel:['Nivel'],upgradeLevel:['Nivel'],syphon:['Esencia'],bloodNeeded:['Sangre'],drain:['Drenaje'],aura:['Aura'],entity:['Criatura'],entity_to_summon:['Invoca'],block:['Bloque'],enchantment:['Encantamiento'],effect:['Efecto'],speed:['Velocidad'],dimension:['Dimensión'],biome:['Bioma']};
function alt(a){a=String(a);const m=a.match(/^(.*?)(?:\*(\d+))?(?:%([\d.]+))?$/);return{k:m[1],c:+m[2]||1,p:m[3]}}
function slot(v){
  if(v===0||v==null)return'<span class="s"></span>';
  const A=String(v).split('|').map(alt),a=A[0],f=a.k[0];let h='',cls='s',href='',list=[];
  const cnt=(liq)=>(a.c>1||liq?`<b>${liq?(a.c>=1000?a.c/1000+' B':a.c+' mB'):a.c>9999?nf(a.c/1000|0)+'k':a.c}</b>`:'')+(a.p?`<u>${+(+a.p).toFixed(2)}%</u>`:'');
  if(f=='#'){const t=tag(a.k.slice(1));cls+=' tg';href='#/t/'+a.k.slice(1);list=t?t[2]:[];return`<a class="${cls}" href="${E(href)}" data-t="${E((t?t[1]:a.k)+'\nVale cualquiera de este grupo ('+list.length+')')}">${icoN(IT[list[0]]?.k)}${cnt()}</a>`}
  if('~!@'.includes(f)){const p=META.pseudo[a.k]||[a.k,-1];return`<a class="s" href="${E('#/p/'+encodeURIComponent(a.k))}" data-t="${E(p[0]+(f=='~'?'\nLíquido':f=='!'?'\nQuímico':'\nAbeja'))}">${p[1]>=0?ico(p[1]):`<span class="px">${E(p[0])}</span>`}${cnt(f!='@')}</a>`}
  list=A.map(x=>+x.k).filter(x=>IT[x]);const it=IT[list[0]];
  return`<a class="${cls}${list.length>1?' tg':''}" href="${E('#/i/'+it.id)}" data-t="${E(it.n+'\n'+it.m+(list.length>1?'\nValen '+list.length+' objetos':''))}">${icoN(it.k)}${cnt()}</a>`}
function recipe(r,n){const T=META.types[RT(n)],[id,g,i,o,x]=r;let h=`<div class="r"><header>${T[3]>=0?ico(T[3]):''}<span>${E(T[2])} <span class="sm">· ${E((MODS.find(m=>m[0]==T[1].split(':')[0])||[,T[1].split(':')[0]])[1])}</span></span></header><div class="rb">`;
  if(g)h+=`<div class="g" style="grid-template-columns:repeat(${g[0]},42px)">${g.slice(1).map(slot).join('')}</div>`;
  if(i.length)h+=`<div class="f">${i.map(slot).join('')}</div>`;
  if(o.length)h+=`<span class="ar" aria-label="da">➜</span><div class="f">${o.map(slot).join('')}</div>`;h+='</div>';
  const nmO=o.length?slotName(o[0]):'';if(nmO)h+=`<div class="rn">${E(nmO)}</div>`;
  const C=new Map();for(const s of [...(g?g.slice(1):[]),...i])if(s){const a=alt(String(s).split('|')[0]),z='~!'.includes(a.k[0]),y=slotName(s)+(a.k[0]=='#'&&tag(a.k.slice(1))?.[2].length>1||String(s).includes('|')?' (vale cualquiera)':'')+(z?' (mB)':'');C.set(y,(C.get(y)||0)+a.c)}
  if(C.size)h+=`<div class="ri">${[...C].map(([k,c])=>`${nf(c)}× ${E(k)}`).join('<br>')}</div>`;
  if(x){const L=Object.entries(x).filter(([k])=>XL[k]).map(([k,v])=>XL[k][0]+': '+E((XL[k][1]||String)(v)));if(L.length)h+=`<div class="rx">${L.join(' · ')}</div>`}
  return h+'</div>'}
function slotName(v){const a=alt(String(v).split('|')[0]),f=a.k[0];return (f=='#'?tag(a.k.slice(1))?.[1]:'~!@'.includes(f)?META.pseudo[a.k]?.[0]:IT[+a.k]?.n)||''}
const showR=async L=>(await Promise.all(L.map(async n=>recipe(await rec(n),n)))).join('');
/* lista de recetas con filtro por tipo y paginada */
function recList(box,L,empty){
  if(!L.length){box.innerHTML=`<p class="mut">${empty}</p>`;return}
  const by=new Map();for(const n of L){const t=RT(n);by.has(t)?by.get(t).push(n):by.set(t,[n])}
  const T=[...by].sort((a,b)=>(META.types[b[0]][1].startsWith('minecraft:')-META.types[a[0]][1].startsWith('minecraft:'))||b[1].length-a[1].length);
  box.innerHTML=(T.length>1?`<div class="chips"><button class="on" data-y="-1">Todas · ${nf(L.length)}</button>${T.slice(0,40).map(([t,l])=>`<button data-y="${t}">${META.types[t][3]>=0?ico(META.types[t][3]):''}${E(META.types[t][2])} · ${nf(l.length)}</button>`).join('')}</div>`:'')+'<div class="rcs"></div><button class="more" hidden></button>';
  let cur=[],at=0,tok=0;const R=$('.rcs',box),B=$('.more',box);
  const more=async()=>{const k=tok,s=cur.slice(at,at+24);at+=24;B.disabled=true;const h=await showR(s);if(k!=tok)return;R.insertAdjacentHTML('beforeend',h);B.disabled=false;B.hidden=at>=cur.length;B.textContent=`Ver más (quedan ${nf(cur.length-at)})`};
  const set=y=>{tok++;at=0;R.innerHTML='';cur=y<0?T.flatMap(x=>x[1]):by.get(y);return more()};
  B.onclick=()=>more().catch(fail);box.onclick=e=>{const b=e.target.closest('[data-y]');if(b){$$('[data-y]',box).forEach(x=>x.classList.toggle('on',x==b));set(+b.dataset.y).catch(fail)}};
  return set(-1)}
/* rellena iconos, nombres y recetas dentro de libros y misiones */
async function enhance(el){
  for(const a of $$('a.it[data-i]',el)){const i=a.dataset.i;if(i[0]=='#'){const t=tag(i.slice(1));a.innerHTML=(t?ico(t[2][0]):'')+E(a.textContent||(t?t[1]:i));if(t)a.href='#/t/'+i.slice(1);continue}
    const t=a.innerHTML;a.innerHTML=ico(i)+`<span>${t||E(nm(i))}</span>`;if(IX.has(i))a.href='#/i/'+i}
  await Promise.all($$('.rc',el).map(async d=>{let n=d.dataset.r;if(d.dataset.f){const k=IX.get(d.dataset.f);if(k==null)return;n=(await info(k)).made.sort((a,b)=>META.types[RT(b)][1].startsWith('minecraft:crafting')-META.types[RT(a)][1].startsWith('minecraft:crafting'))[0]}if(n!=null)d.innerHTML=recipe(await rec(+n),+n)}))}
async function info(k){const d=(await J(`data/i/${k/META.sh|0}.json`))[k%META.sh]||[[],[],[],[],[]];await tags();const u=new Set(d[1]),m=new Set(d[0]);for(const t of d[2]){TAGS[t][3].forEach(x=>u.add(x));TAGS[t][4].forEach(x=>m.add(x))}return{made:[...m],used:[...u],tg:d[2],q:d[3],b:d[4]}}
/* ---------- páginas ---------- */
const FOOT=`<footer>Guía de aficionados, no oficial. Textos, iconos e imágenes pertenecen a sus autores: All The Mods, los creadores de cada mod y Mojang. Traducción de libros y objetos: <a href="https://github.com/luchomart/traductor-es-traducciones" target="_blank" rel="noopener">luchomart</a> (CC BY-NC-SA 4.0), adaptada. Lo que no tiene traducción aparece en inglés. Las recetas se sacan de los archivos del modpack y alguna puede variar en el juego.</footer>`;
const title=t=>document.title=(t?t+' · ':'')+'Guía ATM10 Aeronautics';
async function home(){title();await base();const b=await J('data/b/index.json');M.innerHTML=`<div class="w"><h1>All The Mods 10: Aeronautics</h1><p class="mut">Misiones, objetos, recetas y libros del modpack, para consultarlos sin abrir el juego.</p><div class="big">
  <a class="card" href="#/q">${ico('minecraft:writable_book')}<span>Misiones<small>${nf(META.nq)} misiones</small></span></a>
  <a class="card" href="#/o">${ico('minecraft:crafting_table')}<span>Objetos y recetas<small>${nf(META.ni)} objetos, ${nf(META.n)} recetas</small></span></a>
  <a class="card" href="#/b">${ico('minecraft:enchanted_book')}<span>Libros<small>${b.length} libros y guías</small></span></a></div>${FOOT}</div>`}
let lastO={q:'',m:''};
async function items(mod){title('Objetos');await base();if(mod!=null)lastO={q:'',m:mod};
  M.innerHTML=`<div class="w"><h1>Objetos</h1><div class="bar"><input type="search" id="oq" placeholder="Nombre en español o inglés…" aria-label="Buscar objeto" value="${E(lastO.q)}"><select id="om" aria-label="Mod"><option value="">Todos los mods</option>${[...MODS].sort((a,b)=>a[1].localeCompare(b[1])).map(m=>`<option value="${E(m[0])}">${E(m[1])} (${nf(m[3])})</option>`).join('')}</select></div><p class="mut sm" id="oc" aria-live="polite"></p><div class="cards" id="ol"></div><div id="oe" style="height:1px"></div></div>`;
  const q=$('#oq'),s=$('#om'),l=$('#ol');s.value=lastO.m;let R=[],at=0;
  const more=()=>{const x=R.slice(at,at+120);at+=120;l.insertAdjacentHTML('beforeend',x.map(cardI).join(''))};
  const run=()=>{lastO={q:q.value,m:s.value};R=findI(q.value,s.value);at=0;l.innerHTML='';$('#oc').textContent=nf(R.length)+' objetos';more();while(at<R.length&&$('#oe').getBoundingClientRect().top<innerHeight+300)more()};
  let t;q.oninput=()=>{clearTimeout(t);t=setTimeout(run,120)};s.onchange=run;run();
  new IntersectionObserver(e=>e[0].isIntersecting&&at<R.length&&more(),{root:M,rootMargin:'800px'}).observe($('#oe'))}
const cardI=n=>{const i=IT[n];return`<a class="card" href="${E('#/i/'+i.id)}">${icoN(i.k)}<span>${E(i.n)}<small>${i.e!=i.n?E(i.e)+' · ':''}${E(i.m)}</small></span></a>`};
function findI(q,mod=''){const w=N(q).split(/\s+/).filter(Boolean),R=[];let a=0,b=IT.length;if(mod){const m=MODS.find(x=>x[0]==mod);if(m){a=m[2];b=a+m[3]}}
  if(!w.length){for(let i=a;i<b;i++)R.push(i);return R}const f=w.join(' ');
  for(let i=a;i<b;i++){const t=IT[i];t.s??=N(t.n+'\n'+t.e+'\n'+t.id);if(w.every(x=>t.s.includes(x))){const n=t.nn??=[N(t.n),N(t.e)];R.push([n.includes(f)?0:n.some(z=>z.startsWith(f))?1:n.some(z=>z.includes(f))?2:3,t.id.startsWith('minecraft:')?0:1,t.n.length,i])}}
  return R.sort((x,y)=>x[0]-y[0]||x[1]-y[1]||x[2]-y[2]).map(x=>x[3])}
async function item(id){await base();const k=IX.get(id);if(k==null)return lost('No encuentro ese objeto.');const i=IT[k];title(i.n);const d=await info(k),[qi,bi]=await Promise.all([J('data/q/index.json'),J('data/b/index.json')]);
  const S=new Map(qi.s.map(x=>[x[0],x])),nQ=d.q.length,nB=d.b.length,tb=[['Cómo se consigue',d.made.length],['Para qué sirve',d.used.length],['Misiones',nQ],['Libros',nB]].map((x,j)=>[...x,j]).filter(x=>x[1]||x[2]<2);
  M.innerHTML=`<div class="w"><div class="ih">${icoN(i.k)}<div><h1>${E(i.n)}</h1><div class="mut">${i.e!=i.n?E(i.e)+' · ':''}<a href="${E('#/o/'+id.split(':')[0])}">${E(i.m)}</a></div><code class="sm">${E(id)}</code></div></div><div class="tabs" role="tablist">${tb.map(x=>`<button role="tab" data-j="${x[2]}">${x[0]} (${nf(x[1])})</button>`).join('')}</div><div id="ip"></div></div>`;
  const P=$('#ip'),go=j=>{$$('.tabs button').forEach(b=>{const o=b.dataset.j==j;b.classList.toggle('on',o);b.setAttribute('aria-selected',o)});P.onclick=null;P.innerHTML='';
    if(j==0)return recList(P,d.made,'Este objeto no tiene receta. Suele encontrarse explorando, minando, en cofres, como botín de criaturas o como recompensa de misión.');
    if(j==1)return recList(P,d.used,'Ninguna receta lo usa como ingrediente.');
    if(j==2)P.innerHTML='<div class="cards" style="margin-top:14px">'+d.q.map(([q,r])=>{const s=S.get(q);return s?`<a class="card" href="#/q/${s[1]}/${q}">${ico(s[3])}<span>${E(s[2])}<small>${r?'La da como recompensa':'La pide'}</small></span></a>`:''}).join('')+'</div>';
    if(j==3)P.innerHTML='<div class="cards" style="margin-top:14px">'+d.b.map(([b,e])=>`<a class="card" href="${E('#/b/'+bi[b][0]+'/'+bi[b][6][e][0])}">${ico(bi[b][3])}<span>${E(bi[b][6][e][1])}<small>${E(bi[b][1])}</small></span></a>`).join('')+'</div>'};
  $('.tabs').onclick=e=>{const b=e.target.closest('button');if(b)Promise.resolve(go(+b.dataset.j)).catch(fail)};await go(!d.made.length&&d.used.length?1:0)}
async function tagP(t){await base();await tags();const g=tag(t);if(!g)return lost('No encuentro ese grupo.');title(g[1]);M.innerHTML=`<div class="w"><h1>${E(g[1])}</h1><p class="mut">En las recetas que piden este grupo vale cualquiera de estos objetos. <code>#${E(t)}</code></p><div class="cards">${g[2].map(cardI).join('')}</div></div>`}
let PS;
async function pseudo(k){await base();await tags();const p=META.pseudo[k];if(!p)return lost('No lo encuentro.');title(p[0]);M.innerHTML=`<div class="w"><div class="ih">${p[1]>=0?ico(p[1]):''}<div><h1>${E(p[0])}</h1><div class="mut">${k[0]=='~'?'Líquido':k[0]=='!'?'Químico':'Abeja'} · <code>${E(k.slice(1))}</code></div></div></div><div class="tabs"><button data-j="0">Cómo se consigue</button><button data-j="1">Para qué sirve</button></div><div id="ip"><p class="load">Buscando…</p></div></div>`;
  PS??=await J('data/pseudo.json');const d=PS[k]||[[],[]],go=j=>{$$('.tabs button').forEach(b=>b.classList.toggle('on',b.dataset.j==j));return recList($('#ip'),d[j],'No hay recetas.')};$('.tabs').onclick=e=>{const b=e.target.closest('button');if(b)Promise.resolve(go(+b.dataset.j)).catch(fail)};await go(d[0].length?0:1)}
/* ---------- buscar en todo ---------- */
async function search(q){await base();title('Buscar: '+q);const [qi,bi]=await Promise.all([J('data/q/index.json'),J('data/b/index.json')]),w=N(q).split(/\s+/).filter(Boolean);if(!w.length)return home();
  const ok=s=>{s=N(s);return w.every(x=>s.includes(x))},I=findI(q),Q=qi.s.filter(x=>ok(x[2])),B=[];for(const b of bi)for(const e of b[6])if(ok(e[1]))B.push([b,e]);
  const sec=(t,n,h,x='')=>n?`<h2>${t} <span class="mut sm">(${nf(n)})</span></h2><div class="cards">${h}</div>${x}`:'';
  M.innerHTML=`<div class="w"><h1>«${E(q)}»</h1>${sec('Objetos',I.length,I.slice(0,30).map(cardI).join(''),I.length>30?`<p><button id="all">Ver los ${nf(I.length)} objetos</button></p>`:'')}${sec('Misiones',Q.length,Q.slice(0,60).map(x=>`<a class="card" href="#/q/${x[1]}/${x[0]}">${ico(x[3])}<span>${E(x[2])}<small>${E(chN(qi,x[1]))}</small></span></a>`).join(''))}${sec('Libros',B.length,B.slice(0,60).map(([b,e])=>`<a class="card" href="${E('#/b/'+b[0]+'/'+e[0])}">${ico(b[3])}<span>${E(e[1])}<small>${E(b[1])}</small></span></a>`).join(''))}${I.length+Q.length+B.length?'':'<p class="mut">Nada con ese nombre. Prueba en inglés o con menos palabras.</p>'}</div>`;
  const a=$('#all');if(a)a.onclick=()=>{lastO={q,m:''};location.hash='#/o'}}
const chN=(qi,f)=>{for(const g of qi.g)for(const c of g.c)if(c[0]==f)return c[1];return''};
/* ---------- misiones ---------- */
const U=64,SH={circle:'circle(50%)',square:'none',rsquare:'none',diamond:'polygon(50% 0,100% 50%,50% 100%,0 50%)',hexagon:'polygon(25% 5%,75% 5%,100% 50%,75% 95%,25% 95%,0 50%)',pentagon:'polygon(50% 0,100% 39%,82% 98%,18% 98%,0 39%)',octagon:'polygon(30% 0,70% 0,100% 30%,100% 70%,70% 100%,30% 100%,0 70%,0 30%)',gear:'polygon(42% 0,58% 0,61% 13%,71% 17%,82% 9%,92% 19%,84% 30%,88% 40%,100% 42%,100% 58%,88% 60%,84% 70%,92% 81%,82% 91%,71% 83%,61% 87%,58% 100%,42% 100%,39% 87%,29% 83%,18% 91%,8% 81%,16% 70%,12% 60%,0 58%,0 42%,12% 40%,16% 30%,8% 19%,18% 9%,29% 17%,39% 13%)',heart:'polygon(50% 100%,0 45%,0 22%,15% 5%,35% 5%,50% 20%,65% 5%,85% 5%,100% 22%,100% 45%)'};
let QV=null;const views=new Map();
async function quests(ch,qid){await base();const qi=await J('data/q/index.json');
  if(ch&&!qi.g.some(g=>g.c.some(c=>c[0]==ch))){let c=qi.g.flatMap(g=>g.c).find(c=>c[4]==ch);if(c)ch=c[0];else{const s=qi.s.find(x=>x[0]==ch);if(!s)return lost('No encuentro esa misión.');qid=ch;ch=s[1]}}
  title(ch?chN(qi,ch):'Misiones');
  const side=`<aside class="qs">${qi.g.map(g=>`${g.n?`<h4>${E(g.n)}</h4>`:''}${g.c.map(c=>`<a href="#/q/${c[0]}" class="${c[0]==ch?'on':''}">${ico(c[2])}<span>${E(c[1])}</span><small>${c[3]}</small></a>`).join('')}`).join('')}</aside>`;
  if(!ch){QV=null;M.innerHTML=`<div class="qv idx">${side}<div class="qm" style="display:grid;place-items:center;cursor:default"><p class="mut">Elige un capítulo</p></div></div>`;return}
  if(!(QV&&QV.ch==ch&&document.contains(QV.w))){const d=await J(`data/q/${ch}.json`);draw(ch,d,side,qi)}
  if(qid)await openQ(qid);else closeQ()}
function draw(ch,d,side,qi){
  const oldS=$('.qs')?.scrollTop||0,S=new Map(qi.s.map(x=>[x[0],x])),pos=new Map(d.q.map(q=>[q.i,q]));let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  for(const q of [...d.q,...d.l.map(l=>({x:l[0],y:l[1],s:l[4]}))]){const r=q.s/2;x0=Math.min(x0,q.x-r);y0=Math.min(y0,q.y-r);x1=Math.max(x1,q.x+r);y1=Math.max(y1,q.y+r)}
  if(x0>x1){x0=y0=-1;x1=y1=1}
  const node=(q,c,lab)=>{const h=(q.h||'circle').toLowerCase(),r=q.s*U;return`<button class="q ${c} ${h=='none'||h=='invisible'?'iv':''}" data-q="${q.i}" aria-label="${E(lab)}" data-t="${E(lab)}" style="left:${(q.x*U-r/2).toFixed(1)}px;top:${(q.y*U-r/2).toFixed(1)}px;width:${r}px;height:${r}px;--c:${SH[h]||SH.circle};${h=='rsquare'?'--r:18%':''}">${q.pi?`<img src="${E(q.pi)}" alt="" loading="lazy">`:q.ic?ico(q.ic):q.ck?`<span class="ck" style="font-size:${r*.45}px">✓</span>`:''}</button>`};
  let L='';for(const q of d.q)if(q.p&&!q.hl)for(const p of q.p){const a=typeof p=='string'&&pos.get(p);if(a)L+=`<line data-a="${a.i}" data-b="${q.i}" x1="${a.x*U}" y1="${a.y*U}" x2="${q.x*U}" y2="${q.y*U}"/>`}
  const im=d.im.map(i=>`<img class="d ${/^https?:/.test(i[7]||'')||/^[0-9A-F]{16}$/.test(i[7]||'')?'k':''}" data-k="${E(i[7]||'')}" loading="lazy" src="${E(i[0])}" alt="" draggable="false" style="left:${(i[1]-i[3]/2)*U}px;top:${(i[2]-i[4]/2)*U}px;width:${i[3]*U}px;height:${i[4]*U}px;opacity:${i[6]/255};${i[5]?`transform:rotate(${i[5]}deg)`:''}">`).join('');
  const plain=h=>{const t=document.createElement('template');t.innerHTML=h;return t.content.textContent};
  M.innerHTML=`<div class="qv">${side}<div class="qm"><div class="qt"><a class="mb1" href="#/q"><button tabindex="-1">☰ Capítulos</button></a><b>${E(plain(d.n))}</b></div><div class="qw">${im}<svg width="1" height="1">${L}</svg>${d.l.map(l=>{const s=S.get(l[2])||[,, '?',''];return node({i:l[2],x:l[0],y:l[1],s:l[4],h:l[5],ic:s[3]},'lk',s[2])}).join('')}${d.q.map(q=>node(q,q.o?'op':'',plain(q.n))).join('')}</div><div class="zb"><button data-z="1.35" aria-label="Acercar">+</button><button data-z=".74" aria-label="Alejar">−</button><button data-z="0" aria-label="Ver todo">⤢</button></div></div><aside class="qp" hidden></aside></div>`;
  $('.qs').scrollTop=oldS;const v=$('.qm'),w=$('.qw');let k=1,tx=0,ty=0;const set=()=>{w.style.transform=`translate(${tx}px,${ty}px) scale(${k})`;views.set(ch,[k,tx,ty])};
  const fit=()=>{const r=v.getBoundingClientRect(),W=(x1-x0+1)*U,H=(y1-y0+1)*U;k=Math.min(1.2,Math.max(r.width/W,.12),Math.max(r.height/H,.12));const kk=Math.min(r.width/W,r.height/H);k=Math.max(Math.min(1.2,kk),innerWidth<820?.32:.2);tx=r.width/2-(x0+x1)/2*U*k;ty=r.height/2-(y0+y1)/2*U*k;set()};
  const zoom=(f,cx,cy)=>{const n=Math.min(3,Math.max(.06,k*f));tx=cx-(cx-tx)*n/k;ty=cy-(cy-ty)*n/k;k=n;set()};
  const sv=views.get(ch);if(sv){[k,tx,ty]=sv;set()}else fit();
  const P=new Map();let mv=0,dist=0;
  v.onpointerdown=e=>{if(e.target.closest('.qt,.zb'))return;P.set(e.pointerId,[e.clientX,e.clientY]);mv=0;dist=0};
  v.onpointermove=e=>{const p=P.get(e.pointerId);if(!p)return;const dx=e.clientX-p[0],dy=e.clientY-p[1];
    if(P.size==1){mv+=Math.abs(dx)+Math.abs(dy);if(mv>5){try{v.setPointerCapture(e.pointerId)}catch{}v.classList.add('dr');tx+=dx;ty+=dy;set()}}
    p[0]=e.clientX;p[1]=e.clientY;
    if(P.size==2){mv=99;const [a,b]=[...P.values()],D=Math.hypot(a[0]-b[0],a[1]-b[1]),r=v.getBoundingClientRect();if(dist)zoom(D/dist,(a[0]+b[0])/2-r.left,(a[1]+b[1])/2-r.top);dist=D}};
  const up=e=>{P.delete(e.pointerId);dist=0;if(!P.size)v.classList.remove('dr')};v.onpointerup=v.onpointercancel=up;
  v.onwheel=e=>{e.preventDefault();const r=v.getBoundingClientRect();zoom(Math.exp(-e.deltaY*(e.deltaMode?.05:.0015)),e.clientX-r.left,e.clientY-r.top)};
  v.onclick=e=>{const z=e.target.closest('[data-z]');if(z){const r=v.getBoundingClientRect();return+z.dataset.z?zoom(+z.dataset.z,r.width/2,r.height/2):fit()}if(mv>5&&e.detail){mv=0;return}
    const q=e.target.closest('[data-q]');if(q){location.hash=`#/q/${pos.has(q.dataset.q)?ch+'/':''}${q.dataset.q}`;return}
    const g=e.target.closest('img.k');if(g){const u=g.dataset.k;if(u.startsWith('http'))window.open(u,'_blank','noopener');else location.hash='#/q/'+u;return}
    if(!e.target.closest('.qt,.zb')&&!$('.qp').hidden)location.hash='#/q/'+ch};
  QV={ch,d,w,S,pos,center(q){const r=v.getBoundingClientRect(),m=innerWidth<820,vh=m?r.height*.32:r.height,sx=q.x*U*k+tx,sy=q.y*U*k+ty;if(k<.35)k=.6;else if(sx>40&&sx<r.width-40&&sy>50&&sy<vh-30)return;tx=r.width/2-q.x*U*k;ty=vh/2-q.y*U*k+(m?20:0);set()}}}
function closeQ(){const p=$('.qp');if(p)p.hidden=true;$$('.q.on').forEach(x=>x.classList.remove('on'));$$('line.hi').forEach(x=>x.classList.remove('hi'))}
const TT={kill:'Matar',structure:'Encontrar estructura',biome:'Visitar bioma',dimension:'Visitar dimensión',advancement:'Conseguir logro',observation:'Observar',fluid:'Líquido'};
async function openQ(id){const q=QV.pos.get(id),p=$('.qp');if(!q)return closeQ();await tags();closeQ();const T=(await J('data/q/index.json')).t;
  const it=(o,r)=>{let i=Array.isArray(o.i)?o.i[0]:o.i,x='';if(i){const many=Array.isArray(o.i)&&o.i.length>1,t=i[0]=='#'&&tag(i.slice(1));const ic=t?ico(t[2][0]):ico(i),n=o.n||(t?E(t[1]):E(nm(i)));x=`<span>${o.c>1?`<b>${nf(o.c)}×</b> `:''}<a ${t?`href="${E('#/t/'+i.slice(1))}"`:IX.has(i)?`href="${E('#/i/'+i)}"`:''}>${n}</a>${many?`<details><summary>Vale cualquiera de ${o.i.length}</summary>${o.i.map(z=>z[0]=='#'?`<a class=it href="${E('#/t/'+z.slice(1))}">${E(tag(z.slice(1))?.[1]||z)}</a>`:`<a class=it data-i="${E(z)}"></a>`).join('<br>')}</details>`:''}${o.o?' <small class="mut">(opcional)</small>':''}${o.u?' <small class="mut">(se entrega)</small>':''}</span>`;return`<li>${ic}${x}</li>`}
    const xp=o.t=='xp'||o.t=='xp_levels',tb=o.tb&&T[o.tb],W=tb?tb.r.reduce((a,z)=>a+(+z[3]||0),0):0;
    return`<li>${ico(o.ic||(tb?'minecraft:chest':xp?'minecraft:experience_bottle':o.t=='checkmark'?'minecraft:lime_dye':o.t=='kill'?'minecraft:iron_sword':'minecraft:compass'))}<span>${xp&&o.c?`<b>${nf(o.c)}</b> `:!r&&o.c>1?`<b>${nf(o.c)}×</b> `:''}${o.n||''}${o.d?(o.n&&o.n!=o.d?': ':'')+E(o.d):''}${tb?`<details><summary>${E(tb.n)} (${tb.r.length} opciones)</summary><ul class="li">${tb.r.map(z=>`<li>${z[0]?ico(z[0]):''}<span>${z[2]*z[1]>1?z[2]*z[1]+'× ':''}${z[0]?`<a ${IX.has(z[0])?`href="${E('#/i/'+z[0])}"`:''}>${E(nm(z[0]))}</a>`:E({xp:'Experiencia',xp_levels:'Niveles',command:'Efecto especial',loot:'Botín'}[z[4]]||z[4])+(z[5]&&z[4]!='command'?' '+E(z[5]):'')} ${o.t!='choice'&&W?`<small class="mut">${(z[3]/W*100).toFixed(z[3]/W<.01?2:1)}%</small>`:''}</span></li>`).join('')}</ul></details>`:''}${o.o?' <small class="mut">(opcional)</small>':''}</span></li>`};
  const ql=(x)=>{const a=typeof x=='string'?x:x[0],s=QV.S.get(a);return s?`<li>${ico(s[3])}<span><a href="#/q/${s[1]}/${a}">${E(s[2])}</a></span></li>`:''},nx=QV.d.q.filter(z=>z.p?.some(y=>(typeof y=='string'?y:y[0])==id));
  const sec=(t,h)=>h?`<h3>${t}</h3><ul class="li">${h}</ul>`:'';
  p.innerHTML=`<button class="x" aria-label="Cerrar">✕</button><h2>${q.n}</h2>${q.u?`<p class="mut">${q.u}</p>`:''}${q.o?'<p class="mut sm">Misión opcional</p>':''}${q.d||''}${sec('Qué pide',q.t.map(o=>it(o)).join(''))}${sec('Recompensas',q.r.map(o=>it(o,1)).join(''))}${sec('Antes hay que hacer',(q.p||[]).map(ql).join(''))}${sec('Desbloquea',nx.map(z=>ql(z.i)).join(''))}`;
  p.hidden=false;p.scrollTop=0;$('.x',p).onclick=()=>location.hash='#/q/'+QV.ch;$(`.q[data-q="${id}"]:not(.lk)`)?.classList.add('on');$$('line').forEach(l=>l.classList.toggle('hi',l.dataset.a==id||l.dataset.b==id));QV.center(q);await enhance(p)}
/* ---------- libros ---------- */
async function books(){await base();title('Libros');const B=await J('data/b/index.json');M.innerHTML=`<div class="w"><h1>Libros y guías</h1><div class="cards">${B.map(b=>`<a class="card" href="${E('#/b/'+b[0])}">${b[3]&&IX.has(b[3])?ico(b[3]):ico('minecraft:book')}<span>${E(b[1])}<small>${E(b[2])} · ${b[4]} ${b[4]==1?'capítulo':'capítulos'}</small></span></a>`).join('')}</div>${FOOT}</div>`}
async function book(id,en){await base();await tags();const B=(await J('data/b/index.json')).find(b=>b[0]==id);if(!B)return lost('No encuentro ese libro.');const d=await J(`data/b/${id}.json`),k=en?d.e.findIndex(e=>e.i==en):-1;title(B[1]);
  if(en&&k<0)return void location.replace('#/b/'+id);const cur=d.e[k],u=e=>E('#/b/'+id+'/'+e.i);
  const kids=new Map(),inC=new Map();for(const e of d.e)(inC.get(e.c)||inC.set(e.c,[]).get(e.c)).push(e);const ids=new Set(d.c.map(c=>c.i));for(const c of d.c){const p=ids.has(c.p)?c.p:null;(kids.get(p)||kids.set(p,[]).get(p)).push(c)}
  const has=(c,e)=>e&&(e.c==c.i||(kids.get(c.i)||[]).some(z=>has(z,e))),cat=c=>`<details ${d.c.length<3||has(c,cur)?'open':''}><summary>${c.n||'Otros'}</summary>${(kids.get(c.i)||[]).map(cat).join('')}${(inC.get(c.i)||[]).map(ent).join('')}</details>`,ent=e=>`<a href="${u(e)}" class="${e==cur?'on':''}">${e.ic&&IX.has(e.ic)?ico(e.ic):''}<span>${e.n}</span></a>`;
  const ord=[];const wk=c=>{(kids.get(c.i)||[]).forEach(wk);ord.push(...(inC.get(c.i)||[]))};(kids.get(null)||[]).forEach(wk);const rest=d.e.filter(e=>!ids.has(e.c));ord.push(...rest);const at=ord.indexOf(cur),old=$('.bs')?.dataset.b==id?$('.bs').scrollTop:0;
  M.innerHTML=`<div class="bv ${cur?'en':''}"><aside class="bs" data-b="${E(id)}"><p style="margin:4px 6px"><a href="#/b" style="display:inline;padding:0;color:var(--k)">‹ Todos los libros</a></p><h3 style="margin:8px 6px">${E(B[1])}</h3>${(kids.get(null)||[]).map(cat).join('')}${rest.map(ent).join('')}</aside><div class="bc"><div class="w bk">${cur?`<p class="mb1"><a href="${E('#/b/'+id)}">☰ Índice de ${E(B[1])}</a></p>${/^<h1/.test(cur.h)?'':`<h1>${cur.n}</h1>`}${cur.h||'<p class="mut">Esta página está vacía en el juego.</p>'}<div class="pn">${at>0?`<a href="${u(ord[at-1])}">‹ ${ord[at-1].n}</a>`:'<span></span>'}${ord[at+1]?`<a href="${u(ord[at+1])}">${ord[at+1].n} ›</a>`:''}</div>`:`<h1>${E(B[1])}</h1><p>${d.in||''}</p><p class="mut">Elige un capítulo en el índice.</p>`}</div></div></div>`;
  $('.bs').scrollTop=old;const o=$('.bs a.on');if(o&&!old)o.scrollIntoView({block:'center'});await enhance($('.bk'))}
/* ---------- rutas ---------- */
const lost=t=>{M.innerHTML=`<div class="w"><h1>${E(t)}</h1><p><a href="#/">Volver al inicio</a></p></div>`};
const fail=e=>{console.error(e);M.innerHTML=`<div class="w"><h1>No se ha podido cargar</h1><p class="mut">Comprueba la conexión.</p><button id="rt">Reintentar</button></div>`;$('#rt').onclick=route};
const scr=new Map();let lastH='';
async function route(){const h=location.hash||'#/';if(lastH)scr.set(lastH,M.scrollTop);let p;try{p=decodeURIComponent(h.slice(2))}catch{p=h.slice(2)}const i=p.indexOf('/'),a=i<0?p:p.slice(0,i),r=i<0?'':p.slice(i+1);
  $('#tip').hidden=true;$$('nav a').forEach(x=>x.classList.toggle('on',x.dataset.n==({i:'o',t:'o',p:'o'}[a]||a)));if(a!='s')$('#gs').value='';lastH=h;
  try{if(!IT)M.innerHTML='<p class="load">Cargando la guía…</p>';
    if(a=='q'){const [c,q]=r.split('/');await quests(c,q)}else{QV=null;await({'':home,o:()=>items(r||null),i:()=>item(r),t:()=>tagP(r),p:()=>pseudo(r),b:()=>{const j=r.indexOf('/');return r?book(j<0?r:r.slice(0,j),j<0?'':r.slice(j+1)):books()},s:()=>search(r)}[a]||(()=>lost('Página no encontrada')))()}
    if(lastH==h&&a!='q')M.scrollTop=back?scr.get(h)||0:0}catch(e){if(lastH==h)fail(e)}back=false}
let back=false;addEventListener('popstate',()=>{});addEventListener('hashchange',()=>{route()});
if('navigation'in window)navigation.addEventListener('navigate',e=>{back=e.navigationType=='traverse'});
let gt;$('#gs').oninput=e=>{clearTimeout(gt);const v=e.target.value.trim();gt=setTimeout(()=>{if(v.length>1){const h='#/s/'+encodeURIComponent(v);if(location.hash.startsWith('#/s/')){history.replaceState(null,'',h);route()}else location.hash=h}},250)};
/* etiqueta flotante (ratón) */
const tip=$('#tip');document.addEventListener('pointerover',e=>{const t=e.pointerType=='mouse'&&e.target.closest?.('[data-t]');if(!t){tip.hidden=true;return}const [a,...b]=t.dataset.t.split('\n');tip.innerHTML=E(a)+b.map(x=>`<small>${E(x)}</small>`).join('');tip.hidden=false});
document.addEventListener('pointermove',e=>{if(!tip.hidden){tip.style.left=Math.min(e.clientX+14,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=Math.min(e.clientY+16,innerHeight-tip.offsetHeight-8)+'px'}});
document.addEventListener('keydown',e=>{if(e.key=='Escape'&&$('.qp')&&!$('.qp').hidden)location.hash='#/q/'+QV.ch;if(e.key=='/'&&!/INPUT|SELECT/.test(document.activeElement.tagName)){e.preventDefault();$('#gs').focus()}});
route();
