'use strict';
if(typeof ZUCROW_ONE!=='undefined'&&ZUCROW_ONE.cabin)MOCK_SHAPES.models.BAY=ZUCROW_ONE.cabin.model;
const FitLab=(()=>{
 const views={
  BAY:['Crew bay','P03 · 2 berths',-0.64,.68,9850,'U-A3, U-A4 and CQ-03 each have two berths, two end doors, a worktop, lockers and a recessed TV. The exterior stays opaque. Check the two end clearances independently.'],
  LOCK:['Airlock','AL · Room pressure',-.57,.70,8530,'Keep the central marker open. Separate clean gear and return bags. Both leaves open into their own zone. No seal, pressure cycle or powered interlock.'],
  LINK:['Rover tunnel','LINK · Stationary transfer',-.91,.44,6220,'Each joint retains 300 mm overlap at full reach. The mock bridge comes out before movement. Green bands are witness marks only.'],
  RING:['Connector','RING · Alignment gauge',-.71,.33,4550,'Eight loose gauge pins check alignment. The green rings indicate inspection positions. No preload, seal or load rating.'],
  SUIT:['Analog suit','SUIT · Open-face study',1.04,.18,3020,'A removable dummy pack and an open hood surround a manikin. This model cannot supply oxygen or protect against pressure, dust or radiation.'],
  CAB:['Parked cabin','CAB · Two seats',-.67,.65,8600,'Aft transfer aligns with the deployed sleeve. The independent side opening needs a landing and a route to grade. The cabin cannot drive.']
 };
 const centres={BAY:[0,0,900],LOCK:[0,0,1060],LINK:[1800,0,1030],RING:[0,0,1050],SUIT:[0,0,984],CAB:[2100,0,730]};
 function mesh(key,{angle=90,stroke=100,cut=true,explode=false,picked=-1}={}){
   const v=[],idx=[],sh=[],ids=[],labels=[''];
   let i=-1;
   for(const [name,color,op,shift,vertices,faces]of MOCK_SHAPES.models[key]){
     i++;
     if(cut&&!explode&&(['lid','skirt'].includes(op)||op.endsWith('top')))continue;
     if(key==='LINK'&&stroke<100&&op==='bridge')continue;
     const n=labels.push(i)-1,offset=v.length,isDoor=op.startsWith('door'),s=op==='doorA'?-1:1;
     const translate=op.startsWith('slide')?Number(op[5])*11*(stroke-100):0;
     const axis=s*(key==='LOCK'?2585:4090),c=Math.cos(angle*Math.PI/180),t=s*Math.sin(angle*Math.PI/180);
     for(let j=0;j<vertices.length;j+=3){
        let x=vertices[j],y=vertices[j+1],z=vertices[j+2];
        if(isDoor){const a=x-axis,b=y+580;x=axis+c*a-t*b;y=-580+t*a+c*b}
        v.push(x+translate+(explode?shift[0]:0),y+(explode?shift[1]:0),z+(explode?shift[2]:0));
     }
     const rgb=picked===i?0xffcf59:parseInt(MOCK_SHAPES.colors[color],16);
     for(let j=0;j<faces.length;j+=3){
       const l=faces[j]*3+offset,o=faces[j+1]*3+offset,p=faces[j+2]*3+offset;
       const a=v[o]-v[l],b=v[o+1]-v[l+1],d=v[o+2]-v[l+2],e=v[p]-v[l],f=v[p+1]-v[l+1],g=v[p+2]-v[l+2];
       const nx=b*g-d*f,ny=d*e-a*g,nz=a*f-b*e;
       const mag=Math.hypot(nx,ny,nz);if(mag<1e-7)continue;
       const light=.72+.37*(.8*nz-.32*nx-.41*ny)/mag;
       const channel=k=>Math.min(255,Math.floor(((rgb>>k)&255)*light));
       sh.push(0xff000000|channel(0)<<16|channel(8)<<8|channel(16));ids.push(n);idx.push(l,o,p);
     }
   }
   return {v:new Float32Array(v),idx:new Uint32Array(idx),sh:new Uint32Array(sh),ids:new Uint16Array(ids),labels};
 }
 function camera(key,w,h,{yaw=views[key][2],pitch=views[key][3],explode=false,zoom=1,stroke=100}={}){
   const target=centres[key].slice();
   if(key==='LINK')target[0]+=11*(stroke-100)+(explode?720:0);
   if(key==='RING'&&explode)target[0]-=180;
   return {target,yaw,pitch,walk:false,scale:Math.min(w,h*1.3)*zoom/(views[key][4]*(explode?1.25:1))};
 }
 function clearance(index,yaw){
    const [name,l,w,h]=MOCK_PROBES[index],a=yaw*Math.PI/180;
    const projection=w*Math.cos(a)+l*Math.sin(a),side=(1040-projection)/2-20,head=2070-h-30;
    return {name,l,w,h,projection,side,head,turn:Math.hypot(w+40,l+40)};
 }
 function estimate(hours,review,shopRate,engRate){
    const materials=MOCK_PLAN.bom.reduce((v,r)=>v+(r[7]!==''?r[7]*r[4]:0),0);
    const student=materials+review*engRate;
    return {materials,student,paid:student+hours*shopRate};
 }
 return {views,mesh,camera,clearance,estimate};
})();
function mockupPage(){
 const root='primary-habitat/mockup/',link=(file,label)=>download(root+file,label);
 const {views}=FitLab;
 const stats={
 BAY:[['Deck','8.50 × 3.20 m¹'],['Narrow aisle','1.56 m'],['Pull depth','1.58 m']],
 LOCK:[['Body','5.49 × Ø4.00 m'],['Split opening','1.20 m'],['End leaf pitch','5.17 m']],
 LINK:[['Nested','1.40 m'],['Extended','3.60 m'],['Deck corner gap','15.8 mm']],
 RING:[['Bore','Ø2.50 m'],['Witness gap','3 mm'],['Pin radial play','5 mm']],
 CAB:[['Body','4.20 × 3.20 m'],['Aft square','2.40 m'],['Apron left','2.18 m']],
 SUIT:[['Height','1.96 m'],['Width','0.90 m'],['Depth','0.575 m']]
 };
 const button=(id,name)=>'<button type="button" id="mk'+id+'">'+name+'</button>';
 const group=(id,name)=>'<label>'+name+'<select id="mk'+id+'"></select></label>';
 const field=(k,label,n)=>'<label>'+label+'<input id="mk'+k+'" type="number" min="0" step="any" value="'+n+'"></label>';
 const range=(id,label,max,n)=>'<label>'+label+' <output id="mk'+id+'N"></output><input id="mk'+id+'" type="range" min="0" max="'+max+'" value="'+n+'"></label>';
 const row=(h,t)=>'<div><dt>'+esc(h)+'</dt><dd>'+esc(String(t))+'</dd></div>';
 main.innerHTML='<div class="sheet cd mk">'+toolbar('Fit lab','',outside('primary-habitat/controls/ASTRO-USA_Controls.pdf','Cabin drawings · P03','outline')+'<a class="primary" href="#habitat/assembly">One-story habitat →</a>','STAGES 07–09  /  FULL-SCALE MOCK-UPS')+
 '<div class="cdTabs mSix">'+Object.entries(views).map(([id,v])=>button(id,v[0])).join('')+'</div>'+
 '<div class="cdGrid"><section class="cdView"><div class="cdTop"><b id="mkLabel"></b><div>'+button('Minus','−')+button('Plus','+')+button('Reset','Reset')+'</div></div>'+
 '<div class="cdFrame"><canvas id="mkModel" tabindex="0" aria-label="Mock-up. Drag to rotate or use arrow keys. Pick a component for its CAD identifier."></canvas></div><div class="cdFoot"><span>Drag to rotate · pick a part</span><span id="mkPicked" role="status"></span></div></section>'+
 '<aside class="cdRight"><div class="overline">Inspect the fit</div><div class="cdLine">'+button('Cut','Cutaway')+button('Explode','Explode')+'</div><div id="mkSwing">'+range('Angle','Leaf swing',90,90)+'</div><div id="mkTravel">'+range('Stroke','Tunnel reach',100,100)+'</div><div id="mkInfo"></div>'+download('primary-habitat/farm/ASTRO-USA_BAY_P03.zip','P03 crew STEP')+link('Stage07-Models.zip','Archive · six STEP models')+'</aside></div>'+
 '<div class="cdNote"><b>Room pressure only</b><span>These are dimensional studies. Keep real exits available. No occupied deployment, pressure operation, human suspension or driving is authorized.</span></div>'+
 '<div class="cdTabs mkSub">'+button('Gauge','Door check')+button('Route','Zucrow routes')+button('Trial','Physical trials')+button('Budget','Parts & cost')+button('Cover','Cover study')+'</div>'+
 '<section class="paper mkPanel" id="mkGaugePanel"><div class="mkPair"><div><h2>Will it pass straight through?</h2><p>The two end doors in both the crew bay and the lock share the same 90° gauge. Adjust cargo yaw below. The leaf control above is a separate swing study.</p>'+group('Probe','Envelope')+range('Yaw','Yaw from straight',90,0)+'<p>We reserve 20 mm on each side, 20 above and 10 below. The template excludes handholds, carried equipment and movement unless shown. A straight fit cannot establish an assisted escape route.</p></div><div class="mkResult"><div id="mkGaugeArt"></div><div id="mkResult" role="status"></div></div></div></section>'+
 '<section class="paper mkPanel" id="mkRoutePanel" hidden><div class="mkPair"><div><h2>Two ways out on one deck</h2><p>All 40 long bays including CQ-03, ECL-01 and FX-03 have their own A and B approaches. Choose a bay and compare separate routes with the most disruptive single missing link.</p>'+group('Bay','Starting bay')+'<div class="cdLine">'+button('Pair','Both exits')+button('Lost','Block one link')+'</div><div id="mkDistance"></div><p>Paths stop at candidate landings, 1.5308 m above local grade. The hub and airlock are outside this test. The 135 upstairs lockers need new space before the shelf allowance becomes a planting plan.</p><a class="textlink" href="#habitat/assembly/rover">Rover Moon / Mars yard →</a></div><div id="mkPlan"></div></div></section>'+
 '<section class="paper mkPanel" id="mkTrialPanel" hidden><h2>Physical trials</h2><p>All twelve are pending. Start with floor marks and unloaded templates. Stop for any conflict, uncontrolled movement, inaccessible release or loss of the independent exit. Resolve hazards with the responsible Purdue reviewers before people enter a fixture.</p>'+link('Trial-log.csv','Blank trial log')+MOCK_PLAN.trials.map(([name,lead,job,gate],i)=>'<details><summary>'+String(i+1).padStart(2,'0')+'　'+esc(name)+' · '+esc(lead)+'</summary><p>'+esc(job)+' '+esc(gate)+'</p></details>').join('')+'</section>'+
 '<section class="paper mkPanel" id="mkBudgetPanel" hidden><h2>First floor-marking trial</h2><p>Two five-sheet bundles and three tape rolls. Enter hours and rates to compare the same flat trial with paid or donated setup time. Professional review stays in both cases. Rates start at May 2023 local mean wages from BLS. Hours are editable planning assumptions.</p><div class="mkInputs">'+field('Shop','Setup hours',20)+field('Eng','Review hours',4)+field('Rate','Shop USD/h',27.28)+field('Pro','Review USD/h',46.08)+'</div><div id="mkTotals" role="status"></div><p>Partial direct subtotal only. Excludes freight, tax, tools, overhead, benefits, fees, building work and the physical fixtures. A blank price means quote required. The 50 lines include future scope.</p>'+link('Mockup-BOM.csv','Parts register')+'<details><summary>All parts and cost status</summary>'+missionTable(['ID','Item','Quantity','USD / unit'],MOCK_PLAN.bom.map(r=>[r[0],r[3],r[4]+' '+r[5],r[7]||'Open']))+'</details></section>'+
 '<section class="paper mkPanel" id="mkCoverPanel" hidden><h2>Cover study · planned</h2><p>Stages 15 and 20 compare the same single-floor geometry in nine cases. Keep doors, vents, inspection points and the rover interface open. Test a separately supported canopy alongside direct cover. No dose, structural or thermal result is claimed here.</p>'+missionTable(['Setting','Exposed','12 in · 0.3048 m','3 ft · 0.9144 m','Additional conditions'],MOCK_PLAN.covers.filter(r=>!r[1]).map(r=>[r[0],'Baseline','Planned','Planned',r[4]]))+'<p>Check solar particle events, galactic cosmic rays, secondary neutrons and sight lines to the sky near entrances. Purdue needs separate soil gas and background measurements. The buried profile is a candidate for weather, debris and dust protection.</p><div class="subnav"><a class="primary" href="#habitat/assembly/cover">View the cover in 3D →</a>'+link('Cover-cases.csv','Test matrix')+'</div></section>'+
 '<div class="paper mkDocs"><h2>Drawings and evidence</h2><p>Stage 07 files retain the earlier 37-bay study and three-berth detail. Use BAY P03 for cabin details and ZR1 P04 for the current placement of all three cabins. <a class="textlink" href="#control/instruments">Open the current ZR1 P04 plans and instrument map →</a></p><div class="subnav">'+download('primary-habitat/farm/Cabin-components.csv','Two-berth parts')+download('primary-habitat/farm/Cabin-fitout.csv','Three-cabin fit-out')+link('Stage07-Review.zip','Stage 07 DXF and CSV')+link('Transit-tests.csv','160 transits')+link('Clearance-matrix.csv','62 fit checks')+link('Motion-checks.csv','Motion checks')+link('Mockup-components.csv','Part IDs')+'</div><p>The research TVs stay behind recessed frames. A flight design would also need to address direct observation through hatches under NASA-STD-3001 Vol. 2 §8.4.2.3. The display cannot satisfy that provision.</p><details><summary>Sources and assumptions</summary>'+MOCK_PLAN.refs.map(([id,org,use,url])=>'<p>'+outside(url,esc(id+' · '+org),'textlink')+' '+esc(use)+'</p>').join('')+'</details></div></div>';
 const e=k=>el('mk'+k),press=(k,state)=>e(k).setAttribute('aria-pressed',String(state));
 const canvas=e('Model'),ctx=canvas.getContext('2d'),renderer=HabitatCAD.renderer();
 let key,mesh,op,yaw,pitch,zoom,drag,frame,over,hit;
 function paint(){
    if(!mesh||over)return;
    const f=Math.min(1.6,window.devicePixelRatio||1,1350/canvas.clientWidth);
    const w=Math.round(canvas.clientWidth*f),h=Math.round(canvas.clientHeight*f);
    if(!w||!h)return;
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
    const cam=FitLab.camera(key,w,h,{...op,yaw,pitch,zoom});
    const pic=renderer(mesh,cam,w,h);hit=pic.hit;
    ctx.putImageData(new ImageData(pic.image,w,h),0,0);
 }
 function request(){if(!frame)frame=requestAnimationFrame(()=>{frame=0;paint()})}
 function update(){
    for(const k of Object.keys(views))press(k,k===key);
    e('Label').textContent=views[key][1];press('Cut',op.cut);press('Explode',op.explode);
    e('Cut').hidden=['RING','SUIT'].includes(key);
    e('Swing').hidden=!['BAY','LOCK'].includes(key);e('Travel').hidden=key!=='LINK';
    e('AngleN').textContent=op.angle+'°';e('StrokeN').textContent=((1400+22*op.stroke)/1000).toFixed(2)+' m';
    e('Picked').textContent=op.picked<0?MOCK_SHAPES.models[key].length+' parts':key+'-'+String(op.picked+1).padStart(3,'0')+' · '+MOCK_SHAPES.models[key][op.picked][0];
    e('Info').innerHTML='<h2>'+views[key][0]+'</h2><p>'+views[key][4]+'</p><dl>'+stats[key].map(r=>row(...r)).join('')+'</dl>'+(key==='BAY'?'<p>¹ Overall shell length × deck width. Clear length between caps is 8.26 m.</p>':key==='LINK'?'<p>'+(op.stroke<100?'Bridge removed.':'Bridge gauges inserted at full reach.')+'</p>':'');
    mesh=FitLab.mesh(key,op);request();
 }
 function reset(k){
    key=k;yaw=views[k][2];pitch=views[k][3];zoom=1;
    op={cut:['BAY','LOCK','CAB'].includes(k),angle:90,stroke:100,explode:k==='RING',picked:-1};
    e('Angle').value=90;e('Stroke').value=100;update();
 }
 for(const k in views)e(k).onclick=()=>reset(k);
 for(const k of ['Angle','Stroke'])e(k).oninput=()=>{op[k.toLowerCase()]=+e(k).value;op.picked=-1;update()};
 for(const k of ['Cut','Explode'])e(k).onclick=()=>{
   const id=k.toLowerCase();op[id]=!op[id];if(op[id])op[id==='cut'?'explode':'cut']=false;op.picked=-1;update();
 };
 e('Reset').onclick=()=>reset(key);
 for(const [id,factor]of [['Plus',1.2],['Minus',1/1.2]]){
   e(id).setAttribute('aria-label',id==='Plus'?'Zoom in':'Zoom out');
   e(id).onclick=()=>{zoom=Math.max(.60,Math.min(3.5,zoom*factor));request()};
 }
 function turn(dx,dy){yaw-=dx;pitch=Math.min(1.53,Math.max(-.58,pitch+dy));request()}
 canvas.onpointerdown=ev=>{canvas.setPointerCapture(ev.pointerId);drag=[ev.clientX,ev.clientY,0]};
 canvas.onpointermove=ev=>{
   if(!drag)return;
   const dx=ev.clientX-drag[0],dy=ev.clientY-drag[1];drag=[ev.clientX,ev.clientY,drag[2]+Math.hypot(dx,dy)];turn(dx*.009,dy*.008);
 };
 canvas.onpointerup=ev=>{
   if(drag&&drag[2]<5&&hit){
      const r=canvas.getBoundingClientRect(),i=hit((ev.clientX-r.left)*canvas.width/r.width,(ev.clientY-r.top)*canvas.height/r.height);
      op.picked=Number.isInteger(i)&&i!==op.picked?i:-1;update();
   }drag=null;
 };
 canvas.onpointercancel=()=>drag=null;
 canvas.onkeydown=ev=>{
    const d={ArrowLeft:[-.12,0],ArrowRight:[.12,0],ArrowUp:[0,.12],ArrowDown:[0,-.12]}[ev.key];
    if(d){ev.preventDefault();turn(...d)}
 };
 const resize=new ResizeObserver(request);resize.observe(canvas);clean=()=>{over=true;cancelAnimationFrame(frame);resize.disconnect()};
 reset('BAY');
 const options=arr=>arr.map((s,i)=>'<option value="'+i+'">'+esc(s)+'</option>').join('');
 e('Probe').innerHTML=options(MOCK_PROBES.map(x=>x[0]));
 function gauge(){
   const a=+e('Yaw').value,t=FitLab.clearance(+e('Probe').value,a);
   const col=t.side<0||t.head<0?'#b54d37':'#0c776e',w=t.projection*.12,h=t.h*.12;
   e('YawN').textContent=a+'°';
   e('GaugeArt').innerHTML='<svg role="img" aria-label="Elevation of clear portal and projected cargo" viewBox="-160 -284 320 302"><path fill="#dce9ee" d="M-72 0V-252H72V0Z"/><rect x="-62.4" y="-248.4" width="124.8" height="248.4" fill="#fff" stroke="#27465b" stroke-width="2"/><rect x="'+(-w/2)+'" y="'+(-h-1.2)+'" width="'+w+'" height="'+h+'" fill="'+col+'" fill-opacity=".48" stroke="'+col+'"/><path stroke="#34506a" d="M-145 0h290"/><text x="0" y="-263" fill="#273d4a" text-anchor="middle" font-size="14">1,040 mm centred</text></svg>';
   e('Result').innerHTML='<h3 style="color:'+col+'">'+(t.side>=0&&t.head>=0?'Fits this projection':'Revise the approach')+'</h3><dl>'+[['Per side',t.side],['Overhead',t.head],['Turn square',t.turn]].map(([l,x])=>row(l,x.toFixed(1)+' mm')).join('')+'</dl>';
 }
 e('Probe').onchange=e('Yaw').oninput=gauge;gauge();
 let loss=false;
 const s=ZUCROW_ONE.layout;
 e('Bay').innerHTML=options(s.bays.map(b=>b.tag+' · '+b.use));e('Bay').value=s.bays.findIndex(b=>b.tag==='U-A3');
 function plan(){
   const b=s.bays[e('Bay').value],r=b.routes,paths=loss?[r.worst]:r.pair;
   press('Pair',!loss);press('Lost',loss);
   function path(list,c,w){return '<polyline fill="none" points="'+list.map(([x,y])=>x+','+(-y)).join(' ')+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linejoin="round" stroke-linecap="round"/>'}
   let art=s.lines[0].map(line=>path(line,'#d1dfe5',3.8)).join('');
   for(const j of s.bays){
     const [x,y]=j.mid;
     art+='<rect x="'+(x-2.15)+'" y="'+(-y-4.25)+'" width="4.3" height="8.5" rx="1.3" fill="'+(j===b?'#efb942':ZUCROW_ONE.cabin?.crew[j.tag]?'#64c4cd':j.tag.startsWith('FX-')?'#bbacd9':j.tag[0]==='F'?'#b4d6c8':'#8fadc1')+'"/>';
   }
   for(const [id,[x,y]]of s.goals[0])art+='<text x="'+(x+Math.sign(x)*3.1)+'" y="'+(-y+.8)+'" text-anchor="middle" font-size="2.5" fill="#233f56">'+id+'</text>';
   paths.forEach((p,i)=>{art+=path(p.path,i?'#16756c':'#213e70',1.05)});
   if(loss)art+=path(r.worst.cut,'#ba4237',1.25);
   e('Plan').innerHTML='<svg viewBox="-38 -34 76 68" role="img" aria-label="Selected routes to side landings">'+art+'</svg>';
   e('Distance').innerHTML=paths.map(t=>'<p><b>'+t.door+' → '+t.to+' · '+t.m.toFixed(2)+' m</b></p>').join('')+(loss?'<p>Red marks a lost segment. The blue route is the shortest remaining path.</p>':'<p>A is blue and B is green. These paths share no gallery junctions.</p>');
 }
 e('Bay').onchange=plan;e('Pair').onclick=()=>{loss=false;plan()};e('Lost').onclick=()=>{loss=true;plan()};plan();
 function totals(){
   const values=['Shop','Eng','Rate','Pro'].map(id=>e(id).valueAsNumber);
   if(!values.every(v=>Number.isFinite(v)&&v>=0)){e('Totals').textContent='Use zero or a positive number in every field.';return}
   const a=FitLab.estimate(...values);
   e('Totals').innerHTML=[['Materials only',a.materials],['Student setup',a.student],['Paid setup',a.paid]].map(([label,c])=>'<div>'+label+'<b>$'+c.toFixed(2)+'</b></div>').join('');
 }
 for(const k of ['Shop','Eng','Rate','Pro'])e(k).oninput=totals;
 totals();
 const sub=['Gauge','Route','Trial','Budget','Cover'];
 function panel(id){for(const k of sub){e(k+'Panel').hidden=id!==k;press(k,k===id)}}
 for(const k of sub)e(k).onclick=()=>panel(k);
 const section=sub.find(k=>location.hash.endsWith('/'+k.toLowerCase()));panel(section||'Gauge');
 if(section)e(section).scrollIntoView({block:'center'});
}
