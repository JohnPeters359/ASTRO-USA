'use strict';
const Ops22=(()=>{
 const D='primary-habitat/operations/',W=WATCH22,R=ROUTES22,A=RADIAL12;
 const file=(k,t)=>download(D+k+'.csv',t);
 function sheet(a){
   return `<section class="paper zafter"><div class="zey">Stage 22 · Operations</div><h2>Mission Control and crew safety</h2><p>Inspect the sensor schedule, camera positions, single and paired exit losses, work shifts, ramp studies and December loads. The review stops at the perimeter thresholds.</p><div class="zlinks">${a('#habitat/operations','Route explorer') }${a('#control/ground/sensors','All sensors') }${a('#control/ground/cameras','Camera desk') }${outside(D+'ASTRO-USA_Operations22.pdf','Operations review','outline')}${download(D+'Stage22-Review.zip','All Stage 22 data')}</div></section>`;
 }
 const line=(pts,c,w=1,more='')=>`<polyline points="${pts.map(([x,y])=>x+','+(-y)).join(' ')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${more}/>`;
 const ring=(p,c,r=1.4)=>`<circle cx="${p[0]}" cy="${-p[1]}" r="${r}" fill="${c}" stroke="#0d273b" stroke-width=".5"/>`;
 const conflicts=['W-X1A','S-X1B','E-X1B','S-X1A'];
 function drawing(id,row,r,mode){
   const [dist,to,points]=row;
   const closed=mode==='door'?[r.normal[1]]:mode==='remote'?['C-X5A','C-X5B']:[];
   return `<svg viewBox="-78 -65 156 147" role="img" aria-label="${id} to ${to}, ${dist} metres to threshold" xmlns="http://www.w3.org/2000/svg">
   <defs><pattern id="opgrid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0 10V0H10" stroke="#233d50" fill="none" stroke-width=".23"/></pattern></defs>
   <rect x="-78" y="-65" width="156" height="147" fill="url(#opgrid)"/>
   <g fill="#acc2cf" font-family="monospace" font-size="3">
     <text x="-68" y="-53">WEST / 22</text><text x="42" y="-53">EAST / 22</text><text x="-10" y="79">SOUTH / 22</text>
     <text x="-14" y="-55">ROVER + EVA</text><text x="67" y="-57">N ↑</text>
     <path d="M-68 69v1h10v-1" stroke="#acc2cf" stroke-width=".4" fill="none"/><text x="-68" y="75">10 m</text></g>
   ${Object.entries(R.grade.foot).map(([k,[x,y,X,Y]])=>`<rect x="${x}" y="${-Y}" width="${X-x}" height="${Y-y}" fill="${conflicts.includes(k)?'#ff845b':'#6c8ca7'}" opacity=".68"><title>${k} · proposed footprint</title></rect>`).join('')}
   ${A.links.map(([x,y,u,v])=>line([[x,y],[u,v]],'#536e7e',.94)).join('')}
   ${A.bays.map(b=>`<g transform="translate(${b.mid[0]} ${-b.mid[1]}) rotate(${-b.yaw})"><rect x="-2.14" y="-4.25" width="4.28" height="8.5" rx=".76" stroke="${id===b.tag?'#fff':'#7393a3'}" stroke-width=".32" fill="${id===b.tag?'#ffce79':b.z==='C'?'#476783':'#2d5b67'}"><title>${b.tag} · ${b.name}</title></rect></g>`).join('')}
   ${Object.entries(A.exits).map(([name,p])=>ring(p,closed.includes(name)?'#ff755d':name===to?'#6bffd4':'#d5e1e9')).join('')}
   ${line(points,'#0c2535',2)}${line(points,'#72f3cb',1.15)}${ring(points[0],'#ffcd6b',1.6)}${ring(points.at(-1),'#72f3cb',1.9)}
   ${mode==='edge'?line(r.cut,'#ff7456',1.45):''}
   ${(mode==='edge'?[[(r.cut[0][0]+r.cut[1][0])/2,(r.cut[0][1]+r.cut[1][1])/2]]:closed.map(k=>A.exits[k])).map(([x,y])=>[-1,1].map(v=>line([[x-1.3,y-v*1.3],[x+1.3,y+v*1.3]],'#ff7958',.95)).join('')).join('')}
   </svg>`;
 }
 const table=(h,rows)=>`<div class="otable"><table><thead><tr>${h.map(x=>'<th scope="col">'+x+'</th>').join('')}</tr></thead><tbody>${rows.map(row=>`<tr>${row.map(x=>'<td>'+x+'</td>').join('')}</tr>`).join('')}</tbody></table></div>`;
 function page({frame,fmt,a},detail){
    const body=`<div class="ops22">
    <section class="olinks">${[['#control/ground/sensors','3,987 tags','Explore sensors'],['#control/ground/cameras','112 views','Open camera desk'],['#control/ground','2 ground roles','Mission Control'],['#control/crew/lights','6 crew','Lighting and windows']].map(([p,k,t])=>`<a href="${p}"><strong>${k}</strong>${t} ↗</a>`).join('')}</section>
    <section class="paper oplan"><div><div class="zey">01   /   P11 access review</div><h2>Trace a route to a landing</h2>
    <label>Starting room<select id="oRoom">${A.bays.map(b=>`<option value="${b.tag}">${b.tag} · ${b.name}</option>`).join('')}</select></label>
    <label>Scenario<select id="oMode"><option value="normal">Nearest local landing</option><option value="edge" selected>Worst single segment blocked</option><option value="door">Nearest landing unavailable</option><option value="pair0">Separate path A</option><option value="pair1">Separate path B</option><option value="remote">Both core landings lost</option></select></label>
    <div id="oResult" aria-live="polite"></div>
    <p>Distances start at each room center and stop at the landing threshold. They exclude travel to grade, furniture, door swing, queuing, smoke and rescue delays.</p>
    <div id="oLook" class="zlinks"></div></div>
    <div class="omap"><div id="oDrawing"></div><div class="okey"><span>● Start</span><span>━ Route</span><span>× Closure</span><span>▧ Overlapping ramps</span></div></div></section>
    <section class="paper zafter"><div class="zey">02   /   Open safety items</div><h2>Two proposed ramp pairs overlap</h2>
    <p>All 82 rooms retain a route to a local landing in 29,766 single-segment tests. PW-01 and WT-01 have the longest core detours at 64.5 m. The two core thresholds are 30 m apart. Loss of both would force travel through another wing. No such route has exit credit.</p>
    <div class="owarn">The plans end above grade. At the southwest corner W-X1A overlaps S-X1B. At the southeast corner E-X1B overlaps S-X1A. Each pair shares 19.36 m² in the folded ramp study.</div>
    <p>A 1.531 m rise requires 24.47 m for the straight 1:12 study with four landings. The cover cuts are only 12 or 16 m long. A three-run folded alternative at 1:13 fits within 10.63 × 4.40 m with just 0.20 m of total width left before walls and rails. Offset or reorient the corner approaches, then recheck all 14 routes through to a safe assembly point. Hold expansion pending smoke, door, access and assisted-rescue review.</p>
    <p>The separate rover sleeve and EVA door share a chamber. The existing EVA ramp has three 7.2 m runs at 7.09% grade. Its approach comes within 0.05 m of the vehicle lane. A protected separation study is still needed. Neither transfer path counts as an independent exit.</p>
    <div class="zlinks">${file('Room-egress','All 82 rooms') }${file('Discharge-review','Ramp studies') }${file('Exit-pairs','Paired losses') }${download(D+'Blocked-paths.zip','All single cuts')}${a('#habitat/assembly/rover','Rover and EVA model')}</div></section>
    <section class="paper zafter"><div class="zey">03   /   Operations</div><h2>Six crew and a continuous ground watch</h2>
    <p>One ground operator tracks habitat systems. A second handles communication, headcounts and external response. Three eight-hour watches with 15 minutes of overlap per handover require 49.5 person-hours per day. Provide relief and field rescue separately.</p>
    ${table(['Local time','Pair 1','Pair 2','Pair 3','Research lights','Ground check'],W.day.map(r=>[r[0],...r.slice(2,5),r[6],r[7]]))}
    <p>The dimmer values are exercise settings. Independent alarms and escape lighting must still work when every display is dark.</p>
    <div class="zlinks">${file('Crew-watch','Crew schedule') }${file('Staffing','Seat hours') }${file('Operations-checks','Review checklist')}</div>
    <div class="obrief">${W.brief.map(([title,lead,act,check])=>`<details><summary>${title}</summary><p><b>${lead}</b> · ${act}</p><p>${check}</p></details>`).join('')}</div></section>
    <section class="paper zafter" id="opsLoad"><div class="zey">04   /   Mission Control</div><h2>Camera access and December power</h2><p>Mission Control can view all 112 simulated cameras at any hour without crew approval. Ground access is read-only. The plan excludes private areas, audio and recording. In a link outage the video goes blank and telemetry is marked stale. Available views return automatically when the link recovers.</p>
    <p>The 97 additions use 1.455 kW at 15 W each, or 36 kWh per day from the source at 97% efficiency. All 112 would use 1.68 kW at the devices and need 560 Mbps at 4 Mbps per stream with 25% overhead. The 24-hour watch adds 1.45 kW from 22 to 06 for both desks, video wall and room equipment, bringing the total increase to 47.96 kWh per day. The 2 and 5 kW cases test additional continuous loads for uncertain equipment.</p>
    ${table(['12 in cover · 31 days','Weather','Demand, kWh','PV, kWh','PV / load','Low store, kWh','Unserved, kWh'],W.power.filter(r=>r[0]===12&&r[2]===31).map(r=>[r[3],r[1]==='base'?'Baseline':'Cloud stress',fmt(r[6],0),fmt(r[7],0),fmt(r[8],1)+'%',fmt(r[9],0),fmt(r[11],0)]))}
    <p>The 24-hour watch uses 238,430 kWh in the baseline December case. The cloud scenario leaves 56,744 kWh unmet. The original protected schedule drops the cameras and ground desks. Keeping them, their network and the ground room on for 24 hours would require a separate allowance of about 162 kWh AC, or 350 kWh nameplate with the study margins. No battery has been allocated. A power or link outage can still interrupt video.</p>
    <div class="zlinks">${file('Operational-cameras','Camera schedule') }${file('Coverage','Station coverage') }${file('Video-budget','Bandwidth') }${file('Winter-power','All power cases') }${file('Watch-backup','Watch backup') }${a('#habitat/sim','Mission simulator')}</div></section>
    <section class="paper zafter"><div class="zey">05   /   Site</div><h2>Inspect openings and soil loss</h2><p>At 36 inches of nominal cover the geometry model leaves 0.87% of the projected sky open at the hub, 59.29% at the dock and 97.05% at the EVA ramp. Inspect the portals, exit cuts, stacks, roof tracks and drainage after disturbance or freeze and thaw. The 25% erosion comparison screens soil paths only. It cannot predict radiation dose.</p><div class="zlinks">${file('Cover-screen','Depth and exposure') }${file('Operations-sources','Review references') }${a('#site/zucrow/cover','Covered site map')}</div></section></div>`;
    frame('Crew operations and safety','operations',body,outside(D+'ASTRO-USA_Operations22.pdf','Read report','outline')+download(D+'Stage22-Review.zip','Download data'));
    const room=el('oRoom'),mode=el('oMode');
    room.value=Object.hasOwn(R.rooms,detail)?detail:'PW-01';
    function show(){
       const id=room.value,r=R.rooms[id];mode.querySelector('option[value="remote"]').disabled=!r.remote;
       if(mode.value==='remote'&&!r.remote)mode.value='edge';
       const k=mode.value,row=k.startsWith('pair')?r.pair[+k.at(-1)]:r[k],to=row[1],view=W.cams.find(x=>x[1]===to);
       el('oDrawing').innerHTML=drawing(id,row,r,k);
       el('oResult').innerHTML=`<strong>${fmt(row[0])} m</strong><b>${id} → ${to}</b><p>${k==='edge'?'Segment '+r.idx+' closed. ':k==='door'?r.normal[1]+' unavailable. ':k==='remote'?'No local escape. Cross-wing path shown for study only. ':''}Nearest under normal conditions is ${fmt(r.normal[0])} m. ${conflicts.includes(to)?'A ramp conflict affects this landing.':''}</p>`;
       el('oLook').innerHTML=a('#control/ground/cameras/'+view[0],view[0]+' · landing')+a('#control/instruments/map/'+id,'Room tags')+a('#control/walk/'+id,'Walkthrough');
    }
    room.onchange=mode.onchange=show;show();
    if(detail==='power')requestAnimationFrame(()=>el('opsLoad')?.scrollIntoView({block:'start'}));
 }
 return {page,sheet,drawing};
})();
