'use strict';
// MC in metres at the P05 survey datum. Stage 29 can reuse the site transform, colliders, portals and spawns.
const Control23=(()=>{
 const boxes=GROUND23.boxes,origin=[147,-46],doors=['Entrance','Privacy leaf'];
 const entries=boxes.filter(([name])=>doors.includes(name)).map(([name,,x,y,z,w,h])=>[name,x,y,w,h]);
 const local=(x,y)=>[x-origin[0],y-origin[1]],world=(x,y)=>[x+origin[0],y+origin[1]];
 const radius=.23;
 const blocks=boxes.filter(([name,,x,y,z,w,d,h])=>!doors.includes(name)&&name!=='Handle'&&z<1.83&&z+h>.05);
 function clear(x,y,r=radius){
   return blocks.every(([,,u,v,,w,d])=>Math.hypot(Math.max(u-x,0,x-u-w),Math.max(v-y,0,y-v-d))>=r-1e-8);
 }
 function allowed(x,y){return x>=-.96&&x<=8.96&&y>=-2.2&&y<=6.86&&clear(x,y)}
 const stops={entry:[1.65,-1.72,-.05,.11,'Entrance'],desk:[2.66,1.45,0,.17,'Operator desks'],wall:[4.99,3.95,.89,-.09,'Video wall'],rack:[4.02,2.36,-2.72,.32,'Equipment rack'],wash:[5.96,1.29,-1.47,.48,'Restroom'],break:[6,4.48,-1.58,.29,'Break area']};
 const envelope=['East wall','North wall','West pier','West window','West frame','West lintel','Sill wall','Entry wall','Lintel','Floor band'];
 const offices=['Slab','Divider','Divider header','Amenity wall','Entrance','Privacy leaf'];
 const roof=name=>name==='Roof'||name==='Ceiling light';
 function catalog(mode){
    const parts={},scene=[],colors={...GROUND23.colors,terrace:'a8b9bd',grass23:'8fa883'};
    function add(id,key,x,y,z,w,d,h){
       if(!parts[id]){parts[id]=[];scene.push([id,id,0,0,0,0,1,0])}
       parts[id].push([key,x+w/2,y+d/2,z+h/2,w,d,h]);
    }
    for(const [name,key,x,y,z,w,d,h]of boxes){
       if(mode==='walk'&&(doors.includes(name)||name==='Handle')||mode!=='walk'&&mode!=='outside'&&roof(name))continue;
       let height=h;
       if(mode==='cut'&&(envelope.includes(name)||offices.includes(name))){
          if(name!=='North wall'){if(z>.42)continue;height=Math.min(h,.42-z);}
       }
       if((mode==='cut'&&name==='Handle')||(mode==='plan'&&(name==='Divider header'||name==='Lintel')))continue;
       add(name,key,x,y,z,w,d,height);
    }
    if(['walk','outside'].includes(mode)){
       add('Apron','terrace',-2.5,-7,-.10,13,7,.13);
       add('Ground','grass23',-40,-40,-.29,80,80,.18);
    }
    return {parts,colors,scene};
 }
 const mesh=mode=>HabitatCAD.geometry('MC',{mode:'orbit',catalog:catalog(mode)});
 function plan(x,y,yaw,walk){
    return `<svg viewBox="-.13 -.18 8.26 8.63" role="img" aria-label="Control building floor plan. Entrance at bottom. North up."><rect x="0" y="0" width="8" height="6" fill="#eaf2f5"/><rect x="0" y="6" width="8" height="2.4" fill="#e2e6df"/>
    ${blocks.map(([name,c,i,j,z,w,d,h])=>`<rect x="${i}" y="${6-j-d}" width="${w}" height="${d}" fill="${envelope.includes(name)||offices.includes(name)?'#18394e':'#'+GROUND23.colors[c]}" stroke="#34546a" stroke-width=".025"/>`).join('')}
    <g text-anchor="middle" font-size=".33" font-weight="600" fill="#1c4257"><text x="2.64" y="3.97">Operations</text><text x="6.3" y="1.11">Break</text><text x="6.31" y="4.49">WC</text><text x="3.7" y="6.82">Entry ↑</text><text x="5.2" y="7.84">8 × 6 m  ·  N ↑</text></g>
    ${walk?`<g transform="translate(${x},${6-y}) rotate(${-yaw*180/Math.PI})"><path d="M0 0L-.52 -1.1L.52 -1.1Z" fill="#099f86" opacity=".38"/><circle r=".19" fill="#08776b" stroke="#fff" stroke-width=".07"/></g>`:''}</svg>`
 }
 function page({frame,a},initial){
    const base='primary-habitat/materials/',points=MATERIAL23.mc;
    const firstPoint=points.find(v=>v[0]===initial);
    let selected=firstPoint||null;
    frame('Mission Control building','building',`<section class="mcGrid">
    <div class="mcView">
    <div class="mcTools">${[['cut','Cutaway'],['outside','Exterior'],['plan','Plan'],['walk','Walk inside']].map(([k,t])=>`<button data-mcmode="${k}">${t}</button>`).join('')}<button id="mcReset">Reset</button></div>
    <div id="mcStage"><canvas tabindex="0" id="mcModel" aria-label="Explorable Mission Control. Drag to look. Use WASD to walk. Arrow keys turn and move."></canvas>
    <div id="mcPin" hidden></div><div id="mcMode"></div><div id="mcName" hidden></div><div class="mcZoom"><button id="mcIn" aria-label="Zoom in">+</button><button id="mcOut" aria-label="Zoom out">−</button></div></div>
    <div id="mcHint"></div>
    <div id="mcPad">${[['arrowleft','Turn left'],['a','Left'],['w','Forward'],['s','Back'],['d','Right'],['arrowright','Turn right']].map(([key,t])=>`<button data-mcstep="${key}">${t}</button>`).join('')}</div></div>
    <aside class="paper"><div class="zey">M23 · Detached building</div><h2 id="mcPlace">Operations floor</h2>
    <p id="mcDetails"></p>
    <div id="mcMap"></div><div class="mcStops">${Object.entries(stops).map(([key,r])=>`<button data-mcgo="${key}">${r[4]}</button>`).join('')}</div>
    <p id="mcPosition"></p>
    <label class="mcFind">Monitoring points<select id="mcTag"><option value="">Locate a device on the plan</option>${points.map(([id,n])=>`<option value="${id}">${id} · ${n}</option>`).join('')}</select></label>
    <div id="mcPoint"></div><div class="zlinks">${a('#control/ground','Ground console') }${a('#control/ground/cameras','View cameras') }${a('#control/ground/sensors/station/MC','20 building tags')}</div></aside>
    </section>
    <section class="paper zafter"><h2>Mission Control and the yard</h2><p>The two stations share a four-view wall. Separate doors lead to a restroom and a break area on the east side. The south entrance faces the apron beside the yard. The 13 × 7 m apron meets the entrance slab. Final grading is open. The two desks, wall, cabinet, amenities and doorways use the STEP coordinates. The wall graphics are illustrative. Select a monitoring point to see its proposed location. The only building camera looks outside toward the apron. Use the camera desk for the selectable CAD views.</p><p>The full site game will use the same entrance, room boundaries and furniture. Walk mode opens all three doors for the tour. Its 0.23 m player radius tests navigation only. Verify clearances, access, egress, utilities, ventilation and foundation design before construction. The 48 m² footprint includes walls.</p><div class="zlinks">${a('#site/zucrow','Site plan') }${a('#habitat/assembly/zucrow','Whole site in 3D') }${a('#habitat/materials/MC','Material list') }${a('#control/walk/HUB','Habitat walkthrough') }${download(base+'A-2302.dxf','Building plan DXF')}${download(base+'Control-points.csv','Monitor locations')}${download(base+'Control-building.csv','Component coordinates') }${download(base+'ASTRO-USA_ZC01_M23.zip','Entire site STEP')}</div></section>`,download(base+'Mission-Control-M23.zip','Mission Control STEP')+a('#control/ground','Ground desk','outline'));
    const canvas=el('mcModel'),draw=HabitatCAD.renderer(),s=el('mcStage'),clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
    let mode,scene,position,tilt,zoom,x,y,yaw,drag=null,frameId=0,last=0,pic,hot='',keySet=new Set();
    const stop=()=>{keySet.clear();last=0};
    function choose(m,k='entry'){
       if(m!=='plan')selected=null;
       el('mcTag').value=selected?.[0]||'';
       if(selected){
          const [id,label,px,py,pz,note]=selected;
          el('mcPoint').innerHTML=`<p><b>${id} · ${label}</b><br>${note} · Z ${pz.toFixed(2)} m</p><div class="zlinks">${a(Watch22.link('Ground',id),id==='CAM-105'?'Open camera':'Open reading')}</div>`;
       }else el('mcPoint').textContent='';
       stop();mode=m;scene=mesh(mode);position=k;hot='';zoom=1;
       if(mode==='walk')[x,y,yaw,tilt]=stops[k];else {yaw=m==='plan'?0:-.29;tilt=m==='plan'?Math.PI/2:m==='outside'?.46:.87}
       for(const b of main.querySelectorAll('[data-mcmode]'))b.setAttribute('aria-pressed',String(b.dataset.mcmode===m));
       el('mcPad').hidden=m!=='walk';el('mcHint').textContent=m==='walk'?'WASD to move · Drag to look · Arrows turn and move · Doors open for the tour':mode==='plan'?'North up · Choose a monitoring point or select a component':'Drag to rotate · Scroll to zoom · Select a component to identify it';
       s.classList.toggle('isWalk',m==='walk');queue();
       if(mode==='walk')canvas.focus({preventScroll:true});
       if(mode==='walk'||selected)canvas.parentElement.scrollIntoView({block:'center'})
    }
    el('mcTag').onchange=()=>{selected=points.find(v=>v[0]===el('mcTag').value);choose('plan')};
    function queue(){if(!frameId)frameId=requestAnimationFrame(render)}
    function move(key,delta){
       hot='';
       if(key.startsWith('arrow')&&['arrowright','arrowleft'].includes(key)){yaw+=(key==='arrowleft'?1:-1)*delta*1.55;return}
       let f=['arrowup','w'].includes(key)?1:['arrowdown','s'].includes(key)?-1:0,u=key==='d'?1:key==='a'?-1:0;
       const dx=delta*(u*Math.cos(yaw)-f*Math.sin(yaw)),dy=delta*(u*Math.sin(yaw)+f*Math.cos(yaw));
       if(allowed(x+dx,y))x+=dx;
       if(allowed(x,y+dy))y+=dy;
    }
    function render(time){
       frameId=0;
       const walk=mode==='walk',active=!!drag||keySet.size>0;
       if(walk&&keySet.size){
          let dist=last?Math.min(.08,(time-last)/1000)*1.8:.076;last=time;
          for(const k of keySet)move(k,dist);
          queue()
       }
       const scale=active?Math.min(1,700/canvas.clientWidth):Math.min(1.65,window.devicePixelRatio||1),w=Math.max(8,Math.round(canvas.clientWidth*scale)),h=Math.max(8,Math.round(canvas.clientHeight*scale));
       if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
       const first=mode==='walk',cs=Math.abs(Math.cos(yaw)),sn=Math.abs(Math.sin(yaw));
       const span=mode==='outside'?[9,7,3.8]:mode==='plan'?[8.7,7.6,3.4]:[8.35,6.38,2.8];
       const factor=first?w*.67:Math.min(w/(span[0]*cs+span[1]*sn),h/((span[0]*sn+span[1]*cs)*Math.sin(tilt)+span[2]*Math.cos(tilt)))*.92;
       pic=draw(scene,{target:walk?[x,y,1.65]:[4,3,mode==='outside'?1.6:1.13],yaw,pitch:tilt,walk,scale:factor*zoom,fast:active},w,h);
       canvas.getContext('2d').putImageData(new ImageData(pic.image,w,h),0,0);
       const pin=el('mcPin');pin.hidden=!selected;
       if(selected){
          const [tx,ty]=pic.xy(...selected.slice(2,5));pin.style.left=100*tx/w+'%';pin.style.top=100*ty/h+'%';pin.textContent=selected[0];
       }
       const place=selected?selected[1]:walk?(x>5.3&&x<8&&y>0&&y<6?y>3?'Break area':'Restroom':x<0||y<0||x>8||y>6?'Entry apron':y>3.89?'Video wall':'Operations floor'):hot||'Operations floor';
       const desc={'Restroom':'Private room with a basin and WC. No camera view.','Break area':'Counter, chiller, sink and seating on the east side.','Entry apron':'Enter through the south doorway or choose a viewpoint.','Video wall':'The shared wall faces both operator desks. Open the camera desk for operational coverage.'};
       el('mcPlace').textContent=place;el('mcDetails').textContent=selected?'Proposed monitoring location. Readings and camera views are simulated.':desc[place]||'Two ground operators share four desk screens, a video wall and radio consoles.';
       el('mcMode').textContent=walk?place.toUpperCase():(mode==='cut'?'Cutaway':mode==='outside'?'Exterior':mode).toUpperCase()+'   /   130 SOLIDS';
       el('mcName').hidden=!hot;
       el('mcName').textContent=hot;
       el('mcMap').innerHTML=plan(x,y,yaw,walk);
       el('mcPosition').textContent=walk?'Hub X '+world(x,y)[0].toFixed(2)+' m   ·   Y '+world(x,y)[1].toFixed(2)+' m':'48 m² gross   ·   8 × 6 m';
    }
    const controls=main.querySelectorAll('[data-mcgo],[data-mcmode]');
    for(const b of controls)b.onclick=()=>choose(b.dataset.mcmode||'walk',b.dataset.mcgo||'entry');
    el('mcReset').onclick=()=>{selected=null;choose(mode,mode==='walk'?'entry':position)};
    const zoomBy=n=>{zoom=clamp(zoom*n,mode==='walk'?.78:.65,mode==='walk'?1.55:3.5);queue()};
    el('mcIn').onclick=()=>zoomBy(1.16);el('mcOut').onclick=()=>zoomBy(1/1.16);
    canvas.onwheel=e=>{e.preventDefault();zoomBy(e.deltaY<0?1.13:1/1.13)};
    canvas.onpointerdown=e=>{canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,tilt]};
    canvas.onpointermove=e=>{if(!drag||mode==='plan')return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];hot='';yaw=drag[2]+dx*.006;tilt=clamp(drag[3]-dy*.006,mode==='walk'?-1.15:.15,1.54);queue()};
    canvas.onpointerup=e=>{if(!drag)return;const r=canvas.getBoundingClientRect();if(pic&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5)hot=pic.hit((e.clientX-r.left)*canvas.width/r.width,(e.clientY-r.top)*canvas.height/r.height)||'';drag=null;queue()};
    canvas.onpointercancel=()=>{drag=null;queue()};
    const down=k=>{if(!keySet.size)last=0;keySet.add(k);queue()},up=k=>{keySet.delete(k);queue()};
    canvas.onkeydown=e=>{const k=e.key.toLowerCase();if(mode==='walk'&&['w','a','s','d','arrowup','arrowdown','arrowright','arrowleft'].includes(k)){e.preventDefault();if(!e.repeat)down(k)}};
    canvas.onkeyup=e=>up(e.key.toLowerCase());canvas.onblur=stop;
    for(const b of main.querySelectorAll('[data-mcstep]')){
       b.onpointerdown=e=>{e.preventDefault();b.setPointerCapture(e.pointerId);down(b.dataset.mcstep)};
       b.onpointerup=b.onpointercancel=e=>{if(!last)move(b.dataset.mcstep,.11);up(b.dataset.mcstep)};
       b.onclick=e=>{if(!e.detail){move(b.dataset.mcstep,.13);queue()}}
    }
    const ro=new ResizeObserver(queue);ro.observe(canvas);window.addEventListener('blur',stop);
    clean=()=>{stop();cancelAnimationFrame(frameId);ro.disconnect();window.removeEventListener('blur',stop)};
    choose(firstPoint||initial==='plan'?'plan':initial==='outside'?'outside':Object.hasOwn(stops,initial)?'walk':'cut',Object.hasOwn(stops,initial)?initial:'entry');
 }
 return {page,entries,blocks,clear,allowed,origin,local,world,radius,stops,catalog,mesh};
})();
