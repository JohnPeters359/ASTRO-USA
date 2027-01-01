'use strict';
const $ = (q, p=document) => p.querySelector(q);
const $$ = (q, p=document) => Array.from(p.querySelectorAll(q));
const el = id => document.getElementById(id);
const main = el("main"), dialog = el("dialog");
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const num = n => n.toLocaleString('en-US',{maximumFractionDigits:1});
const money = n => n.toLocaleString('en-US',{style:'currency',currency:'USD',maximumFractionDigits:0});
function ico(k,size=19,stroke=1.75) {
  if(!ICONS[k]) throw Error('Missing icon '+k);
  return '<svg class="i" width="'+size+'" height="'+size+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="'+stroke+'" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+ICONS[k]+'</svg>';
}
const chartPath="systems/flowchart/ASTRO-USA_Interactive.html";
const actionCSV="primary-habitat/worklists/01_Team_Actions.csv";
const interfaceCSV="primary-habitat/worklists/02_Interface_Register.csv";
const baseGit="https://github.com/JohnPeters359/ASTRO-USA";
const outside=(path,label,cls="textlink")=>'<a class="'+cls+'" href="'+path+'" target="_blank" rel="noreferrer">'+label+'</a>';
const download=(path,label,cls="outline")=>'<a href="'+path+'" class="'+cls+'" download>'+ico("Download",17)+label+'</a>';
const tag = s => '<span class="overline">'+s+'</span>';
const strip = str => String(str).toLowerCase().replaceAll("₂","2").replaceAll("™","").trim();
const matches = (row,query) => strip(row.join(" ")).includes(strip(query));
const unique = values => [...new Set(values)];
const opts = (list,all) => '<option value="">'+esc(all)+'</option>'+list.map(x=>'<option>'+esc(x)+'</option>').join('');
function toolbar(title,sub,extra,kicker="Purdue SEARCH"){
 return '<div class="titlebar"><div>'+tag(kicker)+'<h1>'+title+'</h1>'+(sub?'<p>'+sub+'</p>':'')+'</div><div class="actions">'+extra+'</div></div>';
}
const search = text => '<label class="search">'+ico('Search',18)+'<input aria-label="'+text+'" id="filter" type="search" placeholder="'+text+'"></label>';
const select = (id,options,label)=>'<label class="select"><select id="'+id+'" aria-label="'+label+'">'+opts(options,label)+'</select>'+ico('ChevronDown',15)+'</label>';
const empty=()=>'<div class="empty">'+ico('Search',24)+'<strong>No matches</strong><p>Try a shorter search or change the filter.</p><button class="outline" id="clear">Clear filters</button></div>';
function filters(draw){
 const inputs=$$('.filters input,.filters select');
 function update(){
   draw();const clear=el('clear');
   if(clear)clear.onclick=()=>{inputs.forEach(x=>x.value='');update()};
 }
 inputs.forEach(x=>x.oninput=update);update();
}
let clean=()=>{};
function pop(title,body){
 dialog.innerHTML='<div class="dialogtop"><h2 id="modalname">'+title+'</h2><button class="tool" aria-label="Close" id="close">'+ico("X")+'</button></div><div class="dialogbody">'+body+'</div>';
 dialog.setAttribute('aria-labelledby','modalname');el('close').onclick=()=>dialog.close();
 if(!dialog.open)dialog.showModal();
}
dialog.addEventListener('click',ev=>{if(ev.target===dialog && (ev.clientX<dialog.getBoundingClientRect().left || ev.clientX>dialog.getBoundingClientRect().right || ev.clientY<dialog.getBoundingClientRect().top || ev.clientY>dialog.getBoundingClientRect().bottom))dialog.close()});
function systems(){
 const key=location.hash.split("/")[1], list=key==="register",path=key&&ASTRO.links.some(r=>r[1]===key)?key:null;
 main.innerHTML='<div class="systems"><div class="sysrow"><h1>Habitat systems</h1><a class="textlink" href="#habitat/food">Six-person air balance →</a><div class="seg"><a href="#systems" '+(!list?'aria-current="page"':'')+'>'+ico("Network",17)+'Flowchart</a><a href="#systems/register" '+(list?'aria-current="page"':'')+'>'+ico('Table2',16)+'Interfaces</a></div>'+
 (list?download(interfaceCSV,'Register'):outside(chartPath,ico('Expand',16)+'Open chart','outline'))+'</div>'+
 (list?'<div class="sheet" id="register"><div class="note">'+ico("Info")+'<p>125 paths carry 136 directions. Check the five flagged flow directions, including V5 at Fungi, before using this conceptual drawing for mass balances.</p></div><div class="filters">'+search('Find a path, block or team')+select("resource",unique(ASTRO.links.map(r=>r[2])),"All flows")+'<span id="count"></span></div><div id="hits"></div></div>':
 '<iframe title="ASTRO-USA original interactive flowchart" id="mapframe" src="'+chartPath+'"></iframe>')+'</div>';
 if(!list){
    if(path) el('mapframe').onload=()=>{try{const w=el('mapframe').contentWindow;if(w&&typeof w.select==='function')w.select("link",path)}catch{ /* Downloads may be isolated by local file policies. */ }};
    return;
 }
 filters(()=>{
  const rows=ASTRO.links.filter(r=>(!el("resource").value||r[2]===el("resource").value)&&matches(r,el("filter").value));
  el("count").textContent=rows.length+' of 136 directions';
  el("hits").innerHTML=rows.length?'<div class="tabular"><table><thead><tr><th>Path</th><th>Flow</th><th>Source</th><th>Destination</th><th>Review</th></tr></thead><tbody>'+rows.map(r=>'<tr><td><a class="code" href="#systems/'+r[1]+'" title="Trace on drawing">'+esc(r[1])+'</a></td><td><strong>'+esc(r[2])+'</strong></td><td>'+esc(r[4])+'<small>'+esc(r[3])+' · '+esc(r[5])+'</small></td><td>'+esc(r[7])+'<small>'+esc(r[6])+' · '+esc(r[8])+'</small></td><td><span class="badge '+(/check|verify|review/i.test(r[10])?'gold':'')+'">'+esc(r[10])+'</span></td></tr>').join('')+'</tbody></table></div>':empty();
 });
}

