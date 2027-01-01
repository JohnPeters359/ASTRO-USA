'use strict';

const missionTable=(headers,rows)=>`<div class="tabular"><table><thead><tr>${headers.map(x=>`<th>${esc(x)}</th>`).join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(v=>`<td>${esc(v)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const measurePlot='https://earth.google.com/web/search/ADM+Agricultural+Innovation+Center,+West+Lafayette,+IN/@40.4162812,-86.9197058,183.76911734a,622.50604959d,35y,0h,0t,0r/';
const lifeReport='moon-base-challenge/life-support/ASTRO-USA_Life_Support.pdf';
function mission(){
 if(location.hash==='#mission/mockup')return mockupPage();
 if(location.hash==='#mission/assembly')return assemblyPage();
 const tabs={'':'Crew brief',layout:'Layouts',land:'Farms & solar',launch:'Launch & deployment',mockup:'Fit lab',field:'Surface systems',bill:'Field equipment',gaps:'Requirements',assets:'Asset audit'};
 let part=location.hash.split('/')[1]||'';if(!Object.hasOwn(tabs,part))part='';
 main.innerHTML=`<div class="sheet mission">${toolbar("Mission design","",outside(part==="layout"?"primary-habitat/layout/ASTRO-USA_Layout_Review.pdf":part==="launch"?"primary-habitat/launch/ASTRO-USA_Launch_Review.pdf":briefing,ico('BookOpen',17)+'Review PDF','outline')+'<a class="primary" href="#control">'+ico('Radio',18)+'Mission Control</a>',part==='layout'?'Stage 05  /  Habitat layouts':part==='launch'?'Stage 04  /  Transport review':'Stage 02  /  Design review')}${navTabs('mission',tabs,part)}<div id="mbody"></div></div>`;
 const host=el('mbody');
 if(part==='layout')return layoutStudy(host);
 if(part==='launch')return launchStudy(host);
 if(part==='bill')return quoteDesk(host,'Field_equipment');
 if(part==='field')return fieldStudy(host);
 if(part==='land')return landStudy(host);
 if(part==='assets'){
  host.innerHTML=`<div class="paper"><h2>What could transfer from the Mini-Hab?</h2><p>The paper describes a proposed food module and future additions. No as-built capacity or donated value has been credited. Record serial, owner, location, condition, test date and release authority at the walkthrough.</p><div class="subnav">${download(loadout('Asset_audit'),'Audit CSV')}${outside('publications/ICES-2026-251/ASTRO-USA_Paper.pdf#page=7','ICES paper')}<a class="textlink" href="#plan/T04">Task T04</a></div></div>${missionTable(MISSION.Asset_audit_columns,MISSION.Asset_audit)}`;
  return;
 }
 if(part==='gaps'){
  const flags=ASTRO.links.filter(r=>r[10]==='Check direction');
  host.innerHTML=`<div class="paper"><h2>Five flow directions need a decision</h2><p>The interface register has 136 directions on 125 paths. All named owners and test results are open. Select a path to inspect the original arrow.</p><div class="subnav">${flags.map(r=>`<a class="outline" href="#systems/${r[1]}" title="${esc(r[11])}">${r[1]} · ${esc(r[4])} → ${r[1]==='V5'?'Fungi':r[1]==='676'?'treatment':'wastewater'}</a>`).join('')}</div></div>
   <div class="filters">${search('Search requirement, lead or block')}${select('realm',['Earth','Moon','Mars'],'All environments')}${download(loadout('Mission_requirements'),'CSV')}<span id="count"></span></div><div id="rList"></div>`;
  filters(()=>{
   const visible=MISSION.Mission_requirements.filter(r=>matches(r,el('filter').value)&&(!el('realm').value||r[2]==='All'||r[2].includes(el('realm').value)));
   el('count').textContent=visible.length+' of 35 requirements';
   el('rList').innerHTML=visible.length?`<div class="records">${visible.map(([id,title,realm,blocks,basis,evidence,lead,tasks,stages])=>`<details><summary><span class="code">${id}</span><span><b>${esc(title)}</b><small>${realm}  ·  ${esc(lead)}</small></span><span class="when">Stage ${stages.split(' ').join(' / ')}</span>${ico('ChevronDown',18)}</summary><div class="taskbody"><p>${esc(basis)}</p><h4>Evidence required</h4><p>${esc(evidence)}</p><div class="subnav">Blocks ${blocks} ${tasks.split(' ').map(t=>`<a class="code" href="#plan/${t}">${t}</a>`).join('')}</div></div></details>`).join('')}</div>`:empty();
  });return;
 }
 host.innerHTML=`<div class="pair"><div class="paper"><div class="eyeline">${tag('Six crew  /  Purdue')}<span class="badge">Study baseline</span></div><h2>Prove independence in stages</h2>
 <p>Start with an unoccupied test, independent campus services and a complete stored menu. Exercise research isolation and rescue before requesting an occupied trial. Advance from 14 to 30 to 90 days only after each review.</p>
 <div class="subnav" id="days">${[14,30,90].map(d=>`<button class="outline" data-day="${d}">${d} days</button>`).join('')}</div><div id="demand"></div><p class="foot">Reference crew totals before recovery. Allow separately for EVA, process loads, losses, reserves, other water uses and individual needs.</p></div>
 <aside class="paper"><img class="panelPic" src="views/interior/window-B.webp" alt="Pair of inset simulated lunar windows in the commons"><h2>Virtual windows</h2><p>Test a Moon scene, Mars scene and blank screen under comparable schedules. Keep daylight cues, real exterior images and emergency lighting independent. Review study consent, privacy and distress procedures before recruiting.</p><a href="#control/windows" class="primary wide">Try the TV scenes ${ico('ChevronRight')}</a></aside></div>
 <div class="note">${ico('Info')}<p>Earth uses opaque cylinders. Flight programs must resolve direct views under ${outside('https://standards.nasa.gov/standard/NASA/NASA-STD-3001_VOL_2','NASA-STD-3001 Vol. 2 §8.6.1')}. A display does not establish compliance. Check the separate <a class="textlink" href="#site/moon">Moon</a> and <a class="textlink" href="#site/mars">Mars</a> cases.</p></div>
 <h2 class="groupname">One day for three rotating pairs</h2>${missionTable(MISSION.Crew_day_columns,MISSION.Crew_day)}
 <div class="subnav">${download(loadout('Crew_day'),'Crew day')}${outside(lifeReport,'Life support study')}<a class="textlink" href="#mission/gaps">Review open requirements</a></div>
 <div class="paper"><h2>What counts as closure?</h2><p>Log starting and ending inventory, imported mass, local recovery, consumption, exports and losses for each stream. Record airlock pump-back, leakage and makeup by gas. Track fertilizer N, P and K apart from atmospheric nitrogen. Count only accepted food, water and recovered products. Record energy imports and backup hours. A falling reserve or unexplained residual keeps the claim open.</p></div>`;
 function demand(d){
  $$('[data-day]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.day)===d));
  el('demand').innerHTML='<dl class="readings">'+Field.demand(d).map((v,i)=>`<div><dt>${['Crew-days','Food planning allowance','3 + 3 menu example','O₂ consumed','CO₂ released','Hydration minimum','Hygiene minimum','Two staffed desks, 24 h'][i]}</dt><dd>${v.toLocaleString('en-US')} ${['','kcal','kcal','kg','kg','L','L','seat-h'][i]}</dd></div>`).join('')+'</dl>';
 }
 $$('[data-day]').forEach(b=>b.onclick=()=>demand(+b.dataset.day));demand(14);
}
function landStudy(host){
 const choices=(name,label,items)=>`<label>${label}<select name="${name}">${items.map(([v,n])=>`<option value="${v}" ${Field.base[name]===v?'selected':''}>${n}</option>`).join('')}</select></label>`;
 const amount=(name,label)=>`<label>${label}<input name="${name}" min="0" max="100000" type="number" value="${Field.base[name]}"></label>`;
 host.innerHTML=`<div class="landgrid"><form class="paper opts" id="study"><div class="eyeline"><h2>Site inputs</h2><button class="textlink" type="reset">Reset</button></div>
 ${choices('site','Primary plot',[[1977.64,'Original outline • 1,978 m²'],[Field.acre,'Usable estimate • 1 acre'],[Field.gross,'Gross grass • ~1.31 acres'],[2*Field.acre,'Alternative • 2 acres'],[4*Field.acre,'Alternative • 4 acres'],[6*Field.acre,'Alternative • 6 acres']])}
 ${choices('case','Canopy and lighting',[[0,'Partial • 129.43 m²'],[1,'Expanded • 561 m²']])}
 <div class="options2">${choices('decks','Building levels',[[1,'One'],[2,'Two']])}${choices('tiers','Rack tiers',[1,2,3,4].map(v=>[v,v]))}</div>
 ${choices('bays','Extra 2 m wall bays',[0,1,2,3,4].map(v=>[v,v+(v===1?' eligible bay':' eligible bays')]))}
 <label class="checkline"><input type="checkbox" name="wet"> Allow upper-level wet racks</label>
 ${amount('reserve','Yard, access and other reserves (m²)')}
 ${choices('roof','Roof panel area / projected roof',[[0,'None • ground service'],[25,'25% • test only'],[50,'50% • test only']])}
 ${amount('field','Additional solar parcel (m²)')}${amount('extra','Other electrical loads (kWh/day)')}
 ${choices('ratio','December proxy • kWp per daily kWh',[[.52,'0.52 • 34° tilt'],[.45,'0.45 • 67° tilt'],[.63,'0.63 • dim 2014, 67°']])}
 ${choices('gcr','Array panel area / ground area',[[.30,'0.30'],[.4,'0.40'],[.5,'0.50']])}</form>
 <div><section id="scaleCheck" class="paper"></section><section class="paper"><h2>Wall space and access</h2>
 <p>Reserve four optional 2 m bays across the commons, the clean operations corridor, research transition and clean stores. Use shallow removable cassettes with independent isolation. Keep cabins, hygiene, medical, doorways, work clearances, smoke paths, clean utilities and the rover link free. Remove bays that fail access or leak review.</p>
 <p>Use full-length racks in dedicated food cylinders. An isolated end cylinder houses the mycoponics study. Attach extra crop branches at accessible ends, retaining bypasses and independent escape routes. Check rack headroom and crop height before counting a fourth tier.</p></section></div></div>
 <div class="pair"><div class="paper"><h2>Where the acreage comes from</h2><div class="landpic"><svg viewBox="0 0 315 226"><path d="M10 31 L306 31" stroke="#737b84" stroke-dasharray="3 4" stroke-width="5"/><text x="22" y="23">Rail corridor</text><path d="M30 37 Q8 209 154 212 L300 212" fill="none" stroke="#dde1e5" stroke-width="14"/><rect x="191" y="105" width="111" height="57" rx="3" fill="#d5c49c"/><text x="227" y="137">ADM</text><g transform="translate(-264 -248) scale(.8)"><polygon points="${Field.plots.map(x=>x.join(',')).join(' ')}" fill="#d7e9de" stroke="#16775a" stroke-width="2"/></g><text x="71" y="116">~1.31 ac</text><text x="77" y="130">gross</text><path d="M225 179 h37.4" stroke="black" stroke-width="2"/><text x="229" y="192">20 m</text></svg></div>
 <p>Approximate grass boundary on Google Earth imagery dated July 14, 2023. The original rectangle covers 1,977.64 m². The team estimates 4,047 m² usable. Survey property, clearances, utilities, grade, flooding, soil and access before siting. Adjacent land is unconfirmed.</p><div class="subnav">${outside(measurePlot,'Open Google Earth')}<a href="#site" class="textlink">Original image</a></div></div>
 <div class="paper"><h2>Keep solar serviceable</h2><p>Prioritize ground-mounted rows with clear maintenance access beside the habitat. Consider accessible canopies before roof mounts. Require a proven cleaning method from grade or remote equipment, safe shutdown, roof load checks, drainage, snow and dust recovery. Assume no routine roof EVA.</p><p>Racks reduce floor demand while lit canopy stays constant. This average December comparison excludes batteries, distribution upgrades and heating unless entered as additional energy. Never use the Purdue proxy for a lunar night or a Martian dust event.</p>${outside(briefing+'#page=3','Equations and sources')}</div></div>`;
 const form=el('study');
 function paint(){
  const s=Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,k==='wet'?true:Math.min(100000,Math.max(0,Number(v)||0))]));
  const a=Field.estimate(s),r=a.s;
  const diff=Field.estimate({...s,tiers:1,decks:1}).footprint-a.footprint;
  const data=[['Active canopy',num(a.canopy)+' m²'],['Wall contribution',num(a.wall)+' m²'],['Installed canopy capacity',num(a.capacity)+' m²'],['Core / crops / fungi',a.core+' / '+a.farm+' / 1'],['Cylinders on grade / above',a.ground+' / '+(a.count-a.ground)],['Projected footprint with lock and hub',num(a.footprint)+' m²'],['Saved vs. single level and tier',num(diff)+' m²'],['Remaining primary PV land',num(a.onSite)+' m²'],['Roof panel face area',num(a.roofArea)+' m²'],['Ground array land required',num(a.need)+' m²'],['Total area incl. reserves',num(a.area)+' m²'],['Combined nameplate space',num(a.available)+' kWp'],['Target for entered loads',num(a.gen)+' kWp']];
  el('scaleCheck').innerHTML=`<div class="eyeline">${tag('December  /  Earth only')}<span class="statusTag">SCREENING</span></div><h2>${a.buildingGap?num(a.buildingGap)+' m² short on the primary plot':a.short?num(a.short)+' m² of extra solar land needed':'Area passes the arithmetic check'}</h2><p>${a.farm} crop cylinders at ${num(a.cell)} m² each, plus usable wall bays. Includes a separate hub, airlock and isolated mycoponics cylinder. Verify the full geometry in the layout study.</p>
   <div class="surfaceBar"><b>${num(a.covered)}% of required PV capacity fits</b><div><i style="width:${a.covered}%"></i></div><small>Crop lamps ${num(a.lights)} kWh/day + other loads ${num(r.extra)} kWh/day</small></div>
   <dl class="readings">${data.map(([l,v])=>`<div><dt>${l}</dt><dd>${v}</dd></div>`).join('')}</dl>
   <div class="note"><p>${r.extra===0?'Lamp-only case. ':''}${r.roof?'Roof access and weight unresolved. ':''}${r.wet?'Upper wet modules require load and drainage tests. ':''}Area alone cannot establish fit. Connectors, stairs, maintenance, shadows, service corridors and setbacks still need a scaled layout.</p></div>
   <div class="subnav"><a href="#mission/field" class="textlink">Inspect module assumptions</a><a href="#plan/T11" class="textlink">Site verification</a></div>`;
 }
 form.oninput=paint;form.onreset=()=>requestAnimationFrame(paint);form.onsubmit=e=>e.preventDefault();paint();
}

