'use strict';
const Brush11=(()=>{
 const D=BRUSH11,root='primary-habitat/reinforce/',get=(name,label)=>download(root+name,label);
 const zones={PV1:'PV1 · West field',PV2:'PV2 · East field',W:'Roof · West',E:'Roof · East',IW:'Roof · Inner west',IE:'Roof · Inner east',S:'Roof · South'};
 const id=k=>document.getElementById('b11'+k);
 function spec(t){
   const L=t[5],s=L+2*D.over,rail=L+2*D.extra,time=2*s/D.speed;
   return {L,s,rail,time,kg:D.motion+D.fixed+2*D.line*rail,wh:time*D.watts/3600};
 }
 // Travel includes both stops. After reversal the entire aperture is already swept.
 function cycle(t,p){
    const {L,s,time}=spec(t),r=Math.max(0,Math.min(1,p));
    const x=s*(1-Math.abs(2*r-1))-D.over,covered=Math.min(1,Math.max(0,x/L));
    return {x,covered:r>=.5?1:covered,elapsed:r*time,phase:r===1?'Parked · complete':r===0?'West dock':r<.5?'Sweeping east':r===.5?'East limit':'Returning west'};
 }
 const tri=[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7];
 const lib={},sin=Math.sin(67*Math.PI/180),cos=Math.cos(67*Math.PI/180);
 function overlay(parts,pal,scene,land,height){
   if(!land&&!height)return;
   Object.assign(pal,{guide11:'91aeb7',sweep11:'ffb348',trim11:'115f65'});
   for(const [k,i,j,x,y,L]of D.tables){
     const ground=k.startsWith('PV');
     if(ground?!land:!height)continue;
     const g='SWEEP-'+L;
     // Same component envelopes as the STEP, drawn parked at the west end.
     if(!lib[g])lib[g]=D.forms[L].map(([tag,u,v,n,w,h,d])=>{
       const a=[];
       for(const t of [n,n+d])for(const [q,r]of [[u,v],[u+w,v],[u+w,v+h],[u,v+h]])a.push(q,r*cos-t*sin,r*sin+t*cos);
       return [tag==='guide'?'guide11':['motor','bridge','truck'].includes(tag)?'sweep11':'trim11',a,tri];
     });
     parts[g]=lib[g];
     scene.push([(ground?'BRUSH-FIELD-':'BRUSH-UPPER-')+k+'-'+i+'-'+j,g,x,y+.03*sin,.68+(ground?0:height),0,1,0]);
   }
 }
 function batch(limit){
   const ends=Array(limit).fill(0);
   for(const s of D.tables.map(t=>spec(t).time).sort((a,b)=>b-a))ends[ends.indexOf(Math.min(...ends))]+=s;
   return [Math.max(...ends),limit*D.watts/1000];
 }
 function image(t){
   const {L}=spec(t),w=820,x=62,n=t[6],u=1.134*w/L;
   const panels=Array.from({length:n},(_,i)=>`<rect x="${x+i*1.154*w/L}" y="77" width="${u}" height="113" fill="url(#b11cells)" stroke="#88b9d6" stroke-width="1.2"/>`).join('');
   return `<svg viewBox="0 0 944 284" role="img" aria-label="Face view of ${n} modules. A single brush spans the slope and sweeps east then returns west."><defs>
   <pattern id="b11cells" width="${u/3}" height="18.84" patternUnits="userSpaceOnUse" x="62" y="77"><rect width="100%" height="100%" fill="#19517e"/><path d="M0 19V0H${u/3}" fill="none" stroke="#6fa4c2" stroke-width="1"/></pattern>
   <pattern id="b11dust" width="83" height="48" patternUnits="userSpaceOnUse"><rect width="83" height="48" fill="#c99e69" opacity=".54"/>${Array.from({length:39},(_,i)=>`<circle cx="${(i*37+5)%83}" cy="${(i*11+i*i*13)%47}" r="${i%4*.44+.7}" fill="#ffdd9a" opacity=".73"/>`).join('')}</pattern></defs>
   <text x="48" y="35">WEST  /  HOME</text><text x="472" y="35" text-anchor="middle" fill="#8cddc9">ONE TRAVEL AXIS</text><text x="896" y="35" text-anchor="end">EAST  /  LIMIT</text>
   <rect x="62" y="77" width="820" height="113" fill="#0c263c"/>${panels}
   <rect id="b11dustcover" x="62" y="77" height="113" width="820" fill="url(#b11dust)"/>
   <path d="M33 65H911M33 202H911" stroke="#97bccd" stroke-width="8"/>
   <path d="M33 56V74M33 193V211M911 56V74M911 193V211" stroke="#fff" stroke-width="5"/>
   <g id="b11head"><rect x="-8" y="64" rx="3" width="16" height="139" fill="#ffb141"/><path d="M-5 78V189" stroke="#fff2c9" stroke-width="4" stroke-dasharray="2 1"/><path d="M-13 65H13M-13 202H13" stroke="#f6c575" stroke-width="15"/></g>
   <path d="M62 228V238H882V228" stroke="#729ab3" stroke-width="2" fill="none"/><text x="472" y="266" text-anchor="middle">${L.toFixed(3)} m   ·   ${n} PANELS</text></svg>`;
 }
 function page({frame,fmt,metrics,a}){
   frame('Automatic solar brush','brush',`<div class="b11">
    <div class="zgrid"><section class="paper"><div class="zey">Single-axis drive   /   simulation</div>
    <h2>One pass across the full panel face</h2>
    <div class="b11sel"><label>Array<select id="b11area">${Object.entries(zones).map(([v,label])=>`<option value="${v}">${label}</option>`).join('')}</select></label>
    <label>Table<select id="b11table"></select></label><label>Playback<select id="b11rate"><option value="60">60×</option><option value="10">10×</option><option value="1">Real time</option></select></label></div>
    <div class="b11viz"><div id="b11view"></div><div class="b11read"><span id="b11status" role="status"></span><strong id="b11pct"></strong></div></div>
    <input id="b11slider" aria-label="Position in cleaning cycle" type="range" min="0" max="10000" step="1" value="0"/>
    <div class="b11bar"><button id="b11go">Start sweep</button><button id="b11reset">Reset dust</button><output id="b11clock"></output></div>
    <p>The gold carriage spans the full 1.762 m slope. A single motor keeps both ends moving together. The brush travels 120 mm past each edge, reverses at the east limit and parks clear of the west edge. The drawing enlarges the tracks and end travel.</p>
    </section><aside class="zpanel"><div class="zey">Table dimensions and drive</div><h2 id="b11name"></h2><div id="b11spec"></div>
    <p>One replaceable strip runs between guides on the high and low edges. No second motion axis is needed. Blue indicates area traversed. The display makes no prediction of dust removal.</p>
    <div class="zlinks">${a('#site/zucrow/cover','View on site') }${a('#habitat/solar','Solar output') }${a('#habitat/structure','Cover loads')}</div></aside></div>
    <section class="paper zafter"><div class="zey">304 ground tables   /   108 upper tables</div><h2>What one cleaning cycle costs</h2>
    <p>All 10,042 panels have brush coverage. A 120 W drive moving at 0.10 m/s would use 3.30 kWh in each ground field and 1.19 kWh on the mound per return cycle. The site total is 7.79 kWh before standby, losses and retries. If all drives start together they draw 49.44 kW. A staggered schedule can reduce that peak. The Stage 17 and 18 balances exclude this new demand and give no credit for cleaner glass.</p>
    <div class="b11queue"><label>Simultaneous drives<select id="b11limit">${[1,6,12,24,48,108,412].map(n=>`<option value="${n}" ${n===12?'selected':''}>${n}</option>`).join('')}</select></label><output id="b11batch" aria-live="polite"></output></div>
    <p>Longest tables start first. Each available drive slot starts the next table immediately. This estimate omits acceleration, checks and weather holds. The CSV shows the 12-drive example.</p>
    <p>Both cover depths leave 2.007 m to the nearest rim, 2.449 m to a vent cap and 1.780 m between neighboring sweep envelopes. Check the 7 mm rim margin against survey and installation tolerances. The 108 upper units add an estimated 8.03 t to the structural cases.</p>
    <div class="zlinks">${get('P11-Brush.zip','Brush STEP files') }${get('Brush-tables.csv','412 tables') }${get('Brush-limits.csv','Clearance checks') }${get('Brush-cycle.csv','12-drive schedule') }${outside(root+'ASTRO-USA_P11.pdf','Review report','outline')}</div></section>
    <section class="paper zafter"><h2>How the automatic cycle would work</h2><p>A scheduled request or a soiling alarm would queue a sweep. Check personnel clearance, acceptable weather, power and both guide positions first. Stop on an obstruction, guide mismatch, high current, failed limit or loss of power. Hold for manual inspection after a fault. The animation simulates a normal return cycle and has no hardware connection.</p>
    <p>Verify the module manufacturer’s cleaning limits, abrasion on coated glass, frame steps, dust capture and wind loads before selecting a brush. Lunar dust can resist brushing and damage surfaces. Test the materials in representative dust and vacuum before counting on lunar cleaning.</p><div class="zlinks">${outside('https://science.nasa.gov/science-research/science-enabling-technology/technology-highlights/new-moon-duster-will-help-clean-nasa-assets-in-space/','NASA lunar dust research','outline') }${outside('https://www.nrel.gov/docs/fy20osti/72853.pdf','PV coating and abrasion research','outline')}</div></section></div>`,get('P11-Brush.zip','Brush STEP')+get('Brush-tables.csv','Table list'));
   id('limit').onchange=()=>{
     const [seconds,kw]=batch(+id('limit').value);
     id('batch').textContent=fmt(kw,2)+' kW peak  ·  '+fmt(seconds/60,1)+' min for the site';
   };
   id('limit').onchange();
   let t,p=0,playing=false,prev=0,request=0;
   const go=id('go'),slider=id('slider');
   function draw(){
     const {L,time}=spec(t),s=cycle(t,p),r=Math.min(1,Math.max(0,s.x/L));
     const px=s.x<0?62+15*s.x/D.over:s.x>L?882+15*(s.x-L)/D.over:62+820*r;
     id('head').setAttribute('transform','translate('+px+' 0)');
     id('dustcover').setAttribute('x',62+s.covered*820);
     id('dustcover').setAttribute('width',(1-s.covered)*820);
     const status=(playing||!p||p>=1?'':'Paused · ')+s.phase;
     if(id('status').textContent!==status)id('status').textContent=status;
     id('pct').textContent=Math.floor(100*s.covered)+'% traversed';
     slider.value=Math.round(p*10000);
     go.textContent=playing?'Pause':p===1?'Repeat cycle':p?'Resume':'Start sweep';
     id('clock').textContent=fmt(s.elapsed,1)+' / '+fmt(time,1)+' s';
   }
   function tick(now){
     if(!go.isConnected||!playing)return;
     if(prev)p=Math.min(1,p+Math.max(0,now-prev)*Number(id('rate').value)/(spec(t).time*1000));
     prev=now;
     if(p===1)playing=false;
     draw();
     if(playing)request=requestAnimationFrame(tick);
   }
   function stop(){playing=false;cancelAnimationFrame(request)}
   go.onclick=()=>{
     if(playing){stop();draw();return}
     if(p===1)p=0;
     playing=true;prev=0;draw();request=requestAnimationFrame(tick);
   };
   slider.oninput=()=>{stop();p=slider.value/10000;draw()};
   id('reset').onclick=()=>{stop();p=0;draw()};
   function change(){
     stop();p=0;t=D.tables[+id('table').value];
     const q=spec(t);
     id('name').textContent=t.slice(0,3).join('–');
     id('view').innerHTML=image(t);
     id('spec').innerHTML=metrics([['Modules',t[6]+' × 440 W'],['Brush span','1.762 m'],['Slope','67°'],['Each guide',fmt(q.rail,3)+' m'],['One-way stroke',fmt(q.s,3)+' m'],['Round trip',fmt(q.time/60,2)+' min'],['Drive energy',fmt(q.wh,2)+' Wh'],['Added mass',fmt(q.kg,1)+' kg']]);
     draw();
   }
   function bank(){
     id('table').innerHTML=D.tables.map(([k,i,j],idx)=>k===id('area').value?`<option value="${idx}">Row ${i} · Bank ${j}</option>`:'').join('');
     change();
   }
   id('area').onchange=bank;id('table').onchange=change;bank();
 }
 return {page,overlay,spec,cycle,batch};
})();
