'use strict';
 
const missionRoot="primary-habitat/mission/";
const loadout=key=>missionRoot+key+'.csv';
const briefing=missionRoot+'ASTRO-USA_Mission_Basis.pdf';
const roomSet={H:'Central hub',B:'Commons',C:'Lab',G:'Vertical farm',D:'Utilities',E:'Entry & stores',A:'Crew corridor',M:'Ground room'};
const cams="HBCGDE".split('');
const camID=k=>'CAM 0'+(1+cams.indexOf(k));
const sim={at:Date.now(),hold:null,black:new Set(),history:[],window:'Moon',quotes:{}};
const mcTime=()=>Math.floor((Date.now()-sim.at)/1000);
const stamp=t=>[Math.floor(t/3600),Math.floor(t/60)%60,t%60].map(n=>String(n).padStart(2,'0')).join(':');
const logDemo=action=>{sim.history.unshift(stamp(mcTime())+'   '+action);sim.history.length=Math.min(6,sim.history.length)};
function navTabs(root,links,active){
 return '<div class="mnav">'+Object.entries(links).map(([k,label])=>`<a href="#${root}${k?'/'+k:''}" ${k===active?'aria-current="page"':''}>${label}</a>`).join('')+'</div>';
}
const locationMap=(focus,dest)=>`<div class="mmap"><svg viewBox="0 0 390 198" role="img" aria-label="Proposed five wings connected to the hub with a separate ground room">${[['A',75,161],['B',80,33],['C',235,105],['D',182,28],['E',171,167],['G',301,125]].map(([k,x,y])=>`<path d="M${k==='G'?'235 105':'144 99'} L${x} ${y}" stroke="#d0d6db" stroke-width="24" stroke-linecap="round"/>`).join('')}<path d="M164 91 L294 37 H337" stroke="#707c85" stroke-width="2" stroke-dasharray="4 4" fill="none"/>${[['H',144,99],['A',75,161],['B',80,33],['C',235,105],['D',182,28],['E',171,167],['G',301,125],['M',337,37]].map(([k,x,y])=>`<a href="#control/${dest==='walk'?'walk/'+k: dest==='watch'&&cams.includes(k)?'camera/'+k:dest==='watch'?'walk/'+k:'crew/'+k}" aria-label="${roomSet[k]}"><rect x="${x-18}" y="${y-17}" width="36" height="33" rx="9" fill="${k===focus?'#ffc341':'#223341'}"/><text x="${x}" y="${y+5}" text-anchor="middle" fill="${k===focus?'#111':'white'}" font-size="15" font-weight="bold">${k}</text><text x="${x}" y="${y+29}" text-anchor="middle" font-family="Inter, sans-serif" font-size="10.5" fill="#344956">${({M:'Ground',E:'Entry',G:'Farm',H:'Hub',A:'Private'})[k]||roomSet[k]}</text></a>`).join('')}</svg></div>`;
const roomUrl=(k,alt=false)=>'views/interior/'+(alt?'cam-':'')+k+(k==='B'&&sim.window!=='Moon'?'-'+sim.window.toLowerCase():'')+'.webp';
function control(){
 if(location.hash.startsWith('#control/instruments'))return instrumentPage();
 if(location.hash==='#control/cad')return assemblyPage();
 let [,section,node]=location.hash.split('/');
 const tabs={'':'Camera wall',crew:'Crew terminal',walk:'Walkthrough',windows:'Virtual windows',links:'Connections',instruments:'Instruments',kit:'Early allowances'};
 const active=Object.hasOwn(tabs,section)?section:'';
 const crew=active==='crew',watch=!active;
 let room=Object.hasOwn(roomSet,node)?node:crew?'B':active==='walk'?'H':'M';
 if(watch&&(!cams.includes(room)||section!=='camera'))room='M';
 main.innerHTML=`<div class="sheet mission mc">${toolbar(crew?'Crew terminal':'Mission Control','',`<a class="outline" href="#mission">${ico('BookOpen',16)}Mission brief</a>`,'Purdue analog   /   Simulation only')}${navTabs('control',tabs,active)}<section id="mcbody"></section></div>`;
 const host=el('mcbody');
 if(active==='windows')return windowStudy(host);
 if(active==='walk')return tour(host,room);
 if(active==='kit')return quoteDesk(host,'Control_equipment');
 if(active==='links')return connectionPanel(host);
 host.innerHTML=`<div class="ribbon"><div><span id="online"></span><b id="time"></b></div><button id="fault"></button></div>
 <div class="mcgrid"><div class="visual-block"><section id="cameras"></section><div id="readouts"></div></div>
 <aside><div class="paper"><div class="eyeline">${tag(crew?'B  /  local computer':'M  /  two operator desks')}<span class="statusTag">MOCK</span></div><h2>${crew?'Inside the commons':'Outside the habitat'}</h2>${locationMap(room,crew?'sensor':'watch')}
 <p>${crew?'Crew can see local instruments through a ground outage. Select a module to find its channels.':'The ground room is planned inside ADM. Discovery Park and Zucrow use a separate building with a restroom and break room. All locations await assignment. The dashed line represents the data link. Positions are schematic.'}</p>
 <a class="primary wide" href="#control/walk/${room}">${ico('Move3d',19)}Enter ${esc(roomSet[room].toLowerCase())}</a></div>
 <div class="paper"><h3>Exercise log</h3><div id="events"></div><p>Local demonstration only. No audio, recording, real sensors or control commands.</p></div></aside></div>`;
 const fault=el('fault');
 function connections(){
   fault.textContent=sim.hold===null?'Test ground link loss':'Restore ground link';
   el('online').textContent=sim.hold===null?(crew?'Onboard data • Ground linked':'Ground linked • Simulated'):crew?'Onboard data • Ground offline':'Ground offline • Last values held';
   el('online').parentNode.parentNode.classList.toggle('fail',sim.hold!==null);
   el('events').innerHTML=sim.history.map(line=>`<div>${esc(line)}</div>`).join('')||'<div>00:00:00   Simulation started</div>';
   const camera=(k,large=false)=>{
     const blocked=sim.hold!==null||sim.black.has(k);
     const info=sim.hold!==null?'Link lost':'View inhibited';
     return `<a href="#control${large?'':'/camera/'+k}" class="feed ${large?'large':''}" aria-label="${large?'All cameras':camID(k)+' '+roomSet[k]}">${blocked?`<b>${ico('EyeOff')} ${info}</b>`:`<img src="${roomUrl(k,true)}" alt="Illustration of ${roomSet[k]}">`}<span>${camID(k)} &nbsp; ${roomSet[k]}</span><i>SIM</i></a>`;
   };
   if(watch)el('cameras').innerHTML=room==='M'?`<div class="imagegrid">${cams.map(k=>camera(k)).join('')}</div><p class="foot">Six rendered camera positions. Select a view to inspect its route or test privacy mode. Private areas have no cameras.</p>`:
    `${camera(room,true)}<div class="subnav"><a class="textlink" href="#control">${ico('ArrowLeft')}Camera wall</a><a class="textlink" href="#control/walk/${room}">Walk inside ${ico('Move3d')}</a><button class="outline" id="privacy">${sim.black.has(room)?'Restore view':'Test privacy mode'}</button></div><p class="foot">${camID(room)} → PoE port 0${1+cams.indexOf(room)} → local gateway → ground viewer. The still image represents the proposed field of view. ${room==='E'?'Inhibit during changing.':''}</p>`;
   if(el('privacy'))el('privacy').onclick=()=>{const hide=!sim.black.has(room);if(hide)sim.black.add(room);else sim.black.delete(room);logDemo(camID(room)+(hide?' hidden':' restored'));connections();el('privacy').focus()};
   tick();
 }
 const channels=MISSION.Telemetry;
 function tick(){
   const now=mcTime(),held=sim.hold!==null&&!crew,t=Math.floor((held?sim.hold:now)/Field.dt)*Field.dt;
   const v=Field.values(t);
   el('time').textContent='T+ '+stamp(now);
   const precision=[2,3,0,1,1,1,1,1,1,1,3,1];
   const order=channels.map((r,i)=>i).sort((a,b)=>Number(channels[b][3]===room)-Number(channels[a][3]===room));
   const card=i=>{
     let [id,name,u,k,place]=channels[i];
     const history=Array.from({length:31},(_,j)=>Field.values(t-60+j*2)[i]);
     const lo=Math.min(...history),hi=Math.max(...history);
     const trace=history.map((x,n)=>`${n*3},${25-21*(x-lo)/(hi-lo||1)}`).join(' ');
     return `<a class="point ${k===room?'selected':''}" href="#control/walk/${k}" title="${esc(place)} · Enter ${roomSet[k]}"><div><b>${name}</b><small>${id}</small></div><strong>${v[i].toFixed(precision[i])} <em>${u}</em></strong><svg viewBox="0 0 90 30" aria-hidden="true"><polyline points="${trace}" fill="none" stroke="${held?'#b34d26':'#137774'}" stroke-width="2"/></svg><small>${place}</small></a>`;
   };
   const target=el('readouts');
   if(!target.children.length){
     target.innerHTML=`<div class="streambar"><h2>${crew?'Local readings':'Habitat sensors'}</h2><span id="sampleage"></span></div><div class="pointgrid"></div><p class="foot">Synthetic data every 2 s. Each trace shows 60 s on its own scale, including simulated history. Select a reading to visit its location. ${crew&&room==='M'?'Ground room has no habitat sensor.':''} <a href="#control/links">Model and units</a></p>`;
   }
   el('sampleage').textContent=(held?'STALE  ·  ':'')+stamp(t)+'   /   '+(now-t)+' s old';
   el('sampleage').classList.toggle('stale',held);
   const grid=$('.pointgrid',target);
   if(!grid.childElementCount)grid.innerHTML=order.map(card).join('');
   else for(const [n,i] of order.entries()){
     const tile=grid.children[n],tmp=document.createElement('div');tmp.innerHTML=card(i);
     $('strong',tile).innerHTML=$('strong',tmp).innerHTML;
     $('polyline',tile).setAttribute('points',$('polyline',tmp).getAttribute('points'));
     $('polyline',tile).setAttribute('stroke',$('polyline',tmp).getAttribute('stroke'));
   }
 }
 fault.onclick=()=>{sim.hold=sim.hold===null?mcTime():null;logDemo(sim.hold===null?'Ground link restored':'Link lost • Crew data local');connections()};
 connections();let timer=setInterval(tick,1000);clean=()=>clearInterval(timer);
}
function connectionPanel(host){
 host.innerHTML=`<div class="pair"><div class="paper"><h2>How the two desks connect</h2>
 <ol class="steps"><li><b>Measure in the habitat</b><p>Proposed sensor inputs go to a local controller such as an Opto 22. Publish calibrated units, channel ID, sample time and validity to a local historian. Keep protection and manual controls independent.</p></li>
 <li><b>Serve the crew first</b><p>The commons terminal reads locally. Mirror approved readings to a SIMOC Live adapter after a compatibility test. Mark a missing sample stale and show the last good time. Ground never commands the habitat in this demo.</p></li>
 <li><b>Send a read-only copy to Mission Control</b><p>Six obvious, fixed cameras use separate wired power-over-Ethernet (PoE) ports. Route approved views through a restricted local relay. A lost connection blanks video and freezes ground values. Use independent backup voice.</p></li>
 <li><b>Protect private areas</b><p>No observation inside sleeping, hygiene, changing, treatment or private call spaces. Limit the entry view to stores and inhibit during changing. Confirm masks with doors open and local indication before use. No audio or recording by default. Require campus IT and participant review before deployment.</p></li></ol>
 <a class="outline" href="#control/crew">Open local console</a></div><aside class="paper">${locationMap('M','watch')}<h2>Two separate locations</h2><p>M is inside ADM or in a proposed support building at the other sites. B is a local workstation in the habitat. The dotted connection is a proposed link. No room allocation or physical installation has been confirmed.</p><a class="primary wide" href="#control/walk/M">Visit ground room</a><a class="textlink" href="#site/drawings">A-103 · Mission Control plan</a></aside></div>
 <h2 class="groupname">Channel register</h2>${missionTable(['Tag','Reading','Unit','Node','Position','Source'],MISSION.Telemetry)}
 <div class="foot"><p>Baseline dry gas calculation uses a six-person load, 420 ppm outdoor CO₂, 20.95% outdoor O₂, 99.2 kPa, 22°C, 2.4 m effective height and 0.65 air changes per hour with a ±4.5% variation. These are illustrative Earth inputs. Each gas trace approximates a series of steady states. Other periodic signals test display behavior. They do not define operating limits.</p>
 ${download(loadout('Telemetry'),'Channel CSV')} ${outside(briefing,'Review the calculations')}</div>`;
}

