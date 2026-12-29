'use strict'
const $=id=>document.getElementById(id), all=s=>Array.from(document.querySelectorAll(s))
const {DAYS,REV,MANDA,SIGHRA,JYA,R,STEP,INCL,NODES,APOGEE,EPOCH_UT,LANKA_EAST,BODIES,STARS,SIGNS,OBLIQUITY,EARTH_D,SUN_D,MOON_D}=canon
const mod=(x,n=360)=>(x%n+n)%n, delta=x=>mod(x+180)-180, fx=(x,n=4)=>x.toFixed(n), val=id=>$(id).valueAsNumber
const fmt=x=>x.toLocaleString('en-US',{maximumFractionDigits:7})
const link=id=>`<a href="#v${id}">${id}</a>`
const table=(cols,rows)=>`<div class="scroll"><table><thead><tr>${cols.map(x=>`<th>${x}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>'<tr>'+row.map(x=>`<td>${x}</td>`).join('')+'</tr>').join('')}</tbody></table></div>`
const box=(h,p)=>`<div class="box"><h3>${h}</h3>${p}</div>`
const repo='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
const lag='https://jayakumarpommala.github.io/lagada-engine/docs/#'
const a=(url,title)=>`<a href="${url}">${title} ↗</a>`
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[-\s]/g,'')
const articles=all('article'), chapters=all('#reading section')
const catalog=articles.map(el=>({id:el.id.slice(1),subject:el.querySelector('h3').lastChild.data,
  devanagari:el.querySelector('.dev').textContent,iast:el.querySelector('.iast').textContent,
  translation:el.querySelector('.tr').textContent,explanation:el.querySelector('.ex').textContent,
  rule:el.querySelector('.math strong')?.textContent||'',example:el.querySelector('.math')?.lastChild.data||'',
  commentaryStart:+el.querySelector('.comm').dataset.line}))
const corpus=catalog.map(r=>norm(Object.values(r).slice(1,-1).join(' ')))
let bh={},commentIndex={},readingSize=1,current='overview',activeDay=0,snapshot=[],historyLog=[]
const sessionId=Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,9)
let serial=0
function log(stage,data={},level='info'){
 const entry={schema:1,session:sessionId,sequence:++serial,utc:new Date().toISOString(),page:current,stage,level,data}
 historyLog.push(entry)
 if(current==='diagnostics')renderLog()
}
function renderLog(){
 $('log').textContent=historyLog.length?historyLog.slice(-100).reverse().map(row=>row.utc+'  '+row.level+'  '+row.stage+'  '+JSON.stringify(row.data).slice(0,240)).join('\n'):'No recorded actions.'
}
window.addEventListener('error',e=>log('browser.error',{message:e.message,line:e.lineno,column:e.colno},'error'))
window.addEventListener('unhandledrejection',e=>log('browser.rejection',{reason:String(e.reason)},'error'))
function renderComm(el){
 const data=bh[el.dataset.line],target=el.querySelector('div')
 if(!data||target.childElementCount)return
 target.textContent=''
 for(const [i,lang] of ['sa','sa-Latn'].entries()){
   const p=document.createElement('p');p.lang=lang;p.className='passage';p.textContent=data[2-i];target.append(p)
 }
}
async function loadText(){
 try{
 const bytes=Uint8Array.from(atob($('bh').textContent),x=>x.charCodeAt(0))
 bh=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json()
 for(const [k,v] of Object.entries(bh))commentIndex[k]=norm(v[1]+v[2])
 all('.comm[open]').forEach(renderComm)
 log('commentary.loaded',{ranges:Object.keys(bh).length,verses:catalog.length})
 }catch(e){log('commentary.unavailable',{message:String(e)},'error')
 all('.comm>div').forEach(el=>el.innerHTML=`Open the ${a('https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm','source edition')} or use a current browser to read offline.`)}
 if(!$('reading').hidden)search()
}
all('.comm').forEach(el=>el.ontoggle=()=>{if(el.open){renderComm(el);log('verse.commentary',{verse:el.closest('article').id.slice(1),line:+el.dataset.line})}})
$('cards').innerHTML=chapters.map((s,i)=>`<a class="box" href="#${s.id}"><b>Chapter 0${i+1} &nbsp; →</b><h3>${s.querySelector('h2').innerHTML}</h3>${s.querySelector('p').textContent}</a>`).join('')
$('variants').innerHTML=table(['Verse','Reading or caution'],all('.note').map(n=>[link(n.closest('article').id.slice(1)),n.lastChild.data]).concat([[link('2.5'),'Lines 1366–1367 pair 9,728 with a root of 12. The number words and the reverse check both give 1,728. <a href="#commentary-checks">See the residuals</a>.'],[link('4.6'),'The second 5 in the commentary corresponds to the round Earth verse.'],[link('2.32'),'One kuṭṭaka discussion covers this verse and II.33.']]))
function search(){
 const raw=$('search').value.trim(),q=norm(raw),field=$('field').value
 let count=0
 articles.forEach((el,i)=>{
 const r=catalog[i],chMatch=!current.startsWith('ch')||current==='ch'+r.id[0]
 const match=/^v?\d\.\d+$/.test(raw)?raw.replace(/^v/,'')===r.id:
 (field!=='comm'&&corpus[i].includes(q))||(field!=='verse'&&commentIndex[r.commentaryStart]?.includes(q))
 el.hidden=!(raw?match:chMatch)||!el.querySelector(".comm summary").textContent.includes($("author").value)
 if(!el.hidden)count++
 })
 chapters.forEach(ch=>ch.hidden=!ch.querySelector('article:not([hidden])'))
 $('status').textContent=`${count} ${count===1?'verse':'verses'}${raw?' across all chapters':''} · `+(Object.keys(bh).length?'Sanskrit commentary ready':'Preparing Sanskrit commentary…')
}
$("author").onchange=search;$("search").oninput=search;$('field').onchange=search
$('view').onchange=()=>{for(const v of ['dev','iast'])document.body.classList.toggle(v+'Only',$('view').value===v)}
for(const [id,k] of [['larger',1],['smaller',-1]])$(id).onclick=()=>document.documentElement.style.setProperty('--size',readingSize=Math.max(.8,Math.min(1.7,readingSize+.1)))
$('expand').onclick=()=>{const open=$('expand').textContent.startsWith('Open')
 all('article:not([hidden]) .comm').forEach(el=>el.open=open)
 $('expand').textContent=open?'Close commentaries':'Open commentaries'}
function inventory(){
 const rows=catalog.filter(r=>(!$('only').checked||r.rule)&&(!current.startsWith('rules')||!current[5]||current[5]===r.id[0])&&norm(r.subject+r.id+r.rule).includes(norm($('ruleSearch').value)))
 $('rules').querySelector('h2').textContent=routeName(current)
 $('inventory').innerHTML=`${rows.length} entries`+table(['Verse','Subject','Formula or procedure'],rows.map(r=>[link(r.id),r.subject,r.rule||'Descriptive verse']))
}
$('only').onchange=inventory;$('ruleSearch').oninput=inventory
// Native numerical profile. Use integer residues before adding fractional days.
function J(x){
 const a=mod(x),q=Math.min(a%180,180-a%180)/STEP,i=Math.min(23,Math.floor(q))
 return (a>180?-1:1)*(JYA[i]+(q-i)*(JYA[i+1]-JYA[i]))
}
function arc(x){
 const y=Math.abs(x);let i=0
 while(i<23&&JYA[i+1]<y)i++
 return Math.sign(x)*STEP*(i+(y-JYA[i])/(JYA[i+1]-JYA[i]))
}
const sin=x=>J(x)/R, cos=x=>sin(90-x)
function track(i,t){
 const w=Math.trunc(t), n=REV[i]
 const residue=Number(BigInt(w+3*DAYS/4)*BigInt(n)%BigInt(DAYS))
 return mod((mod(residue,DAYS)+(t-w)*n)*360/DAYS)
}
function equation(k,pair,fast=false){
 const y=J(k),x=J(90-k),f=(pair[0]+(pair[1]-pair[0])*Math.abs(y)/R)/360
 if(fast){const h=Math.hypot(y*f,R+x*f);return [arc(y*f*R/h),h]}
 let h=R
 for(let i=0;i<48;i++){const next=Math.hypot(y,x+f*h);if(Math.abs(next-h)<1e-9){h=next;break}h=next}
 return [-arc(y*f),h]
}
function planet(i,t){
 const name=BODIES[i]
 if(i>6){const lon=mod(track(8,t)+(i===8?180:0));return {name,lon,mean:lon,lat:0}}
 let m=track(i,t),u=i===1?track(7,t):APOGEE[i],s=0,p=m
 if(i===2||i===3){s=m;p=m=track(0,t);u=mod(u-equation(s-m,SIGHRA[i],true)[0]/2)}
 if(i>=4){s=track(0,t);p=mod(m+equation(m-u,MANDA[i])[0]/2);p=mod(p+equation(s-p,SIGHRA[i],true)[0]/2)}
 const [slow,km]=equation(p-u,MANDA[i]),after=mod(m+slow)
 const [fast,ks]=i>=2?equation(s-after,SIGHRA[i],true):[0,R]
 const lon=mod(after+fast),K=km*ks/R
 const lat=i===0?0:i===1?arc(J(INCL[i])*sin(lon-track(8,t))):INCL[i]*J((i<4?s:lon)-NODES[i-2])/K
 return {name,lon,lat,mean:m,apsis:u,trial:p,slow,after,fast,K}
}
function chart(day){
 return BODIES.map((_,i)=>{const p=planet(i,day),q=Math.floor(p.lon*3/10)
 return {...p,speed:delta(planet(i,day+.05).lon-planet(i,day-.05).lon)/((day+.05)-(day-.05)),
 sign:SIGNS[Math.floor(q/9)],star:STARS[Math.floor(q/4)],pada:q%4+1,q}})
}
function vector(t,lat,east){
 const theta=track(0,t)+360*mod(t,1)-90+east-LANKA_EAST
 const y=cos(lat)*sin(theta),z=sin(lat)
 return [cos(lat)*cos(theta),y*cos(OBLIQUITY)+z*sin(OBLIQUITY),z*cos(OBLIQUITY)-y*sin(OBLIQUITY)]
}
function altitude(t,lat,east,i=0){
 const [x,y,z]=vector(t,lat,east),p=planet(i,t)
 return (x*cos(p.lon)+y*sin(p.lon))*cos(p.lat)+z*sin(p.lat)
}
function root(f,l,r){
 const sign=f(l)>=0
 for(let k=0;k<56&&r-l>1e-9;k++){const m=(l+r)/2;if((f(m)>=0)===sign)l=m;else r=m}
 return (l+r)/2
}
function minimum(f,l,r){
 for(let k=0;k<56;k++){const a=(2*l+r)/3,b=(l+2*r)/3;if(f(a)<f(b))r=b;else l=a}
 return (l+r)/2
}
function daylight(t,lat,east){
 const off=.25+(east-LANKA_EAST)/360,start=Math.floor(t+off+1e-10)-off,f=x=>altitude(start+x,lat,east)
 const times=Array.from({length:49},(_,k)=>k/48).concat([minimum(x=>-f(x),.4,.6),minimum(f,0,.1),minimum(f,.9,1)]).sort((a,b)=>a-b)
 const hits=[]
 for(let i=1;i<times.length;i++){
 const l=times[i-1],r=times[i]
 if(f(l)*f(r)<0||f(l)===0){const h=f(l)===0?l:root(f,l,r)
 if(h<1&&f(h-.00001)*f(h+.00001)<0)hits.push({type:f(r)>f(l)?'Sunrise':'Sunset',hour:h*24})}}
 let duration=0,pr=0
 for(const x of [...hits.map(x=>x.hour),24]){if(f((pr+x)/48)>0)duration+=x-pr;pr=x}
 return {hits,duration}
}
function eclipses(start,span,lat,east){
 const results=[]
 for(const solar of [true,false]){
 const phase=t=>delta(planet(1,t).lon-planet(0,t).lon-(solar?0:180))
 function discs(t){
 const sun=planet(0,t),moon=planet(1,t),unit=216000*10000/62832
 const ds=unit*REV[1]/REV[0]*sun.K/R,dm=unit*moon.K/R,L=ds*EARTH_D/(SUN_D-EARTH_D)
 const W=EARTH_D*(L-dm)/L
 let x=60*delta(moon.lon-sun.lon-(solar?0:180)),y=60*moon.lat
 if(solar){const [ox,oy,oz]=vector(t,lat,east),scale=R*EARTH_D/2*(1/dm-1/ds)
 x-=scale*(oy*cos(sun.lon)-ox*sin(sun.lon));y-=scale*oz}
 const a=solar?R*SUN_D/(2*ds):R*MOON_D/(2*dm),b=solar?R*MOON_D/(2*dm):R*W/(2*dm)
 return [Math.hypot(x,y),a,b]
 }
 const edge=t=>{const [d,a,b]=discs(t);return d-a-b},inside=t=>{const [d,a,b]=discs(t);return d-Math.abs(a-b)}
 for(let j=-1;j<=span;j++){
 const t=start+j
 if(phase(t)>0||phase(t+1)<=0)continue
 const p=root(phase,t,t+1)
 if(Math.abs(planet(1,p).lat)>2)continue
 const peak=minimum(edge,p-.35,p+.35)
 if(peak<start||peak>=start+span||edge(peak)>0)continue
 const first=root(edge,p-.35,peak),last=root(edge,peak,p+.35),mid=minimum(inside,first,last)
 let kind='partial',times=[first,peak,last]
 if(inside(mid)<0){const [,a,b]=discs(mid);kind=b>=a?'total':'annular';times=[first,root(inside,first,mid),peak,root(inside,mid,last),last]}
 const [d,a,b]=discs(peak)
 results.push({peak,body:solar?'Solar':'Lunar',kind,magnitude:(a+b-d)/(2*a),contacts:times.map(h=>({jd:h+EPOCH_UT,above:altitude(h,lat,east,solar?0:1)>0}))})
 }
 }
 return results.sort((a,b)=>a.peak-b.peak)
}
const Y=REV[0],M=REV[1]-Y,T=M*30
$('cycles').innerHTML=table(['Quantity','Derivation','Total'],[
['Solar years','I.3',Y],['Earth rotations','I.3',DAYS+Y],['Civil days','Earth − Sun',DAYS],
['Lunar turns','I.3',REV[1]],['Lunations','Moon − Sun',M],['Solar months','12 × years',12*Y],
['Intercalations','Lunations − solar months',M-12*Y],['Tithis','30 × lunations',T],['Omitted tithis','Tithis − civil days',T-DAYS]
].map(([k,v,x])=>[k,v,fmt(x)]))
const menu=all('nav a'),routeName=id=>menu.find(n=>n.hash==='#'+id)?.textContent.trim()||id
function page(id,body){
 const el=document.createElement('section');el.id=id
 el.innerHTML=`<h2>${routeName(id)}</h2>`+body;$('pages').append(el)
}
const findings=[
 ['arithmetic','Two counts of a cosmic day','Numerical identity','14 Manus × 72 yugas = 1,008 yugas. The value reached by grouping in I.5 is stated directly in III.8.',['1.5','3.8']],
 ['arithmetic','A square of a sum','Algebraic check','The cube sum equals the square of a triangular number. Through 5 the sum is 225, the square of 15. That 225 also appears in the sine grid is a coincidence unless further evidence connects the passages.',['2.21','2.22']],
 ['modular','The fourth-quarter residue','Derived','The seven planetary counts are divisible by four. At three quarters of a yuga their mean phases vanish, but 488,219 and −232,226 leave phases of 90° and 180°. True positions still need corrections.',['1.3','1.4','3.23']],
 ['modular','Hours generate the week','Derived','Advancing by 24 positions in the seven-lord order gives step 3. Repeating it visits indices 0, 3, 6, 2, 5, 1, 4 before returning to 0.',['3.15','3.16']],
 ['binary','Repeated bisection','Geometric construction','Four halvings take 60° to 3.75°. Yet the whole circle contains 96 intervals = 3 × 2⁵, so halving and division by three both matter. This alone supplies no evidence of binary notation.',['2.9','2.11','1.12']],
 ['binary','One sixteenth of Earth','Derived','A quarter of a quarter equals four halvings. Applied to a full circle this gives 22.5°, the idealized Ujjayinī latitude.',['4.14','1.7']],
 ['metrology','The same count in time and arc','Direct parallel','60 × 60 × 6 breaths in a sidereal day = 360 × 60 arcminutes in a turn = 21,600. This gives the one-minute motion per breath in I.6.',['3.1','3.2','1.6']],
 ['metrology','From body to orbit','Derived','4 cubits = 96 fingers. Thus 8,000 human measures give 32,000 cubits in a yojana. The lunar path has 216,000 yojanas, or 6,912,000,000 such cubits.',['1.6','1.7','1.8']],
 ['temporal','Two distinct sixties','Interpretation','Sixty solar years measure travel equal to the stellar circumference. Sixty groups of sixty years place the author’s age. Their numerical ratio is 60 but their uses differ.',['3.10','3.12']],
 ['temporal','Two calendar surpluses','Derived',`${fmt(M-12*Y)} extra lunar months and ${fmt(T-DAYS)} excess tithis reconcile three cycles. Their counts depend on different subtractions.`,['3.5','3.6']],
 ['symmetry','The shadow of a lamp','Commentary connection','Replacing lamp height with solar diameter, rod height with Earth diameter and spacing with Sun distance reproduces the umbra-length formula exactly. Someśvara explicitly invokes the lamp rule.',['2.15','4.39']],
 ['symmetry','External and internal contact','Derived','Changing the sum of radii to their difference changes the half-chord of the full eclipse to that of complete immersion. A missing inner chord leaves a partial eclipse.',['2.17','4.41','4.42']],
 ['textual','Reversal of planetary order','Reading check','The five planets in the slow list begin with Mercury. The fast list starts with Saturn. Decoding both lists left to right without reversing the second misassigns the coefficients.',['1.9','1.10','1.11']],
 ['textual','A boat in two arguments','Interpretation','The moving boat explains the appearance of a backward-moving shore. Near the close a boat of understanding retrieves a jewel. The recurring image joins observation and inquiry.',['4.9','4.49']],
 ['anomalies','The second sine difference','Variant check','With bhaki the second entry would be 124, reducing the radius to 3,338 and breaking the descending increments. Bhakhi yields 224, preserves the order and gives J(30°) = R/2.',['1.12','2.12']],
 ['anomalies','Three numerical cautions','Independent calculation','The pyramid expression gives 1.5 times the usual volume. The sphere expression gives 3√π/4 ≈ 1.329 times the usual volume. Separately the printed lunar shadow result differs from direct division by 109.67 yojanas.',['2.6','2.7','4.40']]
]
function patterns(id){
 $('patterns').querySelector('h2').textContent=id==='patterns'?'Patterns':'Patterns · '+routeName(id)
 $('findings').innerHTML=findings.filter(f=>id==='patterns'||id===f[0]).map(([kind,title,level,txt,refs])=>`<div class="box"><b><a href="#${kind}">${routeName(kind)}</a> · ${level}</b><h3>${title}</h3><p>${txt}</p>${refs.map(link).join(' · ')}</div>`).join('')
}
page('models',table(['Count','Lagadha · five years','Āryabhaṭīya · five mean years'],[['Days',1830,fmt(5*DAYS/Y)],['Lunations',62,fmt(5*M/Y)],['Sidereal lunar turns',67,fmt(5*REV[1]/Y)],['Tithis',1860,fmt(5*T/Y)]])+
`<p>Only Lagadha closes these counts at five years. The third column scales a full yuga without rounding to whole months. <a href="#drift">Inspect the accumulated difference.</a></p>`+
box('Companion model dossiers',`The Lagadha research atlas hosts the other textual traditions. These links open its original comparisons online.<p>${[['lagadha','Vedāṅga Jyotiṣa'],['surya','Sūrya Siddhānta'],['aryabhata','Āryabhaṭīya'],['atharvana','Ātharvaṇa Jyotiṣa'],['dipaka','Muhūrtadīpaka'],['cintamani','Muhūrtacintāmaṇi'],['vidyamadhaviya','Vidyāmādhavīya'],['drik','Modern Dṛk'],['shared','Cross-text patterns']].map(([k,t])=>a(lag+'model-'+k,t)).join(' · ')}</p>`))
page('derived',box('From a count to a position',`Mean longitude = 360° × fractional part of N(¾ + d/D). Use the signed revolution count N and elapsed Kali days d. The three-quarter offset comes from ${link('1.5')}. Then apply the slow and fast equations of ${link('3.22')}–${link('3.25')}.`)+box('From longitude to a phase',`Take the Moon minus the Sun modulo 360°. Divide by 12°, discard the fraction and add one for the current tithi. At the epoch the two corrected longitudes differ by 2.918267°, placing the model in the first tithi.`)+box('From time to a sky division','A 27-part stellar circle with four quarters per part yields 108 equal intervals. The explorer uses a conventional equal-sector overlay and a fixed node profile. The names and the software index are presentation choices.'))
page('deficit',box('A half-tithi in mean time',`One yuga has ${fmt(T*2)} half-tithis. The ratio D/(60M) gives ${fx(DAYS/(60*M),7)} days, or ${fx(DAYS/M*.4,6)} hours per mean half-tithi. Corrected positions change the durations.`)+box('When the labels diverge',`The mean phase advances ${fx(T/DAYS,8)} tithis per civil day. An extra lunar month accumulates every ${fx(DAYS/(M-12*Y),3)} days on average. A gap of more than one tithi number between sunrises identifies a skipped label in an individual sequence. See ${link('3.6')}.`))
page('kalacakra',`<p class="clock"></p><p>Concentric tracks show the corrected Sun, Moon and lunar node, with the 27 equal sectors outside. The central angle is lunar elongation. Use the controls to follow a sequence.</p><div id="innerWheel"></div><div class="tools"><button data-step="-1">← One day</button><button data-step="1">One day →</button><button data-step="${DAYS/M}">One mean month →</button></div><div id="steps"></div>`)
page('war',`<p class="clock"></p><p>Explore eighteen consecutive days from the selected instant at one-day intervals. These are model samples at equal times, without an assumed battle date or identification of the start of Kali with a battle. Compare ${link('1.5')} and ${link('3.10')}.</p><div id="warTable"></div>${a(lag+'exile','Companion Lagadha case study')}`)
page('events',`<p>Load a time into the historical model. The samples test conversion and propagation. They provide no independent observation of the computed longitudes.</p><div class="tools"><button data-date="1969-07-20T20:17:40">Apollo 11 landing</button><button data-date="2000-01-01T12:00">J2000 date · noon UT</button><button data-date="0499-03-21T00:00">499 CE · March 21</button></div><p class="clock"></p><div id="roundtrip"></div>${a(lag+'apollo-bidirectional','Lagadha forward and backward comparison')}`)
page('season',`<p class="clock"></p><p>At one-quarter mean-year steps compare the corrected Sun with uniform 90° steps from the initial corrected position. These are internal angular residuals. They do not measure drift against observed equinoxes.</p><div id="seasons"></div>`)
page('limits',box('Fixed historical profile',`The five planetary nodes stay at the first positions of ${link('1.9')}. The Moon’s node regresses. The 24° obliquity is fixed. No modern precession, star matching or fitting enters these calculations. The Python engine also has an optional moving-node reading.`)+box('What the horizon means','The local day uses a mean solar clock, without terrain, refraction or time zones. Eclipse contacts use changing disk geometry and a numerical search. These historical results are unsuitable for planning observations.'))
page('epoch',box('Friday, 18 February 3102 BCE · Julian calendar',`Three quarters of ${fmt(DAYS)} civil days give ${fmt(DAYS*.75)} days. The remainder on division by seven is two. The first Wednesday thus advances to Friday. The relative count supplies a weekday, while the date comes from a separate comparison.`)+
`<p>The repository audit tests eight transmitted solar eclipse day counts against 451 catalogue events in 1301–1500 CE. Twelve candidate origins match all counts. Three are Fridays. A 75° E daylight screen yields these counts.</p>`+
table(['Julian origin','JDN','06–18','04–20'],[['26 Oct 3106 BCE',587255,'1/8','3/8'],['18 Feb 3102 BCE',588466,'8/8','8/8'],['8 Dec 3034 BCE',613596,'3/8','5/8']])+
`<p>This conditional match depends on zero-based counts, the period searched and a daylight proxy. Five lunar controls are one UT date early. No constants were tuned. A unique physical conjunction and sunrise instant remain unproven.</p>${a(repo+'docs/EPOCH.md','Derivation, records and limitations')} · <a href="#files">Browse results</a>`)
page('open',box('One-day lunar residual','Five catalogue maxima fit the night ending at the named sunrise. The author’s day label remains uncertain. <a href="#commentary-issues">Compare the day labels →</a>')+box('A composite commentary','The range map follows a digital edition. IV.6 is identified by its subject and closing numeral. The printed IV.40 gives 3,438 against the digital 3,439. The original numerals behind 689 and 800 | 19 remain unverified. <a href="#commentary-issues">Compare the witnesses →</a>')+box('Observation and frame','Comparisons with an external ephemeris require a specified longitude origin and time scale. The internal seasonal comparison makes neither assumption.'))
$('refs').innerHTML=box('Texts and apparatus',`${a('https://www.jstage.jst.go.jp/article/ibk1952/26/2/26_2_1046/_pdf/-char/en','M. Yano · Someśvara on Golapāda IV.45')}<br><a href="#sources">Digital Sanskrit editions and contributors</a> · <a href="#readings">Verse-level variants</a> · ${a(repo+'docs/GOLA.md','Latitude and eclipse methods')}`)+box('Independent chronology',`${a('https://www2.nao.ac.jp/~mitsurusoma/WS2014/subbarayappa.pdf#page=4','Indian Records of Eclipses · p. 4')}<br>${a('https://ignca.gov.in/Asi_data/67531.pdf#page=10','Aihole inscription · p. 10')}<br>${a('https://eclipse.gsfc.nasa.gov/SEcat5/SE1301-1400.html','NASA solar catalogue')} · ${a('https://eclipse.gsfc.nasa.gov/LEcat5/LE1301-1400.html','NASA lunar catalogue')}<br>${a(repo+'evidence/catalogue.csv','Extracted catalogue')} · ${a(repo+'epoch_audit.py','Independent test')}`)+box('Other research tools',`${a(repo+'README.md','Python and C engine guide')} · ${a(lag+'source-library','Lagadha reference library')} · ${a(lag+'pdf-audit','Lagadha PDF rule audit')} · ${a(lag+'javadi-visuva','Jāvādi and Viṣuva')}`)
function wheel(hero=false){
 const xy=(angle,r)=>[200+Math.sin(angle*Math.PI/180)*r,200-Math.cos(angle*Math.PI/180)*r]
 const line=(a,b,color,width=1)=>`<path d="M${a}L${b}" stroke="${color}" stroke-width="${width}"/>`
 const circle=(p,r,color,fill='none')=>`<circle cx="${p[0]}" cy="${p[1]}" r="${r}" stroke="${color}" fill="${fill}"/>`
 const txt=(p,str,size,color)=>`<text x="${p[0]}" y="${p[1]+size*.33}" text-anchor="middle" font-family="Georgia,serif" font-size="${size}" fill="${color}">${str}</text>`
 const gold=hero?'#efca86':'#985610',green=hero?'#9ec9b1':'#226552',soft=hero?'#477b69':'#c8dace'
 let s=`<svg viewBox="0 0 400 400" role="img" aria-label="${hero?'Circle with twenty-four steps per quadrant and a half chord at 30 degrees':'Longitude wheel. Sun gold, Moon green, lunar node purple.'}">`
 for(const r of hero?[185,168,151,105,57]:[185,162,139,107,75])s+=circle([200,200],r,soft)
 for(let k=0;k<96;k++)s+=line(xy(k*3.75,k%8?177:168),xy(k*3.75,185),k%8?green:gold,k%8?1:2)
 if(hero){
 for(let k=0;k<12;k++)s+=line([200,200],xy(k*30,168),soft)
 for(let k=0;k<8;k++)s+=line(xy(k*3.75,151),xy(180-k*3.75,151),soft)
 const p=xy(30,151)
 s+=line([200,200],p,gold,2)+line(p,[200,p[1]],gold,2)+circle(p,5,gold,gold)+circle([200,200],8,gold,gold)
 s+=txt([239,55],'1,719',15,gold)+txt([203,258],'30°',20,gold)+txt([200,312],'R = 3,438',16,gold)
 }else{
 for(let k=0;k<27;k++){s+=line(xy(k*360/27,139),xy(k*360/27,162),green);s+=txt(xy((k+.5)*360/27,151),k+1,11,green)}
 for(const [i,r,color] of [[0,139,gold],[1,107,green],[7,75,'#87518b']]){
 const p=xy(snapshot[i].lon,r);s+=line([200,200],p,color)+circle(p,7,color,color)}
 s+=circle([200,200],52,'#e6efe6','#f3f7ee')+txt([200,196],fx(phaseNow(),2)+'°',21,green)+txt([200,217],'ELONGATION',10,green)
 }
 return s+'</svg>'
}
const phaseNow=()=>mod(snapshot[1].lon-snapshot[0].lon)
$('hero').innerHTML=wheel(true)
function parseDate(s,greg=true){
 const m=/^([+-]?\d{1,6})-(\d\d)-(\d\d)(?:T(\d\d):(\d\d)(?::(\d\d(?:\.\d+)?))?Z?)?$/.exec(s.trim().replace('−','-'))
 if(!m)return NaN
 const [y,month,d,h,min,sec]=m.slice(1).map(v=>Number(v||0))
 const leap=y%4===0&&(!greg||y%100!==0||y%400===0)
 if(month<1||month>12||d<1||d>[31,28+leap,31,30,31,30,31,31,30,31,30,31][month-1]||h>23||min>59||sec>=60)return NaN
 const a=Math.floor((14-month)/12),u=y+4800-a,v=month+12*a-3
 return d+Math.floor((153*v+2)/5)+365*u+Math.floor(u/4)+(greg?Math.floor(u/400)-Math.floor(u/100)-32045:-32083)-.5+(h*3600+min*60+sec)/86400-EPOCH_UT
}
function setDay(d){
 if(!Number.isFinite(d)||Math.abs(d)>2e9){log('day.invalid',{day:String(d)},'error');$('issue').textContent='Use a valid date or a day between −2 and +2 billion.';return}
 $('issue').textContent='';activeDay=d;$('day').value=d;$('slider').value=mod(Math.floor(d),365)
 snapshot=chart(d);log('positions',{day:d,jdUT:d+EPOCH_UT,profile:'ABH_ROOT',nodes:'fixed',phase:phaseNow(),bodies:snapshot})
 const phase=phaseNow(),t=1+Math.floor(phase/12)
 $('sky').innerHTML=$('innerWheel').innerHTML=wheel()
 $('state').innerHTML=`<b>Julian day · UT</b><h3>${fx(d+EPOCH_UT,6)}</h3><p>${t<=15?'Śukla':'Kṛṣṇa'} · Tithi ${(t-1)%15+1} of 15<br>${snapshot[1].star} · Pāda ${snapshot[1].pada}</p><p style="color:#985610">● Sun ${fx(snapshot[0].lon)}°</p><p>● Moon ${fx(snapshot[1].lon)}°</p><p style="color:#87518b">● Ascending node ${fx(snapshot[7].lon)}°</p><small>Clockwise from Aries · 27 sectors</small>`
 $('positions').innerHTML=table(['Body','Mean °','Corrected °','Latitude °','° / day','Sign','Star · pāda'],snapshot.map(p=>[p.name,fx(p.mean),fx(p.lon),fx(p.lat),fx(p.speed),p.sign,p.star+' · '+p.pada]))
 all('.clock').forEach(el=>el.innerHTML=`Kali day ${fx(d,6)} · JD ${fx(d+EPOCH_UT,6)} UT · <a href="#wheel">Change instant</a>`)
 $('trace').textContent=JSON.stringify(snapshot,null,2)
 $('eclipses').textContent=$('match').textContent=''
 const rows=Array.from({length:18},(_,i)=>{const x=planet(0,d+i),y=planet(1,d+i),e=mod(y.lon-x.lon);return [i+1,fx(d+i,3),fx(x.lon),fx(y.lon),1+Math.floor(e/12),STARS[Math.floor(y.lon*27/360)]]})
 const cols=['Day','Ahargaṇa','Sun °','Moon °','Tithi','Lunar sector']
 $('warTable').innerHTML=table(cols,rows);$('steps').innerHTML=table(cols,rows.slice(0,5))
 $('seasons').innerHTML=table(['Elapsed days','Uniform °','Corrected °','Difference °'],Array.from({length:5},(_,i)=>{const dt=i*DAYS/Y/4,u=mod(snapshot[0].lon+i*90),x=planet(0,d+dt).lon;return [fx(dt),fx(u),fx(x),fx(delta(x-u))]}))
 $('roundtrip').innerHTML=table(['Path','Sun °','Moon °'],[[-1,'Previous day'],[0,'Selected instant'],[1,'Following day']].map(([j,s])=>[s,fx(planet(0,d+j).lon,6),fx(planet(1,d+j).lon,6)]))
 showDaylight();showData()
}
$('day').onchange=()=>setDay(val('day'))
$('slider').oninput=()=>setDay(activeDay-mod(Math.floor(activeDay),365)+val('slider'))
$('zero').onclick=()=>setDay(0);$('today').onclick=()=>setDay(Date.now()/86400000+2440587.5-EPOCH_UT)
$('prevDay').onclick=()=>setDay(activeDay-1);$('nextDay').onclick=()=>setDay(activeDay+1)
$('apply').onclick=()=>setDay(parseDate($('date').value,$('calendar').value==='Gregorian'))
all('[data-step]').forEach(b=>b.onclick=()=>setDay(activeDay+Number(b.dataset.step)))
all('[data-date]').forEach(b=>b.onclick=()=>{$('date').value=b.dataset.date;$('calendar').value='Gregorian';setDay(parseDate(b.dataset.date))})
function showDaylight(){
 $('eclipses').textContent=''
 const lat=val('latitude'),east=val('east')
 if(!(Math.abs(lat)<=90&&Math.abs(east)<=180)){log('horizon.invalid',{lat,east},'error');$('sunlight').textContent='Use latitude within ±90° and longitude within ±180°.';return false}
 const {hits,duration}=daylight(activeDay,lat,east)
 log('horizon',{day:activeDay,lat,east,localMeanHours:hits,daylightHours:duration})
 $('sunlight').innerHTML=box('Local mean solar time',hits.map(h=>`${h.type} ${new Date(Math.round(h.hour*3600)*1000).toISOString().slice(11,19)}`).join(' · ')+(hits.length?'':duration?'Polar day':'Polar night')+`<p>Daylight ${fx(duration)} h · ${fx(duration*2.5)} nāḍīs</p><small>Geometric centre without refraction, terrain or civil time zones. See ${link('4.26')}.</small>`)
 return true
}
$('site').onclick=showDaylight;$('latitude').onchange=$('east').onchange=showDaylight
$('span').onchange=()=>$('eclipses').textContent=''
$('scan').onclick=()=>{
 if(!showDaylight())return
 const es=eclipses(activeDay,Number($('span').value),val('latitude'),val('east'))
 $('eclipses').innerHTML=es.length?table(['Eclipse','Magnitude','First · optional inner · maximum · optional inner · last (JD)'],es.map(e=>[e.body+' · '+e.kind,fx(e.magnitude),e.contacts.map(c=>fx(c.jd,6)+(c.above?'':'*')).join(' · ')])):'No eclipses found for these conditions.'
 log('eclipses',{day:activeDay,days:Number($('span').value),lat:val('latitude'),east:val('east'),events:es})
}
$('compare').onclick=()=>{
 const tol=val('tol'),n=Number($('precision').value),out=[]
 if(!(tol>=0&&tol<=180)){log('observations.invalid',{tol},'error');return $('match').textContent='Tolerance must be 0–180°.'}
 for(const [i,key] of ['Sun','Moon'].entries()){
 const x=val('obs'+key);if(!Number.isFinite(x))continue
 const diff=delta(snapshot[i].lon-x)
 out.push(`${key} ${fx(diff,n)}° · ${Math.abs(diff)<=tol?'within':'outside'} tolerance`)
 }
 const t=val('obsT')
 if(Number.isFinite(t))out.push(Number.isInteger(t)&&t>=1&&t<=30?'Tithi '+(1+Math.floor(phaseNow()/12)===t?'matches':'differs'):'Use a tithi from 1 to 30.')
 $('match').textContent=out.join(' / ')||'Enter at least one constraint.'
 log('observations',{day:activeDay,tol,sun:val('obsSun'),moon:val('obsMoon'),tithi:t,results:out},out.length?'info':'warning')
}
$('sines').innerHTML=table(['Step','Arc °','Increment','Jyā','Jyā − R sin θ'],JYA.map((y,i)=>[i,i*STEP,i?y-JYA[i-1]:'—',y,fx(y-R*Math.sin(i*Math.PI/48))]))
function inspect(){const x=val('angle');$('jResult').textContent=Number.isFinite(x)?`J(${x}°) = ${fx(J(x),6)} · J/R = ${fx(sin(x),9)}`:'Enter an angle.'}
$('angle').oninput=inspect;inspect()
function drift(){
 const n=val('years'),r=val('reference')
 if(!(n>=1&&n<=100000&&Number.isInteger(n)&&r>0&&r<1e6))return $('graph').textContent='Use 1–100,000 whole years and a positive reference below 1,000,000 days.'
 const y=(DAYS/Y-r)*n,end=y===0?85:y>0?15:155
 $('graph').innerHTML=box('Accumulated difference',`${fmt(n)} × (${fx(DAYS/Y,8)} − ${r}) = ${fmt(y)} days`)+`<svg role="img" aria-label="Linear drift in days over the selected years" viewBox="0 0 410 190"><path d="M20 85H390" stroke="#819382"/><path d="M20 85L385 ${end}" stroke="#25644c" stroke-width="3"/><text x="20" y="106">0</text><text x="385" text-anchor="end" y="${end===15?40:end-10}">${fx(y,3)} d</text><text x="385" text-anchor="end" y="183">${n} years</text></svg>`
}
$('years').oninput=$('reference').oninput=drift;drift()
const datasets={...audit,constants:canon,verse_index:catalog,patterns:findings,current:null}
$('dataset').innerHTML=Object.keys(datasets).map(k=>`<option>${k}</option>`).join('')
function showData(){datasets.current={day:activeDay,snapshot};$('json').textContent=JSON.stringify(datasets[$('dataset').value],null,2)}
function save(name,value){
 const b=document.createElement('a');b.href=URL.createObjectURL(new Blob([JSON.stringify(value,null,2)],{type:'application/json'}))
 b.download='aryabhatiya-'+name+'.json';b.click();setTimeout(()=>URL.revokeObjectURL(b.href),1000)
}
$('dataset').onchange=showData;$('download').onclick=()=>save($('dataset').value,datasets[$('dataset').value])
$('export').onclick=()=>save('trace',{profile:'ABH_ROOT',nodes:'fixed',canon,historyLog,activeDay,snapshot});$('clear').onclick=()=>{historyLog=[];$('log').textContent='Log cleared.'}
function check(){
 const errors=chart(0).map(p=>Math.max(Math.abs(delta(p.lon-audit.kali_zero.bodies[p.name].longitude_deg)),Math.abs(p.lat-audit.kali_zero.bodies[p.name].latitude_deg)))
 const results=[['Commentary line coverage',Object.values(bh).reduce((s,x)=>s+x[1].split('\n').length,0),7296],
 ['Root verses',articles.length,121],['Verses with worked examples',catalog.filter(x=>x.example).length,'inventory'],['J(30°)',J(30),R/2],['Quarter weekday offset',DAYS*.75%7,2],['Lunar node at origin',track(8,0),180],['Apsis at origin',track(7,0),90],['Epoch coordinates · maximum error vs Python',Math.max(...errors).toExponential(2)+'°','< 10⁻⁸°']]
 log('computational.audit',{results,maxAngleError:Math.max(...errors)})
 $('check').innerHTML='<h2>Computational audit</h2>'+table(['Check','Computed','Reference'],results)+`<p>Coordinates use all nine rows of the archived day-zero snapshot. The numerical cross-check tests implementation agreement. The <a href="#epoch">historical epoch audit</a> uses separate evidence.</p>`
}
page('check','')
/* COMMENTARY */
function mobile(open){
 document.body.classList.toggle('open',open)
 $('menu').setAttribute('aria-expanded',String(open))
}
$('menu').onclick=()=>mobile(!document.body.classList.contains('open'))
$('compact').onclick=()=>{const v=document.body.classList.toggle('compact');try{localStorage.setItem('ab-compact',v?'1':'0')}catch{}}
try{if(localStorage.getItem('ab-compact')==='1')document.body.classList.add('compact')}catch{}
function filter(){
 const q=norm($('filter').value)
 for(const g of all('nav details')){
 const match=norm(g.querySelector('summary').textContent).includes(q)
 for(const n of g.querySelectorAll('a'))n.hidden=!match&&!norm(n.textContent).includes(q)
 g.hidden=!g.querySelector('a:not([hidden])')
 if(q)g.open=!g.hidden
 }
 $('empty').hidden=menu.some(n=>!n.hidden)
}
$('filter').oninput=filter
function route(){
 const hash=location.hash.slice(1),target=/^v\d\.\d+$/.test(hash)?$(hash):null
 const passage=/^c[1-4]\.\d+$/.test(hash)?catalog.find(r=>r.id===hash.slice(1)):null
 const id=passage?'commentary-index':target?'ch'+hash[1]:menu.some(n=>n.hash==='#'+hash)?hash:'overview'
 current=id;mobile(false)
 if($('filter').value){$('filter').value='';filter()}
 const index=menu.findIndex(n=>n.hash==='#'+id)
 menu.forEach((n,i)=>n.classList.toggle('active',i===index))
 const node=menu[index];node.parentElement.open=true
 $('crumb').textContent=node.parentElement.querySelector('summary').textContent+' / '+(target?hash.slice(1):routeName(id))
 document.title='Āryabhaṭīya · '+(target?hash.slice(1):routeName(id))
 const textPage=id==='corpus'||/^ch\d$/.test(id),rules=id.startsWith('rules'),pat=findings.some(f=>f[0]===id)||id==='patterns'
 all('#pages>section').forEach(el=>el.hidden=el.id!==(commentPages.has(id)?'commentaries':rules?'rules':pat?'patterns':id))
 $('reading').hidden=!textPage
 if(textPage){
 $("search").value="";$("field").value="verse";$("author").value=""
 $('expand').textContent='Open commentaries';all('.comm[open]').forEach(el=>el.open=false);search()
 }
 if(rules){$('ruleSearch').value='';$('only').checked=false;inventory()}
 if(pat)patterns(id)
 if(id==='check')check()
 if(id==='diagnostics')renderLog()
 if(commentPages.has(id))showCommentPage(id,passage)
 $('pager').innerHTML=(index?`<a href="${menu[index-1].hash}">← ${menu[index-1].textContent}</a>`:'<span></span>')+(index<menu.length-1?`<a href="${menu[index+1].hash}">${menu[index+1].textContent} →</a>`:'')
 if(target)target.scrollIntoView();else window.scrollTo(0,0)
 if(innerWidth>900&&node.getBoundingClientRect().bottom>innerHeight)node.scrollIntoView({block:'nearest'})
}
document.addEventListener('click',e=>{
 const n=e.target.closest('a[href^="#"]')
 if(n&&n.hash===location.hash){e.preventDefault();route()}
})
window.addEventListener('hashchange',route)
page('parallel',`<p>These companion worksheets reproduce calculations from the ${a(lag+'overview','Lagadha atlas')}. Their five-year clock and later texts are separate from the Āryabhaṭīya engine.</p>`+
box('Intercalation and month equivalents',`<div class="tools"><label>Whole years <input type="number" min="0" max="1000" id="countYears" value="13"></label><select id="monthMode" aria-label="Month system"><option value="60">Solar · 60</option><option value="61" selected>Sāvana · 61</option><option value="62">Synodic · 62</option><option value="67">Sidereal · 67</option></select></div><div id="surplus"></div><button id="csv">Export 0–1000 years · CSV</button>`)+
box('Jāvādi &amp; Viṣuva',`<div class="grid"><div id="javadi"></div><div><label>Mnemonic index <input type="range" id="mnemonic" min="1" max="27" value="1"></label><p id="star"></p><p>Advance five positions at a time in 27 sectors. This visits all 27 once before returning to Aśvinī.</p><p>With 366 days per ideal year, the ten equinoxes lie at quarter and three-quarter years from the winter solstice.</p></div></div><details><summary>Full sequence and equinox offsets</summary><div id="order"></div></details>`)+
box('Muhūrtadīpaka comparison',`<label>Sunrise interval in hours<input type="range" id="length" min="22" max="26" step=".1" value="24"></label><label>Daylight in hours<input type="range" id="light" min="8" max="16" step=".1" value="12"></label><p id="offset"></p><button id="benchmark">Test 25 h / 11 h</button><p>Scaled comparison from the companion model. Offset in minutes = 30 × daylight − 15.75 × span.</p>`))
function corrections(n){
 const r=12*n%30
 return [n,6*n,12*n,Math.floor(12*n/30),r,2*r,(2*r).toString(2).padStart(6,'0'),r*61/62]
}
const corrRows=Array.from({length:1001},(_,i)=>corrections(i))
function monthCheck(){
 const n=val('countYears'),count=Number($('monthMode').value)
 if(!Number.isInteger(n)||n<0||n>1000)return $('surplus').textContent='Use a whole year count between 0 and 1,000.'
 const [,om,extra,m,r,h,b,d]=corrections(n),days=1830/count
 $('surplus').innerHTML=`${om} excess labels over civil days · ${extra} surplus tithis over solar months = ${m} months + ${r} tithis. Remainder ${h} half-tithis (${b} in six bits), or ${fmt(d)} civil days. The Āryabhaṭīya mean surplus for the same number of solar years is ${fmt(n*(M/Y-12)*30)} tithis.`+table(['Convention','Months','Days'],[['Keep 2Y/5 months',fmt(2*n/5),fmt(2*n*days/5)],['Keep 366Y/31 days',fmt(366*n/31/days),fmt(366*n/31)]])
}
$('countYears').oninput=$('monthMode').onchange=monthCheck;monthCheck()
$('csv').onclick=()=>{
 const url=URL.createObjectURL(new Blob(['years,omissions,surplus,months,tithi_remainder,half_tithis,bits,remainder_days\n'+corrRows.map(r=>r.join(',')).join('\n')],{type:'text/csv'}))
 const el=document.createElement('a');el.href=url;el.download='lagadha-comparison.csv';el.click();setTimeout(()=>URL.revokeObjectURL(url),1000)
}
function mnemonic(){
 const k=val('mnemonic'),j=5*(k-1)%27,pos=i=>[150+120*Math.sin(i*2*Math.PI/27),150-120*Math.cos(i*2*Math.PI/27)]
 $('star').textContent=`${k} of 27 · ${STARS[j]} · ordinary position ${j+1}`
 $('javadi').innerHTML=`<svg viewBox="0 0 300 300" role="img" aria-label="Five-step path through 27 sectors">${STARS.map((_,i)=>`<path d="M${pos(i)}L${pos(i+5)}" stroke="${i===j?'#985610':'#c4d8cd'}"/><circle cx="${pos(i)[0]}" cy="${pos(i)[1]}" r="${i===j?8:4}" fill="${i===j?'#985610':'#24614c'}"/>`).join('')}<text x="150" y="155" text-anchor="middle">${STARS[j]}</text></svg>`
}
$('mnemonic').oninput=mnemonic;mnemonic()
$('order').innerHTML=table(['Index','Name','Position'],STARS.map((_,i)=>[i+1,STARS[i*5%27],i*5%27+1]))+table(['Year','First equinox · day offset','Second equinox'],Array.from({length:5},(_,i)=>[i+1,366*(i+.25),366*(i+.75)]))
function dipaka(){
 const s=val('length'),h=val('light'),m=30*h-15.75*s
 $('offset').textContent=`${s} h interval · ${h} h daylight · ${fx(100*h/s,2)}% daylight · ${Math.abs(m)<1e-8?'at sunrise':fx(Math.abs(m),2)+' minutes '+(m<0?'before':'after')+' sunrise'}`
}
$('length').oninput=$('light').oninput=dipaka;$('benchmark').onclick=()=>{$('length').value=25;$('light').value=11;dipaka()};dipaka()
$('observations').insertAdjacentHTML('beforeend',box('Sunrise and moonrise worksheet',`<p>This separate ${a(lag+'observations','Lagadha comparison')} checks whether the Moon rises shortly after sunrise on tithi 29. Enter ISO timestamps with UTC offsets. A missing tolerance leaves the threshold open.</p><div class="tools"><label>Sunrise <input id="riseS" placeholder="2025-01-29T07:11:00+05:30"></label><label>Moonrise <input id="riseM" placeholder="2025-01-29T07:14:00+05:30"></label><label>Tithi <input type="number" id="riseT" min="1" max="30"></label><label>Tolerance (min) <input type="number" id="riseTol" step="any"></label><label>Uncertainty (min) <input type="number" id="riseErr" value="1" min="0" step="any"></label><button id="assess">Assess</button></div><p id="delay" role="status"></p>`))
function timeInput(id){
 const s=$(id).value.trim()
 if(!s)return null
 const m=s.match(/^(\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?)(Z|[+-]\d\d:\d\d)$/)
 return m&&Number.isFinite(parseDate(m[1]))?Date.parse(s)/60000:NaN
}
$('assess').onclick=()=>{
 const s=timeInput('riseS'),m=timeInput('riseM'),t=val('riseT'),err=val('riseErr'),w=val('riseTol')
 if(Number.isNaN(s)||Number.isNaN(m)||!(err>=0)||($('riseT').value&&!(Number.isInteger(t)&&t>=1&&t<=30))||($('riseTol').value&&!(w>0))){log('rise.invalid',{tithi:t,uncertainty:err,tolerance:w},'error');return $('delay').textContent='Check the dates, clock offsets, tithi and uncertainty.'}
 const d=m-s,low=d-err,high=d+err,ok=s!==null&&m!==null
 const label=t&&t!==29?'Different tithi':!ok?'Missing observation':high<0?'Moon rises earlier':!t||low<=0?'Insufficient evidence':!w?'Later moonrise, tolerance unspecified':high<=w?'Candidate within tolerance':low>w?'Outside tolerance':'Uncertain at this tolerance'
 $('delay').textContent=(ok?`Delay ${fx(d,2)} minutes, interval ${fx(low,2)} to ${fx(high,2)}. `:'')+label+'. This cannot confirm a historical date.'
 log('rise.comparison',{delayMinutes:ok?d:null,uncertainty:err,tolerance:w,tithi:t,outcome:label})
}
setDay(0);route();loadText().then(()=>{if(current==='check')check();if(commentPages.has(current))refreshCommentary()})
