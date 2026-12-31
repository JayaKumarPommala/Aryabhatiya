// Register only reviewed findings. The original text is read from the same ranges as the verses.
const commentPages=new Set(['commentary-karnaapex','commentary-ujjain','commentary-swisseclipsetrace','commentary-swissfull','commentary-kaliforecast','commentary-suryadeva','commentaries','commentary-index','bhaskara','somesvara','commentary-issues','commentary-sky','commentary-history','commentary-recent','commentary-drift','commentary-pata','commentary-combined','commentary-intersection','commentary-solarpattern','commentary-somesvara','commentary-refinement','commentary-kalistate','commentary-contactclock','commentary-tithiclock','commentary-latadeva','commentary-reversesamskara','commentary-eclipseresidual','commentary-lunarprojection','commentary-obliquity','commentary-jointsphuta','commentary-firstsphuta','commentary-pipeline','commentary-solarmanda','commentary-meanclock','commentary-evection','commentary-grahananirnaya','commentary-nilakantha','commentary-samskara','commentary-mahabhaskariya','commentary-pratyabda','commentary-epoch499','commentary-seasonclock','commentary-phases','commentary-epoch','commentary-checks'])
const writers=['Bhāskara I','Someśvara']
const writer=r=>writers[Number(r.commentaryStart>=6407)]
const studySource='https://gretil.sub.uni-goettingen.de/gretil/corpustei/transformations/html/sa_AryabhaTa-AryabhaTIya-comm.htm'
const verseById=new Map(catalog.map(r=>[r.id,r]))
const passageLink=(id,label=id)=>`<a class="cite" href="#c${id}">${label}</a>`
const refsFor=ids=>ids.map(id=>passageLink(id)).join(' ')
const epoch=audit.epoch
const register=[]
function finding(kind,title,summary,verseIds,topics='',related=''){
 const refs=verseIds.split(' ')
 if(refs.some(v=>!verseById.has(v)))throw Error('Unknown commentary verse in '+title)
 register.push({kind,title,summary,refs,topics:topics.split(' ').filter(Boolean),related})
}
finding('Discrepancy','No common Kali day from the seven positions','For 28 December 2026 at 12:00 UTC, no instant in the 394,479,375-day quarter reproduces all six angles from the Sun within 1°. A Gregorian date for day zero cannot be derived from this snapshot under the frozen model.','1.3 1.4 1.5 1.10 1.11 1.12 3.17 3.22 3.23 3.24','sky epoch','commentary-sky')
finding('Calculation','The weekday narrows the search','Monday requires three elapsed days modulo seven from Friday. With the model clock fixed, the smallest maximum angular error among 56,354,196 days is 3.089°. Relaxing the limit to 10° admits 19 choices.','1.4 1.5 3.5','sky','commentary-sky')
finding('Discrepancy','Check of the eclipse-derived count','The eclipse count of 1,872,937 was withheld until the search finished. At that count Saturn differs from the input by −10.34° relative to the Sun. The result leaves the calendar evidence conditional.','1.3 1.5 3.22 3.23','sky epoch','commentary-epoch')
finding('Calculation','Why recovering a generated position is circular','The search recovered synthetic day 12,345,678 even after rotating all seven longitudes by 37°. This tests the inverse calculation. Using the atlas’s own dated positions would put its stored epoch into the input.','1.3 1.4 1.5 3.17','sky checks','commentary-sky')
const recent=audit.recent
const eventRows=recent.rows.filter(r=>r.status!=='neither')
const utcLabel=s=>s.replace('T',' ')
const minuteLabel=x=>(x<0?'−':'+')+fx(Math.abs(x),1)+' min'
const bodyLabel=r=>r.body==='SE'?'Solar':'Lunar'
const dayLabel=r=>(r.nasa?.maximum_ut||r.closest_ut).slice(0,10)
const outcome=r=>({miss:'Missed',paired:'Different type',extra:'Extra',neither:'No eclipse'})[r.status]
function recentFinding(r){
 const body=bodyLabel(r)
 const model=r.kind||'no overlap'
 const title=dayLabel(r)+' · '+body+' · '+(r.nasa?.id||'extra prediction')
 const ref=r.nasa?'NASA lists a '+r.nasa.kind+' eclipse. ':'NASA lists no eclipse for this new Moon. '
 const result=r.status==='miss'?
  'The model misses contact by '+fx(r.clearance,2)+'′ '+(r.body==='SE'?'even allowing for parallax.':'at the edge of the umbra.'):
  'The model gives '+model+' at '+utcLabel(r.local_or_umbral_peak)+' UT'+(r.site?' at a sunlit test location.':'.')
 const local=r.reference_site?' At the rounded NASA coordinates '+(r.reference_site.kind?'the modeled contacts and maximum fall below the horizon.':'the model has no contact.'):''
 const inner=r.kind==='partial'&&r.body==='LE'?' Totality falls short by '+fx(r.inner_gap,3)+'′.':''
 finding('Discrepancy',title,ref+result+local+inner,r.body==='SE'?'1.7 4.3 4.33 4.34 4.37 4.38 4.41 4.47':'1.7 4.3 4.37 4.39 4.40 4.41 4.42','recent','commentary-recent')
 register[register.length-1].eclipse=r
}
finding('Calculation','From Kali zero through 28 December 2026','The unbroken phase count gives 63,423 new moons and 63,424 full moons. At the mean origin, the corrected Sun and Moon already differ. The first positive alignment is a full moon. NASA enters only after prediction.','1.3 1.4 1.5 3.5 3.22 3.23 3.24','recent','commentary-recent')
finding('Discrepancy','All 49 lunar phases arrive early in 2025–2026','The true conjunctions and oppositions precede NASA’s phase times by 79 to 379 minutes. Four of eight eclipses have a counterpart. Two more solar predictions have no NASA eclipse. The Earth-centre search alone misses these two.','1.3 1.4 4.3 4.33 4.34 4.37 4.38','recent','commentary-recent')
eventRows.forEach(recentFinding)

function recentPanel(){
 const {sources:s,scan:run,counts:n}=recent
 return `<p>From mean dawn on 18 February 3102 BCE (Julian) through 28 December 2026 UT. The frozen engine starts at Kali zero and advances without resetting the Sun, Moon or node. NASA supplies the comparison after the scan.</p>
 <div class="stats">${[[8,'NASA eclipses'],[n.paired,'Same lunar cycle'],[n.miss,'Missed'],[n.extra,'Extra solar']].map(([v,t])=>`<div class="box"><strong>${v}</strong>${t}</div>`).join('')}</div>
 <div class="box"><h3>Which eclipses did the model reproduce?</h3>
 <p>Four predictions fall in the correct lunar cycle. All four differ in type when the model includes solar parallax. No visible solar contact was recovered at NASA’s four rounded locations of greatest eclipse.</p>
 <div class="tools"><label>Year <select id="recentYear"><option value="">Both</option><option>2025</option><option>2026</option></select></label>
 <label>Show <select id="recentFilter"><option value="events">Eclipses and extras</option><option value="paired">Same lunar cycle</option><option value="miss">Missed</option><option value="extra">Extra predictions</option><option value="all">All new and full moons</option></select></label></div>
 <div id="recentRows"></div>
 <p>Choose a date for the calculation. The table uses NASA’s date when available and the model’s date for extras. Lunar types refer to the umbra. Solar types use a test observer on Earth. The geocentric result is shown separately below.</p></div>
 <div id="recentTrace" class="box" aria-live="polite"></div>
 <details class="box"><summary>How the scan and comparisons work</summary>
 <p>Every half-cycle starts from k × 1,577,917,500 / (2 × 53,433,336) elapsed days. The engine solves for the corrected 0° or 180° angle. It reached ${fmt(run.total.new)} new and ${fmt(run.total.full)} full moons. The final two years include 49 phases through the cutoff. All 49 occur earlier than the NASA phase times.</p>
 <p>Solar parallax can bring two discs into contact at one location while they are separated at Earth’s centre. We screen the whole projected Earth, then require actual model contact above the horizon at a calculated test site. This gives a location for verification, not a reconstructed path. For the Moon, the comparison covers umbral events only.</p>
 <p>Greatest eclipse uses the catalogue’s dynamical time minus its listed ΔT. Phase times already use UT. A pair refers to one new or full moon even if the date crosses midnight.</p>
 ${a(s.SE,'NASA solar')} · ${a(s.LE,'NASA lunar')} · ${a(s.PH,'NASA phases')} · ${a(repo+'docs/RECENT.md','Method and checks')} · ${a(repo+'validation/recent.json','All records')}</details>`
}
function initRecent(){
 function trace(r){
  const site=r.site, loc=r.reference_site, solar=r.body==='SE'
  const angle=delta(planet(1,r.ahargana).lon-planet(0,r.ahargana).lon-(solar?0:180))
  const signed=v=>(v<0?'−':'+')+fx(Math.abs(v),3)+'′'
  const eventTime=r.nasa?utcLabel(r.nasa.maximum_ut):'No event'
  const peak=solar?r.closest_ut:r.local_or_umbral_peak
  const parts=[
   ['Kali day at phase',fx(r.ahargana,6)],['Moon latitude at phase',fx(r.latitude,4)+'°'],['Ascending node',fx(r.node,4)+'°'],
   ['NASA '+(solar?'new':'full')+' moon',utcLabel(r.nasa_phase)],['Model phase',utcLabel(r.phase_ut)],['Phase difference',minuteLabel(r.phase_error_min)],
   ['NASA greatest eclipse',eventTime],['Earth-centre overlap',r.geocentric||'None'],
   [solar?'Gap allowing maximum parallax':'Gap to umbral contact',signed(r.clearance)]]
  if(r.kind)parts.push([solar?'Closest shadow axis':'Model umbral maximum',utcLabel(peak)])
  if(r.timing_min!==undefined)parts.push([solar?'Axis time minus greatest':'Maximum minus greatest',minuteLabel(r.timing_min)])
  if(r.inner_gap!==undefined)parts.push(['Gap to totality',signed(r.inner_gap)])
  if(loc)parts.push(['NASA latitude, east longitude',r.nasa.site.join('°, ')+'°'],['Model at NASA location',loc.kind?'Below horizon':'No contact'],['Local gap',signed(loc.clearance)])
  if(site)parts.push(['Test latitude, east longitude',site.join('°, ')+'°'],['Model at test location',r.kind+' · sunlit'])
  $('recentTrace').innerHTML=`<h3>${dayLabel(r)} · ${bodyLabel(r)} · ${r.nasa?.id||outcome(r)}</h3>
   <p>All times use UT. A positive gap means separation and a negative gap means overlap. A negative time difference means the model is early.</p>
   ${table(['Quantity','Result'],parts)}
   ${r.contacts?'<h4>'+(solar?'Test location':'Umbral')+' contacts</h4>'+table(['Stage','UT'],r.contacts.map(v=>[v.contact,utcLabel(v.ut)])):''}
   <small>Phase index ${r.k} · Browser check of the phase angle · ${Math.abs(angle).toExponential(2)}° from target</small>`
  log('commentary.recentCase',{record:r,phase_residual_deg:angle})
 }
 function render(){
  const year=$('recentYear').value,filter=$('recentFilter').value
  const chosen=recent.rows.filter(r=>dayLabel(r).startsWith(year)&&(filter==='all'||(filter==='events'?r.status!=='neither':r.status===filter)))
  $('recentRows').innerHTML=chosen.length?table(['UT date','Body','NASA','Model','Result'],chosen.map(r=>[
   `<button type="button" data-k="${r.k}">${dayLabel(r)}</button>`,bodyLabel(r),r.nasa?.kind||'—',r.kind||'—',outcome(r)])):'<p>No events for this selection.</p>'
  $('recentTrace').hidden=!chosen.length
  const buttons=all('#recentRows button')
  function choose(i){
   buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)))
   trace(chosen[i])
  }
  buttons.forEach((b,i)=>b.onclick=()=>{choose(i);$('recentTrace').scrollIntoView({block:'start'})})
  if(chosen.length)choose(0)
  log('commentary.recentFilter',{year,filter,count:chosen.length})
 }
 $('recentFilter').onchange=$('recentYear').onchange=render
 log('commentary.recentScan',{source:'validation/recent.json',verses:['1.3','1.5','4.3','4.33','4.37','4.40','4.41'],scan:recent.scan,counts:recent.counts})
 render()
}

const accumulated=audit.drift
const signed=(v,n=2)=>(v<0?'−':'+')+fx(Math.abs(v),n)
const driftTitle=w=>w.year===-3101?'Kali · 3102 BCE':w.year<=0?`${1-w.year} BCE`:`${w.year} CE`
finding('Calculation','Five millennia of independently checked states','531 DE441 vector epochs cover 29 sixteen-sample windows, all 49 modern phase clocks, and the ten eclipse cases. Each comparison uses the same elapsed day without resetting or aligning the epoch. Relative angles cancel the longitude origin; the ancient UT reference depends on modeled Earth rotation.','1.3 1.4 1.5 3.9 3.10','drift','commentary-drift')
finding('Discrepancy','Solar mean drift and the longitude origin','The raw mean proxy difference changes from −13.227° to −24.081°. Its −10.854° change is distinct from an origin offset. The Moon’s absolute mean proxy changes only +0.015° between the two windows, subject to monthly scatter. The resulting native relative mean elongation changes from −9.000° to +1.869°. All constants remain unchanged.','1.3 1.4 1.5 3.17 3.22 3.23','drift','commentary-drift')
finding('Calculation','A favorable 499 CE window','At the 499 CE window the mean elongation residual is −0.080°, the true elongation residual −0.128° and the node relative to the Sun −0.132°. This favorable comparison follows from the unaltered calculation. It does not prove the epoch or establish an observational derivation.','1.3 1.4 1.5 3.9 3.10','drift','commentary-drift')
finding('Discrepancy','Mandocca and the periodic correction','Lunar apogee relative to the Sun changes from a window average of −11.25° to +13.04°, with modern osculating excursions of up to 28.37° about the mean. Solar apogee changes from +4.33° to −0.93°. The exact wrapped elongation decomposition closes below 2 × 10⁻¹³°. At today’s noon sample the lunar equation residual is −3.873°. The instantaneous reference element is not a fixed ancient mean.','1.3 1.9 1.10 1.11 1.12 3.17 3.22 3.23 3.24','drift','commentary-drift')
finding('Discrepancy','Pāta and inclination dominate cross-track error','The sampled node relative to the Sun changes from −24.29° at Kali to +9.48° in 2026. The 4½° lunar latitude coefficient in I.8 is about 0.65° smaller than the reference inclination. At ten phase clocks, replacing the nodal argument alone changes signed latitude by 37–46′; replacing the projection formula changes it by less than 0.4′. The latter cannot resolve the eclipse errors.','1.3 1.8 4.2 4.3 4.34 4.38 4.41','drift','commentary-drift')
finding('Discrepancy','Shadow and parallax bias persist across all windows','IV.38–39’s cone formulas reduce algebraically to W = Dearth − (Dsun−Dearth) × M/S, with numerical agreement at every window sample. The latest sampled solar/lunar distance ratio is 13.36 versus 389.23. The umbra radius residual averages −1.30′; differential solar parallax averages −8.35′. Nearly the same biases occur in the Kali window. These are structural geometry differences, not accumulating day-count errors.','1.7 3.25 4.33 4.34 4.38 4.39 4.40','drift','commentary-drift')
finding('Calculation','Phase-time contribution at the 49 NASA clocks','Mean-elongation residuals at the phase clocks range from 1.55° to 2.20° in magnitude. Lunar equation residual reaches 1.04° and solar equation 0.251°. Together they explain the signs of early phases. The exact monthly timing cannot be recovered by an origin rotation.','1.3 1.5 3.17 3.22 3.23 4.38','drift','commentary-drift')
finding('Discrepancy','Six incorrect existence results traced; constants remain frozen','A diagnostic substitution of reference centre separation alone, at the respective phase clocks, restores overlap for the four misses and removes both extras despite native radii. Substitution of radii alone cannot rescue all four misses and leaves both extras. Paired events still disagree in type. No reference substitution enters the prediction engine.','1.8 4.3 4.33 4.34 4.38 4.39 4.40 4.41 4.42 4.47','drift','commentary-drift')
for(const r of accumulated.cases){
 const q=r.clearance_terms, g=r.model_geometry, b=r.external_geometry
 const terms=r.beta_steps.increments_min
 finding('Discrepancy',`${r.date} · ${r.id} · error isolation`,
  `Model phase gap ${signed(g.clearance,2)}′ versus geometric reference ${signed(b.clearance,2)}′. Difference ${signed(r.clearance_delta,2)}′ = centre separation ${signed(q.distance,2)}′ + disc and shadow terms ${signed(q.target+q.cover,2)}′ + parallax ${signed(q.parallax,2)}′. At the shared reference clock, the sequential nodal change is ${signed(terms[1],2)}′. Centre-only diagnostic gap ${signed(r.distance_only,2)}′; radii/parallax-only diagnostic ${signed(r.radii_only,2)}′. ${r.status==='paired'?'The phase overlap does not establish the correct eclipse type.':'The published discrepancy remains under the freeze.'}`,
  r.body==='SE'?'1.3 1.7 1.8 4.3 4.33 4.34 4.38 4.47':'1.3 1.7 1.8 4.3 4.38 4.39 4.40 4.41 4.42',
  'drift','commentary-drift')
}
function driftPanel(){
 const d=accumulated, w=d.windows, last=w.at(-1)
 const epochRows=w.map((r,i)=>[`<button class="link driftEpoch" data-i="${i}">${driftTitle(r)}</button>`,signed(r.sun_mean_change),signed(r.moon_mean_change),signed(r.mean.mean_elongation),signed(r.mean.moon_sun),signed(r.mean.sun_apsis_sun),signed(r.mean.moon_apsis_sun),signed(r.mean.node_sun),signed(r.mean.incl),signed(r.radius_mean.umbra),signed(r.radius_mean.parallax)])
 const gaps=d.cases.map((r,i)=>[`<button class="link driftCase" data-i="${i}">${r.date} · ${r.id}</button>`,r.nasa_type||'None',r.model_kind||'None',signed(r.phase_error_min,1),signed(r.model_geometry.clearance),signed(r.external_geometry.clearance),signed(r.clearance_terms.distance),signed(r.clearance_terms.target+r.clearance_terms.cover),signed(r.clearance_terms.parallax)])
 const cards=[['Sun mean change',signed(last.sun_mean_change,3)+'°'],['Moon–Sun mean',signed(last.mean.mean_elongation,3)+'°'],['Pāta relative to Sun',signed(last.mean.node_sun,3)+'°'],['Differential parallax',signed(last.radius_mean.parallax,2)+'′']]
 return `<div class="box"><b>Frozen ABH_ROOT · NASA/JPL DE441 reference only</b><h3>Kali zero to 29 December 2026 · 12:00 UT</h3><p>${d.sample_count} unique vector epochs · ${d.epoch_window_count} windows · 49 phase clocks · 10 eclipse cases. Values below are model minus reference. The starting date is retained from the engine.</p><div class="grid">${cards.map(([label,value])=>`<div class="box"><small>${label}</small><h3>${value}</h3></div>`).join('')}</div>
 <h3>Accumulated angular and geometric residuals</h3><p>Window averages of 16 samples in 24-day steps. Angular values in degrees; shadow and parallax in arcminutes. The solar and lunar changes use the Kali-window baseline for display only. Choose an epoch to inspect mean, spread and first sample.</p>
 <div id="driftEpochs">${table(['Window','Sun mean change °','Moon mean change °','Mean elongation °','True elongation °','Solar apogee vs Sun °','Lunar apogee vs Sun °','Node vs Sun °','Inclination °','Umbra radius ′','Parallax ′'],epochRows)}</div>
 <div id="driftEpochTrace" class="box" aria-live="polite"></div>
 <h3>2025–2026 · Clearance decomposition</h3><p>Negative gap indicates overlap in the geometric phase screen. Centre + discs + parallax gives the difference between model and reference phase gaps. These are phase-clock proxies, separate from the refined eclipse search; solar type requires location geometry.</p>
 <div id="driftCases">${table(['Event','NASA type','Native type','Phase Δ min','Native gap ′','Reference gap ′','Centre term ′','Disc term ′','Parallax term ′'],gaps)}</div>
 <div id="driftCaseTrace" class="box" aria-live="polite"></div>
 <details><summary>Reference frame, equations and limits</summary><p>Projected J2000 x-axis in the instantaneous Earth–Moon barycentre orbital plane. True elongation residual = mean elongation residual + lunar equation residual − solar equation residual. Osculating lunar elements fluctuate monthly. Ancient UT and Earth rotation remain uncertain. A difference of 16-sample window summaries is not a fitted correction.</p><p>Shadow length L = S × Dearth/(Dsun−Dearth). Width W = Dearth × (L−M)/L. Exact equivalent W = Dearth−(Dsun−Dearth)M/S. Geometric reference includes no atmospheric enlargement; a separate 1% radius sensitivity is recorded for lunar cases. The reference is never used for native predictions.</p><p>${a(repo+'docs/DRIFT.md','Method, Sanskrit passages and results')} · ${a(repo+'validation/drift.json','Full audit')} · ${a(repo+'evidence/de441_drift.json','DE441 vectors')} · ${a('https://ssd-api.jpl.nasa.gov/doc/horizons.html','Horizons documentation')} · ${a(recent.sources.SE,'NASA solar catalogue')} · ${a(recent.sources.LE,'NASA lunar catalogue')}</p></details></div>`
}
function initDrift(){
 const desc={sun:'Sun true (raw origin)',sun_mean:'Sun mean proxy (raw origin)',moon_mean:'Moon mean proxy (raw origin)',mean_elongation:'Mean elongation',moon_eq:'Lunar equation',sun_eq:'Solar equation',moon_sun:'True elongation',sun_apsis_sun:'Solar apogee relative to Sun',moon_apsis_sun:'Lunar apogee relative to Sun',node_sun:'Node relative to Sun',beta:'Latitude',incl:'Inclination'}
 function epochAt(i){
  const w=accumulated.windows[i],e=w.first.errors
  $('driftEpochTrace').innerHTML=`<h3>${driftTitle(w)} · angular errors</h3><p>First sample JDUT ${fx(w.jd,6)}; ${w.count} samples in this window.</p>${table(['Quantity','First sample °','Window mean °','Max |deviation| °'],Object.entries(desc).map(([k,label])=>[label,signed(e[k],3),signed(w.mean[k],3),fx(w.max_deviation[k],3)]))}
  <h4>Geometry residuals (native − reference)</h4>${table(['Term','Mean','Sample range'],['sun','moon','umbra','parallax'].map(k=>[k,signed(w.radius_mean[k],3)+'′',w.radius_range[k].map(x=>signed(x,3)+'′').join(' to ')]))}
  <p>Solar/lunar distance ratio ${fx(w.radius_mean.native_distance_ratio,3)} native; ${fx(w.radius_mean.reference_distance_ratio,3)} reference.</p>`
  log('commentary.driftEpoch',{window:w})
 }
 function caseAt(i){
  const r=accumulated.cases[i], q=r.same_clock, t=r.clearance_terms, b=r.beta_steps, g=r.model_geometry, h=r.external_geometry
  $('driftCaseTrace').innerHTML=`<h3>${r.date} · ${r.id}</h3><p>Model phase ${utcLabel(r.model_phase)} UT; reference phase ${utcLabel(r.reference_phase)} UT. Refined native minimum gap ${signed(r.model_min_clearance,3)}′.</p>
  ${table(['At respective phases','Native ′','Reference ′'],['x','y','distance','target','cover','parallax','clearance'].map(k=>[k,signed(g[k],3),signed(h[k],3)]))}
  <p>Gap difference ${signed(r.clearance_delta,3)}′ = ${signed(t.distance,3)}′ centre + ${signed(t.target,3)}′ target + ${signed(t.cover,3)}′ cover + ${signed(t.parallax,3)}′ parallax.</p>
  <h4>Same reference clock · longitude and nodal terms</h4>${table(['Residual','Degrees'],['mean_elongation','moon_eq','sun_eq','moon_sun','moon_apsis_sun','node_sun','incl'].map(k=>[desc[k],signed(q.errors[k],4)]))}
  <h4>Ordered latitude sensitivity (reference inputs for diagnosis only)</h4>${table(['Step','Latitude ′','Change ′'],['Native','Reference elongation','Reference node','Exact projection','Reference inclination'].map((label,n)=>[label,signed(b.values_min[n],3),n?signed(b.increments_min[n-1],3):'—']))}
  <p>Changing only centre separation gives ${signed(r.distance_only,3)}′. Changing only discs/parallax gives ${signed(r.radii_only,3)}′. The prediction itself stays frozen.</p>`
  log('commentary.driftCase',{record:r})
 }
 all('.driftEpoch').forEach(b=>b.onclick=()=>{epochAt(+b.dataset.i);$('driftEpochTrace').scrollIntoView({block:'start'})})
 all('.driftCase').forEach(b=>b.onclick=()=>{caseAt(+b.dataset.i);$('driftCaseTrace').scrollIntoView({block:'start'})})
 epochAt(accumulated.windows.length-1)
 caseAt(0)
 log('commentary.driftAudit',{samples:accumulated.sample_count,windows:accumulated.epoch_window_count,max_closure:accumulated.max_angular_closure,max_beta_closure:accumulated.max_beta_closure_min,profile:'ABH_ROOT'})
}

const pataAudit=audit.pata
const pataLabels={root:'ABH_ROOT',linear:'Direct latitude',individual:'Direct + per-body parallax',spherical_control:'Spherical control',mean_control:'Mean Moon (rejected)',karna_control:'Distance divisor (rejected)'}
const pataKind=k=>k==='none'?'None':k==='uncertain'?'Uncertain':k[0].toUpperCase()+k.slice(1)
finding('Calculation','The lunar pāta count closes without a correction','Bhāskara’s I.4–5 derivation gives 232,226 retrograde turns and six signs at Kali zero. Independent rational arithmetic agrees with the engine at all 49 phases to below 5.7 × 10⁻¹⁴°. The period is 6,794.749511252 days.','1.4 1.5 4.2','pata','commentary-pata')
finding('Commentary','Ascending and descending nodes are distinct','Bhāskara and Nīlakaṇṭha on IV.3 distinguish north after the first node and south after the second. Exchanging them reverses signed latitude but keeps absolute latitude, so it cannot restore global eclipse occurrence or lunar type.','1.8 4.2 4.3','pata','commentary-pata')
finding('Calculation','Someśvara’s direct vikṣepa proportion','IV.34 multiplies the true Moon–node bhujajyā by four and a half and divides by the radius. IV.48 explicitly uses 270 arcminutes for the inverse. The direct proportion differs from the existing inverse-jyā rule by at most 0.167 arcminutes across the circle. All 49 event classifications are unchanged.','1.8 4.3 4.34 4.48','pata','commentary-pata')
finding('Calculation','Per-body dṛggati and dṛkkṣepa','Someśvara on IV.33–34 uses each body’s own yojana distance and directional jyā. In the separately projected native calculation the maximum change in exterior and interior gaps is below 0.186′ across the 49 phases. Both solar misses and both extras persist, as do the four type differences.','1.7 4.33 4.34 4.38 4.41 4.42','pata','commentary-pata')
finding('Discrepancy','Rejected shortcuts do not solve the problem','Exact projected-longitude geometry with the original inclination preserves all ten discrepancies. Using mean lunar longitude creates two partial events where total/annular are expected and contradicts the explicit true-Moon rule. Transferring the planetary karṇa divisor to the Moon also leaves the four misses, two extras and four wrong types.','1.8 3.25 4.3 4.34 4.41','pata','commentary-pata')
finding('Historical evidence','Parameśvara confirms the lunar coefficient','The printed Bhaṭadīpikā on IV.3, Kern pp. 72–73, explicitly gives four and a half degrees for the Moon. The correction of planetary nodes described on the following page concerns Jupiter, Mars, Saturn, Mercury and Venus. It does not authorize a correction to the lunar node.','1.8 1.9 4.3','pata','commentary-pata')
register.at(-1).source={label:'Kern’s printed Bhaṭadīpikā, p.72',url:'https://archive.org/details/aryabhatiyawithc00arya/page/n83/mode/1up'}
finding('Historical evidence','Nīlakaṇṭha identifies accumulated inaccuracy','His IV.46 discussion treats true lunar motion as ecliptic motion; IV.48 says the original numbers approximately agreed with observation around Kali 3600 (499 CE) and became less exact subsequently. He discusses historical corrections. The freeze forbids using these to alter the native profile.','1.4 3.10 4.3 4.46 4.48','pata','commentary-pata')
register.at(-1).source={label:'Nīlakaṇṭha Golapāda · Sanskrit transcription',url:'https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/'}
finding('Calculation','Two eclipses recover the native pāta rate','Someśvara IV.48 inverts the contact chord using half-duration, relative true speed, radius sum and the 270′ coefficient, then selects a quadrant. Seventy-two synthetic round trips close below 4.1 × 10⁻¹³′. Two synthetic native-phase durations recover 232,226 revolutions to within 2 × 10⁻⁹ revolutions. This validates the inverse without new data.','1.4 1.5 4.41 4.48','pata','commentary-pata')
finding('Discrepancy','One reference duration has no real native inverse','The 14 March 2025 umbral duration of 218.3 minutes, native speed and native disc radii imply a half-chord of 51.927′ but a radius sum of 51.434′. The inverse radicand is −50.905 square arcminutes. Under this constant-speed chord approximation even a zero latitude cannot give that duration. The three other reference durations leave quadrant ambiguity.','1.7 4.39 4.40 4.41 4.48','pata','commentary-pata')
finding('Discrepancy','All ten outcomes accounted for, not corrected in the engine','Reference-only centre separation recovers eight of the ten expected outcomes, including all the paired type mismatches. The two missed central solar eclipses would be partial with native differential parallax. The further reference parallax substitution recovers all ten classifications with native disc radii. The native-only reconstructions still give four misses, two extras and four type disagreements.','1.4 1.7 1.8 4.3 4.33 4.34 4.38 4.41 4.42','pata','commentary-pata')
for(const r of pataAudit.cases){
 const v=r.models.individual,q=r.reference_controls
 finding('Discrepancy',`${r.date} · ${r.id} · pāta and vikṣepa reconstruction`,
 `Expected ${pataKind(r.expected)}; direct latitude with separate parallax gives ${pataKind(v.kind)}. Exterior gap ${signed(v.outer_gap,3)}′, interior gap ${signed(v.inner_gap,3)}′. Centre-only reference sensitivity gives ${pataKind(q.centre_only.kind)}; centre plus reference parallax gives ${pataKind(q.centre_and_parallax.kind)}. No reference quantities were returned to the native calculation.`,
 r.body==='SE'?'1.4 1.5 1.7 1.8 4.3 4.33 4.34 4.41 4.42':'1.4 1.5 1.7 1.8 4.3 4.39 4.40 4.41 4.42 4.48',
 'pata','commentary-pata')
}
function pataPanel(){
 const d=pataAudit
 return `<div class="box"><b>Frozen ABH_ROOT · original rules checked</b><h3>Pāta and vikṣepa · 2025–2026</h3>
 <p>49 independently regenerated phases · 10 discrepant cases · no constants changed. The direct rule and separate-body parallax are runnable commentary candidates. The earlier profile remains the baseline.</p>
 <div class="grid"><div class="box"><small>Node revolutions</small><h3>${fmt(d.node_count)}</h3><p>${fx(d.node_period_days,6)} days; retrograde</p></div><div class="box"><small>Kali node</small><h3>${d.kali_node_deg}°</h3><p>Six signs from the three completed yuga quarters</p></div><div class="box"><small>Maximum latitude difference</small><h3>${fx(d.max_latitude_change_circle_arcmin,3)}′</h3><p>Direct versus inverse jyā</p></div><div class="box"><small>Reference sensitivity</small><h3>${d.reference_stage_matches.centre_and_parallax}/10</h3><p>Centre + parallax; diagnosis only</p></div></div>
 <h3>Tested interpretations</h3>${table(['Interpretation','Misses','Extras','Wrong type','Matches'],Object.entries(d.summary).map(([k,v])=>[pataLabels[k],v.miss||0,v.extra||0,v.type||0,v.match||0]))}
 <p>Someśvara IV.34: β = 4½° × J(λMoon true − Ω) / 3438. The radius, inclination and node count remain unchanged. The mean-Moon and lunar distance-divisor controls are excluded from prediction by the Sanskrit source decisions.</p>
 <div class="tools"><label>Inspect interpretation <select id="pataMode">${Object.entries(pataLabels).map(([k,v])=>`<option value="${k}" ${k==='individual'?'selected':''}>${v}</option>`).join('')}</select></label></div><div id="pataCases"></div>
 <div id="pataTrace" class="box" aria-live="polite"></div>
 <details class="box"><summary>IV.48 · duration-based pāta derivation</summary>
 <p>Calculate the half-chord from relative daily motion and half-duration. Subtract its square from the square of the radius sum. Then multiply the square root by 3438, divide by 270′ and invert the jyā, choosing the quadrant from observations. Recover the node from true lunar longitude minus this argument.</p>
 ${table(['Synthetic phase UT','Latitude ′','Duration (minutes)','Reconstructed node °'],d.two_eclipse_control.pair.map(x=>[utcLabel(x.phase_ut),signed(x.latitude_arcmin,3),fx(x.duration_minutes,3),fx(x.inverse_node,6)]))}
 <p>Recovered yuga revolutions ${fx(d.two_eclipse_control.recovered_yuga_revolutions,6)}; native ${fmt(d.node_count)}. The pair uses synthetic native chord durations, not observed or NASA durations.</p></details>
 <details class="box"><summary>Sanskrit sources and reproducibility</summary><p>${refsFor(['1.4','1.5','1.8','4.3','4.33','4.34','4.41','4.42','4.46','4.48'])}</p>
 <p lang="sa-Latn">madhyagrahaṇacandrāt pātam viśodhya … ardhapañcamena guṇitā trijyābhaktā vikṣepaḥ.</p><p>Someśvara’s IV.34 rule subtracts the node from the Moon at eclipse middle, multiplies the bhujajyā of the remainder by four and a half, and divides by the radius. The latitude formula and inverse rule are linked to the original full commentary above.</p>
 <p>${a('https://archive.org/details/aryabhatiyawithc00arya/page/n83/mode/1up','Parameśvara, Kern p.72')} · ${a('https://archive.org/details/aryabhatiyawithc00arya/page/n84/mode/1up','p.73')} · ${a('https://vishvasa.github.io/jyotiSham/observation/history/hindu/AryabhaTaH/AryabhaTIyam_golapAdaH_saTIkaH/','Nīlakaṇṭha Golapāda')} · ${a(repo+'docs/PATA.md','Detailed methods and source register')} · ${a(repo+'pata_audit.py','Executable audit')} · ${a(repo+'validation/pata.json','Full results')} · ${a(recent.sources.LE,'NASA lunar catalogue')} · ${a(recent.sources.SE,'NASA solar catalogue')}</p>
 <p>Historical saṃskāras mentioned by Nīlakaṇṭha have not been applied. The global projection screen does not predict a central path or topocentric contacts; catalogue durations are used only for the inverse diagnostic.</p></details></div>`
}
function initPata(){
 let selected=0
 const d=pataAudit
 function trace(){
  const r=d.cases[selected],mode=$('pataMode').value,t=r.models[mode],q=r.reference_controls,n=r.node_check,v=r.duration_inverse
  $('pataTrace').innerHTML=`<h3>${r.date} · ${r.id}</h3><p>Native phase ${utcLabel(r.phase_ut)} UT. ${pataLabels[mode]} gives ${pataKind(t.kind)}; NASA ${pataKind(r.expected)}.</p>
  ${table(['Native quantity','Value'],[['Kali day',fx(r.day,6)],['Ascending node',fx(n.node,6)+'°'],['True Moon minus pāta',fx(n.argument,6)+'°'],['Node arithmetic closure',n.node_closure_deg.toExponential(2)+'°'],['Root latitude',signed(n.latitude_root*60,3)+'′'],['Direct latitude',signed(n.latitude_linear*60,3)+'′'],['Exterior gap',signed(t.outer_gap,3)+'′'],['Interior gap',signed(t.inner_gap,3)+'′']])}
  <h4>Reference-only diagnostic substitutions</h4>${table(['Stage','Classification','Exterior gap ′','Interior gap ′'],[['Centre only',q.centre_only],['Centre + parallax',q.centre_and_parallax],['All reference',q.all_reference]].map(([l,x])=>[l,pataKind(x.kind),signed(x.outer_gap,3),signed(x.inner_gap,3)]))}
  <p>At the shared NASA phase clock the residual node relative to the Sun is ${signed(q.node_residual_deg,3)}°. The stepwise node sensitivity in latitude is ${signed(q.beta_steps.increments_min[1],3)}′.</p>
  ${v?`<h4>Someśvara IV.48 · duration inverse at catalogue maximum</h4>${table(['Quantity','Value'],[['Reference umbral duration',fx(v.duration_minutes,1)+' min'],['Native sum of radii',fx(v.radius_sum,3)+'′'],['Implied half chord',fx(v.half_chord,3)+'′'],['Radicand',signed(v.radicand,3)+' square arcminutes'],['Unsigned latitude',v.abs_latitude_arcmin==null?'No real solution':fx(v.abs_latitude_arcmin,3)+'′']])}${v.quadrant_candidates?table(['Possible quadrant','Argument °','Inferred node °'],v.quadrant_candidates.map(x=>[x.quadrant,fx(x.argument,4),fx(x.node,4)])):''}<p>Catalogue duration provides no unique observational quadrant. None of these inferred values is used in predictions.</p>`:''}`
  log('commentary.pataCase',{mode,record:r})
 }
 function render(){
  const mode=$('pataMode').value
  $('pataCases').innerHTML=table(['Date / ID','NASA','Native candidate','Exterior gap ′','Interior gap ′','Centre + parallax diagnostic'],d.cases.map((r,i)=>{const t=r.models[mode];return [`<button class="link pataCase" data-i="${i}">${r.date} · ${r.id}</button>`,pataKind(r.expected),pataKind(t.kind),signed(t.outer_gap,3),signed(t.inner_gap,3),pataKind(r.reference_controls.centre_and_parallax.kind)]}))
  all('.pataCase').forEach(b=>b.onclick=()=>{selected=+b.dataset.i;trace();$('pataTrace').scrollIntoView({block:'start'})})
  trace()
  log('commentary.pataMode',{mode,counts:d.summary[mode]})
 }
 $('pataMode').onchange=render;render()
 log('commentary.pataAudit',{profile:d.profile,phases:d.phases,summary:d.summary,reference_stage_matches:d.reference_stage_matches})
}

function historyNote(title,summary,refs,label,url){
 finding('Historical evidence',title,summary,refs,'sky history','commentary-history')
 register[register.length-1].source={label,url}
}
const historical=audit.history
const sources1955=historical.sources
historyNote('Haridatta’s annual corrections','Sarma’s reading of the Bhaṭa-saṃskāra leaves the Sun unchanged. The three outer planets improve at the December 2026 sample after the mean corrections pass through the longitude equations. Mercury and the Moon worsen.','1.3 1.4 3.22 3.23 3.24','K. V. Sarma, chapter I, p. 9 and Sanskrit note 1',sources1955.haridatta)
historyNote('Parameśvara’s Kali-zero positions','Dṛggaṇita I.ii.1–6 assigns distinct starting values to nine tracks. The seven planetary means no longer coincide. These starting angles specify what to compute at Kali zero and leave its calendar date open.','1.3 1.4 1.5 3.17','Dṛggaṇita, ed. Sarma, pp. 5–6',sources1955.drg)
historyNote('Correction to the Saha and Lahiri account','I previously described an independent discovery. The 1955 report starts with a dated Kali origin on p. 253 and counts forward to 499 CE on p. 254. Inverting that interval recovers its starting assumption. Both clocks reach the same noon.','1.3 1.5 3.10','Calendar Reform Committee, tables 25–26',sources1955.report)
finding('Calculation','Replaying both tables of the 1955 report','All 45 calculated entries agree to the printed second using the published comparison longitudes. The dash before Saturn in table 25 is tested both ways. Only the positive input produces its printed output.','1.3 1.4 1.5 3.10','history','commentary-history')
finding('Calculation','Eight solar counts across fifteen centuries','There are 93 common origins and 12 Friday choices at 75° E. Only 18 February 3102 BCE places all eight catalogue maxima between 06:00 and 18:00. The 04:00–20:00 test keeps two additional dates. Omitting day 1,647,156 also weakens uniqueness.','1.5 3.5 4.37 4.38','history epoch','commentary-history')
finding('Commentary','Which night carries a lunar count?','Among the twelve Friday choices, only one places all five lunar maxima in the night ending at the labelled sunrise. It agrees with the solar daylight result. Each maximum remains one UT date earlier. This tests the proposed night convention without establishing the author’s intent.','1.5 3.5 4.37 4.38','history epoch','commentary-history')
finding('Discrepancy','Jupiter in Dṛggaṇita I.ii.4','The Sanskrit says to subtract three degrees less one minute. This gives −2°59′ for Jupiter, or 357°01′ after wrapping. The printed numerical gloss gives 2°29″. The comparison follows the verse and preserves the disagreement.','1.3 1.5','history','commentary-history')
finding('Commentary','Two solar correction traditions','Sarma’s text gives na bhānoḥ, excluding the Sun. The later Parahitakaraṇam table includes +10/85 arcminute a year for the Sun. The Haridatta comparison excludes this later term.','1.3 3.22','history','commentary-history')
finding('Calculation','Backtracking the Kali day from 28 December 2026','Nīlakaṇṭha’s day 1,668,478 plus 204,459 days gives 1,872,937 elapsed days on Monday, 28 December 2026. Counting day zero as the first day gives 1,872,938. Friday plus three weekdays is Monday. The eight solar records agree with the elapsed count.','1.5 3.5 3.10 4.38','epoch','commentary-epoch')
finding('Commentary','Three starting weekdays','Bhāskara distinguishes Thursday at the start of the kalpa, Wednesday at the start of the yuga and Friday at the start of Kali. The clock chosen for a day count determines which weekday to use.','1.4 1.5 3.5','epoch checks','epoch')
finding('Commentary','Two offsets survive at Kali zero','Bhāskara gives three signs for the lunar apogee and six for the node when counting from Kali. In degrees these are 90° and 180°. Applying zero to both would erase information from the preceding three quarters.','1.4 1.5','epoch checks','wheel')
finding('Calculation','Mean conjunction and corrected separation',`On day zero the seven mean longitudes coincide. The corrected Sun is ${fx(audit.kali_zero.bodies.Sun.longitude_deg,9)}° and the Moon ${fx(audit.kali_zero.bodies.Moon.longitude_deg,9)}°. The difference is ${fx(audit.kali_zero.elongation_deg,9)}°. A model origin alone cannot establish an observed conjunction.`,'1.3 1.4 1.5 3.22 3.23 3.24','epoch checks','diagnostics')
finding('Commentary','What the planetary fractions measure','Bhāskara uses the lunar diameter with distance divisors multiplied by 5, 10, 15, 20 and 25. The order is Venus, Jupiter, Mercury, Saturn and Mars. The calculation concerns apparent disks and is sensitive to distance.','1.7 1.8 4.4','checks')
finding('Commentary','Slow motion of the planetary nodes','The supplementary muktaka cited under I.9 gives Mercury, Venus, Mars, Jupiter and Saturn respectively 1, 3, 2, 4 and 5 turns in 35,750,224,800 years from the kalpa. The browser keeps the fixed first nodes. The Python moving-node option implements the supplementary account.','1.5 1.9 4.3','checks','limits')
finding('Calculation','The same total distance on different orbits','The Moon’s 57,753,336 revolutions of 216,000 yojanas give 12,474,720,576,000 yojanas. Dividing by 72,000 yields the stellar circumference of 173,260,008 yojanas quoted by Bhāskara. Equal distances in equal times allow unequal angular speeds.','1.6 3.12 3.13 3.14','checks','core')
finding('Commentary','Different starting arguments for latitude','Use the Moon’s longitude against its moving node. For Mars, Jupiter and Saturn take corrected longitude relative to the node. Mercury and Venus instead use śīghrocca. Substituting the common solar centre would lose their distinct fast phases.','1.8 1.9 3.23 3.24 4.3','checks','wheel')
finding('Interpretation','The latitude divisor','Bhāskara discusses the product of the slow and fast karṇas divided by the radius, and also reports a radius-only alternative. The engine uses the product K and computes planetary latitude as i × J(u) ÷ K. The Moon uses a separate inverse-jyā rule.','3.25 4.3','checks issues','limits')
finding('Commentary','Visibility is measured in time-degrees','For a Moon with zero latitude, Bhāskara converts twelve time-degrees to 720 breaths or two ghaṭikās. Venus starts at nine degrees, followed by 11, 13, 15 and 17 in the disk order. Latitude can shift the visibility interval.','1.7 3.2 4.4','checks')
finding('Interpretation','Apparent motion and Pravaha','The moving-boat analogy reverses motion for an observer. The next verse describes Pravaha carrying the stellar cage westward. Someśvara also describes a stationary Earth in his account of the globe.','4.6 4.9 4.10','issues')
finding('Calculation','Ujjayinī on the model meridian','A quarter of a quarter of the circumference gives a latitude of 22.5°. Using diameter 1,050 and ratio 3.1416 gives 206.1675 yojanas, equal to the 206 + 67/400 carried in the commentary. The engine’s 75°43′ east reference is a separate clock convention.','1.7 2.10 4.13 4.14','checks epoch','gola')
finding('Implementation','Horizon crossings','The horizon displacement is the product of the declination sine and the latitude sine divided by the colatitude sine. The engine uses the changing solar position to find centre crossings. Its local mean times omit terrain, atmospheric refraction and time zones.','4.23 4.24 4.25 4.26 4.27 4.28 4.32','checks','gola')
finding('Commentary','A node is necessary for eclipses','New or full moon gives the initial alignment. Latitude determines whether the disks overlap. The commentary describes a time shift for the solar event. The engine projects the observer’s position for solar parallax and tests lunar umbral contacts geocentrically.','4.2 4.33 4.34 4.37 4.38','checks','gola')
finding('Discrepancy','Recomputing the shadow width','Someśvara’s print and e-text give 689 yojanas. Its carried length 143,620 and lunar distance 34,377 give 798.671146. Retaining the fractional shadow length 143,620.3125 gives 798.671693. The discrepancy survives both choices. The same passage later prints a solar distance of 457,585 against 459,585 in IV.39.','2.15 4.39 4.40','checks issues','gola')
finding('Commentary','Eclipse magnitude and visibility','The chord rules use sum and difference of radii for external and internal contact. The linear amount obscured differs from the area. The one-eighth rule describes a historical reporting threshold. The engine separately checks whether the centre is above the local horizon.','4.41 4.42 4.43 4.44 4.46 4.47','checks','gola')
finding('Historical evidence','Eight transmitted day counts',`The search of ${epoch.catalogue_counts.SE} solar eclipses in ${epoch.catalogue_scope} gives ${epoch.all_solar_candidates.length} calendar origins matching all eight records. Of ${epoch.weekday_candidates.length} Friday candidates only JDN ${epoch.single_daylight_candidate} passes all eight daytime screens at 75° E. This conditionally selects 18 February 3102 BCE in the Julian calendar.`,'1.5 3.5 3.10 4.38','epoch checks','epoch')
finding('Historical evidence','A separate solar record and an era check','Nīlakaṇṭha’s withheld count 1,668,478 matches the eclipse of 6 March 1467 Julian. The Aihole year calculation gives 78 + 556 − 3,735 = −3101 only if its Bhārata era is the same elapsed era. The age of 23 in 499 CE follows from the selected origin and supplies no independent date.','1.5 3.10','epoch','epoch')
finding('Discrepancy','Five lunar records remain one day apart','The nearest catalogue event precedes each transmitted lunar count by one UT date. A local time conversion does not resolve all five. The records use day counts without an explicit night boundary. No day or motion constant has been shifted.','1.5 3.5 4.38','epoch issues','epoch')
finding('Interpretation','What the calendar test cannot date','The day-zero match depends on the search window and counting convention. Counting the first label as day one shifts the inferred origin by one day. JD 588465.539675926 UT uses an assumed 06:00 mean clock. The catalogue comparison cannot determine the sunrise instant or a war date.','1.4 1.5 3.10 3.11 4.13','epoch issues','epoch')
finding('Implementation','Agreement with the archived engine',`The archived regression covers ${fmt(audit.archive.epochs)} monthly samples and ${fmt(audit.archive.comparisons_per_backend)} longitude comparisons per backend. The largest angular residual against the historical profile is below 4.63 × 10⁻⁹°. External observational accuracy remains untested.`,'1.3 1.4 3.22 3.23 3.24','checks','files')
finding('Implementation','Sampling and retrograde stations','Over 1–2026 CE the 1-day and 0.125-day grids give identical grouped counts for all five planets. Raw crossings can differ. The original count check did not compare times.','3.20 3.21 3.22 3.23 3.24','checks issues','files')
finding('Interpretation','The ten songs sit within thirteen verses','The invocation announces three subjects, I.2 supplies the numeral key and I.3–12 give the ten numerical songs. I.13 closes the sequence. II.1 then opens the mathematical teaching at Kusumapura.','1.1 1.2 1.13 2.1')
finding('Calculation','Two decimal places per vowel','II.2 multiplies adjacent places by ten. The grouped notation of I.2 moves a vowel grade by 10². Thus the u grade in khyughṛ contributes (2 + 30) × 10,000 and ṛ contributes 4 × 1,000,000, recovering the solar count.','1.2 1.3 2.2','checks')
finding('Calculation','Checking root extraction by multiplication','In base ten the next square-root digit b contributes 20ab + b² to (10a)². For a cube it contributes 300a²b + 30ab² + b³. Multiplying the final root back out checks the digit choices independently.','2.3 2.4 2.5','checks')
finding('Discrepancy','A cube-root example fails its reverse check','The electronic text at lines 1366–1367 pairs 9,728 with the root 12. But 12³ = 1,728, a difference of 8,000. The next large example at line 1371 checks exactly, since 2,024³ = 8,291,469,824. The verbal example provides a separate check.','2.5','checks issues')
finding('Calculation','The trapezium has two independent checks','Bhāskara’s first example uses height 12. Products 48 and 168 imply bases 4 and 14. The crossing divides the height into 48/18 and 168/18, summing to 12. The area is 12 × 18/2 = 108, the stated result.','2.8','checks')
finding('Calculation','Two shadows recover one lamp height','Bhāskara takes shadows 10 and 16 with tips 30 apart. The inferred distances are 50 and 80. A 12-unit rod gives 12 × 50/10 = 60 and 12 × 80/16 = 60. The agreement tests the similar triangles.','2.13 2.14 2.15 2.16','checks')
finding('Calculation','The common chord partitions the overlap','The worked example uses reduced diameters 72 and 24 and overlap 8. Dividing the two products 576 and 192 by 96 gives the two depths 6 and 2. Their sum recovers the overlap.','2.17 2.18','checks')
finding('Calculation','A progression can be read in both directions','For first term 2 and increment 3, four terms sum to 26. The inverse rule recovers four from that sum. For five successive triangular totals, the commentary’s second method gives (6³ − 6)/6 = 35, agreeing with 1 + 3 + 6 + 10 + 15.','2.19 2.20 2.21','checks')
finding('Calculation','Recovering factors from their product','The difference of squares in II.23 isolates twice the product. Reversing the operation in II.24 recovers the sum from the product and difference. Product 21 and difference 4 give sum 10 and factors 7 and 3.','2.23 2.24 2.28','checks')
finding('Calculation','Interest on an earlier return','In the third example the principal is 100 and the combined return after the further five months is 15. The first return is 10. Substituting it gives 10 + 5 × 10²/100 = 15. This is the particular arrangement described in the commentary.','2.25','checks')
finding('Calculation','Proportions preserve the unit','The ratio in II.26 compares like units. II.27 preserves a fraction by multiplying its numerator and denominator together by the same factor. Applied to I.6, 216,000 yojanas over 21,600 lunar arcminutes gives ten yojanas per minute.','2.26 2.27 1.6','checks')
finding('Calculation','Omitted amounts and unknown prices','For four partial sums 30, 36, 49 and 50, each item appears three times. The total is 165/3 = 55. In the next verse, seven horses plus 100 coins equal nine horses plus 80. Each horse is worth 10 and each holding totals 170.','2.29 2.30','checks')
finding('Calculation','Reconstructing Jupiter’s revolution count','Someśvara gives 57,389,112 Moon–Jupiter conjunctions. Subtracting that count from 57,753,336 lunar turns yields 364,224 turns of Jupiter. Multiplying by twelve signs gives 4,370,688 Jovian years. This reverses the relative-motion rule.','2.31 3.3 3.4 4.48','checks')
finding('Calculation','Three scales of year and equal halves','The ancestral year comprises 30 human years, the divine year 12 ancestral years. Thus 12,000 divine years yield 4,320,000 human years. Each half in III.9 lasts 2,160,000 years. The descriptions of well-being are a separate interpretive layer.','3.7 3.8 3.9','checks')
finding('Interpretation','Two geometries for displacement','The eccentric circle has the same radius as the orbit but a displaced centre. In the epicycle representation the centre offset is the small-circle radius. Slow and fast reference points reverse the sense used to form the argument.','3.17 3.18 3.19 3.21')
finding('Interpretation','The observer’s vertical is local','The kadamba comparison places living beings on every side of Earth. The Meru and submarine-mouth stations illustrate opposite verticals. Their views reverse the apparent sense of rotation even though they share an axis.','4.7 4.11 4.12 4.16 4.20')
finding('Interpretation','Two uses of day and night','The cosmic day’s surface gain of one yojana is cancelled by loss over the corresponding night in IV.8. IV.17 instead compares illumination at the polar, lunar and human stations. The units change with the observer and the cycle.','4.8 4.17 3.8')
finding('Interpretation','The surface horizon and the central plane','An observer’s level horizon is displaced from the parallel plane through Earth’s centre by 525 yojanas. The six-hour circle passes through the poles. A planet’s sight circle uses the local vertical. These are three different geometric constructions.','4.15 4.18 4.19 4.20 4.21')
finding('Calculation','A cross-check at the prime vertical','With latitude sine A, complement L, declination sine D and radius R, the amplitude is RD/L. Multiplication by L/A recovers the prime-vertical height RD/A when the crossing exists. At the equator A vanishes and this form cannot be used directly.','4.1 4.23 4.29 4.30 4.31','checks')
finding('Interpretation','Two sign choices at the horizon','A northern Moon calls for subtraction at rising and addition at setting in IV.35 for the northern-observer case. IV.36 introduces a separate reversal for the seasonal direction and uses a versed sine. The two instructions govern different corrections.','4.35 4.36 4.45')
for(const [group,title,level,summary,refs] of findings){
 const topics=group==='textual'?'issues':'checks'
 finding('Pattern',title,summary,refs.join(' '),topics,group)
 register.at(-1).basis=level
}
for(const n of all('.note')){
 const id=n.closest('article').id.slice(1)
 finding('Textual note',verseById.get(id).subject,n.lastChild.data,id,id==='3.10'?'issues epoch':'issues','readings')
}
finding('Textual note','One exposition for two verses','II.32 and II.33 share lines 3188–4269. Both links lead to the same full discussion. Each root verse retains its own translation and example.','2.32 2.33','issues','readings')
finding('Textual note','A repeated verse number','The commentary prints 5 a second time at the opening of the globe passage. Its opening words and concluding verse number support alignment with IV.6, where the surviving text changes commentators.','4.5 4.6','issues','sources')
finding('Textual note','Two separate closing passages','The final entry preserves Someśvara’s concluding verses at lines 7284–7289 and Bhāskara’s at lines 7290–7296. These closing texts are distinct from the commentary on IV.50.','4.50','issues','sources')
const reviewed=register.filter(f=>f.topics.includes('issues'))
for(const f of reviewed){
 const r=audit.variants[f.title]
 if(!r)throw Error('Missing variant review for '+f.title)
 f.review=r
 for(const {verse} of r.sources)if(!f.refs.includes(verse))f.refs.push(verse)
}
const statuses=['','Resolved','Conditional','Open']
function reviewIntro(){
 const options=statuses.map(status=>{
  const count=reviewed.filter(f=>!status||f.review.status===status).length
  return `<button type="button" data-status="${status}" aria-pressed="${!status}">${status||'All'} <strong>${count}</strong></button>`
 })
 return `<p>Each decision applies to the cited passage or test. Conditional dates depend on an adopted calendar origin or counting rule. Open entries still need textual evidence. No astronomical constants changed. <a href="#commentary-phases">See the three eclipse phase discrepancies →</a></p>
 <div class="tools reviewFilters" role="group" aria-label="Review status">${options.join('')}</div>`
}
function labelTable(x){
 const keys=['ut','midnight','elapsed','current','nearest']
 const time=t=>new Date(t*1000).toISOString().slice(11,19)
 const rows=x.rows.map(r=>[r.id,time(r.local_seconds),...keys.map(k=>r[k])])
 const score=kind=>keys.map(k=>x.rows.filter(r=>r.id.startsWith(kind)&&!r[k]).length)
 return `<details class="auditData"><summary>Compare five day labels · 13 eclipses</summary>
 <p>Catalogue date minus recorded day, in days. Use greatest eclipse at 75° E (UT + 5 h). Elapsed counts from the preceding 06:00, current adds one, and nearest rounds to the closest 06:00. These are mean clock tests. The last two rows count exact matches.</p>
 ${table(['NASA','Local mean','UT','Midnight','Elapsed','Current','Nearest'],[...rows,['Solar matches','of 8',...score('SE')],['Lunar matches','of 5',...score('LE')]])}
 <p>The latest solar maximum is at ${time(Math.max(...x.rows.filter(r=>r.id.startsWith("SE")).map(r=>r.local_seconds)))}. The first evening lunar maximum is at ${time(Math.min(...x.rows.filter(r=>r.id.startsWith("LE")&&r.local_seconds>=43200).map(r=>r.local_seconds)))}. Any change of day after the former and through the latter fits this set. A unique boundary cannot be inferred.</p>
 ${a(x.records,'Parameśvara · eclipse records')} · ${a(x.solar_example,'Nīlakaṇṭha · sunrise example')} · <a href="#commentary-epoch">Catalogue IDs and days</a></details>`
}
function pairTable(x){
 return `<details class="auditData"><summary>Station times · 1–2026 CE</summary><p>Absolute time differences between daily and three-hour searches, before and after the local search. The three-day grouping rule is unchanged.</p>
 ${table(['Planet','Pairs','Before > 1 s','Max before (s)','Max after (s)'],Object.entries(x.pairs).map(([p,[n,errors,before,after]])=>[p,fmt(n),errors,before.toFixed(3),after.toFixed(3)]))}</details>`
}
const editions={
 sastri:'tdl.58526-mahabhaskariya-of-bhaskaracarya-with-the-bhas-ya-of-govindasvamin-and-',
 sastri2:'SsdP_mahabhaskariya-of-bhaskaracharya-with-bhashya-of-govinda-swami-and-siddhanta-dip',
 sarma:'dshk_grahana-mandana-by-paramesvara-edited-and-translated-by-k-v-sarma-sanskrit-',
 sukla:'AryabhatiyaWithBhaskaraSomeshwarCommentary',
 sukla2:'aryabhatiyaofaryabhattacommentaryofbhaskaraisomeshvarakripashankarshuklavol2_820_s'
}
const facsimile=(name,leaf,title)=>a(`https://archive.org/details/${editions[name]}/page/n${leaf}/mode/1up`,title)
function eclipseNights(x){
 const times=x.windows.map(r=>[r.id,fmt(r.k),...[r.start_h,r.maximum_h,r.end_h,r.native_h,r.phase_minus_max_h].map(v=>v.toFixed(3)),r.native_inside?'Inside':`<strong>Outside</strong>`])
 return `<details class="eclipseEvidence"><summary>Five Sanskrit counts · two nights and eight solar controls</summary>
 <h4>Parameśvara’s observations</h4>
 <p>Siddhāntadīpikā on Mahābhāskarīya V.77, embedded verses 82–85. Read the number words from units upward. Reverse the groups to write the count k. In 85a, <i>manu</i> contributes fourteen as one group.</p>
 ${table(['Verse','Words · normalized','Groups','Kali day k','Report','NASA','Umbral magnitude'],x.words.map(w=>[w.verse,w.names,w.groups.join(' · '),fmt(w.k),w.report,w.id,w.umbral_magnitude.toFixed(4)]))}
 <p>Verse 82 gives two shadow measures (padabhā) at contact. These differ from eclipse magnitude. In 83 the report <span lang="sa">नैव दृष्टं</span> agrees with the absence of an umbral phase, although visibility cannot be recovered. The small positive magnitude in 84 agrees with <span lang="sa">ईषद्ग्रस्तः</span>. Both events in 85 reach totality.</p>
 <p>${facsimile('sastri',467,'Kuppanna Sastri 1957 · p. 331')} · ${facsimile('sastri2',470,'Second scan of the same edition')} · ${facsimile('sastri',65,'Manuscripts A and B · pp. lix–lxi')}</p>
 <p>The editor used Travancore palm leaf MS 274 and transcript T.931 of Palace MS 976. The note at 83 records B’s वै for खे. No variant count appears in this passage’s apparatus. The scans show print, and the manuscript leaves have yet to be checked.</p>
 <h4>Which night contains the eclipse?</h4>
 <p lang="sa">उदयेऽमावास्यायां रविचन्द्रौ, चन्द्रषड्भयुतसूर्यौ ।<br>पूर्णिमास्तमये विन्यस्य, विचिन्तयेत् तयोयोगम् ॥ २६ ॥</p>
 <p>Grahaṇamaṇḍana 26 uses sunrise at new moon and sunset at full moon, advancing the Sun six signs for opposition. The following verses allow motion forward or backward. IV.38 locates the full-moon event at the end of the fortnight. Someśvara’s IV.27 counts back from dawn for a different calculation. Neither passage defines the date of a night observation.</p>
 <p>Hours from engine day k at the fixed epoch. For LE, start is sunset on k − 1 and end is sunrise on k. For SE, both crossings belong to k. All catalogue maxima are inside. Moving the lunar interval to the night starting on k gives zero matches.</p>
 ${table(['ID','k','Start','Maximum','End','AB phase','Phase − max','Phase in interval'],times)}
 <p>Maximum uses the catalogue’s dynamical time minus ΔT. AB phase is the unchanged engine’s geocentric opposition or conjunction. Four lunar and six solar phases fit. LE08277 falls before sunset. <a href="#commentary-phases">Investigate SE08157, SE08159 and LE08277 →</a> These phases are distinct from greatest eclipse and local contacts.</p>
 <p>The horizon test projects Aśvattha onto the engine meridian. The 18/3,240 turn west gives ${x.east.toFixed(4)}° E and a shadow of 2 + 18/60 on a 12-unit gnomon gives ${x.latitude.toFixed(4)}° N. This is a model location. The calendar origin remains JDN 588466.</p>
 ${facsimile('sarma',29,'Grahaṇamaṇḍana 14–15')} · ${facsimile('sarma',35,'26–30')} · ${a('https://eclipse.gsfc.nasa.gov/LEcat5/LE1401-1500.html','NASA lunar catalogue')}</details>`
}
function shadowWitness(x){
 return `<details class="eclipseEvidence"><summary>Compare the printed digits and recompute the angles</summary>
 <h4>Someśvara on IV.39–40</h4>
 ${table(['Quantity','Śukla pp. 278–279','GRETIL'],[
 ['Sun distance, IV.39','४५९५८५','459585'],['Shadow diameter','६८९','689'],['First vyāsārdha','३४३८','3439'],
 ['Angular half-width','८०० । १९','800 | 19'],['Sun distance, IV.40','४५७५८५','457585'],
 ['Sun diameter','३३ । ००','33 | 00'],['Moon diameter','३१ । १०','31 | 10']])}
 <p>${facsimile('sukla',398,'Śukla 1976 · pp. 278–279')} · ${facsimile('sukla2',405,'Second scan of the same print')} · ${a(studySource,'Electronic text')}</p>
 <p>IV.40 gives the diameter (viṣkambha). Someśvara then takes half (tamoviṣkambhārdha). The radius R = 3,438 converts the linear measures into arcminutes. The GRETIL transcription below is preserved.</p>
 <p>From IV.39, L = 459,585 × 1,050 / 3,360 = 143,620.3125 yojanas. Carrying only 143,620 leaves 109,243 to the tip. The resulting width is ${x.carried_width.toFixed(6)}, exceeding 689 by ${(x.carried_width-689).toFixed(6)} yojanas.</p>
 <p>Mahābhāskarīya V.72–73 gives a second calculation. Subtract 3,360 × 34,377 / 459,585 from 1,050. This yields ${x.independent_width.toFixed(6)} yojanas, exactly the full-precision IV.40 ratio. Apply R / 34,377 to the full width, then halve for the radius.</p>
 ${table(['Measure','Calculated ′','Comparison','Difference ′'],x.angles.map(v=>[v.label,v.arcmin.toFixed(6),v.reading,v.delta_arcmin.toFixed(6)]))}
 <p>Differences subtract the comparison, testing the separator as minutes and seconds. That interpretation fails for the printed half-width. Both solar distances round to 33′. The lunar value rounds to 32′. Bhāskara’s independent II.18 geometry exercise uses 80 and 32 as diameters with overlap 8. This supports the scale but supplies no replacement digits.</p>
 <p>Śukla identifies F (Bombay University, catalogue 335, accession 2495) as Dayārāma’s 1863 copy. Yano describes 335 as an incomplete copy of 329 based on microfilms. Comparing both IV.40 folios is still necessary to place the discrepancy in transmission.</p>
 ${facsimile('sastri',454,'Mahābhāskarīya V.72–73')} · ${facsimile('sukla',116,'Śukla · p. cxiii')} · ${a('https://www.jstage.jst.go.jp/article/ibk1952/26/2/26_2_1046/_pdf/-char/en#page=4','Yano · manuscript report')} · ${a('https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/224','Sūryadeva · conversion')}</details>`
}
function reviewMarkup(r){
 if(!r)return ''
 const extra=r.id==='V04'?eclipseNights(r.checks.horizon)+labelTable(r.checks):r.id==='V17'?shadowWitness(r.checks.projection):r.id==='V06'?pairTable(r.checks):''
 return `<div class="decision" data-review="${r.id}"><b data-result="${r.status}">${r.id} · ${r.status}</b>
 <p>${r.decision}</p>${extra}<details class="witness"><summary>Sanskrit evidence · ${r.sources.map(s=>s.verse).filter((v,i,l)=>l.indexOf(v)===i).join(' · ')}</summary>
 ${r.base?`<p>Base transcription · <strong lang="sa-Latn">${r.base}</strong></p>`:''}
 ${r.sources.map(s=>`<p><a href="#v${s.verse}">Root ${s.verse}</a> · ${passageLink(s.verse,writer(verseById.get(s.verse)))} · lines ${s.first}–${s.last}</p><div lang="sa-Latn" class="readingLines"></div>`).join('')}
 <small>${a(studySource,'GRETIL · commentary')}${r.scan?' · '+a(r.scan,'Sūryadeva · scanned edition'):''}</small></details></div>`
}
$('commentaries').addEventListener('toggle',e=>{
 if(!e.target.open||!e.target.matches('.witness,.auditData,.eclipseEvidence'))return
 const el=e.target.closest('.decision')
 const r=reviewed.find(f=>f.review.id===el.dataset.review).review
 renderEvidence(el,r)
 log('commentary.evidence',{panel:e.target.className,review:r.id,status:r.status,sources:r.sources,checks:r.checks})
},true)
function renderEvidence(el,r){
 el.querySelectorAll('.readingLines').forEach((div,i)=>{
  const s=r.sources[i],start=verseById.get(s.verse).commentaryStart
  const source=bh[start]?.[1]
  div.textContent=source?source.split('\n').slice(s.first-start,s.last-start+1).join('\n'):'Loading Sanskrit…'
 })
}

const phases=audit.phases
const caseNotes={
 SE08157:['Gokarṇa and the Nilā estuary','Verses 70–71 report an eclipse at Gokarṇa. At the Nilā estuary the report is negative, although some suspected a change of colour at the limb. The model misses Gokarṇa by 8.96′ even at closest approach. It also gives no overlap at Aśvattha, the proxy for the estuary.','गोकर्णे ग्रहणं दृष्टं','70–71',465],
 SE08159:['Last contact before sunrise','Verse 81 gives a foot-shadow of 5½ at release. It does not state an exact observing site or a clock time. At Aśvattha the model gives a partial eclipse entirely below the horizon. Last contact is 39.34 minutes before sunrise, so this reconstruction cannot reproduce a solar shadow at release.','मोक्षकाले रवेः','81',467],
 LE08277:['Full moon and an unseen eclipse','Verse 83 records that no eclipse was seen. At closest approach the Moon clears the umbra by 27.57′. The catalogue lists a penumbral event with umbral magnitude −0.1089. The engine tests only the umbra. This is consistent with the report and leaves the early opposition unexplained by visibility alone.','नैव दृष्टं','83',467]
}
for(const r of phases.cases){
 const [title,summary]=caseNotes[r.id]
 finding('Discrepancy',r.id+' · '+title,summary,'2.31 3.25 4.33 4.34 4.37 4.38 4.41 4.42','phases','gola')
 register.at(-1).phaseCase=r
}
finding('Calculation','Parameśvara’s four positions on Kali day 1,651,700','The printed Moon and Sun yield a mean separation 76.28′ behind the engine at integer day count. The lunar apogee differs by 436.24′. The lunar equation amplifies the separation difference for all three events. The size of the unexplained part depends on the reference clock.','1.3 1.4 1.5 1.10 3.25 4.3 4.38','phases checks')
register.at(-1).angular=phases.angular
finding('Calculation','New and full moons across three centuries','The 1401–1500 controls give 2,473 early phases out of 2,473. The mean phase alone shows a similar average lead. This places the shared timing error before local parallax and contact geometry. The 401–500 comparison has the opposite average sign.','1.3 1.4 1.5 3.5 3.25 4.38','phases checks')
register.at(-1).controls=phases.controls

const mins=v=>v.toFixed(2).replace('-','−')
const phaseClock=m=>new Date(Math.round(m)*60000).toISOString().slice(11,16)
const phaseURL=y=>`https://eclipse.gsfc.nasa.gov/phase/phases${String(y).padStart(4,'0')}.html`
function phaseIntro(){
 log('commentary.phases',{source:'validation/phases.json',engine:'ABH_ROOT',units:'Julian UT, minutes and arcminutes',...phases},'warning')
 return `<p>Three phases fell outside the daylight or night interval in <a href="#commentary-issues">V04</a>. Compare new moon with new moon and full moon with full moon. The last column shows how far the catalogue’s greatest eclipse falls after or before its phase.</p>
 ${table(['Event','Julian date','Engine UT','Phase UT','Engine − phase (min)','Greatest − phase (min)'],phases.cases.map(r=>[r.id,r.date,phaseClock(r.computed_ut_min),r.reference_ut,mins(r.residual_min),mins(r.maximum_minus_phase_min)]))}
 <p>Clocks rounded to the minute. Differences use the full engine result and minute-resolution catalogue phases. The event times remain unchanged. Open each calculation for the Sanskrit evidence and residuals.</p>
 <small>External checks by Fred Espenak, NASA/GSFC · ${a(phaseURL(1401),'phases in UT')} · ${a('https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html','solar eclipses')} · ${a('https://eclipse.gsfc.nasa.gov/LEcat5/LE1401-1500.html','lunar eclipses')}</small>`
}
function circumstancesMarkup(r){
 const [,,phrase,verse,leaf]=caseNotes[r.id],p=r.proportion,lunar=r.id.startsWith('LE')
 const site=r.locations[0],boundary=lunar?'sunset on k − 1':'sunrise on k'
 return `<p>${r.date} · Kali ${fmt(r.k)} · <strong>${mins(-r.residual_min)} min early</strong> against the catalogue phase.</p>
 <details class="phaseTrace"><summary>Read the record and trace ${r.id}</summary>
 <p><span lang="sa">${phrase}</span> · ${facsimile('sastri',leaf,'Siddhāntadīpikā '+verse)}${r.id==='SE08157'?' · '+facsimile('sastri',466,'continuation')+' · '+a('https://www.geonames.org/1271064','Gokarṇa proxy'):''}</p>
 <h4>Recover the elapsed phase</h4>
 <p>At ${boundary} in the Aśvattha model, the signed longitude gap is ${mins(p.gap_arcmin)}′ after subtracting ${lunar?'180°':'0°'} and wrapping to ±180°. Bhāskara on ${passageLink('3.25','III.25')} (lines 5919–5934) applies ${passageLink('2.31','II.31')} to a past or future alignment. A positive gap here means it has already passed.</p>
 <p>First step in nāḍīs = −60 × ${mins(p.gap_arcmin)} / ${mins(p.rate_arcmin_day)} = ${p.first_nadi.toFixed(4)}. Repeating the proportion with the preceding day’s true relative motion gives a phase ${mins(-site.phase_boundary_min)} minutes before ${boundary}. It agrees with the independent bracket search and the C backend within 0.01 seconds.</p>
 <h4>Check the discs at each site</h4>
 <p>${lunar?'For the Moon, compare opposition with the rising Moon separately. No solar lambana is used.':'Someśvara on IV.38, lines 7003–7006, and '+a('https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/221','Sūryadeva')+' subtract morning lambana. The earlier local alignment follows this direction. A below-horizon alignment is a geometric extrapolation.'}</p>
 ${table(['Site','N','E','Phase − rise (min)','Local shift (min)','Offset ′','Radii sum ′','Chord² (′²)','Min gap ′'],r.locations.map(s=>[s.site,s.latitude.toFixed(4),s.east.toFixed(4),...[s.phase_rise_min,s.axis_shift_min,s.offset_arcmin,s.axis_sum_arcmin,s.chord_arcmin2,s.min_clearance_arcmin].map(mins)]))}
 <p>Rise means ${lunar?'moonrise':'sunrise'} at the geometric centre. Shift measures the change from geocentric phase to equal projected longitudes. IV.41 gives the squared half-chord as (sum of radii)² − offset² at alignment. Minimum gap is the smallest centre separation minus both radii during the search. A negative gap means overlap.</p>
 ${site.contacts.length?table(['Contact','Minutes from sunrise','Centre above horizon'],site.contacts.map(s=>[s.kind,mins(s.from_rise_min),s.above?'Yes':'No'])):''}
 <p>The Aśvattha test uses ${facsimile('sarma',29,'Grahaṇamaṇḍana 14–15')} with the fixed engine meridian. Observer coordinates are proxies. Changing a site changes the horizon and local overlap. It cannot change geocentric phase.</p></details>`
}
function angularMarkup(x){
 return `<details class="phaseTrace"><summary>Compare four Sanskrit readings and all 13 angular residuals</summary>
 <p>${facsimile('sastri',467,'Siddhāntadīpikā 87–89')} · ${facsimile('sastri',468,'90–95')} · ${facsimile('sastri2',470,'Second scan')}</p>
 <p>The printed <span lang="sa">तिथिभिः</span> gives 15′ in Aries. Read <span lang="sa">घटस्थस्य</span> as Aquarius for the Moon and <span lang="sa">कर्कटे</span> as Cancer for the apogee. The ${a('https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/ocr/1621529/55','online English rendering')} instead gives Libra and Capricorn. The node is in Leo. Verses 87 and 91–93 relate these positions to observations and corrections. They are not independent observations of four bodies.</p>
 ${table(['Mean track','Printed °','Engine °','Difference ′','At sunrise ′'],x.tracks.map(t=>[t.name,t.printed_deg.toFixed(5),t.mean_deg.toFixed(5),mins(t.gap_min),mins(t.rise_gap_min)]))}
 <p>Difference means engine minus print at integer day k. The last column repeats the comparison at model sunrise at Aśvattha. The transmitted figures never enter the engine.</p>
 <h4>Why these three phases?</h4>
 <p>At catalogue phase, all three have a lunar anomaly A within 43° of the apogee. For the lunar equation −asin(q sin A), q = 31.5/360 from I.10. Its sensitivity to the apogee is s = q cos A / √(1 − q² sin² A). This first-order diagnostic uses the jyā table. The node affects latitude, so it is excluded from the longitude estimate.</p>
 <p>Mean term = Moon difference − Sun difference. Apogee term = s × (apogee difference − Moon difference). Remainder = engine phase gap at catalogue time − both terms. The last column repeats the estimate using the sunrise comparison. All but A are in arcminutes.</p>
 ${table(['Event','A °','Gap','Mean','Apogee','Remainder','Sunrise remainder'],x.rows.map(v=>[caseNotes[v.id]?'<strong>'+v.id+'</strong>':v.id,...[v.angle_deg,v.gap,v.mean,v.apsis,v.remainder,v.rise_remainder].map(mins)]))}
 <p>This tests the scale of the differences. It assumes the reference-day differences persist, neglects higher orders and the small solar equation response, and cannot establish a unique cause or correct any event time.</p></details>`
}
function controlMarkup(rows){
 return `<details class="phaseTrace"><summary>Compare all 7,420 phases by century</summary>
 <p>From I.3–5 the mean lunation is 1,577,917,500 / (57,753,336 − 4,320,000) days. Bracket true alignment within one day of each mean alignment. The two averages compare mean and true engine phases separately with Fred Espenak’s NASA/GSFC UT predictions. Positive means late. The clock and epoch are fixed throughout.</p>
 ${table(['Years CE','Phase','Count','Mean Δ min','True Δ min','Early'],rows.map(v=>[a(phaseURL(v.first),v.first+'–'+(v.first+99)),v.target?'Full':'New',v.count,mins(v.mean_min),mins(v.corrected_min),v.early]))}
 <p>These are calculated controls. Ancient UT depends on uncertain ΔT. No extra ΔT is subtracted from the phase tables. Catalogue eclipse maxima are converted separately from dynamical time. ${a(repo+'phase_audit.py','Reproduce the audit')}</p></details>`
}
function phaseMarkup(f){
 return f.phaseCase?circumstancesMarkup(f.phaseCase):f.angular?angularMarkup(f.angular):f.controls?controlMarkup(f.controls):''
}

$('commentaries').addEventListener('toggle',e=>{
 if(e.target.open&&e.target.matches('.phaseTrace')){
  const title=e.target.closest('.studyCard').querySelector('h3').textContent
  const entry=register.find(f=>f.title===title)
  log('commentary.phaseTrace',{title,verses:entry.refs,record:entry.phaseCase||entry.angular||entry.controls})
 }
},true)
const studyNotes=r=>register.filter(f=>f.refs.includes(r.id))
const noteMarkup=f=>`<div class="studyCard"><b>${f.kind}${f.basis?' · '+f.basis:''}</b><h3>${f.title}</h3><p>${f.summary}</p>${f.source?a(f.source.url,f.source.label):''}${phaseMarkup(f)}${reviewMarkup(f.review)}<div class="citations">${refsFor(f.refs)}${f.related?`<a href="#${f.related}">${routeName(f.related)} →</a>`:''}</div></div>`
const combinedAudit=audit.combined
const combinedLabel=k=>k.replace('eccentric_complement','Eccentric (complement)').replace(/^eccentric/,'Eccentric (literal)').replace(/^direct/,'Direct').replaceAll('/',' / ')
finding('Calculation','Five-area combined loop with unchanged kernels','24 combinations regenerate all 49 phase roots: 1,176 classifications, followed by reference-only comparison. Twelve refined combinations all give 39 matches, four misses, two extras and four wrong types. The remaining twelve are convergence controls.','1.3 1.4 1.8 3.21 4.33 4.34 4.41 4.42 4.48','combined','commentary-combined')
finding('Calculation','Independent rational pāta and node–Sun closure','Across 531 clocks the independently reduced node and node relative to mean Sun agree within 5.69 × 10⁻¹⁴° and 8.53 × 10⁻¹⁴°. No reset is warranted by the arithmetic.','1.3 1.4 1.5 4.2 4.3','combined','commentary-combined')
finding('Discrepancy','Latitude RMS from Kali through the 499 CE window','Native latitude RMS errors are 65.064′ at Kali, 29.535′ in the 499 CE window and 42.736′ in 2026. The sampled node relative to the true Sun changes from −24.291° to +9.476°. Even after reference node and elongation are substituted diagnostically, roughly 28–29′ RMS remains because the fixed inclination differs.','1.4 1.5 1.8 4.2 4.3 4.34','combined','commentary-combined')
finding('Calculation','Bhāskara’s explicit eccentric karṇa procedure','III.21 repeats the offset and hypotenuse until agreement, then divides R × bhujajyā by the refined karṇa. The independently implemented convergent iteration reproduces the existing karṇa at 531 clocks. Maximum closure is 2.60 × 10⁻¹¹ jyā units for Sun and 6.96 × 10⁻¹¹ for Moon.','1.10 3.17 3.18 3.19 3.21 3.25','combined','commentary-combined')
finding('Discrepancy','Literal inverse bhujajyā near quadrature','The eccentric construction moves phase by up to 95.753 minutes with literal tabular inverse bhujajyā. Complementary inversion of the same triangle reduces the maximum phase difference to 3.412 minutes, avoiding the unstable inverse near the radius. Neither changes a classification. This is numerical equivalence, not another astronomy formula.','1.12 3.17 3.19 3.21','combined','commentary-combined')
finding('Discrepancy','A tempting but invalid March 2026 improvement','Stopping the eccentric karṇa at its first pass makes the March 3 2026 partial eclipse total in four unrefined controls. Bhāskara requires repetition until agreement (yāvat aviśeṣaḥ); upon convergence the interior gap returns positive. The shortcut is explicitly rejected.','3.21 3.25 4.40 4.41 4.42','combined','commentary-combined')
finding('Calculation','Distance ratio and shadow closure','I.6 and II.10 derive mean orbital radii in yojanas. IV.39–40 cone and algebraic shadow width agree within 2.28 × 10⁻¹³ yojanas over 531 clocks. Native Sun/Moon distance ratio in the final window is 12.112–15.041 versus reference 367.280–422.001. Changing the yojana unit cannot change this dimensionless ratio.','1.6 1.7 2.10 3.25 4.39 4.40','combined','commentary-combined')
finding('Discrepancy','Bhujāntara is a clock conversion, not a Kali reset','Bhāskara III.25 describes the solar-equation time correction. At day zero it shifts mean sunrise by +8.404 minutes; full spherical sunrise is +7.674 minutes. Obliquity and the clock convention matter. The epoch stays frozen and the conversion is not applied twice.','1.4 3.25 4.23 4.24 4.25','combined','commentary-combined')
finding('Calculation','Native daylight witnesses and iterative contacts','IV.33–34 and IV.38 specify signed lambana, nati and repeated timing. All 48 independently generated daylight witnesses confirm the native candidate type. 168 contact iterations converge with gaps below 1.52 × 10⁻⁷′; 24 nonexistent inner contacts produce imaginary chords. Both false positives have witness covered fractions above the one-eighth convention.','4.33 4.34 4.38 4.41 4.42 4.47','combined','commentary-combined')
finding('Discrepancy','IV.48 half-duration inverse depends on middle clock','Synthetic continuously varying lunar contact times recover the correct quadrant when middle means true phase; each separate half gives a node error of about 0.84–0.96°. At the March 2026 closest-gap clock the half-order test selects another quadrant, yielding a ~169° error. The constant-speed synthetic chord identity still closes.','4.38 4.41 4.42 4.48','combined','commentary-combined')
finding('Discrepancy','Meridian-shadow inverse is coordinate-sensitive','Someśvara IV.48 also gives a meridian declination-difference method. Synthetic native declinations at the 49 phases differ from ecliptic latitude by up to 19.548′ (RMS 9.211′). A meridian declination difference is not in general an exact ecliptic latitude.','4.3 4.32 4.48','combined','commentary-combined')
finding('Discrepancy','The observational inverse does not supply a frozen forward correction','The March 2025 reference duration yields a negative native radicand. Of the three remaining proxy inversions, all 64 quadrant combinations have nonzero spread: minimum 0.720420° in their required constant node offsets. The procedure derives a count from observations; no modern offset or revolution count is adopted.','1.4 1.5 4.41 4.48','combined','commentary-combined')
finding('Discrepancy','All ten outcomes persist across the converged source rules','The finite loop tests every listed combination, without fitting or selecting reference angles. The older reference-only centre and differential parallax sensitivity accounts for all ten, but it cannot be called a frozen prediction. All four numerical type disagreements and six occurrence disagreements remain.','1.4 1.7 1.8 3.21 4.33 4.34 4.39 4.40 4.41 4.42 4.48','combined','commentary-combined')
for(const r of combinedAudit.cases){
 finding('Discrepancy',r.date+' · '+r.id+' · combined case bounds',
 'Every refined profile gives '+pataKind(r.accepted_types[0])+'; expected '+pataKind(r.expected)+'. Exterior gaps '+signed(r.exterior_range[0],3)+'′ to '+signed(r.exterior_range[1],3)+'′; interior gaps '+signed(r.interior_range[0],3)+'′ to '+signed(r.interior_range[1],3)+'′. The finite numerical bounds do not cross the relevant classification threshold.',
 r.body==='SE'?'1.4 1.7 1.8 3.21 4.3 4.33 4.34 4.41 4.42 4.47':'1.4 1.7 1.8 3.21 4.3 4.39 4.40 4.41 4.42 4.48','combined','commentary-combined')
}
function combinedPanel(){
 const d=combinedAudit
 const year=x=>x<1?(1-x)+' BCE':x+' CE'
 return '<div class="box"><b>Frozen ABH_ROOT · full five-area loop</b><h3>Combined source-rule investigation</h3>'+
 '<div class="grid"><div class="box"><small>Phase classifications</small><h3>'+fmt(d.classifications)+'</h3><p>'+d.native_profiles+' combinations × '+d.phases+' phases</p></div><div class="box"><small>Refined interpretations</small><h3>'+d.source_profiles+'</h3><p>All converge; 10 discrepancies remain</p></div><div class="box"><small>Native daylight witnesses</small><h3>'+d.local_count+'</h3><p>Signed lambana and avanati</p></div><div class="box"><small>Historical reference clocks</small><h3>'+d.reference_samples+'</h3><p>Used only after native calculations</p></div></div>'+
 '<h3>Five areas</h3>'+table(['Area','Result'],[['Vikṣepa','4½°; inverse and direct forms checked'],['Pāta–Sun','Independent rational closure; historical relative drift retained'],['Manda-karṇa','Refine III.21 until no difference; first-pass shortcut rejected'],['Local parallax','48 witnesses; iterative phase and chord contacts'],['IV.48','Observed durations or shadows derive node; no independent frozen forward correction']])+
 '<h3>Profile comparison</h3><div class="tools"><label>Interpretation <select id="combinedMode">'+Object.entries(d.profiles).map(([k,v])=>'<option value="'+k+'">'+combinedLabel(k)+(v.accepted?'':' (control)')+'</option>').join('')+'</select></label></div><div id="combinedProfile"></div><div id="combinedCases"></div><div id="combinedTrace" class="box" aria-live="polite"></div>'+
 '<details class="box"><summary>Historical latitude residuals · 29 windows</summary>'+table(['Epoch','Node–Sun °','Latitude RMS ′','After reference elongation ′','After reference node too ′'],d.windows.map(r=>[year(r.year),signed(r.node_sun,3),fx(r.beta_rms_arcmin,3),fx(r.beta_after_phase_rms_arcmin,3),fx(r.beta_after_node_rms_arcmin,3)]))+
 '<p>Ordered diagnostic sensitivities only, not values inserted into a profile.</p></details>'+
 '<details class="box"><summary>IV.48 · observational constraints</summary><p>Signed observations plus both half-durations choose the quadrant. The fixed-count propagation requires identical offsets across epochs; 64 combinations have a minimum spread of '+fx(d.reference_inverse.min_triple_offset_spread_deg,6)+'°. No unique reset is established.</p>'+
 table(['Reference case','Radicand ′²','Possible offsets °'],d.reference_inverse.constraints.map(r=>[r.id,signed(r.radicand,3),r.choices.length?r.choices.map(x=>signed(x.offset_deg,3)).join(', '):'No real solution']))+
 '<p>The synthetic meridian difference is not exactly ecliptic latitude; its maximum error is '+fx(d.noon_inverse.max_deviation_arcmin,3)+'′. Reference durations are diagnostic only.</p></details>'+
 '<details class="box"><summary>Original rules, audit and limitations</summary><p>'+refsFor(['1.3','1.4','1.5','1.6','1.7','1.8','1.10','1.12','2.10','3.21','3.25','4.3','4.33','4.34','4.38','4.39','4.40','4.41','4.42','4.47','4.48'])+'</p>'+
 '<p lang="sa-Latn">yāvat aviśeṣaḥ</p><p>Bhāskara III.21 calls for repetition until agreement. Someśvara IV.34 similarly iterates contact times. Inverse jyā of complementary sides evaluates the same eccentric triangle; the unrefined control is not a forecast.</p>'+
 '<p>'+a(repo+'docs/COMBINED.md','Full five-area report')+' · '+a(repo+'combined_audit.py','Executable loop')+' · '+a(repo+'validation/combined.json','All reviewed results')+' · '+a(recent.sources.LE,'NASA lunar catalogue')+' · '+a(recent.sources.SE,'NASA solar catalogue')+'</p>'+
 '<p>No exhaustive manuscript collation or full eclipse-path calculation is claimed. No modern angles, constants, fitted rates or epoch adjustments entered the prediction path.</p></details></div>'
}
function initCombined(){
 const d=combinedAudit
 let i=0
 function trace(){
  const mode=$('combinedMode').value,r=d.cases[i],v=r.profiles[mode],w=d.local.find(x=>x.k===r.k&&x.mode===mode)
  $('combinedTrace').innerHTML='<h3>'+r.date+' · '+r.id+'</h3><p>Expected '+pataKind(r.expected)+'; '+pataKind(v.kind)+' in selected interpretation. Refined profile range: '+signed(r.exterior_range[0],3)+'′ to '+signed(r.exterior_range[1],3)+'′ exterior, '+signed(r.interior_range[0],3)+'′ to '+signed(r.interior_range[1],3)+'′ interior.</p>'+
  table(['Native calculation','Value'],[['Phase UT',utcLabel(v.phase_ut)],['Exterior gap',signed(v.outer_gap,6)+'′'],['Interior gap',signed(v.inner_gap,6)+'′'],['Interpretation',combinedLabel(mode)]])+
  (w?'<h4>Native geographic witness</h4><p>Latitude '+fx(w.native_site[0],5)+'°, east '+fx(w.native_site[1],5)+'°; daylight; covered fraction '+fx(w.witness_covered_fraction,4)+'. Phase iteration '+w.phase_status+' after '+w.phase_steps+' steps.</p>'+table(['Contact','Status','Iterations','Chord gap ′'],Object.entries(w.contacts).map(([k,x])=>[k,x.status,x.iterations,x.gap_arcmin==null?'—':signed(x.gap_arcmin,8)])):'')
  log('commentary.combinedCase',{mode,record:r,witness:w||null})
 }
 function draw(){
  const mode=$('combinedMode').value,v=d.profiles[mode]
  $('combinedProfile').innerHTML='<p><b>'+(v.accepted?'Refined source-rule evaluation':'Rejected convergence control')+'</b> · maximum phase shift '+fx(v.max_phase_shift_min,3)+' min</p>'+table(['Match','Miss','Extra','Wrong type','Uncertain'],[[v.counts.match,v.counts.miss,v.counts.extra,v.counts.type,v.counts.uncertain]])
  $('combinedCases').innerHTML=table(['Case','Expected','Selected kind','Exterior gap ′','Interior gap ′'],d.cases.map((r,i)=>['<button class="link combinedCase" data-i="'+i+'">'+r.date+' · '+r.id+'</button>',pataKind(r.expected),pataKind(r.profiles[mode].kind),signed(r.profiles[mode].outer_gap,3),signed(r.profiles[mode].inner_gap,3)]))
  all('.combinedCase').forEach(b=>b.onclick=()=>{i=+b.dataset.i;trace();$('combinedTrace').scrollIntoView({block:'start'})})
  trace();log('commentary.combinedMode',{mode,counts:v.counts,accepted:v.accepted})
 }
 $('combinedMode').onchange=draw;draw()
 log('commentary.combinedAudit',{profiles:d.native_profiles,classifications:d.classifications,local:d.local_count,bestNativeMatches:d.best_native_matches})
}

const intersectionAudit=audit.intersection
const intervalText=b=>b.length?b.map(x=>'['+signed(x[0],6)+'°, '+signed(x[1],6)+'°]').join(' or '):'No interval'
finding('Calculation','Three independent alignments, not one observed contact','IV.37–38 separates obscuration and the middle of an eclipse. Solve true Sun–Moon conjunction/opposition, the Moon crossing the nearest pāta, and the solar (or antisolar) axis crossing the same moving pāta independently. All 49 native phases and all 98 node crossings close numerically.','1.3 1.4 4.2 4.3 4.37 4.38','intersection','commentary-intersection')
finding('Calculation','Shadow cone–sphere intersection without surface observation','IV.39–44 supplies the similar-triangle shadow construction and exterior/interior contact chords. Extend its straight cone geometry to both obscuring bodies, testing solid cones against spheres rather than local observers. The solar use is a geometric derivation, not another transmitted solar rule.','1.6 1.7 4.37 4.39 4.40 4.41 4.42 4.43 4.44','intersection','commentary-intersection')
finding('Discrepancy','All ten discrepancies survive removal of observer geometry','Both latitude readings independently reproduce the same 49 outcomes: 39 matches, four missed eclipses, two extra eclipses and four wrong types. No local parallax correction, coordinates, horizon, daylight, or native constant is used to change an outcome.','1.4 1.8 4.3 4.34 4.37 4.39 4.40 4.41 4.42','intersection','commentary-intersection')
finding('Calculation','Reverse the latitude and node constraints','Someśvara IV.34 gives the direct 4½ × jyā/R reading; IV.48 inverses the same latitude relation. Solving the tangent boundaries at exact native syzygy identifies both allowed node branches, with native distances held fixed. Tangencies are limiting values only.','1.8 4.3 4.34 4.41 4.42 4.48','intersection','commentary-intersection')
finding('Discrepancy','Ten classification constraints share a westward interval','Inverse-jyā reading: '+intervalText(intersectionAudit.common_shift_constraints.inverse.ten_cases)+'. Direct: '+intervalText(intersectionAudit.common_shift_constraints.linear.ten_cases)+'. These are inverse requirements, NOT applied offsets. No interval includes the frozen zero; no source establishes a reset.','1.3 1.4 4.3 4.34 4.48','intersection','commentary-intersection')
finding('Discrepancy','The independent 39 no-eclipse controls tighten the band','At exact native phase the 49 classification inequalities narrow inverse-jyā to '+intervalText(intersectionAudit.common_shift_constraints.inverse.all_phases)+' and direct to '+intervalText(intersectionAudit.common_shift_constraints.linear.all_phases)+'. The limiting intervals do not overlap across the two readings. They constrain types only, not dates or durations; never adopt a fitted offset.','1.3 1.4 1.8 4.3 4.34 4.48','intersection','commentary-intersection')
finding('Discrepancy','Reverse manda at the reference phase clock','Keep the native Sun and enforce conjunction/opposition algebraically for a diagnostic. Four clocks require a lunar manda outside the frozen 5.019392° maximum. The other six admit two anomalies each, neither at the native mandocca. Only one of the twelve candidate geometries has the expected eclipse type with frozen pāta.','1.10 1.12 3.17 3.21 3.25 4.38 4.48','intersection','commentary-intersection')
finding('Discrepancy','March 2026 nearly touches the totality boundary','LE09708 misses full umbral containment by only 0.896 yojana at closest approach. Its exact phase is outside the required latitude band; changing the clock or forcing another apsis would be a counterfactual, not a validated native prediction.','1.7 1.8 3.21 4.38 4.39 4.40 4.41 4.42','intersection','commentary-intersection')
for(const r of intersectionAudit.cases){
 const v=r.models.inverse, n=r.nodes, z=r.reverse.inverse
 finding('Discrepancy',r.date+' · '+r.id+' · intersection constraints',
 'Expected '+pataKind(r.expected)+'; native '+pataKind(v.refined.kind)+'. Nearest pāta '+signed(n.offset,4)+'°, lunar latitude '+signed(v.at_phase.beta*60,2)+'′. Moon crosses the same pāta '+signed(n.lunar_crossing.hours_from_phase,2)+' h from phase; solar axis '+signed(n.solar_axis_crossing.hours_from_phase/24,2)+' d. Required node displacement set: '+intervalText(z.allowed_shifts_deg)+'. Nothing is substituted into the forward engine.',
 r.body==='SE'?'1.4 1.6 1.7 1.8 4.3 4.34 4.37 4.39 4.41 4.42 4.48':'1.4 1.6 1.7 1.8 3.21 4.3 4.38 4.39 4.40 4.41 4.42 4.48','intersection','commentary-intersection')
}
function intersectionPanel(){
 const d=intersectionAudit
 return '<div class="box"><b>ABH_ROOT · observer-free reverse audit</b><h3>Sun–Moon–pāta intersections</h3><p>No Earth observer, local parallax, horizon or visibility. Solar shadow intersection uses only the geometric Earth sphere; the Earth-centre disc result is separately reported. Lunar intersection uses the Earth shadow and Moon sphere.</p>'+
 '<div class="grid"><div class="box"><small>Native phases</small><h3>49</h3><p>98 independent node crossing roots</p></div><div class="box"><small>Classification tests</small><h3>98</h3><p>Two latitude readings</p></div><div class="box"><small>Discrepancies</small><h3>10</h3><p>Zero constants changed</p></div></div>'+
 '<h3>Inverse constraints, never applied</h3>'+table(['Latitude reading','10 cases · required shift','All 49 phases · required shift'],Object.entries(d.common_shift_constraints).map(([k,x])=>[k,intervalText(x.ten_cases),intervalText(x.all_phases)]))+
 '<p>Intervals at exact native syzygy with frozen distances; endpoints are limiting tangencies. The 49-phase intervals are disjoint for the two readings. This is not a correction, epoch fit, or prediction of the reference dates.</p>'+
 '<div class="tools"><label>Latitude reading <select id="intersectionMode"><option value="inverse">Inverse jyā</option><option value="linear">Direct jyā (Someśvara)</option></select></label></div><div id="intersectionCases"></div><div id="intersectionTrace" class="box" aria-live="polite"></div>'+
 '<details class="box"><summary>All 49 phases · control set</summary>'+table(['Native phase UT','Body','Expected','Native cone (inverse / direct)','Centre discs (inverse / direct)'],d.rows.map(r=>[utcLabel(r.phase_ut),r.body,pataKind(r.expected),pataKind(r.types.inverse)+' / '+pataKind(r.types.linear),pataKind(r.central_discs.inverse)+' / '+pataKind(r.central_discs.linear)]))+'</details>'+
 '<details class="box"><summary>Original Sanskrit rules, derivations and audit</summary><p>'+refsFor(['1.3','1.4','1.6','1.7','1.8','1.10','1.12','2.10','3.21','3.25','4.2','4.3','4.34','4.37','4.38','4.39','4.40','4.41','4.42','4.43','4.44','4.48'])+'</p><p>IV.39–40: straight shadow triangle; IV.41–42: contact boundaries; IV.48: inverse jyā. Read the actual original and commentary in the linked passages. The solar cone is a labelled geometric extension; not a newly attributed historical rule. The classification reference enters only after 49 native computations. “Both” means intersections with umbra and antumbra, not a computed hybrid track.</p><p>'+a(repo+'docs/INTERSECTIONS.md','Full calculation and source decisions')+' · '+a(repo+'intersection_audit.py','Reproducible audit')+' · '+a(repo+'validation/intersection.json','Reviewed data')+' · '+a(recent.sources.SE,'NASA solar catalogue')+' · '+a(recent.sources.LE,'NASA lunar catalogue')+'</p></details></div>'
}
function initIntersection(){
 const d=intersectionAudit;let i=0
 function trace(){
  const mode=$('intersectionMode').value,r=d.cases[i],v=r.models[mode],n=r.nodes,p=v.at_phase,z=r.reverse[mode],f=r.reference_clock_inverse[mode]
  $('intersectionTrace').innerHTML='<h3>'+r.date+' · '+r.id+'</h3><p>Expected '+pataKind(r.expected)+'; native '+pataKind(v.refined.kind)+'.</p>'+
  table(['Native quantity','Value'],[['True phase UT',utcLabel(r.phase_ut)],['True Sun / Moon / pāta',fx(p.sun,6)+'° / '+fx(p.moon,6)+'° / '+fx(p.node,6)+'°'],['Node branch / signed offset',n.branch+' / '+signed(n.offset,6)+'°'],['Lunar latitude',signed(p.beta*60,4)+'′'],['Moon crosses node',utcLabel(n.lunar_crossing.ut)+' ('+signed(n.lunar_crossing.hours_from_phase,2)+' h)'],['Solar axis crosses same node',utcLabel(n.solar_axis_crossing.ut)+' ('+signed(n.solar_axis_crossing.hours_from_phase/24,2)+' d)'],['Sun / Moon distance ratio',fx(p.distance_ratio,6)],['Disc classification at Earth centre',pataKind(p.centre_disc_kind)]])+
  '<h4>Closest cone margins (yojanas)</h4>'+table(['Boundary','Gap','Minimum UT'],Object.entries(v.refined.minima).map(([k,x])=>[k,signed(x.gap,6),utcLabel(x.ut)]))+
  '<h4>Reverse latitude bands at exact phase</h4>'+table(['Type','Absolute latitude ′','Absolute node arc °'],v.bands.intervals.map(x=>[pataKind(x.kind),fx(x.beta_min_arcmin,4)+' – '+fx(x.beta_max_arcmin,4),fx(x.arg_min_deg,4)+' – '+fx(x.arg_max_deg,4)]))+
  '<p><b>Required node displacement set:</b> '+intervalText(z.allowed_shifts_deg)+'. No offset is applied.</p>'+
  '<h4>Reference clock only · inverse manda</h4><p>Reference phase '+utcLabel(r.reference_phase)+' UT; native clock error '+signed(r.phase_error_minutes,2)+' min. Required correction '+signed(f.required_manda_deg,6)+'° versus native '+signed(f.actual_manda_deg,6)+'°; maximum ±'+fx(f.manda_limit_deg,6)+'°.</p>'+
  (f.candidates.length?table(['Required anomaly °','Required apsis °','Apsis difference °','Moon distance (yoj.)','Type at frozen pāta'],f.candidates.map(x=>[fx(x.anomaly_deg,6),fx(x.required_apsis_deg,6),signed(x.apsis_difference_deg,6),fx(x.moon_distance,3),pataKind(x.kind)])):'<p><b>No real manda solution with the native epicycle.</b></p>')+'<p>These counterfactual inversions are never fed back into the engine.</p>'
  log('commentary.intersectionCase',{mode,record:r})
 }
 function draw(){
  const mode=$('intersectionMode').value
  $('intersectionCases').innerHTML=table(['Case','Expected','Native','Node arc °','Latitude ′'],d.cases.map((r,i)=>['<button class="link intersectionCase" data-i="'+i+'">'+r.date+' · '+r.id+'</button>',pataKind(r.expected),pataKind(r.models[mode].refined.kind),signed(r.nodes.offset,4),signed(r.models[mode].at_phase.beta*60,2)]))
  all('.intersectionCase').forEach(b=>b.onclick=()=>{i=+b.dataset.i;trace();$('intersectionTrace').scrollIntoView({block:'start'})})
  trace();log('commentary.intersectionMode',{mode,counts:d.counts[mode],constraints:d.common_shift_constraints[mode]})
 }
 $('intersectionMode').onchange=draw;draw()
 log('commentary.intersectionAudit',{phaseCount:d.phase_count,caseCount:d.case_count,noObserver:d.no_observer,freeze:d.freeze})
}

const solarPattern=audit.pattern
const fmtTypes=x=>x.length?x.map(pataKind).join(' / '):'No allowable type'
finding('Calculation','Total versus annular from the diameter ratio','I.7 gives Sun 4410 and Moon 315 yojanas, so equal apparent diameters at the central axis require Sun/Moon distance ratio 14. IV.39–40 similar triangles locate the shadow apex relative to the Earth sphere. Above +525 yojanas is total potential; below −525 is annular potential. The solar cone is a labelled geometric extension, not a new historical formula.','1.6 1.7 2.10 3.21 4.37 4.38 4.39 4.40','solarpattern','commentary-solarpattern')
finding('Pattern','Six lunations nearly switch node and distance regime','I.3–5 give synodic 29.530582 d, draconic 27.212248 d and anomalistic 27.554602 d. Six mean synodic months advance the anomaly 154.896691° and the node argument 184.020106° modulo 360°. The 2025–26 reference solar seasons are separated by 6, 5, 6 lunations. Alternation is not guaranteed.','1.3 1.4 1.5 1.10 4.3 4.38','solarpattern','commentary-solarpattern')
finding('Pattern','Both 2026 solar central types have the correct native distance regime','February 2026 is annular potential and August is total potential at zero latitude; both native eclipses miss because the shadow fails to reach the sphere. March and September 2025 are total and annular potential respectively, not actual total/annular reference eclipses. Both are reported partial.','1.7 1.8 4.3 4.34 4.38 4.39 4.40 4.41 4.42','solarpattern','commentary-solarpattern')
finding('Calculation','Independent rational reduction and refined triangle reproduce the original counts','The 49 independent source phases reconstruct 232226 retrograde pāta and 488219 prograde apsis revolutions with both signed latitude readings. Synthetic latitude and trend restore the node; synthetic karṇa distinguishes the two manda branches. This is a closure check, not independent historical measurement. The closed-form positive root evaluates Bhāskara III.21’s same triangle.','1.3 1.4 1.5 1.10 1.12 3.21 4.3 4.34 4.48','solarpattern','commentary-solarpattern')
finding('Discrepancy','No native type changes after independent calculation','The independent rational-count jyā reduction and positive-root karṇa reproduce all 49 original native classifications, 39 matches and ten disagreements. All native calculations precede reference inputs. The inverse count procedure therefore supplies no nonzero offset on its own.','1.3 1.4 1.12 3.21 4.3 4.38 4.48','solarpattern','commentary-solarpattern')
finding('Calculation','2025-only inverse band transfers to 2026','Propagate the entire 2025 classification-conditioned node set, without choosing a value, to all 25 native 2026 phases. Both jyā readings force 22 expected categories and allow three more without forcing them; none excluded. This is a label-conditioned exact-phase set result, not an independent eclipse forecast.','1.4 1.8 4.3 4.34 4.38 4.41 4.42 4.48','solarpattern','commentary-solarpattern')
finding('Calculation','Nine of ten leave-one-case-out categories are forced','Omit each discrepancy label in turn and intersect the other 48 exact-phase type constraints. Nine expected categories are forced by those labels; February 2026 permits annular or partial. The all-49 sets for the two latitude readings remain disjoint. Zero remains excluded. No offset is applied.','1.4 1.8 4.34 4.41 4.42 4.48','solarpattern','commentary-solarpattern')
finding('Discrepancy','Four discrepancy clocks outside the lunar epicycle bound','IV.48 explains measuring lunar manda and apsis. I.10 fixes the epicycle at 31½°; the native direct equation cannot exceed 5.019392°. Four of the ten and fourteen of all 49 reference phase clocks require more, even over a conservative entire ±30 s rounding interval. Lower bounds on epicycle circumference are diagnostic only.','1.10 1.12 3.21 3.25 4.38 4.48','solarpattern','commentary-solarpattern')
finding('Discrepancy','No common apsis initialization for the six feasible clocks','Retain both possible anomalies and conservative rounded-clock apsis intervals. The six feasible discrepancy clocks have no common apsis displacement. With individually free branches a node interval can satisfy the types, but the shared apsis requirement fails. No branch or interval is used in the forward engine.','1.4 1.10 1.12 3.21 4.3 4.48','solarpattern','commentary-solarpattern')
finding('Discrepancy','The node requirement is not a common clock correction','At the frozen pāta rate −0.052982086°/day, the all-phase inverse set corresponds to about 183.55–183.96 days of displacement in the node clock alone. Phase-clock discrepancies are hours, not months. This dimensional check does not authorize an epoch shift.','1.3 1.4 1.5 3.25 4.38 4.48','solarpattern','commentary-solarpattern')
for(const r of solarPattern.cases){
 const v=r.clock_inverse, loo=solarPattern.profiles.inverse.leave_one_out.find(x=>x.case===r.id)
 finding('Discrepancy',r.date+' · '+r.id+' · joint inverse',
 'Native '+pataKind(r.models.inverse.native_type)+'; expected '+pataKind(r.expected)+'. '+(r.size?'Central-axis potential '+pataKind(r.size.central_type)+'; apex '+signed(r.size.apex_from_earth_centre,3)+' yojanas. ':'')+'Reference clock requires lunar manda '+signed(v.required_manda,6)+'°; '+(v.candidates.length?'both anomaly branches retained, no branch selected.':'no real solution even with phase rounding.')+' Other 48 labels permit '+fmtTypes(loo.possible_types)+'. No constants, node or apsis values were changed.',
 '1.3 1.4 1.7 1.8 1.10 1.12 3.21 4.3 4.38 4.39 4.40 4.41 4.42 4.48','solarpattern','commentary-solarpattern')
}
function solarPatternPanel(){
 const d=solarPattern
 return '<div class="box"><b>ABH_ROOT · original counts · no observer</b><h3>Total, annular and partial solar pattern</h3>'+
 '<div class="grid"><div class="box"><small>Sun / Moon diameter threshold</small><h3>14</h3><p>I.7: 4410 / 315</p></div><div class="box"><small>Independent native phases</small><h3>49</h3><p>Original counts recovered</p></div><div class="box"><small>Held-out 2026 categories</small><h3>22 / 25</h3><p>Forced by 2025 labels; 3 possible</p></div></div>'+
 '<p>Central potential tests the shadow at zero latitude; actual type additionally requires proximity to the node. “Both” indicates hypothetical intersection of umbra and antumbra, not a computed hybrid path.</p>'+
 table(['Date / case','Reference type','Native central potential','Distance ratio S/M','Axial apex (yoj.)','Native actual'],d.solar_pattern.map(r=>[r.date+' · '+r.id,pataKind(r.expected),pataKind(r.central_type),fx(r.distance_ratio,6),signed(r.apex_from_earth_centre,3),pataKind(r.native)]))+
 '<h3>Source-only recurrence</h3>'+table(['Period','Native days'],[['Synodic',fx(d.cycles.synodic,9)],['Draconic',fx(d.cycles.draconic,9)],['Anomalistic',fx(d.cycles.anomalistic,9)],['Eclipse year',fx(d.cycles.eclipse_year,9)]])+
 table(['Mean lunations','Days','Anomaly advance °','Node argument advance °'],d.cycles.steps.map(r=>[r.lunations,fx(r.days,6),fx(r.anomaly_advance_deg,6),fx(r.node_argument_advance_deg,6)]))+
 '<h3>Reverse constraint loop</h3><p>Reference types constrain a set at native exact syzygy; zero is not in the common set. No value is selected or applied. The reference clock inversion is a separate test.</p>'+
 table(['Reading','2025 labels only','All 49 phases','Common apsis shift at 6 feasible reference clocks'],Object.entries(d.profiles).map(([k,r])=>[k,intervalText(r.train_2025),intervalText(r.all_set),intervalText(r.shared_apsis_shift)]))+
 '<div class="tools"><label>Latitude reading <select id="solarPatternMode"><option value="inverse">Inverse jyā</option><option value="linear">Direct jyā (Someśvara)</option></select></label></div><div id="solarPatternCases"></div><div class="box" id="solarPatternTrace" aria-live="polite"></div>'+
 '<details class="box"><summary>Held-out 2026 · all 25 phases</summary><div id="solarPatternHeld"></div></details>'+
 '<details class="box"><summary>Chronological constraint loop · 49 phases</summary><div id="solarPatternSteps"></div></details>'+
 '<details class="box"><summary>Original Sanskrit and methods</summary><p>'+refsFor(['1.3','1.4','1.5','1.6','1.7','1.8','1.10','1.12','2.10','3.21','3.25','4.3','4.34','4.37','4.38','4.39','4.40','4.41','4.42','4.48'])+'</p><p>IV.48 explicitly gives measurement procedures for mandocca and pāta. Synthetic source closure is not an independent measurement. Geometry, clock rounding, inverse solution sets and the frozen forward result are reported separately.</p><p>'+a(repo+'docs/SOLAR_PATTERN.md','Full derivation and source decisions')+' · '+a(repo+'pattern_audit.py','Executable loop')+' · '+a(repo+'validation/pattern.json','Reviewed data')+' · '+a(recent.sources.PH,'NASA reference phase clocks')+'</p></details></div>'
}
function initSolarPattern(){
 const d=solarPattern;let i=0
 function trace(){
  const mode=$('solarPatternMode').value,r=d.cases[i],v=r.clock_inverse,p=d.profiles[mode],loo=p.leave_one_out.find(x=>x.case===r.id)
  $('solarPatternTrace').innerHTML='<h3>'+r.date+' · '+r.id+'</h3><p>Expected '+pataKind(r.expected)+'; native '+pataKind(r.models[mode].native_type)+'.</p>'+
  table(['Native quantity','Value'],[['Native phase UT',utcLabel(r.native_ut)],['Mean / true lunar longitude',fx(r.mean_moon,6)+'° / '+fx(r.moon,6)+'°'],['Apsis / node',fx(r.apsis,6)+'° / '+fx(r.node,6)+'°'],['Moon anomaly / manda',signed(r.moon_anomaly,6)+'° / '+signed(r.moon_manda,6)+'°'],['Node arc',signed(r.node_arc,6)+'°'],['Reference phase UT',utcLabel(r.reference_phase)],['Required lunar manda',signed(v.required_manda,6)+'°'],['Rounding interval',intervalText([v.required_manda_minmax])],['Frozen manda limit','±'+fx(v.limit,6)+'°'],['Minimum circumference (diagnostic)',fx(v.minimum_epicycle_circumference_deg,6)+'° (native '+fx(v.actual_epicycle_circumference_deg,1)+'°)']])+
  (v.candidates.length?table(['Anomaly °','Required apsis °','Rounded-clock apsis shift','Central type','Conditional node shift'],v.candidates.map(c=>[fx(c.anomaly,6),fx(c.required_apsis,6),intervalText(c.apsis_shift_rounded_clock_ranges),pataKind(c.models[mode].central_type),intervalText(c.models[mode].required_node_shift)])):'<p><b>No real manda solution over the complete rounded-clock interval.</b></p>')+
  '<p>Leave this case out: other 48 labels allow '+fmtTypes(loo.possible_types)+'. No inverse values are fed back into the engine.</p>'
  log('commentary.solarPatternCase',{mode,record:r,loo})
 }
 function draw(){
  const mode=$('solarPatternMode').value,p=d.profiles[mode]
  $('solarPatternCases').innerHTML=table(['Case','Expected','Native','Required manda °','Allowed by other 48 labels'],d.cases.map((r,j)=>['<button class="link solarPatternCase" data-i="'+j+'">'+r.date+' · '+r.id+'</button>',pataKind(r.expected),pataKind(r.models[mode].native_type),signed(r.clock_inverse.required_manda,4),fmtTypes(p.leave_one_out[j].possible_types)]))
  $('solarPatternHeld').innerHTML=table(['Phase index / case','Expected','Permitted by 2025 labels','Result'],p.held_2026.map(x=>[x.k+' · '+x.case,pataKind(x.expected),fmtTypes(x.possible_types),x.outcome]))
  $('solarPatternSteps').innerHTML=table(['Index / case','Required shift set','Intersection so far'],p.trajectory.map(x=>[x.k+' · '+x.case,intervalText(x.required),intervalText(x.all_so_far)]))
  all('.solarPatternCase').forEach(b=>b.onclick=()=>{i=+b.dataset.i;trace();$('solarPatternTrace').scrollIntoView({block:'start'})})
  trace();log('commentary.solarPatternMode',{mode,held:p.held_count,loo:p.loo_count,common:p.all_set,apsis:p.shared_apsis_shift})
 }
 $('solarPatternMode').onchange=draw;draw()
 log('commentary.solarPatternAudit',{phaseCount:d.phase_count,caseCount:d.case_count,freeze:d.freeze,noObserver:d.no_observer})
}

const somesvaraAudit=audit.somesvara
const somesvaraPrimary=somesvaraAudit.profiles[somesvaraAudit.primary]
const somesvaraObservedCases=somesvaraPrimary.rows.filter(r=>r.original_discrepancy)
const somesvaraLabel=r=>r.reference_phase.slice(0,10)+' · '+(r.ref_id||'No reported eclipse')
finding('Commentary','IV.48: measured manda and mandocca','Someśvara compares true positions obtained from the post-sunset moonrise with mean positions, locates the extrema and zero of the correction, and obtains apsis, epicycle and rate. The location-dependent observing apparatus is not reproduced. Fixed epicycles and rates are retained; only phase states can be initialized.','1.4 1.10 3.21 4.48','somesvara','commentary-somesvara')
finding('Commentary','IV.48: two independent eclipse half-durations','First and second contact half-durations times the true Sun–Moon rate give chord arcs. Subtract their squares from the squared contact radius and take the root for vikṣepa. The text divides by 270′ for the inverse jyā, using the longer first or second half and the north/south sign to determine quadrant.','1.8 4.34 4.38 4.39 4.40 4.41 4.42 4.48','somesvara','commentary-somesvara')
finding('Calculation','Independent regular Earth-center positions','789 daily geometric DE441 samples from 2024-11-01 to 2026-12-29; Earth center, J2000 ecliptic, UT. Use only positions before each forecast, never modern orbital elements or target phase clocks / eclipse types. These computed ephemerides are observational surrogates, not raw measurements.','1.3 1.4 1.5 4.48','somesvara','commentary-somesvara')
finding('Calculation','Manda inferred from earlier true-minus-uniform displacement','A one-dimensional numerical inverse of the native jyā equation compares earlier true longitude displacements against fixed mean and apsis rates. It selects the anomaly phase only; rotation keeps the fixed solar apsis unchanged. Lunar mean and apsis follow from the native equation. This numerical realization is not itself a transmitted formula.','1.4 1.10 1.12 3.21 4.48','somesvara','commentary-somesvara')
finding('Calculation','Pāta from independent signed latitude crossings','The latest preceding northward or southward beta zero gives a node longitude without fitting inclination. It advances with the original negative node rate. Direct inverse jyā is separately logged and rejects any beta outside ±4½°. The zero-crossing interpolation is a location-free adaptation of measuring the pāta, not literally the eclipse chord method.','1.4 1.8 1.12 4.34 4.48','somesvara','commentary-somesvara')
finding('Calculation','Weekly state initialization resolves ten original types','The primary 28-day comparison window, 7-day update cadence and 5-day minimum nominal lead were fixed before scoring. Of 49 forward syzygies, 48 agree with NASA categories; all ten original disagreements are resolved, but one new false positive remains. No reference label or phase clock enters the state initialization.','1.3 1.4 1.7 1.8 1.10 3.21 4.38 4.39 4.40 4.48','somesvara','commentary-somesvara')
finding('Discrepancy','A single independent initialization does not solve the full interval','One initialization on 2024-12-01, propagated at original rates through December 2026, resolves four of ten and matches 43/49. Periodic observations matter. The weekly variant has mean absolute phase error about 114 min, not exact contact-clock agreement. Neither profile replaces ABH_ROOT.','1.3 1.4 1.5 1.10 3.25 4.48','somesvara','commentary-somesvara')
finding('Discrepancy','Literal contact inverse retains quadrant ambiguities','USNO/HMNAO predicted 2023 October and 2024 September contact halves are tested independently using native angular radii and DE441 relative daily motion. At greatest eclipse the halves are equal within tabular resolution and both quadrants remain. At ecliptic opposition the halves differ. All six latest candidates are propagated, not selected by outcome. The best matches 47/49 and resolves eight original cases; not ten.','1.7 1.8 4.38 4.39 4.40 4.41 4.42 4.48','somesvara','commentary-somesvara')
finding('Discrepancy','2025-02-28: a new solar false positive','Primary initialization makes a partial eclipse where NASA reports none. At modeled phase beta is −1.336°; independent reference phase beta is −1.608°. Native penumbra clearance reaches −57.995 yojanas; the independent reference tangent-plane clearance is +3.962′. Latitude and distance/diameter geometry cannot be declared solved.','1.7 1.8 4.34 4.38 4.39 4.40 4.48','somesvara','commentary-somesvara')
finding('Calculation','Constants and epoch remain frozen; keep two methods separate','Five canonical source files are SHA-256 checked before and after. A new observation-initialized research layer derives states then uses existing native jyā, manda, refined karṇa and geocentric sphere intersection; no modern distance is injected. The continuous Kali trajectory and all earlier findings are unchanged.','1.3 1.4 1.5 1.7 1.8 1.10 1.12 3.21 4.48','somesvara','commentary-somesvara')
for(const r of somesvaraObservedCases){
 finding('Calculation','Holdout '+somesvaraLabel(r), 'Frozen '+pataKind(r.native)+' → observation-initialized '+pataKind(r.model)+'; NASA '+pataKind(r.expected)+'. Phase residual '+signed(r.residual_min,1)+' min; '+fx(r.lead_days,2)+' days after the last permitted sample. Category match, not exact timing or observed contact validation.','1.4 1.7 1.8 1.10 3.21 4.34 4.38 4.39 4.40 4.48','somesvara','commentary-somesvara')
}
function somesvaraPanel(){
 const d=somesvaraAudit,p=somesvaraPrimary.summary
 return '<div class="box"><b>Observation-initialized research layer · ABH_ROOT frozen · Earth center only</b><h3>Someśvara IV.48: pāta and mandocca</h3>'+
 '<div class="grid"><div class="box"><small>Original discrepancies resolved</small><h3>'+p.resolved+' / 10</h3><p>Primary weekly state</p></div><div class="box"><small>All held-out phases</small><h3>'+p.matches+' / 49</h3><p>One new false positive</p></div><div class="box"><small>Phase mean absolute error</small><h3>'+fx(p.phase_mae_min,1)+' min</h3><p>Native '+fx(d.native_phase_mae_min,1)+' min</p></div></div>'+
 '<p>Primary estimates use independently tabulated true positions <em>before</em> each prediction, with fixed native counts, epicycles, jyā and shadow geometry. The ephemeris is a surrogate—not raw observational data—and the periodic calibration is not a correction to the standalone Kali model.</p>'+
 '<h3>Independent forward profiles</h3>'+table(['Profile','All 49','Original 10','New errors','Phase MAE min'],Object.entries(d.profiles).map(([k,v])=>[k,v.summary.matches+' / 49',v.summary.resolved+' / 10',v.summary.new_discrepancies,fx(v.summary.phase_mae_min,1)]))+
 '<div class="tools"><label>Research profile <select id="observedProfile">'+Object.keys(d.profiles).map(k=>'<option value="'+k+'">'+k+'</option>').join('')+'</select></label></div>'+
 '<h3>Ten original discrepancies</h3><div id="observedCases"></div><div class="box" id="observedTrace" aria-live="polite"></div>'+
 '<details class="box"><summary>All 49 held-out phases, including negative controls</summary><div id="observedAll"></div></details>'+
 '<details class="box"><summary>Literal IV.48 contact inverse · 2023 and 2024</summary><p>Both predicted USNO contact halves are retained independently. The native radius and 270′ divisor are fixed. At equal halves the quadrant cannot be recovered. No contact from a held-out eclipse is used.</p>'+
 table(['Date / center','First / second min','Abs. latitude from each half °','Quadrants','Candidate nodes °'],d.contacts.map(r=>[r.date+' · '+r.center,r.half_minutes.map(x=>fx(x,1)).join(' / '),r.recovered_abs_beta_arcmin.map(x=>x===null?'No real root':fx(x/60,4)).join(' / '),r.quadrants.join(' / '),r.candidates.map(x=>fx(x.node,4)).join(' / ')]))+
 table(['2023 half','2024 half','Inferred rate °/d','Fixed rate °/d','Accumulated residual °'],d.contact_pair_rates.map(x=>[x.first_half,x.second_half,fx(x.inferred_rate_deg_per_day,8),fx(x.frozen_rate_deg_per_day,8),signed(x.residual_deg,4)]))+
 '<p>'+a('https://aa.usno.navy.mil/downloads/eclipses/eclipse_moon_2023_10.pdf','2023 USNO/HMNAO contact table')+' · '+a('https://aa.usno.navy.mil/downloads/eclipses/eclipse_moon_2024_09.pdf','2024 contact table')+'</p></details>'+
 '<details class="box"><summary>Remaining discrepancy and geometry</summary>'+table(['Reference phase','Model / reference beta °','Native / reference distance ratio','Reference clearance ′'],d.residual_checks.map(r=>[utcLabel(r.reference_phase),signed(r.model_beta,4)+' / '+signed(r.reference_beta,4),fx(r.native_distance_ratio,4)+' / '+fx(r.reference_distance_ratio,4),signed(r.reference_clearance_arcmin,4)]))+'</details>'+
 '<details class="box"><summary>Original Sanskrit and reproducibility</summary><p>'+refsFor(['1.3','1.4','1.5','1.7','1.8','1.10','1.12','3.21','4.34','4.38','4.39','4.40','4.41','4.42','4.48'])+'</p><p>'+a(repo+'docs/SOMESVARA_OBSERVATIONS.md','Full method and limitations')+' · '+a(repo+'somesvara_audit.py','Executable diagnostic loop')+' · '+a(repo+'validation/somesvara.json','Reviewed JSON')+' · '+a(repo+'evidence/geocentric_daily.json','Independent daily positions')+' · '+a(d.reference,'JPL Horizons API')+'</p></details></div>'
}
function initSomesvara(){
 const d=somesvaraAudit;let i=0
 function row(r,j){return ['<button class="link observedCase" data-i="'+j+'">'+somesvaraLabel(r)+'</button>',pataKind(r.native),pataKind(r.model),pataKind(r.expected),r.match?'Match':'Discrepancy',signed(r.residual_min,1)]}
 function drawTrace(){
  const p=d.profiles[$('observedProfile').value],r=p.rows.find(x=>x.k===d.cases[i]),s=d.anchors.find(x=>x.anchor_jd===r.anchor_jd&&x.window_days===(d.profiles_spec.find(y=>y[0]===$('observedProfile').value)?.[2]||28))
  $('observedTrace').innerHTML='<h3>'+somesvaraLabel(r)+'</h3><p>Expected '+pataKind(r.expected)+'; native '+pataKind(r.native)+'; initialized '+pataKind(r.model)+'.</p>'+table(['Quantity','Value'],[['Anchor UT',utcLabel(s.anchor_ut)],['Lead days',fx(r.lead_days,3)],['Moon apsis / node at phase',fx(r.state.apsis,5)+'° / '+fx(r.state.node,5)+'°'],['Sun / Moon manda',signed(r.state.sun_manda,5)+'° / '+signed(r.state.moon_manda,5)+'°'],['Lunar β',signed(r.state.beta,6)+'°'],['Manda inverse RMS',fx(s.moon_fit.rms_deg,4)+'°'],['Native / new phase residual',signed(r.native_residual_min,1)+' / '+signed(r.residual_min,1)+' min'],['Phase UT',utcLabel(r.phase_ut)],['Native Sun/Moon distance ratio',fx(r.state.sun_distance/r.state.moon_distance,6)]])+table(['Intersection','Minimum gap (yojanas)'],Object.entries(r.minima).map(([k,v])=>[k,signed(v.gap,6)]))
  log('commentary.somesvaraCase',{profile:$('observedProfile').value,k:r.k,state:r.state,expected:r.expected,actual:r.model})
 }
 function draw(){
  const p=d.profiles[$('observedProfile').value]
  $('observedCases').innerHTML=table(['Case','Native','Initialized','Reference','Result','Phase Δ min'],p.rows.filter(r=>r.original_discrepancy).map(row))
  $('observedAll').innerHTML=table(['Reference phase','Native','Initialized','Reference','Result','Phase Δ min'],p.rows.map(r=>[utcLabel(r.reference_phase),pataKind(r.native),pataKind(r.model),pataKind(r.expected),r.match?'Match':'Discrepancy',signed(r.residual_min,1)]))
  all('.observedCase').forEach(b=>b.onclick=()=>{i=+b.dataset.i;drawTrace()})
  drawTrace();log('commentary.somesvaraProfile',{profile:$('observedProfile').value,summary:p.summary})
 }
 $('observedProfile').onchange=draw;draw()
 log('commentary.somesvaraAudit',{primary:d.primary,summary:somesvaraPrimary.summary,freeze:d.frozen_sha256})
}

const latitudeRefinement=audit.latitude_refinement
const sweepLatitude=audit.daily_latitude_sweep
const refinedPrimary=latitudeRefinement.profiles[latitudeRefinement.primary]
finding('Calculation','Daily IV.48 inverse sweep: 48 profiles retained','Four leads, three past windows, two readings and two node methods were tested. All 24 zero-crossing variants retain the 28 February false positive; direct variants match 39–45 of 49 and create other type errors. No profile is concealed.','1.8 1.10 4.38 4.48','refinement','commentary-refinement')
finding('Calculation','Quarter-day causal phase anchor','Use a regular 6-hour Earth-center geometric DE441 position grid. The anchor is at least half a day before an independently modeled preliminary phase. If the revised intersection search precedes the anchor, move back one quarter-day. Modern reference phase clocks and labels are read only after prediction.','1.3 1.4 3.21 4.38 4.48','refinement','commentary-refinement')
finding('Calculation','Two independently derived pāta branches','IV.48 uses the 270′ divisor and inverse jyā. A direct signed latitude inverse chooses the branch nearest the preceding observed zero; the second state propagates that zero itself. Outside ±4.5° the inverse is impossible, so direct uses the zero fallback, not clipping. 35/49 valid inverses in each period.','1.4 1.8 1.12 4.38 4.48','refinement','commentary-refinement')
finding('Discrepancy','2025-02-28: direct and zero-crossing states disagree','At the 2025-02-27 12:00 UT anchor, direct pāta differs from zero by +5.281°. At modeled syzygy the two states give −1.7191° and −1.3293° beta; penumbral minimum gaps +174.084 and −61.385 yojanas. Only the direct state excludes contact. The native geometry itself is unchanged.','1.7 1.8 4.34 4.38 4.39 4.40 4.48','refinement','commentary-refinement')
finding('Implementation','Outer-contact screen: conservative two-state decision','Require both states to support an eclipse before reporting contact; if both do, retain the crossing type. This policy was developed after inspecting 2025–26 errors, not transmitted by Someśvara and not one consistent orbit. Both branch types and geometry remain visible.','4.37 4.38 4.39 4.40 4.41 4.42 4.48','refinement','commentary-refinement')
finding('Calculation','2025–2026 development result 49/49','The screen matches all 49 classifications, resolves all ten original cases, and rejects the 28 February false positive. Four other cases have incompatible type estimates even though both support contact. 49/49 is not an independent blind validation.','1.7 1.8 4.38 4.39 4.40 4.41 4.42 4.48','refinement','commentary-refinement')
finding('Calculation','Shorter forecast horizon improves phase clocks','Quarter-day state initialization uses position samples before every reference phase (minimum reference lead 8.9 h). Mean absolute phase error is 23.37 min, maximum 62.48 min; prior weekly MAE 114.09 min. No local contact clock or visibility is inferred.','1.3 1.4 1.10 3.21 4.38 4.48','refinement','commentary-refinement')
finding('Calculation','Independent 2021–2022 transfer: 48/49','Run the same frozen contact screen on 49 earlier syzygies without reading the transfer reference labels. It rejects two spurious solar eclipses (2021-11-04 and 2022-11-23), matching 48 of 49. Zero alone matches 46; direct alone 48.','1.7 1.8 4.38 4.40 4.48','refinement','commentary-refinement')
finding('Discrepancy','2021-11-19: unresolved partial versus total','NASA LE09699 is partial. Both branches allow umbral contact; the zero-crossing branch predicts total (inner gap −30.803 yojanas), direct partial (+112.734 yojanas). The screen retains the incorrect zero-crossing type. No new formula or constant is introduced to hide it.','1.7 1.8 4.38 4.39 4.40 4.41 4.42 4.48','refinement','commentary-refinement')
finding('Discrepancy','Do not confuse the screen with a repaired physical model','The original ABH_ROOT and weekly IV.48 profiles stay untouched. 97/98 classifications over development and transfer are correct under this observational decision policy, but the 4.5° latitude bound, distance geometry, single-state disagreement, observation-free forecast and contact timing remain open.','1.3 1.4 1.5 1.7 1.8 1.10 4.38 4.48','refinement','commentary-refinement')
function refinementPanel(){
 const d=latitudeRefinement,p=refinedPrimary.summary,t=d.transfer[d.primary].summary
 return '<div class="box"><b>Conservative observational research screen · original constants frozen</b><h3>IV.48 · near-syzygy contact screen</h3>'+
 '<div class="grid"><div class="box"><small>2025–26 development classifications</small><h3>'+p.matches+' / 49</h3><p>10 original cases and February false positive resolved</p></div><div class="box"><small>2021–22 transfer classifications</small><h3>'+t.matches+' / 49</h3><p>One lunar type mismatch remains</p></div><div class="box"><small>Phase mean absolute error</small><h3>'+fx(p.phase_mae_min,2)+' min</h3><p>Quarter-day refresh; not contact timing</p></div></div>'+
 '<p>Require both state estimates to support outer contact; if both do, retain the zero-crossing type. The screen was developed after inspecting the 2025–26 outcomes. It is a decision policy, not a single corrected physical state or a new original Sanskrit rule. All branch disagreements remain visible.</p>'+
 '<h3>Uniform forward protocols</h3>'+table(['Profile','2025–26','2021–22','2025–26 phase MAE min'],Object.entries(d.profiles).map(([k,v])=>[k,v.summary.matches+' / 49',d.transfer[k]?d.transfer[k].summary.matches+' / 49':'Not run',fx(v.summary.phase_mae_min,2)]))+
 '<div class="tools"><label>Assessment period <select id="refinementPeriod"><option value="recent">2025–2026</option><option value="transfer">2021–2022 transfer</option></select></label></div><h3>State disagreements</h3><div id="refinementCases"></div><div class="box" id="refinementTrace" aria-live="polite"></div>'+
 '<details class="box"><summary>All 49 reference phases and controls</summary><div id="refinementAll"></div></details>'+
 '<details class="box"><summary>Initial daily sweep · 48 profiles</summary>'+table(['Nominal lead / window / reading / method','Matches','Disagreements'],sweepLatitude.profiles.map(r=>[r.profile,r.matches+' / 49',r.disagreements.length]))+'</details>'+
 '<details class="box"><summary>Original Sanskrit, source and reproducibility</summary><p>'+refsFor(['1.3','1.4','1.5','1.7','1.8','1.10','1.12','3.21','4.34','4.38','4.39','4.40','4.41','4.42','4.48'])+'</p><p>'+a(repo+'docs/LATITUDE_REFINEMENT.md','Detailed method and limitations')+' · '+a(repo+'latitude_refinement.py','Executable diagnostic loop')+' · '+a(repo+'validation/latitude_refinement.json','Reviewed data')+' · '+a(repo+'evidence/geocentric_quarter_recent.json','Quarter-day positions')+' · '+a(repo+'evidence/nasa_transfer.json','Transfer catalogue')+'</p></details></div>'
}
function initRefinement(){
 const d=latitudeRefinement
 let currentCase=0
 function rows(){return ($('refinementPeriod').value==='recent'?d.profiles:d.transfer)[d.primary].rows}
 function disputes(){return rows().filter(x=>!x.screen.agrees||!x.match)}
 function trace(){
  const r=disputes()[currentCase]
  if(!r){$('refinementTrace').textContent='No disagreements';return}
  const z=r.state,s=r.screen
  $('refinementTrace').innerHTML='<h3>'+r.reference_phase.slice(0,10)+' · '+(r.ref_id||'No reported eclipse')+'</h3><p>Reference '+pataKind(r.expected)+'; crossing '+pataKind(s.zero_type)+'; direct '+pataKind(s.direct_type)+'; screened '+pataKind(r.model)+'. '+(r.match?'Classification match.':'Unresolved discrepancy.')+'</p>'+
   table(['Quantity','Value'],[['Anchor UT',utcLabel(r.initialization.anchor_ut)],['Modeled phase UT',utcLabel(r.phase_ut)],['Phase residual',signed(r.residual_min,2)+' min'],['Observed beta',signed(r.initialization.observed_beta,5)+'°'],['Crossing / direct beta',signed(z.beta,5)+'° / '+signed(s.direct_beta,5)+'°'],['Crossing / direct node',fx(z.node,5)+'° / '+fx(s.direct_node,5)+'°'],['Valid direct inverse',s.direct_inverse_valid?'Yes':'No; zero fallback']])+
   table(['Intersection','Crossing gap (yoj.)','Direct gap (yoj.)'],Object.entries(r.minima).map(([k,v])=>[k,signed(v.gap,3),signed(s.direct_minima[k].gap,3)]))
  log('commentary.refinementCase',{period:$('refinementPeriod').value,k:r.k,screen:s,expected:r.expected,actual:r.model})
 }
 function draw(){
  const r=rows(),q=disputes()
  $('refinementCases').innerHTML=table(['Case','Crossing','Direct','Screen','Reference','Match'],q.map((x,i)=>['<button class="link refinementCase" data-i="'+i+'">'+x.reference_phase.slice(0,10)+'</button>',pataKind(x.screen.zero_type),pataKind(x.screen.direct_type),pataKind(x.model),pataKind(x.expected),x.match?'Yes':'No']))
  $('refinementAll').innerHTML=table(['Reference phase','Crossing','Direct','Screen','Reference','Phase Δ min'],r.map(x=>[utcLabel(x.reference_phase),pataKind(x.screen.zero_type),pataKind(x.screen.direct_type),pataKind(x.model),pataKind(x.expected),signed(x.residual_min,2)]))
  all('.refinementCase').forEach(b=>b.onclick=()=>{currentCase=+b.dataset.i;trace()})
  currentCase=0;trace();log('commentary.refinementPeriod',{period:$('refinementPeriod').value,count:r.length,disagreements:q.length})
 }
 $('refinementPeriod').onchange=draw;draw()
 log('commentary.refinementAudit',{primary:d.primary,development:refinedPrimary.summary,transfer:d.transfer[d.primary].summary,frozen:d.frozen_sha256})
}

const kaliState=audit.kali_state
finding('Source','Verified cached original Sanskrit counts','Re-read the existing Bhāskara I and Someśvara edition from the compressed reader. All 7,296 lines match the frozen digest; Bhāskara explicitly provides the decimal Sun, Moon, Earth, apogee and retrograde node counts. No fresh manuscript collation is claimed.','1.3 1.4 1.5 4.3 4.34 4.48','kalistate','commentary-kalistate')
finding('Calculation','Exact I.5 mandocca and pāta at Kali zero','Three of four equal quarters give 366164 + 1/4 turns for lunar mandocca and −174170 + 1/2 for the signed retrograde pāta. This yields 90° and 180°. The source counts alone determine each subsequent phase as 360 × frac(3n/4 + nt/D).','1.3 1.4 1.5 3.5','kalistate','commentary-kalistate')
finding('Calculation','Source-only clocks close against the kernel','The exact rational day-remainder calculation agrees with the existing library to 5.69 × 10⁻¹⁴° across every audited state. The two clock rates are +2929314/26298625° and −1393356/26298625° per civil day. No alternative initial longitude is justified by I.5.','1.3 1.4 1.5','kalistate','commentary-kalistate')
finding('Source','IV.48 is not an additional forward correction','Someśvara uses moonrise-based true-minus-mean differences for mandocca and measured eclipse half-durations with quadrant/sign for pāta, or a meridian shadow. A synthetic inverse recovers its own model, not independent evidence. With observations prohibited these inverses cannot determine a new phase or rate.','4.3 4.34 4.41 4.48','kalistate','commentary-kalistate')
finding('Calculation','Observation-free transfer: 392 predictions, 98 syzygies','Four inherited profiles use identical constants and the independently reduced Kali clock. All predictions are hashed before any reference labels are read. 2021–22: 40/49; 2025–26: 39/49. All four profiles agree on the classifications, including 19 disagreements. Only one of sixteen reported eclipse types matches.','1.4 1.5 3.21 4.3 4.34 4.39 4.40 4.41 4.42','kalistate','commentary-kalistate')
finding('Discrepancy','LE09699 · 19 November 2021: no native umbral contact','The independently generated direct/inverse phase is 02:59:54 UT (−358.10 min), mandocca 62.327806°, pāta 46.698680°, beta −1.102440°. All four profiles miss; the minimum outer margin is positive by 168.56–169.74 yojanas. It is not a partial-versus-total error in this source-only run.','1.4 1.5 4.3 4.34 4.39 4.40 4.41 4.42','kalistate','commentary-kalistate')
finding('Discrepancy','Conditional contact interval, not a corrected node','At the exact native syzygy with distances frozen, partial contact requires |beta| between 21.10′ and 50.26′ but the direct/inverse latitude is 66.15′. A minimum 3.4597° phase displacement of pāta would be required in this particular diagnostic interval; no shift is applied. This is a reference-conditioned inverse, not an independent solution.','1.4 4.3 4.34 4.39 4.41 4.42 4.48','kalistate','commentary-kalistate')
finding('Calculation','Mean nodal and anomalistic recurrence','Six native synodic months advance the Sun through the node axis by +4.020106° modulo 180°, while lunar anomaly advances 154.896691°. At 223 months the respective residuals are −0.586057° and −3.006301°. This near-recurrence is not an exact eclipse repetition or a correction.','1.3 1.4 3.5 4.3 4.39','kalistate','commentary-kalistate')
finding('Discrepancy','Source-only result remains open','No independently grounded correction was found under the freeze. The 97/98 observational contact screen is retained separately and must not be reported as a Kali-only prediction. The original count, epoch, kernel, and all existing findings remain intact.','1.4 1.5 4.3 4.48','kalistate','commentary-kalistate')
findings.push(
 ['modular','Exact Kali-zero apsis and node residues','Source-derived', 'The Bhāskara count ledger gives +¼ turn for mandocca and +½ turn for the signed retrograde node. Exact rational reduction agrees with the frozen engine; observational initialization is not part of this identity. <a href="#commentary-kalistate">Kali-only calculations →</a>',['1.3','1.4','1.5']],
 ['temporal','Nodal and anomalistic mean-phase recurrence','Derived', 'Six lunations nearly return to the opposite nodal axis (+4.020106°), but lunar anomaly moves +154.896691°. At 223 lunations the two residuals are −0.586057° and −3.006301°. These arithmetic recurrences do not guarantee eclipse type. <a href="#commentary-kalistate">Cycle table →</a>',['1.3','1.4','3.5','4.3','4.39']],
 ['anomalies','Kali-only eclipse transfer versus observational initialization','Diagnostic','All four source-supported interpretations miss LE09699. The observation-free run matches 79/98 classes, whereas the separately initialized screen matches 97/98. Do not conflate these profiles. <a href="#commentary-kalistate">Inspect the missed eclipse →</a>',['1.4','1.5','4.3','4.48']])
function kaliStatePanel(){
 const d=kaliState
 return '<p>Observation-free reconstruction from Bhāskara I’s explicit signed counts, equal fourths and the frozen Kali clock. The original source cache is digest-verified. NASA enters only after all 392 predictions are frozen.</p>'+
 '<div class="stats">'+[[79,'Matches / 98 phases'],[1,'Correct types / 16 eclipses'],[19,'Disagreements'],[4,'Source-rule profiles']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Exact Kali-zero ledger',table(['Track','Signed turns','Quarter residue','Zero (°)','Daily motion (°)','Period (d)'],Object.entries(d.ledger).map(([n,x])=>[n,fmt(x.revolutions),x.fractional_turn,fx(x.zero_deg,0),signed(x.rate_deg_day,9),fx(x.period_days,6)]))+
 '<p>360 × frac(3n/4 + nt/D), D = '+fmt(d.counts.civil)+' days. Exact fractions, not rounded table values, drive the calculation. <a href="#c1.5">Bhāskara I.5 →</a></p>')+
 box('2021-11-19 · LE09699 — unresolved',table(['Profile','Expected','Native','Phase Δ (min)','Latitude (°)','Outer clearance (yoj.)','Conditional node shift magnitude (°)'],d.target.map(r=>[r.profile,pataKind(r.expected),pataKind(r.model),signed(r.residual_min,2),signed(r.beta_deg,6),signed(r.minima.outer.gap,3),fx(r.least_abs_shift_deg,4)]))+
 '<p>Positive clearance means no umbral contact. The last column is a label-conditioned interval boundary at the native syzygy with fixed distances, not an applied correction. All four variants miss.</p>')+
 '<div class="box"><h3>Compare all phase classifications</h3><div class="tools"><label>Period <select id="kaliStatePeriod"><option value="transfer">2021–2022</option><option value="recent">2025–2026</option></select></label><label>Profile <select id="kaliStateProfile">'+Object.keys(d.periods.transfer).map(x=>'<option>'+x+'</option>').join('')+'</select></label><label>Show <select id="kaliStateFilter"><option value="disagree">Discrepancies</option><option value="all">All 49 phases</option></select></label></div><div id="kaliStateRows"></div><div id="kaliStateTrace" aria-live="polite"></div></div>'+
 box('Mean recurrence pattern',table(['Lunations','Days','Nodal axis Δ (°)','Lunar anomaly Δ (°)','Solar mean Δ (°)'],d.patterns.repeats.map(r=>[r.lunations,fx(r.days,6),signed(r.node_axis_deg,6),signed(r.lunar_anomaly_deg,6),signed(r.solar_mean_deg,6)]))+
 '<p>These mean-lattice identities are not additional forward rules. Exact contact requires the true longitudes, latitude and native distances.</p>')+
 '<details class="box"><summary>Original source and reproducibility</summary><p>'+refsFor(['1.3','1.4','1.5','1.8','1.10','3.21','4.3','4.34','4.39','4.40','4.41','4.42','4.48'])+'</p><p>'+a(repo+'docs/KALI_STATE.md','Source analysis and method')+' · '+a(repo+'kali_state_audit.py','Audit program')+' · '+a(repo+'validation/kali_state.json','Complete results')+'</p><p>Cached commentary SHA-256: <code>'+d.counts.commentary_sha256+'</code></p><p>No observation-based state, fitted offset, observer location or new physical formula is used. The original observation-initialized study remains separate.</p></details>'
}
function initKaliState(){
 const d=kaliState;let shown=[]
 function selectRow(i){
  const r=shown[i];if(!r)return
  const n=r.state
  $('kaliStateTrace').innerHTML='<h3>'+r.reference_phase.slice(0,10)+' · '+(r.reference_id||'No reported eclipse')+'</h3><p>Native '+pataKind(r.model)+'; NASA '+pataKind(r.expected)+'. '+(r.match?'Classification match.':'Unresolved discrepancy.')+'</p>'+
   table(['Quantity','Value'],[['Model phase UT',utcLabel(r.phase_ut)],['Kali day',fx(n.day,8)],['Phase Δ (min)',signed(r.residual_min,2)],['Sun true',fx(n.sun,8)+'°'],['Moon true',fx(n.moon,8)+'°'],['Mandocca',fx(n.mandocca,8)+'°'],['Pāta',fx(n.pata,8)+'°'],['Lunar manda',signed(n.moon_manda,8)+'°'],['Moon minus pāta',signed(r.arg_deg,8)+'°'],['Latitude',signed(r.beta_deg,8)+'°']])+
   table(['Contact','Minimum gap (yoj.)','UT'],Object.entries(r.minima).map(([name,x])=>[name,signed(x.gap,3),utcLabel(x.ut)]))
  log('commentary.kaliStateCase',{profile:$('kaliStateProfile').value,period:$('kaliStatePeriod').value,k:r.k,state:n,minima:r.minima,expected:r.expected,actual:r.model})
 }
 function draw(){
  const period=$('kaliStatePeriod').value,profile=$('kaliStateProfile').value
  const p=d.periods[period][profile]
  shown=p.rows.filter(r=>$('kaliStateFilter').value==='all'||!r.match)
  $('kaliStateRows').innerHTML='<p><b>'+p.summary.matches+'/'+p.summary.count+'</b> classification matches; '+p.summary.eclipse_matches+'/'+p.summary.nasa_eclipses+' actual eclipse types correct.</p>'+
   table(['Reference phase','Native','NASA','Phase Δ (min)'],shown.map((r,i)=>['<button class="link kaliStateCase" data-i="'+i+'">'+r.reference_phase.slice(0,10)+'</button>',pataKind(r.model),pataKind(r.expected),signed(r.residual_min,2)]))
  all('.kaliStateCase').forEach(b=>b.onclick=()=>selectRow(+b.dataset.i))
  const index=shown.findIndex(r=>r.reference_id==='LE09699');selectRow(index>=0?index:0)
  log('commentary.kaliStatePeriod',{period,profile,summary:p.summary,count:shown.length})
 }
 $('kaliStatePeriod').onchange=$('kaliStateProfile').onchange=$('kaliStateFilter').onchange=draw;draw()
 log('commentary.kaliStateAudit',{source:d.counts,profiles:Object.keys(d.periods.transfer),frozen:d.frozen_sha256,predictions:d.predictions_sha256,observationalInitialization:false})
}

const contactClock=audit.contact_clock
finding('Source','II.31 · daily motion gives a coarse contact time','Bhāskara explicitly calls this sthūlaḥ kālaḥ. The difference of true longitude divided by the daily motion difference gives elapsed time; iteration converges to the existing phase clock.','2.31 3.25','contactclock','commentary-contactclock')
finding('Source','III.25 · apparent dawn is a time argument','Bhāskara relates the solar bhujāphala in arcminutes to prāṇas. Testing the corresponding dawn sampling shift changes the starting argument by at most 8.59 min, not the converged phase.','3.25','contactclock','commentary-contactclock')
finding('Calculation','Both phase clocks converge across 98 syzygies','A single daily-motion step differs from the exact native phase by up to 13.71 min; both iterated starts converge to the same representable Kali-day value.','2.31 3.25','contactclock','commentary-contactclock')
finding('Calculation','Separate solar and lunar manda timing terms','Isolating the already implemented manda terms in both orders is a diagnostic, not a new astronomical model. The largest lunar-first step is 592.41 min, solar-second 274.17 min; order interaction reaches 23.54 min.','1.4 3.21 3.25','contactclock','commentary-contactclock')
finding('Source','IV.41–42 · repeat each contact chord until unchanged','Someśvara instructs recomputing the true Sun, Moon, and pāta at beginning and end, yāvat aviśeṣam. The two chord endpoints must not share frozen eclipse-middle quantities.','4.39 4.40 4.41 4.42 4.43 4.44','contactclock','commentary-contactclock')
finding('Calculation','Independent chord audit agrees with cone classifications','Both existing latitude interpretations give the same 49 lunar classifications as the independent three-dimensional cone calculation. Updating daily motion at each endpoint reduces maximum duration difference from 1.655 to 0.798 min relative to the moving angular root, not NASA.','4.34 4.39 4.40 4.41 4.42','contactclock','commentary-contactclock')
finding('Discrepancy','Four lunar eclipses have no native umbral contact','LE09698, LE09699, LE09706 and LE09707 have positive minimum outer gaps. Iteration cannot create a contact chord absent from the unchanged state. Four other reported lunar eclipses have incorrect native type.','4.34 4.39 4.40 4.41 4.42','contactclock','commentary-contactclock')
finding('Discrepancy','All 98 native phases precede the reference','Residuals range from −382.81 to −79.01 min. Manda reduces the absolute mean-to-reference residual in 73 phases, but the fully corrected state still leads every reference phase. NASA is opened only after predictions are hashed.','1.4 1.5 2.31 3.21 3.25','contactclock','commentary-contactclock')
finding('Discrepancy','No source-grounded correction to the accumulated state','The literal timing and iterative chord rules do not resolve the eclipse disagreements. A modern secant rate is retained only as an independent numerical control; no alternate epoch, rate, observational state, or terrestrial location is introduced.','1.4 1.5 4.41 4.42 4.48','contactclock','commentary-contactclock')
findings.push(
 ['temporal','Systematic early phase pattern','Diagnostic','All 98 native conjunctions and oppositions precede reference by 79–383 min. Iterating the original daily-motion ratio converges to the existing phase; solar and lunar manda terms can be isolated without fitting. <a href="#commentary-contactclock">Phase clock audit →</a>',['2.31','3.21','3.25']],
 ['anomalies','Missing contact chords versus contact numerical error','Diagnostic','Four reported lunar eclipses lack native umbral contacts. Literal endpoint iteration and independent moving angular / cone roots agree on classification. <a href="#commentary-contactclock">The eight lunar cases →</a>',['4.34','4.39','4.40','4.41','4.42']])
function contactClockPanel(){
 const s=contactClock.summary
 return '<p>Bhāskara I II.31 and III.25; Someśvara IV.41–44. Source digest verified, all phases predicted before NASA comparison. No new constants or observational initialization.</p>'+
 '<div class="stats">'+[[s.early_phases+'/98','Native phases early'],[fx(s.inverse.contact_results.contact_daily.max_duration_error_min,3)+' min','Contact duration numerical error'],[s.missed_lunar+'/8','Missing lunar eclipses'],['0/8','Reported lunar types correct']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Reference eclipse ledger',table(['NASA ID','NASA','Native','Phase Δ (min)','Outer gap (′)','U1–U4 native / NASA (min)'],contactClock.lunar_events.map((e,i)=>['<button class="link contactClockCase" data-i="'+i+'">'+e.id+'</button>',pataKind(e.reference_class),pataKind(e.native_class),signed(e.phase_error_min,2),signed(e.native_gap_arcmin,2),(e.native_umbra_min==null?'—':fx(e.native_umbra_min,2))+' / '+fx(e.nasa_umbra_min,1)])))+
 '<div class="box" id="contactClockTrace"></div>'+
 '<div class="box"><h3>All phase clocks</h3><label>Period <select id="contactClockPeriod"><option value="transfer">2021–2022</option><option value="recent">2025–2026</option></select></label><div id="contactClockRows"></div></div>'+
 '<p>Source: '+refsFor(['2.31','3.21','3.25','4.34','4.39','4.40','4.41','4.42','4.43','4.44'])+'. <a href="https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html">NASA lunar catalogue</a>. Secant and cone comparisons are independent numerical controls, not substitute text rules.</p>'
}
function initContactClock(){
 const d=contactClock
 function select(i){
  const e=d.lunar_events[i], r=d.periods[e.period].find(r=>r.reference_id===e.id), o=e.ordered_manda
  $('contactClockTrace').innerHTML='<h3>'+e.id+' · '+e.reference_phase.slice(0,10)+'</h3><p>NASA '+pataKind(e.reference_class)+'; native '+pataKind(e.native_class)+'. '+(e.native_class==='none'?'No umbral contact.':'Incorrect type.')+'</p>'+
  table(['Quantity','Value'],[['Mean phase Δ (min)',signed(e.mean_phase_error_min,2)],['Moon manda first (min)',signed(o.moon_first_min,2)],['Sun manda second (min)',signed(o.sun_second_min,2)],['True phase Δ (min)',signed(e.phase_error_min,2)],['Order interaction (min)',signed(o.interaction_min,2)],['Pāta (°)',fx(e.native_node,8)],['Mandocca (°)',fx(e.native_apsis,8)],['Vikṣepa (′)',signed(e.native_beta_arcmin,4)],['Minimum outer gap (′)',signed(e.native_gap_arcmin,4)]])+
  table(['Chord rate','Outer first','Outer last','Duration Δ native (min)'],Object.entries(r.lunar.inverse.literal).map(([m,v])=>[m,v.outer.first.status,v.outer.last.status,v.outer.duration_error_min==null?'—':signed(v.outer.duration_error_min,6)]))
  log('commentary.contactClockCase',{id:e.id,eclipse:e,phase:r,observerLocations:false})
 }
 all('.contactClockCase').forEach(b=>b.onclick=()=>select(+b.dataset.i))
 function draw(){
  const period=$('contactClockPeriod').value, rows=d.periods[period]
  $('contactClockRows').innerHTML=table(['Reference phase','Body','Mean Δ (min)','Manda (min)','True Δ (min)','Refined steps'],rows.map(r=>[r.reference_phase.slice(0,10),r.body,signed(r.mean_residual_min,2),signed(r.phase_minus_mean_min,2),signed(r.phase_residual_min,2),r.ratio.steps.length]))
  log('commentary.contactClockPeriod',{period,count:rows.length})
 }
 $('contactClockPeriod').onchange=draw;draw();select(0)
 log('commentary.contactClockAudit',{summary:d.summary,frozen:d.frozen_sha256,predictions:d.predictions_sha256})
}

const reverseSamskara=audit.reverse_samskara
finding('Source','Haridatta · independently transmitted annual corrections','वाग्भावोनाच्छकाब्दाद् — MB IV.1 commentary quotes the Śaka-444 annual corrections in arcminutes: Moon −9/85, mandocca −65/134, pāta −13/32. Sun excluded. Historical rule, not NASA fitting.','1.3 1.4 3.21 4.48','reversesamskara','commentary-reversesamskara')
finding('Source','Parameśvara · Siddhāntadīpikā 4–7 and 87–95','तत्रेन्दोः शाकजा लिप्ताः — retain 4/5 of Moon, all mandocca and 11/12 of pāta. Four rounded historical checkpoint positions verified. Later reconsideration expressly advised.','1.4 3.21 4.48','reversesamskara','commentary-reversesamskara')
finding('Calculation','Historical correction to mean state, not to true longitude','Calculate completed Śaka y from the original solar year ledger. Recompute lunar anomaly, manda, karṇa and pāta with the exact transmitted terms. Original constants unchanged; effective mean rates do change in this opt-in profile.','1.3 1.4 3.5 3.21 4.38','reversesamskara','commentary-reversesamskara')
finding('Calculation','All ten recent classifications recovered independently','Parameśvara plus full later second-distance geometry: 49/49 recent, ten of ten original classification discrepancies resolved, no regressions. All 1,626 source profile and ablation searches hashed before NASA comparison.','4.34 4.38 4.39 4.41 4.48','reversesamskara','commentary-reversesamskara')
finding('Calculation','Pāta term is dominant in factorial reverse audit','Pāta alone with full second-distance geometry yields 48/49 classes, nine of ten original errors resolved. All three historical terms together yield 49/49; Moon or apsis separately cannot account for the pattern.','1.4 3.21 4.34 4.38 4.48','reversesamskara','commentary-reversesamskara')
finding('Calculation','Phase error improves but does not vanish','Recent 49 syzygies: MAE 217.863061 → 31.200923 min; eight NASA eclipses: 220.808476 → 27.241520 min. Parameśvara/full classes 145/148 across 2021–26. No exact contact or geographic path claim.','3.25 4.38 4.41','reversesamskara','commentary-reversesamskara')
finding('Discrepancy','Literal latitude and three earlier cases remain open','2026 Feb 17 is annular only with full inverse-jyā later transfer; literal transfer is partial. 2023 Apr hybrid vs both; 2023 May penumbral vs partial; 2024 Mar penumbral vs none. No silent relabelling.','4.34 4.38 4.39 4.41','reversesamskara','commentary-reversesamskara')
finding('Calculation','Two-chord inverse separates radius product from latitude','IV.41/48 outer minus inner squared chords gives u·m=B²(T_o²−T_i²)/16 under fixed-speed symmetric approximation. March 2025 requires +15.11% product vs corrected native; outer radicand remains negative. This is a diagnostic only.','4.41 4.42 4.48','reversesamskara','commentary-reversesamskara')
finding('Discrepancy','Classification closure is not a strict native or duration closure','March 2026 later full totality improves 2.441901 → 51.285168 min vs NASA 58.3. Other duration residuals persist. Original ABH_ROOT remains 39/49 and strict ten cases open; corrected historical profile is explicit opt-in only.','1.3 1.4 4.38 4.41 4.44 4.48','reversesamskara','commentary-reversesamskara')
function reverseSamskaraPanel(){
 const d=reverseSamskara, g=d.summaries.recent.profiles['paramesvara/full']
 return '<p><strong>Separate opt-in historical correction, not ABH_ROOT.</strong> No original constants edited and no modern observations, NASA fitting or observer locations. Historical saṃskāras do alter effective mean longitudes and rates. Classification is not complete physical accuracy.</p>'+
 '<div class="stats">'+[[g.matches+'/49','Recent classes matched'],[g.original_errors_resolved+'/10','Recent class repairs'],[g.regressions,'New class errors'],[fx(g.phase_mae_min,2)+' min','Recent phase MAE']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Transmitted Sanskrit rules',table(['Passage','Source cue','Reading'],d.source.witnesses.map(r=>[r[0],'<span lang="sa">'+r[1]+'</span>',r[2]+' '+a(r[3],'Source')]))+'<p>Later source corrections, previously verified at the historical checkpoint. Extrapolation is not a universal guarantee.</p>'+table(['Source','Moon mean arcmin/year','Mandocca','Pāta'],Object.entries(d.source.annual_arcmin).map(([m,x])=>[m,...x]))+'<p>Completed elapsed Śaka − 444; multiply each rate and divide by 60 to obtain degrees. Recompute native manda and karṇa from the corrected mean states.</p>')+
 box('All predeclared profiles',table(['Window','Profile','Matches','Miss','Extra','Wrong type','Phase MAE min'],Object.entries(d.summaries).flatMap(([p,v])=>Object.entries(v.profiles).map(([m,q])=>[p,m,q.matches,q.miss,q.extra,q.wrong_type,fx(q.phase_mae_min,3)])))+'<p>Matches include no-eclipse controls. Three older strict classification differences remain: SE09559 hybrid vs both, LE09702 penumbral vs partial, LE09704 penumbral vs none. The strict original engine is unchanged.</p>')+
 box('Reverse term isolation — Parameśvara with full geometry',table(['Terms','Matches / 49','Original errors resolved','Regressions'],Object.values(d.ablation).map(q=>[q.terms.join(' + ')||'None',q.matches,q.resolved,q.regressions]))+'<p>The six proper-subset masks are diagnostic controls, not alternate fitted forecasts.</p>')+
 '<div class="box"><h3>Ten cases: compare source profiles</h3><div class="tools"><label>Profile <select id="reverseProfile">'+d.profiles.map(m=>'<option'+(m==='paramesvara/full'?' selected':'')+'>'+m+'</option>').join('')+'</select></label></div><div id="reverseRows"></div><div id="reverseTrace"></div></div>'+
 box('Two-chord duration inverse','<p>For symmetric fixed-speed chord, eliminate latitude: u·m = B²(T_o²−T_i²)/16. The moving-contact results above are evaluated independently; this inverse is not a correction to the predictor.</p>'+table(['NASA case','Radius product discrepancy %','Outer β² arcmin²'],d.inverse_durations.filter(q=>q.profile==='paramesvara/full'&&q.required_radius_product!==undefined).map(q=>[q.id,signed(q.product_residual_pct,6),signed(q.beta_sq_outer,6)])))+
 '<p>'+a(repo+'docs/REVERSE_SAMSKARA.md','Source ledger')+' · '+a(repo+'reverse_samskara_audit.py','Reproducible audit and standalone prediction')+' · '+a(repo+'validation/reverse_samskara.json','Reviewed data')+' · '+a('https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html','NASA lunar catalogue')+' · '+a('https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html','NASA solar catalogue')+'</p>'
}
function initReverseSamskara(){
 const d=reverseSamskara,rows=d.cases;let selected=0
 function choose(i){
  selected=i
  const q=rows[i],m=$('reverseProfile').value,r=d.periods[q.period].find(x=>x.k===q.k),f=m.split('/')[0],t=r.tracks[f],v=r.profiles[m]
  $('reverseTrace').innerHTML='<h3>'+(q.id||'Extra')+' · '+q.ut.slice(0,10)+'</h3>'+table(['Quantity','Value'],[['Reference',q.expected],['Profile',m],['Predicted class',v.kind],['Reference phase UT',q.ut],['Predicted phase UT',t.ut],['Phase residual min',signed(q.timing_min[f],6)],['Elapsed Śaka',t.saka],['Moon / mandocca / pāta corrections °',t.correction_deg.map(x=>signed(x,6)).join(' / ')],['Native corrected Sun / Moon °',fx(t.sun,6)+' / '+fx(t.moon,6)],['Pāta / mandocca °',fx(t.pata,6)+' / '+fx(t.mandocca,6)],['Latitude arcmin',signed(v.beta_arcmin,6)],['Solar / lunar distance ratio',fx(v.ratio,6)]])+table(['Gap','Yojana'],Object.entries(v.gaps).map(([k,a])=>[k,signed(a,6)]))+(q.durations?table(['Duration','Native min','NASA min','Residual min'],Object.entries(q.durations[m]).map(([k,v])=>[k,fx(v.native_min,6),fx(v.reference_min,3),signed(v.residual_min,6)])):'')
  log('commentary.reverseSamskaraCase',{reference:q,profile:m,state:t,geometry:v})
 }
 function draw(){
  const m=$('reverseProfile').value,f=m.split('/')[0]
  $('reverseRows').innerHTML=table(['Case / phase date','NASA','Strict original','Selected profile','Phase residual min'],rows.map((r,i)=>['<button class="link reverseCase" data-i="'+i+'">'+(r.id||'Extra')+' · '+r.ut.slice(0,10)+'</button>',r.expected,r.kinds['root/baseline'],r.kinds[m],signed(r.timing_min[f],3)]))
  all('.reverseCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));choose(selected)
 }
 $('reverseProfile').onchange=draw;draw();log('commentary.reverseSamskaraAudit',{summary:d.summaries,ablation:d.ablation,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const obliquityAudit=audit.obliquity
finding('Source','Apakrama and vikṣepa are distinct quantities','I.8, Bhāskara 809–837; Parameśvara (Singh I.6) and Sūryadeva: 24° is maximum declination of the ecliptic from the equator; 4½° is the lunar departure from the ecliptic. No solar secular-obliquity rule identified in reviewed passages.','1.8 4.3','obliquity','commentary-obliquity')
finding('Calculation','Original pāta clock follows the lunar circle','I.4–5 and IV.3: Bhāskara gives retrograde 232,226 revolutions and six signs at Kali zero. Period 788958750/116113 = 6794.749511 days; after 3600 solar years the native node is 352.2°, not reset.','1.4 1.5 1.8 4.2 4.3','obliquity','commentary-obliquity')
finding('Calculation','Someśvara’s 1397 is not a second obliquity measurement','IV.30 commentary, 6847: caturviṃśatibhāgajyā 1397. J(24)=1397, native inverse exactly 24°. Exact modern arcsin(1397/3438)=23.975182° reflects interpolation only. No independent high-precision date inference.','1.8 1.12 4.30','obliquity','commentary-obliquity')
finding('Source','Nīlakaṇṭha IV.46 · lunar maximum declination varies with node','चन्द्रस्य प्रतिक्षणं परमापक्रमभेदेऽपि सायनपातात्. Source pole-circle jyā products reproduced: 19.5°–28.5° from unchanged 24° and 4.5°, 25,992 great-circle witnesses; peak table difference 1.254′. The inclined-circle phase offset (max 11.122°) is not an ecliptic longitude correction.','1.8 4.3 4.46','obliquity','commentary-obliquity')
finding('Source','Dṛkkarma is not a geocentric eclipse phase correction','IV.35–36, Someśvara: na madhyāhnārdharātrayoḥ; sunrise/sunset only. IV.48 separately describes meridian shadow and contact inversion. Nīlakaṇṭha distinguishes time-variable stellar declination under ayana motion from latitude. No observer used here.','4.35 4.36 4.46 4.48','obliquity','commentary-obliquity')
finding('Historical evidence','BCE obliquity consistent, not independently dated','Laskar and VCW exact 24° crossings ~2771 and 2768 BCE, neither 3102 BCE. At 3102 BCE 24.029983° and 24.030247°, within 1.82′. Rounded whole-degree 24° covers 6533 annual samples from the search start 5001 BCE through 1532 CE. 499 CE also qualifies; no epoch or constant adjusted.','1.4 1.5 1.8 3.10 3.11','obliquity','commentary-obliquity')
finding('Pattern','BCE nodal agreement does not follow from tilt agreement','464 fixed DE441 reference samples in 29 epochs: strict pāta−Sun signed mean residual −24.291° (Kali), −0.132° (499), +9.476° (2026); lunar latitude MAE 59.754′, 26.260′, 36.925′. Common-origin differences, instantaneous osculating proxies, not native dating.','1.4 1.8 4.2 4.3 4.38','obliquity','commentary-obliquity')
finding('Calculation','Rotated finite cones preserve all native eclipse classes','148 independent native phase roots, repeated minimization/contact searches after rotating both vectors; 796 same-clock geometry witnesses, max 2.865e−11 yojana difference and 0.000041 second contact shift. 144/148 extended and 49/49 recent classifications unchanged. No new prediction formula.','1.8 4.2 4.3 4.37 4.38 4.39 4.40 4.41','obliquity','commentary-obliquity')
finding('Discrepancy','Ordinary meridian declination subtraction cannot replace vikṣepa','Synthetic IV.48 coordinate-confusion control differs from ecliptic β up to 23.391′ over the grid; lunar taxonomy worsens 70/74→68/74. Two previously correct classifications fail, four target failures remain. Not a full instrument reconstruction; not adopted.','4.3 4.35 4.36 4.48','obliquity','commentary-obliquity')
finding('Pattern','Four remaining shadow thresholds near the native equinoctial sectors','All four within native ±30° sectors about 0°/180°; 25/74 lunar phases in sectors. Extra |β| for local tangency at frozen native minima: Apr 6 2023 +0.470′, May 5 +2.082′, Sep 29 +0.702′, Oct 17 2024 +6.615′. Subtracting ordinary declinations moves all four the wrong way. Not tropical season dating or a correction.','1.8 4.2 4.3 4.38 4.39 4.40 4.48','obliquity','commentary-obliquity')
const lunarBoundary=audit.lunar_boundary
finding('Calculation','Someśvara IV.48 · signed inverse pāta at both nodes','At fixed native edge minima, required local displacements +0.106562°, −0.453868°, +0.152683°, −1.425097°. Inverse the same jyā and distance ratio, retaining all four quadrants; these are necessary tangency values only, not engine corrections.','4.3 4.34 4.41 4.42 4.48','obliquity lunarboundary','commentary-obliquity')
finding('Discrepancy','No common latitude-only pāta displacement even across the full circle','Opposite local directions rule out a small common shift. The full-circle necessary sets for four failures leave remote intervals, but four previously correct January–April 2021 no-eclipse phases exhaustively eliminate those intervals. Fixed longitude/distance/instant; does not rule out every distinct source state or time-dependent model.','4.3 4.38 4.41 4.42 4.48','obliquity lunarboundary','commentary-obliquity')
finding('Calculation','TS latitude and second karṇa are coupled','At all 148 native exterior minima, K₂β₂=K₁β₁ in radians (closure below 1e−8 yojana); exact sine-height transfer differs at most 0.291770 yojana. Axial distance and taper still vary. No independent latitude/distance fit.','1.8 4.3 4.39 4.40 4.41','obliquity lunarboundary','commentary-obliquity')
finding('Pattern','Contact proximity confounds the equinoctial-sector pattern','Seven of 74 lunar phases within half a Moon radius of either exterior tangent boundary, all inside the 25 native equinoctial-sector phases; four of seven fail. Descriptive geometric sensitivity, neither tropical season dating nor a season correction.','4.38 4.39 4.40 4.41 4.42','obliquity lunarboundary','commentary-obliquity')
finding('Discrepancy','Uniform transmitted latitude alternatives cause regressions','Someśvara direct latitude 70/74; MB latitude 70/74 (two repairs/two regressions), MB latitude plus diameter shortcut 69/74 (two repairs/three regressions). All 25 recent lunar phases preserved. Original combined and strict root profiles untouched.','4.34 4.39 4.40 4.41 4.42 4.48','obliquity lunarboundary','commentary-obliquity')
function lunarBoundaryPanel(){
 const d=lunarBoundary,fmt=xs=>xs.length?xs.map(v=>'['+signed(v[0],3)+', '+signed(v[1],3)+']').join(' ∪ '):'Empty'
 const base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<h3 id="lunarBoundaryHeading">Lunar shadow-boundary inverse · all 74 lunar phases</h3><p>Fixed native longitude, distance and instant; reverse the signed latitude only. The surviving displacement sets are necessary conditions, not fitted corrections.</p>'+
 table(['Reference date','Edge','Gap yojana','Native argument °','Nearest signed pāta shift °'],d.cases.map(r=>[r.reference_ut.slice(0,10),r.edge,signed(r.gap,3),signed(r.node_arg_deg,3),signed(r.nearest_node_displacement_deg,6)]))+
 '<h4>Full-circle interval intersection</h4>'+table(['Necessary condition','Remaining displacements °'],[['Four target cases',fmt(d.global_necessary_intervals_deg)],...d.control_eliminators.map(r=>[r.ut.slice(0,10)+' no-eclipse control',fmt(r.remaining_intervals_deg)])])+
 '<p>No common latitude-only shift preserves these controls. No model correction installed. Max exact height transfer difference '+fx(d.max_exact_height_change_yojana,6)+' yojana. All '+d.sector_risk.near_boundary+' near-contact phases lie within the '+d.sector_risk.near_sector_count+' native equinoctial-sector phases.</p>'+
 table(['Variant','Lunar matches','Recent lunar','Repairs / regressions'],Object.entries(d.summary).map(([k,v])=>[k,v.all_matches+'/74',v.recent_matches+'/25',v.repaired+' / '+v.regressed]))+
 '<p>'+a(base+'docs/LUNAR_BOUNDARIES.md','Full Sanskrit and inverse ledger')+' · '+a(base+'lunar_boundary_audit.py','Reproduce')+' · '+a(base+'validation/lunar_boundary.json','Reviewed JSON')+'</p>'
}
const pipeline=audit.eclipse_pipeline
finding('Source','IV.39–42 · true karṇa and separate ingress / egress','Someśvara and Parameśvara describe an Earth-centred shadow from the corrected solar and lunar distances, and the outer and inner chords use the sum and difference of radii. Someśvara recomputes contact states until agreement. No additional constants or location are required for the lunar construction.','4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Implementation','Opt-in end-to-end calculation trace','The actual Python call path is profiled, with every monitored invocation counted and bounded input / intermediate / return checkpoints. Each of the 148 phases additionally logs the Kali day, correction terms, mean and corrected state, second distance and latitude, shadow geometry and every native edge and contact. Local raw logs remain private.','1.3 1.4 1.5 1.7 1.8 1.10 1.12 3.21 3.25 4.3 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Calculation','Strict Python and C11 boundary agreement','Independent native calendar sweep of '+pipeline.backend.count+' phases: maximum Sun/Moon/node longitude backend difference '+pipeline.backend.max_longitude_delta_deg.toExponential(3)+'°, maximum lunar contact difference '+pipeline.backend.max_contact_delta_s.toExponential(3)+' seconds. C internal instructions are not profiled; parity is checked at the call boundary.','1.3 1.4 1.5 3.21 4.3 4.41','pipeline','commentary-pipeline')
finding('Discrepancy','Solid-cone distance saturation · corrected diagnostic minimum','The solid distance is zero inside the cone. Subtraction of lunar radius gives a flat negative plateau, so its reported minimum may not be the deepest penetration. Unsaturated tangent-side clearance supplies a meaningful boundary minimum; '+pipeline.summary.saturated_minima+' edge minima differ. Independent contacts agree within '+pipeline.summary.max_contact_difference_sec.toExponential(3)+' s. The frozen occurrence and contact solver is unchanged.','4.39 4.40 4.41 4.42 4.43','pipeline','commentary-pipeline')
finding('Discrepancy','Four residuals remain · full NASA taxonomy versus source umbral scope','The full comparison remains '+pipeline.summary.baseline_matches+'/148, lunar '+pipeline.summary.lunar_matches+'/74, recent '+pipeline.summary.recent_matches+'/49. IV.39–42 does not explicitly specify a distinct penumbral category; the separate collapsed umbral comparison is '+pipeline.summary.nasa_umbral_matches.baseline_umbral+'/74, not a repair of the three penumbral false positives. The literal IV.39–42 historical chord scores '+pipeline.summary.nasa_umbral_matches.literal+'/74 in this narrower comparison. The frozen baseline remains unchanged.','4.37 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Calculation','Existing historical correction isolation · all eight masks','All 74 lunar phases replayed with the eight subsets of the transmitted mean Moon / mandocca / pāta terms as negative controls. Omitting the mean-Moon term clears two false penumbral events but increases lunar phase MAE from '+pipeline.term_summary['7'].phase_mae_min.toFixed(3)+' to '+pipeline.term_summary['6'].phase_mae_min.toFixed(3)+' minutes. LE09702 and October 2024 remain. No mask is promoted.','1.3 1.4 1.5 3.21 4.3 4.38 4.41','pipeline','commentary-pipeline')
const coupling=audit.lunar_coupling
finding('Calculation','Pāta–mandocca coupling · exact opposition identity','At first opposition the first true Moon equals the true Sun plus 180°. The first nodal argument is therefore solar longitude plus 180° minus pāta. The mean Moon and apsidal terms alter the opposition time and lunar distance, not the nodal argument directly. All 592 native mask states close algebraically.','1.3 1.4 1.5 3.21 4.3 4.38','pipeline','commentary-pipeline')
finding('Calculation','Coupled first height and shadow aperture','The first/second karṇa ratio cancels from the linear lunar height at opposition; the second distance still alters the taper of the shadow. The signed cone margin separates radial and axial contributions. All source-term combinations are evaluated with moving minima, and their exact average marginal contributions close without fitting.','3.21 4.3 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','Four lunar residuals · clock-displacement scale test','The local solar-node angular rate and prior fixed-state inverse thresholds show why a phase-time residual cannot simply be identified with a node error. The comparison is diagnostic only, not a new clock correction or impossibility proof. The four discrepancies remain and the historical baseline is unchanged.','1.3 1.4 1.5 4.3 4.38 4.39 4.40 4.41 4.48','pipeline','commentary-pipeline')
function couplingPanel(){
 const signedNumber=x=>(x>=0?'+':'')+fx(x,6)
 const d=coupling,s=d.summary,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<h3 id="couplingHeading">Pāta, mandocca and lunar clock · coupled residuals</h3><p>All eight existing term masks are evaluated at their own opposition and moving minima. Native terms are frozen before the reference comparison. No new model installed.</p>'+
 table(['Source','Cue','Reading'],d.sources.map(x=>[a(x[3],x[0]),x[1],x[2]]))+
 table(['Measure','Value'],[['Native lunar states',s.lunar_phases*8],['Lunar matches',s.matches+'/'+s.lunar_phases],['Largest rephasing contribution to nodal argument (°)',fx(s.max_rephase_node_deg,6)],['Direct node correction range (°)',fx(s.min_direct_node_deg,6)+'–'+fx(s.max_direct_node_deg,6)],['Maximum node identity residual (°)',s.max_node_closure_deg.toExponential(3)],['Maximum height closure (yojana)',s.max_height_closure_yojana.toExponential(3)],['Maximum attribution closure (yojana)',s.max_attr_closure_yojana.toExponential(3)]])+
 '<h4>Remaining boundary failures and clock leverage</h4>'+table(['Date','Edge','Gap yojana','Required fixed-state pāta Δ °','Native timing Δ min','Equivalent clock scale min','Required / timing node scale'],d.cases.map(x=>[x.date+(x.id?' · '+x.id:''),x.edge,signedNumber(x.gap_yojana),signedNumber(x.required_node_deg),signedNumber(x.phase_error_minutes),signedNumber(x.equivalent_clock_minutes),fx(x.required_to_phase_scale_ratio,2)+'×']))+
 '<p>Equivalent clock scale is a local first-order comparison, not a new phase prediction. The prior fixed-state inverse changes latitude only. It does not prove that shifting a physical clock by that amount would clear a contact.</p>'+
 '<h4>Historical correction contributions at moving boundary minima (yojana)</h4>'+table(['Date','Mean Moon','Mandocca','Pāta','Total change'],d.cases.map(x=>{const q=x.attribution.margin;return [x.date,...Object.values(q.terms).map(signedNumber),signedNumber(q.total)]}))+
 '<details><summary>All 74 phase controls</summary>'+table(['Phase','NASA','Frozen','Direct node Δ °','Rephase Δ °'],d.comparisons.map(x=>[x.date,x.expected,x.baseline,signedNumber(x.node_direct_deg),signedNumber(x.node_rephase_deg)]))+'</details><p>'+a(base+'docs/LUNAR_COUPLING.md','Source and calculation ledger')+' · '+a(base+'lunar_coupling_audit.py','Reproduce')+' · '+a(base+'validation/lunar_coupling.json','Reviewed JSON')+'</p>'
}
const lunarRevolution=audit.lunar_revolution
finding('Calculation','I.4–5 and III.3 · independent pair-remainder clock','Bhāskara permits adding the retrograde arc directly to the true Moon or subtracting the eastward node. Direct pair-count remainders reconstruct the mean Moon, mandocca and pāta from the same civil-day count, including the three-sign and six-sign Kali residues; the unchanged true-position and moving-shadow results are reproduced.','1.3 1.4 1.5 3.3 3.10 3.21 4.3 4.39 4.40','pipeline','commentary-pipeline')
finding('Pattern','III.3 · derived near-recurrence of node axis and anomaly','The source-only 360-lunation scan minimizes the maximum of the two absolute wrapped relative-angle residuals. Its best near-repeat is '+lunarRevolution.recurrence.chosen.lunations+' lunations, with nonzero nodal and apsidal errors. An exact joint mean recurrence requires '+lunarRevolution.recurrence.joint_exact_lunations.toLocaleString()+' lunations. This diagnostic is not a transmitted assertion of a Saros or an added predictive rule.','1.3 1.4 1.5 3.3 4.3 4.38','pipeline','commentary-pipeline')
finding('Discrepancy','Three-cycle lunar transfer · independent reference windows','The complete 74-phase anchor window and its one-cycle-earlier/later neighbours are recomputed before opening the NASA catalogue. This leaves four modern discrepancies; prior and future comparisons reveal the transfer limitations of the frozen model. The future catalogue is a calculated reference, not observations. The strict source umbral-only and historical extended taxonomy remain separate.','1.3 1.4 1.5 3.3 3.21 4.3 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','Saros 141 · early umbral threshold crossing','The native 2005, 2023, 2041 signed umbral clearances and NASA magnitude sequence retain the same trend but a positive normalized-clearance comparison residual. This is diagnostic: the catalogue uses a different shadow construction and greatest-eclipse convention. The calculation makes an umbral contact one near-cycle too early for LE09702 and the 2041 reference is a prediction. No magnitude correction is applied.','1.4 1.5 3.3 4.3 4.38 4.39 4.40 4.41','pipeline','commentary-pipeline')
function revolutionPanel(){
 const d=lunarRevolution,s=d.summary,r=d.recurrence,c=r.chosen,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,6),labels={'-1':'2003–08 (prior)','0':'2021–26 (anchor)','1':'2039–44 (future reference)'}
 return '<h3 id="revolutionHeading">Pāta and mandocca · revolution recurrence and shadow transfer</h3><p>Exact pair-count reconstruction, with no changed constants. The 360-lunation diagnostic search derives a near-recurrence rather than imposing it. All 222 native phases are frozen before comparison.</p>'+
 table(['Source','Cue','Reading'],d.sources.map(x=>[a(x[3],x[0]),x[1],x[2]]))+
 table(['Quantity','Result'],[['Near-repeat lunations',c.lunations],['Mean interval (days)',f(c.days)],['Node axis residual (°)',f(c.node_axis_deg)],['Lunar anomaly residual (°)',f(c.lunar_anomaly_deg)],['Mean solar residual (°)',f(c.solar_mean_deg)],['Exact joint recurrence (lunations)',r.joint_exact_lunations.toLocaleString()],['Pair-clock max angle closure (°)',s.max_angle_closure_deg.toExponential(3)],['Add / subtract node closure (°)',s.max_add_sub_closure_deg.toExponential(3)],['Moving gap closure (yojana)',s.max_gap_closure.toExponential(3)],['Shadow taper closure (yojana)',s.max_shadow_closure.toExponential(3)]])+
 '<h4>Classifications across all three windows</h4>'+table(['Window','Historical extended','Historical source chord (umbral)','Strict source umbral','Extra / miss / type'],['-1','0','1'].map(j=>{const x=s.cycles[j];return [labels[j],x.historical_matches+'/'+x.phases,x.literal_matches+'/'+x.phases,x.strict_matches+'/'+x.phases,x.extras+' / '+x.misses+' / '+x.wrong_types]}))+
 '<p>Future catalogue entries are predictions. The original source scope distinguishes umbral contacts, not a separate penumbral class. A collapsed umbral comparison is not a repair of a penumbral false positive.</p>'+
 '<h4>Normalized signed-cone clearance versus NASA catalogue magnitude</h4>'+table(['Window','Events','Mean umbral difference','Mean penumbral difference'],['-1','0','1'].map(j=>{const x=s.cycles[j];return [labels[j],x.nasa_events,f(x.umbral_magnitude_comparison.mean),f(x.penumbral_magnitude_comparison.mean)]}))+
 '<p>One unit is a lunar diameter. The native normal-clearance diagnostic and catalogue greatest-eclipse magnitude use different geometry; means are descriptive, not a fit or correction.</p>'+
 '<h4>Four unresolved phase families</h4>'+table(['Anchor','Cycle','Native phase date','NASA / model','Penumbral gap yojana','Umbral gap yojana','NASA umbral magnitude'],d.cases.flatMap(x=>['-1','0','1'].map((j,i)=>{const z=x.cycles[j];return [i===0?x.cycles['0'].date:'—',labels[j],z.date+(z.id?' · '+z.id:''),z.expected+' / '+z.historical,f(z.gaps.penumbra),f(z.gaps.outer),z.umbral_magnitude_ref===null?'—':f(z.umbral_magnitude_ref)]})))+
 '<details><summary>All 222 phase comparisons</summary>'+['-1','0','1'].map(j=>'<h4>'+labels[j]+'</h4>'+table(['Date','Reference','Historical','Strict umbral'],d.comparisons[j].map(z=>[z.date,z.expected,z.historical,z.strict]))).join('')+'</details>'+
 '<p>'+a(base+'docs/LUNAR_REVOLUTION.md','Source and transfer ledger')+' · '+a(base+'lunar_revolution_audit.py','Reproduce')+' · '+a(base+'validation/lunar_revolution.json','Reviewed JSON')+' · '+a(s.source_catalogue,'NASA reference')+'</p>'
}
const lunarKarna=audit.lunar_karna
finding('Source','Parameśvara IV.39–43 · karṇa, centre and lunar-only latitude','Bhaṭadīpikā distinguishes centre-origin shadow length, true yojana distance and pure lunar vikṣepa in lunar contacts. Sphuṭa-vikṣepa with parallax is a solar contact rule, not a lunar shadow adjustment. See original Sanskrit witness and independent reading.','1.6 3.21 4.3 4.34 4.39 4.40 4.41 4.42 4.43','pipeline','commentary-pipeline')
finding('Calculation','IV.41–43 · historical contact iteration','All 74 native lunar oppositions are subjected to source chord iteration, including non-eclipses. True relative daily motion, changing karṇa, lunar latitude and shadow diameter are independently logged; the accumulated-motion secant is a numerical control. No negative square root is forced.','3.25 4.39 4.40 4.41 4.42 4.43','pipeline','commentary-pipeline')
finding('Calculation','Karṇa and sphuṭa-vikṣepa · conditional envelope obstruction','Allow the entire half-jyā range for second distances, then broaden the first distance and latitude brackets. Restore the transmitted signed displacement: all four forbidden contacts still have negative clearance upper bounds at the unchanged first opposition. This proves a fixed-angle obstruction only, not impossibility of a different source-supported phase or nodal rule.','1.6 1.8 3.21 4.3 4.39 4.40 4.41','pipeline','commentary-pipeline')
finding('Discrepancy','Joint first-sphuṭa and latitude readings · complete replay','Six existing first-sphuṭa constructions crossed with three existing latitude readings at separately recomputed oppositions and moving minima. All 18 profiles retain every lunar phase; repairs and regressions remain visible. No candidate is installed into the frozen baseline.','3.18 3.19 3.21 4.3 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function karnaPanel(){
 const d=lunarKarna,s=d.summary,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,6)
 return '<h3 id="karnaHeading">Karṇa, sphuṭa-vikṣepa · conditional contact threshold audit</h3><p>At the unchanged first opposition, preserve the first height through the second-distance ratio. Enclose the native geometry analytically even when the available distances are over-allowed. Negative upper bounds prove that a forbidden contact cannot be cleared within this stated envelope; positive bounds do not establish repairs. Recomputed phase variants are tested separately.</p>'+
 table(['Source','Cue','Reading'],d.sources.map(x=>[a(x[3],x[0]),x[1],x[2]]))+
 '<h4>Upper limits of signed clearance (yojana)</h4>'+table(['Date','Edge','Native moving gap','Second-only free','Broad first / free','Broad first / signed source'],d.cases.map(x=>[x.date+(x.id?' · '+x.id:''),x.edge,f(x.moving_gap),f(x.second_only_upper),f(x.broad_upper),f(x.signed_source_upper)]))+
 '<p>Blocked: '+s.second_only_blocked+'/4 for second distance only, '+s.broad_blocked+'/4 for the broad free-amplitude envelope, '+s.signed_source_blocked+'/4 for the broad signed-source envelope. These are fixed-angle constraints, not newly fitted model parameters.</p>'+
 '<h4>IV.41–42 iterative contact checks</h4>'+table(['Rate method','Pairs','Converged','No real initial chord','Max duration difference (min)'],Object.entries(s.iterations).map(([k,v])=>[k,v.pairs,v.converged,v.no_initial,f(v.max_duration_delta_min)]))+
 '<h4>Joint source variants · all 74 lunar phases</h4><p>Later Mahābhāskarīya latitude remains explicitly a historical control. The original penumbral taxonomy is an extension; changing only that reporting scope does not repair a false positive. No candidate replaces the baseline.</p>'+table(['First / latitude','Matches / 74','Repairs','Regressions','Phase MAE (min)'],Object.entries(s.variants).map(([k,v])=>[k,v.matches+'/74',v.repairs.join(', ')||'—',v.regressions.join(', ')||'—',f(v.phase_mae_min)]))+
 '<details><summary>All 74 conditional threshold cases</summary>'+table(['Phase','Reference','Frozen','Umbral chord only','Source-amp penumbra upper','Source-amp umbra upper'],d.comparisons.map((x,i)=>[x.date,x.expected,x.native,x.literal,f(d.rows[i].bounds.signed_source.edges.penumbra.upper),f(d.rows[i].bounds.signed_source.edges.outer.upper)]))+'</details><p>'+a(base+'docs/LUNAR_KARNA.md','Sanskrit witnesses and interval proof')+' · '+a(base+'lunar_karna_audit.py','Reproduce')+' · '+a(base+'validation/lunar_karna.json','Reviewed JSON')+'</p>'
}
const lunarManuscript=audit.lunar_manuscript
finding('Source','Sūryadeva · five palm-leaf manuscript witnesses and critical apparatus','Part III (1976), A–E from two textual families: reported readings of IV.3 and IV.37–39 checked against photographed printed pages. D/E clarify the lunar bhujājyā; E clarifies the divisor. The original leaves were not directly available. See shelfmarks, apparatus and scanned pages; no new numerical constant is supported.','3.6 3.10 3.21 4.3 4.37 4.38 4.39','pipeline','commentary-pipeline')
finding('Calculation','Sūryadeva III.6,21,24 · independent node/apsis and quadrant manda','Three-sign apsidal and six-sign retrograde nodal additions reproduce the frozen mean residues exactly in rational arithmetic. Independently interpolate 225-minute jyā cells, compare literal sequential quarter complement with direct inverse arc, and iterate karṇa to agreement. The new first positions are replayed across three windows, not fitted.','1.4 1.5 3.6 3.21 3.24 4.3','pipeline','commentary-pipeline')
finding('Discrepancy','Sūryadeva IV.3 · proportional latitude and recurrence holdout','The proportional latitude reading independently attested by Sūryadeva repairs two contemporary failures but introduces two regressions and loses three matches in the subsequent recurrence window. No candidate is promoted; original four cases remain in the frozen baseline.','3.21 4.3 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','IV.37–40 and IV.47 · penumbral contact taxonomy','Seven false penumbral-only contacts across 222 phases are weak relative to four correctly predicted penumbral-only events. A reference-derived diagnostic threshold interval exists, but no such threshold is transmitted, IV.47 is solar, and filtering cannot resolve the two wrong umbral overlaps. All classes and errors remain visible.','4.37 4.38 4.39 4.40 4.41 4.42 4.47','pipeline','commentary-pipeline')
function manuscriptPanel(){
 const d=lunarManuscript,t=d.threshold,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,6)
 return '<h3 id="manuscriptHeading">Sūryadeva · manuscript apparatus, first longitude and penumbra</h3><p>Five manuscript witnesses reported in the critical edition, with photographed printed pages inspected. Original leaves were not directly available. Two textual families, not five independent traditions. All 1,332 profile evaluations are frozen before the reference comparison.</p>'+
 table(['Siglum','Shelfmark','Description','Family'],d.manuscripts)+
 table(['Passage','Sanskrit cue','Reading'],d.sources.map(x=>[a(x[3],x[0]),x[1],x[2]]))+
 '<p>Printed apparatus: '+a('https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/177','IV.3 p.125')+' · '+a('https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/221','IV.37–38 p.169')+' · '+a('https://sa.wikisource.org/wiki/पृष्ठम्:आर्यभटीयम्.djvu/222','IV.38–39 p.170')+'</p>'+
 '<h4>First corrected longitude and three recurrence windows</h4>'+table(['Epicycle ratio','Grid samples','Max sequential / direct difference (°)'],d.quadrant_grid.map(x=>[x.q,x.samples,f(x.max_quadrant_difference_deg)]))+
 table(['Profile','Earlier / 74','2021–26 / 74','Later / 74','Repairs / regressions (2021–26)','Taxonomy'],d.profiles.map(p=>[p,...['-1','0','1'].map(j=>d.summary[j][p].matches+'/74'),d.summary['0'][p].repairs.length+' / '+d.summary['0'][p].regressions.length,d.summary['0'][p].taxonomy]))+
 '<h4>Four frozen discrepancies</h4>'+table(['Phase','Reference','Frozen','Direct arc','Quadrant arc','Proportional latitude'],d.cases.map(r=>[r.date+(r.id?' · '+r.id:''),r.expected,r.profiles.baseline.kind,r.profiles.suryadeva_direct_inverse.kind,r.profiles.suryadeva_quadrant_inverse.kind,r.profiles.suryadeva_quadrant_karna.kind]))+
 '<h4>Penumbra · diagnostic only, no threshold installed</h4><p>Reference-derived lower exclusive / upper inclusive bounds: '+f(t.diagnostic_lower_exclusive)+' to '+f(t.diagnostic_upper_inclusive)+'. This is not source authorization; the solar one-eighth rule would suppress only '+t.one_eighth_suppressed+' of '+t.one_eighth_total+' false penumbral-only cases and cannot fix partial-versus-penumbral overlaps.</p>'+
 table(['Date','NASA','Frozen','Native penumbral magnitude'],[...t.false_positives,...t.true_positives,...t.umbral_mismatches].map(r=>[r.date,r.expected,r.profiles.baseline.kind,f(r.penumbral_magnitude)]))+
 '<details><summary>All 222 phases · six profile results</summary>'+table(['Date','Window','NASA',...d.profiles],d.comparisons.map(r=>[r.date,r.cycle,r.expected,...d.profiles.map(p=>r.profiles[p].kind)]))+'</details><p>'+a(base+'docs/LUNAR_MANUSCRIPTS.md','Source apparatus and full analysis')+' · '+a(base+'lunar_manuscript_audit.py','Reproduce')+' · '+a(base+'validation/lunar_manuscript.json','Reviewed JSON')+'</p>'
}
const lunarSeasonal=audit.lunar_seasonal
finding('Pattern','Vasanta–Śarad concentration · three lunar recurrence windows','All ten classification discrepancies across 222 independently replayed lunar phases occur in Vasanta or Śarad. Other seasons contain 146 phases and 20 NASA eclipses without classification differences. Two six-lunation pairs fail at both ends. The windows are correlated controls, not proof of seasonal causation or a correction law.','3.2 3.3 3.5 4.3 4.38 4.39 4.40 4.41','pipeline','commentary-pipeline')
finding('Implementation','Frozen ṛtu and ayana investigation requirement','Every eclipse discrepancy audit must log native true and mean solar seasons, ayana, boundary distance, declination direction, pāta, mandocca, latitude, and contact geometry. Retain all phases and opposite-ayana recurrences, with NASA downstream only. No new constants, seasonal corrections or model selection.','3.2 3.5 4.36','pipeline','commentary-pipeline')
function lunarSeasonalPanel(){
 const d=lunarSeasonal,s=d.summary.all,p=d.pairs_summary,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,3)
 return '<h3 id="lunarSeasonalHeading">Frozen ṛtu / ayana diagnostic · all 222 lunar phases</h3><p>Bhāskara III.2–5 and Laṭadeva: native sidereal two-sign seasons. True and mean solar categories, boundary distances, declination direction, lunar node and anomaly, signed latitude and moving contact geometry are logged before NASA comparison. Unchanged historical combined baseline, not strict ABH_ROOT. No seasonal correction installed.</p>'+
 '<h4>Season and ayana controls</h4>'+table(['Season','All phases','NASA eclipses','Mismatches','2021–26 mismatches / phases'],Object.entries(s.rtu).map(([k,v])=>[k,v.phases,v.reference_events,v.mismatches,d.summary['0'].rtu[k].mismatches+'/'+d.summary['0'].rtu[k].phases]))+
 table(['Ayana','Phases','Mismatches','2021–26 mismatches / phases'],Object.entries(s.ayana).map(([k,v])=>[k,v.phases,v.mismatches,d.summary['0'].ayana[k].mismatches+'/'+d.summary['0'].ayana[k].phases]))+
 '<h4>Four contemporary discrepancies</h4>'+table(['Date','True Sun (°)','Ṛtu / ayana','Latitude (°)','NASA','Frozen'],d.cases.map(r=>[r.date,f(r.sun_lon),r.rtu+' / '+r.ayana,f(r.beta),r.expected,r.kind]))+
 '<h4>Six-lunation recurrence controls</h4><p>'+p.opposite+'/'+p.count+' pairs have opposite ayanas, '+p.opposite_latitude_sign+'/'+p.count+' opposite signed latitudes, '+p.both_mismatched+' pairs mismatch at both ends. This is recurrence evidence, not independent proof of a seasonal cause.</p>'+table(['First → second','Seasons','Solar advance (°)','Latitude first → second (°)'],d.six_lunation_pairs.filter(r=>r.first_mismatch&&r.second_mismatch).map(r=>[r.first+' → '+r.second,r.first_rtu+' → '+r.second_rtu,f(r.solar_advance),f(r.first_beta)+' → '+f(r.second_beta)]))+
 '<details><summary>All 222 phase controls</summary>'+table(['Date','Window','True Sun (°)','True / mean ṛtu','Ayana','Nearest season / ayana boundary (°)','Node axis (°)','Latitude (°)','NASA','Frozen'],d.comparisons.map(r=>[r.date,r.cycle,f(r.sun_lon),r.rtu+' / '+r.mean_rtu,r.ayana,f(r.nearest_rtu_deg)+' / '+f(r.nearest_ayana_deg),f(r.moon_node_axis_deg),f(r.beta),r.expected,r.kind]))+'</details><p>'+a(base+'docs/LUNAR_SEASONAL.md','Source and seasonal ledger')+' · '+a(base+'lunar_seasonal_audit.py','Reproduce')+' · '+a(base+'validation/lunar_seasonal.json','Reviewed JSON')+'</p>'
}
const lunarMigration=audit.lunar_season_migration
finding('Pattern','Continuous century · seasonal discrepancies migrate through all six ṛtus','Across all 1,237 oppositions and 228 NASA catalogue eclipses, 67 classification disagreements arise in all six seasons. The previous 10/10 Vasanta–Śarad result is reproduced but 43 century disagreements lie in other seasons. The relative count III.3 moves the same-node alignment by −18.36494° per eclipse year. No season-specific correction is authorized.','1.4 1.5 3.2 3.3 3.5 4.3','pipeline','commentary-pipeline')
finding('Discrepancy','Contact proximity and normalized overlap excess · 228-event comparison','All 67 incorrect classifications are within half a native lunar radius of a contact threshold, but 154 near-edge phases match. 36 false penumbral contacts, 27 false outer umbral contacts, and four inner-contact discrepancies. Simultaneous native margin comparisons show mean P and U excess in all six seasons; conventions/instants differ, so no fitted threshold or causal attribution.','4.3 4.37 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function lunarMigrationPanel(){
 const d=lunarMigration,s=d.groups.all,p=d.proximity.all,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,6)
 return '<h3 id="lunarMigrationHeading">Continuous century controls · 1,237 lunar phases</h3><p>All oppositions 2001–2100, with 228 catalogue events; future reference predictions separated. The historical combined baseline is unchanged. Native node period '+f(d.cycle.node_period_days)+' days; opposite mean Sun–node alignments '+f(d.cycle.half_eclipse_year_days)+' days; annual shift '+f(d.cycle.solar_advance_annual_deg)+'°. No new law or constants.</p>'+
 table(['Period','Matches / phases','Extras','Misses','Wrong types'],Object.entries(d.groups).map(([k,v])=>[k,v.total.matches+'/'+v.total.phases,v.total.false_positives,v.total.false_negatives,v.total.wrong_types]))+
 '<h4>Native seasonal controls</h4>'+table(['Season','Phases','NASA eclipses','Discrepancies','Near edge / errors'],Object.entries(s.rtu).map(([k,v])=>[k,v.phases,v.reference_events,v.mismatches,d.proximity[k].near.phases+' / '+d.proximity[k].near.mismatches]))+
 table(['Ayana','Phases','Discrepancies'],Object.entries(s.ayana).map(([k,v])=>[k,v.phases,v.mismatches]))+
 '<p>Contact proximity (half Moon radius = '+d.proximity_width_yojana+' yojana) is descriptive only: '+p.near.mismatches+'/'+p.near.phases+' mismatches near a contact edge; '+p.far.mismatches+'/'+p.far.phases+' away. No threshold installed.</p>'+
 table(['Edge','Wrong signs','False crossings','Missing crossings','Median absolute wrong gap (yo)'],Object.entries(d.edges).map(([k,v])=>[k,v.wrong,v.false_crossings,v.missing_crossings,f(v.wrong_median_gap)]))+
 '<h4>Native P and U overlap residuals by ṛtu</h4><p>Native outer minimum versus NASA greatest, not identical instants or physical shadow conventions. The native mean P and U excess occurs in every season. P−U is a width diagnostic, not an isolated radius error or a correction.</p>'+
 table(['Group','Events','Mean P Δ','Mean U Δ','Mean P−U Δ'],Object.entries(d.overlap_summary).map(([k,v])=>[k,v.count,f(v.mean_p),f(v.mean_u),f(v.mean_width)]))+
 '<details><summary>All 67 discrepancies</summary>'+table(['Date','Ṛtu / ayana','Sun (°)','Node axis (°)','NASA','Frozen','Wrong contact edge'],d.cases.map(r=>[r.date,r.rtu+' / '+r.ayana,f(r.sun_lon),f(r.node_axis),r.expected,r.kind,r.wrong_edges.join(', ')]))+'</details><p>'+a(base+'docs/LUNAR_SEASON_MIGRATION.md','Source and continuous control ledger')+' · '+a(base+'lunar_season_migration_audit.py','Reproduce')+' · '+a(base+'validation/lunar_season_migration.json','Reviewed JSON')+' · '+a(d.ref,'NASA catalogue')+'. Eclipse Predictions by Fred Espenak and Jean Meeus (NASA’s GSFC).</p>'
}
const lunarAxis=audit.lunar_axis_budget
finding('Calculation','Native shadow-axis and effective radii · independent gamma budget','All 1,237 native center minima are independently solved before comparison. All 228 NASA gamma signs agree, mean difference of absolute gamma values −0.011196 Earth radii. Effective shadow component exceeds the center component in every ṛtu, for both shadows. NASA mean radius is a reference-only normalization. No source change.','1.6 1.7 3.2 3.3 3.5 4.3 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','IV.39–40 · native orbital scale creates common shadow-radius excess','Bhāskara’s worked M/S ratio 34377/459585 agrees with the original revolution ratio to within 8e−7. Rearranging the frozen tangent cone yields the paired-radius midpoint 1+x/S plus a tiny normal term. Mean native 1.074530 versus reference-derived 1.012605 Earth radii. First/second distance and literal/tangent differences are too small to account for this mean; no source-authorized correction or new penumbra law.','1.4 1.6 1.7 4.39 4.40','pipeline','commentary-pipeline')
function lunarAxisPanel(){
 const d=lunarAxis,g=d.groups.all,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,6)
 return '<h3 id="lunarAxisHeading">Shadow-axis and radius budget · 228 reference events</h3><p>Independent native centre minima over all 1,237 lunar phases. NASA gamma and magnitude are downstream only. Native lunar radius '+f(d.native_moon_radius)+' Earth radii; published reference mean normalization '+f(d.reference_mean_radius)+'. Reconstructed reference radii are convention-dependent, not observed radii. Original IV.39–40 umbral geometry is unchanged; paired penumbra is an existing extension.</p>'+
 table(['Quantity','Native','Reference-derived'],[['Penumbra radius',f(g.midpoint_native+g.halfwidth_native),f(g.midpoint_reference+g.halfwidth_reference)],['Umbra radius',f(g.midpoint_native-g.halfwidth_native),f(g.midpoint_reference-g.halfwidth_reference)],['Midpoint',f(g.midpoint_native),f(g.midpoint_reference)],['Half width',f(g.halfwidth_native),f(g.halfwidth_reference)]])+
 '<p>Mean orbital M/S '+f(d.native_mean_orbital_ratio)+'; Bhāskara’s M/S example '+f(d.bhaskara_example_ratio)+'; first distance ratio '+f(g.mean_first_distance_ratio)+'; second '+f(g.mean_lunar_over_sun)+'. Native midpoint = 1 + axial distance/S + small tangent-normal term. All '+g.native_hemisphere_agree+'/'+g.count+' gamma signs agree; mean difference of absolute gamma values '+f(g.mean_abs_gamma_delta)+' Earth radii.</p>'+
 table(['Magnitude contribution','Penumbra','Umbra'],['center','shadow','disc','residual'].map(k=>[k,f(g.p[k]),f(g.u[k])]))+
 '<h4>ṛtu and ayana controls</h4>'+table(['Group','Events','Mean (|native γ|−|ref γ|)','P center / shadow','U center / shadow'],Object.entries(d.groups).map(([k,v])=>[k,v.count,f(v.mean_abs_gamma_delta),f(v.p.center)+' / '+f(v.p.shadow),f(v.u.center)+' / '+f(v.u.shadow)]))+
 '<details><summary>All 228 gamma and radius budgets</summary>'+table(['Date','Ṛtu / ayana','Native γ','NASA γ','P center / shadow / disc','U center / shadow / disc'],d.rows.map(r=>[r.date,r.rtu+' / '+r.ayana,f(r.gamma_native),f(r.gamma_ref),[r.p.center,r.p.shadow,r.p.disc].map(f).join(' / '),[r.u.center,r.u.shadow,r.u.disc].map(f).join(' / ')]))+'</details><p>'+a(base+'docs/LUNAR_AXIS_BUDGET.md','Source, derivation and bounds')+' · '+a(base+'lunar_axis_budget_audit.py','Reproduce')+' · '+a(base+'validation/lunar_axis_budget.json','Reviewed JSON')+' · '+a('https://eclipse.gsfc.nasa.gov/LEcat5/LEcatkey.html','NASA gamma definition')+'. No prediction or threshold changed.</p>'
}
const kaksaKarna=audit.kaksa_karna
finding('Calculation','I.6–9 · kakṣā and yojana-karṇa from the original revolution rule','Bhāskara I.6 explicitly divides common yuga travel by each body’s revolutions and applies II.10 to get radius. The independently calculated Moon and Sun mean distances are 34377.387319 and 459585.370512 yojanas; I.7 lunar-reference denominators apply only to five other planets. The inverse parallax illustration confirms the scale, not an alternate initialization. I.8 units cancel in normalized geometry, I.9 gives angular elements.','1.6 1.7 1.8 1.9 2.10 4.39 4.40','pipeline','commentary-pipeline')
finding('Discrepancy','IV.39–40 · transmitted integer example and distance-scale test','The explicitly displayed IV.39–40 inputs yield shadow diameter 798.671146, not 689. The later 457585 solar distance also conflicts with 459585. Parameśvara uses Earth-center origin, true Sun and Moon distances. The engine already uses the source formula. The rounded mean-radius control is diagnostic only; all residuals and seasonal controls remain visible.','1.6 1.7 1.8 1.9 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function kaksaKarnaPanel(){
 const d=kaksaKarna,s=d.source,g=d.groups.century,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,6)
 return '<h3 id="kaksaKarnaHeading">Kakṣā and yojana-karṇa · I.6–9, IV.39–40</h3><p>Original circumference divided by own revolutions, then II.10 circumference-to-radius ratio; no new distance law. Source example integer radii tested at all '+g.phases+' moving lunar phases. Neither strict nor combined baseline changed.</p>'+
 table(['Quantity','Moon','Sun'],[['Kakṣā (yojana)',f(s.moon_circumference),f(s.sun_circumference)],['Mean karṇa',f(s.moon_mean),f(s.sun_mean)],['Example karṇa',s.rounded_mean_moon,s.rounded_mean_sun]])+
 '<p>Native M/S '+fx(s.exact_ratio,12)+'; source integer M/S '+fx(s.rounded_ratio,12)+'. IV.39–40 shadow length '+f(s.example_shadow_length_exact)+' and diameter '+f(s.example_diameter)+' (printed length used; transmitted diameter '+s.example_printed_diameter+'). Inconsistent digits preserved as evidence, not a correction.</p>'+
 table(['Group','Phases','Baseline matches','Rounded matches','Repairs','Regressions','Max gap Δ (yojana)'],Object.entries(d.groups).map(([k,v])=>[k,v.phases,v.baseline_matches,v.rounded_matches,v.repairs,v.regressions,f(v.max_gap_delta)]))+
 '<h4>Four recent discrepancies</h4>'+table(['Date','Ṛtu / ayana','NASA','Frozen','Rounded'],d.cases.map(r=>[r.date,r.rtu+' / '+r.ayana,r.expected,r.baseline,r.rounded]))+
 '<details><summary>Original Sanskrit witnesses and interpretation</summary>'+table(['Verse','Sanskrit cue','Interpretation'],s.passages.concat(d.supplementary).map(r=>[a(r.url,r.verse),r.cue,r.reading]))+'</details><p>'+a(base+'docs/KAKSA_KARNA.md','Source and arithmetic ledger')+' · '+a(base+'kaksa_karna_audit.py','Reproduce')+' · '+a(base+'validation/kaksa_karna.json','Reviewed JSON')+'.</p>'
}
const lunarInverse=audit.lunar_inverse_geometry
finding('Calculation','IV.39–42 · exact inverse of moving contact margins','At each original native moving minimum, rewrite the existing tangent cone as M sin(θ ± α) − C. The solar-karṇa inverse requires an increase for the three false penumbral contacts and a decrease for May 2023 umbral contact. Those directions contradict a common solar-distance multiplier. A fixed lunar scale or independent constant signed-clearance offsets give exact interval constraints over the moving minima. No inverse value is installed.','1.6 1.7 3.2 3.3 3.5 4.3 4.39 4.40 4.41 4.42 4.48','pipeline','commentary-pipeline')
finding('Discrepancy','IV.41 · source umbra and extended penumbra reverse-engineered separately','Replay the source angular chord for every lunar phase without changing the historical kinematics. Penumbral contact is an extension, not an original separate Āryabhaṭīya class. The reference-only May 2023 clearance partition separates axis, shadow and lunar-disc contributions at independent native and catalogue centers. All full-class residuals remain visible; no modern position or radius enters prediction.','1.6 1.7 4.3 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function lunarInversePanel(){
 const d=lunarInverse,g=d.groups.century,q=d.reference_partition,f=x=>x==null?'—':fx(x,6),base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 const bound=(v)=>v?f(v.value)+' · '+v.date:'—'
 const lr=(v)=>[bound(v.lower),bound(v.upper),v.feasible?'nonempty':'empty']
 return '<h3 id="lunarInverseHeading">Lunar contact reverse engineering · exact inverse constraints</h3><p>The diagnostic rearrangement M sin(θ ± α) − C inverts the unchanged signed normal at each native moving minimum. Solar thresholds are necessary at the original instant; lunar-scale and constant clearance intervals are exact under their explicitly fixed geometric states. No fitted or reference-derived correction is installed.</p>'+
 table(['Date','Ṛtu / ayana','Edge','Gap (yojana)','S*/S','M*/M','Angular deficit (′)'],d.cases.map(r=>[r.date,r.rtu+' / '+r.ayana,r.edge,f(r.inverse.gap),f(r.inverse.solar_scale),f(r.inverse.moon_scale),f(r.inverse.theta_deficit_arcmin)]))+
 '<p>Common solar multiplier would have to exceed '+f(d.solar_conflict.lower)+' and be below '+f(d.solar_conflict.upper)+': impossible.</p>'+
 '<h4>All 1,237 phase constraints</h4>'+table(['Hypothetical diagnostic','Strict lower bound','Inclusive upper bound','Interval'],[['One lunar scale'].concat(lr(g.common_moon_interval)),...Object.entries(g.normal_offset_intervals).map(([e,v])=>['Constant '+e+' gap (yojana)'].concat(lr(v)))])+
 table(['Group','Phases','Extended matches','Baseline umbral projection','Literal umbral projection','Common M-scale interval'],Object.entries(d.groups).map(([k,v])=>[k,v.phases,v.extended_matches,v.baseline_umbral_matches,v.literal_umbral_matches,v.common_moon_interval.feasible?'nonempty':'empty']))+
 '<h4>LE09702 · reference-only normalized clearance components</h4><p>Native gap '+f(q.native_gap_yojana)+' yojana and reference-derived gap '+f(q.reference_gap_yojana)+' yojana at independent centers. The comparison is descriptive, not a proposed substitution.</p>'+
 table(['Component(s)','Clearance increase','Remaining gap','Positive?'],q.combinations.map(r=>[r.terms.join(' + '),f(r.increase_yojana),f(r.remaining_gap_yojana),r.clears?'yes':'no']))+
 '<p>Source angular umbral comparison collapses NASA penumbral and none only for the umbra-specific metric. It does not remove three extended false positives. '+a(base+'docs/LUNAR_INVERSE_GEOMETRY.md','Source and inverse ledger')+' · '+a(base+'lunar_inverse_geometry_audit.py','Reproduce')+' · '+a(base+'validation/lunar_inverse_geometry.json','Reviewed JSON')+'.</p>'
}
const recentRecorded=audit.recent_lunar_observation
finding('Calculation','Recent recorded lunar eclipses · photographs and field reports 2023–26','All eight NASA-catalogue lunar eclipses in 2023–26 have post-event observation evidence. Frozen historical combined matches seven event types and 46 of 50 phases; 2025–26 matches four of four event types and 25/25 phases. Strict root umbral predictions are separate. Independent axis minima remain late; catalogue calculation times are distinct from observed stages.','3.2 3.3 3.5 4.3 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','Observed lunar stages · confirmed late contact bounds','ALPO observing reports place totality at 06:35 UT on 14 March 2025 and 11:04 UT on 3 March 2026 while the combined native model still predicts partial contact. Observed Campanus immersion at 02:50:19 UTC on 28 August 2026 precedes native whole-disc U1 02:58:43. Crater immersion is not a direct U1 measurement. No observation or observer location enters forward prediction.','4.37 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function recentRecordedPanel(){
 const d=recentRecorded,f=x=>x==null?'—':fx(x,2),base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<h3 id="recentRecordedHeading">Recorded lunar eclipses · 2023–2026 observation audit</h3><p>Post-event photos and field reports corroborate all eight events. Combined historical model: 7/8 types, 46/50 lunar phases; 2025–26: 4/4 types, 25/25 phases. Strict ABH_ROOT umbral predictions shown separately. Greatest and duration references are catalogue calculations, not measured contacts.</p>'+
 table(['Date','Observed','Combined','Strict umbral','Greatest residual (min)','Observation'],d.events.map(r=>[r.date,r.observed_kind,r.kind,r.strict_umbral,f(r.greatest_residual_min),a(r.observations[0].url,r.observations[0].title)]))+
 '<h4>Timestamped observation evidence</h4>'+table(['UT','Recorded stage','Native stage','Match','Boundary lag (min)','Source / qualification'],d.timed_stage_checks.map(r=>[r.utc,r.stage,r.native_stage,r.match?'yes':'no',f(r.boundary_minus_observation_min),a(r.source,r.qualifier)]))+
 '<h4>False-event controls (no catalogue event)</h4>'+table(['Date','Native class','Ṛtu / ayana'],d.negative_controls.map(r=>[r.date,r.kind,r.rtu+' / '+r.ayana]))+
 '<p>Missing catalogue entries are not independently observed absences. All 50 phases and all six seasons logged. '+a(base+'docs/RECENT_LUNAR_OBSERVATIONS.md','Observation ledger')+' · '+a(base+'evidence/recent_lunar_observations.json','Primary report links')+' · '+a(base+'validation/recent_lunar_observation.json','Reviewed JSON')+'.</p>'
}

const observedPhase=audit.lunar_observed_phase
finding('Calculation','Recorded limb contacts · Hays 14 March 2025','Four independently reported telescope contacts isolate a +23.07 minute umbral midpoint error and a −16.30 minute duration error; totality is 9.03 minutes too short. Both timing and moving geometry must be investigated. The report form is dated March 2025 despite the misleading archive directory.','4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','IV.41–44 · inverse observed-stage constraints','The source contact chord at March 2026 totality and the August Campanus immersion has absolute apparent longitude separation exceeding the contact radius even at zero latitude. No latitude-only alteration at fixed phase/radii can satisfy these states. The August necessary bound is small and conditional on the literal geometry. Hays U1 and U4 require disjoint fixed-phase corrections; a uniform clock shift cannot reproduce the measured duration.','3.21 3.25 4.3 4.38 4.41 4.42 4.43 4.44','pipeline','commentary-pipeline')
finding('Discrepancy','Native phase ladder · Sun/Moon manda, mandocca and pāta','Fifty full phases and six existing profiles were replayed before opening reference labels. The second longitude term vanishes at opposition. Sūryadeva karṇa improves one duration but no profile resolves the three critical observed stages. Both ayanas show late contacts; no inferred longitude, time, node or radius is installed.','1.3 1.4 3.2 3.3 3.5 3.6 3.18 3.19 3.21 3.25 4.3 4.38 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function observedPhasePanel(){
 const d=observedPhase,o=d.obstructions,f=x=>x==null?'—':fx(x,3),base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 const three=d.stages.filter(z=>['2025-03-14T06:35:00','2026-03-03T11:04:00','2026-08-28T02:50:19'].includes(z.utc))
 return '<h3 id="observedPhaseHeading">Reverse engineering recorded lunar contacts · phase and geometry</h3><p>Four direct telescope contact times independently establish both a timing and duration discrepancy. All six native profiles were hashed before observational comparison; no constants or baseline changed.</p>'+
 '<h4>Hays · 14 March 2025</h4>'+table(['Contact','Observed UT','Native UT','Lag (min)'],d.contacts.map(z=>[(z.edge==='outer'?(z.side==='first'?'U1':'U4'):(z.side==='first'?'U2':'U3')),a(d.observation_sources.hays.url,z.utc),z.profiles.combined.contact_ut,f(z.profiles.combined.residual_min)]))+
 table(['Interval','Observed min','Native min','Duration error','Midpoint lag'],Object.entries(d.durations.combined).map(([e,z])=>[e,f(z.observed_duration_min),f(z.native_duration_min),f(z.duration_residual_min),f(z.midpoint_lag_min)]))+
 '<h4>IV.41–44 · exact fixed-state inverse</h4>'+table(['Record UT','Native ṛtu / ayana','Opposition gap (′)','Latitude (′)','Contact radius (′)','Minimum positive phase increment (′)','Latitude-only possible?'],three.map(z=>{const t=z.trace,i=t.literal_inverse;return [a(d.observation_sources[z.source].url,z.utc),t.rtu+' / '+t.ayana,f(i.relative_arcmin),f(i.latitude_arcmin),f(i.contact_radius_arcmin),f(i.phase_delta_interval_arcmin?.[0]),i.latitude_delta_interval_arcmin?'yes':'no']}))+
 '<p>Contact equality at Hays U1 and U4 requires a common phase increment ≥ '+f(o.u1_phase_lower_arcmin)+'′ and ≤ '+f(o.u4_phase_upper_arcmin)+'′: impossible at fixed latitude/size. A uniform clock shift leaves duration unchanged and at least '+f(o.common_clock_minimax_residual_min)+' min of maximum contact residual. These are diagnostic bounds, not corrections.</p>'+
 '<h4>Mean and corrected longitude terms (arcmin)</h4>'+table(['Record UT','Mean phase','Historical mean Moon','Strict lunar manda','Lunar manda difference','Negative solar manda','Nodal projection','Second correction','Sum'],three.map(z=>{const t=z.trace;return [z.utc,...['strict_mean_gap_arcmin','historical_mean_moon_arcmin','strict_moon_manda_arcmin','moon_manda_difference_arcmin','negative_sun_manda_arcmin','longitude_projection_arcmin','second_longitude_arcmin','phase_term_sum_arcmin'].map(k=>f(t[k]))]}))+
 '<h4>All recent phases and observation checks</h4>'+table(['Profile','Classification scope','Matches / 50','Stage constraints / 8','Max Hays lag (min)'],Object.entries(d.summary).map(([k,z])=>[k,d.groups.all[k].taxonomy,d.groups.all[k].matches,z.stage_matches,f(z.max_abs_contact_lag_min)]))+
 '<p>Crater crossings are bounds, not measured global limb contacts; photographs are minute-resolution stage evidence. A source-only umbral count is not comparable to the extended full-class count. No source-supported repair installed. '+a(base+'docs/LUNAR_OBSERVED_PHASE.md','Full source and findings ledger')+' · '+a(base+'evidence/lunar_contact_observations.json','Primary observation reports')+' · '+a(base+'lunar_observed_phase_audit.py','Reproduce')+' · '+a(base+'validation/lunar_observed_phase.json','Reviewed data')+'.</p>'
}


const lunarObserver=audit.lunar_observer
finding('Source','IV.14, 28, 32–34, 37, 41 · observer geometry is distinct from lunar shadow','The native clock and longitude locate the horizon, while topocentric lunar and shadow-axis directions move together. Someśvara confines the stated avanati correction to solar eclipse. The visible lunar surface is a separate geometric diagnostic, not a new source formula.','4.14 4.28 4.32 4.33 4.34 4.37 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Calculation','Actual observing localities · three eclipses, four observers','Hays (Worth), Will (reported Illinois coordinates), Shanos (Longboat Key), Teske (Louisville). Reconstruct local horizon and finite-distance visible lunar cap. Four locality records are retained with three city/island approximations and one reported coordinate. Maximum modelled visible contact shift 1.533 seconds; all recorded Moon centers above the geometric horizon. Stage constraints stay 2/8; no physical eclipse or baseline changed.','4.14 4.28 4.32 4.33 4.34 4.37 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','Shanos altitude captions · independent observer constraint','All five recorded approximate elevations on 3 March 2026 lie about 5° below native topocentric altitude. Inversion would require about 24–26 minutes of evolving native time advance or a 5.9–6.3° eastward longitude displacement; neither is installed. Both local orientation and eclipse timing require further source-based study.','3.5 4.14 4.28 4.32 4.33 4.34 4.38 4.41','pipeline','commentary-pipeline')
function lunarObserverPanel(){
 const d=lunarObserver,s=d.summary,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,3)
 return '<h3 id="lunarObserverHeading">Observer-specific lunar reconstruction · four reported sites</h3><p>Sites only enter after frozen native predictions. The observer horizon and finite-distance visible lunar cap never replace the physical Earth shadow. Three locality points approximate the telescope positions, one observer reports coordinates; geometric heights neglect terrain and refraction.</p>'+
 table(['Observer','Locality','Latitude N','Longitude E','Coordinate provenance'],Object.entries(d.sites).map(([k,v])=>[a(v.report,k),v.locality,f(v.lat),f(v.east),a(v.coordinate_source,v.precision)]))+
 '<h4>Modeled visible-cap contact changes</h4>'+table(['Observer','Date','Boundary','Physical UT','Visible-cap UT','Shift (s)','Moon altitude (°)'],d.events.flatMap(v=>v.contacts.map(z=>[v.source,v.date,z.edge+' '+z.side,z.global_ut,z.ut,f(z.shift_sec),f(z.point.top_alt_deg)])))+
 '<p>Maximum shift '+f(s.max_abs_visible_contact_shift_sec)+' s; locality sensitivity corner maximum '+f(s.max_abs_corner_shift_sec)+' s. No crater selenographic orientation is inferred. Global and visible stage checks both '+s.visible_stage_matches+'/'+s.stage_count+'.</p>'+
 '<h4>Actual recorded stage checks</h4>'+table(['Record UT','Observer','Civil local time','Moon altitude (°)','Moon parallax (′)','Shadow-axis parallax (′)','Native visible stage met?'],d.checks.map(z=>[z.utc,z.source,z.local_civil,f(z.point.top_alt_deg),f(z.point.moon_parallax_arcmin),f(z.point.shadow_parallax_arcmin),z.visible_stage?'yes':'no']))+
 '<h4>Shanos altitude comparison · independent of classification</h4>'+table(['UT','Reported altitude (°)','Native topocentric altitude (°)','Difference (°)','Counterfactual native time advance (min)'],d.altitude_checks.map(z=>[z.utc,z.reported_deg,f(z.top_alt_deg),f(z.residual_deg),f(z.inverse_full_native_time_shift_min)]))+
 '<p>Inverted altitude is an approximate independent constraint, not a fitted clock or a new longitude. All original constants frozen, all '+s.phases+' lunar phases and '+s.observer_phase_controls+' site/phase controls retained; '+s.transfers+' six-, twelve-, twenty-four-lunation transfers tested. '+a(base+'docs/LUNAR_OBSERVER.md','Source and findings ledger')+' · '+a(base+'evidence/lunar_observer_sites.json','Observing sites')+' · '+a(base+'lunar_observer_audit.py','Reproduce')+' · '+a(base+'validation/lunar_observer.json','Reviewed JSON')+'.</p>'
}

const lunarFrame=audit.lunar_frame_clock
finding('Source','I.3–5, IV.13–14, 23–28 · local clock closure','Bhāskara I distinguishes local dawn longitude correction, the daily-circle triangle, the horizon shift, and lunar śaṅku. Independent Earth-revolution and mean-Sun rotations, and apparent/mean solar time representations, agree. Local dawn conversion must not be applied twice to a specified UTC instant.','1.3 1.4 1.5 3.2 3.3 3.5 4.13 4.14 4.23 4.24 4.26 4.27 4.28','pipeline','commentary-pipeline')
finding('Calculation','Native clocks and apakrama · 876 checks','All 876 reference-free checkpoints and 200 observer-phase controls close to 1.14×10⁻¹³ degrees. The IV.32 scalar lunar-latitude addition changes Shanos elevations by at most 0.0063 degrees; the exact 3-D baseline is preserved. 432 recurrences, all six ṛtus and both ayanas checked.','4.23 4.24 4.26 4.27 4.28 4.32','pipeline','commentary-pipeline')
finding('Discrepancy','Joint altitude and contact inverse · no uniform clock repair','Five reported March 2026 lunar altitudes and the timed totality stage have disjoint time-advance intervals at assumed ±0.5° and ±1° tolerances; they overlap at ±2°, so altitude accuracy is a limitation. The four March 2025 limb contacts require unequal advances with a 16.296-minute spread. No clock or location correction adopted; all three observed cases remain unresolved.','4.13 4.14 4.28 4.32 4.37 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
function lunarFramePanel(){
 const d=lunarFrame,s=d.summary,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>fx(x,3),r=v=>v.map(f).join(' – ')
 return '<h3 id="lunarFrameHeading">Local clock, apakrama and joint contact constraints</h3><p>Independent original Earth-revolution / mean-Sun clock and apparent-Sun hour-angle representations close within '+s.max_closure_deg.toExponential(3)+'°. The IV.23–28 day-circle / horizon jyā calculation and exact vector altitude also agree. Local dawn rebase is reversible; no second longitude correction at UTC.</p>'+
 '<h4>Reported lunar altitude and the unchanged native sky</h4>'+table(['UT','Reported (°)','Native (°)','Native decl. (°)','Hour angle (°)','EOT (min)','Time advance (min)'],d.altitudes.map(z=>[z.utc,z.reported_deg,f(z.top_alt),f(z.moon_declination),f(z.lunar_hour_angle),f(z.equation_of_time_min),f(z.exact_shift_min)]))+
 '<h4>Joint clock-advance intervals (minutes)</h4>'+table(['Assumed altitude tolerance','Five altitude intervals intersect','March stage interval','Common solution?'],Object.entries(d.shanos_clock_intervals).map(([k,z])=>['±'+k+'°',r(z.altitude_intersection_min),r(z.stage_intersection_min),z.feasible?'yes: '+r(z.joint_min):'no']))+
 '<p>Approximate photograph elevations are not calibrated measurements. At the earliest modeled visible totality the Moon altitude is '+f(s.shanos_altitude_at_visible_totality_deg)+'°; the 11:04 caption reports 10°. A uniform shift also cannot fix the four 2025 contacts, whose required advances span '+f(s.hays_advance_spread_min)+' minutes. No inverse value installed.</p>'+
 '<h4>Seasonal and ayana controls</h4>'+table(['Native ṛtu/ayana','Phases','Matches','Non-eclipses','EOT range (min)','Scalar decl. maximum difference (°)'],Object.entries(d.season_groups).map(([k,z])=>[k,z.phases,z.class_matches,z.native_none,r(z.eot_min_range),f(z.literal_declination_max_abs_deg)]))+
 '<p>'+s.native_clock_probes+' native checkpoints, '+s.site_phase_controls+' site/phase controls, '+s.transfers+' transfers; '+s.class_matches+'/'+s.phases+' full lunar classes unchanged. All source constants and physical contact geometry frozen. '+a(base+'docs/LUNAR_FRAME_CLOCK.md','Source and findings ledger')+' · '+a(base+'lunar_frame_clock_audit.py','Reproduce')+' · '+a(base+'validation/lunar_frame_clock.json','Reviewed data')+'.</p>'
}

const lunarGati=audit.lunar_gati
finding('Source','IV.41–44 · candrārkadinabhoga and moving contact chords','Bhāskara I uses the Sun–Moon daily-motion difference to turn the chord into time, then recomputes the Sun, Moon, pāta and ingress/egress vikṣepa until unchanged. The later karṇabhukti shortcut is a separate historical comparator. No new original rule introduced.','3.20 4.3 4.39 4.40 4.41 4.42 4.44','pipeline','commentary-pipeline')
finding('Calculation','Relative gati and finite cone · 292 native checkpoints','All 20 iterable IV.41–42 endpoints reproduce the moving chord within 0.000141 second; the fixed-midpoint one-pass duration differs by at most 2.338 min. Manda, projection, second sphuṭa, lunar latitude and distances telescope into the original signed cone; rate allocation is descriptive, not a causal inference. All 50 phases and 108 seasonal transfers retained.','3.20 4.3 4.39 4.40 4.41 4.42 4.44','pipeline','commentary-pipeline')
finding('Discrepancy','Dual-chord duration inverse · no uniform gati repair','March 2025 observed outer and inner durations require distinct uniform speed ratios, 0.92545 and 0.86220. Conditional fixed-radius inverse gives effective speed 0.421888 versus native self-control 0.452934 arcmin/min and a smaller impact. September 2025 requires the opposite direction, so no universal rate change is justified. Three observed cases remain unresolved; conditional inversion is not an identified physical error.','4.3 4.39 4.40 4.41 4.42 4.44','pipeline','commentary-pipeline')
function lunarGatiPanel(){
 const d=lunarGati,s=d.summary,g=d.dual_chord,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/',f=x=>x==null?'—':fx(x,3),q=x=>x==null?'—':fx(x,6)
 return '<h3 id="lunarGatiHeading">Relative gati and the four-contact constraint</h3><p>IV.41–42: '+s.iterative_converged+'/'+s.iterative_endpoints+' iterative endpoints converge to moving literal chord roots within '+s.max_iterative_root_difference_sec.toExponential(3)+' s. One-pass versus moving duration differs by at most '+f(s.max_one_pass_duration_difference_min)+' min; later karṇabhukti shortcut versus direct one-pass by at most '+f(s.max_shortcut_vs_direct_one_pass_min)+' min. Rate and signed-margin decomposition are diagnostic only.</p>'+
 '<h4>Recorded contacts · native rates at each predicted boundary</h4>'+table(['Record UT','Native UT','Delay (min)','Relative rate (′/min)','Lunar manda rate (′/min)','Pāta rate (′/min)','Signed margin rate (yojana/min)'],d.measured.map(z=>[z.utc,z.native_utc,f(z.delay_min),q(z.rates_at_native.relative),q(z.rates_at_native.moon_manda),q(z.rates_at_native.pata),f(z.native_margin_derivative.total)]))+
 '<h4>Moving-path signed margin decomposition (yojana)</h4>'+table(['Record UT','Mean','Moon manda','Negative Sun manda','Projection','Second','First latitude','Latitude scale','Moon distance','Sun distance','Total change'],d.measured.map(z=>[z.utc,...['mean','moon_manda','sun_manda','projection','second','beta_first','beta_scale','M','S'].map(k=>f(z.integrated.parts[k])),f(z.integrated.change)]))+
 '<h4>Two duration constraints</h4>'+table(['Phase','Observed (min)','Native (min)','Required uniform rate ratio'],Object.entries(d.durations).map(([k,z])=>[k,f(z.observed_min),f(z.native_min),q(z.required_uniform_speed_ratio)]))+
 '<p>Conditional fixed-radius dual-chord inverse: effective speed '+q(g.observed.speed_arcmin_min)+' versus '+q(g.native_self_control.speed_arcmin_min)+' arcmin/min, impact magnitude '+f(g.observed.impact_arcmin)+' versus '+f(g.native_self_control.impact_arcmin)+' arcmin. The two duration ratios disagree; neither inverse value is installed.</p>'+
 '<h4>Independent catalogue reference controls</h4>'+table(['Date','Native outer (min)','Reference outer (min)','Native inner (min)','Reference inner (min)','Native effective speed','Reference effective speed'],d.catalogue.map(z=>[z.date,f(z.native_outer_min),f(z.reference_outer_min),f(z.native_inner_min),f(z.reference_inner_min),q(z.native_inverse?.speed_arcmin_min),q(z.conditional_inverse?.speed_arcmin_min)]))+
 '<h4>Seasonal and ayana controls</h4>'+table(['Native ṛtu/ayana','Phases','Matches','Non-eclipses','Relative rate range (′/min)'],Object.entries(d.season_groups).map(([k,z])=>[k,z.phases,z.matches,z.none,z.rate_range_arcmin_min.map(q).join(' – ')]))+
 '<p>'+s.native_checkpoints+' native checkpoints, '+s.transfers+' transfers; '+s.class_matches+'/'+s.phases+' catalogue classes and '+s.stage_matches+'/'+s.stage_count+' observed stage constraints unchanged. No constants or prediction changed. '+a(base+'docs/LUNAR_GATI.md','Source and findings ledger')+' · '+a(base+'lunar_gati_audit.py','Reproduce')+' · '+a(base+'validation/lunar_gati.json','Reviewed JSON')+'.</p>'
}


const lunarDisplacement=audit.lunar_displacement
finding('Source','III.5–6, IV.3 and IV.39–44 · displacement before syzygy','Mean/true motion, corrected Moon minus pāta, karṇa and relative-motion chords are tested at preceding new, first quarter and full Moon. Calendar first sphuṭa and the separate historical visual witness remain distinct. No new original rule.','1.3 1.4 1.5 3.5 3.6 4.3 4.39 4.40 4.41 4.42 4.44','pipeline','commentary-pipeline')
finding('Calculation','Pre-syzygy lag · 222 landmarks and 180 seasonal transfers','All 74 preceding new moons and full moons are late. Mean delays +29.755 and +31.356 min respectively; quarter first-sphuṭa errors vary much more, then largely cancel. Six ṛtus and both ayanas retained. No forward change.','3.2 3.3 3.5 3.6 4.3 4.41','pipeline','commentary-pipeline')
finding('Discrepancy','Independent geometric shadow and radius control','DE441 physical and enlarged-radius reference-only proxies yield 49/50 and 50/50 catalogue types; 6/8 stage inequalities versus native 2/8. All four 2023–24 class discrepancies lie outside vector coverage. The reference experiment separates ephemeris and boundary conventions; no native correction, no observed initialization.','4.3 4.39 4.40 4.41 4.42 4.44','pipeline','commentary-pipeline')
function lunarDisplacementPanel(){
 const d=lunarDisplacement,s=d.summary,f=x=>fx(x,3),g=x=>fx(x,6),base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<h3 id="lunarDisplacementHeading">Pre-syzygy displacement and geometric shadow controls</h3><p>Native roots and seasonal contexts frozen before opening references. '+s.matched_landmarks+' landmarks; '+s.transfers+' transfers. No new forward rule. First sphuṭa and historical visual witness are distinct.</p>'+
 '<h4>Signed phase delays (minutes)</h4>'+table(['Landmark','Clock','Late/count','Minimum','Mean','Maximum'],Object.entries(s.delay_statistics).flatMap(([k,v])=>Object.entries(v).map(([q,z])=>[k,q,z.late+'/'+z.count,f(z.min),f(z.mean),f(z.max)])))+
 '<h4>Interval length error (minutes)</h4>'+table(['Interval','Minimum','Mean','Maximum','Mean absolute'],Object.entries(s.interval_statistics).map(([k,z])=>[k,f(z.min),f(z.mean),f(z.max),f(z.mean_absolute)]))+
 '<h4>All eclipse contexts · reference clocks only</h4>'+table(['Date','Ṛtu','Ayana','Native / catalogue','New delay min','Quarter delay min','Full delay min'],d.phase_rows.filter(z=>z.id||z.kind!=='none').map(z=>[z.date,z.rtu,z.ayana,z.kind+' / '+z.expected,...['new','quarter','full'].map(k=>f(z.landmarks[k].first_delay_min))]))+
 '<h4>Matched opposition geometry · dimensionless Earth radii</h4>'+table(['Date','Phase lag min','Native−reference axis','Effective shadow radius difference','Moon radius difference','Outer margin difference'],d.vector_rows.filter(z=>z.expected!=='none'||z.kind!=='none').map(z=>{const b=z.matched_phase_budget.difference;return [z.date,f(z.native_phase_delay_min),g(b.axis),g(b.effective_shadow_radius),g(b.moon_radius),g(b.margin)]}))+
 '<h4>Duration partition · reference-only radius enlargement</h4>'+table(['Date','Edge','Native min','Physical proxy min','Enlarged proxy min','NASA min'],d.duration_partition.map(z=>[z.date,z.edge,f(z.native_min),f(z.geometric_min),f(z.enlarged_proxy_min),f(z.nasa_min)]))+
 '<h4>Reported Hays contacts · signed delays (minutes)</h4>'+table(['UT','Native','Physical proxy','Enlarged proxy'],d.measured.map(z=>[z.utc,f(z.native_delay_min),f(z.geometric_delay_min),f(z.enlarged_delay_min)]))+
 '<h4>Seasonal and ayana controls</h4>'+table(['Native ṛtu/ayana','Phases','Matches','Non-eclipses','Mean full delay min','Vector coverage'],Object.entries(d.season_groups).map(([k,z])=>[k,z.phases,z.matches,z.none,f(z.mean_full_delay_min),z.geometry_phases]))+
 '<p>Native '+s.matches+'/'+s.phases+' classes; physical reference '+s.geometric_vs_catalogue_agreement+'/'+s.vector_phases+', enlarged reference '+s.enlarged_vs_catalogue_agreement+'/'+s.vector_phases+'. Four class discrepancies outside 2021–22/2025–26 vector coverage. Stage constraints: native '+s.native_stage_matches+'/'+s.stage_count+', both proxies '+s.geometric_stage_matches+'/'+s.stage_count+'. Radius enlargement is reference only, not an Āryabhaṭīya formula. No repair installed. '+a(base+'docs/LUNAR_DISPLACEMENT.md','Source and findings ledger')+' · '+a(base+'lunar_displacement_audit.py','Reproduce')+' · '+a(base+'validation/lunar_displacement.json','Reviewed JSON')+'.</p>'
}


const lunarFocus=audit.lunar_focus
finding('Source','I.6–8 and IV.39–42 · intrinsic solar scale and literal taxonomy','Bhāskara I fixes kakṣā, yojana-karṇa and 1050/4410/315 diameters. The original IV.39–42 chord is umbral; modern penumbral-only classification is a separate extension. The source triangle yields S/RE ≤ 1286.24 even with a generous bound; the independent reference distance exceeds 23063 Earth radii. A common yojana conversion cannot reconcile dimensionless geometry.','1.6 1.7 1.8 3.18 3.21 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Calculation','Four-case decision · complete independent vector coverage','592 freshly evaluated source phase profiles across 74 full moons, complete 2021–26 DE441 geometric reference coverage, 180 recurrence controls, exact inverse margins and paired solar radius/distance ratios. All four reference geometries agree with the catalogue; all four native extended mismatches are retained.','3.5 3.6 3.18 3.21 4.3 4.39 4.40 4.41 4.42','pipeline','commentary-pipeline')
finding('Discrepancy','Focused investigation closed under frozen evidence · no repair promoted','Latitude-only reference path explains three cases (73/74); latitude plus coupled solar ratios resolves all four target cases but regresses three correct eclipses. Conditional apsis-only roots fail the longitude requirement or are not bracketed. No authenticated tested source profile improves the frozen extended 70/74 with no regressions. Historical literal umbral 73/74 and strict original umbral 61/74 are separate metrics. No coefficients, dates, observations or external positions inserted.','1.6 1.7 3.18 3.21 4.3 4.39 4.40 4.41 4.42 4.44','pipeline','commentary-pipeline')
function lunarFocusPanel(){
 const d=lunarFocus,s=d.summary,f=x=>fx(x,5),b='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 const rs=d.rows.map(r=>r.reference_phase[3]),ns=d.rows.map(r=>r.native_phase[3])
 return '<h3 id="lunarFocusHeading">Four-case reverse-engineering decision</h3><p>Focused investigation closed under current evidence and frozen constraints; no repair promoted. '+s.source_profile_evaluations+' fresh native phase-profile evaluations, '+s.phases+' phases, '+s.transfers+' recurrence controls. Native extended '+s.native_matches+'/'+s.phases+'; historical umbral '+s.native_umbral_matches+'/'+s.phases+'. Distinguish original strict umbral 61/74.</p>'+
 '<h4>Wrong-boundary inverse · required but not applied</h4>'+table(['Date','Ṛtu','Ayana','Boundary','Native / catalogue','Native clearance (RE)','Geometric clearance (RE)','Axis increase (′)','Pāta-only delta (°)'],d.cases.map(z=>[z.date,z.rtu,z.ayana,z.edge,z.native+' / '+z.expected,f(z.native_min_gap),f(z.reference_min_gap),f(z.required.required_axis_increase_arcmin),f(z.required.one_coordinate_pata_delta_deg)]))+
 '<h4>Source-scale obstruction and matched-minimum partition</h4><p>Sun distance in respective Earth radii: native '+fx(Math.min(...ns),3)+'–'+fx(Math.max(...ns),3)+'; geometric reference '+fx(Math.min(...rs),3)+'–'+fx(Math.max(...rs),3)+'. Original III.21 triangle bound 1286.24 cannot approach the reference. Solar radius/distance and Earth radius/solar distance are separately identified; normalizing a common length unit cannot change the result.</p>'+
 table(['Date','Longitude','Latitude','Lunar karṇa','Sun radius / distance','Earth radius / Sun distance','Moon radius','Total'],d.cases.map(z=>{const a=z.ratio_attribution[z.edge];return [z.date,...['longitude','latitude','moon_karna','solar_radius_over_distance','earth_radius_over_solar_distance','moon_radius'].map(k=>f(a.parts[k])),f(a.change)]}))+
 '<h4>Mandocca-only inverse, same clock</h4>'+table(['Date','Reference lunar karṇa (RE)','Sampled native range (RE)','Bracketing roots','Longitude residuals (′)'],d.cases.map(z=>{const m=z.mandocca_inverse;return [z.date,f(m.reference_moon_karna),m.sampled_range.map(f).join(' – '),m.bracketed_roots.length,m.bracketed_roots.map(r=>f(r.longitude_residual_arcmin)).join(', ')||'none bracketed']}))+
 '<h4>All 74 phases · independently evaluated source profiles</h4>'+table(['Profile','Taxonomy','Matches','Repairs','Regressions'],d.source_results.map(z=>[z.name,z.taxonomy,z.matches,z.repairs.length,z.regressions.length]))+
 '<h4>Reference-only counterfactuals · not native rules</h4>'+table(['Control','Matches','Target repairs','Regressions'],d.reference_controls.filter(z=>!['sun_radius','disc_radii','sun_karna','distances'].includes(z.name)).map(z=>[z.name,z.matches,z.repairs.length,z.regressions.length]))+
 '<h4>Seasonal and ayana controls</h4>'+table(['Native ṛtu/ayana','Phases','Native matches','Physical proxy','Enlarged proxy','Mean phase lag min'],Object.entries(d.season_groups).map(([k,z])=>[k,z.count,z.matches,z.reference_matches,z.enlarged_matches,fx(z.mean_delay_min,3)]))+
 '<p>Physical reference '+s.geometric_matches+'/'+s.phases+', enlarged reference '+s.enlarged_matches+'/'+s.phases+'. All four target geometries independently reference-verified. No valid native repair established; three false modern penumbral classes lie outside the original literal umbral taxonomy, while May 2023 remains a literal umbral mismatch. Reopen only on materially new source evidence or changed constraints. '+a(b+'docs/LUNAR_FOCUS.md','Decision and source ledger')+' · '+a(b+'lunar_focus_audit.py','Reproduce')+' · '+a(b+'validation/lunar_focus.json','Reviewed JSON')+'.</p>'
}

const termLabels=['No terms','Mean Moon','Mandocca','Mean Moon + mandocca','Pāta','Mean Moon + pāta','Mandocca + pāta','All three (frozen)']
function pipelinePanel(){
 const d=pipeline,s=d.summary,b=d.backend,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p>Trace the actual eclipse pipeline without changing the historical combined or strict ABH_ROOT predictor. NASA labels are opened after freezing the native ledger. A separate signed-clearance diagnosis corrects the saturated minimum witness, not the prediction.</p>'+
 '<h3>Source boundaries</h3>'+table(['Passage','Sanskrit cue','Reading'],d.sources.map(x=>[a(x.url,x.verse),x.cue,x.reading]))+
 '<h3>Independent solver checks</h3>'+table(['Measure','Result'],[
 ['Frozen classifications',s.baseline_matches+'/'+s.all_count],['Recent classifications',s.recent_matches+'/'+s.recent_count],
 ['Full lunar classes · original / signed',s.lunar_matches+' / '+s.signed_matches+' of '+s.lunar_count],
 ['Source umbral-only · combined / literal / strict',Object.values(s.nasa_umbral_matches).join(' / ')+' of '+s.lunar_count],
 ['Saturated edge minima',s.saturated_minima],['Largest diagnostic minimum-time shift (min)',fx(s.max_saturated_shift_min,6)],
 ['Contact roots checked',s.contact_roots_checked],['Max root difference (seconds)',s.max_contact_difference_sec.toExponential(3)],
 ['IV.41–42 chord closures',d.source_contact_checks.count],['Max chord squared closure (arcmin²)',d.source_contact_checks.max_closure_arcmin_sq.toExponential(3)],
 ['Python / C11 maximum longitude difference (°)',b.max_longitude_delta_deg.toExponential(3)],['Python / C11 maximum latitude difference (°)',b.max_latitude_delta_deg.toExponential(3)],
 ['Python / C11 max contact difference (s)',b.max_contact_delta_s.toExponential(3)]])+
 '<h3>Causal isolation of existing historical terms</h3><p>Each subset is a negative control, not a new textually authorized model. The same mask is applied uniformly to all 74 lunar phases; phase error is included so that disappearance of an eclipse by moving the phase is not mistaken for a repair.</p>'+table(['Terms retained','Full lunar / 74','Repairs / regressions','Phase MAE min'],Object.entries(d.term_summary).map(([m,v])=>[termLabels[+m],v.matches+'/74',v.repairs.length+' / '+v.regressions.length,fx(v.phase_mae_min,3)]))+'<details><summary>Actual Python calculation coverage</summary>'+table(['Kernel','Calls'],Object.entries(d.coverage).map(([k,v])=>[k,v.toLocaleString()]))+
 '<h4>Strict backend call coverage</h4>'+table(['Kernel','Calls'],Object.entries(b.coverage).map(([k,v])=>[k,v.toLocaleString()]))+'</details>'+
 couplingPanel()+revolutionPanel()+karnaPanel()+manuscriptPanel()+lunarSeasonalPanel()+lunarMigrationPanel()+lunarAxisPanel()+kaksaKarnaPanel()+lunarInversePanel()+recentRecordedPanel()+observedPhasePanel()+lunarObserverPanel()+lunarFramePanel()+lunarGatiPanel()+lunarDisplacementPanel()+lunarFocusPanel()+
 '<h3>Inspect a native trace</h3><div class="filters"><label>Phases <select id="pipelinePeriod"><option value="open">Four unresolved</option><option value="lunar">All lunar</option><option value="solar">All solar</option><option value="recent">2025–26</option><option value="all">All 148</option></select></label></div><div id="pipelineRows"></div><div id="pipelineTrace" aria-live="polite"></div>'+
 '<p>'+a(base+'docs/ECLIPSE_PIPELINE.md','Source and forensic ledger')+' · '+a(base+'eclipse_pipeline_audit.py','Reproduce')+' · '+a(base+'calculation_trace.py','Opt-in logger')+' · '+a(base+'validation/eclipse_pipeline.json','Reviewed JSON')+'</p>'
}
function initPipeline(){
 const d=pipeline,lookup=new Map(d.rows.map(x=>[x.k,x]));let rows=[],selected=0
 function choose(i){
  selected=i;const r=rows[i],v=lookup.get(r.k)
  const signed=v.signed||{}
  $('pipelineTrace').innerHTML='<h3>'+ (r.id||r.k)+' · '+r.date+'</h3><p>NASA / frozen: <b>'+r.expected+' / '+r.baseline+'</b> · phase error '+signedNumber(r.phase_error_minutes)+' min'+(v.literal_kind?' · source umbral-only: '+v.literal_kind+' (historical state), '+v.strict_kind+' (strict)':'')+'</p>'+
  table(['Edge','Frozen gap yojana','Signed gap yojana','Native minimum day','Signed minimum day'],Object.entries(v.edges).map(([e,z])=>[e,fx(z.gap,6),signed[e]?fx(signed[e].gap,6):'—',fx(z.day,8),signed[e]?fx(signed[e].day,8):'—']))+
  (v.literal_kind?'<h4>Historical term isolation</h4>'+table(['Terms retained','Classification','Penumbra gap yojana','Umbra gap yojana','Phase shift min'],Object.entries(d.term_rows.find(q=>q.k===r.k).profiles).map(([m,z])=>[termLabels[+m],z.kind,fx(z.edges.penumbra.gap,6),fx(z.edges.outer.gap,6),fx((z.phase-v.day)*1440,3)])):'')+
  '<label>Native checkpoint <select id="pipelineStep">'+Object.keys(v.probes).map(k=>'<option>'+k+'</option>').join('')+'</select></label><div id="pipelineState"></div>'
  function step(){
   const key=$('pipelineStep').value,p=v.probes[key],n=p.state
   $('pipelineState').innerHTML=table(['Quantity','Value'],[
    ['Kali day',fx(p.day,9)],['Elapsed śaka year',p.saka],['Historical corrections (°)',p.corrections_deg.map(x=>fx(x,6)).join(', ')],
    ['Mean Sun / Moon (°)',fx(n.sun_mean,6)+' / '+fx(n.moon_mean,6)],['Mandocca / pāta (°)',fx(n.mandocca,6)+' / '+fx(n.pata,6)],
    ['Sun / Moon manda (°)',fx(n.sun_manda,6)+' / '+fx(n.moon_manda,6)],['First longitude Sun / Moon (°)',fx(n.sun,6)+' / '+fx(n.moon,6)],
    ['First karṇa Sun / Moon (yojana)',fx(n.sun_distance,6)+' / '+fx(n.moon_distance,6)],['First node argument (°)',fx(p.first_node_argument_deg,6)],
    ['Second Moon distance (yojana)',fx(p.second_distance,6)],['Second vikṣepa (°)',fx(p.second_beta_deg,6)],['Shadow diameter (yojana)',fx(p.shadow_diameter_yojana,6)],
    ...Object.entries(p.geometry.gaps).map(([e,g])=>[e+' gap (yojana)',fx(g,6)])])
    log('commentary.pipelineCheckpoint',{k:r.k,checkpoint:key,state:p})
  }
  $('pipelineStep').onchange=step;step()
 }
 function signedNumber(x){return (x>=0?'+':'')+fx(x,6)}
 function draw(){
  const f=$('pipelinePeriod').value
  rows=d.comparisons.filter(r=>f==='all'||f==='open'&&r.baseline!==r.expected||f==='lunar'&&'signed' in r||f==='solar'&&!('signed' in r)||f==='recent'&&r.period==='recent')
  $('pipelineRows').innerHTML=table(['Phase','NASA','Frozen','Literal umbral-only'],rows.map((r,i)=>['<button class="link pipelineCase" data-i="'+i+'">'+(r.id||r.k)+' · '+r.date+'</button>',r.expected,r.baseline,r.literal||'—']))
  all('.pipelineCase').forEach(x=>x.onclick=()=>choose(+x.dataset.i));choose(Math.min(selected,rows.length-1))
 }
 $('pipelinePeriod').onchange=()=>{selected=0;draw()};draw();log('commentary.pipelineAudit',{summary:d.summary,predictions:d.predictions_sha256})
}

const firstSphuta=audit.first_sphuta
finding('Source','First manda karṇa · equal circles and eccentric displacement','AB III.18–19 and Bhāskara I distinguish the equal-radius kakṣyā and pratimaṇḍala and give the offset from the transmitted low/high circle. The literal constant offset qR is a separate geometrical reading, not equivalent to the repeated qK procedure. Parameśvara’s Bhaṭadīpikā III.18–21 corroborates the geometrical construction.','1.10 3.17 3.18 3.19 3.21','firstsphuta','commentary-firstsphuta')
finding('Source','Bhāskara III.21 · recompute until agreement','यावदविशेषः (yāvat aviśeṣaḥ): Bhāskara repeats the centre displacement from current karṇa, then divides R times the bhujā by the settled karṇa. Corrected koṭi determines the geometric quadrant. The complementary inversion is a numerical conditioning control, not a different astronomical correction.','3.18 3.19 3.21','firstsphuta','commentary-firstsphuta')
finding('Calculation','First manda triangle · entire anomaly sweep','5,762 native solar/lunar anomaly samples. The maximum lunar iterative closure is '+firstSphuta.grid.moon.max_iterative_closure.toExponential(3)+' jyā units. Literal bhujā inversion departs from direct lunar manda by up to '+firstSphuta.grid.moon.maxima.direct_bhuja.direct_bhuja.toFixed(3)+'′, complementary inversion by '+firstSphuta.grid.moon.maxima.direct_stable.direct_stable.toFixed(3)+'′. Fixed eccentric centre is a distinct reading, not a rounding correction.','1.10 1.12 3.18 3.19 3.21','firstsphuta','commentary-firstsphuta')
finding('Source','First corrected Moon at the ecliptic node','Bhāskara on IV.3 explicitly subtracts pāta from sphuṭa Moon; Parameśvara says sphuṭacandra at the ecliptic pāta is on the ecliptic. AB I.8 fixes 4½° from the ecliptic, not an explicit mean-circle inclination. Neither commentary authorizes a case-specific node or observer-derived shift.','1.8 4.3 4.48','firstsphuta','commentary-firstsphuta')
finding('Calculation','Two coherent reference-plane coordinates · exact ideal bound','The ecliptic longitude and inclined-circle longitude are distinct coordinates. At the same argument, atan(tan i sin u) and asin(sin i sin u) differ by at most '+firstSphuta.plane_bound.max_difference_arcmin.toFixed(3)+'′ (ideal geometry, not table error). The bound on the height difference at fixed ideal first karṇa is '+firstSphuta.plane_bound.ideal_height_difference_upper.toFixed(3)+' yojana. Exact embedding and common-origin translation are separate geometrical witnesses.','1.8 4.3 4.38 4.39 4.40','firstsphuta','commentary-firstsphuta')
finding('Discrepancy','Uniform joint first-state replay · all lunar/solar controls','Twelve declared profiles, 148 native conjunctions/oppositions each. Frozen combined '+firstSphuta.summary.full.all_matches+'/148; triangle inversion '+firstSphuta.summary.triangle_bhuja.all_matches+'/148, stable triangle '+firstSphuta.summary.triangle_stable.all_matches+'/148, fixed centres '+firstSphuta.summary.fixed_both.all_matches+'/148, exact triangle-plane orbit '+firstSphuta.summary.triangle_plane_orbit.all_matches+'/148. Full repairs and regressions preserved. No constants or prediction formulas altered.','1.8 1.10 3.18 3.19 3.21 4.3 4.38 4.40','firstsphuta','commentary-firstsphuta')
function firstSphutaPanel(){
 const d=firstSphuta,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 const cells=['direct_bhuja','direct_stable','direct_angle','stable_angle','fixed_angle','fixed_karna']
 return '<p><b>All original constants, Kali epoch and both production profiles remain frozen.</b> The source triangle is reconstructed at the native first state. The exact reference-plane embeddings are geometry checks, not new Sanskrit equations.</p>'+
 '<h3>Source witnesses · first corrected state</h3>'+table(['Edition','Sanskrit cue','Reading'],d.later_sources.map(x=>[a(x[3],x[0]),x[1],x[2]]))+
 '<h3>Settled manda triangle · full anomaly sweep</h3><p>Let B=J(anomaly), C=J(90°−anomaly), q=manda circumference/360. Bhāskara’s repeat K=√(B²+(C+qK)²), then first sphuṭa from inverse J(R B/K), with the signed corrected koṭi. Literal equal-radius construction substitutes qR for qK as a separately tested reading.</p>'+
 table(['Quantity','Sun','Moon'],[['Samples',d.grid.sun.samples,d.grid.moon.samples],['Maximum iterations',d.grid.sun.max_steps,d.grid.moon.max_steps],['Iterative closure jyā',d.grid.sun.max_iterative_closure.toExponential(3),d.grid.moon.max_iterative_closure.toExponential(3)],...cells.map(k=>[k.replaceAll('_',' ')+(k==='fixed_karna'?' (jyā)':' (arcmin)'),fx(d.grid.sun.maxima[k][k],6),fx(d.grid.moon.maxima[k][k],6)])])+
 '<h3>Reference-circle geometry</h3><p>From ecliptic first longitude L, β = atan(tan i sin(L−P)). From orbital first longitude, rotate (cos u, sin u cos i, sin u sin i) once about the moving nodal diameter. Compare ideal latitude arguments: maximum difference '+fx(d.plane_bound.max_difference_arcmin,6)+'′ at '+fx(d.plane_bound.arg_deg,6)+'°. These are exact spherical witnesses; the inherited source-table latitude is preserved in historical branches.</p>'+
 '<h3>Uniform replay · 1,776 phase classifications</h3>'+table(['Profile','All','Solar','Lunar','Recent','Repairs / regressions','Max phase shift min'],Object.entries(d.summary).map(([k,v])=>[d.profiles[k],v.all_matches+'/148',v.solar_matches+'/74',v.lunar_matches+'/74',v.recent_matches+'/49',v.repaired.length+' / '+v.regressions.length,fx(v.max_phase_shift_min,3)]))+
 '<h3>NASA reference timing and duration · downstream only</h3><p>All 148 phase errors are evaluated against catalogue phase times. Greatest and lunar durations use the available historical contact-detail subset; matched-contact counts remain visible rather than treating missing contacts as accurate.</p>'+
 table(['Profile','All phase MAE min','Recent phase MAE min','Recent greatest MAE min','Recent lunar U1–U4 MAE min','Recent U2–U3 MAE min','Matched contacts / MAE min'],Object.entries(d.timing.summary.recent).map(([k,v])=>[d.profiles[k],fx(d.timing.summary.all[k].phase_mae_min,3),fx(v.phase_mae_min,3),v.peak_mae_min==null?'—':fx(v.peak_mae_min,3),v.duration_mae_min.outer==null?'—':fx(v.duration_mae_min.outer,3),v.duration_mae_min.inner==null?'—':fx(v.duration_mae_min.inner,3),v.contacts+' / '+(v.matched_contact_mae_min==null?'—':fx(v.matched_contact_mae_min,3))]))+
 '<h3>Inspect first and second state</h3><div class="tools"><label>Phases <select id="firstPeriod"><option value="unresolved">Four frozen discrepancies</option><option value="regressions">Regressions of selected profile</option><option value="lunar">All lunar</option><option value="solar">All solar</option><option value="recent">2025–26</option><option value="all">All 148</option></select></label><label style="max-width:100%">Profile <select id="firstProfile" style="max-width:100%;width:100%">'+Object.entries(d.profiles).map(([k,v])=>'<option value="'+k+'"'+(k==='triangle_stable'?' selected':'')+'>'+v+'</option>').join('')+'</select></label></div><div id="firstRows"></div><div id="firstTrace" aria-live="polite"></div>'+
 '<p>'+a(base+'docs/FIRST_SPHUTA.md','Source and mathematical interpretation')+' · '+a(base+'first_sphuta_audit.py','Reproduce')+' · '+a(base+'validation/first_sphuta.json','Reviewed JSON')+'</p>'
}
function initFirstSphuta(){
 const d=firstSphuta,lookup=new Map(d.rows.map(x=>[x.k,x]));let rows=[],selected=0
 function choose(i){
  selected=i;const r=rows[i],n=lookup.get(r.k),name=$('firstProfile').value,v=n.profiles[name],p=v.state,b=n.profiles.full.state
  const quantities=[['Sun mean °','sun_mean'],['Moon mean °','moon_mean'],['Lunar mandocca °','mandocca'],['Pāta °','pata'],['Lunar anomaly °','moon_anomaly'],['Solar manda °','sun_manda'],['Lunar manda °','moon_manda'],['Corrected koṭi (jyā)','moon_triangle_koti'],['Bhujā (jyā)','moon_triangle_bhuja'],['First sphuṭa °','first_moon'],['Ecliptic longitude reduction °','projection_deg'],['First karṇa yojana','first_moon_karna'],['First vikṣepa °','first_beta'],['First plane-normal height yojana','plane_normal_height'],['Second sphuṭa °','second_moon'],['Second karṇa yojana','second_moon_karna'],['Second vikṣepa °','second_beta'],['Transfer closure yojana','height_transfer_error']]
  $('firstTrace').innerHTML='<h3>'+(r.id||r.angle+'° syzygy')+' · '+r.ut.slice(0,10)+'</h3><p>NASA / frozen / selected: <b>'+r.expected+' / '+r.kinds.full+' / '+r.kinds[name]+'</b> · phase shift '+signed(r.phase_delta_min[name],6)+' min</p>'+
  table(['First-state and transfer quantities','Frozen','Selected'],quantities.map(([q,z])=>[q,fx(b[z],6),fx(p[z],6)]))+
  table(['Edge','Frozen gap yojana','Selected gap yojana','Selected min. β °','Selected min. K yojana','Duration min'],Object.entries(v.edges).map(([e,z])=>[e,signed(n.profiles.full.edges[e].gap,6),signed(z.gap,6),signed(z.state.first_beta,6),fx(z.state.first_moon_karna,6),z.duration==null?'—':fx(z.duration,6)]))
  log('commentary.firstSphutaCase',{k:r.k,profile:name,case:r,phase:p,edges:v.edges})
 }
 function draw(){
  const f=$('firstPeriod').value,name=$('firstProfile').value
  rows=d.comparisons.filter(r=>f==='all'||f==='unresolved'&&r.kinds.full!==r.expected||f==='regressions'&&r.kinds.full===r.expected&&r.kinds[name]!==r.expected||f==='lunar'&&r.angle===180||f==='solar'&&r.angle===0||f==='recent'&&r.period==='recent')
  $('firstRows').innerHTML=rows.length?table(['Phase','NASA','Frozen','Selected','Phase shift min'],rows.map((r,i)=>['<button class="link firstCase" data-i="'+i+'">'+(r.id||r.angle+'°')+' · '+r.ut.slice(0,10)+'</button>',r.expected,r.kinds.full,r.kinds[name],signed(r.phase_delta_min[name],6)])):'<p>No phases meet this filter.</p>'
  all('.firstCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(Math.min(selected,rows.length-1));else $('firstTrace').textContent=''
 }
 $('firstPeriod').onchange=()=>{selected=0;draw()};$('firstProfile').onchange=draw;draw()
 log('commentary.firstSphutaAudit',{summary:d.summary,cases:d.cases,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const jointSphuta=audit.joint_sphuta
finding('Source','Yuktidīpikā IV.12–14 · common solar-axis displacement','The second Sun–Moon correction is explained as a displacement along the solar-shadow line. VIII.1–3 gives signed radial and transverse components before finding the second karṇa. Exact common-origin 3D translation is a mathematical witness, not an additional transmitted predictive formula.','4.3 4.38 4.39 4.40','jointsphuta','commentary-jointsphuta')
finding('Source','First sphuṭa for pāta; second sphuṭa for apparent longitude','VIII.6–7: द्वितीयस्फुटं विना. Use first ecliptic longitude for lunar nodal argument; the direct first latitude is transferred by K₁/K₂. Yuktidīpikā IV.61–67 distinguishes a conditional mean-circle latitude construction, not a universal substitution.','1.8 4.3 4.34 4.48','jointsphuta','commentary-jointsphuta')
finding('Calculation','Exact translation preserves complete transverse shadow-axis height','3,423 geometric witnesses: K₂ sin β₂=K₁ sin β₁ under the exact translation and whole perpendicular shadow-axis height also remains invariant. Closure 3.94e−11 yojana. All four exact-vector inverse edge shifts under 0.008 yojana; 144/148 classes unchanged.','4.3 4.38 4.39 4.40 4.41','jointsphuta','commentary-jointsphuta')
finding('Discrepancy','Three of four failures cannot clear under any transmitted amplitude','At fixed native first state, monotonic exact tangent gap over the entire allowed ±1719 yojana half-jyā displacement gives maxima −13.837, −4.214 and −57.272 yojana on May 5 2023, Sep 29 2023 and Oct 17 2024; literal first latitude also fails all three. No amplitude was changed; this is a necessary constrained bound.','4.3 4.34 4.38 4.39 4.40 4.41 4.48','jointsphuta','commentary-jointsphuta')
finding('Discrepancy','Conditional mean-circle nodal reading is not a universal cure','YD IV.65 specifies mean longitude only when inclination prescribed on planet circle. Tested uniformly, it repairs May 5 and Sep 29 2023 but causes twelve regressions (134/148); cannot establish the required convention for AB. The second-sphuṭa argument negative control repairs none.','1.8 4.3 4.34 4.38 4.48','jointsphuta','commentary-jointsphuta')
finding('Discrepancy','Uniform jyā and literal geometry do not resolve the four residuals','Govinda interpolation across all coupled terms shifts first phase by at most 1.264 min, with 143/148 rather than 144/148; 2026-02-17 annular becomes partial. All eight alternatives preserve their first/second phase roots numerically. The exact inverse vector witness retains 49/49 recent; no new correction promoted.','1.12 4.3 4.34 4.38 4.39 4.40 4.41','jointsphuta','commentary-jointsphuta')
function jointSphutaPanel(){
 const d=jointSphuta,base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p><b>Original constants and both existing predictors remain frozen.</b> Eight uniform alternatives and one baseline were replayed on all 148 syzygies; no reference inputs enter the native pass.</p>'+
 '<h3>Original Sanskrit and later commentary witnesses</h3>'+table(['Passage','Sanskrit cue','Reading'],d.later_sources.map(r=>[a(r[3],r[0]),r[1],r[2]]))+
 '<h3>Exact common-origin translation</h3><p>In solar-aligned coordinates, compute (x,y,z) from first longitude and latitude. Translate to (x+A,y,z) with A = J(90°−(Sun−mandocca))/2. K₂ is the new norm; z = K₂ sin β₂ = K₁ sin β₁, and h = √(y²+z²) remains unchanged. This geometric witness holds across '+d.vector_witnesses+' states with maximum transverse closure '+d.max_transverse_closure.toExponential(3)+' yojana.</p>'+
 '<h3>Full allowed amplitude · necessary clearance</h3><p>At each frozen native first state, exact tangent clearance is monotonic over A ∈ [−1719,+1719] yojana. A negative best gap proves overlap at that instant for every allowed A; not a fitted correction.</p>'+
 table(['Date','Edge','Source A yojana','Max gap inverse','Max gap direct','Obstruction'],d.cases.map(r=>[r.ut.slice(0,10),r.edge,signed(r.amplitude_bounds.inherited.source_amplitude,3),signed(r.amplitude_bounds.inherited.best_possible_gap,3),signed(r.amplitude_bounds.literal.best_possible_gap,3),r.amplitude_bounds.inherited.obstruction?'Yes':'No']))+
 '<h3>Uniform profile replay</h3>'+table(['Profile','All','Lunar','Solar','Recent','Repairs / regressions'],Object.entries(d.summary).map(([k,v])=>[d.profiles[k],v.all_matches+'/148',v.lunar_matches+'/74',v.solar_matches+'/74',v.recent_matches+'/49',v.repaired+' / '+v.regressed]))+
 '<h3>Inspect source states and contact boundaries</h3><div class="tools"><label>Phases <select id="jointPeriod"><option value="unresolved">Four unresolved</option><option value="lunar">All lunar</option><option value="solar">All solar</option><option value="recent">2025–26</option><option value="all">All 148</option></select></label><label>Profile <select id="jointProfile">'+Object.entries(d.profiles).map(([k,v])=>'<option value="'+k+'"'+(k==='vector_inverse'?' selected':'')+'>'+v+'</option>').join('')+'</select></label></div><div id="jointRows"></div><div id="jointTrace" aria-live="polite"></div>'+
 '<p>'+a(base+'docs/JOINT_SPHUTA.md','Source, proof and limitations')+' · '+a(base+'joint_sphuta_audit.py','Reproduce')+' · '+a(base+'validation/joint_sphuta.json','Reviewed JSON')+'</p>'
}
function initJointSphuta(){
 const d=jointSphuta;let rows=[],selected=0
 function choose(i){
  selected=i;const r=rows[i],n=d.rows.find(x=>x.k===r.k),name=$('jointProfile').value,v=n.profiles[name],p=v.state_at_phase
  $('jointTrace').innerHTML='<h3>'+(r.id||r.angle+'° syzygy')+' · '+r.ut.slice(0,10)+'</h3>'+
  table(['Quantity','Value'],[['NASA / frozen / selected',r.expected+' / '+r.kinds.full+' / '+r.kinds[name]],['Phase shift from frozen min',signed(r.phase_delta_min[name],6)],...(p?[['First sphuṭa / second sphuṭa °',fx(p.first_moon,6)+' / '+fx(p.moon,6)],['Pāta / argument °',fx(p.node,6)+' / '+signed(p.argument,6)],['First / second karṇa yojana',fx(p.K1,6)+' / '+fx(p.M,6)],['First / second vikṣepa ′',signed(p.first_beta*60,6)+' / '+signed(p.beta*60,6)],['Half-koṭijyā A yojana',signed(p.amplitude,6)],...(p.first_height==null?[]:[['First / second transverse height yojana',fx(p.first_height,9)+' / '+fx(p.second_height,9)]])]:[])])+
  table(['Edge','Frozen gap yojana','Selected gap yojana','Duration min'],Object.entries(v.edges).map(([e,z])=>[e,signed(n.profiles.full.edges[e].gap,6),signed(z.gap,6),z.duration==null?'—':fx(z.duration,6)]))+
  (r.angle?table(['Edge','Source A','Max possible gap inverse','Max possible gap direct'],Object.entries(n.bounds).map(([e,z])=>[e,signed(z.inherited.source_amplitude,3),signed(z.inherited.best_possible_gap,6),signed(z.literal.best_possible_gap,6)])):'')
  log('commentary.jointSphutaCase',{k:r.k,profile:name,case:r,phase:p,edges:v.edges})
 }
 function draw(){
  const f=$('jointPeriod').value,name=$('jointProfile').value
  rows=d.comparisons.filter(r=>f==='all'||f==='unresolved'&&r.kinds.full!==r.expected||f==='lunar'&&r.angle===180||f==='solar'&&r.angle===0||f==='recent'&&r.period==='recent')
  $('jointRows').innerHTML=table(['Date / event','NASA','Frozen','Selected','Phase shift min'],rows.map((r,i)=>['<button class="link jointCase" data-i="'+i+'">'+(r.id||r.angle+'°')+' · '+r.ut.slice(0,10)+'</button>',r.expected,r.kinds.full,r.kinds[name],signed(r.phase_delta_min[name],6)]))
  all('.jointCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(Math.min(selected,rows.length-1))
 }
 $('jointPeriod').onchange=()=>{selected=0;draw()};$('jointProfile').onchange=draw;draw()
 log('commentary.jointSphutaAudit',{summary:d.summary,cases:d.cases,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}
finding('Calculation','Date-dependent obliquity is a common rotation, not a lunar eclipse repair','I.8 and IV.3 separate 24° apakrama and 4½° vikṣepa. Fresh signed-cone replay of all 74 lunar phases: 286 native checkpoints and 180 transfers; VCW mean obliquity of date applied to both vectors leaves 70/74 unchanged. The deliberately invalid mixed-frame control gives 64/74, six regressions and no repairs. No source constants changed.','1.8 4.2 4.3 4.30 4.39 4.40 4.41 4.42 4.46 4.48','obliquity','commentary-obliquity')
function obliquityFocusPanel(){
 const d=audit.lunar_obliquity_focus,s=d.summary,b='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<h3 id="obliquityFocusHeading">Date-dependent apakrama: focused lunar recheck</h3><p>Native 24° unchanged. Independent mean obliquity of date '+fx(s.eps_range_deg[0],6)+'–'+fx(s.eps_range_deg[1],6)+'° used solely as a common coordinate rotation. '+s.phases+' lunar phases; '+s.native_checkpoints+' checkpoints; '+s.transfers+' transfers. All classifications unchanged at '+s.native_matches+'/'+s.phases+'. Maximum contact difference '+fx(s.max_common_contact_delta_sec,8)+' seconds. Deliberately invalid mixed frames: '+s.scans.invalid_mixed.matches+'/'+s.phases+'; six regressions, no repairs.</p>'+
 table(['Date','Boundary','Native gap yojana','Common rotation gap yojana','Moon declination change ′'],d.cases.map(r=>{const e=r.expected==='none'?'penumbra':'outer';return [r.date,e,fx(r.native_edges[e].gap,6),fx(r.profiles.common_vcw.edges[e].gap,6),fx(r.declination_delta_moon_arcmin,6)]}))+
 '<p>'+a(b+'docs/OBLIQUITY.md','Source and decision ledger')+' · '+a(b+'lunar_obliquity_focus.py','Reproduce')+' · '+a(b+'validation/lunar_obliquity_focus.json','Reviewed JSON')+'</p>'
}
function obliquityPanel(){
 const d=obliquityAudit,b=d.boundary,g=d.grid
 const base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 const year=y=>y<=0?(1-y)+' BCE':y+' CE'
 const yr=y=>year(Math.round(y))
 return '<p><b>Original constants remain frozen.</b> Solar tilt, lunar ecliptic latitude and lunar equatorial declination are separate. Modern references never enter the predictor; no observer is used.</p>'+
 '<h3>Original Sanskrit and commentary witnesses</h3>'+table(['Passage','Sanskrit cue','Reading'],d.sources.map(r=>[a(r[3],r[0]),r[1],r[2]]))+
 '<h3>Native node and pole construction</h3>'+table(['Quantity','Value'],[['Solar apakrama °',b.obliquity_deg],['Maximum lunar vikṣepa °',b.inclination_deg],['Solar apakrama jyā',b.solar_jya],['Tabular inverse °',b.inverse_table_deg],['Modern arcsin of tabular jyā °',fx(b.modern_inverse_of_table_deg,6)],['Retrograde pāta revolutions',b.node_revs],['Nodal period days',b.node_period_days+' = '+fx(b.node_period_days_float,6)],['Kali / 3600-year pāta °',b.kali_node+' / '+b.checkpoint_node],['Grid samples',g.samples],['Exact lunar max-declination range °',g.exact_min+' … '+g.exact_max],['Max table difference ′',fx(g.max_table_difference_arcmin,6)],['Max normal closure °',g.max_pole_closure_deg.toExponential(3)]])+
 '<p>A = J(ε)J(90−i)/R, B = J(90−ε)J(i)J(90−Ω)/R², C = J(i)J(Ω)/R; K = √((A+B)²+C²). Inverse-jyā K gives maximum lunar declination, not a new value of solar ε. Inclined-circle phase offset is not a correction to the eclipse phase.</p>'+
 '<div class="tools"><label>Native pāta ° <input id="obliquityNode" type="range" min="0" max="360" step="1" value="180"></label><span id="obliquityNodeValue">180°</span></div><div id="obliquityPole" aria-live="polite"></div>'+
 '<h3>Reference-only BCE chronology</h3><p>Laskar 1986 Table 8 and Vondrák et al. 2011 Eq. 10/Table 3, nominal Julian years; search 5001 BCE–2026 CE. Rounding interval is clipped at search start. No independent calendar date follows from 24°.</p>'+
 table(['Model','Exact 24° crossing','Whole-degree rounding interval','Count','3102 BCE offset ′','499 CE offset ′'],d.chronology.map(r=>[r.model,r.exact_crossings.map(yr).join(', '),r.degree_rounding_years.map(year).join(' – '),r.degree_rounding_count,signed(r.kali_error_arcmin,6),signed(r.year499_error_arcmin,6)]))+
 '<h3>29 epoch windows · 464 native scheduled DE441 comparisons</h3>'+table(['Epoch','Laskar °','VCW °','Pāta–Sun mean residual °','Lunar β MAE ′'],d.epoch_reference.map(r=>[year(r.year),fx(r.laskar_deg,6),fx(r.vcw_deg,6),signed(r.pata_sun_residual_deg.mean,3),fx(r.beta_residual_arcmin.mae,3)]))+
 '<p>'+d.reference_caveat+'</p>'+
 '<h3>Native finite-cone rotation and negative control</h3>'+table(['Window','Baseline','Rotated','Lunar baseline','Lunar meridian control','Phase MAE min'],Object.entries(d.summary).map(([w,r])=>[w,r.baseline_matches+'/'+r.count,r.rotated_matches+'/'+r.count,r.lunar_baseline_matches+'/'+r.lunar_count,r.lunar_meridian_control_matches+'/'+r.lunar_count,fx(r.timing_mae_min,6)]))+
 '<p>'+d.rotation_checks+' same-clock witnesses; max rotated cone difference '+d.max_rotation_error_yojana.toExponential(3)+' yojana, max contact shift '+fx(d.max_contact_shift_seconds,8)+' s. Invalid ordinary declination subtraction up to '+fx(g.max_declination_subtraction_error_arcmin,3)+'′ on native grid; not installed.</p>'+
 '<h3>Unresolved local shadow thresholds</h3>'+table(['NASA date','NASA / native','Native edge gap yojana','Extra |β| to tangency ′','Native equinox distance °'],d.unresolved.map(r=>{const e=r.boundaries[r.expected==='none'?'penumbra':'outer'];return [r.ut.slice(0,10),r.expected+' / '+r.kind,signed(e.baseline_gap_yojana,3),signed(e.increase_abs_beta_to_boundary_arcmin,3),fx(r.native_equinox_distance_deg,3)]}))+
 '<p>'+d.season_pattern.near_count+' of '+d.season_pattern.total_lunar+' lunar phases in two native ±30° equinoctial sectors, with '+d.season_pattern.near_mismatches+' mismatches inside and '+d.season_pattern.outside_mismatches+' outside. Local tangency sensitivity is not a sufficient global correction; longitude sectors are not independently dated tropical seasons.</p>'+
 '<h3>Inspect eclipse plane and inverse threshold</h3><div class="tools"><label>Cases <select id="obliquityPeriod"><option value="unresolved">Four unresolved</option><option value="lunar">All lunar phases</option><option value="recent">2025–26</option><option value="all">2021–26</option></select></label></div><div id="obliquityRows"></div><div id="obliquityTrace" aria-live="polite"></div>'+
 lunarBoundaryPanel()+obliquityFocusPanel()+
 '<p>'+a(base+'docs/OBLIQUITY.md','Detailed source ledger')+' · '+a(base+'obliquity_audit.py','Reproducible audit')+' · '+a(base+'validation/obliquity.json','Reviewed JSON')+'</p>'
}
function initObliquity(){
 const d=obliquityAudit;let rows=[]
 function pole(){
  const r=d.grid.rows[+$('obliquityNode').value]
  $('obliquityNodeValue').textContent=r.node+'°'
  $('obliquityPole').innerHTML=table(['Quantity','Value'],[['Exact maximum lunar declination °',fx(r.exact_max_declination_deg,6)],['Source jyā maximum declination °',fx(r.table_max_declination_deg,6)],['Declination-circle phase offset °',signed(r.exact_orbit_phase_offset_deg,6)],['A / B / C / K jyā',[r.table_A,r.table_B,r.table_C,r.table_K].map(x=>fx(x,6)).join(' / ')]])
  log('commentary.obliquityPole',r)
 }
 function choose(i){
  const r=rows[i],n=d.rows.find(x=>x.k===r.k)
  $('obliquityTrace').innerHTML='<h3>'+(r.id||r.angle+'° syzygy')+' · '+r.ut.slice(0,10)+'</h3>'+table(['Quantity','Value'],[['NASA / native / rotated class',r.expected+' / '+r.kind+' / '+r.rotated_kind],['Native UT',n.ut],['Sun / Moon / pāta °',[n.sun,n.moon,n.pata].map(x=>fx(x,6)).join(' / ')],['Native β ′',signed(n.beta_arcmin,6)],['Ordinary Moon / ecliptic declination °',fx(n.declination_moon_deg,6)+' / '+fx(n.declination_ecliptic_deg,6)],['Meridian subtraction minus β ′',signed(n.meridian_error_arcmin,6)],['Max contact shift s',fx(r.max_contact_shift_seconds,8)],['Timing residual min',signed(r.timing_min,6)]])+
  (r.boundaries?table(['Edge','Gap yojana','Native β ′','Target |β| ′','Extra |β| ′'],Object.entries(r.boundaries).map(([k,v])=>[k,signed(v.baseline_gap_yojana,6),v.beta_arcmin==null?'—':signed(v.beta_arcmin,6),v.target_abs_beta_arcmin==null?'—':fx(v.target_abs_beta_arcmin,6),v.increase_abs_beta_to_boundary_arcmin==null?'—':signed(v.increase_abs_beta_to_boundary_arcmin,6)])):'')
  log('commentary.obliquityCase',{row:r,native:n})
 }
 function draw(){
  const p=$('obliquityPeriod').value
  rows=d.phase_comparison.filter(r=>p==='all'||p==='recent'&&r.period==='recent'||p==='lunar'&&r.angle===180||p==='unresolved'&&r.kind!==r.expected)
  $('obliquityRows').innerHTML=table(['Date / event','NASA','Native','Rotated','Meridian control','β ′'],rows.map((r,i)=>['<button class="link obliquityCase" data-i="'+i+'">'+(r.id||r.angle+'°')+' · '+r.ut.slice(0,10)+'</button>',r.expected,r.kind,r.rotated_kind,r.angle?r.meridian_control_kind:'—',signed(r.beta_arcmin,3)]))
  all('.obliquityCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(0)
 }
 $('obliquityNode').oninput=pole;pole();$('obliquityPeriod').onchange=draw;draw()
 log('commentary.lunarBoundaryAudit',{summary:lunarBoundary.summary,controls:lunarBoundary.control_eliminators,hash:lunarBoundary.predictions_sha256})
 log('commentary.obliquityAudit',{summary:d.summary,chronology:d.chronology,hash:d.predictions_sha256,frozen:d.frozen_sha256})
}

const solarManda=audit.solar_manda
finding('Source','Bhāskara I · supplementary solar mandocca period','I.9–10 commentary, cached lines 919–955: savituḥ ... aṣṭasaptatibhāgāḥ; aṣṭikṛtādryaṣṭinavājaiḥ ... viśvān ... bhagaṇān. Shukla (1976) Table 8 reads 13 revolutions in 119,167,416,000 years. The printed edition reading is used, not an independent manuscript collation.','1.9 1.10','solarmanda','commentary-solarmanda')
finding('Calculation','Solar mandocca reproduces 78° at the historical checkpoint','The supplementary period equals 60 × 1,986,123,600 years. Thus 13 × 360/60 = 78° at 3600 elapsed Kali years. Kali zero −0.509″ and 2026 +0.216″ relative to 78°. This constructed traditional rate is not a root revolution count; never installed.','1.3 1.4 1.9 1.10','solarmanda','commentary-solarmanda')
finding('Calculation','Direct signed jyā and inverse arc coincide for the Sun','MB IV.4–6 and Govindasvāmin IV.19–22: q = 3/80, R = 3438, qR = 128.925 below the first jyā 225; the inverse first segment is linear. All 2881 anomaly samples agree within 4.14e−13′. No timing or classification change.','1.10 1.12 3.21 3.22','solarmanda','commentary-solarmanda')
finding('Discrepancy','Fixed eccentric circle is a distinct interpretation control','III.18–19 and Nīlakaṇṭha, MB IV.9–12 and Govindasvāmin: fixed-offset circle vs repeatedly scaled epicycle. The maximum equation difference is 2.450′, karṇa difference 5.385 jyā. Original-circle equivalence is not exact under interpolation; this does not establish a new correction.','1.10 3.18 3.19 3.21 3.22','solarmanda','commentary-solarmanda')
finding('Pattern','Reference-only solar amplitude dominates orientation','49 independent same-clock DE441 EMB osculating proxy samples: amplitude/native-shape MAE 9.256′, orientation 1.324′, higher order 0.768′, total 9.280′. Closure is exact to rounding. Modern proxy decomposition is never used in root prediction.','1.9 1.10 3.18 3.19 3.21 3.22','solarmanda','commentary-solarmanda')
finding('Pattern','The sampled solar amplitude discrepancy grows over epochs','464 pre-scheduled samples in 29 windows. Reference first harmonic amplitude averages 127.072′ at Kali zero, 119.089′ at the 499 CE window and 114.562′ in 2026 vs frozen 128.925′. Amplitude/native-shape MAE 1.217′, 6.442′ and 8.719′ respectively. These are sparse osculating proxies, not a fitted secular law.','1.3 1.4 1.9 1.10 3.21 3.22','solarmanda','commentary-solarmanda')
finding('Discrepancy','Solar geometry and mandocca controls do not resolve eclipses','592 native full-cone runs, frozen before NASA comparison. All controls preserve 49/49 recent and 144/148 extended classifications. Fixed circle changes extended MAE by −0.005 min; traditional mandocca shifts roots by at most 0.018 s. No correction installed; four extended mismatches and timing bias remain open.','1.9 1.10 3.21 3.22 4.37 4.41','solarmanda','commentary-solarmanda')
function solarMandaPanel(){
 const d=solarManda,g=d.grid,b=d.source_boundary
 const base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p><b>No new correction installed.</b> Original solar circumference, apsis, epoch and the entire predictive baseline remain frozen. Modern osculating elements are downstream references only.</p>'+
 '<h3>Original sources</h3>'+table(['Passage','Sanskrit cue','Reading'],d.sources.map(r=>[a(r[3],r[0]),r[1],r[2]]))+
 '<h3>Supplementary mandocca chronology · excluded from prediction</h3><p>13 turns in 119,167,416,000 years, exactly sixty times the 499 CE kalpa-year count. Traditional construction, not an independently inferred actual rate.</p>'+table(['Checkpoint','Longitude °','Offset from 78° ″'],Object.entries(b.checkpoints).map(([k,v])=>[k,fx(v.deg,9),signed(v.offset_arcsec,6)]))+
 '<h3>Native geometry</h3><p>q = 3/80; J = source jyā. Direct arc −qJ(A)/60 equals the tabular inverse in the first cell. The fixed-offset control has x = R + qJ(90°−A), y = qJ(A), K = √(x²+y²), E = −J⁻¹(Ry/K). The original combined solution remains unchanged.</p>'+table(['Profile','Maximum |E| ′','Max shift ′','Max karṇa shift'],Object.keys(g.amplitudes_arcmin).map(k=>[k,fx(g.amplitudes_arcmin[k],6),fx(g.max_eq_shift_arcmin[k],9),fx(g.max_karna_shift[k],6)]))+
 '<p>'+g.samples+' anomaly samples; repeated distance scaling converges within '+g.max_iterations+' iterations, with maximum difference '+fx(g.max_iterated_karna_difference,6)+' jyā from the closed-form karṇa.</p>'+
 '<h3>NASA downstream comparison</h3>'+table(['Window','Profile','MAE min','Max shift s','Classes'],Object.entries(d.summary).flatMap(([k,v])=>Object.entries(v.profiles).map(([p,r])=>[k,p,fx(r.mae,6),fx(r.max_shift_seconds,6),r.class_matches+' / '+v.count])))+
 '<h3>Reference-only decomposition · 49 recent samples</h3><p>E(Aₙ)−Eᵣ = [E(Aₙ)−E(Aᵣ)] + [E(Aᵣ)−H] + [H−Eᵣ], H = −2e sin(Aᵣ) in radians. Terms close pointwise; absolute means are not additive. '+d.reference_caveat+'</p>'+table(['Component','Signed mean','MAE','Range'],Object.entries(d.reference_summary).map(([k,v])=>[k,signed(v.mean,6),fx(v.mae,6),signed(v.min,3)+' … '+signed(v.max,3)]))+
 '<h3>29 sampled epoch windows · 464 samples</h3>'+table(['Year','Reference amplitude ′','Orientation MAE ′','Amplitude/shape MAE ′','Total MAE ′'],d.epochs.map(r=>[r.year,fx(r.reference_first_harmonic_amplitude_arcmin.mean,3),fx(r.orientation_arcmin.mae,3),fx(r.amplitude_and_native_shape_arcmin.mae,3),fx(r.residual_arcmin.mae,3)]))+
 '<h3>Inspect phase residuals</h3><div class="tools"><label>Window <select id="solarMandaPeriod"><option value="recent">2025–26</option><option value="all">2021–26</option></select></label></div><div id="solarMandaRows"></div><div id="solarMandaTrace" aria-live="polite"></div>'+
 '<p>'+a(base+'docs/SOLAR_MANDA.md','Detailed source ledger')+' · '+a(base+'solar_manda_audit.py','Reproducible audit')+' · '+a(base+'validation/solar_manda.json','Reviewed JSON')+'</p>'
}
function initSolarManda(){
 const d=solarManda;let rows=[]
 function choose(i){
  const r=rows[i],p=d.rows.find(v=>v.k===r.k).profiles
  $('solarMandaTrace').innerHTML='<h3>'+(r.id||r.angle+'° syzygy')+' · '+r.ut.slice(0,10)+'</h3>'+table(['Profile','Native UT','Solar correction ′','Karṇa distance','Phase residual min','Shift s'],Object.entries(p).map(([k,v])=>[k,v.ut,signed(v.solar.sun_manda*60,6),fx(v.solar.sun_distance,6),signed(r.errors_min[k],6),signed(r.shifts_seconds[k],6)]))+
  '<p>NASA reference UT: '+r.ut+' · expected class '+(r.expected??'—')+'</p>'
  log('commentary.solarMandaCase',{row:r,native:p})
 }
 function draw(){
  rows=d.phase_comparison.filter(r=>$('solarMandaPeriod').value==='all'||r.period==='recent')
  $('solarMandaRows').innerHTML=table(['Date / event','NASA class','Combined class','Combined min','Fixed circle shift s','Mandocca shift s'],rows.map((r,i)=>['<button class="link solarMandaCase" data-i="'+i+'">'+(r.id||r.angle+'°')+' · '+r.ut.slice(0,10)+'</button>',r.expected??'—',r.kinds.combined??'—',signed(r.errors_min.combined,3),signed(r.shifts_seconds.fixed_circle,3),signed(r.shifts_seconds.muktaka_control,6)]))
  all('.solarMandaCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(0)
 }
 $('solarMandaPeriod').onchange=draw;draw()
 log('commentary.solarMandaAudit',{grid:d.grid,summary:d.summary,prediction:d.predictions_sha256,frozen:d.frozen_sha256})
}

const meanClock=audit.mean_clock
finding('Source','Bhāskara I · one common denominator for the calendar','III.3,5–6,10: viśeṣaśeṣāḥ, adhikavarṣāṇi, ekopāyatā. Use the difference of the original revolution counts; retain the fractional shares before combining intercalary months and avama. Complete 7,296-line source digest was checked.','1.3 1.4 1.5 3.3 3.5 3.6 3.10','meanclock','commentary-meanclock')
finding('Calculation','Every elapsed dawn reconstructs without a discrepancy','1,872,939 integer dawns from Kali day 0 through day 1,872,938, with zero omitted-tithi, tithi-to-day, or month-carry closure failures. 936,373 required a whole-month carry when combining fractional solar and excess months. The first carry is at day 30; it is not a new month to be inserted.','1.3 1.4 3.3 3.5 3.6','meanclock','commentary-meanclock')
finding('Source','Parameśvara · completed Śaka years and the later correction','Siddhāntadīpikā after MB V.77 vv.5–7,93–94. Moon −36/425′, apsis −65/134′, eastward pāta −143/384′ per completed year after Śaka 444; the Sun is excluded. Later corrections are explicitly contemplated. The known historical checkpoint is day 1,651,700.','1.3 1.4 1.5 3.5 3.17','meanclock','commentary-meanclock')
finding('Discrepancy','Sub-year sensitivity cannot explain the phase bias','Fractional-year extension bounds the mean-relative change by 5.082″ and shifts the 148 phase roots by at most 15.468 seconds. Recent combined MAE 30.544→30.627 min, slightly worse; no eclipse class changes or repairs. Not a transmitted fractional-year instruction and not adopted.','1.3 1.4 3.5 3.21 4.37','meanclock','commentary-meanclock')
finding('Pattern','Mean-relative residual across nine epoch windows','144 same-clock DE441 samples at fixed intervals, not observations used to initialize the engine. Strict root circular mean residual +4.450′ in 600 CE and +112.123′ in 2026; historical −2.136′ and −15.248′ respectively. Sampled residual becomes progressively more negative after 1400; two-body osculating means are only proxies.','1.3 1.4 1.5 3.3 3.5 3.17','meanclock','commentary-meanclock')
finding('Source','Dṛggaṇita is a distinct observational canon','I.i.10–24, I.ii.1–2, Sarma 1963 pp.2–5. New multipliers, divisors, and Kali-zero dhruvas: the printed p.5 confirms solar +20′22″ and lunar +3°15′02″. Difference +2°54′40″, not common yaw. All four leading motion ratios differ exactly from ABH. Earlier print/OCR ratios cross-checked against dual-notation transcription; no independent manuscript collation. Not installed.','1.3 1.4 1.5 3.5 3.17','meanclock','commentary-meanclock')
finding('Discrepancy','Mean-clock question closed; eclipse timing remains open','No new permissible correction. Strict ABH_ROOT immutable. Combined historical finite-tangent 144/148 full taxonomy and 49/49 recent classes retained, with 30.544 min recent timing MAE. The separate limited hybrid taxonomy remains 146/148. No fitted rates, reference offsets, or observational state.','1.3 1.4 3.5 3.21 4.37 4.41','meanclock','commentary-meanclock')
function meanClockPanel(){
 const d=meanClock,c=d.calendar,n=d.source_boundary
 const base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p><b>No new correction installed.</b> Exact calendar arithmetic, source-year sensitivity, and independent downstream proxy comparison.</p>'+
 '<h3>Source witnesses</h3>'+table(['Passage','Sanskrit cue','Reading'],d.sources.map(r=>[a(r[3],r[0]),r[1],r[2]]))+
 '<h3>Exact calendar count ledger</h3>'+table(['Quantity','Value'],[['Civil days / yuga',c.civil_days],['Synodic months',c.synodic_months],['Tithis',c.tithis],['Adhikamāsa',c.adhikamasa],['Avama',c.avama],['Elapsed dawns checked',c.dawns_checked],['Carry days',c.month_carry_days],['Closure failures',c.omitted_tithi_closure_failures+c.reconstructed_day_failures+c.month_carry_failures],['Year / month / tithi, exact days',c.source_year_days+' / '+c.source_month_days+' / '+c.source_tithi_days]])+
 table(['Day','Solar months','Excess months','Lunar months','Carry','Tithis','Avama','Recovered day'],c.trace.map(r=>[r.day,r.solar_months,r.adhikamasa,r.lunar_months,r.month_carry,r.tithis,r.avama,r.reconstructed_day]))+
 '<p>Carry: floor((solar remainder + excess remainder) / D). Omitted tithi: completed tithi − avama = d. At each integer dawn, d = ceil(completed tithi × D/T).</p>'+
 '<h3>NASA downstream timing comparison</h3>'+table(['Window','Strict root MAE min','Historical MAE min','Fractional control MAE min','Max shift s','Historical / control classes'],Object.entries(d.summary).map(([k,v])=>[k,fx(v.profiles.root.mae_min,3),fx(v.profiles.annual.mae_min,3),fx(v.profiles.fractional_control.mae_min,3),fx(v.max_shift_seconds,3),v.profiles.annual.class_matches+' / '+v.profiles.fractional_control.class_matches+' of '+v.count]))+
 '<p>The control is not adopted. Incomplete solar year can change mean-relative elongation by at most '+fx(n.max_unfinished_year_mean_relative_arcsec,3)+'″.</p>'+
 '<h3>DE441 sampled mean-relative residual</h3><p>16 fixed samples per window; instantaneous two-body osculating proxy, not unique mean elements. No fitted rate.</p>'+
 table(['Year','Root circular mean ′','Historical circular mean ′','Mean historical correction ′','Root sample range ′'],d.epoch_comparison.map(r=>[r.year,signed(r.root_circular_mean_arcmin,3),signed(r.historical_circular_mean_arcmin,3),signed(r.mean_correction_arcmin,3),fx(r.root_spread_arcmin,3)]))+
 '<h3>Dṛggaṇita source boundary — excluded from prediction</h3>'+table(['Body','ABH turns/day','Dṛggaṇita leading turns/day','Difference ′/day'],n.leading_ratios.map(r=>[r.body,r.arya_turns_day,r.drgganita_leading_turns_day,signed(r.difference_arcmin_day,9)]))+
 '<p>Kali-zero additive Sun +20′22″, Moon +3°15′02″; relative difference +2°54′40″ versus ABH zero. Other correction periods are not applied.</p>'+
 '<h3>Inspect phase residuals</h3><div class="tools"><label>Window <select id="meanClockPeriod"><option value="recent">2025–26</option><option value="all">2021–26</option></select></label></div><div id="meanClockRows"></div><div id="meanClockTrace" aria-live="polite"></div>'+
 '<p>'+a(base+'docs/MEAN_CLOCK.md','Detailed source audit')+' · '+a(base+'mean_clock_audit.py','Reproducible diagnostic')+' · '+a(base+'validation/mean_clock.json','Reviewed JSON')+'</p>'
}
function initMeanClock(){
 const d=meanClock;let rows=[]
 function choose(i){
  const r=rows[i],p=d.rows.find(v=>v.k===r.k).profiles
  $('meanClockTrace').innerHTML='<h3>'+(r.id||r.angle+'° syzygy')+' · '+r.ut.slice(0,10)+'</h3>'+table(['Quantity','Value'],[['Reference UT',r.ut],['Strict root UT',p.root.ut],['Historical root UT',p.annual.ut],['Fractional control UT',p.fractional_control.ut],['Fractional shift seconds',signed(r.fractional_shift_seconds,3)],['Historical completed Śaka year',p.annual.saka],['Historical mean Moon / apsis / pāta corrections ′',p.annual.correction_arcmin.map(x=>signed(x,6)).join(' / ')],['Fractional control corrections ′',p.fractional_control.correction_arcmin.map(x=>signed(x,6)).join(' / ')],['Historical phase residual min',signed(r.errors_min.annual,3)],['Fractional control residual min',signed(r.errors_min.fractional_control,3)]])
  log('commentary.meanClockCase',{row:r,native:p})
 }
 function draw(){
  rows=d.phase_comparison.filter(r=>$('meanClockPeriod').value==='all'||r.period==='recent')
  $('meanClockRows').innerHTML=table(['Date / event','NASA class','Historical class','Historical residual min','Fractional shift s'],rows.map((r,i)=>['<button class="link meanClockCase" data-i="'+i+'">'+(r.id||r.angle+'°')+' · '+r.ut.slice(0,10)+'</button>',r.expected??'—',r.kinds.annual??'—',signed(r.errors_min.annual,3),signed(r.fractional_shift_seconds,3)]))
  all('.meanClockCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(0)
 }
 $('meanClockPeriod').onchange=draw;draw()
 log('commentary.meanClockAudit',{calendar:d.calendar,summary:d.summary,prediction:d.predictions_sha256,frozen:d.frozen_sha256})
}

const lunarProjection=audit.lunar_projection
finding('Source','IV.3 · lunar circle is distinct from the ecliptic','apamaṇḍalasya candraḥ pātāt; tasmin candramāḥ bhramati. Bhāskara identifies the inclined lunar circle with two intersections and 4½° maximum separation. No distinct AB longitude reduction is established.','1.9 4.3 4.38','lunarprojection','commentary-lunarprojection')
finding('Source','Govindasvāmin IV.22 · second-order jyā interpolation','गच्छद्यातेत्यादिना; त्रिभिस्ताडिताद् वेदैः द्वितीयराशौ षड्भिश्च. Preserve all 25 table knots; test separate quadrant cell correction and consistent inverse. Max sine-grid error 1.689055→0.748918 jyā units.','1.12 2.12 3.21 3.22','lunarprojection','commentary-lunarprojection')
finding('Source','Acyuta · reduction of lunar longitude to ecliptic','antyakṣepaśarāhatam ... vikṣepakoṭyā haret. Sanskrit quoted in Sarma 1972 p. 13 from Sphuṭanirṇaya IV.2 / Rāśigolasphuṭānīti 47. Later independent source, not an AB commentary. Subtract signed inverse-jyā projection, original inclination unchanged.','1.9 4.3 4.38','lunarprojection','commentary-lunarprojection')
finding('Calculation','Separate projection and interpolation preserve eclipse classes','296 phases × five profiles, 740 finite-tangent eclipse searches, no additional class repairs or regressions. 144/148 complete type classifications and 49/49 recent retained. Acyuta recent syzygy MAE 31.201→30.540 min.','3.21 3.25 4.3 4.38 4.41 4.42','lunarprojection','commentary-lunarprojection')
finding('Discrepancy','The signed timing bias persists','Combined projection and interpolation: all 148 syzygies late; recent range +4.653 to +49.502 min, recent contact MAE worsens 25.255→25.395 min. Not a universal correction; no prior profile replaced.','1.3 1.4 3.5 3.25 4.38 4.42','lunarprojection','commentary-lunarprojection')
finding('Calculation','49 same-clock DE441 samples isolate the mean-relative term','Mean-relative elongation proxy −15.848′ signed mean; lunar manda +0.197′, negative solar manda +0.027′, node projection +0.192′, second longitude −0.224′. Total −15.656′. Reference two-body osculating proxies are not uniquely established mean elements.','1.3 1.4 3.21 3.22 3.25','lunarprojection','commentary-lunarprojection')
finding('Discrepancy','Periodic solar equation and nodal errors remain','Same-clock solar-equation MAE 9.280′ exceeds lunar manda MAE 5.076′; node relative to Sun MAE 63.141′. The osculating apsis fluctuates; no unique mean apsis or new revolutions inferred.','1.8 1.9 1.10 3.21 4.3 4.48','lunarprojection','commentary-lunarprojection')
finding('Pattern','Positive bias in every native solar quadrant','Recent signed mean phase residual varies from +23.778 to +34.390 min by native solar quadrant after both corrections. These are sidereal quadrants, not measured tropical seasons; no ayana correction or time offset applied.','1.8 3.5 3.25 4.38','lunarprojection','commentary-lunarprojection')
function lunarProjectionPanel(){
 const d=lunarProjection,g=d.summary['recent/syzygy'],ref=d.geocentric.summary.both
 const base='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p>Same frozen historical clock. Five predeclared source/geometry variants; NASA and DE441 read only after the forward hash. Acyuta is a later source, not an Āryabhaṭīya commentator. All prior profiles remain available.</p>'+
 '<div class="grid stats">'+[['49/49','Recent full classes'],[fx(g.acyuta.visual_mae,2)+' min','Acyuta recent phase MAE'],['148/148','Combined syzygies late'],[signed(ref.mean_elongation.mean,2)+'′','Mean-relative proxy bias']].map(([v,k])=>'<div class="box"><h3>'+v+'</h3><p>'+k+'</p></div>').join('')+'</div>'+
 '<h3>Source witnesses</h3>'+table(['Passage','Sanskrit cue','Reading'],d.sources.map(([p,s,r,u])=>[p,s,r+' '+a(u,'Source')]))+
 '<h3>Source profiles · before and after</h3>'+table(['Profile','Recent phase MAE min','All phase MAE min (syzygy)','Quarter MAE min','Full class matches','Recent contact MAE min'],Object.keys(d.profiles).map(k=>[k,fx(g[k].visual_mae,3),fx(d.summary['all/syzygy'][k].visual_mae,3),fx(d.summary['all/quarter'][k].visual_mae,3),d.summary['all/syzygy'][k].class_matches+'/148',fx(g[k].contact_mae,3)]))+
 '<h3>Same-clock angular decomposition · 49 recent syzygies</h3><p>Reference mean elements are instantaneous two-body osculating proxies, not unique physical mean elements. Signed residuals sum at the same time; no inferred correction is installed.</p>'+
 table(['Term','Prior signed mean ′','Both signed mean ′','Both MAE ′'],['mean_elongation','lunar_manda','negative_solar_manda','node_projection','second_longitude','true_elongation','node_relative_sun','apsis_relative_sun','reference_geometric_phase_gap'].map(k=>[k.replaceAll('_',' '),signed(d.geocentric.summary.prior[k].mean,3),signed(ref[k].mean,3),fx(ref[k].mae,3)]))+
 '<h3>Native sidereal solar quadrants</h3><p>Not tropical seasons or observed solstices.</p>'+table(['Solar longitude','Phases','Prior bias min','Both bias min'],Object.entries(d.native_solar_quadrants).map(([k,v])=>[k,v.count,signed(v.prior_bias,3),signed(v.corrected_bias,3)]))+
 '<h3>Inspect the reverse phase and eclipse traces</h3><div class="tools"><label>Window <select id="projectionPeriod"><option value="recent">2025–2026</option><option value="season_holdout">2023–2024</option><option value="transfer">2021–2022</option><option value="all">All</option></select></label><label>Phase <select id="projectionFilter"><option value="events">Reported eclipses</option><option value="syzygy">All syzygies</option><option value="all">All four phases</option></select></label><label>Profile <select id="projectionProfile">'+Object.keys(d.profiles).map(k=>'<option value="'+k+'"'+(k==='both'?' selected':'')+'>'+k+'</option>').join('')+'</select></label></div><div id="projectionRows"></div><div id="projectionTrace" aria-live="polite"></div>'+
 '<p>'+a(base+'docs/LUNAR_PROJECTION.md','Detailed source derivation')+' · '+a(base+'lunar_projection_audit.py','Reproducible audit')+' · '+a(base+'validation/lunar_projection.json','Reviewed JSON')+'</p>'
}
function initLunarProjection(){
 const d=lunarProjection;let rows=[]
 function choose(i){
  const r=rows[i],m=$('projectionProfile').value,v=r.profiles[m],ref=d.geocentric.rows.find(x=>x.date===r.date)
  $('projectionTrace').innerHTML='<h3>'+(r.id||r.angle+'° phase')+' · '+r.date.slice(0,10)+'</h3>'+table(['Quantity','Value'],[['Selected profile',m],['Reference phase UT',r.date],['Reference class',r.expected??'—'],['Predicted class',v.kind??'—'],['First phase residual min',signed(v.first_error_min,3)],['Visual phase residual min',signed(v.visual_error_min,3)],['Change from prior min',signed(v.visual_shift_min,3)],['Angular gap at reference ′',signed(v.gap_arcmin,3)],['Pāta argument °',signed(v.node_arg,3)],['Longitude projection ′',signed(v.projection_arcmin,3)],['Incremental lunar / solar manda ′',signed(v.lunar_manda_change_arcmin,3)+' / '+signed(v.solar_manda_change_arcmin,3)],['Second correction ′',signed(v.second_correction_arcmin,3)]])+
  (v.duration_errors?table(['Duration','Residual min'],Object.entries(v.duration_errors).map(([k,x])=>[k,signed(x,3)])):'')+
  (v.contact_errors?table(['Contact','Residual min'],Object.entries(v.contact_errors).map(([k,x])=>[k,signed(x,3)])):'')+
  (ref?'<h3>DE441 proxy decomposition (both source methods)</h3>'+table(['Term','Residual ′'],Object.entries(ref.profiles.both).map(([k,x])=>[k.replaceAll('_',' '),signed(x,3)])):'')
  log('commentary.lunarProjectionCase',{row:r,profile:m,diagnostic:v,sameClock:ref})
 }
 function draw(){
  const m=$('projectionProfile').value,p=$('projectionPeriod').value,f=$('projectionFilter').value
  rows=d.rows.filter(r=>(p==='all'||r.period===p)&&(f==='all'||(f==='events'?!!r.id:r.angle%180===0)))
  $('projectionRows').innerHTML=table(['Phase / date','Ref. class','Model','Prior error min','Selected error min'],rows.map((r,i)=>['<button class="link projectionCase" data-i="'+i+'">'+(r.id||r.angle+'°')+' · '+r.date.slice(0,10)+'</button>',r.expected??'—',r.profiles[m].kind??'—',signed(r.profiles.prior.visual_error_min,3),signed(r.profiles[m].visual_error_min,3)]))
  all('.projectionCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(0)
 }
 $('projectionProfile').onchange=$('projectionPeriod').onchange=$('projectionFilter').onchange=draw;draw()
 log('commentary.lunarProjectionAudit',{summary:d.summary,geocentric:d.geocentric.summary,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const eclipseResidual=audit.eclipse_residual
finding('Source','IV.38–42 · separate phase, midpoint and contact width','sphuṭaśaśimāsānte; grahaṇamadhyam; yāvat aviśeṣam. Someśvara’s phase and iterative chord rules require comparing like quantities. Catalogue greatest TD is converted to UT; actual individual UT contacts are read only downstream.','3.25 4.38 4.39 4.40 4.41 4.42','eclipseresidual','commentary-eclipseresidual')
finding('Calculation','SE09559 hybrid is a proven native surface transition','For 2023-04-20, the sign of the sun-facing central surface point relative to the cone apex changes twice (range −358.264 to +166.513 yojanas). Site-free finite-sphere extension proves annular–total–annular, not geographic paths. Hybrid-only comparison improves 145/148 to 146/148 with zero regressions.','4.37 4.38 4.39 4.40 4.44','eclipseresidual','commentary-eclipseresidual')
finding('Calculation','LE09704 penumbra recovered by the opposite-side tangent','The diverging cone uses the sum of unchanged radii rather than their difference. 2024-03-25 penumbral eclipse is recovered; an explicit geometric extension, not an attested Āryabhaṭīya penumbral rule.','1.7 4.37 4.39 4.40','eclipseresidual','commentary-eclipseresidual')
finding('Discrepancy','Complete penumbral taxonomy creates three new false positives','The full finite tangent profile gives 144/148. LE09702 remains wrongly umbral (59.372 min); 2023-04-06, 2023-09-29, 2024-10-17 are extra penumbral predictions. Preserve every case; no catalogue threshold fitted.','4.38 4.39 4.40 4.41 4.48','eclipseresidual','commentary-eclipseresidual')
finding('Source','MB V.6–7 · diameter from karṇabhukti','चन्द्रभोगदशांशः षोडशांशविलिप्तिकायुक्तः. Govindasvāmin gives the shadow diameter g/10 plus g/16 in seconds, lunar diameter g/25 minus one quarter of that result in seconds. Apply the existing second-distance rate, no changed physical diameters.','1.7 3.21 3.25 4.39 4.40 4.41','eclipseresidual','commentary-eclipseresidual')
finding('Calculation','Source disc shortcut improves recent duration, not universal accuracy','All 49 recent phases retain their classes. Umbral duration MAE 8.080→4.568 min, totality 4.154→2.643 min including zero totality of the partial event. The shortcut worsens some eclipses and LE09699 becomes total instead of partial; keep separate.','3.25 4.38 4.40 4.41 4.42','eclipseresidual','commentary-eclipseresidual')
finding('Calculation','MB V.14–16 distance-dependent latitude is distinct','Transfer first latitude by the first/second distance ratio: β=270 J(u)/K_second arcmin. Recent combined latitude and shortcut gives 3.601 min umbral MAE but 4.159 min totality MAE; older cases regress. No change to the inclination or the baseline.','1.9 4.3 4.41 4.48','eclipseresidual','commentary-eclipseresidual')
finding('Discrepancy','Angular shadow radius and duration residuals persist','March 2025 native lunar/umbra radii 14.117′/34.290′ vs NASA 14.880′/39.222′ at respective greatest times. NASA uses a Danjon shadow rule; no multiplier is added to the source model. Fixed-speed two-chord radius product still differs by about 15%.','1.7 4.39 4.40 4.41 4.48','eclipseresidual','commentary-eclipseresidual')
finding('Calculation','Actual contact times split the midpoint and width errors','22 reference contacts, all late in full tangent profile, MAE 25.255 min. For residuals e1 and e4, midpoint (e1+e4)/2, width e4−e1. Width refinement cannot remove that midpoint error; no time offset is applied.','3.25 4.38 4.41 4.42 4.44','eclipseresidual','commentary-eclipseresidual')
finding('Discrepancy','Raw jyā and midpoint rule do not close phase residuals','Recent phase MAE 31.201 min; MB raw jyā 31.213. Literal midpoint shifts only −0.086 to +0.142 min for four recent lunars. Phase residual range −7.230 to +59.551 min implies any common timestamp translation leaves at least 33.391 min worst-case error. Strict ABH_ROOT stays frozen.','1.3 1.4 3.21 3.25 4.38 4.44','eclipseresidual','commentary-eclipseresidual')
function eclipseResidualPanel(){
 const d=eclipseResidual,base=d.summary.recent.prior,m=d.summary.recent.mb_shortcut,repo='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p>Separate source-procedure alternatives and explicit finite-sphere extensions; prior profiles and constants unchanged. NASA is downstream only. Hybrid-only retains the limited umbral taxonomy; penumbral extension introduces false positives.</p>'+
 '<div class="grid stats">'+[['146/148','Hybrid-only matches'],['49/49','Recent shortcut matches'],[fx(m.lunar_duration_mae.outer,2)+' min','Recent umbral MAE'],[fx(base.phase_mae,2)+' min','Unchanged phase MAE']].map(([v,k])=>'<div class="box"><h3>'+v+'</h3><p>'+k+'</p></div>').join('')+'</div>'+
 '<h3>Source witnesses</h3>'+table(['Passage','Sanskrit cue','Reading'],d.source.map(([p,s,r,url])=>[p,s,r+' '+a(url,'Source')]))+
 '<h3>Predeclared profiles · 2021–2026</h3>'+table(['Profile','All classes','Recent classes','Repairs / regressions','Recent phase MAE min','Recent umbral / totality MAE min'],Object.entries(d.summary.all).map(([p,v])=>{const q=d.summary.recent[p];return [p,v.matches+'/'+v.count,q.matches+'/'+q.count,v.repairs+' / '+v.regressions,fx(q.phase_mae,3),fx(q.lunar_duration_mae.outer,3)+' / '+fx(q.lunar_duration_mae.inner,3)]}))+
 '<h3>Inspect every reported event and extra prediction</h3><div class="tools"><label>Window <select id="residualPeriod"><option value="recent">2025–2026</option><option value="season_holdout">2023–2024</option><option value="transfer">2021–2022</option><option value="all">All</option></select></label><label>Profile <select id="residualProfile">'+Object.keys(d.profiles).map(k=>'<option value="'+k+'"'+(k==='mb_shortcut'?' selected':'')+'>'+k+'</option>').join('')+'</select></label></div><div id="residualRows"></div><div id="residualTrace"></div>'+
 '<p>'+a(repo+'docs/ECLIPSE_RESIDUALS.md','Source and reverse derivation')+' · '+a(repo+'eclipse_residual_audit.py','Reproducible audit')+' · '+a(repo+'validation/eclipse_residual.json','Reviewed JSON')+' · '+a(repo+'evidence/nasa_eclipse_residual_contacts.json','NASA reference-only contacts')+'</p>'
}
function initEclipseResidual(){
 const d=eclipseResidual;let chosen=0
 const val=v=>v===undefined||v===null?'—':signed(v,3)
 function draw(){
  const mode=$('residualProfile').value,period=$('residualPeriod').value,rows=d.cases.filter(r=>period==='all'||r.period===period)
  chosen=Math.min(chosen,rows.length-1)
  $('residualRows').innerHTML=table(['Case','NASA','Prior','Selected','Phase Δ min','Greatest Δ min'],rows.map((r,i)=>['<button class="link residualCase" data-i="'+i+'">'+(r.id||'Extra')+' · '+r.date+'</button>',r.expected,r.profiles.prior.kind,r.profiles[mode].kind,val(r.profiles[mode].phase_min),val(r.profiles[mode].peak_min)]))
  const choose=i=>{
   chosen=i;const r=rows[i],q=r.profiles[mode],ref=d.reference.events[r.id]
   let html='<h3>'+(r.id||'Extra')+' · '+r.date+'</h3>'+table(['Measure','Value'],[['Reference',r.expected],['Profile',mode],['Class',q.kind],['Phase residual min',val(q.phase_min)],['Native axis shift from phase min',val(q.peak_shift_min)],['Greatest residual min',val(q.peak_min)],['Penumbral clearance at minimum axis (yojana)',val(q.penumbral_clearance)],['Umbral clearance at minimum axis (yojana)',val(q.umbral_clearance)],['Literal midpoint shift min',val(q.literal_midpoint_shift_min)]])
   if(q.durations)html+=table(['Duration','Native min','NASA min','Residual min'],Object.keys(q.durations).map(k=>[k,fx(q.durations[k],3),fx(ref.duration[k],3),val(q.duration_errors[k])]))
   if(q.radii_arcmin)html+=table(['Radius','Native arcmin','Reference arcmin'],Object.entries(q.radii_arcmin).map(([k,v])=>[k,fx(v,3),ref.radii_arcmin?fx(ref.radii_arcmin[k],3):'—']))
   if(q.contacts)html+=table(['Contact','NASA UT','Residual min'],Object.entries(q.contacts).map(([k,v])=>[k,ref.contacts[k],val(v)]))
   if(q.contact_pairs)html+=table(['Contact pair','Midpoint residual min','Width residual min'],Object.entries(q.contact_pairs).map(([k,v])=>[k,val(v.midpoint_min),val(v.width_min)]))
   if(q.hybrid)html+=table(['Hybrid evidence','Value'],[['Near-side axial margin min yojana',val(q.hybrid.signed_min)],['Near-side axial margin max yojana',val(q.hybrid.signed_max)],['Bracketed apex crossings',q.hybrid.crossings.length]])
   if(ref?.contact_source)html+='<p>'+a(ref.contact_source,'NASA contact diagram')+'</p>'
   $('residualTrace').innerHTML=html;log('commentary.eclipseResidualCase',{case:r.id||r.date,profile:mode,native:q,reference:ref})
  }
  all('.residualCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));choose(chosen)
 }
 $('residualProfile').onchange=draw;$('residualPeriod').onchange=()=>{chosen=0;draw()};draw()
 log('commentary.eclipseResidualAudit',{summary:d.summary,frozen:d.frozen_sha256,predictions:d.predictions_sha256})
}

const latadeva=audit.latadeva
finding('Source','III.5 · Laṭadeva’s four clocks','Bhāskara I quotes darśāt darśaḥ cāndraḥ: true lunar month from conjunction to conjunction, civil month 30 days, solar month one sign, lunar sidereal month one Moon circuit. Lines 4623–34 and 4674–78.','3.1 3.2 3.5','latadeva','commentary-latadeva')
finding('Source','III.5 · mean counts and true application','madhyamagatyā adhikāvamānām: mean calendar intercalations/omissions; true motion for the phenomena. Source does not authorize altering the fixed revolution counts or the native epoch.','1.3 1.4 3.5 3.6','latadeva','commentary-latadeva')
finding('Source','III.5 · two meanings of nākṣatra','Bhāskara explicitly distinguishes the stellar-rotation day and lunar circuit. A mean lunar circuit is D/M; a sidereal rotation is D/E. Do not use the former as the latter when converting eclipse time.','1.3 1.4 3.2 3.5','latadeva','commentary-latadeva')
finding('Source','IV.38 · true parva and eclipse middle','sphuṭaśaśimāsānte: conjunction at true month-end; opposition at pakṣa-end near the node. Someśvara distinguishes the eclipse middle from the phase and describes local solar lambana; observer-dependent correction is excluded.','3.5 3.25 4.38','latadeva','commentary-latadeva')
finding('Calculation','True clock inversions preserve physical phase','Solar coordinate d+E_S/n_S; lunar-circuit d+E_M/n_M; synodic d+(E_M−E_S)/(n_M−n_S), in equivalent mean civil days. The latter equals kD/[2(M−S)] at phase. These are changes of coordinates, not new orbital formulas.','1.3 1.4 3.5 4.38','latadeva','commentary-latadeva')
finding('Calculation','True half-month is not the arithmetic midpoint','Evaluate both true new-moon endpoints and the independent opposition. Unequal waxing/waning durations make date averaging an invalid eclipse clock; explicitly compare the rejected midpoint to NASA without choosing it by residual.','3.5 3.25 4.38','latadeva','commentary-latadeva')
finding('Calculation','Eclipse cone unchanged by true-clock reparameterization','148 syzygies, three pre-existing geometry profiles and 444 remapped cone searches on identical physical windows. Compare minima, contacts and physical durations after inverse conversion. No changed classifications.','3.5 3.25 4.38 4.41 4.42','latadeva','commentary-latadeva')
finding('Discrepancy','All ten recent eclipse cases remain physically open','Recent classes: baseline 39/49, later full transfer 40/49, literal latitude 39/49. March 2026 marginal totality is still 2.441901 versus NASA 58.3 min; literal remains partial. No robust eclipse fix from changing clocks.','3.5 4.38 4.39 4.41 4.44','latadeva','commentary-latadeva')
function latadevaPanel(){
 const d=latadeva,g=d.summaries.all,r=d.summaries.recent
 return '<p>Laṭadeva’s quoted true clocks and Āryabhaṭīya IV.38 tested only for eclipse accuracy. Native predictions frozen before NASA; no observer sites, fitted shifts, new astronomy formulas or constant changes.</p>'+
 '<div class="stats">'+[[g.phases,'Syzygies audited'],[g.phases*3,'Remapped cone searches'],[r.reported_eclipses,'Reported recent eclipses'],[d.physical_recent_unresolved,'Physically unresolved recent cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit witnesses',table(['Lines','Sanskrit cue','Interpretation'],d.source.witnesses.map(w=>[w.start+'–'+w.end,'<span lang="sa-Latn">'+w.phrase+'</span>',w.meaning+' '+a(d.source.source,'Source')]))+'<p>Verified printed-edition text; not a new manuscript collation. No standalone Laṭadeva manuscript asserted.</p>')+
 box('Four clocks and two sidereal definitions',table(['Measure','Exact mean civil days','Mean days'],Object.entries(d.ledger).map(([m,v])=>[m.replaceAll('_',' '),v.exact,fx(v.days,9)]))+table(['True interval (all cases)','Min days','Max days'],Object.entries(g.intervals).map(([m,v])=>[m.replaceAll('_',' '),fx(v.min_days,9),fx(v.max_days,9)]))+'<p>Angular coordinates in mean-day units: u_S=d+E_S/n_S; u_M=d+E_M/n_M; u_L=d+(E_M−E_S)/(n_M−n_S). Invert to elapsed civil days before comparison. No observed rise-time or local parallax is computed. The solar-day civil month is 30 counted days, not 30° of solar motion.</p>')+
 box('Clock closure and NASA comparison',table(['Period','Syzygies','NASA events','Phase MAE min (all)','Phase MAE min (eclipses)','Root max µs','Max cone gap difference yojana'],Object.entries(d.summaries).map(([p,v])=>[p,v.phases,v.reported_eclipses,fx(v.phase_mae_min,6),fx(v.eclipse_phase_mae_min,6),fx(v.max_root_delta_s*1e6,3),fx(v.max_geometry_gap_delta,10)]))+'<p>Maximum error if true fortnight is replaced with half the actual lunation duration: '+fx(g.max_midpoint_error_min,6)+' min. All '+g.phases+' true phases still lead NASA; no reparameterized classification changes.</p>'+table(['Period','Profile','Matches*','Miss','Extra','Wrong type'],Object.entries(d.summaries).flatMap(([p,v])=>Object.entries(v.profiles).map(([m,q])=>[p,m,q.matches,q.miss,q.extra,q.wrong_type])))+'<p>*Includes non-eclipse controls. The later full and literal latitude profiles remain distinct and neither is the frozen root text.</p>')+
 '<div class="box"><h3>Ten outstanding eclipse cases</h3><div id="latadevaRows"></div><div id="latadevaTrace"></div></div>'+
 '<p>'+a(repo+'docs/LATADEVA.md','Source ledger')+' · '+a(repo+'latadeva_audit.py','Reproducible audit')+' · '+a(repo+'validation/latadeva.json','Reviewed data')+' · '+a('https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html','NASA lunar catalogue')+' · '+a('https://eclipse.gsfc.nasa.gov/SEcat5/SE2001-2100.html','NASA solar catalogue')+'</p>'
}
function initLatadeva(){
 const d=latadeva,rows=d.cases
 $('latadevaRows').innerHTML=table(['Case / reference phase UT','NASA','Frozen','Full transfer','Literal latitude','True phase residual min'],rows.map((r,i)=>['<button class="link latadevaCase" data-i="'+i+'">'+(r.id||'Extra')+' · '+r.ut.slice(0,10)+'</button>',r.expected,r.profiles.baseline,r.profiles.full,r.profiles.literal_latitude,signed(r.phase_residual_min,3)]))
 function choose(q){
  const r=d.periods[q.period].find(v=>v.k===q.k)
  $('latadevaTrace').innerHTML='<h3>'+(q.id||'Extra')+' · '+q.ut.slice(0,10)+'</h3>'+table(['Quantity','Value'],[['NASA phase UT',q.ut],['Native phase UT',r.ut],['Mean phase error (min)',signed(q.mean_residual_min,6)],['True phase error (min)',signed(q.phase_residual_min,6)],['Rejected midpoint error (min)',q.midpoint_residual_min===null?'—':signed(q.midpoint_residual_min,6)],['Roundtrip error (µs)',fx(r.max_clock_roundtrip_s*1e6,3)],['Sun / Moon (°)',fx(r.sun,6)+' / '+fx(r.moon,6)],['Pāta / mandocca (°)',fx(r.pata,6)+' / '+fx(r.mandocca,6)]])+table(['Profile','Class','Remapped','Outer gap yojana','Max gap Δ'],Object.entries(r.profiles).map(([m,v])=>[m,v.kind,v.mapped_kind,signed(v.minima.outer.gap,6),fx(v.max_gap_delta,10)]))+(q.durations?table(['Profile','Duration','Native min','NASA min','Residual min'],Object.entries(q.durations).flatMap(([m,x])=>Object.entries(x).map(([k,v])=>[m,k,fx(v.native_min,6),fx(v.nasa_min,3),signed(v.residual_min,6)]))):'')
  log('commentary.latadevaCase',{reference:q,native:r})
 }
 all('.latadevaCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
 choose(rows[0]);log('commentary.latadevaAudit',{summary:d.summaries,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const tithiClock=audit.tithi_clock
finding('Source','III.5 · direct sphuṭatithi without separate Sun and Moon','Bhāskara I, candrādityābhyām vinā sphuṭatithyānayanam (4688–4715). Lunar years 4,452,778, excess years 132,778; their difference gives solar years. Both year values independently reconcile with I.3–4.','1.3 1.4 3.3 3.5','tithiclock','commentary-tithiclock')
finding('Source','III.5 · signs, units and mean/true relative gati','Lunar anomalistic turns minus three signs; solar years minus 2 months 18 degrees. Signed lunar phala /12 in tithi-nāḍīs, reverse solar sign; convert residue to elapsed civil time by mean/true speed ratio. The direct formula uses neither individual lunar nor solar longitude.','1.10 1.12 3.5 3.25','tithiclock','commentary-tithiclock')
finding('Textual note','III.6 · inconsistent decimal gloss, not a new constant','GRETIL 4751 has decimal gloss 5343336; lunar years ×12 and Moon-minus-Sun counts independently give 53,433,336. Preserve the I.3–4 ledger; no claim about every manuscript reading.','1.3 1.4 3.5 3.6','tithiclock','commentary-tithiclock')
finding('Calculation','III.5–6 · civil-day round trip and ordinal label','Exact n−n(T−D)/T=d for 2,378 fraction tests. The current-day label floor(d)+1 differs from elapsed d; no unconditional day addition to a fractional instant.','1.4 1.5 3.5 3.6 3.10','tithiclock','commentary-tithiclock')
finding('Calculation','Direct tithi reproduces 2,372 native boundaries','2,224 integer tithi boundaries plus 148 additional quadratures. Native roots identical at representable precision; one gati step can err 14.220026 min, iteration closes within 80.5 microseconds. No changed constants or observed initialization.','1.12 3.5 3.25 4.34','tithiclock','commentary-tithiclock')
finding('Calculation','New holdout · both quadratures test second lunar position','296 phase comparisons, 74 of each angle. Later visual correction reduces quadrature MAE from 278.040464 to 219.065076 min (21.21%); 97 improve and 51 regress. It is not used for calendrical tithi.','1.12 3.5 3.25 4.34 4.38','tithiclock','commentary-tithiclock')
finding('Discrepancy','Phase lead survives the later visual correction','The first and later-geometric syzygies remain identical; all 148 early, mean −219.027734 min. 295/296 later visual phases early, signed mean −219.020937 min. All ten recent eclipse discrepancies remain physically unresolved.','1.3 1.4 3.5 3.25 4.34 4.38','tithiclock','commentary-tithiclock')
finding('Calculation','Phase intervals eliminate a universal output timestamp translation','295 successive intervals have MAE 236.260719 min first and 169.574337 min visual. No common translation can remove unequal interval residuals; half the visual residual range bounds worst error at 240.159408 min. No translation is fitted or applied.','1.3 1.4 3.3 3.5 3.10','tithiclock','commentary-tithiclock')
finding('Discrepancy','Century-window residuals reject a universal shift','Existing 401–500 mean +26.649327 min; 1301–1400 −139.974086; 1401–1500 −151.786977; 2021–26 syzygies −219.027734. Translation minimax bound on window means 122.838531 min. Historical UT depends on uncertain ΔT. No unique physical correction or epoch change follows.','1.4 1.5 3.10 3.11 4.48','tithiclock','commentary-tithiclock')
function tithiClockPanel(){
 const d=tithiClock,n=d.native_summary,l=d.ledger
 return '<p>Bhāskara I on III.5–6 reconstructs true tithi directly. Later visual Moon is a separate geometric control; no constants, origin or native kernel changed.</p>'+
 '<div class="stats">'+[[n.boundaries,'Native boundaries'],[n.exact_civil_checks,'Exact civil checks'],[n.quarter_phases,'NASA phase comparisons'],[10,'Physically unresolved recent cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit witnesses',table(['Lines','Sanskrit cue','Computational reading'],d.source.witnesses.map(r=>[r.start+'–'+r.end,'<span lang="sa-Latn">'+r.phrase+'</span>',r.meaning+' '+a(d.source.source,'Source')]))+'<p>Printed-edition verification; not a new manuscript collation. Decimal gloss 5343336 in line 4751 conflicts with independently verified 53,433,336.</p>')+
 box('Exact count and direct tithi',table(['Count','Value'],Object.entries(l).map(([k,v])=>[k.replaceAll('_',' '),v]))+'<p>n=360Ld/D; g(d)=60(n−q)+P_M/12−P_S/12 in tithi-nāḍīs. Convert using actual daily relative motion B: d_next=d−12g/B. One step may err '+fx(n.max_single_step_diff_min,6)+' min; repeated arithmetic matches the native roots within '+fx(n.max_iteration_diff_s*1e6,3)+' microseconds. Elapsed d=n−n(T−D)/T; current label floor(d)+1.</p>')+
 box('Four-phase reference comparison',table(['Phase','Count','First MAE (min)','Later visual MAE (min)','Improved','Regressed'],Object.entries(d.groups).map(([k,g])=>[k,g.first.count,fx(g.first.mae_min,6),fx(g.visual.mae_min,6),g.improved,g.regressed]))+'<p>Quadratures are new reference controls; 148 syzygies retain their previous timestamps. Later second position is not a calendar-tithi rule.</p>')+
 box('Epoch-translation-independent intervals',table(['Profile','Intervals','MAE (min)','Min / max (min)'],Object.entries(d.interval_summary).map(([k,v])=>[k,v.count,fx(v.mae_min,6),signed(v.min_min,6)+' / '+signed(v.max_min,6)]))+'<p>Consecutive phase-time differences cancel a uniform timestamp translation. Visual minimax bound '+fx(d.groups.all.visual.minimax_constant_shift_lower_bound_min,6)+' min; no translation fitted.</p>'+table(['Reference window begins','Phases','True phase mean residual (min)'],d.historical.map(r=>[r.first,r.count,signed(r.mean_min,6)]))+'<p>Century-window mean translation bound '+fx(d.historical_constant_translation_bound_min,6)+' min. Prior historical summaries reused; historical UT has ΔT uncertainty.</p>')+
 '<div class="box"><h3>Phase diagnostics</h3><div class="tools"><label>Year <select id="tithiYear"><option value="all">All</option>'+[2021,2022,2023,2024,2025,2026].map(y=>'<option value="'+y+'"'+(y===2026?' selected':'')+'>'+y+'</option>').join('')+'</select></label><label>Phase <select id="tithiPhase"><option value="all">All</option>'+['New Moon','First quarter','Full Moon','Last quarter'].map(p=>'<option>'+p+'</option>').join('')+'</select></label></div><div id="tithiRows"></div><div id="tithiTrace"></div></div>'+
 '<p>'+a(repo+'docs/TITHI_CLOCK.md','Source ledger')+' · '+a(repo+'tithi_clock_audit.py','Reproducible audit')+' · '+a(repo+'validation/tithi_clock.json','Reviewed data')+' · '+a(d.reference_source,'NASA source')+'</p>'
}
function initTithiClock(){
 const d=tithiClock;let selection=null
 function choose(r){
  selection=r
  $('tithiTrace').innerHTML='<h3>'+r.reference_ut.slice(0,10)+' · '+r.phase_name+'</h3>'+table(['Quantity','Value'],[['Reference UT',r.reference_ut],['First native UT',r.ut],['Later visual UT',r.visual_ut],['First residual (min)',signed(r.first_error_min,6)],['Visual residual (min)',signed(r.visual_error_min,6)],['Second phase shift (min)',signed(r.visual_shift_min,6)],['Target tithi count',r.target_tithi],['Mean gap (tithi-nāḍī)',signed(r.mean_tithi_nadi,9)],['Lunar / solar anomaly (°)',fx(r.lunar_anomaly_deg,6)+' / '+fx(r.solar_anomaly_deg,6)],['Lunar / solar phala (arcmin)',signed(r.lunar_phala_arcmin,6)+' / '+signed(r.solar_phala_arcmin,6)],['True tithi gap (nāḍī)',signed(r.true_tithi_nadi,9)],['Source one-step error (min)',signed(r.first_step_diff_min,6)],['Native root difference (s)',fx(r.root_diff_s,9)],['Second angular correction (°)',signed(r.visual_longitude_correction_deg,6)]])
  log('commentary.tithiCase',r)
 }
 function draw(){
  const yr=$('tithiYear').value,ph=$('tithiPhase').value,rows=d.rows.filter(r=>(yr==='all'||r.reference_ut.startsWith(yr))&&(ph==='all'||r.phase_name===ph))
  $('tithiRows').innerHTML=table(['Reference phase UT','Phase','First residual (min)','Visual residual (min)','Later shift (min)'],rows.map((r,i)=>['<button class="link tithiCase" data-i="'+i+'">'+r.reference_ut.replace('T',' ')+'</button>',r.phase_name,signed(r.first_error_min,3),signed(r.visual_error_min,3),signed(r.visual_shift_min,3)]))
  all('.tithiCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows.includes(selection)?selection:rows[0]);else $('tithiTrace').innerHTML=''
 }
 $('tithiYear').onchange=$('tithiPhase').onchange=draw;draw()
 log('commentary.tithiAudit',{summary:d.native_summary,groups:d.groups,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const evection=audit.evection
finding('Source','Tantrasaṅgraha VIII.1–3 · second lunar position','चन्द्रोच्चविरहितस्फुटार्ककोटिज्यार्धेन — signed half co-jyā of Sun minus lunar apsis supplies a radial and transverse correction in yojanas. Laghuvivṛti TSS188 pp.142–143, printed-edition transcription.','1.12 3.21 3.22 4.38','evection','commentary-evection')
finding('Calculation','Phase invariant under dvitīya-sphuṭa','With A=J(90°−U)/2 and D=Moon−Sun, B=A J(D)/R, C=A J(90°−D)/R. K₂=√((K₁+C)²+B²); Δλ=−RB/(60K₂) degrees. B vanishes at parva, but C generally does not.','1.12 2.12 3.25 4.34','evection','commentary-evection')
finding('Calculation','Analytic bound excludes a second phase root','K₂≥20,633.324 yojanas and |Δλ|≤0.083318|ε|, where ε is the gap from nearest conjunction or opposition. Across 148 roots the largest numerical shift is 40.233 microseconds; early phase MAE remains 219.027734 minutes.','1.12 3.25 4.34','evection','commentary-evection')
finding('Source','IV.12–14 · independent parva distance check','उच्चोनशशिकोटिज्यादलं — half the Moon-minus-apsis co-jyā gives the signed lunar distance correction; solar increment has the same sign at conjunction and reversed at opposition. Chapter VIII reduces to this rule at parva within 4.26e−8 yojana.','1.7 1.12 3.22 4.38','evection','commentary-evection')
finding('Source','VIII.4–5 · separate calendar and visual Moon','प्रथमस्फुटसिद्ध — use first true longitude for tithi, nakṣatra and yoga; second position for appearance, eclipse and horns. Rate shortcut is recorded, not integrated as a new orbital rate.','3.21 3.25 4.34 4.38','evection','commentary-evection')
finding('Source','VIII.6–7 · first longitude for nodal argument','Scale first latitude by K₁/K₂. Test inherited inverse-jyā latitude and the literal linear-jyā expression separately; do not choose a variant by NASA agreement.','1.10 1.12 4.38 4.40','evection','commentary-evection')
finding('Calculation','Distance and shadow geometry change without a phase shift','148 phases, 8 profiles, 1,184 cone searches. Inherited jyā gives maximum lunar distance change 5.437% at phase; sampled off-phase correction 2.834°. Planar and spherical angular controls agree with their matching cone variants in all 592 lunar checks.','1.7 1.12 4.38 4.39','evection','commentary-evection')
finding('Discrepancy','One robust geometry correction in 2021; one conditional in 2026','SE09556 changes from hybrid to total with either latitude reading. LE09708 becomes marginally total only with inherited inverse-jyā latitude: 2.441901 minutes versus NASA 58.3; literal linear-jyā remains partial.','4.38 4.39 4.41 4.44','evection','commentary-evection')
finding('Discrepancy','Ten recent cases remain physically unresolved','Recent 39/49 baseline, 40/49 full transfer, 39/49 literal transfer. Four misses, two extras persist. Nine conditional classification mismatches are not nine resolved physical cases. Original constants and epoch unchanged; no observer location or observational initialization.','1.3 1.4 3.25 4.34 4.38 4.48','evection','commentary-evection')
function evectionPanel(){
 const d=evection,s=d.summaries.all
 return '<p>Controlled later-commentary reconstruction, not a claim that Āryabhaṭa explicitly gave the second correction. Electronic printed-edition transcription cross-checked with OCR; no new manuscript collation.</p>'+
 '<div class="stats">'+[[148,'Native phases'],[1184,'Cone searches'],[592,'Angular checks'],[10,'Physically unresolved recent cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit witnesses',table(['Passage','Sanskrit','Reading / edition'],d.source.witnesses.map(r=>[r[0],'<span lang="sa">'+r[1]+'</span>',r[2]+' '+a(r[3],'Source')])))+
 box('Second distance and phase invariant','<p>D = Moon−Sun; U = Sun−mandocca; A = J(90°−U)/2; B = A·J(D)/R; C = A·J(90°−D)/R; K₂ = √((K₁+C)²+B²); Δλ = −RB/(60K₂) degrees. At parva B=0 exactly but C does not vanish generally. The analytic ratio bound is '+fx(d.phase_bound.phase_ratio_bound,9)+'.</p><p>Maximum root displacement '+fx(s.table.max_phase_shift_s*1e6,3)+' microseconds; maximum relative distance change '+fx(s.table.max_moon_distance_change_pct,6)+'%. The early phase clock remains unchanged.</p><p>Solar parva distance increment is held within each local ±0.35-day contact window; no continuous solar correction is invented. Literal latitude and inherited inverse-jyā latitude are independent profiles.</p>')+
 box('All profiles and periods',table(['Period','Profile','Phases','Matches*','Miss','Extra','Wrong type','Improved','Regressed'],Object.entries(d.summaries).flatMap(([p,x])=>d.methods.map(m=>[p,m,x[m].count,x[m].matches,x[m].miss,x[m].extra,x[m].wrong_type,x[m].improved,x[m].regressed])))+'<p>*Includes non-eclipses. 2026 March 3 is only conditionally total for the full transfer and remains partial for literal latitude; its predicted totality is 2.441901 min against NASA 58.3 min. No robust recent case closed.</p>')+
 '<div class="box"><h3>Case diagnostics</h3><div class="tools"><label>Period <select id="evectionPeriod"><option value="recent">2025–26</option><option value="transfer">2021–22</option><option value="season_holdout">2023–24</option><option value="all">All</option></select></label><label>Profile <select id="evectionMethod">'+d.methods.map(m=>'<option value="'+m+'"'+(m==='full'?' selected':'')+'>'+m.replaceAll('_',' ')+'</option>').join('')+'</select></label></div><div id="evectionRows"></div><div id="evectionTrace"></div></div>'+
 '<p>'+a(repo+'docs/EVECTION.md','Source ledger')+' · '+a(repo+'evection_audit.py','Reproducible audit')+' · '+a(repo+'validation/evection.json','Reviewed data')+'</p>'
}
function initEvection(){
 const d=evection;let selection=null
 const num=x=>x==null?'Not applicable':fx(x,6)
 function choose(r){
  selection=r;const m=$('evectionMethod').value,q=r.effects[m==='exact_jya_control'?'exact':'table'],g=r.profiles[m],f=g.at_phase,ds=r.duration_residuals[m]
  $('evectionTrace').innerHTML='<h3>'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</h3><p>NASA '+pataKind(r.expected)+'; baseline '+pataKind(r.profiles.baseline.kind)+'; selected '+pataKind(g.kind)+'; literal latitude '+pataKind(r.profiles.literal_latitude.kind)+'.</p>'+table(['Quantity','Value'],[['Native phase UT',r.ut],['Phase residual (min)',signed(r.phase_residual_min,6)],['Sun (°)',fx(r.state.sun,6)],['Moon (°)',fx(r.state.moon,6)],['Pāta (°)',fx(r.state.pata,6)],['Mandocca (°)',fx(r.state.mandocca,6)],['Transverse B (yojana)',signed(q.transverse_yojana,6)],['Radial C (yojana)',signed(q.radial_yojana,6)],['IV solar increment (yojana)',signed(q.iv_sun_radial_yojana,6)],['First lunar distance',fx(q.moon_first,6)],['Second lunar distance',fx(q.moon_second,6)],['Selected lunar distance',fx(f.moon_distance,6)],['Selected solar distance',fx(f.sun_distance,6)],['First latitude (°)',signed(f.latitude_before_scale_deg,6)],['Selected latitude (°)',signed(f.beta_deg,6)],['Moon / shadow diameter (arcmin)',fx(f.disc_arcmin.moon,6)+' / '+fx(f.disc_arcmin.shadow,6)],['Phase change (microseconds)',signed(q.phase_shift_s*1e6,6)],['Minimum gaps (yojana)',Object.entries(g.minima).map(([key,v])=>key+': '+signed(v.gap,6)).join(' / ')],['Umbral duration native / reference (min)',ds?num(ds.outer.native_min)+' / '+num(ds.outer.reference_min):'Not applicable'],['Total duration native / reference (min)',ds?num(ds.inner.native_min)+' / '+num(ds.inner.reference_min):'Not applicable']])
  log('commentary.evectionCase',{period:r.period,k:r.k,method:m,effects:q,geometry:g,durations:ds})
 }
 function draw(){
  const p=$('evectionPeriod').value,rows=d.cases.filter(r=>p==='all'||r.period===p),m=$('evectionMethod').value
  $('evectionRows').innerHTML=table(['Case','NASA','Baseline','Selected','Literal latitude'],rows.map((r,i)=>['<button class="link evectionCase" data-i="'+i+'">'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</button>',pataKind(r.expected),pataKind(r.profiles.baseline.kind),pataKind(r.profiles[m].kind),pataKind(r.profiles.literal_latitude.kind)]))
  all('.evectionCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows.includes(selection)?selection:rows[0])
 }
 $('evectionPeriod').onchange=$('evectionMethod').onchange=draw;draw()
 log('commentary.evectionAudit',{summary:d.summaries.all,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const grahananirnaya=audit.grahananirnaya
finding('Source','IV.44 · Grahaṇanirṇaya midpoint rule: independent parallel','Nīlakaṇṭha quotes his rule in the Golapāda commentary, TSS185 p.102. Śaṅkara Vāriyar repeats it in Laghuvivṛti on Tantrasaṅgraha IV.27, TSS188 pp.106–107. The noisy OCR corroborates prose and verse; no complete independent Grahaṇanirṇaya manuscript collation.','4.38 4.43 4.44','grahananirnaya','commentary-grahananirnaya')
finding('Calculation','Literal jyā sequence and nāḍī conversion','B=J(b), K=J(90°−i), L=J(90°−|β|), V=J(|β|). Take a=J⁻¹(√((BK/L)²+V²)); magnitude |a−b| times 60 divided by relative gati gives nāḍīs; add even, subtract odd. β is interpreted as native latitude at uncorrected parva.','1.12 2.12 4.34 4.44','grahananirnaya','commentary-grahananirnaya')
finding('Calculation','Quadrant direction passes all valid phases','Each jyā variant agrees with the centre minimum direction in 140/140 valid phases. Nine table differences are negative before taking magnitude; log raw and signed differences. No double longitude projection.','4.34 4.44 4.46','grahananirnaya','commentary-grahananirnaya')
finding('Discrepancy','Literal inverse-jyā has eight out-of-domain phases','At folded arguments 86.306°–89.315°, both variants exceed the radius; all eight are native non-eclipses. The ideal normalized jyā-square z²(1−h⁴z²)/(1−h²z²) explains failure near quadrature. Reject instead of clipping.','1.12 4.34 4.44','grahananirnaya','commentary-grahananirnaya')
finding('Discrepancy','Correct direction, inadequate midpoint magnitude','Among eight native lunar umbral eclipses, maximum absolute literal shifts 0.259634 min (table) and 0.128165 min (exact jyā). Maximum centre-time errors 8.281151 and 8.412620 min. Near node the literal arc difference scales cubically rather than linearly with node separation under the ideal control.','4.38 4.41 4.44','grahananirnaya','commentary-grahananirnaya')
finding('Calculation','Tantrasaṅgraha IV.23–27 · unequal contact half-durations','मध्ये स्यात् परमग्रहः — independently solve first and last contacts, then average. Eight native outer-contact midpoints shift up to 8.411737 min and approach the independent centre minimum within 0.218041 min (13.083 s). Not a mean-clock correction.','4.41 4.43 4.44','grahananirnaya','commentary-grahananirnaya')
finding('Calculation','Re-centred full cone search preserves every classification','280 valid re-centred searches; maximum minimum-gap change 3.19e−11 yojana; eight rejected phases per method retained with domain status. The global solar cone is independent of geocentric midpoint; no observer locations.','4.38 4.39 4.41 4.44','grahananirnaya','commentary-grahananirnaya')
finding('Discrepancy','Ten recent cases still open; midpoint is not phase','39/49 recent matches including non-eclipses; 4 missed, 2 extra, 4 mistyped. All 148 original longitude-equality roots remain early by MAE 219.027734 min. Neither source procedure changes rates, constants, epoch or the trajectories; NASA is downstream comparison only.','1.3 1.4 3.25 4.34 4.38 4.44 4.48','grahananirnaya','commentary-grahananirnaya')
function grahanaPanel(){
 const d=grahananirnaya,s=d.summaries.all,fmtShift=x=>x.valid?signed(x.shift_min,6):'Domain rejected'
 return '<p>Printed-edition Sanskrit witnesses and a literal midpoint reconstruction. The exact jyā control and dynamic contact solutions do not alter the frozen orbit.</p>'+
 '<div class="stats">'+[[148,'Native phases'],[280,'Re-centred searches'],[8,'Native lunar contact midpoints'],[10,'Open recent cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit witnesses',table(['Passage','Sanskrit','Reading / edition'],d.source.witnesses.map(r=>[r[0],'<span lang="sa">'+r[1]+'</span>',r[2]+' '+a(r[3],'Source')])))+
 box('Literal rule and independent checks','<p>B=J(b), K=J(90°−i), L=J(90°−|β|), V=J(|β|). a=J⁻¹(√((BK/L)²+V²)); Δt=(−1)ᵖ × 60 × |a−b| / (gM−gS) nāḍīs. Interpret β at uncorrected parva; no claim of exact midpoint identity.</p>'+table(['Variant','Valid','Rejected','Direction agrees','Max native eclipse shift (min)','Max lunar centre error (min)'],['table','exact_jya'].map(m=>[m,s[m].valid,s[m].rejected,s[m].direction_agrees,fx(s[m].max_eclipse_shift_min,6),fx(s[m].max_lunar_centre_error_min,6)]))+'<p>Outer-contact midpoint: maximum displacement '+fx(s.contact.max_shift_min,6)+' min; maximum centre-time residual '+fx(s.contact.max_centre_error_min,6)+' min. No change to the longitude-equality roots.</p>')+
 box('All periods · baseline and both variants',table(['Period','Phases','Matches*','Miss','Extra','Wrong type'],Object.entries(d.summaries).map(([p,x])=>[p,x.baseline.count,x.baseline.matches,x.baseline.miss,x.baseline.extra,x.baseline.wrong_type]))+'<p>*Includes non-eclipses. All domain rejections are native non-eclipses. No classification changed.</p>')+
 '<div class="box"><h3>Case diagnostics</h3><div class="tools"><label>Period <select id="grahanaPeriod"><option value="recent">2025–26</option><option value="transfer">2021–22</option><option value="season_holdout">2023–24</option><option value="all">All</option></select></label><label>Jyā method <select id="grahanaMethod"><option value="table">Inherited table</option><option value="exact_jya">Exact jyā control</option></select></label></div><div id="grahanaRows"></div><div id="grahanaTrace"></div></div>'+
 '<p>'+a(repo+'docs/GRAHANANIRNAYA.md','Source ledger')+' · '+a(repo+'grahananirnaya_audit.py','Reproducible audit')+' · '+a(repo+'validation/grahananirnaya.json','Reviewed data')+'</p>'
}
function initGrahana(){
 const d=grahananirnaya;let selection=null
 function choose(r){
  selection=r;const m=$('grahanaMethod').value,q=r.corrections[m],g=r.profiles[m]
  $('grahanaTrace').innerHTML='<h3>'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</h3><p>NASA '+pataKind(r.expected)+'; native '+pataKind(r.baseline.kind)+'; re-centred '+pataKind(g.kind)+'.</p>'+table(['Quantity','Value'],[['Native phase UT',r.ut],['Phase residual (min)',signed(r.phase_residual_min,6)],['Pāta (°)',fx(r.state.pata,6)],['Mandocca (°)',fx(r.state.mandocca,6)],['Quadrant',q.quadrant],['Folded Sun−pāta (°)',fx(q.folded_deg,6)],['Latitude (°)',signed(q.beta_deg,6)],['B / K / L / V', [q.jya,q.parama_koti,q.ishta_koti,q.ishta_jya].map(v=>fx(v,6)).join(' / ')],['Radicand',fx(q.radicand,6)],['Result jyā',fx(q.result_jya,6)],['Raw arc difference (°)',q.valid?signed(q.raw_difference_deg,9):'Out of domain'],['Literal midpoint shift (min)',q.valid?signed(q.shift_min,6):'Rejected'],['Geocentric centre shift (min)',signed(r.centre.shift_min,6)],['Outer-contact midpoint shift (min)',r.contact_midpoint.outer?signed(r.contact_midpoint.outer.shift_min,6):'Not applicable'],['Status',g.status]]) 
  log('commentary.grahanaCase',{period:r.period,k:r.k,method:m,correction:q,centre:r.centre,contacts:r.contact_midpoint,geometry:g})
 }
 function draw(){
  const p=$('grahanaPeriod').value,rows=d.cases.filter(r=>p==='all'||r.period===p),m=$('grahanaMethod').value
  $('grahanaRows').innerHTML=table(['Case','NASA','Native','Literal shift (min)','Centre shift (min)'],rows.map((r,i)=>['<button class="link grahanaCase" data-i="'+i+'">'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</button>',pataKind(r.expected),pataKind(r.baseline.kind),r.corrections[m].valid?signed(r.corrections[m].shift_min,6):'Rejected',signed(r.centre.shift_min,6)]))
  all('.grahanaCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows.includes(selection)?selection:rows[0])
 }
 $('grahanaPeriod').onchange=$('grahanaMethod').onchange=draw;draw()
 log('commentary.grahanaAudit',{summary:d.summaries.all,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const nilakantha=audit.nilakantha
finding('Source','Nīlakaṇṭha III.22–25 · instantaneous angular speed is not karṇabhukti','जीवाभुक्तिरेव वास्तवी — true gati combines constant mean motion and the momentary change of the manda arc. Karṇabhukti remains appropriate for distance-based disc-size shortcuts; no changes to physical diameters.','3.21 3.22 3.25','nilakantha','commentary-nilakantha')
finding('Calculation','III.22–25 · bhujā and koṭi instantaneous rate','The commentary’s चन्द्रबाहुफलवर्गशोधित rule leads to n−g C/√(R²−B²), with B=qJ(A), C=qJ(90°−A), g=n−apsis rate. The native finite-difference discrepancy falls from 0.086925883 to 0.037753547 deg/day.','1.12 2.12 3.22 3.25','nilakantha','commentary-nilakantha')
finding('Calculation','Exact inherited jyā-cell motion is a numerical control','Differentiate the existing piecewise-linear forward and inverse jyā cells; signed instantaneous slope agrees with native finite difference within 3.951e−9 deg/day. All 444 rate iterations converge to identical native phase roots.','1.12 2.12 3.21 3.25','nilakantha','commentary-nilakantha')
finding('Calculation','Manda velocity corrections integrate to zero over a complete anomaly cycle','Partition every forward and inverse jyā boundary. Solar 96 intervals close to −4.3e−15°, lunar 100 intervals to 0°. A better local angular speed cannot supply a secular phase correction.','1.3 1.4 1.12 3.21 3.22','nilakantha','commentary-nilakantha')
finding('Source','IV.44 · eclipse middle need not equal exact opposition','The commentary quotes a quadrant-signed rule from Grahaṇanirṇaya. The literal multi-stage rule was subsequently reconstructed in the Grahaṇanirṇaya audit; continuous native closest-centre time is a distinct numerical control. Among native umbral eclipses the maximum displacement is 8.540785 min.','4.38 4.41 4.43 4.44','nilakantha','commentary-nilakantha')
finding('Source','IV.46 · no second conversion of corrected ecliptic longitude','अपक्रममण्डलगतिरेव स्फुटगतिः — he treats true longitude as ecliptic motion and rejects an extra inclined-orbit projection. Keep the native pāta subtraction and separate latitude.','4.2 4.3 4.34 4.46','nilakantha','commentary-nilakantha')
finding('Calculation','Bimbāntara · check exact spherical centre separation','Later illumination discussion describes geocentric jyā and śara separation. With unchanged native angles the lunar spherical vs planar minimum boundary difference is at most 0.000415397 arcmin and paired contact duration difference at most 0.248601 s. Solar cone unchanged.','4.3 4.5 4.38 4.41 4.44','nilakantha','commentary-nilakantha')
finding('Discrepancy','All ten 2025–26 mismatches remain under the frozen model','148 native phases; 444 rate iterations and 444 classifications (including repeated solar controls). Every classification unchanged. 148 early phases, MAE 219.027734 min. Source-supported local numerical improvement is not a new mean rate or a successful eclipse forecast correction.','1.3 1.4 3.25 4.38 4.41 4.48','nilakantha','commentary-nilakantha')
findings.push(['modular','Manda-rate integral closes each anomaly cycle','Derived','The positive and negative corrections to the frozen mean motion cancel over complete anomaly cycles. This is an algebraic property of the unchanged periodic manda term, not a fit. <a href="#commentary-nilakantha">Review Nīlakaṇṭha’s gati audit →</a>',['1.3','1.4','3.21','3.22']])
function nilPanel(){
 const d=nilakantha,s=d.summaries.all
 return '<p>Original Sanskrit commentary on Kālakriyā and Golapāda. Native velocities and centre geometry are tested independently; NASA enters only after predictions are frozen.</p>'+
 '<div class="stats">'+[[s.cone.count,'Native phases'],[s.cone.count*d.methods.length,'Rate iterations'],[s.cone.count*d.geometries.length,'Classification controls'],[10,'Open recent cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit witnesses',table(['Passage','Sanskrit','Reading / edition'],d.source.witnesses.map(r=>[r[0],'<span lang="sa">'+r[1]+'</span>',r[2]+' '+a(r[3],'Source')]))+'<p>Electronic printed-edition transcriptions, not a fresh manuscript collation. The follow-up <a href="#commentary-grahananirnaya">Grahaṇanirṇaya audit</a> tests the literal rule and documents its remaining magnitude discrepancy.</p>')+
 box('True instantaneous gati', '<p>n − g C/√(R²−B²), B=qJ(A), C=qJ(90°−A), g=n−apsis rate. The derivative control follows the existing table and is not a separate transmitted rule.</p>'+table(['Method','Max rate error (°/day)','Max one-step error (min)','Max steps','Max root error (s)'],d.methods.map(k=>[k,s.rate[k].max_error_deg_day.toExponential(6),fx(s.rate[k].max_one_step_error_min,6),s.rate[k].max_iterations,fx(s.rate[k].max_root_error_s,6)])))+
 box('Manda cycle closure',table(['Track','Period (days)','Intervals','Positive (°)','Negative (°)','Net (°)'],d.cycle_closure.map(r=>[r.body,fx(r.anomaly_period_days,9),r.intervals,fx(r.positive_integral_deg,6),signed(r.negative_integral_deg,6),r.closure_deg.toExponential(3)])))+
 box('Closest centre vs opposition','<p>Planar vs spherical minimum boundary gap differs by at most '+fx(s.lunar.max_min_gap_difference_arcmin,9)+'′. Maximum paired duration difference '+fx(s.lunar.max_duration_difference_s,6)+' s. Largest centre-minimum shift among native lunar eclipses '+fx(s.lunar.max_peak_shift_eclipse_min,6)+' min. Solar global cone is unchanged; no observer.</p>')+
 box('All periods · all three geometries',table(['Period','Phases','Matches*','Miss','Extra','Wrong type'],Object.entries(d.summaries).map(([p,s])=>[p,s.cone.count,s.cone.matches,s.cone.miss,s.cone.extra,s.cone.wrong_type]))+'<p>*Includes non-eclipses. All geometry versions preserve baseline classes.</p>')+
 '<div class="box"><h3>Case diagnostics</h3><div class="tools"><label>Period <select id="nilPeriod"><option value="recent">2025–26</option><option value="transfer">2021–22</option><option value="season_holdout">2023–24</option><option value="all">All</option></select></label><label>Rate method <select id="nilMethod">'+d.methods.map(k=>'<option value="'+k+'"'+(k==='nil_jya'?' selected':'')+'>'+k+'</option>').join('')+'</select></label></div><div id="nilRows"></div><div id="nilTrace"></div></div>'+
 '<p>'+a(repo+'docs/NILAKANTHA.md','Reviewed source ledger')+' · '+a(repo+'nilakantha_audit.py','Reproducible audit')+' · '+a(repo+'validation/nilakantha.json','Reviewed data')+'</p>'
}
function initNil(){
 const d=nilakantha;let selection=null
 function choose(r){
  selection=r
  const k=$('nilMethod').value,q=r.rates[k],n=r.state
  $('nilTrace').innerHTML='<h3>'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</h3><p>NASA '+pataKind(r.expected)+'; native '+pataKind(r.geometry.cone.kind)+'.</p>'+table(['Quantity','Value'],[['Native phase UT',r.ut],['Phase residual (min)',signed(r.phase_residual_min,6)],['Pāta (°)',fx(n.pata,6)],['Mandocca (°)',fx(n.mandocca,6)],['Sun / Moon rate (°/day)',q.rate_deg_day.map(v=>fx(v,9)).join(' / ')],['One-step error (min)',signed(q.one_step_error_min,6)],['Iterated root error (s)',fx(q.root_error_s,6)],['Spherical centre minimum shift (min)',r.centre_minima?signed(r.centre_minima.spherical.shift_min,6):'Not applicable']])+table(['Geometry','Type','Minimum gaps'],Object.entries(r.geometry).map(([name,g])=>[name,pataKind(g.kind),Object.entries(g.minima).map(([e,x])=>e+' '+signed(x.gap,6)+' '+g.units).join('; ')]))+ '<details><summary>Rate iteration trace</summary>'+table(['Kali day','Phase gap (°)','Sun rate','Moon rate','Shift (min)'],q.steps.map(x=>[fx(x.day,9),signed(x.gap_deg,9),fx(x.sun_deg_day,8),fx(x.moon_deg_day,8),signed(x.shift_min,6)]))+'</details>'
  log('commentary.nilCase',{period:r.period,k:r.k,method:k,state:n,rate:q,geometry:r.geometry})
 }
 function draw(){
  const p=$('nilPeriod').value,rows=d.cases.filter(r=>p==='all'||r.period===p)
  $('nilRows').innerHTML=table(['Case','NASA','Native','Phase residual (min)'],rows.map((r,i)=>['<button class="link nilCase" data-i="'+i+'">'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</button>',pataKind(r.expected),pataKind(r.geometry.cone.kind),signed(r.phase_residual_min,6)]))
  all('.nilCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows.includes(selection)?selection:rows[0])
 }
 $('nilPeriod').onchange=$('nilMethod').onchange=draw;draw()
 log('commentary.nilAudit',{summary:d.summaries.all,cycles:d.cycle_closure,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const samskara=audit.samskara
finding('Source','IV.1 commentary · distinguish the quoted Śakābda saṃskāra','The commentary says positions differ from sight even after deśāntara, bhujāvivara and caradala. Haridatta is the author of the quoted correction per the source-book; the electronic edition repeats unmarked commentary layers. It is not an original Āryabhaṭīya rule.','1.3 1.4 1.5 3.21 3.25','samskara','commentary-samskara')
finding('Source','Śakābda verse is an interpolation in Laghubhāskarīya I','Shukla identifies the additional verse in MS A between I.17–18 and excludes it from Bhāskara I’s original text. Distinguish the Sanskrit root from the historically transmitted commentary.','1.2 1.3 1.4 3.10','samskara','commentary-samskara')
finding('Calculation','Decode vāgbhāva by kāṭapayādi, not Arya numerals','v-bh-v gives 444. dh-n, ś-t, l-y give 9,65,13; m-d, v-l-y, r-g give 85,134,32. The three corrections to eastward mean longitude are −9/85, −65/134 and −13/32 arcmin per elapsed Śaka year after 444. Sun excluded.','1.2 1.3 1.4 1.5','samskara','commentary-samskara')
finding('Source','Siddhāntadīpikā after V.77 · Parameśvara refines Haridatta','Verses 5–7 retain four fifths of the lunar correction, eleven twelfths of the nodal correction, and the whole apsidal correction; the Sun is excluded. The stated purpose is correspondence with observation, not an independent original Kali rule.','1.3 1.4 1.5 4.34 4.48','samskara','commentary-samskara')
finding('Calculation','Kali 1,651,700 · four-body historical arithmetic closure','The native completed solar-year count 4522 gives Śaka 1343. Haridatta plus the refinement reproduces Parameśvara’s checkpoint within 25.653″ (all 4 within half an arcminute); the 1342 label gives 3/4. No correction is applied to any forecast.','1.3 1.4 1.5 3.10 4.48','samskara','commentary-samskara')
finding('Discrepancy','A common clock shift cannot explain the four historical residuals','Dividing each wrapped residual by its frozen signed mean rate gives +0.007124, −0.095955, −65.273809 and +105.179044 days. The nearest-branch spread is 170.452853 days. Not a global epoch search.','1.3 1.4 1.5 3.3 3.25','samskara','commentary-samskara')
finding('Calculation','Later bījas imply effective revolution-rate changes','The refined linear corrections amount to −288/17 lunar, −6500/67 apsidal and −3575/48 eastward nodal revolutions per yuga plus an anchor intercept. Applying them would violate the frozen-rate policy even without editing the canonical numerals.','1.3 1.4 1.5 3.10','samskara','commentary-samskara')
finding('Source','Historical phase direction is not the current engine direction','Parameśvara reports observed eclipses preceding his calculations; the present unfitted predictions are early relative to the reference. Do not generalize his experience to a different model and epoch. The same excursus calls for future verification.','4.34 4.37 4.38 4.48','samskara','commentary-samskara')
finding('Calculation','IV.7 commentary · repeated bhujāvivara is a bounded clock conversion','Iterate t=x+E(t)/V, with V=360 or a separate sidereal-divisor control. Finite differences telescope over all 24 tested 366-day loops. Maximum coordinate shift 8.591752 min, one-vs-repeat difference 0.027218 s; physical phase roots identical at represented precision. No observer.','1.4 3.3 3.5 3.25','samskara','commentary-samskara')
finding('Discrepancy','All 10 recent cases survive the clock replay','Ten combinations of direct/raw-jyā and five clock modes, 148 phases, 1,480 classifications. All preserve baseline types; max gap delta 0.000001334 yojana. Native predictions hashed before historical comparisons and NASA. 0 improved and 0 regressed.','1.3 1.4 3.21 3.25 4.34 4.38 4.41','samskara','commentary-samskara')
findings.push(['modular','Bhujāntara telescopes instead of accumulating','Derived','Repeat the solar bhujāvivara time conversion with a common fractional day for all tracks. The sum of day-length differences equals the difference of the two endpoint offsets, not a new secular motion. <a href="#commentary-samskara">Review the historical closure →</a>',['1.4','3.3','3.5','3.25']])
function samskaraPanel(){
 const d=samskara,h=d.historical,s=d.summaries
 return '<p>Historical arithmetic comparison, then source-only clock audit. Historical saṃskāras are documented but never installed in the predictor. NASA is comparison only.</p>'+
 '<div class="stats">'+[[h.years[1].rounded_matches+'/4','Historical values within 30″'],[fx(h.years[1].max_abs_arcsec,3)+'″','Max historical residual'],[fmt(d.profiles.length*s.all['direct/mean'].count),'Phase classifications'],[10,'Open recent cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit witnesses and separate attribution',table(['Passage','Sanskrit','Interpretation / edition'],d.source.witnesses.map(r=>[r[0],'<span lang="sa">'+r[1]+'</span>',r[2]+' '+a(r[3],'Source')]))+'<p>'+a('https://sa.wikisource.org/wiki/लघुभास्करीयम्','Shukla · additional verse in MS A')+' · '+a('https://www.wisdomlib.org/hinduism/book/indian-astronomy-a-source-book/d/doc1621553.html','K. V. Sarma · refinement translation')+'</p>')+
 '<div class="box"><h3>Historical arithmetic · Kali '+fmt(h.day)+'</h3><p>Native completed solar years: '+h.solar_years_exact+'; conventional elapsed Śaka '+h.elapsed_saka+' (= 4522 − 3179). Compare alternate year. All residuals are witness minus reconstructed. This is not forecast initialization.</p><label>Śaka year <select id="samskaraYear"><option value="1343">1343 · derived</option><option value="1342">1342 · calendar control</option></select></label><div id="samskaraHistory"></div></div>'+
 box('A secular change is not a common clock correction',table(['Track','Annual arcmin','Refinement factor','Effective revolutions/yuga','Equivalent time (days)'],h.rows.map(r=>[r.body,r.annual_arcmin,r.factor,r.effective_delta_revolutions_per_yuga,signed(r.equivalent_time_days,6)]))+'<p>Nearest branch spread '+fx(h.equivalent_days_spread,6)+' days. The later rates are not applied to the baseline.</p>')+
 box('Source-only bhujāntara coordinate replay',table(['Period','Phases','Matches*','Miss','Extra','Type'],Object.entries(s).map(([p,v])=>[p,v['direct/mean'].count,v['direct/mean'].matches,v['direct/mean'].miss,v['direct/mean'].extra,v['direct/mean'].wrong_type]))+'<p>*Includes non-eclipses; all profiles preserve baseline classes. 24 telescoping loops give zero closure at represented precision. Coordinate shift is bounded, not secular.</p>')+
 '<div class="box"><h3>Case diagnostics</h3><div class="tools"><label>Period <select id="samskaraPeriod"><option value="recent">2025–26</option><option value="transfer">2021–22</option><option value="season_holdout">2023–24</option><option value="all">All</option></select></label><label>Method <select id="samskaraProfile">'+d.profiles.map(k=>'<option value="'+k+'"'+(k==='direct/repeat_civil'?' selected':'')+'>'+k+'</option>').join('')+'</select></label></div><div id="samskaraMetrics"></div><div id="samskaraRows"></div><div id="samskaraTrace"></div></div>'+
 '<p>'+a(repo+'docs/SAMSKARA_DHRUVA.md','Reviewed source ledger')+' · '+a(repo+'samskara_audit.py','Reproducible audit')+' · '+a(repo+'validation/samskara.json','Reviewed data')+'</p>'
}
function initSamskara(){
 const d=samskara,h=d.historical;let selection=null
 function historical(){
  const y=Number($('samskaraYear').value),s=h.years.find(r=>r.saka===y)
  $('samskaraHistory').innerHTML='<p><b>'+s.rounded_matches+'/4</b> within 30″; maximum residual '+fx(s.max_abs_arcsec,3)+'″.</p>'+table(['Track','Native (°)','Witness (°)','Haridatta (′)','Refined (′)','Residual (″)'],h.rows.map(r=>{const v=r.years.find(i=>i.saka===y);return [r.body,fx(r.native_deg,6),fx(r.witness_deg,6),signed(v.haridatta_arcmin,6),signed(v.paramesvara_arcmin,6),signed(v.witness_minus_arithmetic_arcsec,3)]}))
  log('commentary.samskaraHistorical',{saka:y,summary:s})
 }
 function choose(r){
  selection=r
  const k=$('samskaraProfile').value,q=r.profiles[k],b=r.profiles['direct/mean']
  $('samskaraTrace').innerHTML='<h3>'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</h3><p>NASA '+pataKind(r.expected)+'; native '+pataKind(q.kind)+'.</p>'+table(['Quantity','Frozen baseline','Selected'],[['Physical UT',b.ut,q.ut],['Nominal Kali day',fx(b.nominal_day,9),fx(q.nominal_day,9)],['Clock coordinate shift (min)',signed(b.coordinate_shift_min,6),signed(q.coordinate_shift_min,6)],['Physical root error (s) vs same longitude rule',fx(b.physical_root_error_s,6),fx(q.physical_root_error_s,6)],['Phase residual (min)',signed(b.residual_min,6),signed(q.residual_min,6)],['Pāta (°)',fx(b.node_deg,6),fx(q.node_deg,6)],['Mandocca (°)',fx(b.apsis_deg,6),fx(q.apsis_deg,6)]])+table(['Boundary gap (yojana)','Frozen baseline','Selected'],Object.keys(b.gaps).map(g=>[g,signed(b.gaps[g],6),signed(q.gaps[g],6)]))
  log('commentary.samskaraCase',{period:r.period,k:r.k,profile:k,baseline:b,selected:q})
 }
 function draw(){
  const p=$('samskaraPeriod').value,k=$('samskaraProfile').value,rows=d.cases.filter(r=>p==='all'||r.period===p),s=d.summaries[p][k]
  $('samskaraMetrics').innerHTML='<p><b>'+s.matches+'/'+s.count+'</b> matches; '+s.improved+' improved, '+s.regressed+' regressed; '+fx(s.phase_mae_min,6)+' min phase MAE.</p>'
  $('samskaraRows').innerHTML=table(['Case','NASA','Native','Clock shift (min)','Phase error (min)'],rows.map((r,i)=>['<button class="link samskaraCase" data-i="'+i+'">'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</button>',pataKind(r.expected),pataKind(r.profiles[k].kind),signed(r.profiles[k].coordinate_shift_min,6),signed(r.profiles[k].residual_min,6)]))
  all('.samskaraCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows.includes(selection)?selection:rows[0])
  log('commentary.samskaraProfile',{period:p,profile:k,summary:s})
 }
 $('samskaraYear').onchange=historical
 $('samskaraPeriod').onchange=$('samskaraProfile').onchange=draw;historical();draw()
 log('commentary.samskaraAudit',{historical:h,summaries:d.summaries.all,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}

const mb=audit.mahabhaskariya
finding('Source','Mahābhāskarīya IV–V · separate longitude and eclipse chapters','Chapter IV has 64 verses on longitude, motion and tithi; V has 78 on eclipses. The printed-edition transcription uses different prakaraṇa numbering (11.63 = IV.64). Separate Bhāskara, Govindasvāmin and Siddhāntadīpikā evidence is linked in the ledger.','2.31 3.17 3.21 3.25 4.34 4.38 4.41','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','IV.4–6 · raw bhujāphala and inverse jyā','Govindasvāmin explains the quadrants and 80 divisor: 3/80 and 7/80 are the already frozen Sun and Moon epicycle fractions. Compare direct arcminutes with the existing inverse-jyā reading; no new rate.','1.10 1.12 3.17 3.21 3.22','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','IV.9–12 and 19–23 · two karṇa iterations','Repeat the literal epicycle and eccentric triangles. Eccentric agrees with the prior analytic root within 7e−11 arcmin; the two iterations differ up to 1.742714′ because interpolated jyā does not exactly conserve the circular squared norm. Preserve both.','1.10 1.12 2.17 3.17 3.21','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','IV.13–18 · karṇabhukti, jīvabhukti and daily motion','Karṇabhukti = mean motion × R/K. IV.14 uses solar current jyā difference, IV.15–17 sums elapsed lunar jyā segments including apsis motion. IV.18 distinguishes yesterday-to-today from today-to-tomorrow. None is a new mean revolution.','1.3 1.4 1.12 3.17 3.21 3.25','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','IV.64 · signed parva and aviseṣa','Govindasvāmin directly connects the parva remainder to the relative-motion rule. 3,552 iterative phase estimates from the two adjacent mean dawns converge to native roots within 0.000021 seconds. Single-step error reaches 30.873 min.','2.31 3.3 3.21 3.25 4.38','mahabhaskariya','commentary-mahabhaskariya')
finding('Source','IV.7,24,29–30 · bhujāntara is a clock conversion','The dawn conversion uses solar equation of center in time units. Explicit fractional Kali day already specifies the instant. Do not apply a second correction as if it were an independent secular longitude. IV.35–36 uses the longitude sum for vyatīpāta, not parva difference or nodal longitude.','1.4 3.3 3.5 3.21 3.25 4.34 4.38','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','V.30–31 · distance-dependent vikṣepa','Govindasvāmin derives β_arcmin = 270 × J(Moon−pāta)/K_M by two proportions. At mean distance 270/3438 = 15/191 (V.14–16). This is a distinct attested latitude route, not an adjusted inclination. Max latitude change 23.552 arcmin.','1.8 1.12 3.21 4.34 4.38 4.48','mahabhaskariya','commentary-mahabhaskariya')
finding('Pattern','V.30 · lunar distance cancels from the linear transverse projection','Combine d_M = d̄_M K_M/R and β = 270′ J(u)/K_M: d_M β_rad = d̄_M (270′ in rad) J(u)/R. Closure 9.1e−13 yojana over 148 phases. This is a small-angle projection, not exact spatial height or invariant shadow margin.','1.6 1.8 1.12 4.34 4.38 4.41','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','V.2–7 and 71–73 · disc / shadow alternatives','V.2 rounded radii reconcile with frozen exact yojana ratios. V.5 gives angular size R D/d. V.6–7 shortcut uses karṇabhukti with seconds corrections; the full shadow triangle also uses solar distance. Max shortcut shadow difference 3.122263 arcmin.','1.6 1.7 2.10 4.39 4.40 4.41','mahabhaskariya','commentary-mahabhaskariya')
finding('Calculation','V.74–76 · lunar contacts without ten observer jyās','3,552 endpoint attempts using the phase-fixed interpolated chord, with 264 converged and 3,288 negative initial radicands. Moving-chord durations differ up to 2.470 min. These are native numerical comparisons, not NASA contact accuracy.','2.17 2.31 4.38 4.41 4.42 4.43 4.44','mahabhaskariya','commentary-mahabhaskariya')
finding('Discrepancy','Full Chapter IV–V factorial replay preserves all ten discrepancies','24 profiles × 148 phases. All retain the baseline classes, 120/148 matches including no-eclipse controls, 39/49 recent. The early phase lead persists. LE09708 inner gap increases from +0.896342 to +5.043398 yojana with IV jyā and V distance-dependent latitude.','1.3 1.4 1.8 3.21 4.34 4.38 4.41 4.42','mahabhaskariya','commentary-mahabhaskariya')
finding('Source','Commentarial bīja and local nati are outside the freeze','The IV opening commentarial material explicitly acknowledges deviations after ordinary corrections and cites further corrections from observation. V solar lambana/nati depend on an actual horizon. Neither is applied in this location-free, no-reinitialization audit; the original baseline remains unchanged.','1.3 1.4 3.10 4.33 4.34 4.37 4.48','mahabhaskariya','commentary-mahabhaskariya')
findings.push(['symmetry','Distance cancellation in Bhāskara’s vikṣepa','Derived','Mahābhāskarīya V.30–31 divides 270′ × jyā of Moon minus pāta by lunar karṇa. Multiplying angular latitude in radians by true distance cancels karṇa in the linear projection. It changes eclipse margins, but none of the 148 classifications. <a href="#commentary-mahabhaskariya">Review Chapter IV–V →</a>',['1.8','1.12','3.21','4.34','4.38']])
function mbLabel(k){return k==='baseline'?'Frozen baseline':k.replace('jya/','jyā/').replace('eccentric/','eccentric/').replace('epicycle/','epicycle jyā/')}
function mbPanel(){
 const d=mb,ss=d.summaries,x=d.checks
 return '<p>Bhāskara I, Mahābhāskarīya IV.1–64 and V eclipse rules, Govindasvāmin and Parameśvara. A source-alternative audit, not a replacement of the frozen predictor. NASA is comparison only; all 24 profiles and 148 phases were predicted before reference files were opened.</p>'+
 '<div class="stats">'+[[fmt(Object.keys(d.profiles).length*ss.all.baseline.count),'Phase classifications'],[Object.keys(d.profiles).length,'Profiles'],[ss.recent.baseline.miss+ss.recent.baseline.extra+ss.recent.baseline.wrong_type,'Open recent cases'],[ss.all.baseline.improved,'Resolved eclipse cases']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Sanskrit evidence · source readings',table(['Verse','Sanskrit excerpt','Interpretation'],d.source.witnesses.map(r=>[r[0],'<span lang="sa">'+r[1]+'</span>',r[2]]))+'<p>'+d.source.links.map(r=>a(r.url,r.author+' · '+r.work)).join(' · ')+'</p>')+
 box('Distance-dependent vikṣepa · V.30–31','<p>β (arcmin) = 270 × J(Moon − pāta) / K_M. At mean distance 270/3438 = '+x.latitude_mean_slope+'. Since d_M = d̄_M K_M/R, the linear projected height d_M β_rad cancels K_M. Maximum latitude change '+fx(x.max_viksepa_change_arcmin,6)+'′; projection closure '+x.max_linear_height_closure_yojana.toExponential(3)+' yojana. The spatial height uses sin β, not this linear approximation.</p><p>V.6–7 and V.71–73 shadow diameter differ by up to '+fx(x.max_shadow_shortcut_delta_arcmin,6)+'′. Epicycle vs eccentric karṇa differs up to '+fx(x.max_epicycle_eccentric_delta_arcmin,6)+'′ from table interpolation.</p>'+refsFor(['1.8','1.12','3.21','4.34','4.38','4.39','4.40']))+
 box('Baseline & control periods',table(['Period','Phases','Matches*','Miss','Extra','Type'],Object.entries(ss).map(([key,v])=>[({transfer:'2021–22',season_holdout:'2023–24',recent:'2025–26',all:'All'})[key],v.baseline.count,v.baseline.matches,v.baseline.miss,v.baseline.extra,v.baseline.wrong_type]))+'<p>*Includes no-eclipse controls. All 24 profiles preserve every baseline classification. No penumbral-only lunar classification. Solar chord/shortcut alternatives use the same global cone, not a local nati calculation.</p>')+
 '<div class="box"><h3>Profile and case diagnostics</h3><div class="tools"><label>Period <select id="mbPeriod"><option value="recent">2025–26</option><option value="transfer">2021–22</option><option value="season_holdout">2023–24</option><option value="all">All</option></select></label><label>Method <select id="mbProfile">'+Object.keys(d.profiles).map(k=>'<option value="'+k+'"'+(k==='jya/distance/cone'?' selected':'')+'>'+mbLabel(k)+'</option>').join('')+'</select></label></div><div id="mbMetrics" aria-live="polite"></div><div id="mbRows"></div><div id="mbTrace" aria-live="polite"></div></div>'+
 box('IV.64 · relative-motion iteration',table(['Longitude / rate / direction','Max first-step error (min)','Max converged delta (s)','Iterations'],Object.entries(d.rate_summary).map(([k,r])=>[k,fx(r.max_single_step_error_min,6),r.max_iter_error_s.toExponential(3),r.max_iterations])))+
 box('V.74–76 · lunar half-chord iteration',table(['Latitude / diameter / rate','Pairs','Converged endpoints','No initial chord','Max duration Δ min'],Object.entries(d.contact_summary).map(([k,r])=>[k,r.pairs,r.statuses.converged||0,r.statuses.no_initial_chord||0,fx(r.max_duration_delta_min,6)]))+'<p>Phase-fixed node, size and daily motions in literal interpolation; moving-chord numeric control recomputes them. Positive radicands only. No fitted constants or observer.</p>')+
 '<p>'+a(repo+'docs/MAHABHASKARIYA_IV_V.md','Reviewed source ledger')+' · '+a(repo+'mahabhaskariya_audit.py','Reproducible audit')+' · '+a(repo+'validation/mahabhaskariya.json','Reviewed data')+'</p>'
}
function initMB(){
 const d=mb;let selection=null
 function choose(r){
  selection=r
  const key=$('mbProfile').value,x=r.profiles[key],b=r.profiles.baseline
  $('mbTrace').innerHTML='<h3>'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</h3><p>NASA '+pataKind(r.expected)+'; '+mbLabel(key)+' '+pataKind(x.kind)+'. Pāta '+fx(x.pata,6)+'°, mandocca '+fx(x.mandocca,6)+'°.</p>'+
  table(['Quantity','Baseline','Selected'],[['Phase UT',b.ut,x.ut],['Phase residual (min)',signed(b.residual_min,6),signed(x.residual_min,6)],['Latitude (arcmin)',signed(b.beta_deg*60,6),signed(x.beta_deg*60,6)],['Moon true distance (yojana)',fx(b.moon_distance,6),fx(x.moon_distance,6)],['Shadow diameter (yojana)',fx(b.shadow_diameter_yojana,6),fx(x.shadow_diameter_yojana,6)]])+
  table(['Boundary','Baseline ('+b.units+')','Selected ('+x.units+')'],Object.keys(x.minima).map(k=>[k,signed(b.minima[k].gap,6),signed(x.minima[k].gap,6)]))+
  table(['Angular diameter','Full distance rule (′)','Speed shortcut (′)'],Object.keys(x.disc_arcmin).map(k=>[k,fx(x.disc_arcmin[k],6),fx(x.shortcut_arcmin[k],6)]))+
  (r.body==='LE'?'<h4>Lunar contact audit · distance / chord / karṇa</h4>'+table(['Boundary','First','Last','Literal duration (min)','Moving duration (min)'],Object.entries(r.contacts['distance/chord/karna']).map(([k,v])=>[k,v.first.status,v.last.status,v.literal_duration_min===undefined?'—':fx(v.literal_duration_min,3),v.moving_duration_min===undefined?'—':fx(v.moving_duration_min,3)])):'')+
  '<p>Negative gap = intersection. Positive gap = clearance. Different geometry units must not be subtracted.</p>'
  log('commentary.mbCase',{reference:r.reference_id||r.reference_phase,profile:key,expected:r.expected,baseline:b,chosen:x})
 }
 function draw(){
  const p=$('mbPeriod').value,key=$('mbProfile').value,rows=d.cases.filter(r=>p==='all'||r.period===p),s=d.summaries[p][key]
  $('mbMetrics').innerHTML='<p><b>'+s.matches+'/'+s.count+'</b> matches · '+s.improved+' improved · '+s.regressed+' regressed · '+fx(s.phase_mae_min,3)+' min phase MAE.</p>'
  $('mbRows').innerHTML=table(['Case','Reference','Baseline','Selected','Phase Δ (min)'],rows.map((r,i)=>['<button class="link mbCase" data-i="'+i+'">'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</button>',pataKind(r.expected),pataKind(r.profiles.baseline.kind),pataKind(r.profiles[key].kind),signed(r.profiles[key].residual_min,3)]))
  all('.mbCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows.includes(selection)?selection:rows[0])
  log('commentary.mbProfile',{period:p,profile:key,summary:s})
 }
 $('mbPeriod').onchange=$('mbProfile').onchange=draw;draw()
 log('commentary.mbAudit',{checks:d.checks,summary:d.summaries.all,freeze:d.frozen_sha256})
}

const pratyabda=audit.pratyabda
finding('Source','III.10 · pratyabdaśodhana is a signed annual calendar interval','Bhāskara I defines it from Caitra bright-first sunrise to the mean solar revolution completion, by the rule of three with the yuga civil days. Lines 4986–5001 distinguish elapsed and remaining time; the revolution count is retained.','1.3 1.4 3.3 3.5 3.10 3.11','pratyabda','commentary-pratyabda')
finding('Calculation','Mahābhāskarīya I.22 · 11 + 389/6000 excess tithis per solar year','Govindasvāmin decodes the intercalary count. 30 × 1,593,336 / 4,320,000 = 11 + 389/6000 exactly. Divide the accumulated excess by 30 to find intercalary months; retain the remainder.','1.3 1.4 3.3 3.10','pratyabda','commentary-pratyabda')
finding('Calculation','I.23–26 · avama fraction and correction to the 64-tithi shortcut','5 + 29/36 + 43/72000 equals the exact annual omitted tithis. The interval is 63.9088993238 mean tithis, not exactly 64. At Kali years 813 and 2764 the coarse borrowing decision misses an omission, giving a one-day error. The exact source ratio fixes both.','1.3 1.4 3.3 3.5 3.10','pratyabda','commentary-pratyabda')
finding('Calculation','I.27–28 · 149/576 and the signed year correction','D/S − 360 = 5 + 149/576. Combine with the omitted-day count and the intercalary remainder, obtaining Q = R − C. There are 87 negative Q among 5130 mean calendar checkpoints, not all subtractive.','1.3 1.4 3.3 3.5 3.10','pratyabda','commentary-pratyabda')
finding('Source','Keep mean Caitra dawn distinct from true pratipad','Śaṅkaranārāyaṇa on Laghubhāskarīya I.4–8 derives intercalation and avamas by subtracting corresponding yuga counts. The first mean dawn after the preceding mean new moon can be tithi 2 (81 of 5130); no observed calendar date is inferred. I.40’s whole-tithi extra day must not be duplicated at an exact dawn.','1.3 1.4 3.3 3.5 3.10 3.11','pratyabda','commentary-pratyabda')
finding('Calculation','I.29–30 · preserve the grahatanū and solar dhruva','Govindasvāmin and the Siddhāntadīpikā distinguish the 360y completed solar degrees and the local year fraction. The signed correction yields g−Q = t−R; total solar degrees remain 360St/D. 41,040 track closures at dawn and mean solar returns are exact.','1.3 1.4 1.5 3.3 3.5 3.10','pratyabda','commentary-pratyabda')
finding('Calculation','I.32–35 · Moon, pāta and mandocca fractions reduce exactly','The Moon 13 + 83/225 − 11/(50×3600), retrograde pāta −(1/20 + 1/270 + 113/(600×3600)), and mandocca 1/10 + 7/(9×60) + 11/(60×3600) − 1/(20×216000) equal their original revolution ratios. The source’s arcminutes, arcseconds and tatparas must remain separate.','1.3 1.4 1.5 3.2 3.10','pratyabda','commentary-pratyabda')
finding('Source','I.31 · the solar conversion is explicitly coarse','Govindasvāmin calls the subtraction of 1/70 day and 2/5 vighaṭikās per local civil day sthūla, not sūkṣma. The exact factor 207360/210389 differs from 62093/63000 by 4177/13254507000. In the replay the shortcut changes timing by at most 9.98 seconds; no constants were fitted.','1.3 1.4 3.3 3.5 3.10','pratyabda','commentary-pratyabda')
finding('Discrepancy','Annual reduction does not alter 148 eclipse phase clocks','All baseline and exact phase times, cone gaps and classes are identical, including the 10 remaining recent discrepancies. All 148 phases still lead the reference; the exact mean absolute timing error is 219.03 minutes. The documented shortcut changes no class.','1.3 1.4 3.10 3.21 4.34 4.39 4.41 4.42','pratyabda','commentary-pratyabda')
finding('Discrepancy','The near-total LE09708 gap is not an annual-clock error','LE09708 remains partial, inner gap +0.896342 yojana. Annual conversion only changes the time parametrization of the same Sun–Moon–pāta trajectory. The geometrical discrepancies require separate source evidence, not an annual shift.','1.4 3.10 4.34 4.39 4.40 4.41 4.42','pratyabda','commentary-pratyabda')
findings.push(['modular','Pratyabdaśodhana · a signed calendar remainder','Derived','Bhāskara’s annual correction converts mean Caitra dawn to the solar return, with 41,040 exact track closures. A 64-tithi shortcut fails at two year checkpoints; using the original exact ratio resolves both without altering an eclipse type. <a href="#commentary-pratyabda">Review the annual ledger →</a>',['1.3','1.4','3.3','3.5','3.10']])
function pratyabdaPanel(){
 const d=pratyabda,a0=d.annual,ss=d.summaries
 return '<p>Original Āryabhaṭīya III.10 with Mahābhāskarīya I.22–35, 40, Govindasvāmin, Parameśvara and Śaṅkaranārāyaṇa. The year conversion is native arithmetic; no observer, modern initialization or constants change.</p>'+
 '<div class="stats">'+[[fmt(a0.track_closure_checks),'Exact track closures'],[a0.shortcut64_errors.length,'Calendar borrow errors resolved'],[d.summary.exact_changed_classes,'Eclipse classes changed'],[fx(d.summary.max_shortcut_shift_s,2)+' s','Max I.31 shift']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Source fractions · independently reduced',table(['Quantity','Source fraction','Original ratio'],[['Intercalary tithis / solar year','11 + 389/6000','66389/6000'],['Avamas / solar year','5 + 29/36 + 43/72000','418043/72000'],['Solar-civil day difference','5 + 149/576','3029/576'],['Tithis between avamas','Exact T/V',a0.avama_spacing_tithis_exact],...Object.entries(a0.ratio_ledger).map(([k,v])=>[k,v.source_exact,v.revolution_exact])])+'<p><b>Signed correction:</b> Q = solar return − Caitra dawn. Total solar degrees = 360 × elapsed solar years + (civil interval − Q) × 207360/210389. The native state is identical to the Kali revolution clock.</p>'+refsFor(['1.3','1.4','1.5','3.3','3.5','3.10','3.11']))+
 box('Annual checkpoints · exact mean calendar',table(['Kali year','Dawn (civil day)','Solar return (exact day)','Q (exact days)','Mean tithi at dawn'],a0.checkpoints.map(r=>[r.year,r.caitra_dawn,r.solar_return,r.correction,r.mean_tithi_at_dawn]))+'<p>'+a0.signed_add_years+' negative corrections and '+a0.omitted_mean_pratipad_years+' skipped mean pratipad dawns among '+a0.year_count+' checkpoints (Kali years 0–5129). These are not observed calendar dates.</p>')+
 box('Two genuine calendar discrepancies · I.23–24',table(['Kali year','64-tithi Q','Exact Q','Cause'],a0.shortcut64_errors.map(r=>[r.year,r.correction64,r.correction,'Missing avama borrow']))+'<p>Exact spacing = '+fx(a0.avama_spacing_tithis,10)+' mean tithis. The exact borrow fixes both day-count discrepancies; neither is in 2021–26.</p>')+
 box('Eclipse replay · reference only after prediction',table(['Interval','Phases','Matches*','Miss','Extra','Wrong type','Early'],Object.entries(ss).map(([k,v])=>[({transfer:'2021–22',season_holdout:'2023–24',recent:'2025–26',all:'All'})[k],v.exact.count,v.exact.matches,v.exact.miss,v.exact.extra,v.exact.wrong_type,v.exact.early]))+'<p>*Matches include no-eclipse controls. Native lunar geometry is umbral only. I.31 gives a maximum '+fx(d.summary.max_shortcut_shift_s,3)+' seconds shift; no class changes.</p>')+
 '<div class="box"><h3>Review each eclipse and extra</h3><div class="tools"><label>Period <select id="pratyabdaPeriod"><option value="recent">2025–26</option><option value="transfer">2021–22</option><option value="season_holdout">2023–24</option><option value="all">All</option></select></label></div><div id="pratyabdaRows"></div><div id="pratyabdaTrace" aria-live="polite"></div></div>'+
 '<p>'+d.source.links.map(r=>a(r.url,r.author+' · '+r.work)).join(' · ')+' · '+a(repo+'docs/PRATYABDA.md','Reviewed source ledger')+' · '+a(repo+'validation/pratyabda.json','Reviewed data')+'</p>'
}
function initPratyabda(){
 const d=pratyabda
 function choose(r){
  const x=r.profiles.exact,b=r.profiles.mb31
  $('pratyabdaTrace').innerHTML='<h3>'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</h3><p>NASA '+pataKind(r.expected)+'; native '+pataKind(x.kind)+'. Kali solar year '+r.annual.year+'; Q = '+r.annual.correction_exact+' days.</p>'+table(['Calculation','Phase (UT)','Phase residual (min)','Class'],Object.entries(r.profiles).map(([key,v])=>[key,v.ut.replace('T',' '),signed(v.residual_min,5),pataKind(v.kind)]))+table(['Geometry gap (yojana)','Exact','I.31'],Object.entries(x.gaps).map(([k,v])=>[k,signed(v,6),signed(b.gaps[k],6)]))+'<p>Shortcut shift '+signed(r.shortcut_delta_s,6)+' seconds. Pāta '+fx(x.pata,6)+'°, mandocca '+fx(x.mandocca,6)+'°, latitude '+signed(x.beta_deg,6)+'°.</p>'
  log('commentary.pratyabdaCase',{case:r})
 }
 function draw(){
  const period=$('pratyabdaPeriod').value,rows=d.cases.filter(r=>period==='all'||r.period===period)
  $('pratyabdaRows').innerHTML=table(['Case','Reference','Exact','Shortcut','Phase Δ (min)','Shortcut Δ (s)'],rows.map((r,i)=>['<button class="link pratyabdaCase" data-i="'+i+'">'+(r.reference_id||'Extra '+r.reference_phase.slice(0,10))+'</button>',pataKind(r.expected),pataKind(r.profiles.exact.kind),pataKind(r.profiles.mb31.kind),signed(r.profiles.exact.residual_min,3),signed(r.shortcut_delta_s,3)]))
  all('.pratyabdaCase').forEach(b=>b.onclick=()=>choose(rows[+b.dataset.i]))
  if(rows.length)choose(rows[0])
  log('commentary.pratyabdaPeriod',{period,count:rows.length})
 }
 $('pratyabdaPeriod').onchange=draw;draw()
 log('commentary.pratyabdaAudit',{summary:d.summary,annual:d.annual,frozen:d.frozen_sha256})
}

const epoch499=audit.epoch_499
finding('Source','III.10 · sixty times sixty years and the three quarters','Bhāskara I explains 3,240,000 years in three completed equal quarters, followed by 3600 years; Āryabhaṭa reports age 23. The subtraction gives Kali year count 3577, not an independently observed birth instant.','1.5 3.6 3.10','epoch499','commentary-epoch499')
finding('Calculation','3600 solar years equal 1,314,931.25 civil days','I.3–4 give 4,320,000 solar turns and 1,577,917,500 civil days. At the conventional Kali origin this yields JD 1903396.789675926, Julian 21 March 499 / Gregorian 22 March 499 at nominal 06:57:08 UT. The calendar date is conditional on the existing origin.','1.3 1.4 3.3 3.5 3.10','epoch499','commentary-epoch499')
finding('Source','Bhāskara explicitly retains the Kali apsis and node offsets','III.10 commentary lines 4975–4985 prescribe three signs for candrocca, six for Rāhu and Friday for the Kali count. Full-yuga calculation instead starts Wednesday; longitude follows the revolution remainder, not a new observed origin.','1.4 1.5 3.10','epoch499','commentary-epoch499')
finding('Calculation','The 499 checkpoint is not a conjunction','At exactly 3600 solar years the mean Sun is 0°, Moon 280.8°, mandocca 35.7°, pāta 352.2°. The true elongation is 283.248755°. III.11 establishes coincident initial counting periods, not annual alignment of all bodies.','1.3 1.4 1.5 3.10 3.11 3.22','epoch499','commentary-epoch499')
finding('Calculation','Annual revolution reduction without physical reinitialization','Bhāskara III.10 explains pratyabdaśodhana by completion of the solar revolution and the Caitra year boundary. A change of arithmetic origin retaining all checkpoint angles gives 136 exact closure tests; resetting the Moon to 0° would jump +79.2°. No reset is applied.','1.3 1.4 3.3 3.5 3.10','epoch499','commentary-epoch499')
finding('Discrepancy','499 CE is not uniquely closest to zero','The DE441 comparison of 464 epochs across 29 windows gives 400 CE −0.274002°, 499 −0.079856°, 600 +0.074168°. The latter has the smallest absolute circular mean. The mean residual changes sign around the author era, not a demonstrated exact calibration date.','1.3 1.4 3.10 3.11','epoch499','commentary-epoch499')
finding('Discrepancy','499 sample dispersion exceeds its mean residual','The 16 samples range −1.022435° to +1.265801°; 10 negative and 6 positive, sample SD 0.757525°. Leave-one-out arithmetic means remain negative; the exact 3600-year instant is unsampled (nearest reference 0.789676 day earlier).','1.3 1.4 3.10','epoch499','commentary-epoch499')
finding('Discrepancy','Near relative phase does not prove the whole planetary state','In the 499 window true elongation residual is −0.127572°, Sun-relative pāta −0.132046°, lunar apsis −0.470565°. The Sun and Moon mean coordinate residuals in the reference frame are −20.66° and −20.74°; common origin cancels only in their relative phase. Recent early phases remain unresolved.','1.3 1.4 3.10 3.22 4.34','epoch499','commentary-epoch499')
findings.push(['anomalies','499 CE · near-zero relative phase, not a reset','Diagnostic','The exact III.10 checkpoint has Moon 280.8° and Sun 0°. All 136 rational rebase tests close without a reset. 499 is the second-closest sampled historical mean; 600 is marginally closer. <a href="#commentary-epoch499">Compare historical windows →</a>',['1.3','1.4','1.5','3.10','3.11']])
function epoch499Panel(){
 const d=epoch499,q=d.chronology
 return '<p>III.10–11 · 3600 solar years, without reinitialization. Dates are conditional on the frozen conventional Kali origin; DE441 is comparison only.</p>'+
 '<div class="stats">'+[[q.elapsed_days_exact,'Exact civil days'],[q.rebase_checks,'Exact rebase checks'],[d.comparison.sample_count,'Reference samples'],['2 / 29','499 mean rank']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 '<div class="box"><h3>Source-derived checkpoint</h3><p>Julian '+q.julian_ut.replace('T',' ')+' UT · proleptic Gregorian '+q.gregorian_ut.replace('T',' ')+' UT. Mean solar return is not syzygy: the true elongation is '+fx(q.checkpoints[3].true_elongation,6)+'°.</p>'+table(['Kali solar year','Sun °','Moon °','Mandocca °','Pāta °','True elongation °'],q.checkpoints.map(r=>[r.solar_years,...['Sun','Moon','mandocca','pata'].map(k=>r.mean_deg_exact[k]),fx(r.true_elongation,6)]))+'<p>Exact rational degrees shown. The mean Moon would jump +79.2° if reset to zero; this was not applied.</p>'+refsFor(['1.3','1.4','1.5','3.10','3.11'])+'</div>'+
 '<div class="box"><h3>Historical comparison · native minus reference</h3><p>29 windows, 16 samples at 24-day spacing. 499 CE is near zero, but 600 CE is marginally closer. Select a window to inspect dispersion, not a fitted zero-crossing date.</p>'+table(['Year','Mean elongation °','True elongation °','Node/Sun °','Apsis/Sun °','Rank'],d.windows.map(r=>['<button class="link epoch499Case" data-year="'+r.year+'">'+(r.year<=0?(1-r.year)+' BCE':r.year+' CE')+'</button>',signed(r.mean_elongation,5),signed(r.moon_sun,5),signed(r.node_sun,5),signed(r.moon_apsis_sun,5),r.rank]))+'</div><div class="box" id="epoch499Trace" aria-live="polite"></div>'+
 '<p>The reference is an osculating mean proxy, not an ancient observation. No sample at the exact checkpoint; nearest is 0.789676 day earlier. The source provides no authorization for a physical reset. '+a(repo+'docs/EPOCH_499.md','Source ledger')+' · '+a(repo+'validation/epoch_499.json','Reviewed data')+'</p>'
}
function initEpoch499(){
 const d=epoch499
 function choose(year){
  const r=d.windows.find(w=>w.year===year)
  $('epoch499Trace').innerHTML='<h3>Window '+(year<=0?(1-year)+' BCE':year+' CE')+'</h3><p>Mean '+signed(r.mean_elongation,6)+'° · median '+signed(r.median,6)+'° · sample SD '+fx(r.sample_sd,6)+'° · '+r.negative+' negative / '+r.positive+' positive.</p><p>Range '+signed(r.min,6)+'° to '+signed(r.max,6)+'°; leave-one-out arithmetic mean '+signed(r.leave_one_out_min,6)+'° to '+signed(r.leave_one_out_max,6)+'°.</p>'+table(['Four-sample block','Arithmetic mean °'],r.block_means.map((v,i)=>[i+1,signed(v,6)]))+(r.samples?table(['JD','Mean elongation °','Solar manda °','Lunar manda °','True elongation °'],r.samples.map(s=>[fx(s.jd,5),signed(s.mean_elongation,6),signed(s.sun_eq,6),signed(s.moon_eq,6),signed(s.moon_sun,6)])):'')
  log('commentary.epoch499Window',{year,window:r})
 }
 all('.epoch499Case').forEach(b=>b.onclick=()=>choose(+b.dataset.year))
 choose(499)
 log('commentary.epoch499Audit',{chronology:d.chronology,comparison:d.comparison,frozen:d.frozen_sha256})
}

const seasonClock=audit.season_clock
finding('Source','III.2–5 · two signs per ṛtu and six per ayana','Bhāskara names six seasons, three seasons per ayana, and quotes Laṭadeva’s ordering from Makara: each season is the passage of the Sun through two signs. Use true solar longitude for the season and mean motion for calendar count.','3.2 3.5','seasonclock','commentary-seasonclock')
finding('Source','Makara and Karkaṭa are directional boundaries','Bhāskara explicitly gives Uttarāyaṇa from Makara and Dakṣiṇāyana from Karkaṭa; he rejects an independently moving ayana in this passage. IV.1 establishes declination, not merely the sign of seasonal motion. These are native fixed-zodiac boundaries, not modern tropical solstices.','3.5 4.1','seasonclock','commentary-seasonclock')
finding('Calculation','III.3–5 · four time measures are one relative clock','Subtract Sun from Earth turns for civil days and Sun from Moon turns for synodic months. Civil, sidereal, solar days and lunar tithis give exactly the same relative revolution fraction when converted by their source ratios. The 360-day solar division is not 360 civil days.','1.3 1.4 3.1 3.2 3.3 3.5 3.6','seasonclock','commentary-seasonclock')
finding('Calculation','Six lunations return near the opposite nodal axis','All six yearly reference lunar pairs in 2021–26 are in opposite native ayanas and six lunations apart. The unchanged mean lattice gives 177.18349 days, 174.63256° solar advance, +4.02011° node-axis advance and 154.89669° lunar anomaly advance. This is orbital recurrence, not a weather effect.','1.3 1.4 3.3 3.5 4.2 4.34','seasonclock','commentary-seasonclock')
finding('Calculation','Twelve lunations bring the four original misses closer to pāta','The mean clock gives −10.73489° solar return and +8.04021° nodal-axis advance. Actual paired 2021→22 and 2025→26 phase axes advance +7.55° to +8.65°, changing every positive outer margin into a contact. All four later classifications remain incorrect.','1.4 3.3 3.5 4.34 4.39 4.41 4.42','seasonclock','commentary-seasonclock')
finding('Discrepancy','All 148 phases lead their reference across every native season','Both original 98 and independently added 50 phases in 2023–24 lead the NASA reference. Uttarāyaṇa 74/74 early (mean −217.05 min), Dakṣiṇāyana 74/74 early (−221.01 min). All six seasons show the same sign; the bias does not reverse with ayana.','3.2 3.3 3.5 3.21 3.25','seasonclock','commentary-seasonclock')
finding('Discrepancy','2023–24 held-out lunar cases preserve the pattern but not classification','NASA May 2023 penumbral → native total; Oct 2023 partial → total; March 2024 penumbral → no native umbral contact; Sept 2024 partial → no native contact. Two other predicted partial eclipses are false positives. Penumbral itself is outside the native umbral model.','4.34 4.37 4.39 4.40 4.41 4.42','seasonclock','commentary-seasonclock')
finding('Calculation','Historical relative mean-state residual changes sign','29 historical DE441 windows of 16 samples each give mean elongation proxy residual −9.0004° near Kali zero, −0.0799° in 499 CE, +1.8687° in 2026. Every one of the 49 recent same-clock mean proxies is positive (+1.55° to +2.20°). The 10.8692° window change diagnoses accumulated relative phase error; the osculating mean is a proxy, not a new constant.','1.4 1.5 3.3 3.5 3.10 3.11 3.21','seasonclock','commentary-seasonclock')
finding('Discrepancy','Common Caitra origin does not imply observed true conjunction','At unchanged Kali day zero both mean longitudes are 0°, while true Sun is 2.101125° and true Moon 5.019392°. III.11 establishes counting convention. No single time shift can remove the original −382.81 to −79.01 min range; its worst residual would still be at least 151.90 min. No translation applied.','1.4 1.5 3.10 3.11 3.21','seasonclock','commentary-seasonclock')
finding('Source','IV.36 and IV.45 do not add a geocentric season-dependent phase correction','Someśvara expressly restricts the ayana-dependent IV.36 horizon correction to rise/set, not noon/midnight. IV.45 concerns direction at contact. Neither alters the relative revolution clock; no observer location or time correction introduced.','4.36 4.45','seasonclock','commentary-seasonclock')
findings.push(
 ['anomalies','Structural shadow-radius excess · gamma control','Diagnostic','All 228 gamma signs agree; mean shadow radius terms dominate the center terms in all six ṛtus. Native midpoint 1.074530 and reference-derived 1.012605 Earth radii. No correction installed. <a href="#commentary-pipeline">Axis budget →</a>',['1.6','1.7','4.3','4.39','4.40']],
 ['anomalies','Moving pāta · century seasonal controls','Diagnostic','All six seasons contain discrepancies over 1,237 lunar oppositions; 67/67 within the existing descriptive contact-proximity band. The 222-phase seasonal concentration does not generalize. <a href="#commentary-seasonclock">Century controls →</a>',['1.4','3.2','3.3','3.5','4.3','4.39']],
 ['anomalies','Vasanta–Śarad concentration across three recurrence windows','Diagnostic','All 10 classification mismatches among 222 lunar phases occur in these opposite native seasonal bands. All 146 other phases match. Opposite-ayana recurrence correlation is not a seasonal correction rule. <a href="#commentary-pipeline">Full seasonal controls →</a>',['3.2','3.3','3.5','4.3','4.38','4.39']],
 ['temporal','Two ayanas and the six-lunation eclipse recurrence','Source-derived','Bhāskara III.5 supplies Makara/Karkaṭa and the six two-sign seasons. All six yearly NASA lunar pairs occur in opposite native ayanas; six native mean lunations almost return to the opposite pāta axis. <a href="#commentary-seasonclock">Season and eclipse ledger →</a>',['3.2','3.3','3.5','4.2','4.34']],
 ['modular','Twelve-lunation nodal advance through the eclipse season','Derived','Twelve native mean lunations shift the solar return −10.73489° and advance the node axis +8.04021°. Four actual 2021→22 / 2025→26 lunar cases gain umbral contact without fixing the eclipse type. <a href="#commentary-seasonclock">Compare year transfers →</a>',['1.4','3.3','3.5','4.34','4.41']],
 ['anomalies','Season-independent phase lead and historical drift','Diagnostic','148/148 conjunctions and oppositions are early across all six seasons. The DE441 osculating relative mean proxy changes from −9.0004° near Kali zero to +1.8687° in 2026; no fit or constants change. <a href="#commentary-seasonclock">Timing controls →</a>',['1.4','1.5','3.3','3.5','3.10','3.11']])
function seasonClockPanel(){
 const d=seasonClock
 const events=[...d.lunar_events,...d.holdout_events].sort((a,b)=>a.k-b.k)
 const pairs=[...d.pairs,...d.holdout_pairs].sort((a,b)=>a.year-b.year)
 return '<p>Bhāskara I’s solar season rules and exact relative revolution count. The two-sign divisions describe the native zodiac, not modern tropical solstices or local weather. No constants, origin, observations or observer locations changed.</p>'+
 '<div class="stats">'+[[d.combined_summary.early+'/148','Native phases early'],['6/6','Opposite-ayana eclipse pairs'],['29','Historical windows'],['+1.87°','2026 mean elongation proxy Δ']].map(([v,t])=>'<div class="box"><strong>'+v+'</strong>'+t+'</div>').join('')+'</div>'+
 box('Native ayana and season boundaries',table(['Solar longitude','Ṛtu','Ayana'],[['270–330°','Śiśira','Uttarāyaṇa'],['330–30°','Vasanta','Uttarāyaṇa'],['30–90°','Grīṣma','Uttarāyaṇa'],['90–150°','Varṣā','Dakṣiṇāyana'],['150–210°','Śarad','Dakṣiṇāyana'],['210–270°','Hemanta','Dakṣiṇāyana']])+'<p>In III.5, Bhāskara distinguishes sphuṭa solar motion for seasonal phenomena and madhyama motion for calendar counts.</p><label>Native boundary year <select id="seasonClockYear">'+[2021,2022,2023,2024,2025,2026].map(y=>'<option'+(y===2026?' selected':'')+'>'+y+'</option>').join('')+'</select></label><div id="seasonClockBoundaries"></div>')+
 box('All reported lunar eclipses · 2021–2026',table(['Date','Sun (°)','Ṛtu / Ayana','NASA','Native umbral','Node axis (°)','Gap (′)','Phase Δ (min)'],events.map((r,i)=>['<button class="link seasonClockCase" data-i="'+i+'">'+r.reference_phase.slice(0,10)+'</button>',fx(r.sun_lon,2),r.rtu+' / '+r.ayana,pataKind(r.expected),pataKind(r.native_kind),signed(r.node_axis_deg,2),signed(r.outer_gap_arcmin,2),signed(r.time_error_min,2)]))+'<p>2023–24 is the separate 50-phase extension. Penumbral-only eclipses are not modeled by the native umbral procedure.</p>')+
 '<div class="box" id="seasonClockTrace"></div>'+
 box('Six-lunation opposite-ayana pairs',table(['Year','First node axis (°)','Second node axis (°)','First gap (′)','Second gap (′)','Lunations'],pairs.map(r=>[r.year,signed(r.first_axis,2),signed(r.second_axis,2),signed(r.first_gap,2),signed(r.second_gap,2),r.lunations]))+'<p>Mean six-lunation interval: 177.18349 days; mean solar advance 174.63256°, node axis +4.02011°, lunar anomaly +154.89669°.</p>')+
 box('Twelve-lunation transfers',table(['First → next year','Solar shift (°)','Node advance (°)','Outer gap first → next (′)'],d.year_transfers.map(r=>[r.first+' → '+r.second,signed(r.solar_advance_deg,2),signed(r.node_axis_advance_deg,2),signed(r.first_gap_arcmin,2)+' → '+signed(r.second_gap_arcmin,2)])))+
 box('Season controls · all 148 phases',table(['Group','Early / total','Mean Δ (min)','Range Δ (min)'],[...Object.entries(d.combined_groups.ayana),...Object.entries(d.combined_groups.rtu)].map(([k,v])=>[k,v.early+'/'+v.count,signed(v.mean_min,2),signed(v.min_min,2)+' to '+signed(v.max_min,2)])))+
 box('Historical relative phase state · DE441 diagnostic',table(['Year','Mean elongation Δ (°)','True elongation Δ (°)','Lunar manda Δ (°)','Solar manda Δ (°)'],d.historical_windows.map(w=>[w.year<0?(1-w.year)+' BCE':w.year,signed(w.mean_elongation_deg,4),signed(w.true_elongation_deg,4),signed(w.lunar_manda_residual_deg,4),signed(w.solar_manda_residual_deg,4)]))+'<p>Each window uses 16 samples, 24 days apart. Mean longitude is an osculating proxy, not a fitted correction; the 499 CE near-zero average does not authorize re-epoching.</p>')+
 '<div class="box"><h3>Phase-by-phase diagnostics</h3><div class="tools"><label>Period <select id="seasonClockPeriod"><option value="transfer">2021–2022</option><option value="season_holdout">2023–2024</option><option value="recent">2025–2026</option></select></label><label>Ayana <select id="seasonClockAyana"><option value="all">Both</option><option>Uttarāyaṇa</option><option>Dakṣiṇāyana</option></select></label></div><div id="seasonClockRows"></div></div>'+
 lunarSeasonalPanel()+lunarMigrationPanel()+lunarAxisPanel()+kaksaKarnaPanel()+lunarInversePanel()+recentRecordedPanel()+observedPhasePanel()+lunarObserverPanel()+lunarFramePanel()+lunarGatiPanel()+lunarDisplacementPanel()+lunarFocusPanel()+
 '<p>Original source: '+refsFor(['3.2','3.3','3.5','3.10','3.11','4.1','4.34','4.36','4.45'])+'. <a href="https://eclipse.gsfc.nasa.gov/phase/phases2001.html">NASA phase reference</a> · <a href="https://eclipse.gsfc.nasa.gov/LEcat5/LE2001-2100.html">Lunar catalogue</a>.</p>'
}
function initSeasonClock(){
 const d=seasonClock,events=[...d.lunar_events,...d.holdout_events].sort((a,b)=>a.k-b.k)
 function select(i){
  const r=events[i]
  $('seasonClockTrace').innerHTML='<h3>'+r.reference_id+' · '+r.reference_phase.slice(0,10)+'</h3><p>'+r.rtu+' · '+r.ayana+' · NASA '+pataKind(r.expected)+' / native umbral '+pataKind(r.native_kind)+'</p>'+
  table(['Quantity','Value'],[['Native Sun',fx(r.sun_lon,8)+'°'],['Native Moon',fx(r.moon,8)+'°'],['Pāta',fx(r.pata,8)+'°'],['Mandocca',fx(r.mandocca,8)+'°'],['Declination',signed(r.declination_deg,5)+'°'],['Signed node axis',signed(r.node_axis_deg,5)+'°'],['Mean elongation at reference Δ',signed(r.same_clock_mean_gap_deg,5)+'°'],['Lunar manda at reference',signed(r.same_clock_moon_manda_deg,5)+'°'],['Solar manda at reference',signed(r.same_clock_sun_manda_deg,5)+'°'],['True elongation at reference Δ',signed(r.same_clock_true_gap_deg,5)+'°'],['Phase error',signed(r.time_error_min,2)+' min']])
  log('commentary.seasonClockCase',{case:r,observerLocations:false})
 }
 all('.seasonClockCase').forEach(b=>b.onclick=()=>select(+b.dataset.i))
 function draw(){
  const period=$('seasonClockPeriod').value,ayana=$('seasonClockAyana').value,rows=d.periods[period].filter(r=>ayana==='all'||r.ayana===ayana)
  $('seasonClockRows').innerHTML='<p>'+rows.length+' phases</p>'+table(['Reference phase','Body','Sun (°)','Ṛtu','Ayana','Node axis (°)','Phase Δ (min)'],rows.map(r=>[r.reference_phase.slice(0,10),r.body,fx(r.sun_lon,2),r.rtu,r.ayana,signed(r.node_axis_deg,2),signed(r.time_error_min,2)]))
  log('commentary.seasonClockPeriod',{period,ayana,count:rows.length})
 }
 function boundary(){
  const year=+$('seasonClockYear').value,rows=d.boundaries.filter(r=>r.year===year)
  $('seasonClockBoundaries').innerHTML=table(['Native ingress (UT)','Ṛtu','Sun (°)','Declination (°)'],rows.map(r=>[r.ut.replace('T',' '),r.rtu,fx(r.sun_lon,0),signed(r.declination_deg,3)]))
  log('commentary.seasonClockBoundaries',{year,rows})
 }
 $('seasonClockPeriod').onchange=$('seasonClockAyana').onchange=draw;$('seasonClockYear').onchange=boundary;draw();boundary();select(0)
 log('commentary.seasonClockAudit',{summary:d.combined_summary,frozen:d.frozen_sha256,prediction:d.predictions_sha256})
}


finding('Source','Sūryadeva III.10 · Kali 3600 is a dated checkpoint, not a zero reset','Sūryadeva (K. V. Sarma ed., p.94) states ग्रहोच्चपातमध्यमाः शुद्धाः and describes later traditional kṣepaśodhana for planetary states and both ayanas. Exact rebase at 1,314,931.25 Kali days retains Sun 0°, Moon 280.8°, mandocca 35.7°, pāta 352.2°. No Lalla annual correction is installed or rate changed.','3.10 3.11 1.3 1.4 1.5','suryadeva','commentary-suryadeva')
finding('Source','Sūryadeva IV.48 · longitudinal observations and solar shadows','Gnomon sunrise, sunset and midday-shadow measurements over two or three years verify the calculated Sun; Moon conjunctions and planet conjunctions follow. The replay synthesizes this bench from J2000 DE441 proxies, not direct site observations. Native obliquity and seasonal boundaries remain fixed.','4.48 1.8 3.2 3.3 3.5','suryadeva','commentary-suryadeva')
finding('Calculation','Someśvara IV.48 · dated phase, apsis and node inference','Successive true/mean longitude differences infer anomalies; signed latitude crossings resolve nodal branches; independent contact-half chord inversion retains all admissible branches. Use fixed prior windows, not target eclipse timing. The ALPO telescope-contact reconstruction is conditional on an unmeasured midpoint and latitude sign.','4.48 4.3 4.39 4.40 4.41 4.42','suryadeva','commentary-suryadeva')
finding('Discrepancy','Full 74-phase observation-initialized replay does not replace the historical baseline','Sūryadeva long-solar rolling profile 68/74 extended, 71/74 literal umbral; historical combined 70/74 extended. None of the four original discrepancies is repaired by the primary profile and two former controls regress. Same-kernel frozen first-state scores 56/74 extended and 61/74 literal; initialization gains 12 and 10 respectively. All 74 NASA phases, six seasons and both ayanas are included. Keep frozen production profiles.','3.10 4.48 4.3 4.39 4.40 4.42','suryadeva','commentary-suryadeva')
function suryadevaPanel(){
 const d=audit.suryadeva_epoch,s=d.summary,b='https://github.com/JayaKumarPommala/Aryabhatiya/blob/feature/aryabhatiya-sanskrit-engine/'
 return '<p><b>Separate research predictor; no changes to ABH_ROOT or historical combined.</b> The position inputs are dated DE441 ephemeris proxies, not measured instrument readings. NASA phase and eclipse labels are loaded only after forecasts are sealed.</p>'+
 '<h3>Textual checkpoint · III.10</h3><p>'+passageLink('3.10')+' · '+passageLink('4.48')+' · '+a(d.source.edition,'Sūryadeva printed Sanskrit edition')+' · '+a(d.source.gretil,'Someśvara Sanskrit edition')+'</p>'+
 table(['Kali elapsed days','Sun mean °','Moon mean °','Mandocca °','Pāta °'],[[d.epoch.day,...Object.values(d.epoch.tracks)]])+
 '<h3>All 74 lunar phases · classification and timing</h3>'+table(['Profile','Extended','Literal umbral','Phase MAE min','Max abs min'],[['Historical combined',s.native_matches+'/74','73/74','—','—'],...Object.entries(s.profiles).map(([n,v])=>[n,v.matches+'/74',v.literal_matches+'/74',fx(v.phase_mae_min,2),fx(v.phase_max_abs_min,2)])])+
 '<p>'+s.long_anchor_count+' dated rolling anchors; '+s.two_year_windows+' complete 730-day solar windows (earlier anchors use available shorter history). Lead '+fx(s.min_lead_days,2)+'–'+fx(s.max_lead_days,2)+' days. All 180 seasonal recurrence pairs. Literal umbral taxonomy excludes standalone penumbra; extended classification is the existing finite-cone extension.</p>'+
 '<h3>Seasons and ayanas</h3>'+table(['Native season / ayana','Historical','Long solar'],Object.entries(d.groups).map(([g,v])=>[g,v.native_matches+'/'+v.native_count,v.long_matches+'/'+v.count]))+
 '<p>Season membership can change with the common rotation of the position proxy frame. Native Makara/Karkaṭa ingress is not assumed to be a modern tropical solstice; no seasonal rule is fitted.</p>'+
 '<h3>Measured contact inverse · ALPO 2025-03-14</h3><p>Historical U1/U4 telescope readings, no measured middle or latitude sign; all feasible branches retained and propagated to the following full moon only.</p>'+
 table(['Chord arcmin','Radicand arcmin²','Branches'],[[fx(d.actual_contact.chord_arcmin,4),fx(d.actual_contact.radicand,4),d.actual_contact.branches.length]])+
 (d.actual_contact_comparison.length?table(['Argument °','Next date','Predicted','Reference'],d.actual_contact_comparison.map(r=>[fx(r.argument_deg,3),r.date,r.class_predicted,r.expected])):'<p><b>No admissible node branch.</b> The measured duration exceeds the maximum chord under the frozen native contact width and prior computed relative speed. Negative radicand is retained, not clipped.</p>')+
 '<h3>Phase and anchor traces</h3><div class="tools"><label>Filter <select id="suryadevaFilter"><option value="all">All 74</option><option value="wrong">Long solar discrepancies</option><option value="original">Original four discrepancies</option></select></label></div><div id="suryadevaRows"></div><div id="suryadevaTrace" aria-live="polite"></div>'+
 '<p>'+a(b+'docs/SURYADEVA_EPOCH.md','Source and decision ledger')+' · '+a(b+'suryadeva_epoch_audit.py','Reproduce')+' · '+a(b+'validation/suryadeva_epoch.json','Reviewed JSON')+'</p>'
}
function initSuryadeva(){
 const d=audit.suryadeva_epoch,lookup=new Map(d.rows.map(r=>[r.k,r])),anchors=new Map(d.long_anchors.map(a=>[a.anchor_jd,a]))
 let rows=[]
 function choose(i){
  const r=rows[i],q=lookup.get(r.k),p=q.profiles.suryadeva_long,a=anchors.get(q.anchor_jd),sv=a.solar_verification
  $('suryadevaTrace').innerHTML='<h3>'+r.date+' · '+(r.reference_id||'no catalogue eclipse')+'</h3>'+
   table(['Quantity','Calculated'],[['Anchor UT',a.anchor_ut],['Lead days',fx(p.lead_days,4)],['Solar window days',a.solar_window_days],['Mean / true solar °',fx(p.phase.mean_sun_lon,5)+' / '+fx(p.phase.sun_lon,5)],['Ṛtu / ayana',r.rtu+' / '+r.ayana],['Declination °',fx(p.phase.declination_deg,5)],['Pāta / mandocca °',fx(p.phase.pata,5)+' / '+fx(p.phase.mandocca,5)],['Vikṣepa °',fx(p.phase.beta,5)],['Shadow diameter yojanas',fx(p.phase.shadow_diameter,4)],['Phase residual min',signed(r.profiles.suryadeva_long.phase_error_min,3)],['Synthetic shadow same-frame MAE ′',fx(sv.native_frame_declination_mae_arcmin,4)],['Synthetic shadow J2000 MAE ′',fx(sv.j2000_declination_mae_arcmin,4)]])+
   table(['Edge','Minimum margin yojana','Duration min'],Object.entries(p.edges).map(([e,v])=>[e,signed(v.gap,5),v.duration===undefined?'—':fx(v.duration,3)]))
  log('commentary.suryadevaCase',{k:r.k,date:r.date,anchor:a.anchor_jd,phase:p.phase,edges:p.edges,reference:r.expected})
 }
 function draw(){
  const f=$('suryadevaFilter').value
  rows=d.comparisons.filter(r=>f==='all'||f==='wrong'&&r.profiles.suryadeva_long.kind!==r.expected||f==='original'&&r.native!==r.expected)
  $('suryadevaRows').innerHTML=table(['Date','NASA','Historical','Long solar','Phase residual min'],rows.map((r,i)=>['<button class="link suryadevaCase" data-i="'+i+'">'+r.date+'</button>',r.expected,r.native,r.profiles.suryadeva_long.kind,signed(r.profiles.suryadeva_long.phase_error_min,2)]))
  all('.suryadevaCase').forEach(b=>b.onclick=()=>choose(+b.dataset.i));if(rows.length)choose(0)
 }
 $('suryadevaFilter').onchange=draw;draw()
 log('commentary.suryadevaEpoch',{summary:d.summary,prediction:d.prediction_sha256,frozen:d.frozen_sha256})
}


finding('Calculation','Kali zero to 1900 · separate historical drift experiment','52 fixed windows and 832 geometric DE441 samples from 3102 BCE through 1900. Source rates, epoch, jyā and shadow constants frozen. 2000–2026 is a separate 27-window/433-position reference, never used to choose historical coefficients. Absolute longitude origin differs; relative mean elongation, pāta and mandocca remove common longitude rotation.','1.3 1.4 1.5 3.10 4.3','kaliforecast','commentary-kaliforecast')
finding('Discrepancy','A single Kali reconstructed initialization does not remove secular drift','At reconstructed Kali zero mean elongation is aligned by a one-time seed; native rates unchanged. 668 modern new/full moons: mean timing error grows to 1209.74 minutes with this seed versus 218.44 native. DE441 ancient and recent positions are computed proxies, not direct ancient measurements.','1.3 1.4 1.5 3.10 4.48','kaliforecast','commentary-kaliforecast')
finding('Pattern','Historical-only drift forecast · nodal and apsidal rate dominance','Expanding historical hindcasts choose quadratic mean residual trends. At 2026: mean elongation slope +0.0965°/century, pāta−mean Sun +0.5951°, lunar mandocca−mean Sun +0.9971°. Annual mean forecast MAE 0.0547°, 0.0903°, 0.5676° respectively on unseen years. These are empirical residual trends, not amended revolution counts.','1.3 1.4 3.17 3.21 4.3 4.48','kaliforecast','commentary-kaliforecast')
finding('Calculation','668 modern new/full moons · historical state-overlay experiment','Mean-only residual forecast MAE 72.57 min, follow-on state overlay 12.25 min versus frozen 218.44 min. The second structural candidate was added after inspecting first holdout; coefficients from through-1900 only, not an untouched second evaluation. No empirical overlay installed. All six ṛtus and both ayanas; 1920 transfers. Eclipse types/contacts not validated by phase clocks.','3.2 3.3 3.5 3.17 3.21 4.3 4.39 4.40 4.48','kaliforecast','commentary-kaliforecast')
finding('Calculation','Swiss Ephemeris Kali initialization · all classical planets','Swiss 2.10.04, strict SWIEPH flag on 209175 calls, twenty pinned files. One Kali osculating mean state, common solar apsis frame rotation, original source rates and fixed planetary apsides/nodes. 832 historical samples through 1900 and 9862 daily noon positions in 2000–2026. Swiss is DE441-derived, not measured ancient sky.','1.3 1.4 1.5 1.9 3.10 3.17 3.21 4.3','swissfull','commentary-swissfull')
finding('Discrepancy','Swiss Kali seed alone fails modern eclipse occurrence','Seed-only phase timing MAE 1210.39 min, 100 supported eclipse misses / 112 false detections. Lower absolute mean angular residuals for some planets do not imply correct phase or node intersection. Original source baseline unchanged; no per-date reinitialization.','1.3 1.4 3.10 4.3 4.48','swissfull','commentary-swissfull')
finding('Calculation','Pre-1901 empirical state forecast · daily planetary and phase validation','Original stage formulas, statistical relative-track state forecast from selected historical hindcasts only. 12.01 min Swiss / 12.25 min NASA phase MAE, lunar latitude MAE 0.425°, Sun 0.149° and Saturn 2.051° absolute longitude MAE. All planets and both ayanas tracked; station timings daily-interpolated, not exact roots. Model structure inherited prior inspected DE441 holdout, no claim of wholly independent blind model discovery.','1.3 1.4 1.9 3.2 3.3 3.5 3.17 3.21 4.3','swissfull','commentary-swissfull')
finding('Discrepancy','100 supported eclipses recovered · contacts and type still differ','Historical overlay detected 100/100 corresponding lunations, eight false positives (seven penumbral classified as umbral), twelve type mismatches. Global solar partial-contact duration MAE 20.97 min; lunar umbral duration MAE 14.99 min. Twenty-one penumbral-only lunar eclipses outside native umbral scope. Existing spatial cone is research extension, not an attested global eclipse-type formula.','4.37 4.38 4.39 4.40 4.41 4.42 4.48','swissfull','commentary-swissfull')
finding('Pattern','2027 prospective predictions sealed before modern reference evaluation','365 daily states and 25 phases, all three profiles. Overlay forecasts Feb 6 annular solar, Feb 20 partial lunar and Aug 2 total solar candidates; these are unvalidated forecasts with documented 2000–26 type errors, not NASA results. No new reference for 2027 used in the forecast. Diagnostic log and SHA seal retained.','3.2 3.3 3.5 3.10 4.3 4.39 4.40 4.48','swissfull','commentary-swissfull')
finding('Calculation','Swiss clock and common reference-frame rotation','Kali JD 588465.539675926 UT. Four phase, nodal and manda argument invariance checks give numerical zero; Swiss applies its own Delta T internally (76407.61 s at Kali). BCE datetime logging failed, so the audit now records numerical JD directly. True-position inversion at Kali differs from osculating mean seed by −0.044398° Sun and +1.034169° Moon; no offsets installed.','1.3 1.4 1.5 3.5 3.10 3.17 4.48','swisseclipsetrace','commentary-swisseclipsetrace')
finding('Calculation','Solar global cone bug · sun-facing surface','The prior cone extension could classify a far-side antumbral intersection as visible. Restrict the spherical surface to the Sun-facing meridian and solve each original cone margin analytically. 2012-11-13 and 2016-03-09 hybrid → total, no new errors on 668 phases. This is an isolated geometric extension, not an additional Sanskrit formula.','4.37 4.38 4.39 4.40 4.41 4.42','swisseclipsetrace','commentary-swisseclipsetrace')
finding('Calculation','Historical mean pāta and mandocca candidate','Projected Swiss mean node/apogee at Kali 217.573337°/115.461142°, osculating proxies 216.400863°/132.964539°. Same 832 samples through 1900; only two historical residual targets changed. Additional lunar recovery 2003-11-09 partial → total; phase MAE slightly worse (12.0287 vs 12.0140 min). Candidate not adopted, old forecasts sealed.','1.3 1.4 1.8 1.9 3.10 3.17 3.21 4.3 4.48','swisseclipsetrace','commentary-swisseclipsetrace')
finding('Discrepancy','Eight false positives · fixed vikṣepa and nodal geometry','All eight have lower absolute native latitude at the common Swiss syzygy. Native inclination 4.5° from I.8, reference osculating inclination ~5.27–5.30° at affected phases. Mean-node substitution alone cannot supply missing latitude amplitude; seven penumbral-only events remain predicted umbral. No constants changed.','1.4 1.8 4.3 4.37 4.39 4.48','swisseclipsetrace','commentary-swisseclipsetrace')
finding('Discrepancy','Distance/karṇa, shadow and the borderline 2015 total eclipse','True Swiss directions with native geometry recover 10/20 original cases; actual Swiss distances and modern spherical radii recover 19/20 (diagnostic only). 2015-04-04 has +63.80 km inner margin in simplified physical cone; Swiss apparent atmospheric shadow API gives total, magnitude 1.000425. Swiss shadow enlargement and convention differ; do not import them into the source engine.','1.6 1.7 1.8 4.39 4.40 4.41 4.42 4.48','swisseclipsetrace','commentary-swisseclipsetrace')
finding('Discrepancy','All 668 phases reviewed · 17 remaining in experimental profile','Frozen overlay 648/668, Sun-facing extension 650/668, mean-element candidate 651/668, no additional discrepancies. 100 supported eclipses detected; eight extras and nine type errors remain. All six native ṛtus, both ayanas and 1920 transfers, ingress/egress logs. Original 365 daily states and 25 phase forecasts for 2027 unchanged; reference geometry not a prediction.','3.2 3.3 3.5 3.10 4.3 4.37 4.39 4.40 4.48','swisseclipsetrace','commentary-swisseclipsetrace')
function swissEclipseTracePanel(){
 const d=audit.swiss_eclipse_trace,s=d.summary,e=d.epoch,ps=['legacy','surface','mean'],labels=['Frozen overlay','Sun-facing cone','Mean-element candidate + surface'];
 const p=Object.entries(s.groups.all);
 const rows=d.cases.map(r=>[r.k,r.reference_ut.slice(0,10),r.reference,r.legacy,r.surface,r.mean,r.direction_only,r.reference_geometry,r.rtu+' / '+r.ayana])
 const q=d.cases.map(r=>{let a=r.residual;return [r.k,fx(a.source_latitude,3),fx(a.swiss_latitude,3),fx(a.node_error_deg,3),fx(a.mean_node_error_deg,3),fx(a.lunar_apsis_error_deg,3),fx(a.mean_lunar_apsis_error_deg,3),fx(a.native_distance_earth_radii[1],2),fx(a.reference_distance_earth_radii[1],2)]});
 return '<p><b>20 discrepancies traced; three class improvements, 17 remaining in the candidate.</b> The original constants, baseline, historic overlay and 2027 prediction register are unchanged. These are post-holdout diagnostic experiments; no modern values imported into the prediction.</p>'+
 '<h3>Full holdout · 2000–2026</h3>'+table(['Profile','Correct / 668','Misses','False positives','Type mismatch','Phase MAE min'],ps.map((p,i)=>[labels[i],s.groups.all[p+'_match']+'/668',s.groups.all[p+'_miss']||0,s.groups.all[p+'_false_positive']||0,s.groups.all[p+'_type_mismatch']||0,fx(s.phase_metrics[p].mae,4)]))+
 '<h3>Epoch and frame</h3>'+table(['Quantity','Value'],[['Epoch JD UT',e.jd_ut],['Common rotation °',fx(e.rotation,6)],['Native mean Sun inversion offset °',fx(e.true_phase_inversion.Sun.difference,6)],['Native mean Moon inversion offset °',fx(e.true_phase_inversion.Moon.difference,6)],['Kali Swiss ΔT s',fx(e.delta_t_seconds.Kali,2)],['Osculating / mean node °',fx(e.osculating_epoch.MoonNode,6)+' / '+fx(e.mean_epoch.MoonNode,6)],['Osculating / mean apsis °',fx(e.osculating_epoch.MoonApsis,6)+' / '+fx(e.mean_epoch.MoonApsis,6)]])+
 '<h3>Case register · all 20 original discrepancies</h3><p>Swiss penumbral-only is outside the native umbral scope; none is the supported comparison class. Direction-only and physical geometry columns use reference inputs solely to diagnose errors, not to predict.</p>'+table(['Phase ID','Swiss date','Swiss','Frozen','Sun-facing','Mean candidate','Swiss directions only','Swiss physical cone','Native season'],rows)+
 '<h3>Common-clock angular and distance residuals</h3>'+table(['ID','Source β °','Swiss β °','Osc. node Δ°','Mean node Δ°','Osc. apsis Δ°','Mean apsis Δ°','Source Moon / Earth radius','Swiss Moon / Earth radius'],q)+
 '<h3>Paired contact metrics · minutes MAE</h3>'+table(['Profile / phase','Paired events','Ingress','Egress','Duration'],Object.entries(s.paired_contact_metrics).map(([k,v])=>[k,v.ingress.n,fx(v.ingress.mae,2),fx(v.egress.mae,2),fx(v.duration.mae,2)]))+
 '<h3>Fixed seasonal and ayana comparison</h3>'+table(['Group','Phases','Frozen matches','Surface matches','Mean candidate matches'],Object.entries(s.groups).map(([k,v])=>[k,Object.entries(v).filter(([n])=>n.startsWith('legacy_')).reduce((a,[n,x])=>a+x,0),v.legacy_match,v.surface_match,v.mean_match]))+
 '<p>Swiss direction counterfactual recovers '+s.resolved_original.direction_only+'/20; physical cone '+s.resolved_original.reference_geometry+'/20. The remaining 2015-04-04 reference uses an atmospheric enlargement and apparent positions; Swiss reference API magnitude 1.000425. No reference corrections enter the candidate forecast. Original forecast seal: <code>'+s.old_seal+'</code>.</p><p>'+a(repo+'docs/SWISS_ECLIPSE_TRACE.md','Detailed findings and reproduction')+' · '+a(repo+'swiss_eclipse_trace.py','Diagnostic implementation')+' · '+a(repo+'validation/swiss_eclipse_trace.json','All phase results and case margins')+' · <a href="#commentary-swissfull">Frozen 2027 predictions</a></p>'
}
const kaAudit=audit.swiss_karna_apex,kaS=kaAudit.summary
finding('Calculation','III.21 settled manda-karṇa · literal inverse','Repeat the existing manda triangle, then invert R times bhujā / settled karṇa; determine quadrant by corrected koṭi. Literal bhujā and complementary numerical inversion use the same source jyā knots, distance and physical radii. Re-root all 668 phases and calculate vikṣepa and moving contacts independently.','1.6 1.7 3.18 3.19 3.21 4.3 4.41 4.42','karnaapex','commentary-karnaapex')
finding('Discrepancy','Independent angular diameter and parallax constraint','I.7 and IV.33–34 distinguish angular size and horizon sightline. Geometric identity sin ρ / sin π = body radius / Earth radius. The source lunar ratio 0.3 exceeds the reference ratio by 10.085%; Sun ratio 4.2 is about 3.849% of the reference. A single distance cannot reproduce both measures, regardless of mandocca. No radius is adjusted.','1.6 1.7 4.33 4.34 4.39 4.40','karnaapex','commentary-karnaapex')
finding('Calculation','Full native anomaly-circle karṇa bounds','Compute bounds on the norm of the two linear jyā legs and use the triangle inequality with the largest transmitted manda amplitude. Compare independent reference-required distances for all 17 discrepancies; no fitted anomaly or distance is imported.','1.6 1.7 3.18 3.19 3.21','karnaapex','commentary-karnaapex')
finding('Calculation','Solar umbral apex and moving axial constraint','For alignment, native lunar distance must satisfy M ≤ (R_M S + (R_S−R_M) R_E)/R_S for umbra to reach near surface. Sample both directions across one day to separate instantaneous feasibility from moving-cone results. Sampled axial limits are not continuous infeasibility proofs.','1.6 1.7 4.39 4.40 4.41 4.42','karnaapex','commentary-karnaapex')
finding('Discrepancy','Full 668-phase replay and Ujjain local residuals','Previous mean global 651/668, Ujjain 658/668. Literal triangle global '+kaS.groups.all.literal_bhuja_global_match+'/668; complementary global '+kaS.groups.all.complementary_global_match+'/668. Recovery and new errors counted separately.','3.21 4.3 4.14 4.33 4.34 4.39 4.41 4.42','karnaapex','commentary-karnaapex')
finding('Calculation','Frozen seasonal recurrence and 2027 forecast','All phase, minima and contact traces preserve native seasonal context. All 6/12/24-lunation recurrence pairs retained. Earlier reviewed artifacts and 365 daily / 25 phase 2027 values hash verified; modern quantities are diagnostics only.','3.2 3.5 4.3 4.14 4.39 4.42 4.48','karnaapex','commentary-karnaapex')
function karnaApexPanel(){
 const d=kaAudit,s=kaS,g=s.groups.all,ps=['literal_bhuja','complementary'],fmt=(x,n=2)=>fx(x,n)
 return '<p><b>Source-fixed experiment · 2000–2026, 668 phases at the same Ujjain centre.</b> No change to native engine, historical baseline or 2027 forecast.</p>'+
 '<h3>Classification and regressions</h3>'+table(['Reading','Global match','Global repair','Global regression','Ujjain match','Local repair','Local regression'],[['Previous mean','651/668','—','—','658/668','—','—'],...ps.map(p=>[p,g[p+'_global_match']+'/668',g[p+'_global_recovered'],g[p+'_global_regression'],g[p+'_local_match']+'/668',g[p+'_local_recovered'],g[p+'_local_regression']])])+
 '<h3>Independent ratio obstruction</h3><p>sin ρ / sin π = body radius / Earth radius. No distance, epoch or yojana adjustment reconciles both measurements with frozen radius ratios.</p>'+table(['Body','Arya radius / Earth','Swiss reference ratio','Required angular distance / parallax distance','Native conservative karṇa bounds (yoj.)'],['Sun','Moon'].map(n=>[n,fmt(s.source_radius_ratios[n],5),fmt(s.reference_radius_ratios[n],5),fmt(s.source_radius_ratios[n]/s.reference_radius_ratios[n],6),s.source_distance_bounds[n].map(x=>fmt(x)).join(' – ')]))+
 '<h3>All 17 remaining cases · inverse distances in yojanas</h3>'+table(['Swiss date','Reference / mean','Literal / complementary','Moon native','Moon from disc','Moon from parallax','Sun native','Sun from disc','Sun from parallax'],d.cases.map(r=>{let M=r.distance_constraints.Moon,S=r.distance_constraints.Sun;return [r.reference_ut.slice(0,10),r.expected_global+' / '+r.mean_global,r.global_types.literal_bhuja+' / '+r.global_types.complementary,fmt(M.native),fmt(M.required_angular),fmt(M.required_parallax),fmt(S.native),fmt(S.required_angular),fmt(S.required_parallax)]}))+
 '<h3>Solar apex feasibility · sampled, not continuous proof</h3>'+table(['Date','Expected','Axial excess at reference (yoj.)','Smallest sampled excess (yoj.)','Maximum sampled disc ratio upper bound'],d.cases.filter(r=>r.apex).map(r=>[r.reference_ut.slice(0,10),r.expected_global,signed(r.apex.axis_moon_excess,2),signed(r.apex.minimum_axis_excess,2),fmt(r.apex.maximum_disc_ratio_bound,6)]))+
 '<h3>Ujjain paired visible contacts</h3>'+table(['Profile / phase / contact','Paired','MAE (min)','Bias (min)'],Object.entries(s.paired_visible_contacts).map(([k,v])=>[k,v.n,fmt(v.mae),signed(v.bias,2)]))+
 '<h3>Seasons and ayana · all phases</h3>'+table(['Group','Literal global match','Complementary global match','Literal Ujjain match','Complementary Ujjain match'],Object.entries(s.groups).map(([k,v])=>[k,...ps.map(p=>v[p+'_global_match']||0),...ps.map(p=>v[p+'_local_match']||0)]))+
 '<p>Settled triangle residual ≤ '+s.max_triangle_closure.toExponential(3)+' jyā units. 2027 forecast SHA-256 <code>'+s.forecast_sha256+'</code>.</p><p>'+a(repo+'docs/SWISS_KARNA_APEX.md','Source evidence and derivations')+' · '+a(repo+'swiss_karna_apex_audit.py','Reproduce')+' · '+a(repo+'validation/swiss_karna_apex.json','Reviewed phase results')+' · <a href="#commentary-swissfull">Frozen 2027 forecast</a></p>'
}
const ujAudit=audit.swiss_ujjain_audit,ujS=ujAudit.summary
finding('Calculation','Ujjayinī · fixed observer and native mean solar clock','Representative Ujjain city centre 23.18239° N, 75.77643° E, zero-height spherical geometric horizon. Same profile mean Sun drives native zenith; actual local longitude relative to the frozen Laṅkā meridian. UT, local mean time and IST distinguished. Local solar and lunar sightlines are separate; a location is not a new epoch.','3.2 3.5 4.14 4.28 4.32 4.33 4.34','ujjain','commentary-ujjain')
finding('Calculation','I.8 / IV.3 · vikṣepa and karṇa literal controls','Bhāskara specifies true Moon minus pāta and fixed maximum latitude 4.5°. Someśvara distinguishes the sightline corrections and asks for separate moving contacts. Test direct jyā, exact tangent-cone geometry and the IV.41–42 literal moving lunar chord without changing inclination, revolution counts, karṇa or physical diameters.','1.6 1.7 1.8 4.3 4.33 4.34 4.39 4.40 4.41 4.42 4.48','ujjain','commentary-ujjain')
finding('Discrepancy','All 668 global phases · quantified residuals','Previous mean profile 651/668. Direct latitude recovers '+ujS.global_recovered.direct+'/17, tangent '+ujS.global_recovered.tangent+'/17, direct plus tangent '+ujS.global_recovered.direct_tangent+'/17, literal lunar chord '+ujS.global_recovered.literal_lunar_chord+'/17; new errors recorded separately. These are separate research variants, not changes to the native baseline.','1.6 1.7 1.8 4.3 4.37 4.39 4.40 4.41 4.42','ujjain','commentary-ujjain')
finding('Calculation','Ujjain · local eclipse occurrence and visible phase','All 668 phases checked at the same site against Swiss. Solar local class is based on topocentric disc overlap while the Sun is above the horizon; lunar physical shadow contacts remain observer-independent, clipped for Moon visibility. '+ujS.local_groups.all.reference_events+' supported eclipse phases visible in the Swiss geometric-centre horizon comparison. Of the 17 global residuals '+ujS.local_visible_cases+' have supported local reference eclipses, and '+ujS.local_visible_extended_cases+' include penumbral-only when counted.','4.14 4.28 4.32 4.33 4.34 4.37 4.39 4.40 4.41 4.42','ujjain','commentary-ujjain')
finding('Discrepancy','Reference-only factorial residual decomposition','Sixteen combinations of relative longitude, latitude, distance in Earth radii and angular radii are independently traced on all 17 cases. All-four reference substitution matches '+ujS.factorial_matches['15']+'/17 in the simplified tangent cone; no substituted quantity enters predictions. Five solar cases also lack any admissible latitude at fixed karṇa and exact alignment. The atmospheric and apparent-shadow convention is separate.','1.6 1.7 1.8 4.3 4.39 4.40 4.41 4.42 4.48','ujjain','commentary-ujjain')
finding('Calculation','Season and ayana negative controls · preserved 2027','Native ṛtu, ayana, solar declination and ingress distances, Sun–Moon–pāta, karṇa and shadow margins logged at predicted phase, contact minima and visible/physical endpoints. 1920 phase recurrence pairs. Frozen original engine, prior global study and 365 daily / 25 phase predictions for 2027 hash verified. No seasonal correction or modern reinitialization installed.','3.2 3.3 3.5 4.3 4.14 4.33 4.34 4.39 4.40 4.48','ujjain','commentary-ujjain')
function ujjainPanel(){
 const d=ujAudit,s=d.summary,gs=s.global_groups.all,ls=s.local_groups.all,es=s.extended_local_groups.all;
 const gp=['mean','direct','tangent','direct_tangent','literal_lunar_chord'],lp=['native','overlay','mean','direct_tangent'];
 const gl=['Previous mean','Direct jyā','Exact tangent','Direct + tangent','Literal lunar chord'],ll=['Strict native','Historical overlay','Mean candidate','Direct + tangent'];
 const metrics=(g,p)=>[g[p+'_match']+'/668',g[p+'_events']||0,g[p+'_miss']||0,g[p+'_false_positive']||0,g[p+'_type_mismatch']||0];
 const names=mask=>[1,2,4,8].filter(b=>mask&b).map(b=>({1:'phase',2:'latitude',4:'parallax distance',8:'angular radii'}[b])).join(' + ')||'Source-only';
 return '<p><b>Ujjain local comparison · 2000–2026.</b> Latitude '+d.site.latitude+'° N, longitude '+d.site.longitude+'° E; zero-height spherical bench. Source apparent-ray geometry and Swiss reference are separate. The original engine and sealed 2027 forecasts remain unchanged.</p>'+
 '<h3>Global residuals · all 668 phases</h3>'+table(['Research profile','Correct','Detected phases','Miss','Extra','Wrong type','Original 17 recovered','New errors'],gp.map((p,i)=>[gl[i],...metrics(gs,p),s.global_recovered[p],s.global_new_errors[p]]))+
 '<h3>Ujjain local · all 668 phases</h3><p>Swiss supported visible events: '+ls.reference_events+'. Lunar penumbral-only scope shown separately in the next table. Local type need not equal global type.</p>'+table(['Profile','Correct','Predicted visible','Miss','Extra','Wrong type'],lp.map((p,i)=>[ll[i],...metrics(ls,p)]))+
 '<h3>Ujjain extended local · includes penumbral geometry</h3><p>Swiss visible events including penumbral-only: '+es.reference_events+'. Penumbral-only is a separate geometric extension, not an original transmitted category.</p>'+table(['Profile','Correct','Predicted visible','Miss','Extra','Wrong type'],lp.map((p,i)=>[ll[i],...metrics(es,p)]))+
 '<h3>Remaining 17 global cases · Ujjain comparison</h3>'+table(['Phase ID','Swiss date','Global Swiss','Previous mean','Direct','Tangent','Direct + tangent','Literal lunar chord','Swiss local','Mean local','Direct + tangent local','Swiss local incl. penumbral'],d.cases.map(r=>[r.k,r.reference_ut.slice(0,10),r.reference_global,r.previous_mean,r.global_types.direct,r.global_types.tangent,r.global_types.direct_tangent,r.global_types.literal_lunar_chord,r.reference_local,r.local_types.mean,r.local_types.direct_tangent,r.reference_local_extended]))+
 '<h3>Reference substitution test · diagnostic only</h3>'+table(['Mask','Reference inputs substituted','Matches / 17'],Object.entries(s.factorial_matches).map(([k,v])=>[k,names(+k),v+'/17']))+
 '<h3>Inverse latitude-only contact constraints at fixed karṇa</h3><p>Five solar cases have no admissible latitude for the required class at frozen distances and exact alignment. This is a feasibility test, not a correction.</p>'+table(['ID','Swiss date','Required type','Native |β| °','Swiss |β| °','Required minimum Δ|β| °','Minimum nodal-axis shift °','Axial solar apex from Earth centre (yojana)'],d.inverse_constraints.cases.map(r=>[r.k,r.date,r.expected,fx(r.source_abs_beta,4),fx(r.reference_abs_beta,4),r.minimum_beta_shift_deg===null?'Impossible':signed(r.minimum_beta_shift_deg,4),r.minimum_node_axis_shift_deg===null?'—':signed(r.minimum_node_axis_shift_deg,4),r.native_solar_apex_from_earth_centre_yojana===null?'—':signed(r.native_solar_apex_from_earth_centre_yojana,2)]))+
 '<h3>Ujjain local paired visible contacts · minutes MAE</h3>'+table(['Profile and contact','Count','MAE min','Bias min','Max abs min'],Object.entries(s.paired_visible_contacts).map(([k,v])=>[k,v.n,fx(v.mae,2),signed(v.bias,2),fx(v.max_abs,2)]))+
 '<h3>Visible event register · mean profile and Swiss</h3>'+table(['Swiss phase date','Swiss global','Swiss local','Mean local','Mean extended local','Swiss extended local','Swiss local peak UT','Mean local peak UT'],d.phase_results.filter(r=>r.reference_local_extended!=='none'||r.local_extended.mean!=='none').map(r=>[r.reference_ut.slice(0,10),r.reference_global,r.reference_local,r.local_types.mean,r.local_extended.mean,r.reference_local_extended,r.reference_site?.peak_ut||'—',r.local?.mean?.peak_ut||'—']))+
 '<h3>Native seasonal comparison · Ujjain</h3>'+table(['Group','Phases','Swiss supported visible','Native match','Overlay match','Mean match','Direct + tangent match'],Object.entries(s.local_groups).map(([k,v])=>[k,['match','miss','false_positive','type_mismatch'].reduce((a,n)=>a+(v['native_'+n]||0),0),v.reference_events,...lp.map(p=>v[p+'_match']||0)]))+
 '<p>All source constants and old artifacts were hash verified, and the 2027 forecast seal stays <code>'+s.old_seal+'</code>. The reference-only factor and shadow convention cannot be used as forecasts. '+a(repo+'docs/SWISS_UJJAIN_AUDIT.md','Source evidence and protocol')+' · '+a(repo+'swiss_ujjain_audit.py','Reproduce')+' · '+a(repo+'validation/swiss_ujjain_audit.json','All 668 phases and contact data')+' · <a href="#commentary-swissfull">Frozen 2027 forecast</a></p>'
}
const swissProfiles={native:'Native',swiss_seed:'Swiss Kali seed',historical_overlay:'Historical overlay'}
function swissFullPanel(){
 const d=audit.swiss_full_scale,s=d.summary,ps=Object.keys(swissProfiles)
 return '<p><b>Separate research profiles · original constants unchanged.</b> Swiss '+d.ephe.version+' / '+s.training_samples+' historical samples through 1900 / '+s.validation_daily+' daily holdout positions / '+s.phase_count+' phases. All 2027 forecasts sealed before modern evaluation. Swiss is DE441-derived; no ancient raw measurement or independently determined Kali epoch.</p>'+
 '<h3>Phase and eclipse metrics · 2000–2026</h3>'+table(['Profile','Swiss phase MAE min','NASA phase MAE min','Supported eclipses detected','Missed','False positives','Type mismatches'],ps.map(p=>{let e=s.eclipses[p].all;return [swissProfiles[p],fx(s.phase_groups.all[p].mae,2),fx(s.nasa_phase_metrics[p].mae,2),e.true_positive+'/'+e.reference_events,e.miss||0,e.false_positive||0,e.type_mismatch||0]}))+
 '<p>21 penumbral-only lunar events are outside native umbral scope; the seven overlay penumbral→partial results count as false positives. Exact all-phase class match includes non-eclipses. Native reference frame is not a calibrated ayanāṃśa.</p>'+
 '<h3>Planetary metrics · select quantity</h3><div class="tools"><label>Metric <select id="swissMetric"><option value="longitude">Longitude</option><option value="relative_sun">Relative to Sun</option><option value="latitude">Latitude</option><option value="speed">Speed</option></select></label><label>Statistic <select id="swissStat"><option value="mae">MAE</option><option value="bias">Bias</option><option value="rmse">RMSE</option><option value="max_abs">Maximum absolute</option></select></label></div><div id="swissPlanets"></div>'+
 '<h3>Historical track drift / century</h3>'+table(['Track (relative to mean Sun except Sun)','First window °','1900 °','Rate near 2026 °/century','Historical model','2027 mean forecast °'],Object.entries(d.rates).map(([b,q])=>[b,signed(q.first,4),signed(q.last,4),signed(q.rate_2026,4),q.selected,signed(q.forecast_2027,4)]))+
 '<h3>Paired contacts · minutes MAE</h3>'+table(['Profile','Solar first','Solar last','Solar duration','Umbral lunar first','Umbral lunar last','Umbral lunar duration'],ps.map(p=>{let a=s.paired_contact_metrics[p];return [swissProfiles[p],...['solar','lunar_umbral'].flatMap(g=>['ingress_min','egress_min','duration_min'].map(k=>a[g][k]?fx(a[g][k].mae,2):'—'))]}))+
 '<h3>Phase accuracy by native season</h3>'+table(['Group','Count',...ps.map(p=>swissProfiles[p]+' min')],Object.entries(s.phase_groups).map(([k,q])=>[k,q.native.n,...ps.map(p=>fx(q[p].mae,2))]))+
 '<h3>Retrograde/direct stations · daily interpolation</h3>'+table(['Planet','Swiss events',...ps.map(p=>swissProfiles[p]+' matched / timing MAE days')],Object.entries(s.stations).map(([b,q])=>[b,q.native.reference,...ps.map(p=>q[p].matched+' / '+(q[p].timing_days?fx(q[p].timing_days.mae,2):'—'))]))+
 '<h3>2027 prediction register · no future reference</h3><div class="tools"><label>Profile <select id="swissProfile">'+ps.map(p=>'<option value="'+p+'"'+(p==='historical_overlay'?' selected':'')+'>'+swissProfiles[p]+'</option>').join('')+'</select></label><label>Day (12 UT) <input id="swissDate" type="date" min="2027-01-01" max="2027-12-31" value="2027-01-01"></label></div><div id="swissFutureState"></div><div id="swissFuturePhases"></div>'+
 '<h3>Inspect modern phase validation</h3><div class="tools"><label>Year <select id="swissYear"><option value="all">All 668</option>'+Array.from({length:27},(_,i)=>'<option value="'+(2000+i)+'"'+(i===26?' selected':'')+'>'+(2000+i)+'</option>').join('')+'</select></label><label>Case filter <select id="swissCases"><option value="all">All</option><option value="wrong">Overlay discrepancy</option><option value="eclipse">Reference or model eclipse</option></select></label></div><div id="swissPhases"></div>'+
 '<p>Forecast seal: <code>'+d.seal+'</code>. The historical model form inherits previous DE441 exploration; values are not a source-transmitted correction. The 2027 forecasts are not validated. Local sunrise/sunset and observer-specific contact/visibility tests are not part of this geocentric experiment.</p><p>'+a(repo+'docs/SWISS_FULL_SCALE.md','Protocol and results')+' · '+a(repo+'swiss_full_scale.py','Reproduce')+' · '+a(repo+'validation/swiss_full_scale.json','Reviewed daily and phase JSON')+'</p>'
}
function initSwissFull(){
 const d=audit.swiss_full_scale,s=d.summary,ps=Object.keys(swissProfiles)
 function planets(){const m=$('swissMetric').value,k=$('swissStat').value;$('swissPlanets').innerHTML=table(['Body',...ps.map(p=>swissProfiles[p])],Object.keys(s.planet_metrics.native).map(b=>[b,...ps.map(p=>s.planet_metrics[p][b][m]?signed(s.planet_metrics[p][b][m][k],4):'—')]));log('commentary.swissMetric',{metric:m,stat:k})}
 function future(){const p=$('swissProfile').value,D=$('swissDate').value,q=d.future_daily.find(r=>r.ut.slice(0,10)===D);if(q){const v=q.profiles[p];$('swissFutureState').innerHTML='<p>'+D+' 12 UT · tithi '+v.tithi+' · '+v.rtu+' · '+v.ayana+'</p>'+table(['Body','Longitude °','Latitude °','Speed °/day'],Object.entries(v.bodies).map(([b,u])=>[b,fx(u[0],4),signed(u[1],4),u[2]===null?'—':signed(u[2],4)]))+'<p>Lunar mandocca '+fx(v.lunar_apsis,4)+'° · shadow diameter '+fx(v.shadow_diameter,3)+' yojana.</p>'}else $('swissFutureState').textContent='Select a 2027 date.'
 $('swissFuturePhases').innerHTML=table(['Phase','Predicted UT','Eclipse candidate','First contact UT','Last contact UT','Duration min'],d.future_phases.map(r=>{const v=r.profiles[p];return [r.phase,v.ut,v.type,v.ingress||'—',v.egress||'—',v.duration_min===null?'—':fx(v.duration_min,2)]}));log('commentary.swissForecast',{profile:p,date:D})}
 function phases(){const year=$('swissYear').value,f=$('swissCases').value,rs=d.phase_rows.filter(r=>year==='all'||r.reference_ut.startsWith(year)).filter(r=>{let t=r.reference_type==='penumbral'?'none':r.reference_type,o=r.profiles.historical_overlay.type;return f==='all'||(f==='wrong'?o!==t:t!=='none'||o!=='none')});$('swissPhases').innerHTML=table(['Phase','Swiss UT','Swiss type','Native type','Seed type','Overlay type','Overlay UT','Overlay error min'],rs.map(r=>[r.phase,r.reference_ut,r.reference_type,r.profiles.native.type,r.profiles.swiss_seed.type,r.profiles.historical_overlay.type,r.profiles.historical_overlay.ut,signed(r.profiles.historical_overlay.error_min,2)]));log('commentary.swissCases',{year,filter:f,count:rs.length})}
 $('swissMetric').onchange=$('swissStat').onchange=planets;$('swissProfile').onchange=$('swissDate').onchange=future;$('swissYear').onchange=$('swissCases').onchange=phases;planets();future();phases();log('commentary.swissFullScale',{seal:d.seal,summary:s})
}

const driftNames={sun_mean:'Mean Sun',moon_mean:'Mean Moon',mean_elongation:'Mean Moon − Sun',node_mean_sun:'Pāta − mean Sun',moon_apsis_mean_sun:'Lunar mandocca − mean Sun',sun_apsis_mean_sun:'Solar mandocca − mean Sun'}
const driftClockNames={native:'Frozen native',kali_proxy:'Kali proxy seed',residual_forecast:'Mean-only forecast',state_overlay:'State overlay (follow-on)'}
function kaliForecastPanel(){
 const d=audit.kali_drift_forecast,s=d.summary
 return '<p><b>Research only · original Āryabhaṭīya unchanged.</b> Training '+s.training_windows+' dated windows / '+s.training_samples+' positions through 1900; holdout '+s.heldout_windows+' annual windows / '+s.holdout_samples+' positions, 2000–2026. Today: '+d.endpoint_utc+' UT. DE441 states are observation-derived ephemeris proxies, not raw measurements or a measured ancient epoch.</p>'+
 '<h3>How fast are the residuals drifting?</h3>'+table(['Metric','Kali window °','1900 °','2000 °','2026 °','Rate ° / century at 2026','Heldout window forecast MAE °'],Object.entries(driftNames).map(([k,label])=>{const r=d.metrics[k];return [label,signed(r.first_window,4),signed(r.train_1900,4),signed(r.holdout_2000,4),signed(r.holdout_2026,4),signed(r.rate_deg_century_today,4),fx(r.heldout_forecast.mae,4)]}))+
 '<p>Signed residual = native − reference. Absolute reference zero is not a determined ayanāṃśa; relative quantities cancel a common origin shift. Historical hindcasts select the residual model before reading modern positions; rates are slopes of fitted errors, not a changed source count.</p>'+
 '<h3>Today · instantaneous state errors</h3>'+table(['Metric','Native minus reference °','Single Kali-proxy seed °'],Object.entries(driftNames).map(([k,label])=>[label,signed(d.today.errors[k],4),signed(d.today.seed_errors[k],4)]))+
 '<h3>Independent 668 new/full moon phase clocks</h3>'+table(['Clock','Mean absolute error min','Signed bias min','Max abs min'],Object.entries(s.phase_groups.all).map(([k,r])=>[driftClockNames[k],fx(r.mae,2),signed(r.bias,2),fx(r.max_abs,2)]))+
 '<p>Follow-on state-overlay structure was added after inspecting the first mean-only holdout. Its coefficients are historical-only, but it is not a second untouched holdout. No modern data reinitializes any forward clock. Do not infer validated eclipse contact times/types from this phase experiment.</p>'+
 '<h3>Season / ayana · phase error minutes</h3>'+table(['Group','Count','Native MAE','Mean forecast MAE','Overlay MAE'],Object.entries(s.phase_groups).filter(([k])=>!['all','new','full'].includes(k)).map(([k,v])=>[k,v.native.n,fx(v.native.mae,2),fx(v.residual_forecast.mae,2),fx(v.state_overlay.mae,2)]))+
 '<h3>Future residual forecasts · not observations</h3>'+table(['Relative metric','2027 °','2050 °','2100 °'],['mean_elongation','node_mean_sun','moon_apsis_mean_sun'].map(k=>[driftNames[k],...[2027,2050,2100].map(y=>signed(d.metrics[k].future[y],4))]))+
 '<h3>Inspect historical fit and heldout windows</h3><div class="tools"><label>Metric <select id="kaliForecastMetric">'+Object.entries(driftNames).map(([k,v])=>'<option value="'+k+'">'+v+'</option>').join('')+'</select></label></div><div id="kaliForecastFit"></div><div id="kaliForecastWindows"></div>'+
 '<h3>Inspect heldout phase clocks</h3><div class="tools"><label>Year <select id="kaliForecastYear"><option value="all">All 668</option>'+Array.from({length:27},(_,i)=>'<option value="'+(2000+i)+'"'+(i===26?' selected':'')+'>'+(2000+i)+'</option>').join('')+'</select></label></div><div id="kaliForecastPhases"></div>'+
 '<p>'+a(repo+'docs/KALI_DRIFT_FORECAST.md','Protocol and decision ledger')+' · '+a(repo+'kali_drift_forecast.py','Reproduce')+' · '+a(repo+'validation/kali_drift_forecast.json','Reviewed JSON')+'</p>'
}
function initKaliForecast(){
 const d=audit.kali_drift_forecast
 function metric(){
  const k=$('kaliForecastMetric').value,m=d.models[k],r=d.metrics[k]
  $('kaliForecastFit').innerHTML=table(['Model','Historical forward hindcast MAE °','Selected','Holdout MAE °'],Object.entries(m.candidates).map(([n,v])=>[n,fx(v.hindcast_stats.mae,4),m.selected===n?'Yes':'No',fx(r.alternatives[n].mae,4)]))
  const windows=[...d.training_windows.map(w=>({...w,part:'Historical'})),...d.holdout_windows.map(w=>({...w,part:'Holdout'}))]
  $('kaliForecastWindows').innerHTML=table(['Astronomical year','Partition','Native residual °','Kali seed °','Forecast °','Forecast error °'],windows.map(w=>[w.year,w.part,signed(w.errors[k],4),signed(w.seed_errors[k],4),w.predictions?signed(w.predictions[k][m.selected],4):'—',w.forecast_error?signed(w.forecast_error[k],4):'—']))
  log('commentary.kaliForecastMetric',{metric:k,model:m.selected,metrics:r})
 }
 function phases(){
  const y=$('kaliForecastYear').value,rows=d.phase_comparisons.filter(r=>y==='all'||r.reference_ut.slice(0,4)===y)
  $('kaliForecastPhases').innerHTML=table(['NASA phase UT','Phase','Native UT','Mean forecast UT','State overlay UT','Overlay residual min'],rows.map(r=>[r.reference_ut.replace('T',' '),r.angle===0?'New':'Full',r.native_ut.replace('T',' '),r.diagnostic_ut.replace('T',' '),r.overlay_ut.replace('T',' '),signed(r.errors_min.state_overlay,2)]))
  log('commentary.kaliForecastPhases',{year:y,count:rows.length})
 }
 $('kaliForecastMetric').onchange=metric;$('kaliForecastYear').onchange=phases;metric();phases()
 log('commentary.kaliForecast',{summary:d.summary,prediction:d.prediction_sha256,frozen:d.frozen_sha256})
}

const labels={
 'commentaries':'All findings','commentary-index':'Verse-by-verse index',bhaskara:writers[0],somesvara:writers[1],
 'commentary-karnaapex':'Sphuṭa-karṇa · angular diameter and shadow apex','commentary-ujjain':'Ujjain · local eclipse validation','commentary-swisseclipsetrace':'Swiss · eclipse discrepancy trace','commentary-swissfull':'Swiss · Kali seed / full-scale validation / 2027','commentary-kaliforecast':'Kali drift · 1900 experiment and 2000+ validation','commentary-suryadeva':'Sūryadeva · observed epochs and lunar validation','commentary-obliquity':'Apakrama · obliquity and lunar plane','commentary-jointsphuta':'Joint sphuṭa · karṇa, pāta and vikṣepa','commentary-firstsphuta':'First sphuṭa · manda-karṇa and reference circle','commentary-pipeline':'Eclipse pipeline · diagnostic trace','commentary-solarmanda':'Solar manda · amplitude and mandocca','commentary-meanclock':'Mean Sun–Moon clock · calendar closure','commentary-lunarprojection':'Lunar projection · remaining phase error','commentary-eclipseresidual':'Eclipse residuals · timing, duration & type','commentary-reversesamskara':'Historical eclipse correction · reverse audit','commentary-latadeva':'Laṭadeva · true eclipse clock','commentary-tithiclock':'Bhāskara I · direct tithi & phase clock','commentary-evection':'Tantrasaṅgraha VIII · second lunar correction','commentary-grahananirnaya':'Grahaṇanirṇaya · eclipse midpoint','commentary-nilakantha':'Nīlakaṇṭha · gati & bimbāntara','commentary-samskara':'Śakābda, dhruva & bhujāntara','commentary-mahabhaskariya':'Mahābhāskarīya IV–V · eclipse rules','commentary-pratyabda':'Pratyabdaśodhana · annual correction','commentary-epoch499':'499 CE · 3600-year checkpoint','commentary-seasonclock':'Ṛtu, ayana and revolution clock','commentary-contactclock':'Daily motion and iterative contact audit','commentary-kalistate':'Kali-only · pāta and mandocca','commentary-refinement':'IV.48 · near-syzygy contact screen','commentary-somesvara':'Someśvara IV.48 · observational states','commentary-solarpattern':'Solar type pattern & joint inverse','commentary-intersection':'Sun–Moon–pāta intersections','commentary-combined':'Five-area eclipse investigation','commentary-pata':'Pāta & vikṣepa · eclipse diagnosis','commentary-drift':'Accumulated errors · Kali to today','commentary-recent':'NASA eclipses · 2025–2026','commentary-history':'Kali day zero and corrections','commentary-sky':'Planetary backtracking','commentary-phases':'Eclipse phase audit','commentary-checks':'Mathematical checks','commentary-epoch':'Kali epoch evidence','commentary-issues':'Variants & open questions'
}
const introCopy={
 'commentaries':`<div class="grid studyAuthors"><a href="#bhaskara" class="box"><b>I.1 – IV.5</b><h3>Bhāskara I</h3>76 verses · 75 passages →</a><a href="#somesvara" class="box"><b>IV.6 – IV.50</b><h3>Someśvara</h3>45 verses · 45 passages →</a></div><p>Choose a verse number to read its original Sanskrit commentary alongside the English explanation. The register separates commentary readings, calculations, historical evidence and open questions. <a href="#commentary-index">Browse all 121 verses →</a> · <a href="#commentary-issues">Review all 22 variants and questions →</a> · <a href="#commentary-phases">Three eclipse phases →</a> · <a href="#commentary-sky">Planetary backtracking →</a> · <a href="#commentary-drift">Accumulated errors →</a> · <a href="#commentary-pata">Pāta and vikṣepa →</a> · <a href="#commentary-intersection">Sun–Moon–pāta intersections →</a> · <a href="#commentary-solarpattern">Solar type pattern &amp; joint inverse →</a> · <a href="#commentary-somesvara">Someśvara IV.48 observational states →</a> · <a href="#commentary-refinement">IV.48 near-syzygy contact screen →</a> · <a href="#commentary-kalistate">Kali-only pāta and mandocca →</a> · <a href="#commentary-contactclock">Daily motion and iterative contact audit →</a> · <a href="#commentary-seasonclock">Ṛtu, ayana and revolution clock →</a> · <a href="#commentary-samskara">Śakābda corrections →</a> · <a href="#commentary-mahabhaskariya">Mahābhāskarīya IV–V →</a></p>`,
 'commentary-index':'<p>Use a verse number, subject or Sanskrit term to locate a passage. The 121 entries span 120 source ranges because II.32–33 share one explanation.</p>',
 bhaskara:`<p>From the opening invocation through the illumination of the spheres. Bhāskara I’s surviving exposition covers all of the first three chapters and the first five verses of Golapāda. <a href="#sources">Edition and attribution →</a></p>`,
 somesvara:`<p>Someśvara continues the composite edition from the description of the globe through the final verse. IV.50 preserves both closing texts. <a href="#sources">Edition and attribution →</a></p>`,
 'commentary-karnaapex':'','commentary-ujjain':'','commentary-swisseclipsetrace':'','commentary-swissfull':'','commentary-kaliforecast':'','commentary-suryadeva':'','commentary-obliquity':'','commentary-jointsphuta':'','commentary-firstsphuta':'','commentary-pipeline':'','commentary-solarmanda':'','commentary-meanclock':'','commentary-lunarprojection':'','commentary-eclipseresidual':'','commentary-reversesamskara':'','commentary-latadeva':'','commentary-tithiclock':'','commentary-evection':'','commentary-grahananirnaya':'','commentary-nilakantha':'','commentary-samskara':'','commentary-mahabhaskariya':'','commentary-pratyabda':'','commentary-epoch499':'','commentary-seasonclock':'','commentary-contactclock':'','commentary-kalistate':'','commentary-refinement':'','commentary-somesvara':'','commentary-solarpattern':'','commentary-intersection':'','commentary-combined':'','commentary-pata':'','commentary-drift':'','commentary-recent':'','commentary-history':'','commentary-sky':'',
 'commentary-phases':'',
 'commentary-issues':reviewIntro(),
 'commentary-epoch':'<p>Read the weekday argument alongside the historical comparison. The transmitted intervals and the external calendar test answer different questions. <a href="#commentary-sky">Compare the planetary search →</a></p>',
 'commentary-checks':'<p>Recompute selected identities with the unchanged constants. The station and archive results come from the embedded validation records.</p>'
}
function historyPanel(){
 const {report:r,origin:o,drg,haridatta:h,sources:s}=historical
 const name=n=>({MoonApsis:'Lunar apogee',MoonNode:'Lunar node'})[n]||n
 const dms=(x,places=0)=>{
  const t=Math.abs(x)
  return (x<0?'−':'')+Math.floor(t/3600)+'°'+Math.floor(t/60%60)+'′'+(t%60).toFixed(places)+'″'
 }
 const degree=x=>(x>0?'+':'')+fx(x,3)+'°'
 return `<div class="box"><h3>Friday, 18 February 3102 BCE · Julian</h3>
 <p>Eight solar day counts select this civil date under a daylight assumption. Five lunar records also select it under an ending-night convention. Neither test requires a date in 499 CE. The seven planetary positions alone still give no common solution.</p>
 <p>${a(repo+'docs/HISTORY.md','Read the method')} · ${a(repo+'validation/history.json','Full results')} · <a href="#commentary-sky">Planetary search →</a></p></div>
 <div class="box"><h3>How sensitive is the date?</h3>
 <p>Starting with ${fmt(o.solar_events)} solar eclipses in 1–1500 CE, subtract each transmitted count from every local date at 75° E. All eight lists share ${o.matches} origins. The Friday rule in ${passageLink('1.5','Bhāskara on I.5')} leaves ${o.friday.length}. Choose a test to see which remain.</p>
 <label>Filter <select id="originMode"><option value="strict">Solar · 06:00–18:00</option><option value="broad">Solar · 04:00–20:00</option><option value="nights">Five lunar nights only after Friday</option><option value="all">All Friday candidates</option></select></label>
 <div id="originRows" aria-live="polite"></div>
 <p>The hours refer to global maximum in local mean time. This is a proxy for daylight. Actual visibility depends on the observer. The night test uses 18:00 to 06:00 ending on the numbered date. The ninth solar count matches every Friday candidate and adds no discrimination.</p>
 <details><summary>Robustness and event IDs</summary>
 <p>Both the strict daylight and the separate night test retain the same single answer at 73°, 75° and 77° E. Dropping day 1,647,156 admits three strict origins at 75° E. Each other single omission retains one. Every lunar maximum falls one UT date earlier than its label.</p>
 ${table(['Elapsed day','Eclipse','Local maximum'],o.solar_pairs.map(([k,id,t])=>[fmt(k),id,new Date(t*1000).toISOString().slice(11,19)]))}
 <a href="#commentary-epoch">Earlier 200-year search and sources →</a></details></div>
 <div class="box"><h3>Saha and Lahiri · two clocks, one noon</h3>
 <p>Correction to the earlier account. The committee counts forward from the traditional date. Reversing its calculation is a consistency check. The independent eclipse calculation above supplies a separate starting date.</p>
 ${table(['System','Start','Days in 3,600 years','End at Ujjayinī'],[['Ārdharātrika','00:00','1,314,931.50','21 Mar 499 · noon'],['Audayika','06:00','1,314,931.25','21 Mar 499 · noon']])}
 <p>${r.matched} of 45 calculated entries agree to the printed second. The report supplies the historical comparison longitudes in both tables.</p>
 <details><summary>Table 25 · Kali beginning</summary><p>Add 49°32′39″ to each supplied tropical mean. The error is the assumed mean minus the rotated mean, wrapped to ±180°. A dash precedes Saturn’s 282° in the scan. A negative input yields ${dms(r.negative_saturn)} and fails the printed comparison.</p>
 ${table(['Track','Tropical','499 frame','Assumed','Error'],r.rows.map(v=>[name(v.body),dms(v.tropical,2),dms(v.rotated),dms(v.initial),dms(v.error25)]))}</details>
 <details><summary>Table 26 · 21 March 499 CE</summary><p>Add 1/1,200 of each revolution total to the initial phase. Mercury and Jupiter distinguish the two systems. The last column compares the sunrise system with the committee’s reference.</p>
 ${table(['Track','Midnight system','Sunrise system','1955 reference','Error'],r.rows.map(v=>[name(v.body),dms(v.midnight),dms(v.sunrise),dms(v.reference),dms(v.error26)]))}</details>
 ${a(s.report,'1955 report, pp. 253–254')} · ${a(s.midnight,'Midnight parameters')}</div>
 <div class="box"><h3>Haridatta · one date, two predictions</h3>
 <p>28 December 2026, 12:00 UTC. Apply 1,504 years of corrections to the mean tracks in a separate calculation, then run the same manda and śīghra equations. Errors below are relative to the Sun. The Jupiter–Saturn discrepancy falls from ${degree(h.pair[0])} to ${degree(h.pair[1])}.</p>
 ${table(['Body','Original','With corrections','Absolute error'],h.order.map((n,i)=>[n,degree(h.before[i]),degree(h.after[i]),Math.abs(h.after[i])<Math.abs(h.before[i])?'Smaller':'Larger']))}
 <details><summary>Mean corrections in arcminutes</summary>
 ${table(['Track','Annual rate','Total'],drg.map(({body:n})=>[name(n),h.rates[n],h.minutes[n]]))}
 <p>Mercury and Venus use śīghrocca. The node correction applies to the accumulated retrograde angle before subtraction. Sarma excludes the Sun. The later Malayalam manual gives a different solar prescription.</p>
 ${a(s.haridatta,'Sarma, p. 9 n. 1')} · ${a(s.parahita,'Nambrath and Pai, 2025')}</details></div>
 <div class="box"><h3>Parameśvara · mean positions at Kali zero</h3>
 <p>The Dṛggaṇita assigns initial values (dhruvas). They are shown here without changing the engine. The node is the stated starting term before applying its retrograde convention.</p>
 ${table(['Track','Āryabhaṭīya','Dṛggaṇita','Difference'],drg.map((v,i)=>[name(v.body),dms(r.rows[i].initial),dms(v.dhruva),dms(v.offset)]))}
 <p>For Jupiter, <span lang="sa">एककलोनं भागत्रितयं</span> gives 3° less 1′. Subtracting 2°59′ gives 357°01′. The superscript gloss reads 2°29″.</p>
 ${a(s.drg,'Sanskrit edition, I.ii.1–6')}</div>`
}
function initHistory(){
 const {origin:o,report,haridatta,drg}=historical
 function render(){
  const mode=$('originMode').value
  const rows=o.friday.filter(v=>mode==='all'||o[mode].includes(v.jdn))
  $('originRows').innerHTML=table(['Julian day zero','JDN','06–18','04–20','Nights'],rows.map(v=>{
   const [y,m,d]=v.julian
   return [d+' '+['','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][m]+' '+(1-y)+' BCE',v.jdn,v.hits[0]+'/8',v.hits[1]+'/8',v.lunar_night_ending+'/5']
  }))
  log('commentary.originFilter',{mode,origins:rows.map(v=>v.jdn),east:o.east})
 }
 $('originMode').onchange=render
 log('commentary.history',{source:'validation/history.json',verses:['1.3','1.5','3.10','3.22','3.23','3.24'],report,haridatta,drg})
 render()
}
const skyProof=audit.sky
function skyPanel(){
 const {scan,calendar,source}=skyProof
 const choices=[calendar,...scan.ranked]
 return `<p><strong>28 December 2026 · 12:00 UTC</strong> · The seven positions do not recover a common Kali day. Even allowing the time of day to vary, no interval survives a 1° tolerance for all six angles from the Sun.</p>
 <div class="box"><h3>Compare an elapsed day</h3>
 <p>The first choice checks the prior eclipse count after the search. The other choices show the closest results on the Monday grid. These are numerical comparisons, not proposed dates.</p>
 <label>Day to test <select id="skyDay">${choices.map((r,i)=>`<option value="${i}">${i?'Rank '+i:'Eclipse count'} · ${fmt(r.elapsed)}</option>`).join('')}</select></label>
 <div id="skyAngles" aria-live="polite"></div>
 <details><summary>Seven input positions and their sources</summary>
 <p>Both tables give geocentric tropical positions for the same instant. These are calculated ephemeris entries. We use the decimal column for the search and the second table to check rounding.</p>
 ${table(['Body','Longitude','Second table'],skyProof.names.map(b=>[b,fx(source.degrees[b],2)+'°',Math.floor(source.arcminutes[b]/60)+'° '+source.arcminutes[b]%60+'′']))}
 ${a(source.source,'Noviluna')} · ${a(source.crosscheck,'EsperOwl')} · ${a(repo+'evidence/sky_20261228.json','Input data')}</details></div>
 <div class="box"><h3>Did anyone try to correct the discrepancies?</h3>
 <p>Haridatta and Parameśvara changed the predictions to improve agreement with observations. The 1955 report starts from the traditional date and calculates forward. None of these approaches demonstrates recovery from the seven independent inputs with the original rules unchanged. The historical findings below cite the later sources separately from the linked root passages. No later corrections enter this calculation. <a href="#commentary-history">See the replay and the separate correction test →</a></p></div>
 <details class="box"><summary>How the search covers the full Kali quarter</summary>
 <p>I.3–5 give (1,582,237,500 − 4,320,000) / 4 = ${fmt(scan.quarter)} days. The relative search takes no civil epoch. It retains the 90° lunar apogee and 180° node at day zero. Mean and true longitudes differ.</p>
 <p>We subtract the Sun’s longitude in each frame. That removes a common zodiac offset. For each return of the mean Moon–Sun angle, the maximum solar and lunar corrections confine a possible match to within one day. Within each window, motion bounds rule out intervals where a body cannot get close enough. Remaining intervals are subdivided.</p>
 ${table(['Tolerance per angle','Windows','Intervals checked','Unexcluded'],scan.continuous.map(t=>[t.tolerance+'°',fmt(t.windows),fmt(t.cells),t.possible]))}
 <p>The 0.01° test allows for rounding two decimal inputs. The wider test is a sensitivity check. The bounds cover the implemented longitude rules and do not estimate historical observational accuracy.</p>
 <h4>A separate check with a fixed clock</h4>
 <p>Bhāskara on ${passageLink('1.5','I.5')} gives <span lang="sa-Latn">kaliyugādeḥ śukrāt</span> (line 631). From Friday to Monday gives a remainder of three days modulo seven. We tested ${fmt(scan.days)} such days at the engine’s fixed time offset of ${fx(skyProof.fraction,9)} day after mean dawn at 75°43′ E. Each score is the largest absolute angular error.</p>
 ${table(['Maximum error allowed','Days passing'],scan.thresholds.map(([limit,n])=>[limit+'°',fmt(n)]))}
 ${a(repo+'docs/SKY.md','Method and bounds')} · ${a(repo+'sky_audit.py','Reproduce the search')}</details>`
}
function initSky(){
 const {scan,calendar,names,relative_deg,fraction}=skyProof
 function render(){
  const i=Number($('skyDay').value)
  const test=[calendar,...scan.ranked][i]
  const lon=names.map((_,j)=>planet(j,test.elapsed+fraction).lon)
  const angles=lon.slice(1).map(v=>mod(v-lon[0]))
  const errors=angles.map((v,j)=>delta(v-relative_deg[j]))
  const peak=Math.max(...errors.map(Math.abs))
  const rows=errors.map((v,j)=>{
   const w=Math.abs(v)*100/24
   const bar=`<div class="angleTrack"><span style="left:${v<0?50-w:50}%;width:${w}%;background:${v<0?'#9d5424':'#1a715c'}"></span></div>`
   return [names[j+1],fx(relative_deg[j],2)+'°',fx(angles[j],2)+'°',(v>0?'+':'')+fx(v,2)+'°',bar]
  })
  $('skyAngles').innerHTML=`<p><strong>Largest error · ${fx(peak,3)}°</strong> · ${names[1+errors.findIndex(e=>Math.abs(e)===peak)]}</p>
    ${table(['Body','Input ∠','Model ∠','Error','−12° · 0 · +12°'],rows)}
    <small>Angles run eastward from the Sun. Error is model minus input wrapped to ±180°. The centre line marks agreement.</small>`
  log('commentary.sky',{day:test.elapsed,fraction,angles,errors,maximum:peak,expected:test.worst_deg,source:skyProof.source.utc},'warning')
 }
 $('skyDay').onchange=render
 log('commentary.skySearch',{evidence:'validation/sky.json',verses:['1.3','1.4','1.5','1.10','3.22','3.23','3.24'],...skyProof},'warning')
 render()
}

const dayProof=audit.kali_day
let dateChoice='',dayResult=null
const chicagoDate=()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Chicago',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date())
function backtrackPanel(){
 return box('Backtrack a Kali day',`<div class="tools"><label>Gregorian date <input type="date" id="kaliDate" min="0001-01-01" max="9999-12-31"></label>
 <button id="kaliToday">Today in Chicago</button><button id="kaliExample">28 Dec 2026</button></div>
 <div id="kaliResult" aria-live="polite"></div>
 <small>${a('https://www2.nao.ac.jp/~mitsurusoma/WS2014/subbarayappa.pdf#page=4','Nīlakaṇṭha · recorded count')} · ${a('https://eclipse.gsfc.nasa.gov/SEcat5/SE1401-1500.html','NASA · SE08238')} · ${a(repo+'kali_day.py','Recompute')}</small>`)
}
function updateBacktrack(){
 const input=$('kaliDate'),field=$('kaliResult')
 dayResult=null
 if(!input.value||!input.validity.valid){
  field.textContent='Choose a valid date between years 1 and 9999.'
  log('commentary.kali.invalid',{input:input.value},'warning')
  return
 }
 dateChoice=input.value
 // Date-only UTC midnight is used as an integer day index, independent of the engine clock.
 const jdn=input.valueAsNumber/86400000+2440588
 const interval=jdn-dayProof.anchor_jdn,elapsed=1668478+interval,zero=jdn-elapsed
 const weekday=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'][mod(jdn,7)]
 const controls=dayProof.controls.map(r=>{
  const span=jdn-r.source_jdn,value=r.source_day+span
  return {id:r.id,span,value,residual:value-elapsed}
 })
 const hits=controls.filter(r=>r.id.startsWith('SE')&&r.residual===0).length
 const lunar=controls.filter(r=>r.id.startsWith('LE')&&r.residual===1).length
 const rise=daylight(elapsed,0,LANKA_EAST).hits.find(v=>v.type==='Sunrise').hour
 const ut=mod(rise-LANKA_EAST/15,24)
 const riseUT=new Date(Math.round(ut*3600)*1000).toISOString().slice(11,19)
 dayResult={date:dateChoice,weekday,jdn,interval,elapsed,ordinal:elapsed+1,zero,controls,riseUT}
 log('commentary.kali.backtrack',{anchor:'1467-03-06 Julian',recorded:1668478,calendar:'Gregorian',profile:'ABH_ROOT',coordinates:[0,LANKA_EAST],...dayResult},hits===8&&lunar===5&&zero===epoch.single_daylight_candidate?'info':'warning')
 field.innerHTML=`<h3>${weekday} · <strong id="kaliElapsed">${fmt(elapsed)}</strong> elapsed days</h3>
 <p>Counting the first day as one gives day ${fmt(elapsed+1)}. This date label applies from sunrise. Before sunrise locally, use the preceding count. The engine places sunrise at ${riseUT} UT at its Laṅkā reference (0°, 75°43′ E).</p>
 <p>Nīlakaṇṭha’s eclipse on 6 March 1467 Julian carries count 1,668,478. From that date to ${dateChoice} Gregorian the interval is ${fmt(jdn)} − ${fmt(dayProof.anchor_jdn)} = ${fmt(interval)} days.</p>
 <p><b>Back to day zero</b> · JDN ${fmt(jdn)} − ${fmt(elapsed)} = ${fmt(zero)} · Friday, 18 February 3102 BCE (Julian).</p>
 <p>${hits}/8 solar records agree. Using the UT date of greatest eclipse directly gives one extra day for ${lunar}/5 lunar records. This check assumes the pairing of the dated eclipse with the recorded count. A modern date alone cannot establish the epoch.</p>`
}
function initBacktrack(){
 const select=date=>{$('kaliDate').value=date;updateBacktrack()}
 $('kaliToday').onclick=()=>select(chicagoDate())
 $('kaliExample').onclick=()=>select(dayProof.date)
 $('kaliDate').oninput=updateBacktrack
 select(dateChoice||chicagoDate())
}

function epochPanel(){
 const r=epoch.comparisons, solar=r.filter(x=>x.id.startsWith('SE')), lunar=r.filter(x=>x.id.startsWith('LE'))
 const candidates=epoch.weekday_candidates
 log('commentary.epoch',{evidence:'validation/epoch.json',verses:['1.5','3.10','4.38'],daylightCandidates:candidates,comparisons:r},lunar.some(x=>x.catalogue_minus_record_days)?'warning':'info')
 return backtrackPanel()+box('Friday · 18 February 3102 BCE',`<b>Conditional calendar result</b><p>${solar.length} solar records agree at the selected day number. All ${lunar.length} lunar records have a residual of −1 UT day. The clock fraction remains a convention. <a href="#commentary-issues">Compare both nights in V04 →</a></p>`+
 table(['Friday JDN','06–18 hits','04–20 hits'],candidates.map(x=>[x.jdn,x.daylight_hits+'/8',x.broad_daylight_hits+'/8']))+
 `<details><summary>All thirteen catalogue comparisons</summary>${table(['Kali day','Event','Julian date · TD','UT residual (days)'],r.map(x=>[x.kali,x.id,x.date_td,x.catalogue_minus_record_days]))}</details><a href="#epoch">Full epoch audit →</a>`)
}
function numberPanel(){
 const length=459585*EARTH_D/(SUN_D-EARTH_D),width=x=>EARTH_D*(x-34377)/x
 const values=[
 ['1.5','Weekday shift (days)',DAYS*3/4%7,2],
 ['1.5','Apogee at zero (°)',track(7,0),90],['1.5','Ascending node (°)',track(8,0),180],
 ['1.12','Sum of 24 increments',JYA.slice(1).reduce((s,y,i)=>s+y-JYA[i],0),3438],
 ['2.5','Cube of the stated root 12',12**3,9728],
 ['2.5','Cube of the stated root 2,024',2024**3,8291469824],
 ['2.8','Trapezium area',12*(4+14)/2,108],
 ['2.16','Lamp height from first shadow',12*30/(16-10),60],
 ['2.21','Five triangular totals',(6**3-6)/6,35],
 ['3.8','Yugas per cosmic day',14*72,1008],
 ['4.14','Meridian arc (yojanas)',EARTH_D*3.1416/16,206+67/400],
 ['4.39','Shadow length (yojanas)',length,143620],
 ['4.40','Width with carried length',width(143620),689],
 ['4.40','Width with full length',width(length),689],
 ['4.48','Jupiter turns',REV[1]-57389112,REV[5]]]
 const report=values.map(([verse,quantity,actual,reference])=>({verse,quantity,actual,reference,residual:actual-reference}))
 log('commentary.calculations',{solarDistance:459585,lunarDistance:34377,earthDiameter:EARTH_D,solarDiameter:SUN_D,report},'warning')
 return box('Arithmetic and residuals',`Residual = calculated − reference. II.5 pairs the root 12 with 9,728, leaving a residual of −8,000. The fractional 0.3125 yojana in IV.39 is lost when the length is carried as a whole number. It cannot explain the much larger IV.40 discrepancy.`+
 table(['Verse','Quantity','Calculated','Reference','Residual'],report.map(x=>[passageLink(x.verse),x.quantity,fmt(x.actual),fmt(x.reference),fmt(x.residual)]))+
 `<details><summary>Station counts · 1–2026 CE</summary>${table(['Planet','Raw · 1 d','Raw · ⅛ d','Grouped · 1 d','Grouped · ⅛ d'],Object.entries(audit.stations).map(([name,x])=>{const u=x['1.0'],v=x['0.125'];return [name,u.raw,v.raw,u.D2R+u.R2D,v.D2R+v.R2D]}))}</details><a href="#diagnostics">Inspect or export the calculation log →</a>`)
}
let selectedPassage=null,filteredEntries=[],studyFilterPage='',scriptMode='sa-Latn'
const isIndex=()=>['commentary-index','bhaskara','somesvara'].includes(current)
function renderIndex(){
 const q=norm($('commentQuery').value),chapter=$('commentChapter').value,kind=$('commentKind').value
 const exact=/^\d\.\d+$/.test(q)
 const verseMatch=r=>(!chapter||r.id[0]===chapter)&&(!q||(exact?r.id===q:
  norm(r.id+r.subject+writer(r)+r.iast+r.devanagari+r.translation+r.explanation+r.rule+r.example).includes(q)||commentIndex[r.commentaryStart]?.includes(q)))
 const rows=$('commentRows')
 if(isIndex()){
 const subset=catalog.filter(r=>(current==='commentary-index'||writer(r)===labels[current])&&verseMatch(r))
 filteredEntries=subset.map(r=>({verse:r.id,subject:r.subject,author:writer(r),lines:[r.commentaryStart,bh[r.commentaryStart]?.[0]],findings:studyNotes(r)}))
 $('commentCount').textContent=`${subset.length} verses · ${new Set(subset.map(r=>r.commentaryStart)).size} distinct passages`
 rows.innerHTML=table(['Verse','Subject','Commentary','Source lines'],subset.map(r=>[passageLink(r.id),`<a href="#c${r.id}">${r.subject}</a>`,writer(r),`${r.commentaryStart}–${bh[r.commentaryStart]?.[0]||'…'}`]))
 }else{
 const topic=current.split('-')[1]
 const status=topic==='issues'?document.querySelector('.reviewFilters [aria-pressed="true"]')?.dataset.status:''
 filteredEntries=register.filter(f=>(!status||f.review?.status===status)&&(!topic||f.topics.includes(topic))&&(!kind||f.kind===kind)&&f.refs.some(id=>{
 const r=verseById.get(id)
 return verseMatch(r)||(!exact&&(!chapter||id[0]===chapter)&&norm([f.kind,f.title,f.summary,f.review?.id,f.review?.decision,f.review?.status].join(' ')).includes(q))
 }))
 $('commentCount').textContent=`${filteredEntries.length} findings · ${new Set(filteredEntries.flatMap(f=>f.refs)).size} linked verses`
 rows.innerHTML=filteredEntries.map(noteMarkup).join('')
 }
 if(!filteredEntries.length)rows.innerHTML='<p>No matches. Try another chapter or search term.</p>'
}
function originalText(){
 const r=selectedPassage,entry=bh[r.commentaryStart],el=$('original')
 el.lang=scriptMode
 el.textContent=entry?entry[scriptMode==='sa'?2:1]:'Preparing Sanskrit text…'
 if(entry)log('commentary.passage',{verse:r.id,writer:writer(r),start:r.commentaryStart,end:entry[0],script:scriptMode,findings:studyNotes(r).map(f=>f.title)})
}
function showPassage(r){
 const entry=bh[r.commentaryStart],pos=catalog.indexOf(r),notes=studyNotes(r)
 const adjacent=(i,text)=>catalog[i]?`<a href="#c${catalog[i].id}">${text} ${catalog[i].id}</a>`:''
 $('commentHeading').innerHTML=`<b>${writer(r)} · Verse ${r.id}</b><h2>${r.subject}</h2><div class="studyNav">${adjacent(pos-1,'←')}<a href="#commentary-index">All verses</a><a href="#v${r.id}">Root verse &amp; translation</a>${adjacent(pos+1,'Next →')}</div>`
 $('commentDetail').innerHTML=`<div class="box"><b>English reading of the root verse</b><p class="tr">${r.translation}</p><b>Explanation</b><p>${r.explanation}</p>${r.rule?`<div class="math"><strong>${r.rule}</strong>${r.example}</div>`:''}</div>
 <div class="box"><h3>Sanskrit commentary</h3><div class="tools"><select id="sourceScript" aria-label="Commentary script"><option value="sa-Latn">Source IAST</option><option value="sa">Generated Devanagari</option></select><a href="#sources">GRETIL · lines ${r.commentaryStart}–<span id="lineEnd">${entry?.[0]||'…'}</span></a></div>
 ${r.commentaryStart===3188?'<p>II.32 and II.33 share this passage.</p>':r.id==='4.50'?'<p>The two closing texts begin at lines 7284 and 7290 respectively.</p>':''}
 <div id="original" tabindex="0"></div><small>Line breaks and irregular characters follow the electronic source. ${a(studySource,'Open the edition')}</small></div>
 ${notes.length?`<h3>Linked findings · ${notes.length}</h3>${notes.map(noteMarkup).join('')}`:''}`
 $('sourceScript').value=scriptMode
 $('sourceScript').onchange=()=>{scriptMode=$('sourceScript').value;originalText()}
 originalText()
}
function refreshCommentary(){
 for(const panel of all('.decision details.witness[open]')){
  const el=panel.closest('.decision')
  renderEvidence(el,reviewed.find(f=>f.review.id===el.dataset.review).review)
 }
 if(selectedPassage){
  if(bh[selectedPassage.commentaryStart]){$('lineEnd').textContent=bh[selectedPassage.commentaryStart][0];originalText()}
  else $('original').textContent='The embedded commentary could not be decoded. Open the linked edition below.'
 }else renderIndex()
}
function showCommentPage(id,passage){
 selectedPassage=passage
 $('commentBrowse').hidden=!!passage
 $('commentDetail').hidden=!passage
 if(passage){showPassage(passage);return}
 if(studyFilterPage!==id){$('commentQuery').value='';$('commentChapter').value='';$('commentKind').value=''}
 studyFilterPage=id
 $('commentHeading').innerHTML=`<b>Commentaries · Sanskrit sources</b><h2>${labels[id]}</h2>`
 $('commentKind').hidden=isIndex()
 $('commentIntro').innerHTML=introCopy[id]+(id==='commentary-karnaapex'?karnaApexPanel():id==='commentary-ujjain'?ujjainPanel():id==='commentary-swisseclipsetrace'?swissEclipseTracePanel():id==='commentary-swissfull'?swissFullPanel():id==='commentary-kaliforecast'?kaliForecastPanel():id==='commentary-suryadeva'?suryadevaPanel():id==='commentary-pipeline'?pipelinePanel():id==='commentary-firstsphuta'?firstSphutaPanel():id==='commentary-jointsphuta'?jointSphutaPanel():id==='commentary-obliquity'?obliquityPanel():id==='commentary-solarmanda'?solarMandaPanel():id==='commentary-meanclock'?meanClockPanel():id==='commentary-lunarprojection'?lunarProjectionPanel():id==='commentary-eclipseresidual'?eclipseResidualPanel():id==='commentary-reversesamskara'?reverseSamskaraPanel():id==='commentary-latadeva'?latadevaPanel():id==='commentary-tithiclock'?tithiClockPanel():id==='commentary-evection'?evectionPanel():id==='commentary-grahananirnaya'?grahanaPanel():id==='commentary-nilakantha'?nilPanel():id==='commentary-samskara'?samskaraPanel():id==='commentary-mahabhaskariya'?mbPanel():id==='commentary-pratyabda'?pratyabdaPanel():id==='commentary-epoch499'?epoch499Panel():id==='commentary-seasonclock'?seasonClockPanel():id==='commentary-contactclock'?contactClockPanel():id==='commentary-kalistate'?kaliStatePanel():id==='commentary-refinement'?refinementPanel():id==='commentary-somesvara'?somesvaraPanel():id==='commentary-solarpattern'?solarPatternPanel():id==='commentary-intersection'?intersectionPanel():id==='commentary-combined'?combinedPanel():id==='commentary-pata'?pataPanel():id==='commentary-drift'?driftPanel():id==='commentary-recent'?recentPanel():id==='commentary-history'?historyPanel():id==='commentary-sky'?skyPanel():id==='commentary-phases'?phaseIntro():id==='commentary-epoch'?epochPanel():id==='commentary-checks'?numberPanel():'')
 if(id==='commentary-swissfull')initSwissFull()
 if(id==='commentary-kaliforecast')initKaliForecast()
 if(id==='commentary-suryadeva')initSuryadeva()
 if(id==='commentary-pipeline')initPipeline()
 if(id==='commentary-firstsphuta')initFirstSphuta()
 if(id==='commentary-jointsphuta')initJointSphuta()
 if(id==='commentary-obliquity')initObliquity()
 if(id==='commentary-solarmanda')initSolarManda()
 if(id==='commentary-meanclock')initMeanClock()
 if(id==='commentary-lunarprojection')initLunarProjection()
 if(id==='commentary-eclipseresidual')initEclipseResidual()
 if(id==='commentary-reversesamskara')initReverseSamskara()
 if(id==='commentary-latadeva')initLatadeva()
 if(id==='commentary-tithiclock')initTithiClock()
 if(id==='commentary-evection')initEvection()
 if(id==='commentary-grahananirnaya')initGrahana()
 if(id==='commentary-nilakantha')initNil()
 if(id==='commentary-samskara')initSamskara()
 if(id==='commentary-mahabhaskariya')initMB()
 if(id==='commentary-pratyabda')initPratyabda()
 if(id==='commentary-epoch499')initEpoch499()
 if(id==='commentary-seasonclock')initSeasonClock()
 if(id==='commentary-contactclock')initContactClock()
 if(id==='commentary-kalistate')initKaliState()
 if(id==='commentary-refinement')initRefinement()
 if(id==='commentary-somesvara')initSomesvara()
 if(id==='commentary-solarpattern')initSolarPattern()
 if(id==='commentary-intersection')initIntersection()
 if(id==='commentary-combined')initCombined()
 if(id==='commentary-pata')initPata()
 if(id==='commentary-drift')initDrift()
 if(id==='commentary-recent')initRecent()
 if(id==='commentary-history')initHistory()
 if(id==='commentary-sky')initSky()
 if(id==='commentary-epoch')initBacktrack()
 if(id==='commentary-issues'){
  const buttons=all('.reviewFilters button')
  for(const b of buttons)b.onclick=()=>{
   buttons.forEach(el=>el.setAttribute('aria-pressed',String(el===b)))
   renderIndex()
   log('commentary.filter',{status:b.dataset.status,matches:filteredEntries.length})
  }
  log('commentary.variants',{evidence:'validation/variants.json',reviews:audit.variants})
 }
 $('saveFindings').textContent=isIndex()?'Export index':'Export findings'
 renderIndex()
 log('commentary.register',{view:id,matches:filteredEntries.length})
}
for(const k of new Set(register.map(f=>f.kind)))$('commentKind').add(new Option(k,k))
$('commentQuery').oninput=$('commentChapter').onchange=$('commentKind').onchange=renderIndex
$('saveFindings').onclick=()=>{
 const refs=new Set(filteredEntries.flatMap(f=>f.refs||[f.verse]))
 save('commentaries',{edition:studySource,credit:'Danielle Feller after K. S. Shukla (1976), GRETIL',license:'https://creativecommons.org/licenses/by-nc-sa/4.0/',view:current,entries:filteredEntries,swissKarnaApexAudit:current==='commentary-karnaapex'?audit.swiss_karna_apex:undefined,swissUjjainAudit:current==='commentary-ujjain'?audit.swiss_ujjain_audit:undefined,swissEclipseTrace:current==='commentary-swisseclipsetrace'?audit.swiss_eclipse_trace:undefined,swissFullScale:current==='commentary-swissfull'?audit.swiss_full_scale:undefined,kaliDriftForecast:current==='commentary-kaliforecast'?audit.kali_drift_forecast:undefined,suryadevaEpoch:current==='commentary-suryadeva'?audit.suryadeva_epoch:undefined,eclipsePipeline:current==='commentary-pipeline'?pipeline:undefined,lunarCoupling:current==='commentary-pipeline'?coupling:undefined,lunarRevolution:current==='commentary-pipeline'?lunarRevolution:undefined,lunarKarna:current==='commentary-pipeline'?lunarKarna:undefined,lunarManuscript:current==='commentary-pipeline'?lunarManuscript:undefined,lunarSeasonal:current==='commentary-pipeline'||current==='commentary-seasonclock'?lunarSeasonal:undefined,lunarMigration:current==='commentary-pipeline'||current==='commentary-seasonclock'?lunarMigration:undefined,lunarAxis:current==='commentary-pipeline'||current==='commentary-seasonclock'?lunarAxis:undefined,kaksaKarna:current==='commentary-pipeline'||current==='commentary-seasonclock'?kaksaKarna:undefined,lunarInverse:current==='commentary-pipeline'||current==='commentary-seasonclock'?lunarInverse:undefined,recentRecorded:current==='commentary-pipeline'||current==='commentary-seasonclock'?recentRecorded:undefined,firstSphuta:current==='commentary-firstsphuta'?firstSphuta:undefined,jointSphuta:current==='commentary-jointsphuta'?jointSphuta:undefined,lunarBoundary:current==='commentary-obliquity'?lunarBoundary:undefined,obliquity:current==='commentary-obliquity'?obliquityAudit:undefined,solar_manda:current==='commentary-solarmanda'?solarManda:undefined,mean_clock:current==='commentary-meanclock'?meanClock:undefined,lunar_projection:current==='commentary-lunarprojection'?lunarProjection:undefined,eclipse_residual:current==='commentary-eclipseresidual'?eclipseResidual:undefined,reverse_samskara:current==='commentary-reversesamskara'?reverseSamskara:undefined,latadeva:current==='commentary-latadeva'?latadeva:undefined,tithi_clock:current==='commentary-tithiclock'?tithiClock:undefined,evection:current==='commentary-evection'?evection:undefined,grahananirnaya:current==='commentary-grahananirnaya'?grahananirnaya:undefined,nilakantha:current==='commentary-nilakantha'?nilakantha:undefined,samskara:current==='commentary-samskara'?samskara:undefined,mahabhaskariya:current==='commentary-mahabhaskariya'?mb:undefined,pratyabda:current==='commentary-pratyabda'?pratyabda:undefined,epoch499:current==='commentary-epoch499'?epoch499:undefined,seasonClock:current==='commentary-seasonclock'?seasonClock:undefined,contactClock:current==='commentary-contactclock'?contactClock:undefined,kaliState:current==='commentary-kalistate'?kaliState:undefined,refinement:current==='commentary-refinement'?latitudeRefinement:undefined,dailySweep:current==='commentary-refinement'?sweepLatitude:undefined,somesvara:current==='commentary-somesvara'?somesvaraAudit:undefined,solarPattern:current==='commentary-solarpattern'?solarPattern:undefined,intersection:current==='commentary-intersection'?intersectionAudit:undefined,combined:current==='commentary-combined'?combinedAudit:undefined,pata:current==='commentary-pata'?pataAudit:undefined,drift:current==='commentary-drift'?accumulated:undefined,recent:current==='commentary-recent'?recent:undefined,history:current==='commentary-history'?historical:undefined,sky:current==='commentary-sky'?skyProof:undefined,backtrack:current==='commentary-epoch'?dayResult:undefined,
 ranges:catalog.filter(r=>refs.has(r.id)).map(r=>({verse:r.id,author:writer(r),start:r.commentaryStart,end:bh[r.commentaryStart]?.[0]}))})
 log('commentary.export',{view:current,count:filteredEntries.length})
}
