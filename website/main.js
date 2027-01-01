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
const workPDF="primary-habitat/ASTRO-USA_Primary_Habitat_Work_Plan.pdf";
const chartPath="systems/flowchart/ASTRO-USA_Interactive.html";
const actionCSV="primary-habitat/worklists/01_Team_Actions.csv";
const interfaceCSV="primary-habitat/worklists/02_Interface_Register.csv";
const quotesCSV="primary-habitat/worklists/03_Cost_Requests.csv";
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
const zones={
  A:{title:"Crew quarters",icon:"BedDouble",area:460,copy:"Six crew share three two-person modules at Zucrow. CQ-03 joins U-A3 and U-A4. Test the windowless sleep spaces with the displays off.",rooms:[["Six berths in three rooms",300,"Original program allowance of 50 ft² per person. See the P03 assembly for the actual deck layout."],["Hygiene and laundry",160,"Separate toilets, shower and laundry to allow simultaneous use."]],tasks:[2,22,25]},
  B:{title:"Shared spaces",icon:"Sofa",area:540,copy:"The crew eats, exercises, works and runs mission briefings here.",rooms:[["Galley and lounge",240,"Seat all six. Test food preparation, cleanup and briefings."],["Medical and exercise",180,"Check stretcher turns with exercise equipment deployed."],["Mission operations",120,"Allow workstations, communications and a private call area."]],tasks:[2,24,25]},
  C:{title:"Research",icon:"Microscope",area:480,copy:"Space for laboratory work, repairs and controlled food production.",rooms:[["Dry lab and repairs",180,"Check the largest service item against the bench and storage."],["Food production",300,"Allow for racks, working aisles and separate experimental space."]],tasks:[4,27,28]},
  D:{title:"Utilities",icon:"Zap",area:380,copy:"Service space for water, waste, air, power and control equipment.",rooms:[["Water and waste",200,"Allow containment and room to remove the largest tank."],["Power, air and controls",180,"Check equipment clearances. Review which equipment belongs outside."]],tasks:[21,23,24,26]},
  E:{title:"Entry & stores",icon:"DoorOpen",area:240,copy:"A transition between outdoor work and clean crew areas, with space for mission supplies.",rooms:[["Simulated airlock",120,"Use an opaque hatch. Test suit changes and assisted entry at room pressure."],["Stores and spares",120,"Check package volume for 90 days of accessible inventory."]],tasks:[7,15,22]}
};
const zoneKeys=Object.keys(zones);
const areaTotal=Object.values(zones).reduce((a,b)=>a+b.area,0);
const tool=(id,icon,label,more='')=>'<button class="tool" id="'+id+'" title="'+label+'" aria-label="'+label+'" '+more+'>'+ico(icon,20)+'</button>';
const citePlan = (page=2)=>outside(workPDF+'#page='+page,'Work plan · p. '+page);
function habitat(){
 if(location.hash.startsWith('#habitat/food'))return foodPage(location.hash.split('/')[2]);
 if(location.hash.startsWith('#habitat/farm'))return farmPage(location.hash.split('/')[2]);
 if(location.hash.startsWith('#habitat/mockup'))return mockupPage();
 if(location.hash.startsWith('#habitat/assembly'))return assemblyPage();
 const mode=location.hash==='#habitat/areas'?'areas':'model';
 const isModel=mode==='model';
 let current=0,desired=0,zoom=1,dx=0,dy=0,auto=0,frameKey=0,drag=null,labels=true,destroyed=false;
 let selected=null;
 const sources={};
 const angles=36;
 const r=zoneKeys.map(k=>'<button data-zone="'+k+'" class="marker pos-'+k+'" aria-label="Explore '+zones[k].title+'"><span class="mlabel">'+zones[k].title+'</span><span class="stem"></span><span class="mdot"></span></button>').join('');
 main.innerHTML='<div class="home" id="hero">'+
  '<section class="stage" aria-label="Interactive habitat illustration">'+
  '<div class="stagehead"><div>'+tag("Habitat explorer")+'<h1>Primary habitat</h1><a class="place" href="#site">'+ico("MapPin",16)+'West Lafayette, Indiana</a></div>'+
  '<div class="seg"><a href="#habitat" '+(isModel?'aria-current="page"':'')+'>'+ico("Box",17)+'Orbit</a><a href="#habitat/areas" '+(!isModel?'aria-current="page"':'')+'>'+ico("LayoutGrid",16)+'Areas</a></div></div>'+
  (isModel?'<div class="model" id="orbit" tabindex="0" role="group" aria-label="Drag horizontally to orbit. Left and right keys rotate. Plus and minus zoom. Home resets.">'+
  '<div class="canvas" id="canvas"><div class="shadows">'+zoneKeys.map(k=>'<div id="shade'+k+'"></div>').join('')+'</div><img id="visual" src="views/view-0.webp" fetchpriority="high" draggable="false" alt="Concept rendering of five windowless cylindrical wings around a vertical cylindrical hub, with a solid entry hatch and stairs.">'+r+'</div></div>'+
  '<div class="dragtext">'+ico("Mouse",16)+'Drag to rotate</div><div class="controls" role="group" aria-label="View controls">'+
  tool('minus','Minus','Zoom out')+'<button id="percent" title="Reset zoom" aria-label="Reset zoom">100%</button>'+tool('plus','Plus','Zoom in')+'<b></b>'+
  tool('auto','Orbit','Auto rotate','aria-pressed="false"')+tool('labels','Tags','Show labels','aria-pressed="true"')+tool('reset','RotateCcw','Reset view')+'<b></b>'+tool('expand','Expand','Expand viewer','aria-pressed="false"')+'</div>'+
  '<button id="about" class="concept">'+ico('Info',16)+'Concept view</button>':
  '<div class="area-view"><div><div class="areacap"><h3>Room allocation</h3><span>2,100 ft² net</span></div><div class="treemap">'+
  [[["A",460],["B",540]],[["C",480],["D",380],["E",240]]].map(set=>'<div style="flex:'+set.reduce((sum,row)=>sum+row[1],0)+'">'+set.map(([k,n])=>'<button data-zone="'+k+'" style="flex:'+n+'">'+ico(zones[k].icon,25)+'<strong>'+zones[k].title+'</strong><span>'+n+' ft²</span></button>').join('')+'</div>').join('')+'</div><div class="allowance">'+ico("Grid2X2")+'<span><b>900 ft²</b> for circulation, walls and connectors</span></div><p class="muted">Block sizes show area allocations only. Their positions do not represent a floor plan.</p></div></div>')+
  '</section><aside class="inspector" id="inspector" aria-label="Habitat details"></aside></div>';
 const wrap=el('hero'), panel=el('inspector');
 function renderPanel(k,scroll=false){
    selected=k;
    if(!k){
    panel.innerHTML='<div class="intro"><h2>Habitat overview</h2><p>Purdue’s proposed windowless analog uses TV views of the Moon and Mars for human factors research.</p></div>'+
      '<div class="metrics"><div>'+ico("UsersRound",21)+'<strong>6</strong><span>Crew members</span></div><div>'+ico("Ruler",21)+'<strong>3,000 <em>ft²</em></strong><span>Original gross target</span></div></div>'+
      '<div class="zonehead"><h3>Habitat zones</h3><span>Net area</span></div><div class="zonelist">'+zoneKeys.map(id=>'<button class="zrow" data-zone="'+id+'"><i>'+ico(zones[id].icon,19)+'</i><span>'+zones[id].title+'</span><small>'+zones[id].area+' ft²</small>'+ico('ChevronRight',16)+'</button>').join('')+
      '</div><div class="subtotal"><span>Assigned area</span><b>'+num(areaTotal)+' ft²</b></div>'+
      '<div class="panelbottom"><a class="primary wide" href="#systems">'+ico('Network',19)+'Explore systems</a><a class="tourLink" href="#habitat/food">Food &amp; crew air</a><a class="tourLink" href="#control/views">Look inside all 42 positions →</a><a class="tourLink" href="#habitat/assembly">Explore the 3D assembly →</a><a class="tourLink" href="#habitat/assembly/quarters">Two-person quarters →</a><a class="tourLink" href="#habitat/assembly/cover">Compare soil and regolith cover →</a><a class="tourLink" href="#habitat/assembly/walk">Walk inside the model →</a><a class="tourLink" href="#habitat/assembly/bay/PK-01">PK-01 food inspection →</a><a class="tourLink" href="#control/instruments">Instruments and pricing →</a><a class="tourLink" href="#habitat/mockup">Crew fit lab →</a></div>';
    }else{
     const z=zones[k];
     panel.innerHTML='<button id="allzones" class="textlink">'+ico('LayoutGrid',16)+'All zones</button><div class="ztitle"><i>'+ico(z.icon,25)+'</i><div>'+tag('Zone '+k)+'<h2>'+z.title+'</h2></div></div><p>'+z.copy+'</p>'+
      '<div class="rooms">'+z.rooms.map(([t,n,d])=>'<div><h4>'+t+'<small>'+n+' ft²</small></h4><p>'+d+'</p></div>').join('')+
      '</div><div class="subtotal"><span>Assigned area</span><b>'+z.area+' ft²</b></div><div class="tasksref"><b>Related tasks</b><div>'+z.tasks.map(n=>'<a href="#plan/T'+String(n).padStart(2,'0')+'">T'+String(n).padStart(2,'0')+'</a>').join('')+'</div></div>'+
      '<div class="panelbottom">'+outside(workPDF+'#page=2',ico('BookOpen',18)+'Room schedule','outline wide')+'</div>';
     el('allzones').onclick=()=>{renderPanel(null);if(innerWidth<881)wrap.scrollIntoView({block:'start'});else $('.zrow[data-zone="'+k+'"]').focus({preventScroll:true})};
    }
    $$('[data-zone]',wrap).forEach(b=>{
      b.setAttribute('aria-pressed',String(k===b.dataset.zone));
      b.onclick=()=>{let id=b.dataset.zone;stop();renderPanel(id===selected?null:id,true)};
    });
    panel.scrollTop=0;
    if(scroll&&k){
      if(wrap.classList.contains('expanded'))expand();
      if(innerWidth<881) panel.scrollIntoView({behavior:'smooth',block:'start'});
      else if(el('allzones'))el('allzones').focus({preventScroll:true});
    }
 }
 function stop(){if(auto)clearInterval(auto);auto=0;if(el('auto')){el('auto').setAttribute('aria-pressed','false');el('auto').innerHTML=ico('Orbit',20)}}
 renderPanel(null);
 if(!isModel)return;
 const a=el('orbit'),c=el('canvas'),img=el('visual');
 function project(){
   let coords=ASTRO.anchors[current];
   zoneKeys.forEach(k=>{
     const [x,y]=coords[k],mark=$('.pos-'+k);
     const lower=y>46;
     mark.style.left=x+'%';mark.style.top=y+'%';
     mark.classList.toggle('lower',lower);
     mark.style.setProperty('--stem',(lower?(y>54?15:17):(y<30?9:10))+'cqh');
     const shadow=el('shade'+k),h=(k==='C'||k==='D')?20.7:19.9;
     shadow.style.cssText='left:'+x+'%;top:'+(y+h)+'%;width:'+(k==='E'?21:30)+'%;height:14%;transform:translate(-50%,-50%) rotate('+Math.atan2((y+h-60)*.72,x-50)+'rad);';
   });
 }
 function preload(f){
   let target=(f%angles+angles)%angles;
   if(!sources[target]){
      const p=new Image();p.src='views/view-'+target+'.webp';sources[target]=p;
   }
   return sources[target];
 }
 function show(n){
   desired=(n%angles+angles)%angles;
   const key=++frameKey,f=desired,p=preload(f);
   const apply=()=>{if(destroyed||frameKey!==key)return;current=f;img.src=p.src;project();preload(f+1);preload(f-1)};
   if(p.complete&&p.naturalWidth)apply();else {p.onload=apply;p.onerror=()=>{if(frameKey===key){stop();desired=current;delete sources[f]}}}
 }
 function position(){
  let mx=a.clientWidth*(zoom-1)*.42,my=a.clientHeight*(zoom-1)*.42;
  dx=Math.min(mx,Math.max(-mx,dx));dy=Math.min(my,Math.max(-my,dy));
  c.style.transform='translate(calc(-50% + '+dx+'px),calc(-50% + '+dy+'px)) scale('+zoom+')';
  c.style.setProperty('--inv',1/zoom);
  a.style.touchAction=zoom>1?'none':(innerWidth<=655?'pan-y':'none');
  el("percent").textContent=Math.round(zoom*100)+'%';el('minus').disabled=zoom<=.6;el('plus').disabled=zoom>=2;
 }
 function mag(d){zoom=Math.min(2,Math.max(.6,Math.round((zoom+d)*10)/10));position()}
 function reset(){stop();zoom=1;dx=dy=0;position();show(0)}
 function expand(){
   const yes=wrap.classList.toggle('expanded');el('expand').setAttribute('aria-pressed',yes);el('expand').innerHTML=ico(yes?'Minimize':'Expand',20);
   el('expand').title=yes?'Exit expanded view':'Expand viewer';el('expand').setAttribute('aria-label',el('expand').title);
   position();
 }
 el("minus").onclick=()=>mag(-.2);el("plus").onclick=()=>mag(.2);
 el("percent").onclick=()=>{zoom=1;position()};el("reset").onclick=reset;
 el("labels").onclick=()=>{labels=!labels;c.classList.toggle('nolabels',!labels);el('labels').setAttribute('aria-pressed',labels)};
 el("auto").onclick=()=>{if(auto)return stop();el('auto').setAttribute('aria-pressed','true');el('auto').innerHTML=ico('Pause',20);auto=setInterval(()=>{if(desired===current&&!document.hidden)show(current+1)},220)};
 el("expand").onclick=expand;
 el("about").onclick=()=>pop('About the illustration','<p>ASTRO-USA stands for Analog Simulation Training and Research Outpost Utilizing Self-sustaining Architecture. Purdue SEARCH proposes a terrestrial facility for long-duration mission research.</p><p>This 36-view illustration shows a cylindrical hub and five cylindrical wings. The windowless concept uses an opaque entry hatch. Pairs of interior displays behind recessed trim simulate lunar or Martian views for human factors studies. See Mission Control for a walkthrough. Its hub replaces the sphere considered in the original work plan. The ICES paper describes the windowless research objective on pages 7 and 13. The shell proportions and exterior equipment shown here are illustrative. The team has yet to verify floor clearances, stowed dimensions, launch fit and deployment. The Purdue analog, Moon and Mars each have their own design case under Sites.</p><p>The room targets total 2,100 ft². At 70% usable area, the site study allows 3,000 gross ft². '+citePlan()+'</p><p>Drag to orbit. At higher zoom, hold Shift while dragging to pan. On a touch screen, drag to pan when zoomed in. Reset the zoom to rotate again. The Home key resets the view.</p>');
 a.onkeydown=e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();stop();show(desired+(e.key==='ArrowRight'?1:-1))}if(e.key==='+'||e.key==='=')mag(.2);if(e.key==='-')mag(-.2);if(e.key==='Home'){e.preventDefault();reset()}};
 a.onpointerdown=e=>{
   if(e.target.closest('button')||e.button!==0||drag)return;
   stop();a.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY,f:current,dx,dy,id:e.pointerId,pan:e.shiftKey};a.classList.add('grabbing');
 };
 a.onpointermove=e=>{
   if(!drag||e.pointerId!==drag.id)return;
   let x=e.clientX-drag.x,y=e.clientY-drag.y;
   if(drag.pan||(e.pointerType==='touch'&&zoom>1)){dx=drag.dx+x;dy=drag.dy+y;position()}
   else {const n=drag.f+Math.round(x/Math.max(13,a.clientWidth/31));if(((n%angles)+angles)%angles!==desired)show(n);if(zoom>1){dy=drag.dy+y;position()}}
 };
 a.onlostpointercapture=a.onpointerup=a.onpointercancel=()=>{drag=null;a.classList.remove('grabbing')};
 a.addEventListener('wheel',e=>{if(!e.ctrlKey&&innerWidth>880){e.preventDefault();mag(e.deltaY<0?.1:-.1)}},{passive:false});
 const key=e=>{if(e.key==='Escape'&&!dialog.open){if(wrap.classList.contains('expanded'))expand();else if(selected)renderPanel(null);stop()}};
 const lazy=setTimeout(()=>{preload(1);preload(-1)},500);
 document.addEventListener('keydown',key);window.addEventListener('resize',position);
 clean=()=>{destroyed=true;stop();clearTimeout(lazy);window.removeEventListener('resize',position);document.removeEventListener('keydown',key)};
 project();position();
}

