'use strict';
function consolePage(){
 const op=Operator9, d=INSTRUMENTS, routing=location.hash.split('/'), crew=routing[1]==='crew', by=crew?'Crew':'Ground';
 const modes={overview:'Overview',cameras:'Cameras',lights:'Lighting & windows',log:'Event log'};
 const mode=routing[1]==='camera'?'cameras':Object.hasOwn(modes,routing[2])?routing[2]:'overview';
 const ui=consolePage.ui??={metric:2,cam:3,room:'CQ-03',level:45,sim:op.create(),last:Date.now(),paused:false};
 if(routing[1]==='camera'&&cams.includes(routing[2]))ui.cam=cams.indexOf(routing[2]);
 if(mode==='lights'&&op.zones.includes(routing[3]))ui.room=routing[3];
 const path='primary-habitat/controls/',unitTags=Object.fromEntries(d.tags.map(r=>[r[0],r]));
 let s=ui.sim, snap, held,previous='';
 const roles=(who,tab)=>'#control/'+who+'/'+tab;
 const go=(target,label,active=false)=>`<a href="${target}" ${active?'aria-current="page"':''}>${label}</a>`;
 const nextDesk=roles(crew?'ground':'crew',mode);
 const equipment=k=>`<a class="o9link" href="#control/instruments/map/${k}">${k} · device map ↗</a>`;
 const control=(n,t,sel=false,ban=false)=>`<button type="button" data-op="${n}" ${sel?'class="o9chosen"':''}${ban?' disabled':''}>${t}</button>`;
 const fmt=(i,n)=>n===null?'—':n.toFixed([2,3,0,1,1,1,1,1,1,1,3,1][i]);
 const title=i=>['Hub pressure','Hub oxygen','Commons CO₂','Commons RH','Crew corridor','Dry lab','Crop rack','Crop humidity','Utilities','Service tank','Food pilot','Entry'][i];
 const mainArea=crew?'Crew terminal':'Mission Control';
 main.innerHTML=`<div class="sheet mission o9">
 ${toolbar(mainArea,'',`<div class="o9roles">${go(roles('ground',mode),'Ground desk',!crew)}${go(roles('crew',mode),'Crew terminal',crew)}</div>`,'Stage 11   /   Zucrow core   ·   Simulation only')}
 <nav class="mnav">${Object.entries(modes).map(([id,label])=>go(roles(by.toLowerCase(),id),label,id===mode)).join('')}${go('#control/instruments','Instruments ↗')}${go('#habitat/assembly/quarters','Crew quarters ↗')}</nav>
 <div class="o9bar"><b>${crew?'U-A6 · Onboard':'MC · Detached building'}</b><strong id="o9link"></strong><span id="o9age"></span><div id="o9clock"></div></div>
 <div id="o9notice" role="status"></div>
 <div id="o9layout"><div id="o9main"></div><aside>
 <div class="o9box"><div class="o9row"><h2>Alarms</h2><b id="o9count"></b></div><div id="o9alarm" aria-live="polite"></div></div>
 <div class="o9box"><div class="o9row"><h2>Run a drill</h2><span class="o9small">SCENARIO</span></div><div id="o9drills"></div>
 <div class="o9row o9clockbtn" id="o9timebuttons"></div><p>Drills affect both desks in this tab. Use the other desk to compare responses. Refresh to start over.</p></div>
 <div class="o9box"><h2>Last events</h2><div id="o9recent"></div><a class="o9link" href="${roles(by.toLowerCase(),'log')}">Full event log →</a></div>
 </aside></div>
 <div class="o9box o9footer"><h2>Review materials</h2><p>Simulation runs in this browser tab. All measurements and camera images are synthetic. Fire detection, gas alarms, emergency lighting, pressure controls and door releases remain independent. No commands reach equipment.</p><div class="subnav">
 ${outside(path+'ASTRO-USA_Controls.pdf','Archive · P03 operator guide','outline')}${download('primary-habitat/farm/Stage10-Review.zip','Current DXF & records')}${go('#control/instruments/budget','Parts & cost')}${go('#control/walk/H','Concept walk')}${go('#control/windows','Window study')}${go('#control/links','Original data model')}${go('#control/kit','Early budget')}</div></div></div>`;
 const put=(k,v)=>{const el0=el('o9'+k);if(el0._last9!==v){el0.innerHTML=v;el0._last9=v}};
 function overview(){
    const i=ui.metric,[demo,,u,,tag,bound]=d.channel[i],zone=unitTags[tag][2];
    const n=op.sample(snap,i),invalid=n===null,end=snap.t;
    const trace=Array.from({length:31},(_,j)=>op.sample(snap,i,end-60+2*j));
    const vals=trace.filter(v=>v!==null),min=Math.min(...vals),max=Math.max(...vals);
    const mid=(min+max)/2,span=Math.max(max-min,[.1,.02,25,2,.4,.4,.6,1,.6,2,.1,1][i]);
    const lo=mid-span*.6,hi=mid+span*.6;
    const pts=trace.map((v,j)=>v===null?null:[j*18,113-98*(v-lo)/(hi-lo)]);
    const curve=pts.map((p,j)=>p?`${j&&pts[j-1]?'L':'M'}${p[0]} ${p[1].toFixed(2)}`:'').join(' ');
    const chart=!invalid?`<svg class="o9graph" viewBox="0 0 618 144" role="img" aria-label="${title(i)}, last 60 seconds">
       ${[0,.5,1].map(f=>`<path d="M0 ${15+98*f}H540" stroke="#426073" stroke-dasharray="4 4"/><text x="550" y="${19+98*f}">${fmt(i,hi-(hi-lo)*f)}</text>`).join('')}
       <path d="${curve}" stroke="${held?'#ffc04d':'#64e4ca'}" fill="none" stroke-linejoin="round" stroke-width="3"/>
       <circle cx="540" cy="${pts[30][1]}" r="4.5" fill="#fff"/>
       ${['−60 s','−30 s','Sample'].map((t,j)=>`<text x="${[0,250,486][j]}" y="138">${t}</text>`).join('')}</svg>`:
       `<div class="o9empty">No usable signal · ${tag}<br>All readings on this instrument are unavailable.</div>`;
    put('hero',`<div class="o9row"><div><div class="o9label">${title(i)}</div><div class="o9number">${fmt(i,n)} <small>${u}</small></div></div><div class="o9where"><b>${held?'LAST RECEIVED':invalid?'NO DATA':'SIMULATED'}</b><div>${demo} / ${tag}</div>${equipment(zone)}</div></div>${chart}<div class="o9meta">${d.channel[i][3]} · ${bound}. Auto-scaled trend.</div>`);
    d.channel.forEach(([id,,unit,,tag],j)=>{
      const val=op.sample(snap,j),box=el('ch9'+j);
      box.className=(i===j?'o9selected ':'')+(val===null?'o9bad':held?'o9stale':'');
      box.setAttribute('aria-pressed',String(i===j));
      box.innerHTML=`<span>${title(j)}</span><strong>${fmt(j,val)} <small>${unit}</small></strong><small>${val===null?'Missing':held?'Stale · '+id:tag}</small>`;
    });
 }
 function camera(){
    const [id,zone,lab,kind,frame]=d.cameras[ui.cam],data=unitTags[id];
    const status=op.viewCam(s,id,by),active=status==='Preview';
    const pic=kind==='Inside'?null:'website/stations/'+id+'.png';
    put('camview',`<div class="o9feed">${active?(pic?`<img alt="${lab} · CAD location" src="${pic}">`:`<canvas id="fCam" aria-label="${lab} CAD preview"></canvas>`):`<div class="o9blocked">${ico('EyeOff',29)}<b>${status}</b><span>${held?'Ground video is blank.':status==='Signal lost'?'Restore signal, then re-enable locally.':crew?'Choose Allow preview to show this synthetic view.':'Only crew can allow a preview.'}</span></div>`}
       <div class="o9feedhead">${id}  /  ${zone}</div><div class="o9feedfoot">${active?kind==='Inside'?'CAD P05':'CAD LOCATION':'VIDEO OFF'} · SIM</div></div>
       <div class="o9box"><div class="o9row"><h2>${lab} · ${kind}</h2>${equipment(zone)}</div>
       <p>${frame} · ${data[7]}. Mount reference ${data.slice(3,6).map(x=>x.toFixed(2)).join(' / ')} m.${zone==='PV2'?' Reserved solar expansion plot.':''}</p>
       <div class="o9actions">${crew?control('permit',active?'Inhibit preview':'Allow preview',false,status==='Signal lost')+control('hideAll','Inhibit all'):go(nextDesk,'Manage from crew terminal →')}</div></div>`);
    if(active&&!pic)FarmLab.preview(el('fCam'),zone,data.slice(3,6));
    for(const [j,[ref]] of d.cameras.entries()){
       const btn=el('cam9'+j);btn.setAttribute('aria-pressed',String(j===ui.cam));
       const state=op.viewCam(s,ref,by);btn.querySelector('small').textContent=state;btn.className=state==='Preview'?'enabled':state==='Signal lost'?'o9bad':'';
    }
 }
 function lights(){
   const k=ui.room,cabin=op.rooms.includes(k),l=op.light(snap,k),offline=l.feedback===null;
   const night=snap.t%86400>=79200||snap.t%86400<21600;
   const notice=l.request?`<div class="o9req">Ground requested ${l.request.level}% · ${held?'held snapshot':'expires '+op.clock(l.request.until)} ${crew?control('accept','Accept')+control('decline','Decline'):''}</div>`:'';
   put('zone',op.zones.map(z=>control('zone/'+z,z=== 'U-B4'?'Commons':z,k===z)).join(''));
   put('lamp',`<div class="o9row"><div><div class="o9label">${k} / ${cabin?'Crew '+ZUCROW_ONE.cabin.crew[k].join(' + '):'Commons'}</div>
   <div class="o9number">${offline?'—':l.feedback+'%'} <small>${held?'held':offline?'unknown':l.mode}</small></div></div>${equipment(k)}</div>
   <div class="o9meter"><span style="width:${offline?0:l.feedback}%"></span></div>
   <div class="o9meta">DIM-${k} · ${offline?'Unconfirmed output. Demand '+l.cmd+'%.':l.until?'Override until '+op.instant(l.until):'Automatic schedule'}${held?' · last received':''}</div>`);
   put('request',notice);
   const btn=el('o9apply');
   btn.textContent=crew?'Apply for 15 min':'Request change';
   btn.disabled=!!(held||offline||!crew&&l.request);
   put('scenes',cabin?`<div class="o9box"><div class="o9row"><h2>Recessed window</h2><b class="o9small">TV-${k}</b></div>
   <div class="o9window${held||l.scene==='Off'?' off':''}">${held?'Offline':l.scene==='Off'?'Display blanked':`<img src="views/interior/window-B${l.scene==='Mars'?'-mars':''}.webp" alt="${l.scene} scene from the earlier two-window test"><b>${l.scene} · SIM</b>`}</div>
   <div class="o9actions">${crew?op.scenes.map(n=>control('scene/'+n,n==='Off'?'Blank':n,l.scene===n,night&&n!=='Off')).join(''):'Crew control only'}</div>
   <p>${night?'Sleep interval active. ':''}One framed screen per cabin. Preview uses the earlier paired-window image to illustrate the scene. Blanking changes only this display. No camera or alarm path.</p><a class="o9link" href="#habitat/assembly/quarters/${k}">Inspect the two berths in CAD →</a></div>`:'');
 }

 const sourceTabs=d.channel.map(([id,,,x,tag])=>tag);
 const uniq=[...new Set(sourceTabs)];
 const opts=(arr,labels,sel)=>arr.map((v,i)=>`<option value="${v}" ${v===sel?'selected':''}>${labels[i]}</option>`).join('');
 const camLabel=d.cameras.map(([id,,lab])=>id+' · '+lab);
 const cards=()=>d.cameras.map(([id,,lab],i)=>`<button type="button" id="cam9${i}" data-op="cam/${i}"><b>${id}</b><span>${lab}</span><small></small></button>`).join('');
 const display={
 overview:()=>`<section id="o9hero" class="o9dark"></section><div class="o9row"><h2>Habitat sensors</h2><span class="o9small">12 CHANNELS · 2 s</span></div><div class="o9tiles">${d.channel.map((r,i)=>`<button id="ch9${i}" data-op="metric/${i}"></button>`).join('')}</div><p>Pick a channel to inspect its trend and station. Relative humidity is shown as RH. Readings use the earlier six-person demonstration model.</p>`,
 cameras:()=>`<div class="o9actions"><a href="#control/views" class="o9link">Explore 42 CAD interiors and 130 passages →</a></div><section id="o9camview"></section><div class="o9row"><h2>Camera directory</h2><span class="o9small">6 INSIDE · 9 OUTSIDE</span></div><div class="o9cams">${cards()}</div>
 <p>All previews start inhibited. The crew grants each separately. No audio, capture or recording. Inside previews use the ZR1 P05 model. Outside previews show site locations. Commissioning requires an independent sightline and privacy check with doors open.</p>`,
 lights:()=>`<div class="o9actions" id="o9zone"></div><section id="o9lamp" class="o9dark"></section><section class="o9box"><div class="o9row"><h2>Room lighting</h2><strong id="o9desired">${ui.level}%</strong></div>
 <input type="range" aria-label="Proposed light level" min="10" max="100" step="5" id="o9level" value="${ui.level}"><div class="o9actions"><button id="o9apply" data-op="apply"></button>${crew?control('auto','Resume auto'):go(nextDesk,'Review as crew →')}</div>
 <div id="o9request"></div><p>${crew?'Manual changes replace any pending request. Auto resumes after 15 simulated minutes.':'Only the crew can approve. Unanswered requests expire in two simulated minutes.'} Values are illustrative dimmer settings. Emergency lights remain separate.</p>
 <div class="o9hours">${[['06–07','45%'],['07–19','80%'],['19–22','35%'],['22–06','10% cabins · 25% commons']].map(([t,v])=>`<div>${t}<br><b>${v}</b></div>`).join('')}</div></section><section id="o9scenes"></section>`,
 log:()=>`<div class="o9box"><div class="o9row"><h2>Exercise record</h2>${control('save','Export CSV')}</div><p>Latest 500 entries, newest first. Held ground records end at disconnection. Export before refreshing to retain a copy.</p><div id="o9history"></div></div>
 <div class="o9box"><h2>Try a handover</h2><ol><li>On the ground desk, request a light level for CQ-03.</li><li>Switch to the crew terminal and accept it. Blank the screen separately.</li><li>Drop the link. Compare the held ground trend to the current local reading.</li><li>Fail the commons air sensor. Confirm that CO₂ and humidity become unavailable. Acknowledge, then restore it.</li><li>Restore the link. Review the event record for any replayed commands.</li></ol><a class="o9link" href="primary-habitat/controls/Exercise-checks.csv">Software test results ↗</a></div>`
 };
 put('main',display[mode]());
 if(mode==='lights')el('o9level').oninput=e=>{ui.level=+e.target.value;el('o9desired').textContent=ui.level+'%'};
 const selected=()=>d.cameras[ui.cam][0];
 function refresh(force=false){
    const now=Date.now(),seconds=Math.max(0,Math.floor((now-ui.last)/1000));ui.last+=seconds*1000;
    if(!ui.paused)op.advance(s,seconds);
    held=!!(!crew&&s.frozen);snap=op.state(s,by);
    const age=s.t-(snap.t-snap.t%Field.dt);
    put('clock',op.instant(s.t)+(ui.paused?' · PAUSED':''));
    put('link',held?'Offline · snapshot':s.frozen?'Local only · link down':'Linked · simulated');
    el('o9link').className=s.frozen?'down':'';
    put('age',(held?'Stale · ':'Sample · ')+age+' s old');
    const revision=[s.seq,ui.metric,ui.cam,ui.room,held,snap.t-snap.t%2,ui.paused].join('/');
    if(!force&&revision===previous)return;
    previous=revision;
    const alarms=Object.values(snap.active);
    const queued=op.zones.filter(z=>snap.devices[z].request);
    const room=ui.room,cam=selected(),sensor=sourceTabs[ui.metric];
    const warn=held?'Held readings and events. Ground actions are blocked.':queued.length?'Pending approval · '+queued.join(', '):'';
    put('notice',warn?`<a href="${roles('crew','lights')}/${queued[0]||ui.room}">${warn} Open crew terminal →</a>`:'');
    put('count',alarms.length+' open');
    put('alarm',alarms.map(a=>`<div class="o9alert ${a.present?'':'ending'}"><b>${a.key} · ${a.desc}</b><p>${op.instant(a.t)} · ${a.present?'Active':'Returned to normal'} ${a.ack?'· Seen by '+a.ack:''}</p>${a.ack?'':control('ack/'+a.key,'Acknowledge',false,held)}</div>`).join('')||'<div class="o9clear">No active drill alarms</div>');
    put('recent',snap.events.slice(0,3).map(e=>`<div class="o9event"><small>${op.clock(e.t)} · ${e.by}</small><b>${e.target} · ${e.result}</b></div>`).join('')||'<p>Waiting for the first exercise action.</p>');
    const group=(tag,opn,options,failed)=>`<div class="o9test"><label>${tag}<select data-drill="${opn}">${options}</select></label>${control('drill/'+opn,failed?'Restore':'Fail',failed,held)}</div>`;
    put('drills',`<div class="o9actions">${control('drill/Link',s.frozen?'Restore ground link':'Drop ground link',!!s.frozen)}${control('drill/Excursion',snap.high!==false?'End CO₂ drill':'CO₂ drill',snap.high!==false,held)}</div>`+
     group('Sensor','Sensor',opts(uniq,uniq,sensor),snap.fail[sensor]!==undefined)+
     group('Camera','Camera',opts(d.cameras.map(r=>r[0]),camLabel,cam),snap.lost[cam])+
     group('Light feedback','Feedback',opts(op.zones,op.zones,room),snap.devices[room].lost));
    put('timebuttons',control('clock',ui.paused?'Run':'Pause',ui.paused)+control('skip','+15 min')+control('shift',s.t%86400>=79200||s.t%86400<21600?'Wake · 06':'Sleep · 22'));
    if(mode==='overview')overview();
    if(mode==='cameras')camera();
    if(mode==='lights')lights();
    if(mode==='log')put('history',snap.events.map(e=>`<div class="o9log"><div>${op.instant(e.t)}<small>${e.by} · #${e.seq}</small></div><div><b>${e.what} · ${e.target}</b><small>${e.result}${e.reason?' · '+e.reason:''}</small></div></div>`).join('')||'<p>No events yet. Start a drill to record one.</p>');
 }
 main.querySelector('.o9').onchange=e=>{
    const n=e.target.dataset.drill,value=e.target.value;
    if(!n)return;
    if(n==='Sensor')ui.metric=sourceTabs.indexOf(value);
    if(n==='Camera')ui.cam=d.cameras.findIndex(r=>r[0]===value);
    if(n==='Feedback')ui.room=value;
    refresh(true);
 };
 main.querySelector('.o9').onclick=e=>{
    const target=e.target.closest('button[data-op]');if(!target||target.disabled)return;
    const [type,n]=target.dataset.op.split('/');
    const issue=(opname,key,val)=>op.command(s,by,opname,key,val);
    if(type==='metric')ui.metric=Number(n);
    if(type==='cam')ui.cam=Number(n);
    if(type==='zone')ui.room=n;
    if(type==='ack')issue('Acknowledge',n);
    if(type==='clock')ui.paused=!ui.paused;
    if(type==='skip')op.advance(s,900);
    if(type==='shift'){
      const now=s.t%86400;
      op.advance(s,now>=79200?86400-now+21600:now<21600?21600-now:79200-now);
    }
    if(type==='drill')op.drill(s,n,({Sensor:sourceTabs[ui.metric],Camera:selected(),Feedback:ui.room})[n]);
    if(type==='permit')issue('Camera',selected(),!s.privacy[selected()]);
    if(type==='hideAll')for(const [id]of d.cameras)if(s.privacy[id])issue('Camera',id,false);
    if(type==='scene')issue('Scene',ui.room,n);
    if(type==='apply')issue(crew?'Override':'Request',ui.room,ui.level);
    if(type==='auto')issue('Auto',ui.room);
    if(type==='accept'||type==='decline')issue(type==='accept'?'Accept':'Decline',ui.room);
    if(type==='save'){
       const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',op.exportLog(snap)],{type:'text/csv;charset=utf-8'}));
       a.download='ZR1-'+by+'-exercise.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);
    }
    refresh(true);
 };
 refresh(true);
 const tick=setInterval(()=>refresh(),500);clean=()=>clearInterval(tick);
}