function habitat(){foodPage(location.hash.split('/')[2])}
function site(){location.replace('#site')}
function costs(){
 const part=location.hash.split('/')[1]||'';
 if(part==='requests'){
  main.innerHTML=`<div class="sheet brief30">${toolbar('Quote requests','Zucrow uses three shared study requests and 27 freestanding requests. Original IDs stay linked to the capital and annual estimates.',download('primary-habitat/worklists/03_Cost_Requests.csv','Quote sheet'))}${Capital24.tabs(part)}<div class="filters">${search('Search scope or lead')}${select('period',unique(ASTRO.quotes.map(r=>r[2])),'All periods')}<span id="count"></span></div><div id="hits"></div></div>`;
  filters(()=>{const rows=ASTRO.quotes.filter(r=>matches(r,el('filter').value)&&(!el('period').value||r[2]===el('period').value));el('count').textContent=rows.length+' of '+ASTRO.quotes.length;el('hits').innerHTML=rows.length?missionTable(['Request','Scope','Period','Category','Lead','Cost basis','Status'],rows):empty()});return;
 }
 if(part==='funding')return Funding26.show();
 if(part==='operating')return Operating25.show();
 return Capital24.show(['cover','ledger','basis'].includes(part)?part:'');
}
const queue=[
 [
  "Project overview",
  "Open the guided tour or choose a design area. The model links the six-person mission to the equipment and records behind it.",
  []
 ],
 [
  "Mission basis",
  "Review crew loads, research goals, open requirements and evidence for reuse of existing assets.",
  [
   1,
   2,
   4,
   10
  ]
 ],
 [
  "Zucrow site constraints",
  "Check the hypothetical 28.27-acre Zucrow plot against field measurements, land permission and responder access.",
  [
   3,
   11
  ]
 ],
 [
  "Launch packaging and deployment",
  "Test the reinforced shell dimensions and mass against the study envelopes. Add equipment and handling mass before evaluating transfer and landing.",
  [
   5,
   12,
   13,
   20
  ]
 ],
 [
  "Habitat layout and expansion",
  "Review the single-deck core, three farm wings and fourth connector for the rover. Check clearances before proposing extensions.",
  [
   5,
   20
  ]
 ],
 [
  "Habitat CAD assembly",
  "Inspect fitted M23 rooms, tunnels, the north airlock, enclosed rover connector, EVA ramp and the independent level cover.",
  [
   5,
   12
  ]
 ],
 [
  "Crew bays and passages",
  "Check the three shared cabins, internal clearances and emergency paths against a physical mock-up.",
  [
   7,
   8,
   13,
   15
  ]
 ],
 [
  "Sensors and cameras",
  "Review proposed instrument mounts, coverage and costs for the habitat, yard and detached Mission Control building.",
  [
   6,
   21,
   23,
   24,
   26,
   28
  ]
 ],
 [
  "Controls and operator interface",
  "Exercise the simulated operator and crew consoles, including alarm paths and equipment failures.",
  [
   6,
   24
  ]
 ],
 [
  "Hydroponic towers",
  "Inspect rack placement, farm equipment and the water and power assumptions for 66 bays.",
  [
   28
  ]
 ],
 [
  "Food production and research",
  "Test six-person diet and gas estimates, reserves, inspection and separation of research from crew meals.",
  [
   27,
   28
  ]
 ],
 [
  "Water services",
  "Trace farm, potable and technical water through all three wings. Review storage, recovery and supply shortfalls.",
  [
   26
  ]
 ],
 [
  "Waste and resource recovery",
  "Compare storage losses, nutrient exports, collection, recovery power and interruption cases.",
  [
   26,
   27
  ]
 ],
 [
  "Ventilation and air management",
  "Follow two air routes per bay and compare staggered harvests, humidity loads and independent air support.",
  [
   23
  ]
 ],
 [
  "Heating and thermal model",
  "Evaluate weather and cover cases. Reconcile the thermal reference with the P11 airflow corrections before procurement.",
  [
   18,
   21,
   23
  ]
 ],
 [
  "Electrical loads and distribution",
  "Inspect 27 electrical cases and 12 distribution panels. Check critical demand, transitions and the current upper array separately.",
  [
   21,
   23
  ]
 ],
 [
  "Solar farm design",
  "Inspect 4,256 panels at each ground field, the 1,530-panel upper array on covered cases and the P11 dust sweep mechanisms.",
  [
   3,
   11,
   21
  ]
 ],
 [
  "Battery sizing and backup",
  "Check seasonal charge, converter limits and backup needs across nine layouts. Keep both protected trains and the wet shutdown reserve separate from the working battery.",
  [
   21,
   23,
   24
  ]
 ],
 [
  "Structural study (FEA)",
  "P11 adds 751 uninterrupted rings and 170 mm closures. Review 1,452 shell cases with overburden, panels, upper brush drives and support movement. Corner loads, supports, joints and pressure qualification remain open.",
  [
   13,
   14,
   16,
   17,
   18,
   19
  ]
 ],
 [
  "Airflow study (CFD)",
  "The connected model covers 269 zones in 73 frame cases and 8 CFD runs. The room study adds 52 runs and six extra failure checks. It covers P11 chambers, two crop layouts, crew spaces and the hub. Review circulation, heat, CO₂, moisture, mesh sensitivity and fan loss. The outer chamber replaces the 20.09 m³ proxy with 24.84 m³ before loose equipment. Validate flow planes, measured sources and fan performance before occupancy.",
  [
   23
  ]
 ],
 [
  "Six-person habitat optimization and integrated mission simulator",
  "Compare 459 cases over 14, 30 and 90 days. Review gas losses, menu timing, water and waste, backup power, exercise and failures. The existing seven foods need three 22-bay wings to preserve the menu after a bay loss and keep all seven crops in each wing. Nutrition and independent backup remain open.",
  [
   2,
   21,
   23,
   26,
   28
  ]
 ],
 [
  "Crew operations and safety",
  "Trace single blockages from all 82 rooms. Two pairs of proposed ramps overlap and discharge remains open. Review six-person routines, crew and ground duties, lighting, rescue, rover transfer and uninterrupted read-only access to simulated cameras on a working link.",
  [
   8,
   15,
   22,
   25,
   34
  ]
 ],
 [
  "Master materials and supplies bill",
  "Check the M23 habitat, site and explorable Mission Control CAD. Review 443 bill lines, 82 room uses, air backup capacity, instrument positions and unresolved quotation scopes. Recheck geometry and unqualified service envelopes before fabrication.",
  [
   4,
   16,
   17,
   18,
   19,
   29
  ]
 ],
 [
  "Capital budget and labor comparison",
  "Compare full paid labor and supervised student preparation across three cover depths. Review earthwork, supports, drainage, battery sizing, thermal costs, professional hours, equipment gifts and risk against the M23 bill.",
  [
   9,
   29
  ]
 ],
 [
  "Operating budget",
  "Estimate annual and mission expenses, replacement cycles and staffing in both labor cases.",
  [
   30
  ]
 ],
 [
  "Funding and delivery schedule",
  "Review 15 work packages for Zucrow, the first 90 days, project and operating funding, quote gaps, major dependencies and decisions if support falls short.",
  [
   1,
   10,
   31,
   32
  ]
 ],
 [
  "Builder handover and Zucrow verification",
  "Use the existing Zucrow design only. This preferred 28.27-acre plot is hypothetical and has not been confirmed or secured. Reconcile builder drawings with the single-level 130 × 121.24 m ZR7 assembly on the 148 × 132 m study pad, three 22-bay wings, rover and EVA access, separate yards, rover track, detached Mission Control, PV1, PV2 and the upper array when covered. Check cover loads, winter power and storage against the current design. Document survey needs, access, easements, setbacks, grade, soils, groundwater, drainage, utility capacity and airport and research compatibility. Identify approvals, professional reviews, physical tests and operating evidence still needed for occupancy and self-sufficiency. No additional site search or ranking.",
  [
   10,
   14,
   33,
   34,
   35
  ]
 ],
 [
  "Interactive training and mastery checks",
  "The Training tab has separate tracks for habitat crew, Mission Control operators and SEARCH students. Each uses only multiple-choice questions, with explanations, project references and retries for missed decisions. Show mastery across five topics to unlock a four-part mission scenario. Export your progress by topic. Practical demonstrations and sign-offs remain separate.",
  [
   1,
   24,
   33,
   34
  ]
 ],
 [
  "Playable habitat and drivable rover",
  "Explore the proposed Zucrow site on foot, enter Mission Control from the crew yard or visit any of 82 rooms. Walk up and down either cover depth or use Jump to hop. Switch between Earth, Moon and Mars to change the ground, rover course, yard and entire mound together. Board the rover at the north port. Explore open ground inside the fence or enable course assist for laps. The preferred plot has not been confirmed or secured.",
  [
   1,
   8,
   20,
   30
  ]
 ],
 [
  "Guided tour and final website audit",
  "The guided tour connects the current design, interactive checks, training and documents. The download index and STEP register support the release audit.",
  [
   1,
   8,
   9,
   10,
   20,
   30,
   34
  ]
 ]
];
const reviewed=30;
const tid=n=>'T'+String(n).padStart(2,'0');
const taskTags=arr=>arr.map(n=>'<a class="code" href="#plan/'+tid(n)+'">'+tid(n)+'</a>').join(' ');
function plan(){
 const sub=location.hash.split('/')[1], roadmap=sub==='queue';
 const destinations='overview mission site mission/launch mission/expansion habitat habitat/assembly/quarters control/instruments control habitat/food/campus habitat/food habitat/water habitat/waste habitat/air habitat/thermal habitat/electrical habitat/solar habitat/battery habitat/structure habitat/whole habitat/sim habitat/operations habitat/materials costs costs/operating costs/funding site/handover training game tour'.split(' ');
 main.innerHTML='<div class="sheet">'+toolbar("Work plan",'The 30 design reviews and the 35 team actions track different work. Site permission, physical trials and engineering sign-off remain open.',`<div class="seg"><a href="#site/handover">Handover</a><a href="#plan" ${roadmap?'':'aria-current="page"'}>Team actions</a><a href="#plan/queue" ${roadmap?'aria-current="page"':''}>Review stages</a></div>`)+
 (roadmap?`<div class="note"><div class="bigcount">${reviewed} / ${queue.length}</div><p>Design reviews published. See the handover for remaining decisions.</p></div><div class="records">${queue.map(([name,detail,t],i)=>`<article class="qrow"><span class="mono">${String(i+1).padStart(2,'0')}</span><div><h3><a href="#${destinations[i]}">${esc(name)} ↗</a></h3><p>${esc(detail)}</p></div><div>${taskTags(t)}${i===27?'<a class="code" href="#training/build">Student track</a>':''}</div></article>`).join('')}</div>`:
 '<div class="filters">'+search("Find a task or lead")+select("phase",unique(ASTRO.tasks.map(r=>r[2])),"All phases")+'<a class="outline" href="#site/handover/reviews">Evidence register</a>'+download(actionCSV,'CSV')+'<span id="count"></span></div><div id="hits"></div>')+'</div>';
 if(roadmap)return;
 filters(()=>{
   const rows=ASTRO.tasks.filter(r=>matches(r,el('filter').value)&&(!el('phase').value||el('phase').value===r[2]));
   el('count').textContent=rows.length+' of 35 actions';
   el('hits').innerHTML=rows.length?'<div class="records">'+rows.map(([id,t,p,when,lead,scope,action,pre,proof,block])=>
     '<details id="'+id+'"><summary><span class="code">'+id+'</span><span><b>'+esc(t)+'</b><small>'+esc(lead)+'</small></span><span class="when">'+esc(when||p)+'</span>'+ico('ChevronDown',18)+'</summary><div class="taskbody"><p>'+esc(action)+'</p><dl>'+[['Phase',p],['Prerequisites',pre||'None listed'],['Evidence',proof],['Blocker',block]].filter(x=>x[1]).map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+esc(v)+'</dd></div>').join('')+'</dl></div></details>').join('')+'</div>':empty();
 });
 if(sub&&/^T[0-9]{2}$/.test(sub)&&el(sub)){
   el(sub).open=true;el(sub).scrollIntoView({block:"center"});$('summary',el(sub)).focus({preventScroll:true});
 }
}
function library(){
 const names={publications:'Research sources · conference', 'moon-base-challenge':'Research sources · challenge',galley:'Crew cookbook',handover:'Zucrow handover',reinforce:'P11 structure and brushes',flow:'Airflow and CFD',materials:'M23 CAD and materials',downloads:'Flowchart package',power:'Electrical and cover',worklists:'Team records',structure:'Lunar night',systems:'System diagrams'};
 const rows=FILES30.map(([path,n])=>{
   const p=path.split('/'),k=p[0]==='primary-habitat'?p[1]:p[0],file=p.at(-1);
   return [path,n,/\/(CFD-ports|Farm-loads|P09-rooms|P09-placements|Zone-loads)\.csv$/.test(path)?'CFD input records':names[k]||k[0].toUpperCase()+k.slice(1),file.split('.').at(-1).toUpperCase(),file];
 });
 main.innerHTML=`<div class="sheet lib30">${toolbar('Project library','The conference and challenge collections preserve the original research. Use the M23 drawings and Zucrow handover for the current layout. Engineering reports preserve the assumptions for each calculation. CFD input records preserve the exact solver sources. For current totals use the integrated handover.', '<a class="outline" href="#habitat/files">CAD packages</a>'+outside('primary-habitat/handover/ASTRO-USA_Handover27.pdf','Handover PDF','primary'))}
 <div class="filters">${search('Search filenames or subjects')}${select('collection',unique(rows.map(r=>r[2])).sort(),'All collections')}${select('format',unique(rows.map(r=>r[3])).sort(),'All formats')}<span id="count"></span>${download('SHA256SUMS','File checksums')}</div><div id="hits"></div></div>`;
 filters(()=>{
   const hit=rows.filter(r=>matches(r,el('filter').value)&&(!el('collection').value||el('collection').value===r[2])&&(!el('format').value||el('format').value===r[3]));
   el('count').textContent=hit.length+' of '+rows.length+' files';
   el('hits').innerHTML=hit.length?`<div class="records">${hit.map(([p,n,cat,fmt,file])=>`<div class="doc30"><span class="code">${esc(fmt)}</span><div><b>${esc(file)}</b><small>${esc(cat)} · ${n>=1048576?num(n/1048576)+' MB':Math.ceil(n/1024)+' KB'}</small></div>${['PDF','PNG','WEBP','HTML','SVG','JPG'].includes(fmt)?outside(encodeURI(p),'Open','textlink'):'<span></span>'}${download(encodeURI(p),'Save')}</div>`).join('')}</div>`:empty();
 });
}

