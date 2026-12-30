'use strict';
// All functions run offline. CAD cameras never request access to a device.
const FarmLab=(()=>{
 const {banks,crew,ratio}=FARM10;
 const stations=[...ZUCROW_ONE.layout.bays,{tag:'HUB',mid:[0,0],use:'Central junction'},{tag:'AL',mid:[33.645,0],use:'Airlock'}].sort((a,b)=>a.tag.localeCompare(b.tag));
 const passages=ZUCROW_ONE.links.map(([,tag,,g,use,x,y,z,yaw,len])=>({tag,mid:[x,y],z,yaw,len,use,g}));
 const positions=stations.concat(passages);
 function size(usable=.90,food=50,failed=1,optional=false){
    const trial=optional?44*.96:0;
    const duty=Math.max(25*6,food*6);
    const bays=Math.ceil((duty/usable-trial)/9.6-1e-9)+failed;
    const area=((bays-failed)*9.6+trial)*usable;
    return {bays,area,trial,duty,active:((26-failed)*9.6+trial)*usable,positions:bays+16,delta:bays-26,
      racks:bays*10+(optional?44:0)};
 }
 const layers={Complete:null,Water:['Water','Channels','Controls'],Lighting:['Light','Frame'],Frame:['Frame']};
 Object.assign(ASSEMBLY.colors,TOWER10.colors);
 for(const [k,v] of Object.entries(layers)){
    const id='T10'+k;
    ASSEMBLY.parts[id]=TOWER10.parts.filter(a=>!v||v.includes(a[0])).map(a=>a.slice(1));
    ASSEMBLY.scenes[id]=[[id,id,0,0,0,0,1,0]];
 }
 function air(bays=20,alive=.9,pq=ratio,extraO=0,extraC=0){
    const a=bays*9.6*alive,o=crew[0]+extraO,c=crew[1]+extraC;
    const cap=a/25*crew[0]/6,kg=pq*32/44;
    const remove=Math.min(c,cap/kg),produce=remove*kg;
    return {a,o,c,cap,produce,remove,needO:Math.max(0,o-produce),needC:Math.max(0,c-remove),oPct:Math.min(100,100*produce/o),cPct:100*remove/c,pq99:.99*o*44/(32*c),extra:Math.max(0,.99*o/kg-c),full:o*44/(32*c)};
 }
 function reserve(hours,down=1,extraO=0,extraC=0){
    const o=(crew[0]+extraO)*1.15,c=(crew[1]+extraC)*1.15;
    const time=hours/24,supply=(2-down)*9.2,scrub=(3-down)*3.7;
    return {o,c,supply,scrub,oxygen:time*o,uptake:time*c,water:time*o*9/8,drink:time*(crew[2]+crew[3])*1.15,pass:o<=supply&&c<=scrub};
 }
 function loads(n,light,hours,gravity){
    const power=.96*light/(2.5*.8),head=1500*gravity+4000;
    return {power,head,hydraulic:head*.0001,fall:gravity*15,lit:n*(power+37)/1000,kwh:n*(power*hours+37*24)/1000,dli:.0036*hours*light};
 }
 function interlock(s,action){
    if(action==='reset')return s.fault? s:{fault:'',trip:false};
    if(action==='clear')return {fault:'',trip:s.trip};
    return {fault:action,trip:true};
 }
 const camera=(tag,reverse=false,pan=0,tilt=.13,zoom=1,mount=null)=>{
    const {mid:[x,y],len,yaw:axis}=positions.find(b=>b.tag===tag);
    if(len){
       const offset=(reverse?-1:1)*(len/2-.20);
       return {walk:true,target:axis?[x,y+offset,3.11]:[x-offset,y,3.11],yaw:(axis?Math.PI:-Math.PI/2)+(reverse?Math.PI:0)+pan,pitch:tilt,zoom};
    }
    const m=reverse?-1:1,lock=tag==='AL',d=tag==='HUB'?1.36:lock?2.03:3.55;
    const target=mount||(lock?[x-m*d,y,3.24]:[x,y-m*d,3.24]);
    const yaw=(lock?-Math.PI/2:0)+(reverse?Math.PI:0)+pan;
    return {walk:true,target,yaw,pitch:tilt,zoom};
 };
 function paint(canvas,draw,mesh,cam){
    const w=Math.max(240,Math.min(1620,Math.round(canvas.clientWidth*1.6))),h=Math.round(w*canvas.clientHeight/Math.max(1,canvas.clientWidth));
    if(!h)return;
    canvas.width=w;canvas.height=h;
    const scale=(cam.walk?w*.57:Math.min(w/1480,h/2220))*cam.zoom;
    const pic=draw(mesh,{...cam,scale},w,h);
    canvas.getContext('2d').putImageData(new ImageData(pic.image,w,h),0,0);
 }
 // Include the adjacent sections. A short transfer section alone has no wall within the camera frustum.
 const interior=id=>{
    const s=passages.find(b=>b.tag===id);
    if(!s)return HabitatCAD.geometry('ZR1',{mode:'detail',focus:id});
    const key='GALLERY'+id;
    if(!ASSEMBLY.scenes[key])ASSEMBLY.scenes[key]=ZUCROW_ONE.scene.filter(([tag,g,x,y])=>
        Math.abs(x-s.mid[0])<(s.yaw?5:15)&&Math.abs(y-s.mid[1])<(s.yaw?15:5));
    return HabitatCAD.geometry(key);
 };
 const booth=HabitatCAD.renderer();
 function preview(canvas,id,mount){
    const aim=({HUB:[0,.47],'U-A5':[.32,.57],'U-B4':[0,.74],'F-A1':[.92,.61],'C-A6':[0,.45],AL:[0,.58]})[id];
    paint(canvas,booth,interior(id),camera(id,false,...aim,1,mount));
 }
 return {air,reserve,size,loads,stations,positions,passages,banks,layers,preview,paint,camera,interior,interlock};
})();