function fieldStudy(host){
 const systems=[
 ['Cylinders','Destiny-scale modules','NASA lists a length of 8.5 m and a diameter of 4.3 m for Destiny. Use those exterior dimensions as a reference. For space planning, test a 7.2 × 3.2 m deck, then reserve 30% for walls and circulation. The proposed windowless arrangement has no inherited flight rating.','Check deck width inside insulation, headroom above each rack, service access, packed mass, payload guide, landing and deployment loads. Price the frame, envelope and services separately.','https://www.nasa.gov/international-space-station/destiny-laboratory-module/','NASA • Destiny'],
 ['Airlock','Two compartments and a rover link','Use a Quest-scale envelope of about 5.49 × 3.99 m. Separate suit preparation from the return vestibule. At the module end, test a retractable transfer passage to a parked cabin using UND’s docking tunnel as precedent. The analog stays at room pressure.','Demonstrate an occupied route only after empty checks, independent emergency escape and accessible rescue. Require the vehicle stationary and immobilized during transfer. A separate interlock study must preserve egress during power loss.','https://www.nasa.gov/international-space-station/quest-airlock/','NASA • Quest'],
 ['Suit','Two-person analog EVA kit','Study range of motion, hand dexterity, time to don, communications and visibility with open, nonpressurized mock garments. UND’s NDX-2 and suitport inform the access study. A working pressure suit would be a separate life-support project.','Smith lists $3,800–7,500 per training suit. Two units give a $7,600–15,000 comparison before fit, support and maintenance. These products differ from the proposed mock garments. Obtain a configuration-specific quote.','https://aero.und.edu/space/human-spaceflight-lab/projects/ndx-2.html','UND • NDX-2'],
 ['Rover','Separate docking from driving','Test a stationary cabin and transfer sleeve before evaluating a two-person electric mobility platform. Keep attachment, loading, visibility, battery management and recovery separate from cabin fit trials.','The 2027 Polaris RANGER XP Kinetic listing provides a $37,499 vehicle reference plus $1,195 destination, or $38,694 before other fees. This excludes the cabin, dock, instrumentation and integration. No host vehicle has been selected.','https://aero.und.edu/space/_files/docs/human-spaceflight-laboratory-brochure.pdf#page=11','UND • ILMAH rover'],
 ['Yard','Two-axis tracking yard','The proposed 50 × 60 m crew yard includes a 15 × 10 m test area for a separately supported system. Keep the 110 × 120 m rover course separate. A bridge follows one horizontal axis, a trolley follows the other and a separate vertical system would offset weight. SAM tested a single-axis trolley. NASA ARGOS informs the proposed additional motion.','Treat as a specialist procurement. A 2024 VA gait-support award of about $277,500 is a different clinical system. No reliable installed price for this yard is available. Require independent safety and rescue systems, surrogate trials and formal approval before human suspension.','https://technology.nasa.gov/patent/MSC-TOPS-60','NASA • ARGOS']
 ];
 host.innerHTML=`<div id="choices" class="subnav">${systems.map(([tab],i)=>`<button class="outline" data-show="${i}">${tab}</button>`).join('')}</div><div id="fieldPane"></div><div class="note">${ico('Info')}<p>Concept models only. No fabrication, operational pressure, driving or suspension authorization. The supplier figures compare separate items. Adding them would misstate the project budget.</p></div>`;
 const node=el('fieldPane');
 function section(i){
  const [key,title,aim,evidence,link,ref]=systems[i];
  $$('[data-show]').forEach(b=>b.setAttribute('aria-pressed',i===Number(b.dataset.show)));
  const slider=(name,caption,min,max,value)=>`<label class="shift">${caption}<input type="range" min="${min}" max="${max}" value="${value}" id="${name}"></label>`;
  node.innerHTML=`<div class="pair"><div class="paper illustration"><div class="eyeline">${tag('Drawing  0'+(i+1)+'   /   Concept')}<span class="mono">ASTRO-USA</span></div><div id="proto"></div>
    ${[slider('s1','Rack tiers',1,4,3),slider('s1','Parked passage extension • illustration only',0,100,60),slider('s1','Arm mobility study',0,75,22),slider('s1','Simulated state of charge',0,100,68),slider('s1','X travel • illustrative position',0,100,50)+slider('s2','Y travel • illustrative position',0,100,38)+'<label class="shift">Target environment<select id="planet"><option>Moon</option><option>Mars</option><option>Earth</option></select></label>'][i]}<p id="caption"></p></div>
   <aside class="paper"><h2>${title}</h2><p>${aim}</p><p>${evidence}</p><div class="subnav">${outside(link,ref)}${['',outside('https://aero.und.edu/space/_files/docs/human-spaceflight-laboratory-brochure.pdf#page=11','UND • tunnel'),outside('https://smithexplorationgarments.com/extravehicular-activity-space-training-suit','Suit price'),outside('https://www.polaris.com/en-us/off-road/ranger/models/ranger-xp-kinetic/','Vehicle listing'),outside('https://moonandmars.space/2023/12/10/test-of-the-reduced-gravity-simulator-trolley/','SAM • track')+outside('https://www.federalcompass.com/fed-contract-award/36C25524P0508','VA comparator')][i]}</div><a class="primary wide" href="#mission/bill">Inspect equipment and costs</a></aside></div>`;
  function draw(){
   const s=Number(el('s1').value),t=Number(el('s2')?.value||0),p=el('planet')?.value;
   const dark='#203649',mid='#a1b7c4',yellow='#ffc341',fog='#eff4f7',green='#49ae89';
   const box=(x,y,w,h,c=fog,r=4)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${c}" stroke="${dark}" stroke-width="2"/>`;
   const mark=(x,y,title,c=dark)=>`<text x="${x}" y="${y}" text-anchor="middle" fill="${c}" font-size="15" font-family="Mono, monospace">${title}</text>`;
   const circle=(x,y,r,c)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${dark}" stroke-width="2"/>`;
   const line=(x,y,u,v,c=dark,n=2)=>`<path d="M${x} ${y}L${u} ${v}" stroke="${c}" fill="none" stroke-width="${n}"/>`;
   const many=(n,fn)=>Array.from({length:n},(_,j)=>fn(j)).join('');
   let art='',note='';
   if(!i){
    art=box(60,57,490,244,fog,69)+box(89,85,432,186,'white',12)+line(61,38,549,38)+line(61,30,61,48)+line(549,30,549,48)+mark(305,27,'8.5 m')+mark(305,329,'Ø 4.3 m   /   exterior envelope')+mark(305,184,'Working aisle')+box(40,144,49,72,mid)+box(521,144,49,72,mid);
    for(let y of [94,224])art+=box(124,y,362,36,green)+many(12,j=>circle(140+30*j,y+18,9,'#cbf3ba'));
    note=`Two 6 m runs × 0.60 m depth × ${s} tiers = ${(7.2*s).toFixed(1)} m² of lit canopy per dedicated cylinder. Usable area must be measured after mechanical and aisle review.`;
   }else if(i===1){
    const l=22+s*1.24;
    art=box(25,78,285,185,fog,32)+box(42,99,137,142,'white')+box(190,99,100,142,mid)+box(18,140,16,60,yellow)+box(177,140,15,60,yellow)+box(291,140,18,60,yellow)+mark(110,163,'Equipment')+mark(111,182,'lock')+mark(241,163,'Crew')+mark(241,182,'lock')+box(310,135,l,72,mid)+many(11,j=>line(311+j*l/11,136,311+j*l/11,206))+box(311+l,107,117,123,dark,22)+mark(369+l,165,'Parked',fog)+mark(369+l,184,'cabin',fog)+line(240,241,240,300)+mark(240,318,'Independent exit')+mark(168,58,'Quest reference')+mark(310+l*.5,118,'Sleeve');
    note=`${s}% of illustrative travel. A removable weather sleeve must have independent walkway support. Crew escape must remain available if the rover link fails.`;
   }else if(i===2){
    art=box(253,83,112,140,mid,24)+circle(309,66,43,'white')+box(272,46,74,42,dark,20)+line(284,55,320,55,'white',4)+box(261,115,96,90,'white',19)+box(275,133,68,37,dark)+mark(308,157,'EVA 01',yellow);
    for(const a of [-1,1]){
     const x=309+a*60,z=309+a*27;
     art+=`<g transform="rotate(${-a*s} ${x} 127)">`+box(x-17,108,34,109,'white',16)+box(x-19,151,38,18,mid)+box(x-19,200,38,17,yellow)+circle(x,227,16,dark)+'</g>'+box(z-22,207,43,94,'white',18)+box(z-22,250,43,18,mid)+box(z-25,294,50,24,dark);
    }
    art+=mark(110,48,'Open face')+line(161,45,270,53)+mark(500,88,'Mock pack')+line(456,84,364,96);
    note='Poses illustrate clearance questions only. Assess reach, comfort, heat and visibility with approved mock-up trials. No breathing or pressure function.';
   }else if(i===3){
    art=box(82,164,468,93,mid,25)+box(165,62,282,129,'white',37)+box(184,81,120,94,dark,18)+box(317,81,113,94,fog,19)+box(329,109,10,36,yellow)+box(94,178,447,19,yellow)+box(31,212,70,23,dark)+box(190,32,152,20,mid)+box(191,33,1+1.48*s,18,green)+mark(390,48,s+'%');
    for(let x of [166,457])art+=circle(x,252,55,dark)+circle(x,252,33,fog)+circle(x,252,19,mid)+many(6,n=>circle(x+25*Math.cos(n*1.0472),252+25*Math.sin(n*1.0472),3,dark));
    art+=line(40,309,576,309)+mark(312,284,'Mock cabin');
    note='Illustrative charge only. Establish range with measured terrain, payload, thermal loads and a recovery reserve. The vehicle and cabin are separate study articles.';
   }else{
    const x=110+3.86*s,y=69+2*t;
    art=box(64,36,480,277,'#ebddca')+many(8,j=>line(105+57*j,55,105+57*j,295,'#cfbeaa',1))+many(5,j=>line(78,69+50*j,531,69+50*j,'#cfbeaa',1))+box(74,49,460,12,dark)+box(74,282,460,12,dark)+box(x-13,43,26,257,mid)+box(x-18,y-17,36,34,yellow)+circle(x,y,9,dark)+mark(303,24,'X   /   bridge travel')+mark(306,335,'15 × 10 m test cell')+`<text transform="translate(48 255) rotate(-90)" fill="${dark}" font-size="15">Y   /   trolley travel</text>`;
    const g={Moon:1/6,Mars:.38,Earth:1}[p];
    note=`${p} • Ideal apparent weight ${(100*g).toFixed(1)}% of Earth weight. Ideal upward fraction ${(100*(1-g)).toFixed(1)}%. Inertia remains unchanged. X and Y follow position. Z provides vertical assistance. These fractions are not equipment settings.`;
   }
   el('proto').innerHTML=`<svg viewBox="0 0 615 350" role="img" aria-label="${title} concept">${art}</svg>`;el('caption').textContent=note;
  }
  $$('input,select',node).forEach(b=>b.oninput=draw);draw();
 }
 $$('[data-show]').forEach(b=>b.onclick=()=>section(+b.dataset.show));section(0)
}