const routes={overview:Overview30.show,game:Game29.show,training:Training28.show,habitat,mission,control,systems,site,costs,plan,library};
const titles={overview:"Project overview",game:"Explore Zucrow",training:"Mission training",mission:"Mission design",control:"Mission Control",habitat:"Habitat explorer",systems:"Habitat systems",site:"Zucrow site",costs:"Cost planning",plan:"Work plan",library:"Project library"};
function mobile(open){el('mast').classList.toggle('show',open);el('toggle').setAttribute('aria-expanded',String(open));el('toggle').innerHTML=ico(open?'X':'Menu',22)}
el('toggle').onclick=()=>mobile(!el('mast').classList.contains('show'));
function render(){
 const address=Tour30.canonical(location.hash);
 if(address!==location.hash)history.replaceState(null,'',address);
 const page=location.hash.slice(1).split('/')[0];
 if(page==="main"){main.focus();return}
 const use=Object.hasOwn(routes,page)?page:'overview';
 clean();clean=()=>{};mobile(false);dialog.close();
 document.title='ASTRO-USA · '+titles[use];window.scrollTo({left:0,top:0});
 $$('#nav a').forEach(a=>a.hash==='#'+use?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
 main.className='page-'+use;
 if(!ZR7.handle())routes[use]();
 Tour30.sync();
}
document.addEventListener('click',e=>{if(e.target.closest('#nav a'))mobile(false)});
$('.skip').addEventListener('click',e=>{e.preventDefault();main.focus()});
window.addEventListener('hashchange',render);
Tour30.init();
render();