// The original interactive drawing remains an independent, byte-for-byte project file.
function systems(){
 const key=location.hash.split("/")[1], list=key==="register",path=key&&ASTRO.links.some(r=>r[1]===key)?key:null;
 main.innerHTML='<div class="systems"><div class="sysrow"><h1>Habitat systems</h1><a class="textlink" href="#habitat/food">Six-person air balance →</a><div class="seg"><a href="#systems" '+(!list?'aria-current="page"':'')+'>'+ico("Network",17)+'Flowchart</a><a href="#systems/register" '+(list?'aria-current="page"':'')+'>'+ico('Table2',16)+'Interfaces</a></div>'+
 (list?download(interfaceCSV,'Register'):outside(chartPath,ico('Expand',16)+'Open chart','outline'))+'</div>'+
 (list?'<div class="sheet" id="register"><div class="note">'+ico("Info")+'<p>125 paths carry 136 directions. The team still needs to verify the CO₂ direction at Fungi on path V5 before using it in a balance.</p></div><div class="filters">'+search('Find a path, block or team')+select("resource",unique(ASTRO.links.map(r=>r[2])),"All flows")+'<span id="count"></span></div><div id="hits"></div></div>':
 '<iframe title="ASTRO-USA original interactive flowchart" id="mapframe" src="'+chartPath+'"></iframe>')+'</div>';
 if(!list){
    if(path) el('mapframe').onload=()=>{try{const w=el('mapframe').contentWindow;if(w&&typeof w.select==='function')w.select("link",path)}catch{ /* Downloads may be isolated by local file policies. */ }};
    return;
 }
 filters(()=>{
  const rows=ASTRO.links.filter(r=>(!el("resource").value||r[2]===el("resource").value)&&matches(r,el("filter").value));
  el("count").textContent=rows.length+' of 136 directions';
  el("hits").innerHTML=rows.length?'<div class="tabular"><table><thead><tr><th>Path</th><th>Flow</th><th>Source</th><th>Destination</th><th>Review</th></tr></thead><tbody>'+rows.map(r=>'<tr><td><a class="code" href="#systems/'+r[1]+'" title="Trace on drawing">'+esc(r[1])+'</a></td><td><strong>'+esc(r[2])+'</strong></td><td>'+esc(r[4])+'<small>'+esc(r[3])+' · '+esc(r[5])+'</small></td><td>'+esc(r[7])+'<small>'+esc(r[6])+' · '+esc(r[8])+'</small></td><td><span class="badge '+(r[1]==='V5'?'gold':'')+'">'+esc(r[10])+'</span></td></tr>').join('')+'</tbody></table></div>':empty();
 });
}
function casesBar(active){
 const names={earth:'Earth',moon:'Moon',mars:'Mars'};
 return '<div class="seg" aria-label="Operating environment">'+Object.entries(names).map(([key,label])=>'<a href="#site'+(key==='earth'?'':'/'+key)+'" '+(active===key?'aria-current="page"':'')+'>'+label+'</a>').join('')+'</div>';
}
function remoteCase(id){
 const moon=id==='moon', name=moon?'Lunar':'Martian';
 const items=moon?[
   ['Sun','Lighting and solar farm','Use a local horizon profile to estimate when sunlight reaches each array. Include low Sun angles, terrain shadows, access and dust on panels.'],
   ['Zap','Storage and backup','Check energy and peak power over the longest dark interval, including heaters and the energy required to recharge afterward.'],
   ['SlidersHorizontal','Thermal control','Study shadow, sunlight, surface contact, insulation and radiators with a near-vacuum exterior.'],
   ['Box','Structure and life support','Reassess the pressure boundary, low gravity, dust entry, leaks, emergency isolation and dependence on delivered spares.']
 ]:[
   ['Sun','Lighting and solar farm','Select a latitude and season. Model winter sunlight, suspended dust, surface deposits and recovery after a storm.'],
   ['Zap','Storage and backup','Evaluate extended low generation, battery conditioning, essential loads and recovery across successive sols.'],
   ['SlidersHorizontal','Thermal control','Recalculate heating and heat rejection for local temperatures, wind and a thin carbon dioxide atmosphere.'],
   ['Box','Structure and life support','Check gravity, internal pressure, dust exclusion, long resupply intervals and the ability to maintain equipment locally.']
 ];
 items.push(['Box','Delivery and deployment','Record each module’s packed envelope and mass, including restraints. Check vehicle access, landing, unloading, assembly, deployment clearance and inspection before using the expanded dimensions.']);
 const sources=moon?[['Weather on the Moon','moon/weather-on-the-moon/'],['South polar shadows','resource/shadows-near-the-moons-south-pole/']]:[['Mars facts and atmosphere','mars/facts/']];
 main.innerHTML='<div class="sheet">'+toolbar(name+' design case','The site and mission profile remain open. These inputs will guide separate engineering studies.',casesBar(id),'Operating environment')+
 '<div class="pair"><div class="records">'+items.map(([icon,title,body])=>'<article class="qrow"><span class="tileicon">'+ico(icon)+'</span><div><h3>'+title+'</h3><p>'+body+'</p></div></article>').join('')+'</div>'+
 '<aside class="paper"><h2>Evidence needed</h2><p>'+(moon?'Near the lunar poles, local terrain affects how long a site stays in shadow. Use dated, site-specific illumination data to size storage.':'Mars has a thin atmosphere and dust storms can span large regions. A local seasonal weather and dust record is needed for the solar study.')+'</p><div class="note">'+ico('Info')+'<p>The windowless Purdue concept is an Earth analog. No flight design, verified energy budget or occupancy approval is implied.</p></div><h3>NASA Science</h3>'+
 sources.map(([t,path])=>outside('https://science.nasa.gov/'+path,t,'textlink nasa')).join('')+'<a class="primary wide" href="#plan/queue">'+ico('ClipboardList',18)+'View study sequence</a></aside></div></div>';
}
function site(){
 const place=location.hash.split('/')[1];
 if(['moon','mars'].includes(place))return remoteCase(place);
 if(!['outline','profile','overview'].includes(place))return siteStudy(place);
 const images=[
  ['outline','Plot outline','The marked area is a preliminary study boundary. The rail corridor, road and neighboring building all need clearance review.'],
  ['overview','Site overview','The open grass plot sits beside the ADM Agricultural Innovation Center. The paved approach and nearby equipment are visible in this oblique view.'],
  ['profile','Elevation profile','The 97.55 m line extends from the paved area toward the road. Its elevation profile includes ground outside the outlined plot.']
 ];
 const index=Math.max(0,images.findIndex(i=>i[0]===location.hash.split('/')[1]));
 const [key,name,caption]=images[index],src='primary-habitat/site/adm-site-'+key+'.webp';
 main.innerHTML='<div class="sheet">'+toolbar('Purdue site','Beside the ADM Agricultural Innovation Center in West Lafayette, Indiana.',casesBar('earth'),'Operating environment')+
   '<div class="pair"><div class="picture"><a href="#site" class="textlink" style="margin-bottom:16px">Site drawings</a><div class="seg">'+images.map(([k,label])=>'<a href="#site/'+k+'" '+(k===key?'aria-current="page"':'')+'>'+label+'</a>').join('')+'</div>'+
   '<button id="sitepic" aria-label="Enlarge '+name+'"><img src="'+src+'" alt="'+esc(caption)+'"><span>'+ico('Expand',19)+'</span></button><p>'+caption+'</p></div>'+
   '<aside class="paper"><h2>Plot measurements</h2><p>From the supplied Google Earth outline</p><dl class="readings">'+[['Outlined area','1,977.64 m²'],['Perimeter','178.06 m'],['Minimum elevation','176.03 m'],['Median elevation','176.52 m'],['Maximum elevation','179.30 m']].map(([x,y])=>'<div><dt>'+x+'</dt><dd>'+y+'</dd></div>').join('')+'</dl><div class="note">'+ico('Info')+'<p>Purdue review and a survey are needed to confirm usable land, drainage, utilities and access.</p></div>'+
   '<a href="#plan/T03" class="outline wide">'+ico('ClipboardList',17)+'Site study task</a><a class="tourLink" href="#mission/land">Compare the full plot and vertical farms →</a></aside></div><div class="note solar">'+ico('Sun',21)+'<p><b>Winter power study.</b> Compare hourly heating and electrical demand with seasonal generation and usable battery capacity. Reserve room for array spacing, service access and shading before counting land as available for solar panels. '+outside(workPDF+'#page=3','Site checklist')+'</p></div></div>';
 el("sitepic").onclick=()=>pop(name,'<div class="zoomimage"><img src="'+src+'" alt="'+esc(caption)+'"></div>'+outside(src,'Open full resolution'));
}
function costs(){
 const part=location.hash.split('/')[1]||'';
 if(part==='funding')return Funding26.show();
 if(part==='operating')return Operating25.show();
 if(!['requests','history'].includes(part))return Capital24.show(['cover','ledger','basis'].includes(part)?part:'');
 const list=part==='requests';
 main.innerHTML='<div class="sheet">'+toolbar(list?'Quote requests':'Purdue projects',list?'The original register tracks supplier evidence. Capital estimates remain separate.':'Historical comparisons for early planning.',download('primary-habitat/capital/ASTRO-USA_Capital24.pdf','Capital report'),'Cost planning')+Capital24.tabs(part)+
 (list?'<div class="filters">'+search('Search cost items')+select('option',unique(ASTRO.quotes.map(r=>r[1])),'All options')+select('period',unique(ASTRO.quotes.map(r=>r[2])),'All periods')+download(quotesCSV,'CSV')+'<span id="count"></span></div><div id="hits"></div>':
 '<div class="pair"><div class="paper"><h2>Historical Purdue projects</h2><p>Adjust the gross area to see the arithmetic at each published rate.</p><div class="rangehead"><label for="size">Gross area</label><output id="sq" for="size"></output></div><input type="range" min="2800" max="3500" value="3000" id="size" step="25">'+
 '<div class="scale"><span>2,800 ft²</span><button id="base" class="textlink">Reset to 3,000 ft²</button><span>3,500 ft²</span></div><div id="bars"></div></div>'+
 '<aside class="paper"><h2>What the figures mean</h2><p>Each total multiplies the selected square footage by a historical project rate. The scopes and years differ. The figures have no inflation adjustment.</p><div class="note">'+ico('Info')+'<p>These examples cannot establish a bid or funding target for ASTRO-USA. '+citePlan(5)+'</p></div>'+
 '<h3>Labor comparison</h3><p><a class="textlink" href="#habitat/food/resource">Full farm loads and costs</a></p><p><a class="textlink" href="#control/instruments/budget">Current instrumentation and labor →</a> · <a class="textlink" href="#habitat/mockup/budget">Compare the Stage 07 trial costs →</a> The master quote register has 57 unpriced items. The <a class="textlink" href="#costs">Stage 24 capital estimate</a> compares paid and donated preparation hours for the full M23 design. The <a class="textlink" href="#costs/operating">Stage 25 operating budget</a> covers staffing, service and replacement costs. See the <a class="textlink" href="#control/kit">control room</a> and <a class="textlink" href="#mission/bill">field equipment</a> lists for additional detail.</p><a class="primary wide" href="#costs/requests">'+ico('ClipboardList',18)+'Review quote requests</a></aside></div>')+'</div>';
 if(list){
  filters(()=>{
   let rows=ASTRO.quotes.filter(r=>matches(r,el('filter').value)&&(!el('period').value||r[2]===el('period').value)&&(!el('option').value||r[1]===el('option').value));
   el('count').textContent=rows.length+' of 57 items';
   el('hits').innerHTML=rows.length?'<div class="tabular"><table><thead><tr><th>ID</th><th>Cost item</th><th>Scope</th><th>Suggested lead</th><th>Status</th></tr></thead><tbody>'+rows.map(r=>'<tr><td class="mono">'+r[0]+'</td><td><strong>'+esc(r[3])+'</strong><small>'+esc(r[1])+' · '+esc(r[2])+'</small></td><td>'+esc(r[5])+'</td><td>'+esc(r[4])+'</td><td><span class="badge">'+esc(r[6])+'</span></td></tr>').join('')+'</tbody></table></div>':empty();
  });return;
 }
 const rates=[['Agricultural shop and offices',2023,500],['Wildlife research facility',2020,568],['State Chemist lab renovation',2024,868.47]];
 function draw(){let n=Number(el('size').value);el('sq').textContent=num(n)+' ft²';
 el('bars').innerHTML=rates.map(([t,y,r])=>'<div class="bar"><div><b>'+t+'</b><strong>'+money(n*r)+'</strong></div><div class="track"><div style="width:'+n*r/3500/868.47*100+'%"></div></div><p>'+y+' · $'+r.toFixed(2)+' per ft² × '+num(n)+' ft²</p></div>').join('')}
 el('size').oninput=draw;el('base').onclick=()=>{el('size').value=3000;draw()};draw();
}