function farmPage(route){
 const F=FarmLab,dir='primary-habitat/farm/';
 const pages={tower:'Tower CAD',air:'Crew air',backup:'ECLSS backup',ops:'Tower controls',cost:'Costs',size:'Size for six',views:'CAD cameras'};
 const page=Object.hasOwn(pages,route)?route:'tower',cam=page==='views';
 const path=k=>k==='views'?'#control/views':'#habitat/farm/'+k;
 const link=(href,t)=>`<a class="textlink" href="${href}">${t} →</a>`;
 const doc=(k,t)=>download(dir+k,t),csv=(k,t)=>doc(k+'.csv',t);
 const buttons=(id,vs)=>vs.map(([k,n])=>`<button id="${id+k}" type="button">${n}</button>`).join('');
 const opts10=vs=>vs.map(([k,n])=>`<option value="${k}">${n}</option>`).join('');
 const choose=(id,label,vs)=>`<label>${label}<select id="${id}">${opts10(vs)}</select></label>`;
 const range=(id,l,a,b,v,s=1)=>`<label>${l}<output id="${id}O"></output><input id="${id}" type="range" min="${a}" max="${b}" step="${s}" value="${v}"></label>`;
 const fmt=(v,p=2)=>v.toLocaleString('en-US',{maximumFractionDigits:p});
 const stats=rows=>`<dl class="fStats">${rows.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl>`;
 const steps=rows=>`<dl class="fRows">${rows.map(([a,b])=>`<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl>`;
 const meter=(n,t,label)=>`<div class="fMeter"><div><b>${t}</b><strong>${fmt(n,1)}%</strong></div><div class="fRail"><i style="width:${n}%"></i></div><small>${label}</small></div>`;
 const put=(id,s)=>el(id).innerHTML=s,val=id=>+el(id).value;
 const nav=Object.entries(pages).map(([k,v])=>`<a href="${path(k)}" ${k===page?'aria-current="page"':''}>${v}</a>`).join('');
 main.innerHTML=`<div class="sheet f10">${toolbar(cam?'Inside the habitat':'Hydroponics & crew air','',outside(cam?'primary-habitat/food/ASTRO-USA_Food.pdf':dir+'ASTRO-USA_Farm.pdf','Review drawings','outline')+`<a class="primary" href="${cam?'#control/ground/cameras':'#habitat/assembly'}">${cam?'Camera desk':'3D assembly'} →</a>`,cam?'STAGE 11   /   ZUCROW   ·   ZR1 P05':'ARCHIVE   /   STAGE 10   ·   P04')} <nav class="fNav"><a href="#habitat/food">P11 · Current crop plan →</a>${nav}</nav><div id="fBody"></div>
 <section class="paper fPack"><h2>Stage 10 archive</h2><p>The T10 comparisons use the previous bay size and historical gas ratio. Current CAD previews show ZR7 P11.</p><div class="subnav">${doc('ASTRO-USA_Tower.zip','T10 STEP')}${doc('ASTRO-USA_ZR1_P04.zip','Habitat STEP')}${doc('Stage10-Review.zip','DXF & schedules')}${csv('Tower-BOM','Parts & labor')}${csv('Farm-sources','Evidence')}</div><p>Preliminary Earth analog design. Stage 21 will resize the layout around six people, food production, air and essential rooms. The team still needs measured gas exchange, electrical and structural review, and hardware tests before occupied use.</p>
 <details><summary>Evidence and assumptions</summary>${FARM10.refs.map(([id,t,n,url])=>`<p><b>${id}</b> · ${outside(url.startsWith('..')?dir+url:url,t)} — ${n}</p>`).join('')}</details></section></div>`;
 const hero=(tag,title,content)=>`<section class="fHero"><div class="fSmall">${tag}</div><h2>${title}</h2>${content}</section>`;
 const panel=(title,body)=>`<aside class="paper"><h2>${title}</h2>${body}</aside>`;
 const pair=(a,b)=>`<div class="fPair">${a}${b}</div>`;
 const summary=(title,body)=>`<section class="paper fBelow"><h2>${title}</h2>${body}</section>`;
 const kind=page==='air'||page==='backup';
 if(cam||page==='tower'){
    const angles=[['L','↶ Left'],['R','Right ↷'],['Up','↑'],['Dn','↓'],['Minus','−'],['Plus','+'],['Home','Reset']];
    const switches=cam?buttons('fv',[['Prev','Previous'],['Next','Next'],['Rev','Reverse view']]):buttons('fv',Object.keys(F.layers).map(k=>[k,k]));
    const box=`<section class="fModel"><div class="fRibbon"><b id="fID"></b><span>${cam?'VIRTUAL · CAD ONLY':'T10  /  mm'}</span></div><canvas class="${cam?'fLens':''}" id="fScene" tabindex="0" aria-label="${cam?'Interior perspective':'3D tower'} · Drag or use arrow keys"></canvas><div class="fKeys">${buttons('fv',angles)}</div></section>`;
    const selector=cam?choose('fCategory','View group',[[0,'42 primary positions'],[1,'130 passage sections']])+choose('fStation','Module',F.positions.map(b=>[b.tag,b.tag+' · '+b.use])):'';
    const ctl=`${selector}<div class="fBtns">${switches}</div><div id="fDesc"></div>`;
    put('fBody',pair(box,panel(cam?'Inspect a module':'Three-tier tower',ctl))+summary(cam?'Camera policy':'Where the towers fit',cam?
      `<p>These are virtual viewpoints in an empty design model. The crew console retains six permission-controlled indoor previews. Sleeping quarters and private areas have no installed cameras in the plan. No recording, microphone or live connection. Several modules have only equipment envelopes until their design reviews.</p>${link('#control/crew/cameras','Crew camera permissions')}`:
      `${stats([['Farm bays','26 × 10'],['Projected canopy','249.6 m²'],['Central aisle','2.24 m'],['Walkway credit','0 m²']])}<p>Five frames line each wall between the two end doors. Split frames pass the 1 m opening end-on in the clearance model. The passage study puts 135 displaced storage units back first. Another 44 towers fit 35 fixed slots on paper. Prove support, headroom, spills, temporary storage and emergency access before adding them.</p><div class="subnav">${csv('Tower-locations','304 locations')}${csv('Gallery-audit','Walkway audit')}${csv('T10-transit','Door sweeps')}${link('#control/views/F-A1','Look inside F-A1')}</div>`));
    let pos=location.hash.split('/')[2],which=F.positions.some(b=>b.tag===pos)?pos:'F-A1',rev=false,layer='Complete',mesh,yaw,pitch,zoom,drag;
    const node=el('fScene'),draw=HabitatCAD.renderer();
    function render(){
      const camera=cam?F.camera(which,rev,yaw,pitch,zoom):{yaw,pitch,zoom,target:[0,0,950]};
      F.paint(node,draw,mesh,camera);
    }
    function reset(){yaw=cam?0:.49;pitch=cam?.14:.27;zoom=1;render()}
    function loadScene(){
      mesh=cam?F.interior(which):HabitatCAD.geometry('T10'+layer);
      if(cam){
        const b=F.positions.find(b=>b.tag===which),bank=FOOD11.assign[which];
        const priv=Object.hasOwn(ZUCROW_ONE.cabin.crew,which);
        const station=INSTRUMENTS.cameras.find(r=>r[1]===which&&r[3]==='Inside');
        const group=b.len?F.passages:F.stations;
        el('fCategory').value=b.len?'1':'0';
        el('fStation').innerHTML=opts10(group.map(k=>[k.tag,k.tag+' · '+k.use]));
        el('fStation').value=which;
        put('fID',which+'  /  '+(rev?'B → A':'A → B'));
        el('fvRev').setAttribute('aria-pressed',rev);
        put('fDesc',`<h3>${b.use}</h3>${steps([['Position',(group.indexOf(b)+1)+' of '+group.length],['Center X, Y',b.mid.join(', ')+' m'],['Planned camera',priv?'None · private':station?station[0]:'None']])}
          <p>${priv?'Two-person sleep space. This CAD view contains no crew data.':bank?FOOD11.crops[bank.i].name+' · '+bank.active+' of 20 trays · 1.60 m aisle.':which==='ECL-01'?'Six equipment reservations. These blocks show space claims only.':'Drag to look around or reverse the view to check the opposite approach.'}</p>
          ${b.len?link('#habitat/assembly','Inspect gallery connections'):link('#control/instruments/map/'+which,'View sensor tags')}`);
      }else{
        Object.keys(F.layers).forEach(k=>el('fv'+k).setAttribute('aria-pressed',layer===k));
        put('fID','T10   /   '+layer.toUpperCase());
        const hint={Complete:'Drag the model to rotate it. The front faces the aisle. Remove a single tower for servicing.',Water:'Blue marks supply, orange marks the gravity return. Fittings and pump are envelopes. No shared sump.',Lighting:'Three compact bars sit above the channels. The 100 W option needs thermal and light mapping.',Frame:'The 20 main stock lengths sit on a 1.16 × 0.40 m footprint. Verify joints, loads and restraints.'};
        put('fDesc',`<p>${hint[layer]}</p>${steps([['Envelope','1,160 × 400 × 1,900 mm'],['Sites','30 in six channels'],['Total charge','30 L'],['Projected area','0.96 m²'],['Model','92 solids']])}${link(path('air'),'Check the six-person air balance')}`);
      }
      reset();
    }
    if(cam){
      el('fCategory').onchange=()=>{which=val('fCategory')?F.passages[0].tag:'F-A1';rev=false;loadScene()};
      const jump=n=>{const a=val('fCategory')?F.passages:F.stations;which=a[(a.findIndex(b=>b.tag===which)+n+a.length)%a.length].tag;rev=false;loadScene()};
      el('fStation').onchange=e=>{which=e.target.value;rev=false;loadScene()};
      el('fvPrev').onclick=()=>jump(-1);el('fvNext').onclick=()=>jump(1);
      el('fvRev').onclick=()=>{rev=!rev;loadScene()};
    }else for(const k of Object.keys(F.layers))el('fv'+k).onclick=()=>{layer=k;loadScene()};
    function shift(dx,dy,factor=1){yaw+=dx;pitch=Math.max(-1.35,Math.min(1.35,pitch+dy));zoom=Math.max(.55,Math.min(3,zoom*factor));render()}
    const move={L:[-.25,0],R:[.25,0],Up:[0,-.15],Dn:[0,.15],Minus:[0,0,.8],Plus:[0,0,1.25]};
    for(const [k,p] of Object.entries(move))el('fv'+k).onclick=()=>shift(...p);
    el('fvHome').onclick=reset;
    node.onkeydown=e=>{const k=({ArrowLeft:'L',ArrowRight:'R',ArrowUp:'Up',ArrowDown:'Dn','+':'Plus','-':'Minus'})[e.key];if(k){e.preventDefault();shift(...move[k])}};
    node.onpointerdown=e=>{drag=e;node.setPointerCapture(e.pointerId)};
    node.onpointermove=e=>{if(drag){shift((e.clientX-drag.clientX)*.008,(e.clientY-drag.clientY)*.006);drag=e}};
    node.onlostpointercapture=node.onpointercancel=node.onpointerup=()=>drag=null;
    loadScene();
    const ro=new ResizeObserver(render);ro.observe(node);clean=()=>ro.disconnect();
    return;
 }

 if(kind){
    const plant=page==='air';
    const options=plant?range('fBay','Active air bays',0,20,20)+range('fAvail','Usable canopy',0,100,90)+choose('fPQ','Net mol O₂ / mol CO₂',[[0,'NASA chamber ratio · 1.005'],[1,'Carbohydrate balance · 1.000'],[2,'Required ratio · hypothetical']]):
    choose('fTime','Outage duration',[[72,'72 hours'],[24,'24 hours'],[168,'7 days'],[336,'14 days']])+choose('fLoss','Equipment unavailable',[[1,'One generator and one scrubber'],[0,'All equipment available'],[2,'Two generators and two scrubbers']]);
    put('fBody',pair(hero(plant?'06 CREW    ·    DAILY MASS BALANCE':'ECL-01    ·    ZERO BIOLOGICAL CREDIT',plant?'Can plants cover the crew?':'Independent backup','<div id="fResult" aria-live="polite"></div>'),
       panel(plant?'Plant contribution':'Failure case',options+`<details open><summary>Other loads per day</summary>${range('fO','Additional O₂ demand',0,2,0,.05)}${range('fC','Additional CO₂ source',0,2,0,.05)}</details><p>Include measured reactor, waste and fungal loads here. Both start at zero.</p>`))+
       summary(plant?'How to close the gap':'What still needs testing',plant?
       `<p id="fTarget"></p><p>The reference uses 540 kg O₂ per 739 kg CO₂ from NASA’s mixed crop trials. The 25 m²/person area check assumes strong light. Actual crop choices, harvests, dark respiration, rejected biomass and airflow can change the result. The target ratio is a test requirement. It has no measured performance credit.</p>
       ${stats([['High light','200 towers'],['Daily light','35 mol/m²'],['Food trial','60 towers'],['Farm power','52.34 kW']])}
       <p>Four 5-bay banks start six hours apart. Three are lit at once for 18 hours per bank. Two of three food banks run at once. Balance these flows with a monitored gas buffer and independent ECLSS. Neither daily averages nor this schedule proves continuous air quality. Track nitrogen and leaks separately.</p>
       <div class="subnav">${link(path('backup'),'Test full backup')}${csv('Plant-air','Gas cases')}${csv('Lighting-banks','Bank schedule')}${csv('Daily-loads','Hourly power')}</div>`:
       `<p>Size the independent system for loss of the crops and BLiSS bioreactors. The screen uses two 9.2 kg/day oxygen generator equivalents and three 3.7 kg/day CO₂ scrubber equivalents at 2 mmHg. Venting scrubbers get zero oxygen recovery credit. Verify regeneration, disposal, power, cooling, mixing and trace cleanup before claiming redundancy.</p><p>A stored oxygen reserve and electrolysis feed are alternative supply paths. The stored oxygen case still requires independent CO₂ removal and powered circulation. Separate critical sensors, utilities and backup hardware across failure zones. Service blocks in ECL-01 are planning space only.</p>
       <div class="subnav">${link('#habitat/assembly/backup','Inspect ECL-01')}${csv('Air-reserve','Outage inventory')}${csv('Backup-allocation','Equipment targets')}</div>`));
    function update(){
       const x=val('fO'),y=val('fC');put('fOO',fmt(x)+' kg');put('fCO',fmt(y)+' kg');
       if(plant){
         const b=val('fBay'),v=val('fAvail');
         const pq=[FARM10.ratio,1,F.air(b,v/100,1,x,y).full][val('fPQ')];
         const a=F.air(b,v/100,pq,x,y);
         put('fBayO',b+' / 20');put('fAvailO',v+'%');
         put('fResult',`<p>${val('fPQ')===2?'Required exchange ratio · unproven':'Screening estimate · 99% goal for each gas'}</p>
         ${meter(a.oPct,'O₂ supplied by plants',fmt(a.produce,3)+' of '+fmt(a.o,3)+' kg/day needed')}
         ${meter(a.cPct,'CO₂ taken up by plants',fmt(a.remove,3)+' of '+fmt(a.c,3)+' kg/day released')}
         ${stats([['Effective area',fmt(a.a)+' m²'],['Net mol ratio',fmt(pq,4)],['O₂ shortfall',fmt(a.needO,3)+' kg/d'],['CO₂ left',fmt(a.needC,3)+' kg/d']])}`);
         put('fTarget',`For 99% oxygen coverage, the plants need at least <b>${fmt(a.pq99,4)} mol O₂ per mol CO₂</b> if they consume all available CO₂. ${a.cap<.99*a.o?'Available canopy also falls short of the area target.':a.extra>.0001?'At the selected ratio this would require another '+fmt(a.extra,3)+' kg/day of CO₂ from a verified source. Include any oxygen used to produce it.':'Check the CO₂ target separately and confirm both rates over complete crop cycles.'}`);
       }else{
         const time=val('fTime'),a=F.reserve(time,val('fLoss'),x,y);
         put('fResult',`<p class="fAlert">${a.pass?'Daily rate screen passes':'Capacity shortfall'} · 15% design margin</p>
         ${meter(Math.min(100,100*a.supply/a.o),'O₂ generation',fmt(a.supply)+' available / '+fmt(a.o,3)+' required · kg/day')}
         ${meter(Math.min(100,100*a.scrub/a.c),'CO₂ removal',fmt(a.scrub)+' available / '+fmt(a.c,3)+' required · kg/day')}
         <div class="fSmall">${time} HOURS   /   INDEPENDENT RESERVE TARGETS</div>
         ${stats([['Stored oxygen',fmt(a.oxygen,3)+' kg'],['CO₂ capacity',fmt(a.uptake,3)+' kg'],['Electrolysis feed',fmt(a.water,3)+' kg'],['Crew water',fmt(a.drink)+' L']])}`);
       }
    }
    el('fBody').oninput=update;update();return;
 }
 if(page==='size'){
    put('fBody',pair(hero('STAGE 21 INPUT   /   CAPACITY ONLY','How many farm bays?', '<div id="fSuggest" aria-live="polite"></div>'),
      panel('Sizing assumptions',range('fArea','Food area per person · m²',30,75,50)+range('fUse','Usable canopy',60,100,90)+range('fOffline','Unavailable bays',0,4,1)+choose('fLinks','Passage towers',[[0,'None · base plan'],[1,'All 44 · conditional only']])+'<p>Six crew, ten towers per bay. Default food area is the NASA planning estimate [A1]. Other values test sensitivity.</p>'))+
      summary('What a smaller or larger plan must preserve','<p>Food crops also exchange gases. Use the greater of the food and oxygen area requirements for this first check. Count each square metre once. This assumes every crop has suitable space and light. It cannot predict a diet, gas balance or site fit. Check the oxygen shortfall separately.</p><p>Keep the 16 other primary positions for now, including three two-person cabins, independent ECLSS, crew support, science, utilities, the hub, airlock and one remaining mission bay. Stage 21 will compare alternatives, check service and emergency routes and rerun the changed loads before the Stage 23 model update.</p><div class="subnav">'+csv('Sizing-screen','Bay scenarios')+link(path('air'),'Check gas balance')+'</div>'));
    function resize(){
      const a=val('fArea'),u=val('fUse'),f=val('fOffline'),b=F.size(u/100,a,f,val('fLinks'));
      put('fAreaO',a);put('fUseO',u+'%');put('fOfflineO',f);
      put('fSuggest',`<p>Exploratory count · the archived study uses 26 farm bays. P11 uses 66</p>${meter(100*Math.min(1,b.active/b.duty),'Current area coverage',fmt(b.active)+' of '+fmt(b.duty)+' m² required')}
      ${stats([['Candidate farm bays',b.bays],['Change from 26',(b.delta>0?'+':'')+b.delta],['Total positions',b.positions],['Effective area',fmt(b.area)+' m²']])}
      <p>Allow ${b.racks} racks at 0.96 m² each. Deduct ${f} full bay outages and apply ${u}% utilization. ${b.trial?'Assumes all conditional link positions pass review.':'No walkway production assumed.'}</p>`);
    }
    el('fBody').oninput=resize;resize();return;
 }
 const scopes=FARM10.cost;
 if(page==='cost'){
    const rows=scopes.map((a,i)=>[i,a[0]+' · '+a[1]+' towers']);
    put('fBody',pair(hero('USD   /   PRELIMINARY ESTIMATE','Tower hardware & labor','<div id="fCalc"></div>'),
       panel('Cost assumptions',choose('fSize','Installation',rows)+range('fRate','Electricity · cents/kWh',5,35,13.7,.1)+`<p>Materials cover extrusion, cuts, channels, end fittings, pump allowance and a lighting price proxy. The example lamp is too long. A compact fixture still needs a quote.</p>${link('#control/instruments/budget','Separate instrument budget')}`))+
       summary('Open costs',`<p>Tank, covers, restraints, fittings, valves, distribution, commissioning, building services, spares beyond pumps, ECLSS, permits, HVAC and labor overhead are outside these subtotals. The full schedule lists unpriced items. Add the instrument budget once. A donated setup retains technical review.</p><div class="subnav">${csv('Scenarios','Compare scopes')}${csv('Tower-BOM','Line items')}${csv('Backup-allocation','Backup scope')}</div>`));
    el('fSize').value='4';
    function costs(){
       const a=scopes[val('fSize')],rate=val('fRate');put('fRateO',fmt(rate)+'¢');
       put('fCalc',`<p>${a[1]} towers · ${a[2]} high light · partial costs</p>${steps([['Materials only',money(a[11])],['Student prep + review',money(a[12])],['Paid setup + review',money(a[13])],['Annual electricity',money(a[9]*365*rate/100)]])}${stats([['Connected',fmt(a[8],3)+' kW'],['Energy',fmt(a[9])+' kWh/d'],['Projected',fmt(a[3])+' m²'],['Water fill',fmt(a[6])+' L']])}`);
    }
    el('fBody').oninput=costs;costs();return;
 }
 put('fBody',pair(hero('T10    /    ONE LIGHT SETTING','Daily resource demand','<div id="fWatts"></div>'),
    panel('Tower settings',choose('fN','Group',[[1,'One tower'],[10,'One bay'],[260,'26 bays'],[304,'With conditional galleries']])+choose('fG','Environment',[[9.81,'Earth · Purdue'],[1.624,'Moon'],[3.71,'Mars']])+range('fP','Light · µmol/m²/s',100,625,200,5)+range('fH','Light hours',8,20,16)+`<p id="fDuty"></p>`))+
    summary('Test local isolation',`<p>Inject a simulated fault in F-A1-L1. The other nine towers in the bay have separate reservoirs. Clearing the input leaves the trip latched until a local reset.</p><div class="fBtns">${buttons('ft',[['Leak','Wet pan'],['Low','Low level'],['High','High return'],['Flow','Flow loss'],['Sensor','Stale signal'],['clear','Clear fault'],['reset','Local reset']])}</div><div id="fTrip" role="status"></div>
    <p>The simulator sends no commands. The crew reads local status. Mission Control receives a copy. Field wiring, detection timing, independent stops, drip paths and failure behavior still require physical tests.</p>${link('#control/instruments/map/F-A1','F-A1 instruments')}`));
 function runoff(){
   const n=val('fN'),p=val('fP'),h=val('fH'),a=F.loads(n,p,h,val('fG'));
   put('fPO',p);put('fHO',h+' h');
   put('fWatts',`<p>Uniform setting · ${n} tower${n===1?'':'s'} · no HVAC</p>${stats([['Lighting + base',fmt(a.lit,3)+' kW'],['Daily input',fmt(a.kwh,3)+' kWh'],['Charge',fmt(n*30)+' L'],['Recirculation',fmt(n*6)+' L/min']])}
    ${steps([['Light per day',fmt(a.dli)+' mol/m²'],['Mature canopy proxy',fmt(n*3.84)+' L/day'],['Hydraulic minimum',fmt(a.hydraulic,3)+' W/tower'],['Gravity over 15 mm',fmt(a.fall)+' Pa']])}`);
   put('fDuty',`${fmt(a.power)} W of light per tower. ${p>250?'Requires the high-output option.':'Within the standard power allowance.'} ${val('fG')===9.81?'Verify pump, return and spill capture.':'Reduced gravity return and gas separation unverified.'} This setting is independent of the mixed lighting schedule.`);
 }
 let state={fault:'',trip:false};
 function trip(){
    put('fTrip',`<strong>${state.trip?'Isolated · pump and lamp off':'Simulated run · pump available'}</strong> · ${state.fault|| (state.trip?'Local inspection and reset pending':'No fault')}`);
    el('ftreset').disabled=!!state.fault||!state.trip;el('ftclear').disabled=!state.fault;
 }
 el('fBody').oninput=runoff;
 for(const b of el('fBody').querySelectorAll('button'))b.onclick=()=>{state=F.interlock(state,b.id.slice(2));trip()};
 trip();runoff();
}
