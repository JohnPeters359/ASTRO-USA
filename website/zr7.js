'use strict';
// Stage 23. All views read the M23 assembly placements and share the hub datum.
const ZR7=(()=>{
 const R={...RADIAL12,bays:RADIAL12.bays.map(b=>({...b,name:MATERIAL23.names[b.tag]||b.name}))},H=HARVEST12,
 L={...LAND12,parts:{...LAND12.parts,'Z-MC':GROUND23.parts},colors:{...LAND12.colors,...GROUND23.colors}},
 S={scene:FIT23.scene,parts:{...SOLIDS12.parts,...FIT23.parts},colors:{...SOLIDS12.colors,...FIT23.colors}},W=WATER12,D='primary-habitat/water/';
 const base='#habitat',standard=base+'/assembly',details=standard+'/bay/',walk=standard+'/walk',pad='#site/zucrow';
 const names={C:'Central habitat',W:'West farm',E:'East farm',S:'South farm',N:'Rover & EVA'};
 const colors={W:'#62c8ac',E:'#72b7e8',S:'#f2c367',C:'#e4edf6',N:'#ee966f'};
 const center={all:[0,-6,148,135],N:[10,42,52,34],C:[0,0,45,70],W:[-50.5,0,37,78],E:[50.5,0,37,78],S:[0,-52.5,78,39],land:[77,24,353,535]};
 const by=Object.fromEntries(R.bays.map(b=>[b.tag,b]));
 const fmt=(n,d=1)=>Number(n).toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:d});
 const A17='primary-habitat/solar/',P='primary-habitat/power/';
 const file=(f,n)=>download(f.includes('P11')?'primary-habitat/reinforce/'+f:(/P09|ZC01[_-]P05/.test(f)?A17:D)+f,n);
 const a=(url,txt,cl='')=>`<a class="${cl}" href="${url}">${txt}</a>`;
 const metrics=rows=>`<dl class="zread">${rows.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>`;
 const bar=current=>`<nav class="ztabs" aria-label="Habitat views">${[
   ['model',base,'3D model'],['building','#control/building','Mission Control CAD'],['materials','#habitat/materials','Materials'],['sim','#habitat/sim','Mission simulator'],['operations','#habitat/operations','Crew safety'],['plan','#mission/layout','Floor plan'],['site',pad,'Zucrow site'],['handover','#site/handover','Builder handover'],['walk',walk,'Walkthrough'],['game','#game','Drive the rover'],['food','#habitat/food','Food & oxygen'],['water','#habitat/water','Water'],['waste','#habitat/waste','Waste'],['pressure','#habitat/pressure','Pressure'],['whole','#habitat/whole','Whole assembly'],['structure','#habitat/structure','Shell FEA'],['flow','#habitat/flow','Room CFD'],['air','#habitat/air','Air'],['thermal','#habitat/thermal','Thermal'],['electrical','#habitat/electrical','Power'],['solar','#habitat/solar','Solar'],['brush','#habitat/brush','Brush'],['battery','#habitat/battery','Batteries'],['cookbook','#habitat/cookbook','Cookbook'],['map','#control/instruments','Instruments'],['files','#habitat/files','Drawings']
 ].map(([key,path,title])=>`<a href="${path}" ${current===key?'aria-current="page"':''}>${title}</a>`).join('')}</nav>`;
 const frame=(title,tab,body,actions='')=>{main.innerHTML=`<div class="sheet z12">${toolbar(title,'',actions||outside(A17+'ASTRO-USA_Solar17.pdf','Layout review','outline')+download('primary-habitat/materials/ASTRO-USA_ZR7_M23.zip','Habitat STEP'),'Zucrow    /    ZR7 M23     ·     Stage 23')}${bar(tab)}${['model','plan','site','walk','solar','brush','battery','whole','structure','flow','sim','operations','files','map','building','materials'].includes(tab)?Walk17.notice:''}${['solar','battery','electrical','sim'].includes(tab)?`<p class="owarn">These earlier cases use the original 15-camera allowance. See the <a class="textlink" href="#habitat/operations/power">Stage 22 update for 112 cameras and a 24-hour ground watch ↗</a></p>`:''}${body}</div>`};
 const stats=()=>`<div class="zkpis">${[['Crew','6','Three shared cabins'],['Core','16','Crew and service bays'],['Farms','3 × 22','66 food bays'],['Tunnels','4','Three farms + rover'],['Site pad','148 × 132 m','Zucrow P05']].map(([k,v,n])=>`<div><small>${k}</small><strong>${v}</strong><span>${n}</span></div>`).join('')}</div>`;
 const buttons=()=>`<div class="zbuttons"><button data-zone="all">All</button>${Object.entries(names).map(([id,name])=>`<button data-zone="${id}"><i style="--col:${colors[id]}"></i>${name}</button>`).join('')}</div>`;
 const picker=(current='')=>`<label class="zselect">Inspect a room or farm bay<select id="zroom"><option value="">Select a location</option>${Object.entries(names).filter(([k])=>k!=='N').map(([k,title])=>`<optgroup label="${title}">${R.bays.filter(b=>b.z===k).map(b=>`<option value="${b.tag}" ${b.tag===current?'selected':''}>${b.tag} · ${b.name}</option>`).join('')}</optgroup>`).join('')}</select></label>`;
 const tagsFor=k=>Watch22.tags.filter(t=>t[2]===k);
 const tagList=k=>`<div class="ztags">${tagsFor(k).map(t=>`<div><a href="${Watch22.link('Ground',t[0])}"><b>${t[0]} ↗</b></a> · ${Watch22.label(t)}</div>`).join('')}</div>`;
 function info(z,id='',ins=false){
   const b=by[id],g=H.groups.find(v=>v[0]===z),r=b?.routes;
   if(b)return `<div class="zey">${names[z]}   /   ${id}</div><h2>${b.name}</h2><p>M23 · 26.11 m² nominal deck before edge clipping and equipment. Hub coordinates X ${b.mid[0]} m, Y ${b.mid[1]} m. Both doors open onto galleries.</p>
   ${metrics([...(b.n?[['Active trays',b.n+' / '+10*b.tiers],['Rack levels',b.tiers],['Canopy',fmt(.792*b.n,2)+' m²']]:[]),['Door A → '+r.pair[0].to,fmt(r.pair[0].m,2)+' m'],['Door B → '+r.pair[1].to,fmt(r.pair[1].m,2)+' m'],['One segment blocked',fmt(r.worst.m,2)+' m']])}
   <div class="zlinks">${a(details+id,'3D detail')}${a(walk+'/'+id,'Visit room')}${a('#habitat/materials/'+id,'Room schedule')}${ins?'':a('#control/instruments/map/'+id,'Instruments')}</div>${ins?tagList(id):''}`;
   if(z==='all')return `<div class="zey">Zucrow   /   single deck</div><h2>Three farms, one core</h2><p>Each farm has two banks of eleven bays and its own tunnel to the central habitat. The north tunnel leads to the airlock with separate rover and EVA doors.</p>${metrics([['Overall width','130 m'],['North to south','121.24 m'],['Active growing area','1,077.12 m²']])}<div class="zlinks">${a('#mission/layout','Explore the plan →')}${a('#site/zucrow','See site')}</div>`;
   if(z==='N')return `<h2>Rover dock and EVA ramp</h2><p>The north hatch opens to the rover sleeve. A separate east EVA door leads outside to a protected deck and three ramp runs to grade. Both doors use the same outer chamber. Only one route can operate at a time. The 14 perimeter landings have no EVA locks. Keep the rover stationary during EVA access. Only 50 mm separates the deck from the nominal lane edge. Vehicle clearance and barrier design remain open.</p>${metrics([['TN-N','7.50 m'],['Airlock','5.49 m'],['Rover sleeve','3.60 m'],['EVA door','1.20 × 2.10 m'],['Ramp','3 × 7.20 m'],['Deck to grade','1.531 m · 7.09%']])}<div class="zlinks">${a(walk+'/AL','Visit the airlock')}${a(walk+'/PORT','Face the EVA door')}${a(walk+'/EVA','Walk the ramp')}${a('#habitat/areas/N','Port plan')}${download(A17+'EVA-profile.csv','Ramp elevations')}${a(pad,'Rover course')}</div>`;
   if(g)return `<div class="zey">Farm   /   ${z}</div><h2>${names[z]} · 22 bays</h2><p>Each wing grows all seven ingredients. Individual bays can be isolated. A full wing outage requires stored meals and independent air support.</p>${metrics([['TN-'+z+' span',fmt(R.tunnels.find(t=>t.z===z).length,2)+' m'],['Active trays',g[3]+' of '+g[2]],['Canopy',fmt(g[4])+' m²'],['Modeled energy in food',fmt(g[5],0)+' kcal/day']])}<div class="zlinks">${a('#habitat/food','Test a wing outage')}</div>`;
   return `<h2>Central habitat</h2><p>Three two-person cabins and thirteen service rooms share a central hub and galleries. The galley, food inspection, labs, hygiene, medical, water, waste, air and power systems stay in the core.</p><div class="zlinks">${a(details+'CQ-03','Crew cabin')}${a(base+'/water','Water systems')}</div>`;
 }
 function multi(land=false,zone='all',focus='',eye=false,detail=false,cut=false,cover=0,world=Terrain13.world,onTop=false){
   let scene=land?L.scene.concat(S.scene):S.scene;
   if(zone==='N'&&!land)scene=scene.filter(([k,g,x,y])=>k==="EVA"||k==="RAMP"||y>=26&&Math.abs(x)<16);
   const parts={...S.parts,...(land?L.parts:{})},pal={...S.colors,...(land?L.colors:{})};
   if(!eye&&!detail&&!cut)for(const k of ['T11','T11x3','PAIR','SERVICE','ROOM','PACK11','MY11','LAB11','ECLSS','WET12','CLEAN12',...Object.keys(FIT23.parts)])parts[k]=[];
   if(land){
     Object.assign(pal,Walk17.outer(world));parts.PERIMETER=Walk17.perimeter;
     scene=scene.concat([['FENCE','PERIMETER',0,0,0,0,1,0]]);
   }
   if(onTop){
     scene=scene.filter(([id,g])=>g.startsWith('Z-')||['FENCE','EVA','RAMP','APRON','DOCK'].includes(id));
     const texture=Walk17.detail(Terrain13.skin(cover),world,Terrain13.solar);
     parts.TEXTURE=texture.items;Object.assign(pal,texture.colors);
     scene=scene.concat([['SURFACE','TEXTURE',0,0,0,0,1,0]]);
   }
   if(eye){
     // Show a local grade reference outside the lock. Keep the physical sleeve and apron
     // in this walkthrough, where the older interior renderer normally hides them.
     const floor=[];
     pal.ground17=Terrain13.palettes[world].sand;
     for(let i=-18;i<74;i+=4)for(let j=34;j<58;j+=4)floor.push(['ground17',i+2,j+2,-.055,4,4,.10]);
     parts.NORTH17=floor;
     parts.DOCK17=parts.TUNNEL;parts.APRON17=parts.APRON;
     scene=scene.map(([k,g,...v])=>[k,k==='DOCK'?'DOCK17':k==='APRON'?'APRON17':g,...v]);
     if(!land)scene=scene.concat([['GRADE','NORTH17',0,0,0,0,1,0]]);
   }
   if(land||cover)Object.assign(pal,Terrain13.palettes[world]);
   if(cover&&!detail&&!cut){
      parts.COVER=Terrain13.skin(cover).parts;
      if(Terrain13.solar){
        Object.assign(parts,ROOF17.parts);
        for(const k of ['pv','metal'])pal[k]=ROOF17.colors[k];
        scene=scene.concat(ROOF17.scene.map(([id,g])=>['ROOF-'+id,g,0,0,Terrain13.skin(cover).z,0,1,0]));
      }
      scene=scene.concat([['MOUND','COVER',0,0,0,0,1,0]]);
   }
   if(world==='Earth'&&(!eye||cover)&&!detail&&!cut&&(land||zone==='all'||zone==='C')){
      Object.assign(pal,{supply14:'086f87',discharge14:'b24730',soil14:'664e89',collar14:'e5eef1'});
      for(const [id,x,y,h] of AIR14.stacks){
        const mat=id.startsWith('I')?'supply14':id==='SG'?'soil14':'discharge14',z=id==='SG'?0:4.5;
        const g='RISER-'+id;
        parts[g]=[[mat,0,0,(h+z)/2,.55,.55,h-z],['collar14',0,0,h-.26,.63,.63,.09],[mat,0,0,h+.16,.94,.94,.18]];
        scene=scene.concat([[g,g,x,y,0,0,1,0]]);
      }
   }
   if(!detail&&!cut&&(land||(cover&&Terrain13.solar))){
     scene=scene.slice();
     Brush11.overlay(parts,pal,scene,land,cover&&Terrain13.solar?Terrain13.skin(cover).z:0);
   }
   return HabitatCAD.geometry('ZR7',{mode:eye?'walk':detail?'detail':'orbit',catalog:{scene,parts,colors:pal},cut,focus});
 }
 function preview(canvas,id,kind){
   const roof=id.startsWith('RF-'),eye=MATERIAL23.eyes[id],p=Watch22.centers[id]||[0,0],inside=!!eye&&id!=='MC';
   const target=eye?eye.slice(0,3):[...p,1.1],yaw=(eye?.[3]||0)*Math.PI/180;
   // Limit a header view to its own room and keep the doors closed.
   const mesh=inside&&by[id]?multi(false,'all',id,false,true):multi(!inside,'all',id,inside,false,false,roof?.3048:0);
   const w=680,h=360;canvas.width=w;canvas.height=h;
   const pic=HabitatCAD.renderer()(mesh,{walk:!!eye,target,yaw,pitch:id==='MC'?.58:eye?.26:1.14,scale:eye?w*.62:h/(['PV1','PV2','RV'].includes(id)?155:id==='Y'?77:roof?48:30)},w,h);
   canvas.getContext('2d').putImageData(new ImageData(pic.image,w,h),0,0);
 }
 const coverPanel=()=>`<section class="paper zafter zcoverrow"><div id="zcsection"></div><div id="airLegend"></div><div class="zlinks">
   ${a(standard+'/zucrow','3D site') }${a(pad,'Whole site map') }${a(standard,'Habitat only') }${a('#habitat/pressure','Structural load cases') }${a('#habitat/air/routes','Air routes and Earth risers')}${a('#habitat/thermal','Heating and cooling')}
   ${a(walk+'/ROOF12','Walk on the cover')}${a('#habitat/solar','Check December power')}${download(A17+'ZR7-Solar-Overlays.zip','Panel overlays · STEP')}
   ${download('primary-habitat/power/ZR7-P08-Level-Cover.zip','Level cover · STEP')}
   ${download('primary-habitat/power/P08-openings.csv','Access openings')}</div></section>`;
 function showSurface(hidden=false){
   Terrain13.note(hidden);el('zcsection').innerHTML=Terrain13.section();
   el('airLegend').innerHTML=Terrain13.world==='Earth'&&!hidden?'<p><b>Earth air services</b> · Blue intakes, red discharges and a violet soil-gas vent mark proposed positions on exterior models and the site plan.</p>':'';
 }
 function model(mode,station='',z='all',covered=false){
    const land=mode==='site';let id=by[station]?station:'',detail=!!id,zone=land?'land':id?by[id].z:z;
    frame(land?'Zucrow in 3D':mode==='farm'?'Farm assembly':'Connected habitat',land?'site':'model',`<div class="zgrid">
     <section class="zstage"><div class="zcaption"><span id="zviewname"></span><span>+Y &nbsp; / &nbsp; N</span></div>
      <div class="zviewport"><canvas tabindex="0" id="zorbit" aria-label="Rotate CAD with arrow keys or drag. Plus and minus zoom. Home restores the view."></canvas><div id="zlabels"></div></div>
      <div class="ztools">${[['left','↶','Rotate left'],['right','↷','Rotate right'],['out','−','Zoom out'],['in','+','Zoom in'],['top','Top'],['profile','Profile'],['reset','Reset'],['labels','Labels']].map(([id,n,l])=>`<button data-work="${id}" aria-label="${l||n}">${n}</button>`).join('')}</div>
      <div class="zfoot">Drag to rotate · scroll to zoom · select a location</div>
     </section>
     <aside class="zpanel">${land?`<div class="zey">ZC01 / M23</div><h2>Site context</h2><p>The north apron lines up with the rover course. Crew leave through an east EVA door and take the ramp beside the apron. Mission Control stays outside the habitat, next to the crew yard.</p><div class="zlinks">${a('#control/building','Enter Mission Control')}</div><div class="zbuttons">${[['land','Entire plot'],['H','Habitat'],['RV','Rover course'],['Y','Crew yard'],['MC','Control'],['PV1','PV1 · West'],['PV2','PV2 · East']].map(([k,v])=>`<button data-site="${k}">${v}</button>`).join('')}</div><p id="zarea"></p>${Terrain13.controls(covered)}<div class="zlinks">${a(pad,'Site plan') }${a(standard,'Habitat only')}</div>`:
       `${buttons()}${picker(id)}
        <div class="zswitch"><label><input type="checkbox" id="zcut" ${detail?'checked':''}> Cutaway</label></div>
        ${Terrain13.controls(covered)}<div id="zinfo"></div>`}</aside></div>
      ${coverPanel()}${stats()}<div class="zbottom"><p>M23 fit-out on P11 · 80 mm skin and 40 mm rings on the room, hub and lock barrels. ${a('#habitat/sim','Simulate a mission')} · ${a('#habitat/whole','Check the whole assembly')} · ${a('#habitat/structure','Check soil and solar loads')} This concept has no pressure or occupancy approval.</p>${land?download('primary-habitat/materials/ASTRO-USA_ZC01_M23.zip','Site STEP'):a('#habitat/areas','Open deck plan →','textlink')}</div>`,land?download('primary-habitat/materials/ASTRO-USA_ZC01_M23.zip','Site STEP')+download('primary-habitat/materials/ASTRO-USA_ZR7_M23.zip','Habitat STEP'):'');
    const can=el('zorbit'),draw=HabitatCAD.renderer(),box=el('zlabels');
    let scene,pic,drag,queued=0,yaw=land?.2:-.17,pitch=land?1.04:.96,zoom=1,show=true,rect;
    const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
    function redraw(){
      const fast=!!drag,mul=fast?.86:Math.min(1.75,window.devicePixelRatio||1.4),w=Math.max(10,Math.round(can.clientWidth*mul)),h=Math.max(10,Math.round(can.clientHeight*mul));
      can.width=w;can.height=h;
      const [x,y,width,height]=rect,co=Math.abs(Math.cos(yaw)),si=Math.abs(Math.sin(yaw));
      const scale=zoom*.96*Math.min(w/(width*co+height*si),h/((width*si+height*co)*Math.sin(pitch)+(detail?5:8)*Math.cos(pitch)));
      pic=draw(scene,{target:[x,y,detail?2.6:2],yaw,pitch,scale,fast},w,h);
      // Subtle surface grain on the projected mound, course and yard. No height displacement.
      if(!fast&&(Terrain13.depth||land)){
        const targets=new Set(['MOUND','RV','Y']),px=pic.image;
        for(let y=0,i=0;y<h;y++)for(let x=0;x<w;x++,i+=4){
           if(!px[i+3]||!targets.has(pic.hit(x,y)))continue;
           const q=Math.imul((x+Math.imul(y,2719))^123451,0x45d9f3b);
           const shade=(((q^(q>>>16))&255)-128)*.061;
           px[i]+=shade;px[i+1]+=shade;px[i+2]+=shade;
        }
      }
      can.getContext('2d').putImageData(new ImageData(pic.image,w,h),0,0);
      box.innerHTML='';
      if(!show||detail||fast||!['all','land'].includes(zone))return;
      const marks=land?[['H',Terrain13.depth?'Covered habitat':'Habitat',0,-3],['RV','Rover course',-29,122],['Y','Crew yard',107,-37],['PV1','PV1 · 4,256',0,-148],['PV2','PV2 · 4,256',149,-145],['MC','Mission Control',151,-43]]:
        [['C','Habitat',0,0],['W','West · 22',-51,0],['E','East · 22',51,0],['S','South · 22',0,-52],['N','Rover',0,59]];
      for(const [k,title,u,v]of marks){
        const [x,y]=pic.xy(u,v,5.1);
        if(x<0||x>w||y<0||y>h)continue;
        let btn=document.createElement('button');btn.textContent=title;
        btn.style.cssText=`left:${clamp(x/w*100,12,88)}%;top:${clamp(y/h*100,6,94)}%;--col:${colors[k]||'#bdd2e1'}`;
        btn.onclick=()=>k==='MC'?location.hash='#control/building':choose(k);box.append(btn);
      }
    }
    function queue(){if(!queued)queued=requestAnimationFrame(()=>{queued=0;redraw()})}
    function choose(k,mark=''){
      zone=k;id=mark;detail=!!mark;zoom=1;yaw=land?.2:-.17;pitch=land?1.04:.96;
      if(!land){el('zroom').value=id;el('zcut').checked=detail}
      refresh();
    }
    function refresh(){
      rect=center[zone];let cut=false,coat=Terrain13.depth;
      if(land){
        const r=L.records.find(v=>v[0]===zone);
        if(r)rect=[r[8]+r[4]/2,r[9]+r[5]/2,r[4]+15,r[5]+15];
        el('zarea').textContent=r?r[1]+' · '+r[4]+' × '+r[5]+' m':'28.27 acres · digitized study outline';
      }else{
        if(detail)rect=[...by[id].mid,11,11];
        cut=el('zcut').checked;
        el('zinfo').innerHTML=info(zone,id);

      }
      showSurface(detail||cut);
      if(coat&&!land&&!cut&&!detail)rect=zone==='all'?[0,-8,159,142]:[rect[0],rect[1],rect[2]+21,rect[3]+18];
      el('zviewname').textContent=id||(land?'ZC01 M23  /  '+zone:names[zone]||'ZR7 M23  /  full deck');
      for(const b of $$('[data-zone],[data-site]',main))b.setAttribute('aria-pressed',String((b.dataset.zone||b.dataset.site)===zone));
      scene=multi(land,zone,id,false,detail,cut,coat);queue();
    }
    for(const b of $$('[data-zone],[data-site]',main))b.onclick=()=>choose(b.dataset.zone||b.dataset.site);
    if(!land){
      el('zroom').onchange=e=>choose(by[e.target.value]?.z||'all',e.target.value);
      el('zcut').onchange=refresh;
    }
    Terrain13.bind(changed=>{
      if(!land&&changed&&Terrain13.depth&&(detail||el('zcut').checked))return choose('all');
      refresh();
    });
    function act(n){
      if(n==='reset')return choose(land?'land':'all');
      if(n==='labels')show=!show;
      if(n==='profile'){pitch=.155;yaw=0;if(land&&zone==='land'){choose('H');pitch=.155;yaw=0}}
      if(n==='top'){pitch=Math.PI/2;yaw=0}
      if(['left','right'].includes(n))yaw+=n==='left'?-.22:.22;
      if(['in','out'].includes(n))zoom=clamp(zoom*(n==='in'?1.2:1/1.2),.55,5);
      queue();
    }
    for(const b of $$('[data-work]',main))b.onclick=()=>act(b.dataset.work);
    can.onpointerdown=e=>{can.setPointerCapture(e.pointerId);drag=[e.clientX,e.clientY,yaw,pitch]};
    can.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.009;pitch=clamp(drag[3]+(e.clientY-drag[1])*.008,.08,Math.PI/2);queue()};
    can.onpointerup=e=>{
      const click=drag&&Math.hypot(e.clientX-drag[0],e.clientY-drag[1])<5;drag=null;
      if(click&&pic&&land&&pic.hit(e.offsetX*can.width/can.clientWidth,e.offsetY*can.height/can.clientHeight)==='MC'){location.hash='#control/building';return}
      if(click&&pic&&!land&&!detail){
        const k=pic.hit(e.offsetX*can.width/can.clientWidth,e.offsetY*can.height/can.clientHeight);
        if(by[k])return choose(by[k].z,k);
        if(['AL','DOCK','APRON'].includes(k))return choose('N');
      }
      queue();
    };
    can.onpointercancel=()=>{drag=null;queue()};
    can.onwheel=e=>{e.preventDefault();act(e.deltaY<0?'in':'out')};
    can.onkeydown=e=>{const k={ArrowLeft:'left',ArrowRight:'right',Home:'reset','+':'in','=':'in','-':'out'}[e.key];if(k){e.preventDefault();act(k)}};
    refresh();
    const ro=new ResizeObserver(queue);ro.observe(can);clean=()=>{ro.disconnect();cancelAnimationFrame(queued)};
 }
 function evaMap(exterior=false){
   return `<g><title>East EVA door and ramp to grade</title>
    ${exterior?'':'<path d="M-2 -41.495H2M-1.3 -44.24H1.3" stroke="#623e28" stroke-width=".29"/><path d="M2.14 -42.86H4.05V-44.24" stroke="#107c79" fill="none" stroke-width="2"/><path d="M2.14 -43.46V-42.26" stroke="#ffdb60" stroke-width=".55"/>'}
    <path d="M4.05 -44.24V-52.5H32.65" fill="none" stroke="#107c79" stroke-width="2"/>
    ${[3.05,12.25,21.45,30.65].map(x=>`<rect x="${x}" y="-53.5" width="2" height="2" fill="#ffdb60" stroke="#17504a" stroke-width=".14"/>`).join('')}</g>`;
 }
 function deckSVG({active='',zone='all',land=false,small=false,route=[],ghost=false}={}){
    const q=zone==='all'?[-72,-62,144,136]:{C:[-25,-36,50,72],N:[-10,-59,47,35],W:[-74,-42,46,84],E:[28,-42,46,84],S:[-44,31,88,42]}[zone];
    let result='';
    for(const [co,w]of [['#728ca1',3.8],['#c7d8e3',2.8]])for(const [x,y,X,Y]of R.links)if(!(y===42.86&&X>0||y===52.5))result+=`<path d="M${x} ${-y}L${X} ${-Y}" stroke="${co}" stroke-width="${w}" stroke-linecap="round"/>`;
    for(const t of R.tunnels)result+=`<path d="M${t.a[0]} ${-t.a[1]}L${t.b[0]} ${-t.b[1]}" stroke="#dc863a" stroke-width="3.2" />`;
    for(const [k,[x,y]]of Object.entries(R.exits))result+=`<rect x="${x-1.1}" y="${-y-1.1}" width="2.2" height="2.2" fill="#4b9883" rx=".3"><title>${k} · exit landing</title></rect>`;
    result+=`<rect x="-5" y="-54.24" width="10" height="10" fill="#d0d9df" stroke="#829ca9" stroke-width=".3"/><path d="M0 -44.24V-47.84" stroke="#b1613c" stroke-width="2.9"/><rect x="-2" y="-44.24" width="4" height="5.49" rx="1" fill="#c96843"/><rect x="-1.55" y="-53" width="3.1" height="4.9" rx=".5" fill="#536a78"/><circle cx="0" cy="0" r="2.15" fill="#fff" stroke="#284861" stroke-width=".45"/>`;
    result+=evaMap();
    if(zone==='N'&&!land)result+='<g fill="#174965" style="font:700 1.02px Inter"><text x="-8" y="-55.5">Rover sleeve</text><text x="6.55" y="-42.53">EVA door</text><text x="9" y="-55.5">Three runs to grade</text><text x="29" y="-49.8">Grade</text></g>';
    for(const b of R.bays){
       const [x,y]=b.mid,selected=active===b.tag;
       const showID=zone!=='all'&&!land;
       result+=`<g transform="translate(${x} ${-y}) rotate(${-b.yaw})" ${land||small||showID&&zone!==b.z?'':`data-bay="${b.tag}" tabindex="0" role="button" aria-label="${b.tag} · ${b.name}"`}><title>${b.tag} · ${b.name}</title>
        <rect x="-2.15" y="-4.25" width="4.3" height="8.5" rx=".68" fill="${selected?'#ffbd31':colors[b.z]}" stroke="${selected?'#7c3e0a':'#253f57'}" stroke-width="${selected?.6:.23}"/>
        <path d="M-1.9 -3.45H1.9M-1.9 3.45H1.9" stroke="#345068" opacity=".7" stroke-width=".22"/>
        ${showID?`<text text-anchor="middle" dominant-baseline="central" fill="#102d42" transform="rotate(${b.yaw===180?-90:(b.yaw||90)})" style="font:700 1.22px Mono">${b.tag.replace('F-','')}</text>`:'<path d="M0 -2.65V2.65" stroke="#ffffff" stroke-width=".58" opacity=".86"/>'}</g>`;
    }
    if(zone==='all'&&!land&&!small)for(const [x,y,t]of [[-51,40,'WEST  /  22'],[51,40,'EAST  /  22'],[0,-72,'SOUTH  /  22'],[0,57,'ROVER  /  N'],[25,56,'EVA RAMP'],[-25,4,'CORE']])result+=`<text fill="#1c4056" x="${x}" y="${-y}" text-anchor="middle" style="font:700 2.45px Mono">${t}</text>`;
    if(active&&!by[active]&&Watch22.centers[active]){
        const [x,y]=Watch22.centers[active];
        result+=`<circle cx="${x}" cy="${-y}" r="2.7" fill="#ffbd31" stroke="#803519" stroke-width=".6"><title>${active}</title></circle>`;
    }
    if(route.length)result+=`<polyline points="${route.map(([x,y])=>x+','+-y).join(' ')}" fill="none" stroke="#9e3131" stroke-width="1" stroke-linejoin="round" stroke-linecap="round" pointer-events="none"/>`;
    return land?result:`<svg class="zdeck" viewBox="${q.join(' ')}" role="group" aria-label="Plan looking down. North points up.">${result}${ghost?'<g id="zghost"><circle r="3.2" fill="white"/><path d="M0 -4 L3 3 L0 2 L-3 3Z" fill="#b12b28"/></g>':''}</svg>`;
 }
 function siteMap(key){
   const p=Terrain13.colors;
   return `<svg class="zdeck" viewBox="-20 -530 385 550" role="img" aria-label="Zucrow concept site plan. North up.">
      <polygon points="${L.trace.map(([x,y])=>x+','+-y).join(' ')}" fill="${Terrain13.world==='Earth'?'#e5efe8':'#'+p.dune}" stroke="#607261" stroke-width="1.9"/>
      <polygon points="${L.trace.map(([x,y])=>x+','+-y).join(' ')}" fill="none" stroke="#213f52" stroke-dasharray="4 2.8" stroke-width="2.5"><title>Concept fence along the approximate plot boundary</title></polygon>
      ${L.records.map(([k,n,x,y,w,d])=>`<rect x="${x}" y="${-y-d}" width="${w}" height="${d}" fill="${k==='H'?'#fff':({Y:'#'+p.sand,RV:'#'+p.dune,PV1:'#b3d3ed',PV2:'#dce9ef'})[k]||'#bbc7d1'}" stroke="${k===key?'#b55916':'#577283'}" stroke-width="${k===key?3:1}"><title>${n}</title></rect>`).join('')}
      <g transform="translate(91 -231)">
        ${deckSVG({land:true})}${Terrain13.bermSVG()}${Terrain13.depth?evaMap(true):''}
        ${Terrain13.world==='Earth'?AIR14.stacks.map(([id,x,y,h,t])=>`<circle cx="${x}" cy="${-y}" r="2.3" fill="${id.startsWith('I')?'#086f87':id==='SG'?'#664e89':'#b24730'}" stroke="white" stroke-width=".7"><title>${id} · ${t} · opening ${h} m</title></circle>`).join(''):''}
      </g>
      <g transform="translate(-9 -29)">
       <rect x="37" y="-370.5" width="68" height="95" rx="34" stroke="#${p.lane}" stroke-width="8" fill="none"/>
       <path d="M24 -338v30" stroke="#5d6774" stroke-width="12"/>
       ${[[61,340,12],[83,330,7],[79,300,8],[27,372,5],[116,276,5]].map(([x,y,r])=>`<circle cx="${x}" cy="${-y}" r="${r}" fill="#${p.rust}" stroke="#${p.clay}" stroke-width="1.1"/>`).join('')}
       ${[[63,305,5],[67,311,4],[60,315,5],[78,351,5],[84,344,3],[117,356,4],[28,279,7],[55,294,4]].map(([x,y,r])=>`<circle cx="${x}" cy="${-y}" r="${r}" fill="#${p.clay}"/>`).join('')}
      </g>
      ${[[183,176,6],[199,187,5],[188,201,8],[212,211,4],[209,173,4],[182,216,3]].map(([x,y,r])=>`<circle cx="${x}" cy="${-y}" r="${r}" fill="#${p.dust}"/>`).join('')}
      <path d="M198 -195H218V-217H198Z" fill="none" stroke="#475867" stroke-width="1.6"/>
      ${PV17.racks.filter(([k])=>k.startsWith("PV")).map(([k,x,y,w,d])=>`<rect data-field="${k}" x="${x+91}" y="${-231-y-d}" width="${w}" height="${d}" fill="#225983"><title>${k} · 28 × 440 W proposed</title></rect><rect data-brush="${k}" x="${x+91-.40}" y="${-231-y-d-.12}" width=".56" height="${d+.30}" fill="#e59729"><title>${k} · parked full-height brush</title></rect>`).join('')}
      <path d="M145 -259L184 -295H240" fill="none" stroke="#243e56" stroke-width="1.5"/>
      <circle cx="145" cy="-259" r="2.4" fill="#243e56"/>
      <path d="M91 -285 V-322" stroke="#af6121" stroke-dasharray="4 2" stroke-width="2.4"/>
      <path d="M243 -189L263 -211H301 M307 -437V-487L295 -462M307 -487L319 -462" fill="none" stroke="#243e56" stroke-width="1.7"/>
      ${[[307,-495,'N'],[62,-418,'Rover course'],[91,-74,'PV1 · 1.87 MWp'],[241,-74,'PV2 · 1.87 MWp'],[199,-192,'Yard'],[291,-218,'Control'],[212,-301,'Habitat']].map(([x,y,v])=>`<text x="${x}" y="${y}" text-anchor="middle" style="font:700 10px Inter;fill:#183750;paint-order:stroke;stroke:white;stroke-width:2.5px">${v}</text>`).join('')}
      <a href="#control/building" aria-label="Open Mission Control CAD"><rect x="235" y="-195" width="15" height="15" fill="#ffffff" fill-opacity=".01"/><rect x="266" y="-232" width="53" height="20" fill="#ffffff" fill-opacity=".01"/></a><path d="M10 11H60M10 7V15M60 7V15" stroke="#30475a" stroke-width="2"/><text x="68" y="14" style="font:10px Mono">50 m</text>
   </svg>`;
 }
 function plan(mode,first='',z='all'){
    const ins=mode==='map';let mark=by[first]?first:'',zone=mark?by[mark].z:z,other=(!mark&&Watch22.centers[first])?first:'';
    frame(ins?'Instrument map':'Habitat floor plan',mode,`<div class="zgrid"><section class="zstage light"><div class="zcaption"><span id="deckname"></span><span>↑ N &nbsp; / &nbsp; Meters</span></div><div class="zflat" id="zflat"></div><div class="zfoot">Select a bay · orange tunnels · green exits · red route from hub</div></section>
    <aside class="zpanel">${buttons()}${picker(mark)}
    ${ins?`<label class="zselect">Other stations and branches<select id="zpoint"><option value="">Other stations</option>${Object.keys(Watch22.centers).filter(k=>!by[k]&&tagsFor(k).length).map(k=>`<option>${k}</option>`).join('')}</select></label>`:''}
    <div id="zinfo"></div></aside></div><section class="paper zafter" id="zbelow"></section>
    <div class="zlinks">${a('#habitat/materials/rooms','All 82 rooms and deck areas')}${a('#control/building','Mission Control floor plan')}${download('primary-habitat/materials/A-2301.dxf','Habitat plan DXF')}</div><div class="zbottom"><p>Fourteen proposed perimeter landings remain. The longest core route to a threshold is 52 m normally and 64.5 m with one segment blocked. Smoke, travel to grade and discharge still need review.</p>${ins?download('primary-habitat/materials/Watch-mounts.csv','Station schedule'):file('P09-routes.csv','Route checks')}</div>`);
    function update(){
       const b=by[mark],k=zone==='all'?'Full plan':names[zone];
       el('deckname').textContent=L.zones[other]?'Zucrow · '+other:k;
       el('zroom').value=mark;
       if(ins)el('zpoint').value=other;
       el('zflat').innerHTML=L.zones[other]?siteMap(other):deckSVG({active:mark||other,zone,route:b?.walk||[]});
       for(const item of $$('[data-bay]',main)){
         item.onclick=()=>{mark=item.dataset.bay;other='';zone=by[mark].z;update()};
         item.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();item.onclick()}};
       }
       for(const bt of $$('[data-zone]',main))bt.setAttribute('aria-pressed',String(bt.dataset.zone===zone));
       el('zinfo').innerHTML=other?`<h2>${other}</h2><p>Station reference · (${Watch22.centers[other].join(', ')}) m</p>${other==='MC'?a('#control/building','Explore Mission Control'):''}${tagList(other)}<div class="zlinks">${a(pad,'Site plan')}</div>`:info(zone,mark,ins);
       const list=R.bays.filter(t=>t.z===zone||zone==='all');
       el('zbelow').innerHTML=ins?`<h2>Mission Control stations</h2><p>Choose a tag to open its Mission Control view. Final sensor mounts, wiring lengths, coverage and costs need a new field survey. The 112 simulated camera views open directly on a working link. Private rooms have no camera assignment.</p><div class="zlinks">${a('#control','Operator console')}${a('#control/ground/sensors','All tags')}${a('#control/ground/cameras','Camera desk')}${download('primary-habitat/operations/Operational-cameras.csv','View schedule')}${file('Water-devices.csv','Water interfaces')}${a('#control/instruments/budget','Pricing archive')}</div>`:
       `<h2>${k} · ${list.length?list.length+' bays':'transfer hardware'}</h2>
        ${list.length?`<div class="zrooms">${list.map(b=>`<button data-room="${b.tag}"><i style="--col:${colors[b.z]}"></i><b>${b.tag}</b> ${b.name}</button>`).join('')}</div>`:'<p>Northbound crew transfer only. The rover parks outside the sleeve.</p>'}
        <div class="zlinks">${download('primary-habitat/materials/Room-index.csv','Room coordinates')}${file('P09-crossings.csv','Tunnel spans')}${a('#habitat/mockup/route','Test exit paths') }${a('#mission/layout/archive','Earlier alternatives')}</div>`;
       for(const n of $$('[data-room]',main))n.onclick=()=>{mark=n.dataset.room;zone=by[mark].z;update();el('zflat').scrollIntoView({block:'center'})};
    }
    el('zroom').onchange=e=>{mark=e.target.value;zone=by[mark]?.z||'all';other='';update()};
    if(ins)el('zpoint').onchange=e=>{other=e.target.value;zone='all';mark='';update()};
    for(const b of $$('[data-zone]',main))b.onclick=()=>{other=mark='';zone=b.dataset.zone;update()};
    update();
 }
 function site(covered=false){
   frame('Zucrow site plan','site',`<div class="zgrid"><section class="zstage light"><div class="zcaption"><span>ZC01 M23 · 28.27 acres</span><span>Study north ↑</span></div><div id="zlot" class="zflat"></div><div class="zfoot">Dashed line · proposed perimeter fence along the approximate boundary</div></section>
   <aside class="zpanel"><div class="zey">Purdue   /   Earth analog</div><h2>From the airlock to the course</h2><p>The north hatch connects to the parked rover. The east EVA door opens onto a separate walkway beside the apron and a ramp down to grade. Its course stays separate from the Moon and Mars crew yard and the detached Mission Control building.</p>
   ${Terrain13.controls(covered,true)}<label class="zselect">Inspect a site area<select id="zarea">${L.records.map(([k,n])=>`<option value="${k}">${k} · ${n}</option>`).join('')}</select></label>
   <div id="zdata"></div><div class="zlinks">${a('#control/building','Explore Mission Control')}${a(standard+'/zucrow','Open 3D site →')}${a(standard+'/rover','Inspect the EVA ramp')}${file('ZC01-P05-use.csv','Land schedule')}</div></aside></div>
   ${coverPanel()}<section class="paper zafter"><div class="zey">Ground solar   /   West Lafayette</div>
   <h2>Two ground fields and a solar array on the cover</h2><p>PV1 and PV2 each hold 4,256 proposed 440 W panels. Together the 142 × 142 m fields supply 3.745 MWp DC. The layout for either cover depth adds another 1,530 panels, bringing the total to 4.418 MWp. Select a depth to show those panels. Amber marks the west parking position of each full-height brush. The checkbox changes the view only. The Moon and Mars colors simulate terrain at Purdue.</p>
   <div class="zlinks">${a('#habitat/brush','Automatic solar brush')}${a('#habitat/solar','Check generation')}${a('#habitat/battery','Check December storage')}${outside(A17+'ASTRO-USA_Solar17.pdf','Solar and EVA review','outline')}${file('ZC01-P05-use.csv','Land schedule')}${download(A17+'Rack-layout.csv','All panel rows')}</div></section>
   <section class="paper zafter"><h2>Site clearances</h2><div class="zlinks">${a('#site/handover','Coordination drawings')+a('#site/handover/engineering','Winter power and loads')+a('#site/handover/reviews','Verification register')}</div><p>The exposed layout on the 148 × 132 m pad leaves 9 m on either side, 6 m south and 4.76 m north of the assembly. The optional mound reaches within 0.5 m of the pad edges on the west, east and south. Allow extra land for service access or revise the grading before use. The rover course shifts 9 m west and 29 m north. Both solar plots grow by 8 m in width and length. The nearest boundary is approximately 4.53 m from PV1. One conceptual fence follows the plot outline. The trace is approximate and no gates or legal property lines have been established. The ramp stays within the pad. Survey, access, grading, drainage and land approval remain open.</p>
   <div class="zlinks">${[['pilot','ADM pilot'],['expanded','ADM expanded'],['discovery','Discovery Park'],['moon','Moon'],['mars','Mars'],['drawings','Drawings']].map(([k,n])=>a('#site/'+k,n)).join('')}</div></section>`,a('#site/handover','Builder handover','outline')+a(standard+'/zucrow','3D site','outline')+download('primary-habitat/materials/ASTRO-USA_ZC01_M23.zip','Site STEP'));
   const sel=el('zarea');sel.value='H';
   sel.onchange=()=>{showSurface();const [k,n,x,y,w,d,area,gap]=L.records.find(r=>r[0]===sel.value);el('zlot').innerHTML=siteMap(k);el('zdata').innerHTML=metrics([['Size',w+' × '+d+' m'],['Area',fmt(area,0)+' m²'],['Site X, Y',x+', '+y+' m'],['Gap to outline',fmt(gap,2)+' m']])};Terrain13.bind(()=>sel.onchange());sel.onchange();
 }
 function tour(start,view){
    if(start==='ROOF12'||start==='ROOF36'){
       Terrain13.set(Terrain13.world,start==='ROOF12'?.3048:.9144);
       start='TOP';
    }
    if(Walk17.pin[start]&&!Terrain13.depth)Terrain13.set(Terrain13.world,.3048);
    const positions={HUB:[0,0,0,'Central hub'],AL:[0,40.1,0,'Airlock'],PORT:[0,42.86,-90,'East EVA door'],EVA:[4.05,52.5,-90,'EVA ramp'],GRADE:[31.65,52.5,90,'Ramp foot'],...Walk17.pin,...Object.fromEntries(R.bays.map(b=>[b.tag,[...b.mid,b.yaw,b.name]]))};
    const move=[['left','Turn left'],['up','Forward'],['right','Turn right'],['down','Back'],['flip','Turn around']];
    frame(view?'Room previews':'Habitat walkthrough','walk',`<div class="zgrid zwalk17"><section class="zstage"><div class="zcaption"><span id="zwhere"></span><span id="zlevel">Deck 01</span></div>
    <div class="zviewport"><canvas id="zeye" tabindex="0" aria-label="Walk the habitat and cover. Use WASD or arrows. Drag to look around."></canvas></div>
    <div class="ztools">${move.map(([k,n])=>`<button data-step="${k}">${n}</button>`).join('')}</div>
    <div class="zfoot" id="zcontrolhint">Click the scene · WASD or arrows to move · drag to look</div></section>
    <aside class="zpanel">
    <div class="zlinks">${a('#game','Walk the site and drive the rover')}${a('#control/building/entry','Walk into Mission Control')}</div><div class="zbuttons ztravel"><button id="zwdeck">Inside habitat</button><button id="zwtop">Walk on cover</button></div>
    <label class="zselect">Jump to a location<select id="zjump">${Object.entries(positions).map(([k,v])=>`<option value="${k}">${k} · ${v[3]}</option>`).join('')}</select></label>
    ${Terrain13.controls(false,false,true)}
    <div id="zwmap"></div><div class="zey" id="zpose"></div></aside></div>
    <section class="paper zafter"><h2>Explore the level cover</h2>
    <p>Choose a depth, then select <b>Walk on cover</b>. With the habitat exposed, the button starts at 12 inches. Use the location list to jump between the central hub, array aisles and north overlook. The map arrow tracks your heading. Change the ground or depth to compare the same spot. Turning off the cover returns you to the habitat.</p>
    <p>The jump is a virtual viewpoint. Roof access, fall protection, the load capacity of the mound and rover clearances need engineering review. Doors are open for viewing only. The two airlock routes share one chamber and would be used separately.</p>
    <div class="zlinks">${a(walk+'/ROOF12','Walk on 12 inches')}${a(walk+'/ROOF36','Walk on 36 inches')}${a(walk+'/EVA','Inspect the EVA ramp')}${a('#site/zucrow/cover','Whole site map')}${a('#mission/layout','Room list') }${a('#control','Control desk')}</div></section>`);
    const c=el('zeye'),draw=HabitatCAD.renderer();
    let x,y,yaw,tilt,busy=0,drag,mesh,onTop=false,meshKey='',lastInside='HUB',lastTop='TOP';
    function refreshWalk(){
       const {world,depth,solar}=Terrain13,key=[onTop,world,depth,solar].join('/');
       if(meshKey!==key){
          mesh=multi(onTop,'all','',true,false,false,depth,world,onTop);
          meshKey=key;
          el('zwmap').innerHTML=onTop?Walk17.minimap():deckSVG({ghost:true,small:true});
       }
       el('zcoat').value=String(depth);
       Terrain13.note();
       el('zwdeck').setAttribute('aria-pressed',String(!onTop));
       el('zwtop').setAttribute('aria-pressed',String(onTop));
       el('zlevel').textContent=onTop?(depth===.3048?'12 in':'36 in')+' · '+Terrain13.palettes[world].name:'Deck 01';
       el('zcoatnote').textContent=depth?Terrain13.palettes[world].name+' · Level top '+Terrain13.skin(depth).z.toFixed(4)+' m above grade.'+(onTop?' Stay inside the rim and clear of equipment.':' Select Walk on cover to step onto the virtual surface.'):'Exposed habitat. Walk on cover starts with 12 inches.';
    }
    function deckHeight(x,y){
       if(onTop)return Terrain13.skin(Terrain13.depth).z;
       if(y<51)return 1.5308;
       const descent=[5.05,14.25,23.45].reduce((a,k)=>a+Math.min(1,Math.max(0,(x-k)/7.2))/3,0);
       return 1.5308*(1-descent);
    }
    function paint(){
      let w=c.width=Math.max(1,Math.round(c.clientWidth*1.2)),h=c.height=Math.max(1,Math.round(c.clientHeight*1.2));
      c.style.background=onTop||y>44.2?Walk17.sky[Terrain13.world]:'';
      const picture=draw(mesh,{walk:true,far:onTop?600:48,target:[x,y,1.6492+deckHeight(x,y)],yaw,pitch:tilt,scale:w*.62},w,h);
      c.getContext('2d').putImageData(new ImageData(picture.image,w,h),0,0);
      el('zghost').setAttribute('transform',`translate(${x} ${-y}) rotate(${-yaw*180/Math.PI})`);
      el('zpose').textContent=`X ${x.toFixed(1)}   Y ${y.toFixed(1)} m   /   Floor +${deckHeight(x,y).toFixed(2)} m   /   ${Math.round((3600-yaw*180/Math.PI)%360)}°`;
      const near=R.bays.find(b=>Math.hypot(x-b.mid[0],y-b.mid[1])<4.25);
      el('zwhere').textContent=onTop?(y< -33?'South farm cover':x< -32?'West farm cover':x>32?'East farm cover':y>32?'North overlook':'Central cover'):near?near.tag+' · '+near.name:y>41&&x>2.14?(x>=30.65?'Ramp foot':y>51.5?'EVA ramp':'EVA walkway'):y>38?'Airlock':Math.hypot(x,y)<2.2?'Hub':'Transfer passage';
    }
    function jump(id){
       onTop=!!Walk17.pin[id];
       if(onTop){lastTop=id;if(!Terrain13.depth)Terrain13.set(Terrain13.world,.3048)}
       else lastInside=id;
       refreshWalk();
       const [u,v,a]=positions[id]||positions.HUB;
       yaw=a*Math.PI/180;tilt=onTop?.18:id==='EVA'?.18:.06;
       const d=by[id]?3.25:id==='HUB'?1.35:0;
       x=u+d*Math.sin(yaw);y=v-d*Math.cos(yaw);el('zjump').value=id;paint();
    }
    function tick(){if(!busy)busy=requestAnimationFrame(()=>{busy=0;paint()})}
    function ok(u,v){if(onTop)return Walk17.free(u,v);return (v<=43.45||u>=3.6)&&R.links.some(([a,b,c,d])=>Math.hypot(u-Math.max(Math.min(a,c),Math.min(Math.max(a,c),u)),v-Math.max(Math.min(b,d),Math.min(Math.max(b,d),v)))<.42)}
    function step(k){
      if(k==='left'||k==='right')yaw+=(k==='left'?1:-1)*Math.PI/12;
      if(k==='flip')yaw+=Math.PI;
      if(k==='up'||k==='down')for(let j=0;j<6;j++){
        let d=k==='up'?.16:-.16;
        const u=x-d*Math.sin(yaw),v=y+d*Math.cos(yaw);
        if(ok(u,v)){x=u;y=v}else if(ok(u,y))x=u;else if(ok(x,v))y=v;
      }tick();
    }
    c.onkeydown=e=>{const k=({KeyW:'up',ArrowUp:'up',KeyS:'down',ArrowDown:'down',KeyA:'left',ArrowLeft:'left',KeyD:'right',ArrowRight:'right'})[e.code];if(k){e.preventDefault();step(k)}};
    c.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,tilt];c.setPointerCapture(e.pointerId)};
    c.onpointermove=e=>{if(!drag)return;yaw=drag[2]+(e.clientX-drag[0])*.008;tilt=Math.max(-1.1,Math.min(1.1,drag[3]+(e.clientY-drag[1])*.008));tick()};
    c.onpointercancel=c.onpointerup=()=>drag=null;
    el('zjump').onchange=e=>jump(e.target.value);
    el('zwtop').onclick=()=>{jump(lastTop);c.focus({preventScroll:true})};
    el('zwdeck').onclick=()=>{jump(lastInside);c.focus({preventScroll:true})};
    Terrain13.bind(()=>{
       if(onTop&&!Terrain13.depth){jump(lastInside);return}
       if(onTop&&!Walk17.free(x,y)){jump(lastTop);return}
       refreshWalk();tick();
    });
    for(const b of $$('[data-step]',main))b.onclick=()=>step(b.dataset.step);
    jump(positions[start]?start:'HUB');const ro=new ResizeObserver(tick);ro.observe(c);clean=()=>{ro.disconnect();cancelAnimationFrame(busy)};
 }
 function balance(off='',cap=.98,rec=.98,lab=0,days=30){
    const live=H.groups.filter(t=>t[0]!==off&&off!=='all'),sum=j=>live.reduce((s,t)=>s+t[j],0);
    const potential=sum(6),exported=sum(8),captured=potential*cap,back=captured*rec;
    const gas=H.cases.find(t=>t.case===(off?'Isolate '+off:'Design'));
    const farm=potential-back+exported,feed=(off==='all'?5.658:gas.trimO2)*W.stoich/.9,total=17.4+farm+feed+lab;
    return {potential,exported,captured,back,farm,feed,total,mission:days*total,gas};
 }
 function water(){
    frame('Water services','water',`<div class="zgrid zwater">
     <section class="zblue" aria-live="polite" id="zbalance"></section>
     <aside class="zpanel"><h2>Test the water balance</h2>
     <label class="zselect">Wing offline<select id="woff"><option value="">None</option><option value="W">West</option><option value="E">East</option><option value="S">South</option><option value="all">All crops shut down</option></select></label>
     <label class="zselect">Mission length<select id="wdays">${[14,30,90].map(n=>`<option value="${n}" ${n===30?'selected':''}>${n} days</option>`).join('')}</select></label>
     ${[['cap','Condensate captured',98,100,.5],['rec','Captured volume cleared for farm use',98,100,.5],['lab','Additional uses in L/day',0,150,1]].map(([k,l,v,m,step])=>`<label class="zrange">${l} <output id="w${k}o"></output><input id="w${k}" type="range" min="0" max="${m}" step="${step}" value="${v}"></label>`).join('')}
     <div class="zbuttons"><button id="wbase">Reset</button><button id="wfail">Hold all returns</button></div>
     <p>Both 98% settings are assumptions. Untested water receives no potable credit. No crew wastewater return is assumed.</p></aside></div>
     <section class="paper zafter"><h2>Dedicated water paths</h2><p>Condensate from each wing goes to its own receiver in WT-01. Only released technical water goes back to the same wing. Crew water and the oxygen generator have separate supplies in PW-01.</p>
     <div class="zgrid"><div class="zpipe" id="wpmap"></div><div>
      <label class="zselect">Trace a line<select id="wroute">${W.lines.map((r,i)=>`<option value="${i}">${r.id} · ${r.use}</option>`).join('')}</select></label><div id="wtrace"></div><p>Lengths follow passage centerlines and proposed risers. The drawings include service elevations and the water schematic. Installed pipework needs a separate clearance and hydraulic review.</p></div></div></section>
     <section class="paper zafter"><h2>Independent 72-hour reserve</h2>${metrics([['Crew drinking and hygiene · 15% margin','60.03 L'],['Separate medical provision · one event','5.00 L'],['Electrolysis feed · isolated from crew supply','21.24 L'],['Full oxygen supply target','5.658 kg/day'],['Carbon dioxide removal target','7.176 kg/day']])}<p>The daily estimate excludes startup fill, reserves and additional cooking, laundry, EVA, lab, cleaning and leakage loads. Add unallocated uses above.</p>
     <div class="zlinks">${file('Water-cases.csv','24 scenarios') }${file('Water-storage.csv','Tank allowances') }${file('Service-runs.csv','Line schedule') }${file('Water-devices.csv','Instruments') }${file('Water-references.csv','Sources')}${a('#habitat/waste','Check reject storage')}</div></section>`);
    function update(){
      const v=k=>+el('w'+k).value,off=el('woff').value;
      const r=balance(off,v('cap')/100,v('rec')/100,v('lab'),v('days'));
      for(const k of ['cap','rec','lab'])el('w'+k+'o').value=v(k)+(k==='lab'?' L':'%');
      el('zbalance').innerHTML=`<div class="zey">Daily makeup   /   six crew</div><div class="znum">${fmt(r.total,1)} <span>L/day</span></div>
       <p>${fmt(r.mission,0)} L over ${v('days')} days at this setting. ${off?'The lower farm demand comes with lost food and oxygen production.':'Crop water is the largest flow in the habitat.'}</p>
       <div class="zsplit"><div style="width:${r.potential?100*r.back/r.potential:0}%"></div></div>
       ${metrics([['Potential vapor',fmt(r.potential)+' L'],['Condensate captured',fmt(r.captured)+' L'],['Technical return to farms',fmt(r.back)+' L'],['Held or rejected',fmt(r.captured-r.back)+' L'],['Water in harvested food',fmt(r.exported,2)+' L'],['Farm makeup',fmt(r.farm,2)+' L'],['Drinking and minimum hygiene','17.4 L'],['Oxygen feed',fmt(r.feed,3)+' L'],['Additional',fmt(v('lab'))+' L']])}
       <p>${fmt(r.gas.kcal,0)} kcal/day · ${fmt(r.gas.chamberPct)}% net crew oxygen. Assumes the required carbon is supplied. A full crop shutdown uses the margin-adjusted backup oxygen case.</p>`;
    }
    for(const k of ['off','days','cap','rec','lab'])el('w'+k).oninput=update;
    el('wbase').onclick=()=>{for(const [k,v]of Object.entries({off:'',days:30,cap:98,rec:98,lab:0}))el('w'+k).value=v;update()};
    el('wfail').onclick=()=>{el('wrec').value=0;update()};
    el('wroute').onchange=()=>{
      const i=+el('wroute').value,r=W.runs[i];
      el('wpmap').innerHTML=deckSVG({route:W.lines[i].points,small:true});
      el('wtrace').innerHTML=metrics([['From → to',r[1]+' → '+r[2]],['Design case',r[4]?fmt(r[4],3)+' L/day':'TBD'],['Horizontal',fmt(r[5],2)+' m'],['With risers + 15%',fmt(r[7],2)+' m']])+`<p>${r[8]}</p>`;
    };update();el('wroute').onchange();
 }
 function files(){
    frame('Drawings and CAD','files',`<section class="paper zafter"><h2>ZR7 and ZC01 · M23</h2><p>The habitat now includes the fitted service rooms and farm equipment. The site includes the detached Mission Control building. Open both STEP files at their original millimeter coordinates. The site and habitat share the hub origin. Add one P08 level cover at the same origin if desired. P11 reinforces the room, hub and lock barrels. It adds rings, thicker ends and a 170 mm divider. The clear door openings and room centers stay fixed. The solar cover remains the original P08 study. The new independent deck needs more height and a separate site fit check. P05 shows two larger ground arrays. For a covered view, add the solar overlay matching the depth of the P08 cover. The site DXF uses meters. Add Ground.step and the matching Upper12 or Upper36 brush overlay from the P11 cleaning package. Amber carriages park at the west end of each table. Earlier drawings retain their issued geometry.</p>
    <div class="zlinks">${outside(A17+'ASTRO-USA_Solar17.pdf','Solar and access plans')}${download(A17+'C-1701.dxf','Solar and EVA DXF')}${download(P+'ZR7-P08-Level-Cover.zip','P08 cover STEP')}${download(A17+'ZR7-Solar-Overlays.zip','Cover solar STEP')}${file('P09-routes.csv','Landing routes')}${download('primary-habitat/materials/ASTRO-USA_ZR7_M23.zip','Habitat STEP')}${download('primary-habitat/materials/ASTRO-USA_ZC01_M23.zip','Site STEP')}${file('ASTRO-USA_BAY_P03.zip','Cabin detail')}${file('Stage12-Review.zip','Historical P07 drawings')}</div></section>
    <section class="paper zafter"><h2>Retained P09 datums and P05 site schedules</h2><p>Fourteen proposed landings remain. Recheck the core routes to grade before any occupancy decision. The two solar fields are proposals. The cover has five solar banks. The P08 cover file remains current. One shared lock serves separate rover and EVA doors.</p><div class="zfilegrid">${[['Deck and routes',/P09-(?!instruments|cameras)/],['Ground solar and site',/Rack-|P05-|Crest-|Overlay-|EVA-/],['Stations',/P09-(instruments|cameras)/]].map(([h,re])=>`<div><h3>${h}</h3>${SOLAR_FILES.filter(([f])=>f.endsWith('.csv')&&re.test(f)).map(([f])=>download(f,f.split('/').pop().replace('.csv','').replaceAll('-',' '))).join('')}</div>`).join('')}</div></section>
    <div class="zlinks">${a('#habitat/brush','Automatic solar brush')}${file('P11-Brush.zip','Brush STEP overlays')}</div>${Materials23.sheet(a)}${Ops22.sheet(a)}${Sim21.sheet(a)}${Flow20.sheet(a)}${Reinforce.sheet(a)}${Structure19.sheet(a)}${Battery18.sheet(a)}${Solar17.sheet(a)}${Electrical16.sheet(a)}
    ${Review15.library(a)}
    <section class="paper zafter"><h2>Stage 14 · Ventilation and air management</h2>
    <p>Open the air route plan at the hub datum and the section at its own zero elevation. The routes reserve circulation space. Equipment fit, gas handling, independent power and pressure qualification remain open.</p>
    <div class="zlinks">${Air14.actions()}${a('#habitat/air','Crop cycle')}${a('#habitat/air/inventory','Atmosphere')}${a('#habitat/air/routes','Air routes')}${a('#habitat/air/backup','Fault review')}</div>
    <div class="zfilegrid">${['Crew and crop cycles','Ventilation and humidity','Gas and backup'].map((n,i)=>`<div><h3>${n}</h3>${AIR_FILES.filter(([p])=>/\.(dxf|csv)$/.test(p)&&(/Bay-cycles|Crew-profile|Daily-cycle|Mission-balances|Peak-day|Transfer-loss/.test(p)?0:/M-14|Room-mixing|Paths|Duct-|Earth-|Humidity|Moisture|Condensate|Trace-|Service-/.test(p)?1:2)===i).map(([p])=>download(p,p.split('/').pop(),'textlink')).join('')}</div>`).join('')}</div></section>
    <section class="paper zafter"><h2>Stage 13 · Level cover, pressure and waste</h2><p>The Stage 13 surface retains two retired openings. Use the P08 cover above for the current layout. Support design, pressure qualification and verification of physical waste collection remain open.</p>
    <div class="zlinks">${Review13.actions()}${a('#habitat/pressure','Pressure cases') }${a('#habitat/waste','Recovery study') }${a('#site/zucrow/cover','Covered site') }</div>
    <div class="zfilegrid">${['Cover and pressure','Recovery and logistics','Instruments and checks'].map((n,i)=>`<div><h3>${n}</h3>${REVIEW_FILES.filter(([p])=>!/ZR7-Level-Cover|Cover-openings/.test(p)&&!p.endsWith('.pdf')&&!p.endsWith('Review.zip')&&( /Pressure|Hatch|Load-checks|Cover|Structural/.test(p)?0:/Gas-|Stock-log|Sources|gates|Utility/.test(p)?2:1)===i).map(([p])=>download(p,p.split('/').pop(),'textlink')).join('')}</div>`).join('')}</div></section>
    <h2>Stage 12 reference · P07 and P03</h2><p>Historical drawings and water schedules. Use the M23 files above for current layouts, routes and stations.</p><div class="zfilegrid">${[['Editable drawings',/\.dxf$/],['Farm and placement schedules',/\/(Full-|Wing-|Harvest|Farm-|Bay-|P07-|ZR7|ZC01|Cabin-|Quarters)/],['Water and isolation',/\/(Water-|Pipe-|Service-)/]].map(([title,test])=>`<section class="paper"><h2>${title}</h2>${WATER_FILES.filter(([p])=>test.test(p)&&!/P07-(exits|routes|instruments|cameras|passages)|ZR7-(register|placements)/.test(p)).map(([p])=>download(p,p.split('/').pop(),'textlink')).join('')}</section>`).join('')}</div>
    <section class="paper zafter"><h2>Earlier studies</h2><div class="zlinks">${a('#habitat/archive','Original concept') }${a('#mission/layout/archive','Layout options') }${a(standard+'/stacked','Stacked assembly') }${a('#habitat/food/P06','P06 farm') }${a('#habitat/mockup','Fit lab') }${a('#site/drawings/archive','Site archive') }${a('#library','All project files')}</div></section>`);
 }
 function handle(){
    const [top='',part='',detail='',sub='']=location.hash.slice(1).split('/');
    if(!top||top==='habitat'&&!part)model('model');
    else if(top==='site'&&part==='handover')Handover27.show(detail);
    else if(top==='site'&&(!part||part==='zucrow'))site(detail==='cover');
    else if(top==='site'&&part==='drawings'&&detail!=='archive'||top==='habitat'&&part==='files')files();
    else if(top==='habitat'&&part==='areas')plan('plan','',names[detail]?detail:'all');
    else if(top==='mission'&&part==='layout'&&detail!=='archive')plan('plan');
    else if(top==='habitat'&&part==='food'&&detail==='campus')model('farm');
    else if(top==='habitat'&&part==='food'&&detail==='plan')plan('plan','','C');
    else if(top==='habitat'&&part==='food'&&detail==='P06'){foodPage('campus');context(true)}
    else if((top==='habitat'||top==='systems')&&part==='brush')Brush11.page({frame,fmt,metrics,a});
    else if(top==='control'&&part==='building')Control23.page({frame,a},detail);
    else if(top==='control'&&['cad','views','walk'].includes(part)&&detail==='MC'||top==='habitat'&&part==='assembly'&&(detail==='MC'||detail==='walk'&&sub==='MC'))
       Control23.page({frame,a},part==='walk'||detail==='walk'?'entry':'');
    else if((top==='habitat'||top==='systems')&&part==='materials')Materials23.page({frame,a,fmt},detail);
    else if((top==='habitat'||top==='systems')&&part==='operations')Ops22.page({frame,fmt,a},detail);
    else if((top==='habitat'||top==='systems')&&part==='sim')Sim21.page({frame,fmt,metrics,a},detail);
    else if((top==='habitat'||top==='systems')&&part==='whole')Whole20.page({frame,fmt,metrics,a},detail);
    else if((top==='habitat'||top==='systems')&&['flow','cfd'].includes(part))Flow20.page({frame,fmt,metrics,a},detail);
    else if((top==='habitat'||top==='systems')&&part==='structure')(detail==='p10'?Structure19:Reinforce).page({frame,fmt,metrics,a});
    else if((top==='habitat'||top==='systems')&&part==='battery')Battery18.page({frame,fmt,metrics,a});
    else if((top==='habitat'||top==='systems')&&part==='solar')Solar17.page({frame,fmt,metrics,a});
    else if((top==='habitat'||top==='systems')&&['power','electrical'].includes(part))Electrical16.page({frame,fmt,metrics,a});
    else if((top==='habitat'||top==='systems')&&part==='thermal')Review15.thermal({frame,metrics,fmt,a});
    else if(top==='habitat'&&(part==='cookbook'||part==='food'&&detail==='cookbook'))Review15.cookbook({frame,metrics,fmt,a},detail,sub);
    else if((top==='habitat'||top==='systems')&&part==='air')Air14.page({frame,metrics,fmt,deckSVG,a},detail);
    else if((top==='habitat'||top==='systems')&&part==='water')water();
    else if((top==='habitat'||top==='systems')&&part==='waste')Review13.recovery({frame,metrics,fmt,deckSVG,a});
    else if((top==='habitat'||top==='systems')&&part==='pressure')Review13.pressure({frame,metrics,fmt,a});
    else if(top==='control'&&part==='instruments'&&['','map'].includes(detail)){
       const station=Watch22.tags.find(r=>r[0]===sub)?.[2]||sub;
       plan('map',station==='F-A1'?'F-W01':station);
    }
    else if(top==='control'&&['views','walk','cad'].includes(part)||top==='habitat'&&part==='assembly'&&detail==='walk')
      tour((part==='assembly'?sub:detail)==='F-A1'?'F-W01':part==='assembly'?sub:detail,part==='views');
    else if(top==='mission'&&part==='assembly'||top==='habitat'&&part==='assembly'&&detail!=='stacked'){
       if(detail==='zucrow')model('site','','all',sub==='cover');
       else {
         const focus=detail==='quarters'?(by[sub]?sub:'CQ-03'):detail==='backup'?'ECL-01':detail==='bay'?(sub==='F-A1'?'F-W01':sub):detail==='flex'?'PK-01':detail==='food'?'F-W01':'';
         model('model',focus,detail==='rover'?'N':'all',detail==='cover');
       }
    }
    else if(top==='habitat'&&part==='mockup'&&detail==='cover')model('model','','all',true);
    else return false;
    return true;
 }
 function context(old=false){
    const hash=location.hash;
    if(!/^#(habitat|mission|control|site)/.test(hash))return;
    old=old||!hash.endsWith('/route')&&/archive|stacked|mockup|^#habitat\/farm|^#control\/instruments\/|^#habitat\/food\/(air|food|power)/.test(hash);
    const nav=document.createElement('div');nav.className='zcontext';
    nav.innerHTML=`<b>${old?'Earlier design study':'ZR7 M23 · 3 × 22 bays'}</b>${a('#habitat','Current model')}${a('#mission/layout','Floor plan')}${a(pad,'Zucrow')}${a('#habitat/water','Water')}${a('#habitat/waste','Waste')}${a('#habitat/pressure','Pressure')}${a('#habitat/structure','FEA')}${a('#habitat/air','Air')}${a('#habitat/thermal','Thermal')}${a('#habitat/electrical','Power')}${a('#habitat/solar','Solar')}${a('#habitat/battery','Batteries')}${a('#habitat/cookbook','Cookbook')}${a('#habitat/files','Drawings')}`;
    main.prepend(nav);
    if(hash.startsWith('#mission/land'))el('mbody')?.insertAdjacentHTML('afterbegin','<section class="paper zafter"><h2>P05 land allocation</h2><p>Zucrow is the hypothetical plot we hope to secure and build on. The site has not been confirmed or secured. Use the 19,536 m² pad and two 20,164 m² solar plots for Zucrow. The level cover carries 1,530 proposed panels. P11 has 1,077.12 m² of active canopy in three wings. The older area calculator below is a separate sizing exercise.</p></section>');
 }
 return {handle,context,preview,balance,multi,deckSVG,siteMap};
})();