// One reviewable website or engineering deliverable per stage. This tracks packages,
// independent of the real-world ownership, test and approval records in the CSV.
const queue=[
 ["Interactive project website","Habitat explorer, flowchart, site references, cost comparisons, work plan and library.",[]],
 ["Mission basis and missing systems","Set windowless, cylindrical design requirements for Earth, the Moon and Mars. Reconcile the paper, Mini-Hab assets and six-person scenarios. Review ground and crew consoles, the reference module, farm footprint, analog EVA equipment and missing evidence.",[1,2,4,10]],
 ["Site constraints and base drawing","Scale the full ADM field, original outline and one-acre case. Compare a high bay and larger sites. Include stacked farms, rescue and rail clearances, the ground room, rover apron, gravity yard and a serviceable solar parcel. Compare the 23.46-acre Discovery Park and 28.27-acre Zucrow-area tracts and issue scaled study drawings.",[3,11]],
 ["Launch packaging and deployment","Check each module against current documented payload envelopes, mass limits, handling and transfer constraints for Starship and alternatives. Separate launch capability from landing capability. Compare rigid, folding, expandable and site-assembled options. Draw the transport envelopes and check the 12 × 8 ft clear-section conflict on A-102.",[5,12,13,20]],
 ["Habitat layout comparison","Compare a cylindrical hub with radial cylinders against a linear arrangement of cylinders. Compare stacked levels and end farms. Reserve wall bays, equipment access, alternate egress and expansion clearances at the same scale. Show connectable two-way doors at both ends and compare routes with one link unavailable. Produce dimensioned plans, roof views, elevations and sections.",[5,20]],
 ["Primary habitat CAD assembly","Start with the linear R study. Model the windowless cylinders with connectable two-way doors at both ends, including the secured hub axial pair, in their stowed, deployed and assembled states. Include launch restraints, usable floor, service clearances, expansion sequence and access for inspection. Update the walkthrough from CAD. Include interfaces to the airlock, parked rover, yard and end farms. Use working cylindrical links with telescoping straight runs, farming or dry storage and the proposed Zucrow site. Prepare coordinated PDF and editable CAD sheets for builder review. Key sections, assembly details, material schedules and dimensions to revision IDs.",[5,12]],
 ["Crew bay and connector mock-up","Review the common pressure boundary, telescoping lock and seal interfaces for Purdue, the Moon and Mars. Test ingress, egress and docking at both ends, including latches, thresholds, swing clearance, seals, accessible turns and assisted rescue. Prepare interface drawings, fit checks, a mock-up parts list and the physical trial plan. Develop separate geometry for an ambient two-bay lock, a retractable parked rover tunnel, analog garment and static two-seat rover cabin. Add exploded details, seals, access, fasteners, tolerances and inspection sheets. Use a single level for Zucrow with separate Moon/Mars yards for the crew and rover.",[7,8,13,15]],
 ["Sensor and instrumentation bill of materials","Map sensors, cameras and lighting controls to systems. Include the Mission Control inside ADM or in the separate building with a restroom and break room, crew terminal and field links. Record locations, specifications, counts, calibration items, spares and price sources. Issue device location plans and tag schedules. Use ZR1 datums for Zucrow. Budget independent alarms, door state, release and local call points.",[6,21,23,24,26,28]],
 ["Controls and operator interface","Map readings, external cameras, artificial lighting, commands, alarms and manual overrides. Test the local crew view during ground, camera and sensor failures. Separate research TVs from safety signals.",[6,24]],
 ["Autonomous hydroponic towers","Design isolated wall and end farms, the tower, water distribution, sensing, controls, failure response, maintenance access and parts. Check packaging and gravity assumptions for each site. Audit removable link trays against lighting, power, isolation and emergency access. Detail tower assemblies, wall clearances and mounting interfaces. Test the split replacement cassette before committing to a large rack. Deduct storage relocated from the removed level.",[28]],
 ["Food and research module","Integrate food production, mycoponics, laboratory services and clean separation from crew supplies. Verify plant gas exchange, light maps, spacing and harvest rotations by crop. Account separately for fungal respiration.",[27,28]],
 ["Water services","Move all 66 crop bays into three 22-bay wings around the 16-room ZR7 P07 core. Connect a north airlock and rover apron, update site P03 and size water services. Check 3,758 L/day of potential crop condensate separately from potable water. Define storage, treatment boundaries, isolation, recovery accounting and measurement points. Draw water schematics, isolations and risers. Check the independent ECLSS reserve and electrolysis supply against total loss of BLiSS.",[26]],
 ["Waste and resource recovery","The P07 study compares carbon recovery, storage losses, nutrient exports, isolated collection and 72-hour outages. It also sets the pressure design range and covers the habitat with one level mound. Physical gas measurements, pressure qualification and collection tests remain open.",[26,27]],
 ["Ventilation and air management","P07 compares 14, 30 and 90 days of staggered harvests, crew loads, humidity and emergency support. Trace two air routes per bay, cover clearances, structural pressure cases and candidate lunar gases. Measured crop exchange, medical and fire review, installed isolation and failure tests remain open.",[23]],
 ["Heating and thermal model","Compare nine ZR7 cases to the ZR1 core under Earth, Moon and Mars conditions. Review hourly conditioning, farm and galley loads, level cover, shadow, dust, cold starts and outages. The six-person cookbook follows the seven P07 crops. Local validation and kitchen trials remain open.",[18,21,23]],
 ["Electrical loads and distribution","Check 27 electrical cases and 12 distribution panels. The original P04 study kept the mound clear. Stage 17 replaces that solar plan and retains the 14 perimeter landings. Compare staggered lamps, site services, heating, conversion losses and the transition from farm operation to an isolated core. Metered equipment data, source capacity, fault studies and professional approval remain open.",[21,23]],
 ["Solar farm design","P05 adds 1,530 panels to the cover and fits 4,256 per ground field. Compare December yield, storage, canopy and alternate plots, lunar night and Mars dust. P09 adds an east EVA door and ramp beside the north rover sleeve. Confirm roof structure, access and local hourly conditions.",[3,11,21]],
 ["Battery sizing and backup","Check seasonal charge, converter limits and backup needs across nine layouts. Keep both protected trains and the wet shutdown reserve separate from the working battery.",[21,23,24]],
 ["Structural study (FEA)","P11 adds 751 uninterrupted rings and 170 mm closures. Review 1,452 shell cases with overburden, panels, upper brush drives and support movement. Corner loads, supports, joints and pressure qualification remain open.",[13,14,16,17,18,19]],
 ["Airflow study (CFD)","The connected model covers 269 zones in 73 frame cases and 8 CFD runs. The room study adds 52 runs and six extra failure checks. It covers P11 chambers, two crop layouts, crew spaces and the hub. Review circulation, heat, CO₂, moisture, mesh sensitivity and fan loss. The outer chamber replaces the 20.09 m³ proxy with 24.84 m³ before loose equipment. Validate flow planes, measured sources and fan performance before occupancy.",[23]],
 ["Six-person habitat optimization and integrated mission simulator","Compare 459 cases over 14, 30 and 90 days. Review gas losses, menu timing, water and waste, backup power, exercise and failures. The existing seven foods need three 22-bay wings to preserve the menu after a bay loss and keep all seven crops in each wing. Nutrition and independent backup remain open.",[2,21,23,26,28]],
 ["Crew operations and safety","Trace single blockages from all 82 rooms. Two pairs of proposed ramps overlap and discharge remains open. Review six-person routines, crew and ground duties, lighting, rescue, rover transfer and uninterrupted read-only access to simulated cameras on a working link.",[8,15,22,25,34]],
 ["Master materials and supplies bill","Check the M23 habitat, site and explorable Mission Control CAD. Review 443 bill lines, 82 room uses, air backup capacity, instrument positions and unresolved quotation scopes. Recheck geometry and unqualified service envelopes before fabrication.",[4,16,17,18,19,29]],
 ["Capital budget and labor comparison","Compare full paid labor and supervised student preparation across three cover depths. Review earthwork, supports, drainage, battery sizing, thermal costs, professional hours, equipment gifts and risk against the M23 bill.",[9,29]],
 ["Operating budget","Estimate annual and mission expenses, replacement cycles and staffing in both labor cases.",[30]],
 ["Funding and delivery schedule","Review 15 work packages for Zucrow, the first 90 days, project and operating funding, quote gaps, major dependencies and decisions if support falls short.",[1,10,31,32]],
 ["Builder handover and Zucrow verification","Use the existing Zucrow design only. This preferred 28.27-acre plot is hypothetical and has not been confirmed or secured. Reconcile builder drawings with the single-level 130 × 121.24 m ZR7 assembly on the 148 × 132 m study pad, three 22-bay wings, rover and EVA access, separate yards, rover track, detached Mission Control, PV1, PV2 and the upper array when covered. Check cover loads, winter power and storage against the current design. Document survey needs, access, easements, setbacks, grade, soils, groundwater, drainage, utility capacity and airport and research compatibility. Identify approvals, professional reviews, physical tests and operating evidence still needed for occupancy and self-sufficiency. No additional site search or ranking.",[10,14,33,34,35]],
 ["Interactive training and mastery checks","Add a Training tab with separate tracks for habitat crew, Mission Control operators and SEARCH students building and maintaining the analog. Teach the goals of ASTRO-USA, how its systems interact and what success looks like. Use only multiple-choice questions, including realistic shift scenarios. Cover daily living, resource use and reporting for crew, telemetry, communications and handovers on the ground, and drawings, safe work boundaries, testing and maintenance for students. Explain each answer, link it to the current reviewed material, track progress by topic and allow retries of missed concepts through mastery. Use a final multiple-choice mission scenario for each role. Practical sign-offs remain separate.",[1,24,33,34]]
,["Playable habitat and drivable rover","Extend the walkthrough to the entire hypothetical Zucrow plot. Reuse the M23 Mission Control model, south apron entrance, opening doors, furniture collisions and operator viewpoints. Walk from the yard into the building and use the desks. Include the connected habitat, both walkable cover depths, the upper panels, PV1 and PV2, Mission Control, the crew yard, rover connector, EVA ramp and full rover track. Follow the outer site boundary with one perimeter fence. Leave the interior unfenced. Use WASD, collisions and a button to change modules or go outside. State that this preferred plot has not been confirmed or secured. Board the drivable rover, steer, accelerate, brake, reverse, park and get out to walk. Include a vehicle reset and safe exit checks. Switch between Earth (Purdue grass and blue sky), Moon (gray regolith, black sky and sharp shadows) and Mars (rust soil, dusty sky and haze). Preserve position, doors and collisions across settings. Test both walking and driving. No special animation required. Use the single-floor Zucrow plan. Drive only on the rover course and cleared approach, away from the crew yard, panels, EVA ramp and overhead rig.",[1,8,20,30]],
 ["Guided tour and final website audit","Audit the entire website before release. Update or remove obsolete information, layouts, models, tables, embedded diagrams, navigation, downloads and references. Keep superseded files only in the private GitHub repository under Old/ followed by each original relative path. Verify that the published files, routes, tour and downloads all match the final design and exclude Old/. Guide visitors through the entire website starting at the overview. Open each tab in context. Explain research goals, CAD, expansion, launch packaging, lunar shipping, costs with and without paid labor, the Zucrow layout and site status, energy, life support, food and waste loops, sensors, Mission Control, FEA, CFD, safety, training, documents and the work plan. Include walking and driving the rover as one stop. Give controls for progress, previous, next, skip, pause, resume and restart.",[1,8,9,10,20,30,34]]
];
const reviewed=27;
const tid=n=>'T'+String(n).padStart(2,'0');
const taskTags=arr=>arr.map(n=>'<a class="code" href="#plan/'+tid(n)+'">'+tid(n)+'</a>').join(' ');
function plan(){
 const sub=location.hash.split('/')[1], roadmap=sub==='queue';
 main.innerHTML='<div class="sheet">'+toolbar("Work plan",roadmap?'Each “next” releases one stage. The 35 team actions run alongside these design reviews. Check the Earth, Moon and Mars cases independently.':'The original 35 team actions retain their historical scope. For current site work use Zucrow only. See the funding plan for revised kickoff tasks and lead roles.','<div class="seg"><a href="#site/handover">Builder handover</a><a href="#costs/funding">Funding plan</a><a href="#plan" '+(!roadmap?'aria-current="page"':'')+'>Team actions</a><a href="#plan/queue" '+(roadmap?'aria-current="page"':'')+'>Review queue</a></div>','Project planning')+
 (roadmap?'<div class="note"><div class="bigcount">'+(queue.length-reviewed)+' / '+queue.length+'</div><p>Stages remaining. Each stage covers one reviewable piece of the design. Check stowed and deployed size, mass and power at every module review. Purdue approvals, site measurements and physical trials need separate evidence.</p></div><div class="records">'+queue.map(([name,detail,t],i)=>'<article class="qrow"><span class="mono">'+String(i+1).padStart(2,'0')+'</span><div><h3>'+name+'</h3><p>'+(i>=reviewed?'<b>Next '+(i-reviewed+1)+' of '+(queue.length-reviewed)+' · </b>':'')+detail+'</p><div>'+taskTags(t)+(i===1?' <a href="#mission" class="textlink">Review stage 02</a>':i===2?' <a href="#site" class="textlink">Review stage 03</a>':i===3?' <a href="#mission/launch" class="textlink">Review stage 04</a>':i===4?' <a href="#mission/layout" class="textlink">Review stage 05</a>':i===5?' <a href="#habitat/assembly/stacked" class="textlink">Review stage 06</a>':i===6?' <a href="#habitat/mockup" class="textlink">Review stage 07</a>':i===7?' <a href="#control/instruments" class="textlink">Review instrumentation</a>':i===8?' <a href="#control" class="textlink">Open Stage 09</a>':i===9?' <a href="#habitat/farm" class="textlink">Review Stage 10</a>':i===10?' <a href="#habitat/food" class="textlink">Review Stage 11</a>':i===11?' <a href="#habitat/water" class="textlink">Review Stage 12</a>':i===12?' <a href="#habitat/waste" class="textlink">Review Stage 13</a> <a href="#habitat/pressure" class="textlink">Pressure loads</a> <a href="#site/zucrow/cover" class="textlink">Covered site</a>':i===13?' <a href="#habitat/air" class="textlink">Review Stage 14</a> <a href="#habitat/air/backup" class="textlink">Backup and failures</a>':i===14?' <a href="#habitat/thermal" class="textlink">Review Stage 15</a> <a href="#habitat/cookbook" class="textlink">Crew cookbook</a>':i===15?' <a href="#habitat/electrical" class="textlink">Review Stage 16</a> <a class="textlink" href="primary-habitat/power/ASTRO-USA_Power16.pdf" target="_blank" rel="noreferrer">Electrical sheets</a>':i===16?' <a href="#habitat/solar" class="textlink">Review Stage 17</a> <a href="#habitat/assembly/rover" class="textlink">Inspect EVA access</a>':i===17?' <a href="#habitat/battery" class="textlink">Review Stage 18</a> <a class="textlink" href="primary-habitat/battery/ASTRO-USA_Battery18.pdf" target="_blank" rel="noreferrer">Battery study</a>':i===18?' <a href="#habitat/structure" class="textlink">Review Stage 19</a> <a href="#habitat/battery/moon" class="textlink">Lunar night</a>':i===25?' <a class="textlink" href="#costs/funding">Model funding and delivery</a> <a class="textlink" href="primary-habitat/funding/ASTRO-USA_Funding26.pdf" target="_blank" rel="noreferrer">Funding brief</a>':i===26?' <a class="textlink" href="#site/handover">Builder handover</a> <a class="textlink" href="#site/handover/reviews">Review register</a> <a class="textlink" href="#site/zucrow">Zucrow map</a>':i===24?' <a class="textlink" href="#costs/operating">Model annual and mission costs</a> <a class="textlink" href="primary-habitat/operating/ASTRO-USA_Operating25.pdf" target="_blank" rel="noreferrer">Operating report</a>':i===23?' <a class="textlink" href="#costs">Compare capital costs</a> <a class="textlink" href="#costs/cover">Cover options</a> <a class="textlink" href="#costs/ledger">Check allowances</a> <a class="textlink" href="primary-habitat/capital/ASTRO-USA_Capital24.pdf" target="_blank" rel="noreferrer">Budget report</a>':i===22?' <a class="textlink" href="#habitat/materials">Materials list</a> <a class="textlink" href="#control/building">Explore Mission Control</a> <a class="textlink" href="#habitat/materials/rooms">Room schedule</a>':i===21?' <a class="textlink" href="#habitat/operations">Review routes</a> <a class="textlink" href="#control/ground/sensors">Sensor register</a> <a class="textlink" href="#control/ground/cameras">Mission Control cameras</a>':i===20?' <a class="textlink" href="#habitat/sim">Run a mission</a> <a class="textlink" href="primary-habitat/integration/ASTRO-USA_Mission21.pdf" target="_blank" rel="noreferrer">Mission report</a>':i===19?' <a class="textlink" href="#habitat/whole">Whole assembly</a> <a class="textlink" href="#habitat/flow">Room CFD</a> <a class="textlink" href="primary-habitat/flow/ASTRO-USA_Airflow20.pdf" target="_blank" rel="noreferrer">Airflow report</a>':'')+'</div></div><span class="badge '+(i===reviewed?'gold':'')+'">'+(i<reviewed?'Released':i===reviewed?'Up next':'Planned')+'</span></article>').join('')+'</div>':
 '<div class="filters">'+search("Find a task or lead")+select("phase",unique(ASTRO.tasks.map(r=>r[2])),"All phases")+outside(workPDF,ico('BookOpen',17)+'Work plan','outline')+download(actionCSV,'CSV')+'<span id="count"></span></div><div id="hits"></div>')+'</div>';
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
const docnames={
 "ASTRO-USA_Handover27":"Zucrow builder handover and verification", "Stage27-Review":"Zucrow drawings, reviews and calculations", "C-2701":"Zucrow site and route gaps", "A-2702":"Room and discharge coordination", "C-2703":"Cover and moving solar equipment", "Winter-check":"December dispatch and cyclic storage", "Winter-days":"90 days of storage and unmet demand", "Evidence-register":"Stage 27 decisions and evidence", "Room-match":"Room coordinates and drawing reconciliation", "STEP-register":"CAD layers and registration", "Open-materials":"Open items and required review", "Interfaces":"Assigned site zone connections", "Deck-check":"Flat cover load comparison", "Site-zones":"Zucrow coordinates and trace clearance", "Extents":"Habitat, pad and top elevations", "Drawing-index":"Current coordination overlays", "Pressure-pairs":"Absolute pressure and EVA door load", "Ramp-conflicts":"South ramp overlap check", "Resource-check":"90-day food, gas and water balance", "Review-references":"Stage 27 review references", "Shell-screen":"Support and pressure cases", "Sweep-margins":"Brush clearance by table",
 "ASTRO-USA_Funding26":"Zucrow funding requests and delivery schedule", "Funding-cases":"Delivery schedules and funding gaps by cover", "Stage26-Review":"Sponsor records, quote worksheets and cash requirements",
 "ASTRO-USA_Operating25":"Annual and per-mission operating budget", "Operating-cases":"Annual costs and replacement provisions", "Stage25-Review":"Operating rates, staffing, energy and 30-year schedule",
 "ASTRO-USA_Capital24":"Capital cost and labor comparison", "Capital-basis":"Indexed materials, rates and assumptions", "Capital-cases":"Capital scenarios, sensitivities and work packages", "Stage24-Review":"Capital review with three itemized estimates", "Capital-lines":"Detailed capital estimates for three cover depths",
 "ASTRO-USA_Materials23": "Mission Control and the master materials bill", "Stage23-Review": "Materials review with drawings and schedules", "Materials": "Master bill of materials and supplies", "Mission-Control-M23": "Mission Control building STEP", "Mission-Control-Cutaway": "Mission Control cutaway", "Mission-Control-Interior": "Operator floor and video wall", "Control-building": "Mission Control components", "Control-points": "Mission Control monitoring locations", "ASTRO-USA_ZR7_M23": "Fitted habitat assembly STEP", "ASTRO-USA_ZC01_M23": "Site with Mission Control STEP", "A-2301": "Habitat equipment plan", "A-2302": "Mission Control floor plan", "M23-placements": "Fitted habitat placement register", "M23-register": "Habitat solid and checksum record", "ZC01-M23-register": "Site solid and checksum record", "Watch-mounts": "Tag list and mounting review", "Camera-coverage": "Operational camera coverage review", "Cap-volume": "Nominal soil cap volume", "Feed-B": "Proposed second oxygen generator feed", "Portal-cameras": "End-mounted camera coordinates", "Room-index": "Room and area schedule", "Service-bays": "Service equipment positions", "Terminal-check": "Air supply and return interface checks", "ASTRO-USA_Operations22": "Crew safety and Mission Control", "Stage22-Review": "Operations data and report", "Blocked-paths": "Every blocked segment", "Core-common-loss": "Loss of both core exits", "Cover-screen": "Sky and soil geometry", "Coverage": "Station coverage", "Crew-watch": "Crew day and ground checks", "Discharge-conflicts": "Overlapping ramp studies", "Discharge-review": "Clearance at all 14 landings", "EVA-check": "EVA ramp geometry", "Exit-loss": "Single landing outages", "Exit-pairs": "Pairs of landing outages", "Exit-spacing": "Landing separation", "Operational-cameras": "Camera plan", "Operations-checks": "Seventeen operating checks", "Operations-sources": "Design references", "Point-model": "Signal definitions and limits", "Room-egress": "Primary and alternate paths", "Staffing": "Ground shift hours", "Travel-edges": "Travel network", "Video-budget": "Video traffic and power", "Watch-register": "Sensor and equipment inventory", "Winter-power": "December sensitivity to new loads", "Watch-backup": "Separate standby energy for Mission Control",
 "ASTRO-USA_Mission21": "Six-person mission review", "Stage21-Review": "Mission review and data", "Mission-cases": "459 integrated mission cases", "Mission-traces": "Daily balances and hourly power", "Scenario-key": "Operating assumptions", "Pantry": "Crop stock and replacement needs", "Reserve-sizing": "Timing stock and reserve sizes", "Bay-loss": "198 single-bay tests", "Menu-frontier": "15,625 crop mix comparison", "Crop-plans": "Selected crop mixes", "Nutrient-screen": "42 menu checks", "Six-person-layouts": "ZR1 and ZR7 comparison", "Room-review": "82 rooms and access routes", "Thermal-bridge": "Nine thermal comparisons",
 'ASTRO-USA_Assembly20':'Connected P11 assembly · FEA and CFD','ASTRO-USA_Airflow20':'P11 room airflow review','Stage20-Review':'Ventilation tables and methods','P11-Flow-planes':'P11 supply and return planes · STEP','Flow-Crew':'Crew spaces · VTK','Flow-Lock':'Airlock · VTK','Flow-Farm':'Crop bays · VTK',
 'Cabin-fitout':'Furnishings · one and three cabins','Cabin-components':'Cabin components and geometry','Cabin-swing':'Door swing samples','Quarters':'Crew assignment and routes','Exercise-checks':'Operator simulation results',
 'Bay-outages':'One-bay failures · all 66 scenarios','Harvest-buffer':'Pantry gaps between harvests','Farm-sensitivity':'Carbon supply, harvest and building failures','Full-survey':'Light survey · 12,240 points','Full-bays':'All 66 crop bays','Full-racks':'660 wall rack positions','Full-power':'24-hour farm loads','Carbon-recovery':'Crop and solids recovery','Annual-supplies':'Annual allowances for salt and fortification','Full-nutrition':'Crew diet · 42 nutrient comparisons','Full-crops':'Production targets for seven crops','Full-gases':'Full harvest · oxygen after residue conversion','ASTRO-USA_Food':'Food and crew air · P06 review sheets and calculations','Stage11-Review':'P06 · Schedules, DXFs and review sheets','Air-cases':'Atmosphere scenarios · gas balance','Output':'Crop output and energy','Rack-costs':'T11 rack budget and labor','Canopy-survey':'Light survey form · 520 trays','ASTRO-USA_ZR1_P04':'Archive · Zucrow P04 · Plant bays, crew quarters and ECLSS','Stage10-Review':'Tower drawings, air budget and equipment takeoff','ASTRO-USA_Tower':'T10 · Individual tower STEP','ASTRO-USA_Farm':'Tower drawings and six-person air balance','ASTRO-USA_ZR1_P03':'Archive · Zucrow P03','ASTRO-USA_BAY_P03':'Two-berth cabin · detailed STEP','Stage09-Review':'Archive · Controls and drawings','ASTRO-USA_Controls':'Archive · Operator guide and quarters drawings','ASTRO-USA_ZR1_P02':'Archive · Zucrow P02 with three flex bays','Stage08-Review':'Stage 08 drawings and instrument records','ASTRO-USA_Instrumentation':'Archive · P02 instrumentation plans','Device-schedule':'Device tag and location schedule','Instrumentation-BOM':'Instrument BOM and reference prices','Camera-privacy':'Camera placement and privacy checklist','Integration-labor':'Setup and technical review labor','Demo-map':'Demo channels to physical tags',
 'ASTRO-USA_Mockup_Review':'Stage 07 · Fit trials and one-story Zucrow','Stage07-Models':'Six Stage 07 STEP mock-ups','Stage07-Review':'Mock-up drawings, trials and quote sheets',
 'ASTRO-USA_ZR1_P01':'Prior single-deck ZR1 P01 · archived','ASTRO-USA_ZC01_P02':'P02 Zucrow site · archive','ASTRO-USA_ZC01_P01':'Superseded Zucrow context · archive',
 'Transit-tests':'Four-door cargo trials','Mockup-BOM':'Stage 07 experimental parts list','Trial-log':'Physical trial record','Cover-cases':'Exposed and covered test plan','ZR1-routes':'Single-floor route checks', 
 'ASTRO-USA_Assembly_Review':'P01 · Habitat assembly and access review','Assembly-drawings':'P01 · Assembly drawings and schedules','Link-modules':'Connecting module schedule','Link-furnishings':'Passage racks and dry storage','ZC01-use':'Zucrow allocations','ASTRO-USA_LR1_P01':'Pilot STEP','ASTRO-USA_LR2_P01':'Expanded STEP','ASTRO-USA_PACK_P01':'Stowed STEP','ASTRO-USA_DEPLOY_P01':'Deployment STEP','Door-datums':'Door coordinates','Assembly-register':'STEP checksums and envelopes','Material-study':'Material candidates','Placement-register':'CAD positions',
 'ASTRO-USA_Layout_Review':'P02 · Connected habitat floor plans and sections','Layout-comparison':'Eight layouts and access results','Layout-sources':'Layout references',
 'End-doors':'Two-way door and connection register','Exit-transitions':'Exit changes during expansion','Room-program':'Room allocation and spare area',
 'Service-runs':'Gallery centrelines and service reservations','Support-locations':'Layout support reservations','Wall-farms':'Wall farm and access pockets',
 'Route-trials':'Route tests by door and module','Module-positions':'Habitat bay positions and footprints',
 'A-201':'A-201 · Linear lower plan',
 'A-202':'A-202 · Radial lower plan',
 'A-203':'A-203 · Linear pilot',
 'A-204':'A-204 · Radial pilot',
 'A-205':'A-205 · Linear upper plan',
 'A-206':'A-206 · Radial upper plan',
 'A-207':'A-207 · Linear roof',
 'A-208':'A-208 · Radial roof',
 'A-209':'A-209 · Linear elevations',
 'A-210':'A-210 · Radial elevations',
 'A-211':'A-211 · Stacked sections',
 'A-212':'A-212 · Two-way end doors',
 'A-213':'A-213 · Alternate routes',
 'A-214':'A-214 · Linear wide alternative',
 'A-215':'A-215 · Radial wide alternative',
 'ASTRO-USA_Launch_Review':'Launch, transport and deployment study','T-101':'T-101 · Rocket envelope profiles','T-102':'T-102 · Clear sections and road transport','T-103':'T-103 · Stowed and deployed configurations',
 'Transport-register':'Transport by module and site option','Package-options':'Packed configurations and mass differences','Handover-checks':'Transport and handover checks','Launch-sources':'Launch and handling references','Clearance-study':'Section clearance calculations','Envelope-stations':'Axial profile inputs',
 'ASTRO-USA_Site_Review':'P02 · Site drawings and builder review set','A-101':'A-101 · Cylinder bays and circulation','A-102':'A-102 · Clear section and stacking','C-101':'C-101 · ADM base','C-102':'C-102 · Pilot','C-103':'C-103 · Expanded','C-104':'C-104 · Solar field','C-105':'C-105 · Larger site alternative','C-106':'C-106 · Discovery Park full tract','C-107':'C-107 · Historical inner area',
 'A-103':'A-103 · Mission Control, restroom and break room','C-109':'C-109 · Rover course and Moon / Mars yard','Mission-Control':'Ground building and support schedule','Campus-comparison':'Land balance by campus site','C-108':'C-108 · Zucrow-area site study','Zucrow-tract':'Zucrow-area trace','Zucrow-zones':'Zucrow-area zones','Bay-register':'Cylinder and void register','Discovery-check':'Discovery Park historical core','Discovery-zones':'Discovery Park reservations','Discovery-tract':'Discovery Park full outline','Site-allowances':'ADM budget allowances','Option-totals':'Land and solar comparison','Trace-register':'ADM site traces','Drawing-register':'Builder drawing register','Field-verification':'Survey and verification holds','Estimate-return':'Budget estimate request','References':'Site references and campus review links',
 'ASTRO-USA_Mission_Basis':'Mission basis and site comparison','Asset_audit':'Mini-Hab asset checks','Control_equipment':'Mission Control equipment and maintenance','Field_equipment':'Surface equipment and farm prototypes','Crew_day':'Six-person daily schedule','Mission_requirements':'Mission requirements and missing evidence','Telemetry':'Simulated instrument locations','Site_scenarios':'Area and solar calculations','Boundary_points':'Google Earth grass trace','Crew_totals':'Six-person mission totals',
 'ASTRO-USA_Paper':'ICES 2026 · ASTRO-USA paper','ASTRO-USA_Presentation':'ICES 2026 · Conference slides',
 'ASTRO-USA_Primary_Habitat_Work_Plan':'Primary habitat work plan','ASTRO-USA_Primary_Habitat_Team_Kit':'Primary habitat team kit',
 'ASTRO-USA_Flowcharts':'Complete drawing set','ASTRO-USA_Flowchart':'Editable systems diagram',
 'ASTRO-USA_Landscape':'Landscape drawing','ASTRO-USA_Portrait':'Portrait drawing','ASTRO-USA_Connections':'Flowchart connections',
 'ASTRO-USA_Flowchart_v1.10':'Original drawing v1.10','ASTRO-USA_Interactive':'Interactive flowchart',
 '01_Team_Actions':'Team action list','02_Interface_Register':'System interfaces','03_Cost_Requests':'Quote register',
 'Start_here':'Worklist instructions','Readme':'Drawing notes',
 'adm-site-outline':'Site outline','adm-site-overview':'ADM site overview','adm-site-profile':'Site elevation profile',
 'SEARCH-Moon-Base-Challenge':'Challenge presentation','SEARCH-Moon-Base-Challenge-Report':'Challenge report',
 'ASTRO-USA_Decision_Brief':'Life support decision brief','ASTRO-USA_Life_Support':'Life support study',
 'ASTRO-USA_Life_Support_Action_Plan':'Life support action plan','ASTRO-USA_Resource_Model':'Fixed-crew resource model','ASTRO-USA_Settlement_Model':'Settlement model'
};
function library(){
 const groups={'handover':'Stage 27 · Zucrow handover','funding':'Stage 26 · Funding and delivery','operating':'Stage 25 · Operating budget','capital':'Stage 24 · Capital and labor','materials':'Stage 23 · Materials and Mission Control CAD','operations':'Stage 22 · Crew safety and Mission Control','integration':'Stage 21 · Six-person mission simulator','flow':'Stage 20 · P11 airflow and airlock exchange','reinforce':'Stage 19 · Reinforced P11 CAD and combined loads','structure':'Earlier Stage 19 · P10 and lunar night','battery':'Stage 18 · Batteries and backup','solar':'Stage 17 · Solar, EVA and P09 reference','power':'Stage 16 · Electrical demand, level cover and earlier layout','galley':'Stage 15 · Crew cookbook','thermal':'Stage 15 · Heating and cooling','air':'Stage 14 · Ventilation and air management','waste':'Stage 13 · Original cover, pressure and recovery','water':'Stage 12 · Earlier Zucrow design and water services','publications':'ICES 2026','primary-habitat':'Primary habitat','systems':'Systems','moon-base-challenge':'Moon Base Challenge','downloads':'Team bundles'};
 const extensions={json:"FileText",pdf:"FileText",docx:"FileText",xlsx:"FileSpreadsheet",csv:"Table2",pptx:"Presentation",zip:"Archive",html:"Network",png:"Scan",svg:"Scan",webp:"Scan",drawio:"Network",txt:"FileText"};
 let sorted={};
 const libFiles=ASTRO.files.concat(HANDOVER_FILES,FUNDING_FILES,OPERATING_FILES,CAPITAL_FILES,MATERIAL_FILES,OPS_FILES,SIM_FILES,FLOW_FILES,P11_FILES,STRUCTURE_FILES,BATTERY_FILES,SOLAR_FILES,POWER_FILES,GALLEY_FILES,THERMAL_FILES,AIR_FILES,REVIEW_FILES,WATER_FILES,FOOD_FILES,FARM_FILES.filter(([p])=>!FOOD_FILES.some(([q])=>q.split('/').pop()===p.split('/').pop())),MISSION.files,SITE_FILES,LAUNCH_FILES,LAYOUT_FILES,ASSEMBLY_FILES,MOCK_FILES,INSTRUMENT_FILES.filter(([p])=>!CONTROLS_FILES.some(([q])=>q.split('/').pop()===p.split('/').pop())),CONTROLS_FILES.filter(([p])=>!FARM_FILES.some(([q])=>q.split('/').pop()===p.split('/').pop())));
 libFiles.forEach(([path,size])=>{
  const rev=path.startsWith('primary-habitat/water/'),group=groups[path.startsWith('primary-habitat/handover/')?'handover':path.startsWith('primary-habitat/funding/')?'funding':path.startsWith('primary-habitat/operating/')?'operating':path.startsWith('primary-habitat/capital/')?'capital':path.startsWith('primary-habitat/materials/')?'materials':path.startsWith('primary-habitat/operations/')?'operations':path.startsWith('primary-habitat/integration/')?'integration':path.startsWith('primary-habitat/flow/')?'flow':path.startsWith('primary-habitat/reinforce/')?'reinforce':path.startsWith('primary-habitat/structure/')?'structure':path.startsWith('primary-habitat/battery/')?'battery':path.startsWith('primary-habitat/solar/')?'solar':path.startsWith('primary-habitat/power/')?'power':path.startsWith('primary-habitat/galley/')?'galley':path.startsWith('primary-habitat/thermal/')?'thermal':path.startsWith('primary-habitat/air/')?'air':path.startsWith('primary-habitat/waste/')?'waste':rev?'water':path.split('/')[0]],name=path.split('/').pop(),base=(rev?'P07 · ':'')+name.slice(0,name.lastIndexOf(".")),ext=name.split(".").pop();
  if(!sorted[base])sorted[base]={group,title:docnames[base]||base,items:[],ext};
  sorted[base].items.push({path,size,name,ext});
 });
 main.innerHTML='<div class="sheet">'+toolbar('Project library','Open a document in your browser or download its editable source.',outside(baseGit,ico('FolderClosed',17)+'Repository','outline'),'Reference files')+
 '<div class="filters">'+search("Find a document or format")+select("collection",Object.values(groups),"All collections")+'<span id="count"></span></div><div id="hits"></div></div>';
 filters(()=>{
  const q=el('filter').value,g=el('collection').value;
  let n=0,content='';
  Object.values(groups).forEach(group=>{
   if(g&&g!==group)return;
   let doclist='';
   Object.values(sorted).forEach(({group:gr,title,items,ext})=>{
     if(gr!==group)return;
     const visible=items.filter(x=>matches([group,title,x.name],q)).sort((a,b)=>Number(b.ext==='pdf')-Number(a.ext==='pdf'));
     if(!visible.length)return;
     n+=visible.length;
     doclist+='<div class="docrow"><div class="tileicon">'+ico(extensions[ext]||'File')+'</div><span>'+esc(title)+'</span><div class="formats">'+visible.map(x=>{
       const view=['txt','png','pdf','html','svg','webp'].includes(x.ext),h=x.ext.toUpperCase(),size=x.size>1000000?(x.size/1000000).toFixed(1)+' MB':Math.ceil(x.size/1000)+' KB';
       return '<a href="'+x.path+'" class="filetype" '+(view?'target="_blank" rel="noreferrer"':'download')+' title="'+esc(x.name)+' · '+size+'" aria-label="'+(view?'Open ':'Download ')+esc(title)+' '+h+'">'+h+ico(view?'BookOpen':'Download',15)+'</a>';
     }).join('')+'</div></div>';
   });
   if(doclist)content+='<h2 class="groupname">'+group+'</h2><div class="records">'+doclist+'</div>';
  });
  el('hits').innerHTML=content||empty();el('count').textContent=n+' of '+libFiles.length+' files';
 });
}
const routes={habitat,mission,control,systems,site,costs,plan,library};
const titles={mission:"Mission design",control:"Mission Control",habitat:"Habitat explorer",systems:"Habitat systems",site:"Operating environments",costs:"Cost planning",plan:"Work plan",library:"Project library"};
function mobile(open){el('mast').classList.toggle('show',open);el('toggle').setAttribute('aria-expanded',String(open));el('toggle').innerHTML=ico(open?'X':'Menu',22)}
el('toggle').onclick=()=>mobile(!el('mast').classList.contains('show'));
function render(){
 const page=location.hash.slice(1).split('/')[0];
 if(page==="main"){main.focus();return}
 const use=Object.hasOwn(routes,page)?page:'habitat';
 clean();clean=()=>{};mobile(false);dialog.close();
 document.title='ASTRO-USA · '+titles[use];window.scrollTo({left:0,top:0});
 $$('#nav a').forEach(a=>a.hash==='#'+use?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
 main.className='page-'+use;
 if(typeof ZR7!=='undefined'&&ZR7.handle())return;
 routes[use]();
 if(typeof ZR7!=='undefined')ZR7.context();
}
document.addEventListener('click',e=>{if(e.target.closest('#nav a'))mobile(false)});
$('.skip').addEventListener('click',e=>{e.preventDefault();main.focus()});
window.addEventListener('hashchange',render);
render();