function tour(host,k){
 const doors={H:['B','D','C','E','A'],C:['G','H'],G:['C'],M:['H']}[k]||['H'];
 const travel=key=>`<a class="outline" href="#control/walk/${key}">${ico('DoorOpen',16)}${roomSet[key]}</a>`;
 const cap={A:'Quiet circulation only. Cabin interiors stay private. This view exists only in the virtual tour.',H:'Choose a wing or turn toward a marked door. The rooms are illustrative and their locations can change after layout review.',C:'Continue to the crop room or return to the hub. Separate dry benches from irrigation and washdown.',G:'Three rack tiers line each wall in this rendering. Harvest reach and lamp clearance need physical trials.',B:'Look through two recessed displays behind a removable interior lining. Moon, Mars and screen-off conditions let the team plan matched human factors sessions.',D:'Allow service access and segregate water from electrical equipment. This scene does not specify routing.',E:'The entry rendering shows a single vestibule. The proposed two-bay lock and rover interface are in Surface systems.',M:'This is a proposed separate ground room. Use the network view to see how it connects to the crew.'};
 host.innerHTML=`<div class="mcgrid"><div class="visual-block"><div class="walkFrame"><canvas id="walk" tabindex="0" aria-label="Panorama. Drag to look around, arrows to turn, W to enter the nearest linked room and S to return."></canvas><div class="walkTitle"><span>360° STUDY &nbsp; / &nbsp; ${k}</span><b>${roomSet[k]}</b></div><span id="wait">Loading interior…</span><a class="doorPrompt" id="step"></a><div class="turns"><button id="left" aria-label="Turn left">↶</button><button id="right" aria-label="Turn right">↷</button><button id="recenter" aria-label="Center view">${ico('LocateFixed',18)}</button><button id="full" aria-label="Expand view">${ico('Expand',18)}</button></div></div>
 <p class="foot">Drag to look around or use arrow keys. Use a doorway below or press W to follow the prompt. S returns to the parent room. These are linked 360° viewpoints.</p>
 <div class="subnav">${doors.map(travel).join('')}</div>
 <div class="paper tourNote"><h2>${roomSet[k]}</h2><p>${cap[k]}</p>${k==='B'?`<div class="subnav" id="tv"><a class="textlink" href="#control/windows">Inspect windows</a>${['Moon','Mars','Off'].map(s=>`<button data-scene="${s}" class="outline">${s}</button>`).join('')}</div><a href="#control/crew" class="textlink">Use crew terminal ${ico('ChevronRight')}</a>`:k==='E'?'<a class="textlink" href="#mission/field">Inspect rover transfer</a>':''}</div></div>
 <aside><div class="paper"><h2>Walkthrough map</h2>${locationMap(k,'walk')}<div class="jump">${Object.entries(roomSet).map(([id,n])=>`<a href="#control/walk/${id}" ${k===id?'aria-current="page"':''}><span>${id}</span>${n}${ico('ChevronRight',16)}</a>`).join('')}</div>${cams.includes(k)?`<a class="primary wide" href="#control/camera/${k}">Check ${camID(k)}</a>`:`<a class="primary wide" href="#control">Camera wall</a>`}</div></aside></div>`;
 const c=el('walk'),ctx=c.getContext('2d',{alpha:false}),img=new Image(),step=el('step');
 let yaw=0,pitch=.06,drag,raf=0,ready=false,stopped=false;
 const frame=c.parentElement,pi=Math.PI;
 const draw=()=>{
  raf=0;if(!ready||stopped)return;
  const w=Math.max(1,Math.min(1420,Math.round(c.clientWidth*1.4))),h=Math.max(1,Math.round(w*c.clientHeight/(c.clientWidth||1)));
  if(w!==c.width||h!==c.height){c.width=w;c.height=h}
  const focal=Math.max(.49*w,.53*h),size=img.width/(2*pi);
  // Cylindrical horizontal projection. Each slice wraps independently at the panorama seam.
  for(let i=0;i<w;i++){
   const tx=(i-w/2)/focal,x=(.5+(yaw+Math.atan(tx))/(2*pi)+1)%1*img.width;
   const dh=size*2*Math.atan(.5*h/focal/Math.hypot(1,tx));
   const top=Math.max(0,Math.min(img.height-dh,img.height/2+pitch*size-dh/2));
   ctx.drawImage(img,x,top,Math.max(.7,size/focal/(1+tx*tx)),dh,i,0,1,h);
  }
  const near=k==='H'?doors[((Math.round(yaw*5/(2*pi))%5)+5)%5]:k==='C'&&Math.cos(yaw)<0?'H':doors[0];
  step.href='#control/walk/'+near;step.innerHTML=ico('DoorOpen',16)+(k==='M'?'Jump to ':'Go to ')+roomSet[near];
 };
 function schedule(){if(!raf)raf=requestAnimationFrame(draw)}
 function look(a,b=0){yaw=(yaw+a+2*pi)%(2*pi);pitch=Math.max(-.78,Math.min(.78,pitch+b));schedule()}
 function load(){
   ready=false;el('wait').hidden=false;
   img.onload=()=>{if(stopped)return;ready=true;el('wait').hidden=true;schedule()};
   img.onerror=()=>{if(!stopped)el('wait').textContent='View unavailable. Choose a different stop.'};
   img.src=roomUrl(k);
   $$('[data-scene]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.scene===sim.window));
 }
 $$('[data-scene]').forEach(b=>b.onclick=()=>{sim.window=b.dataset.scene;logDemo('Screen • '+sim.window);yaw=0;pitch=.06;load()});
 c.onpointerdown=e=>{drag=e;c.setPointerCapture(e.pointerId);c.focus({preventScroll:true})};
 c.onpointermove=e=>{if(drag){look((drag.clientX-e.clientX)*2/c.clientWidth,(drag.clientY-e.clientY)*1.4/c.clientHeight);drag=e}};
 c.onpointerup=c.onpointercancel=c.onlostpointercapture=()=>drag=null;
 el('left').onclick=()=>look(-pi/5);el('right').onclick=()=>look(pi/5);
 el('recenter').onclick=()=>{yaw=0;pitch=.06;schedule()};
 function expand(){frame.classList.toggle('big');el('full').setAttribute('aria-label',frame.classList.contains('big')?'Exit expanded view':'Expand view');c.focus({preventScroll:true});schedule()}
 el('full').onclick=expand;
 function key(e){
   if(e.key==='Escape'&&frame.classList.contains('big'))return expand();
   if(e.target!==c||e.altKey||e.metaKey||e.ctrlKey)return;
   const commands={arrowleft:()=>look(-.19),arrowright:()=>look(.19),arrowdown:()=>look(0,.12),arrowup:()=>look(0,-.12),w:()=>step.click(),s:()=>{location.hash='#control/walk/'+(k==='G'?'C':'H')},home:el('recenter').onclick};
   if(Object.hasOwn(commands,e.key.toLowerCase())){e.preventDefault();commands[e.key.toLowerCase()]()}
 }
 const resize=new ResizeObserver(schedule);resize.observe(c);document.addEventListener('keydown',key);
 clean=()=>{stopped=true;resize.disconnect();cancelAnimationFrame(raf);document.removeEventListener('keydown',key)};
 load();c.focus({preventScroll:true});
}
function quoteDesk(host,key){
 const crew=key==='Control_equipment',rows=MISSION[key],q=sim.quotes;
 host.innerHTML=`<div class="paper"><h2>${crew?'Early ground and crew allowances':'Surface equipment and farm prototypes'}</h2><p>${crew?'Two ground desks, one local terminal, six observation zones and one spare camera. Each row maps to the indoor and outdoor cost alternatives. Choose one project option.':'Prototype quantities include two analog suits and one parked transfer test article. Price the yard as an engineered package and avoid double counting supplier scope. Farm rows are unit prototypes.'} Enter unit quotes in USD. Blank values stay unpriced. Export before reloading.</p><div class="subnav">${download(loadout(key),'Blank quote CSV')}<button class="primary" id="outquote">Export entries</button></div><div id="costread"></div></div>
 ${crew?'<p><a class="textlink" href="#control/instruments">Use the Stage 08 tag schedule and prices →</a> The early rows below overlap the current budget. Keep the two estimates separate.</p>':''}<div class="tabular"><table><thead><tr><th>Tag</th><th>Item and scope</th><th>Count</th><th>${crew?'Cost IDs':'Package'}</th><th>Unit USD</th><th>Extended</th></tr></thead><tbody>${rows.map(([id,name,n,u,period,pack,loc,maint])=>`<tr><td class="mono">${id}</td><td><b>${esc(name)}</b><small>${esc(loc)}</small><small>${esc(maint)}</small></td><td>${n} ${u}<small>${period}</small></td><td>${esc(pack)}</td><td><input class="mcprice" data-quote="${id}" value="${q[id]??''}" type="number" min="0" max="999999999" step="0.01" placeholder="Open" aria-label="${id} unit price"></td><td id="tot${id}"></td></tr>`).join('')}</tbody></table></div>`;
 const cash=n=>n.toLocaleString('en-US',{style:'currency',currency:'USD'});
 function calc(){
  const sums={Build:0,Annual:0};let open=0;
  for(const [id,,n,,period] of rows){
   const price=q[id];if(price===undefined){open++;el('tot'+id).textContent='—'}
   else{el('tot'+id).textContent=cash(n*price);sums[period]+=n*price}
  }
  el('costread').textContent=`${open} open lines  ·  Priced build ${cash(sums.Build)}  ·  Priced annual ${cash(sums.Annual)}`;
 }
 $$('[data-quote]').forEach(b=>b.oninput=()=>{if(!b.validity.valid||b.value==='')delete q[b.dataset.quote];else q[b.dataset.quote]=Number(b.value);calc()});calc();
 el('outquote').onclick=()=>{
   const data=[MISSION[key+'_columns'].concat('Extended USD'),...rows.map(row=>{const r=[...row],p=q[r[0]];r[8]=p??'';return r.concat(p===undefined?'':(r[2]*p).toFixed(2))})];
   const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+data.map(r=>r.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv'}));a.download=key+'_estimate.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
 };
}

function windowStudy(host){
 host.innerHTML=`<div class="pair"><div class="paper"><div class="eyeline">${tag('B  /  Commons end wall')}<span class="statusTag">SIMULATED</span></div>
 <img class="panelPic" id="portView" width="1200" height="660" alt="Two simulated interior windows" style="height:auto">
 <div id="portControls" class="subnav">${['Moon','Mars','Off'].map(v=>`<button class="outline" data-window="${v}">${v}</button>`).join('')}<a href="#control/walk/B" class="textlink">Stand in the commons ${ico('Move3d',16)}</a></div>
 <p id="sceneNote"></p></div>
 <aside class="paper"><h2>Two windows inside the hull</h2><p>Each rounded opening looks through a dark recess at a larger display. A continuous scene spans both apertures. The hidden area between them preserves the horizon and the sill hides the electronics.</p>
 <svg viewBox="0 0 318 203" role="img" aria-label="Conceptual section from crew space through a tapered light baffle, recessed display and service cavity to the opaque outer hull" style="width:100%;background:#f4f6f8;border-radius:9px">
 <g stroke="#405368" stroke-width="1.5"><path d="M278 12 Q302 95 278 189" fill="none" stroke-width="10"/>
 <path d="M130 20V61L192 46M130 182V141L192 156" fill="none" stroke-width="11"/><path d="M195 38 V164" stroke="#f3aa0c" stroke-width="7"/><path d="M201 38H217V164H201Z" fill="#c3d0d7"/>
 <path d="M37 101L193 50V152Z" fill="#ffdf7a" opacity=".38"/><path d="M35 101 L191 51 M35 101 L191 151" fill="none" stroke-dasharray="3 4"/><circle cx="35" cy="101" r="5" fill="#183842"/></g>
 <g font-size="12" fill="#193340" font-family="Inter"><text x="11" y="25">Inner lining</text><text x="14" y="128">Crew</text><text x="142" y="104">0.20 m</text><text x="173" y="23">Display</text><text transform="translate(240 147) rotate(-90)">Service space</text><text transform="translate(273 139) rotate(-90)">Solid hull</text><text x="11" y="176">Baffle &amp; trim</text></g></svg>
 <p>Test a 790 × 400 mm opening, a 200 mm recess and a 960 × 540 mm active display. Dimensions are approximate. Verify all six seated sightlines and adjust the reveal to avoid exposing an edge.</p></aside></div>
 <div class="paper tourNote"><h2>Service and study protocol</h2><p>Keep the wall removable from the cabin. Allow a technician to withdraw a secured cassette and reach the rear connectors without opening the hull. Plan protected power, cable restraint, airflow to the equipment return and temperature monitoring. Measure watts, surface heat and glare at the brightest setting. Maintain independent emergency lighting and a separate real exterior view.</p>
 <p>Keep the small SIM indicator visible. Give the crew immediate blackout control. Counterbalance the order of Moon, Mars and blank-screen periods, holding room lighting and schedule constant. Log eye-level illumination, visual comfort, perceived confinement, sleep and workload only under an approved protocol. The flat images provide no head-tracked parallax.</p>
 <div class="subnav"><a class="textlink" href="#control/kit">Equipment line MC09</a><a class="textlink" href="#control/camera/B">Commons camera</a></div></div>`;
 function show(scene){
   sim.window=scene;
   el('portView').src=roomUrl('B').replace('/B','/window-B');
   el('portView').alt='Recessed simulated windows in the commons • '+scene;
   el('sceneNote').textContent=scene==='Off'?'Both screens are dark. The independent scene indicator and room lighting remain visible.':'Synthetic '+(scene==='Mars'?'Martian terrain':'lunar terrain with Earth above the horizon')+'. The same scene appears in the walkthrough and mock camera view.';
   $$('[data-window]').forEach(b=>b.setAttribute('aria-pressed',scene===b.dataset.window));
 }
 $$('[data-window]').forEach(b=>b.onclick=()=>{show(b.dataset.window);logDemo('Window scene • '+sim.window)});
 show(sim.window);
}
