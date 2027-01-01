'use strict';
// This registry is used by each exercise desk, the instrument plan and the camera selector.
const Watch22=(()=>{
 const W=WATCH22,cam=W.cams,byCam=new Map(cam.map((x,i)=>[x[0],i]));
 const mcPoints=new Map(MATERIAL23.mc.map(([k,n,x,y,z,p])=>[k,[...Control23.world(x,y),z,p]]));
 const tags=STATIONS12.tags.concat(W.extra).map(t=>t[1]==='CAM'?[...t.slice(0,6),cam[byCam.get(t[0])][2],t[7]]:t).map(t=>{
   const pose=mcPoints.get(t[0])||(t[1]==='CAM'?MATERIAL23.eyes[t[2]]:null);
   return pose?[...t.slice(0,3),...pose.slice(0,3),t[6],mcPoints.get(t[0])?.[3]||'M23 viewpoint']:t;
 }),centers={...STATIONS12.centers,...W.centers};
 const byID=new Map(tags.map((v,i)=>[v[0],i])),stations=[...new Set(tags.map(v=>v[2]))].sort();
 const ids=tags.map(v=>v[0]),path='primary-habitat/operations/';
 const channels=STATIONS12.channel,metric=new Map(channels.map((r,i)=>[r[4]+'|'+r[1],i]));
 const role=(by,kind,tag='')=>'#control/'+by.toLowerCase()+'/'+kind+(tag?'/'+tag:'');
 const inputs={
   AIR:[['CO₂','ppm',690,65],['Humidity','% RH',51,3],['Temperature','°C',22,1]],
   OXY:[['Oxygen','% dry',20.94,.04]],BAR:[['Pressure','kPa',99.2,.12]],PM:[['PM₂.₅','µg/m³',6,2]],
   LUX:[['Light','lx',238,20]],DP:[['Pressure difference','Pa',22,3]],FAN:[['Air velocity','m/s',1.2,.25]],
   PH:[['pH','pH',6.2,.06]],EC:[['Conductivity','mS/cm',1.7,.14]],WT:[['Water temperature','°C',20.5,.55]],
   DO:[['Dissolved oxygen','mg/L',7,.4]],ORP:[['Oxidation potential','mV',265,8]],
   QF:[['Branch flow','L/min',3.4,.3]],LT:[['Tank level','%',62,6]],PWR:[['Power','kW',.74,.2]],
   PAR:[['Canopy light','µmol/m²/s',380,12]],WIND:[['Wind speed','m/s',4,1.6]],
   MET:[['Irradiance','W/m²',570,30],['Panel temperature','°C',26,3]],EXT:[['Outside air','°C',13,3],['Humidity','% RH',69,8]],
   BATT:[['State of charge','%',72,6]],UPS:[['Battery','%',95,2]],
   SIG:[['Heartbeat interval','s',2,.15]],METER:[['AC power','kW',220,7]],SUIT:[['Pack battery','%',81,8],['Radio','', 'Test link']],
   RACK:[['Feed flow','L/min',1.3,.09],['Leak','', 'Dry'],['Low level','', 'Clear'],['High return','', 'Clear'],['Local fault','', 'Clear']],
   BRUSH:[['Position','% travel',0,0],['Drive','', 'Parked'],['Fault','', 'Clear']],
   YARD:[['Inert fixture','', 'Parked']],ROVER:[['Test vehicle','', 'Parked']],
   FLOW:[['Airflow','m³/h',100,5]],FT:[['Flow total','L',210,5]],
   OXYGEN:[['Oxygen','%',20.9,.1]],DIM:[['Dimmer','%',80,0]]
 };
 const states={WET:'Dry',LD:'Dry',LS:'Clear',POS:'Closed',DOOR:'Closed',REL:'Test pending',DRAIN:'Clear',CALL:'Idle',ALM:'No drill',FIELD:'Idle',FIREZ:'No drill',FIRE:'No drill',BEACON:'Test pending',WALLIO:'Simulation',GAS:'Assay pending',ECL:'Standby',VOICE:'Test link',LED:'Scheduled',POT:'Unverified',MOB:'Unverified',CHEM:'Assay pending',BMS:'Test mode',LOCK:'Idle',RAD:'Unmeasured',COVER:'Survey pending',BOUND:'Assay pending',SP:'Sample point',OK:'Unverified',QI:'Unverified',XV1:'Unverified',XV2:'Unverified'};
 const kind=q=>q[1]==='WATER'?q[0].split('-')[0]:q[1],label=q=>q[1]==='WATER'?q[6]:W.kinds[q[1]];
 const titles=x=>MATERIAL23.names[x]?x+' · '+MATERIAL23.names[x]:W.names[x]?x+' · '+W.names[x]:x;
 const clk=()=>Operator9;
 const seed=id=>Array.from(id).reduce((a,c)=>(a*31+c.charCodeAt(0))%10009,7);
 const plan=new Map(HARVEST12.plan.map(v=>[v[0],v]));
 function readings(s,q,at=s.t){
   const [id,f,loc]=q,k=kind(q),t=at-at%Field.dt;
   const failed=(s.fail[id]!==undefined&&at>=s.fail[id])||s.gaps[id]?.some(([from,to])=>from<=at&&at<to);
   const special={ROVER:{'RV-Power':'Idle','RV-Brake':'Parked','RV-Voice':'Test link','RV-Position':'Staging','RV-Stop':'Clear'},YARD:{'YD-Offload':'Inert only','YD-Voice':'Test link','YD-Backup':'Untested','YD-Stop':'Clear'}};
   let desc=states[k]||special[k]?.[id]||'Inventory only';
   const model=inputs[k]||[[label(q),'',desc]];
   return model.map(([name,unit,base,span],j)=>{
      const m=metric.get(id+'|'+name);
      let val=base,h=t/3600%24;
      const y=.72*Math.sin(t/16+seed(id)*.072+j)+.27*Math.cos(t/8+seed(id)*.064+j);
      if(m!==undefined)val=clk().sample(s,m,at);
      else if(k==='FLOW')val=parseFloat(q[6].split('design ')[1])*(1+.016*y);
      else if(k==='BRUSH'&&j===0)val=0;
      else if(k==='LUX'&&clk().zones.includes(loc))val=clk().light({...s,t},loc).cmd*3.1;
      else if(k==='TV')val=clk().light(s,loc).scene;
      else if(k==='DIM'&&clk().zones.includes(loc))val=clk().light({...s,t},loc).feedback;
      else if(k==='PAR'||k==='LED'){
         const p=plan.get(loc),on=p&&(h-p[5]+24)%24<p[6];
         val=k==='PAR'?(on?p[8]*(1+.02*y):0):(on?'On':'Off');
      }else if(k==='FT')val=t*(1+seed(id)%8)*.001;
      else if(k==='METER'||k==='MET'&&j===0)val=Math.max(0,Math.sin(Math.PI*(h-6)/12))*(k==='METER'?(loc.startsWith('RF-')?66:1200):810)*(1+.03*y);
      else if(k==='CAM')val=s.lost[id]?'Signal lost':'CAD preview';
      else if(k==='YARD'||k==='ROVER')val=special[k][id]||base;
      else if(typeof val==='number')val=base+span*y;
      return {name,unit,value:failed?null:val};
   });
 }
 const display=({unit,value})=>value===null?'No data':typeof value==='number'?value.toLocaleString('en-US',{maximumFractionDigits:Math.abs(value)>100?1:3})+' '+unit:value;
 const esc=x=>String(x).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
 const options=(a,f=x=>x)=>a.map(x=>`<option value="${esc(x)}">${esc(f(x))}</option>`).join('');
 const unique=a=>[...new Set(a)].sort();
 const link=(by,tag)=>role(by,byCam.has(tag)?'cameras':'sensors',tag);
 const all=tags.map((q,i)=>[q[0],q[1],q[2],q[6],label(q),titles(q[2]),W.category[i],...readingsNames(q)].join(' ').toLowerCase());
 function readingsNames(q){return (inputs[kind(q)]||[]).map(r=>r[0])}
 function matches(search,index,loc,category,family,only,snap){
    const q=tags[index];
    return (!loc||loc===q[2])&&(!family||q[1]===family)&&(!category||W.category[index]===category)&&(!only||snap.fail[q[0]]!==undefined||!!snap.lost[q[0]]||!!snap.devices[q[2]]?.lost&&q[1]==='DIM')&&search.every(t=>all[index].includes(t));
 }
 function graph(s,q,sub,held){
    const r=readings(s,q)[sub],series=Array.from({length:31},(_,j)=>readings(s,q,s.t-60+j*2)[sub].value),nums=series.filter(x=>typeof x==='number');
    if(typeof r.value!=='number'||!nums.length)return '';
    const max=Math.max(...nums),min=Math.min(...nums),mid=(min+max)/2,l=Math.max((max-min)*.6,Math.abs(mid)*.003,.02);
    const val=n=>n.toLocaleString('en-US',{maximumFractionDigits:3});
    const curve=series.map((v,j)=>typeof v!=='number'?'':(j&&series[j-1]!==null?'L':'M')+(j*17+8)+' '+(58-46*(v-mid)/l).toFixed(2)).join(' ');
    return `<svg class="o9graph" viewBox="0 0 620 128" role="img" aria-label="Simulated ${r.name} over the last minute">${[0,1,2].map(j=>`<path d="M8 ${12+j*46}H518" stroke="#486475" stroke-dasharray="4 4"/><text x="528" y="${16+j*46}">${val(mid+(1-j)*l)}</text>`).join('')}<path d="${curve}" stroke="${held?'#f9bb5b':'#69e2c5'}" fill="none" stroke-width="3"/><text x="9" y="125">−60 s</text><text x="450" y="125">Sample</text></svg>`
 }
 const d=k=>document.getElementById('watch'+k);
 function strip(by){
   return `<div class="wstrip">${[['sensors','3,987','All sensors & equipment'],['cameras','112','Camera views'],['sensors/station/MC','20 tags','Ground building']].map(([to,v,k])=>`<a href="${role(by,to)}"><b>${v}</b><span>${k} ↗</span></a>`).join('')}</div>`;
 }
 function sensorHTML(){
   return `<div class="o9box wtools"><div class="o9row"><h2>Sensor and equipment register</h2><span id="watchHit"></span></div><div class="wfilter"><label>Find a tag, room or reading<input type="search" id="watchSearch" placeholder="e.g. F-W17, OXY, roof"></label>
   <label>Station<select id="watchPlace"><option value="">All stations</option>${options(stations,titles)}</select></label>
   <label>Class<select id="watchClass"><option value="">Every class</option>${options(unique(W.category))}</select></label>
   <label>Device family<select id="watchKind"><option value="">All families</option>${options(Object.keys(W.kinds).sort(),k=>k+' · '+W.kinds[k])}</select></label></div>
   <div class="o9actions"><button id="watchReset">Clear filters</button><button id="watchIssues" aria-pressed="false">Faults only</button><button id="watchCSV">Export selection</button></div></div>
   <section id="watchSensor" class="o9dark"></section><div id="watchRows" class="wrows"></div>
   <div class="o9row wnav"><button id="watchPrev">Previous</button><span id="watchPage"></span><button id="watchNext">Next</button></div>
   <div class="o9box"><p>Illustrative browser data only. Inventory, unverified and unmeasured entries have no sensor readback. All data ages and alarms belong to the exercise. Field accuracy, latency, calibration and safety decisions need independent checks.</p><div class="o9actions">${download(path+'Watch-register.csv','Device schedule')}${download(path+'Coverage.csv','Station coverage')}${download(path+'Point-model.csv','Signal definitions')}</div></div>`;
 }
 function cameraHTML(){
   return `<div class="o9box wtools"><div class="o9row"><h2>Camera desk</h2><span id="watchHit"></span></div>
   <div class="wfilter"><label>Search cameras<input id="watchSearch" type="search" placeholder="CAM-04, rover, farm…"></label><label>Coverage<select id="watchPlace"><option value="">All groups</option>${options(unique(cam.map(q=>q[5])))}</select></label></div>
   <div class="o9actions"><button id="watchReset">Show all</button><button id="watchWall" aria-pressed="false">Four views</button><button id="watchIssues" aria-pressed="false">Signal lost</button></div>
   <p>Continuous read-only access for Mission Control. No crew approval, audio or recording. All views use the proposed CAD model. No physical cameras are connected.</p></div>
   <div id="watchMix" class="o9box wtools" hidden><div class="o9row"><h2>Wall layout</h2><button id="watchAuto">Follow search</button></div>
   <p>The first view follows your selection. Set any of the other three, or leave them on automatic to follow the filters.</p>
   <div class="wfilter">${[0,1,2].map(j=>`<label>View ${j+2}<select id="watchSlot${j}"><option value="">Automatic</option>${options(cam.map(q=>q[0]),id=>id+' · '+cam[byCam.get(id)][2])}</select></label>`).join('')}</div></div>
   <div id="watchPreview"></div><div id="watchRows" class="o9cams"></div><div class="o9row wnav"><button id="watchPrev">Previous</button><span id="watchPage"></span><button id="watchNext">Next</button></div>
   <div class="o9box"><h2>View limits</h2><p>The 75 room views start at the modeled camera brackets. The entrance camera looks away from Mission Control. Other exterior views show station locations. Lens coverage and masks still need testing. Fixed operational views exclude berths, hygiene, changing, treatment and private calls. Check masks at each doorway before installing equipment. A lost link blanks ground video. Restored views return automatically.</p><div class="o9actions">${download(path+'Operational-cameras.csv','Camera schedule')}<a class="o9link" href="#habitat/operations">Operations review ↗</a></div></div>`;
 }
 function panel(mode,by,ui,s,refresh){
    const video=mode==='cameras',pageSize=video?12:10,items=video?cam:tags;
    let page=0,results=[],issues=false,wall=false,sub=0,prior='',lastSnap=null,held=false;
    const slots=[0,1,2];
    ui.slots??=['','',''];
    if(!video&&ui.place){d('Place').value=ui.place;ui.place=''}
    if(video){
       for(const j of slots){
         const field=d('Slot'+j);field.value=ui.slots[j];
         field.onchange=()=>{ui.slots[j]=field.value;refresh(true)};
       }
       d('Auto').onclick=()=>{for(const j of slots)ui.slots[j]=d('Slot'+j).value='';refresh(true)};
    }
    const pick=()=>video?ui.cam:ui.point;
    const select=i=>{if(i===undefined)return;if(video)ui.cam=i;else ui.point=i;sub=0};
    function filter(restart=false){
      const terms=d('Search').value.trim().toLowerCase().replaceAll('co2','co₂').split(/\s+/),loc=d('Place').value;
      results=[];
      items.forEach((q,i)=>{
        if(video?(!loc||q[5]===loc)&&(!issues||lastSnap.lost[q[0]])&&terms.every(t=>q.join(' ').toLowerCase().includes(t)):matches(terms,i,loc,d('Class').value,d('Kind').value,issues,lastSnap))results.push(i);
      });
      if(restart||!results.includes(pick()))select(results[0]);
      page=Math.max(0,Math.floor(results.indexOf(pick())/pageSize));
    }
    const changed=()=>{filter(true);refresh(true)};
    d('Search').oninput=changed;
    for(const k of video?['Place']:['Place','Kind','Class'])d(k).onchange=changed;
    d('Reset').onclick=()=>{for(const k of ['Place','Kind','Class','Search'])if(d(k))d(k).value='';issues=false;d('Issues').setAttribute('aria-pressed','false');filter();refresh(true)};
    d('Issues').onclick=()=>{issues=!issues;d('Issues').setAttribute('aria-pressed',String(issues));changed()};
    for(const [k,dir]of [['Prev',-1],['Next',1]])d(k).onclick=()=>{page+=dir;select(results[page*pageSize]);refresh(true)};
    if(video)d('Wall').onclick=()=>{wall=!wall;d('Wall').setAttribute('aria-pressed',String(wall));refresh(true)};
    else d('CSV').onclick=()=>{
      const rows=[['ID','Station','Class','Measurement','Value','Unit','Status','Simulation time']];
      for(const i of results){
          const q=tags[i];
          for(const t of readings(lastSnap,q)){
            const value=q[1]==='CAM'?clk().viewCam(s,q[0],by):t.value;
            rows.push([q[0],q[2],W.category[i],t.name,typeof value==='number'?+value.toFixed(4):value,t.unit,held?'STALE':value===null?'MISSING':'SIMULATED',clk().instant(lastSnap.t)]);
          }
      }
      const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',rows.map(r=>r.map(x=>'"'+String(x??'').replaceAll('"','""')+'"').join(',')).join('\r\n')],{type:'text/csv'}));a.download='P11-simulated-selection.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1200);
    };
    const rowClick=e=>{
      const n=e.target.closest('[data-pick],[data-sub],[data-loss],[data-quad]');if(!n)return;
      if(n.hasAttribute('data-loss')&&!held){
        const item=items[pick()];
        if(!video&&item[1]==='DIM'&&clk().zones.includes(item[2]))clk().drill(s,'Feedback',item[2]);
        else clk().drill(s,video?'Camera':'Sensor',item[0]);
      }
      if(n.dataset.sub!==undefined)sub=+n.dataset.sub;
      if(n.dataset.pick!==undefined){select(+n.dataset.pick);page=Math.floor(results.indexOf(pick())/pageSize)}
      if(n.dataset.quad!==undefined){select(+n.dataset.quad);page=Math.floor(results.indexOf(pick())/pageSize);wall=false;d('Wall').setAttribute('aria-pressed','false')}
      refresh(true);
    };
    d('Rows').onclick=rowClick;d(video?'Preview':'Sensor').onclick=rowClick;
    function render(snap,offline,reselect=false){
      const first=!lastSnap;lastSnap=snap;held=offline;if(video)d('Mix').hidden=!wall;
      if(first||issues||reselect)filter();
      const target=d(video?'Preview':'Sensor'),from=page*pageSize,ids=results.slice(from,from+pageSize);
      d('Hit').textContent=results.length.toLocaleString('en-US')+' of '+items.length.toLocaleString('en-US');
      d('Prev').disabled=page===0;d('Next').disabled=from+pageSize>=results.length;
      d('Page').textContent=results.length?`${from+1}–${from+ids.length} / ${results.length}`:'No matches';
      if(!results.length){d('Rows').dataset.key='';target.hidden=true;target.innerHTML='';prior='';d('Rows').innerHTML='<p>No matches. Clear the filters to return to all stations.</p>';return}
      target.hidden=false;
      const i=pick(),q=items[i],tag=q[0],station=q[video?1:2],loc=centers[station],at=tags[byID.get(tag)],lost=video?snap.lost[tag]:snap.fail[tag]!==undefined||q[1]==='DIM'&&snap.devices[station]?.lost;
      const stationView=video?null:cam.find(x=>x[1]===station);
      const actions=`${station==='MC'?'<a class="o9link" href="#control/building/'+tag+'">Locate in Mission Control</a>':''}${stationView&&!byCam.has(tag)?`<a class="o9link" href="${link(by,stationView[0])}">View ${stationView[0]} ↗</a>`:''}<div class="o9actions"><a class="o9link" href="${link(by,tag)}">Link to ${tag}</a><a class="o9link" href="#control/instruments/map/${station}">Locate ${station} ↗</a>${video?`<a class="o9link" href="${role(by,'sensors/station',station)}">Station tags ↗</a>`:byCam.has(tag)?`<a class="o9link" href="${link(by,tag)}">Open camera ↗</a>`:''}
      ${!video&&['Cameras','Equipment'].includes(W.category[i])?'':`<button type="button" data-loss ${held?'disabled':''}>${lost?'Restore signal':'Simulate loss'}</button>`}</div>`;
      if(video){
        const focus=[i],status=j=>clk().viewCam(s,cam[j][0],by);
        if(wall){
          const pins=ui.slots.map(k=>byCam.get(k));
          for(const n of pins){
            const slot=n!==undefined&&!focus.includes(n)?n:results.find(z=>!focus.includes(z)&&!pins.includes(z));
            if(slot!==undefined)focus.push(slot);
          }
        }
        const revision=focus.map(j=>j+status(j)).join('/')+'-'+wall;
        if(prior!==revision){
          prior=revision;
          target.innerHTML=`<div class="${wall?'wwall':'wsingle'}">${focus.map(j=>{
            const [ref,zone,title,scope]=cam[j],yes=status(j)==='Preview';
            return `<div class="wframe"><div class="o9feed">${yes?`<canvas id="view-${ref}" aria-label="${title} · synthetic CAD"></canvas>`:`<div class="o9blocked"><b>${status(j)}</b><span>${held?'Ground video blanked':'Awaiting signal'}</span></div>`}<div class="o9feedhead">${ref} · ${zone}</div><div class="o9feedfoot">${yes?'CAD · SIM':'OFFLINE'}</div></div>${wall?`<button type="button" data-quad="${j}">${title} ↗</button>`:''}</div>`;
          }).join('')}</div><div class="o9box"><div class="o9row"><h2>${q[2]}</h2><b class="o9small">${q[0]} / ${q[6]}</b></div><p>${q[4]} · ${q[3]} · ${MATERIAL23.eyes[station]?'M23 view origin':'Station reference'} (${(MATERIAL23.eyes[station]?.slice(0,3)||loc).map(a=>a.toFixed(2)).join(', ')}) m</p>${actions}</div>`;
          for(const j of focus){
            const [ref,zone,name,kind]=cam[j],canvas=document.getElementById('view-'+ref);
            if(canvas)ZR7.preview(canvas,zone,kind);
          }
        }
        for(const j of ids){
          const [ref,zone,name]=cam[j],button=document.getElementById('wcam'+j);
          if(button){button.setAttribute('aria-pressed',String(i===j));button.querySelector('small').textContent=status(j)}
        }
        const key=ids.join(',')+ids.map(status).join(' ');
        if(d('Rows').dataset.key!==key){
          d('Rows').dataset.key=key;
          d('Rows').innerHTML=ids.map(j=>`<button id="wcam${j}" type="button" class="${status(j)==='Preview'?'enabled':'o9bad'}" aria-pressed="${i===j}" data-pick="${j}"><b>${cam[j][0]} · ${cam[j][1]}</b><span>${cam[j][2]}</span><small>${status(j)}</small></button>`).join('');
        }
      }else{
        const vals=readings(snap,q),v=vals[sub],fail=v.value===null;
        const rev=[tag,sub,held,lost,fail].join('/');
        if(prior!==rev){
           prior=rev;
           target.innerHTML=`<div class="o9row"><strong>${tag}</strong><span class="o9small">${W.category[i]} · ${i<2958?'P09':'Stage 22'}</span></div><div id="watchValue"></div><div id="watchMulti" class="o9actions"></div>
             <div id="watchLine"></div><div class="o9meta">${label(q)} · ${titles(station)}<br>${at.slice(3,6).map(x=>typeof x==='number'?x.toFixed(2):'—').join(' / ')} m · ${q[6]} · ${q[7]}</div>${actions}`;
           d('Multi').innerHTML=vals.length>1?vals.map((u,j)=>`<button type="button" data-sub="${j}" aria-pressed="${j===sub}"></button>`).join(''):'';
        }
        const show=u=>byCam.has(tag)?clk().viewCam(s,tag,by):display(u);
        d('Value').innerHTML=`<div class="o9number">${show(v)}</div><div class="o9label">${v.name} · ${held?'Stale snapshot':fail?'Signal missing':'Simulated'}</div>`;
        [...d('Multi').children].forEach((el,j)=>el.textContent=vals[j].name+' · '+display(vals[j]));
        d('Line').innerHTML=graph(snap,q,sub,held);
        const key=ids.join(',');
        if(d('Rows').dataset.key!==key){
          d('Rows').dataset.key=key;
          d('Rows').innerHTML=ids.map(j=>`<button type="button" data-pick="${j}"><span><strong>${tags[j][0]}</strong><small>${label(tags[j])}</small></span><span>${tags[j][2]}</span><b></b></button>`).join('');
        }
        [...d('Rows').children].forEach((button,h)=>{
          const j=ids[h],row=tags[j],value=readings(snap,row)[0];
          button.setAttribute('aria-pressed',String(j===i));
          button.querySelector('b').textContent=(held?'Held · ':'')+(row[1]==='CAM'?clk().viewCam(s,row[0],by):display(value));
        });
      }
    }
    return render;
 }
 return {tags,centers,byID,byCam,cam,stations,link,readings,display,kind,label,strip,panel,sensorHTML,cameraHTML,inputs,matches};
})();
