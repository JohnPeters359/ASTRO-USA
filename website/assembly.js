'use strict';
// Offline triangle rasterizer. Source solids and placements are shared with the STEP export.
const HabitatCAD=(()=>{
 const boxFaces=[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7];
 const signs=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
 const outer=new Set('skin rib hub cap jacket neck sleeve join riser bulkhead'.split(' '));
 const siteOut=new Set([...outer,'step','apron','accent','band','door','trim']);
 const mix=(v,f)=>0xff000000|Math.min(255,(v&255)*f)<<16|Math.min(255,((v>>8)&255)*f)<<8|Math.min(255,(v>>16)*f);
 function geometry(key,{mode='orbit',level=0,focus='',lv=1,cut=false,stroke=1}={}){
  const site=key==='ZC01',walk=mode==='walk',solo=mode==='detail',v=[],idx=[],sh=[],ids=[],labels=[''];
  const rows=site?[...ZC_SITE.scene,...ASSEMBLY.scenes.LR2]:ASSEMBLY.scenes[key];
  for(const [id,g,x,y,Z,yaw,f,roll] of rows){
   const landscape=g.startsWith('Z-'),tray=g.startsWith('TRAY'),slide=g.startsWith('SLIDE');
   const tag=tray?id.split('-').slice(0,3).join('-'):id;
   if(solo&&focus!==tag||walk&&f!==lv||!walk&&!solo&&level&&level!==f)continue;
   if(walk&&['SUPPORT','STACK','BASE','APRON','SHORT','TUNNEL','EXIT'].includes(g))continue;
   if(solo&&stroke<1&&tray)continue;
   if(site&&!landscape&&(['SUPPORT','STACK','BASE','SHORT','SERVICE','FARM','MYCO','ROOM'].includes(g)||tray))continue;
   const n=labels.push(site&&!landscape?'H':tag)-1,lib=landscape?ZC_SITE:ASSEMBLY;
   const z=Z+(mode==='split'&&f===2?6.5:0);
   for(const [m,a,b,c,w,d,h] of lib.parts[g]){
    if(site&&!landscape&&!siteOut.has(m))continue;
    if(solo&&slide&&stroke<1&&!['jacket','sleeve','join','trim'].includes(m))continue;
    if(cut&&!walk&&(outer.has(m)||['duct','light','door'].includes(m)||slide&&m==='trim'))continue;
    if(walk&&m==='door'&&(g==='R'||g==='AL'&&b<2.5||g==='HUB'&&Math.abs(b)>1))continue;
    const delta=solo&&slide&&m==='sleeve'?(1-stroke)*(g==='SLIDE720'?3.4:.95):0;
    const at=v.length,tri=h===undefined?b:boxFaces;
    function vertex(i,j,k){
      if(roll)[j,k]=[-k,j];i-=delta;
      if(yaw===180){i=-i;j=-j}
      if(yaw===-90)[i,j]=[j,-i];
      v.push(i+x,j+y,k+z);
    }
    if(h===undefined){for(let i=0;i<a.length;i+=3)vertex(a[i],a[i+1],a[i+2])}
    else for(const [i,j,k]of signs)vertex(a+i*w/2,b+j*d/2,c+k*h/2);
    let rgb=parseInt(lib.colors[m],16);
    if(!walk&&!site&&!solo&&focus===tag&&['skin','jacket','hub','sleeve','cap'].includes(m))rgb=0xffbd4b;
    if(!walk&&m==='rib')rgb=tag.startsWith('F')?0x318b79:tag.startsWith('U')?0x7b79b7:0x497696;
    for(let i=0;i<tri.length;i+=3){
      const l=3*tri[i]+at,o=3*tri[i+1]+at,p=3*tri[i+2]+at;
      const ax=v[o]-v[l],ay=v[o+1]-v[l+1],az=v[o+2]-v[l+2],bx=v[p]-v[l],by=v[p+1]-v[l+1],bz=v[p+2]-v[l+2];
      const nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx,len=Math.sqrt(nx*nx+ny*ny+nz*nz);
      if(len<1e-10)continue;
      let brightness=walk?.85+.16*(nz-.45*nx-.3*ny)/len:.67+.38*(.83*nz-.37*nx-.4*ny)/len;
      if(m==='light'||m==='display')brightness=1.09;
      idx.push(l,o,p);sh.push(mix(rgb,brightness));ids.push(n);
    }
   }
  }
  return {v:new Float32Array(v),idx:new Uint32Array(idx),sh:new Uint32Array(sh),ids:new Uint16Array(ids),labels};
 }
 function renderer(){
  let depth,pick,image,buf,proj,W,H,X,Y,scale;
  const near=.045;
  function fill(a,b,c,d,e,f,g,h,i,col,id){
   if((a<0&&d<0&&g<0)||(b<0&&e<0&&h<0)||(a>=W&&d>=W&&g>=W)||(b>=H&&e>=H&&h>=H))return;
   const x0=Math.max(0,Math.ceil(Math.min(a,d,g))),x1=Math.min(W-1,Math.floor(Math.max(a,d,g)));
   const y0=Math.max(0,Math.ceil(Math.min(b,e,h))),y1=Math.min(H-1,Math.floor(Math.max(b,e,h)));
   if(x1<x0||y1<y0)return;
   const det=(d-a)*(h-b)-(g-a)*(e-b);
   if(Math.abs(det)<.00001)return;
   const ux=(h-b)/det,uy=(a-g)/det,vx=(b-e)/det,vy=(d-a)/det;
   for(let y=y0;y<=y1;y++){
     let u=ux*(x0-a)+uy*(y-b),v=vx*(x0-a)+vy*(y-b);
     for(let x=x0,t=y*W+x0;x<=x1;x++,t++,u+=ux,v+=vx)if(u>=-.000001&&v>=-.000001&&u+v<=1.000001){
        const z=c+u*(f-c)+v*(i-c);
        if(z>depth[t]){depth[t]=z;buf[t]=col;pick[t]=id}
     }
   }
  }
  function clip(a,b,c,r,n){
    const p=proj,t=[a,b,c],poly=[];
    for(let j=0;j<3;j++){
      const u=t[j],v=t[(j+1)%3],l=p[u+2],z=p[v+2];
      if(l>=near)poly.push([X+p[u]*scale/l,Y+p[u+1]*scale/l,1/l]);
      if((l>=near)!==(z>=near)){
         const f=(near-l)/(z-l);
         poly.push([X+(p[u]+f*(p[v]-p[u]))*scale/near,Y+(p[u+1]+f*(p[v+1]-p[u+1]))*scale/near,1/near]);
      }
    }
    for(let j=1;j<poly.length-1;j++)fill(...poly[0],...poly[j],...poly[j+1],r,n);
  }
  return (scene,cam,w,h)=>{
    if(W!==w||H!==h){
      W=w;H=h;X=w/2;Y=h/2;image=new Uint8ClampedArray(w*h*4);buf=new Uint32Array(image.buffer);
      pick=new Uint16Array(w*h);depth=new Float32Array(w*h);
    }
    buf.fill(0);depth.fill(-1e7);pick.fill(0);
    const {v,idx,sh,ids}=scene,[cx,cy,cz]=cam.target;
    scale=cam.scale;
    const t=Math.sin(cam.yaw),u=Math.cos(cam.yaw),a=Math.cos(cam.pitch),b=Math.sin(cam.pitch),eye=cam.walk;
    if(!proj||proj.length<v.length)proj=new Float32Array(v.length);
    const p=proj;
    for(let j=0;j<v.length;j+=3){
       const x=v[j]-cx,y=v[j+1]-cy,z=v[j+2]-cz,r=x*u+y*t,f=y*u-x*t,k=-f*b-z*a,q=f*a-z*b;
       p[j]=eye?r:X+r*scale;p[j+1]=eye?k:Y+k*scale;p[j+2]=eye?q:-q;
    }
    for(let i=0,j=0;i<sh.length;i++,j+=3){
       const l=idx[j],m=idx[j+1],n=idx[j+2],d=p[l+2],e=p[m+2],f=p[n+2];
       if(!eye)fill(p[l],p[l+1],d,p[m],p[m+1],e,p[n],p[n+1],f,sh[i],ids[i]);
       else if(d>=near&&e>=near&&f>=near){
          if(d>48&&e>48&&f>48)continue;
          fill(X+p[l]*scale/d,Y+p[l+1]*scale/d,1/d,X+p[m]*scale/e,Y+p[m+1]*scale/e,1/e,X+p[n]*scale/f,Y+p[n+1]*scale/f,1/f,sh[i],ids[i]);
       }else if(d>=near||e>=near||f>=near)clip(l,m,n,sh[i],ids[i]);
    }
    if(!cam.fast){
      const r=Math.max(2,Math.round(W*.005)),dir=[-1,1,-W,W],shad=[-r,r,-r*W,r*W,-r*(W+1),r*(W+1),r*(W-1),r*(1-W)];
      for(let i=W;i<buf.length-W;i++)if(pick[i]){
         const z=depth[i],eps=eye?Math.max(.0004,z*z*.075):Math.max(.04,2.1/scale);
         let f=1;
         for(let j=0;j<4;j++)if(depth[i+dir[j]]<z-eps){f=.80;break}
         for(let j=0;j<8;j++)if(depth[i+shad[j]]>z+eps*r*.5)f-=.04;
         if(f<1){const c=buf[i];buf[i]=0xff000000|((c&255)*f)|(((c>>8&255)*f)<<8)|(((c>>16&255)*f)<<16)}
      }
    }
    return {image,hit:(x,y)=>scene.labels[pick[Math.floor(y)*W+Math.floor(x)]],
        xy:(x,y,z=0)=>[X+scale*((x-cx)*u+(y-cy)*t),Y-scale*(((y-cy)*u-(x-cx)*t)*b+(z-cz)*a)]};
  };
 }
 function free(s,lv,x,y){
   if(lv===1&&(Math.abs(x)<.34&&Math.abs(y)<4.25||Math.abs(y)<.34&&x>=23.4&&x<30.56))return true;
   for(const b of s.bays)if(b.level===lv){
      const dx=Math.abs(b.mid[0]-x),dy=Math.abs(b.mid[1]-y);
      if(dx<.34&&dy<6.30||dx<.55&&dy<3.75)return true;
   }
   const seg=s.lines[lv-1],rows=seg.filter(([[,b],[,d]])=>b===d);
   if(rows.some(([[a,b],[c]])=>Math.abs(y-b)<.75&&x>a-.75&&x<c+.75))return true;
   return seg.some(([[a,b],[c,d]])=>a===c&&y>Math.min(b,d)&&y<Math.max(b,d)&&Math.abs(x-a)<(rows.some(([[,r]])=>Math.abs(y-r)<2.45)?.34:.75));
 }
 function move(s,lv,p,ang,amount){
   const steps=Math.max(1,Math.ceil(Math.abs(amount)/.05)),u=-Math.sin(ang)*amount/steps,v=Math.cos(ang)*amount/steps;
   for(let i=0;i<steps;i++){
     if(free(s,lv,p[0]+u,p[1]))p[0]+=u;
     if(free(s,lv,p[0],p[1]+v))p[1]+=v;
   }
 }
 return {geometry,renderer,free,move};
})();

function assemblyPage(){
 const root='primary-habitat/assembly/',pdf=root+'ASTRO-USA_Assembly_Review.pdf';
 const modes={LR2:'Expanded',LR1:'Pilot',PACK:'Stowed',DEPLOY:'Deployed',ZC01:'Zucrow site'};
 const zones={ALL:['Full site',[83,18,0],646,'Select a feature or pick a zone. The 28.27-acre team outline is approximate.'],H:['Habitat',[6,0,4],96,'The new 90 × 76 m pad leaves 3.75 m at the tightest edge with the two optional landings.'],MC:['Mission Control',[157,-16,1],30,'A detached 8 × 6 m building with an operations room, break room and restroom. See A-103.'],Y:['Moon / Mars yard',[114,-10,2],96,'Proposed 50 × 60 m terrain area above PV2. The gantry represents a research envelope only.'],RV:['Rover range',[-14,119,1],190,'The 110 × 120 m course stays separate from the yard. The vehicle is a static size marker.'],PV1:['Solar field',[6,-113,0],226,'A 134 × 134 m allowance. Row spacing is illustrative. Sizing and winter output remain open.'],PV2:['Solar expansion',[156,-119,0],224,'The lighter field reserves 134 × 134 m. No generation credited.']};
 const btn=(id,t)=>'<button type="button" id="cd'+id+'">'+t+'</button>';
 const opt=(id,n)=>'<option value="'+id+'">'+esc(n)+'</option>';
 const keys=o=>Object.entries(o).map(([id,t])=>btn(id,t)).join('');
 const files=Object.keys(modes).map(k=>download(root+'ASTRO-USA_'+k+'_P01.zip',modes[k]+' STEP')).join('');
 main.innerHTML='<div class="sheet cd">'+toolbar('Habitat assembly','',outside(pdf,'Drawing set','outline')+'<a class="primary" href="#mission/layout">Door routes</a>','STAGE 06  /  CAD REVIEW')+
 '<div class="cdTabs">'+keys(modes)+'</div><div class="cdGrid"><section class="cdView"><div class="cdTop"><b id="cdLabel"></b><div>'+keys({Minus:'−',Plus:'+',Reset:'Reset view'})+'</div></div>'+
 '<div class="cdFrame"><canvas id="cdCanvas" tabindex="0" aria-label="Interactive habitat model. Drag to look. Focus the model to walk with WASD."></canvas><div id="cdMap"></div></div><div class="cdFoot"><span id="cdHint"></span><span id="cdCoord"></span></div></section>'+
 '<aside class="cdRight"><div class="overline">Inspect the model</div><div id="cdViews" class="cdLine">'+keys({orbit:'Orbit',detail:'Isolate',walk:'Walk inside'})+'</div>'+
 '<label id="cdMenu">Module or link<select id="cdSelect"></select></label><label id="cdSite">Explore the site<select id="cdZone">'+Object.keys(zones).map(k=>opt(k,zones[k][0])).join('')+'</select></label>'+
 '<div id="cdOptions" class="cdLine">'+keys({Cut:'Cutaway',Split:'Separate levels'})+'<select id="cdLevel" aria-label="Visible level"><option value="0">Both levels</option><option value="1">Lower level</option><option value="2">Upper level</option></select></div>'+
 '<div id="cdShort" class="cdLine">'+keys({Farm:'Farm link',Slide:'Telescope'})+'</div>'+
 '<label id="cdReach">Shell extension <output id="cdTravel"></output><input id="cdStroke" aria-label="Telescoping shell extension" type="range" min="0" max="100" value="100"></label>'+
 '<div id="cdPad"><div class="cdLine">'+keys({Left:'Turn left',Fwd:'Forward',Right:'Turn right',Back:'Back'})+'</div><div class="cdLine">'+keys({A:'Face A',B:'Face B',Stair:'Change floor'})+'</div></div>'+
 '<div id="cdReport" aria-live="polite"></div><div id="cdActions"></div></aside></div>'+
 '<div class="cdNote"><b>Review model · P01</b> <span id="cdNote"></span></div>'+
 '<div class="cdInfo"><section class="paper"><h2>Working passages</h2><p>Round shells enclose a flat deck. Select <b>Farm link</b> to inspect a growing rack. Select <b>Telescope</b> to retract the sleeve without equipment. The lower links reserve growing space and the upper links carry dry storage. Junctions stay clear.</p>'+
 '<p>Both levels use the same design at Purdue and in the lunar and Martian studies. Port loads, dust, sealing, deployment, heat loss and pressure survival still need testing. The interior view assumes open doors and skips vertical travel.</p>'+
 '<div class="subnav"><a class="textlink" href="#habitat/assembly/zucrow">View Zucrow →</a><a class="textlink" href="#mission/launch">Shipping study →</a><a class="textlink" href="#control/walk/H">Concept panoramas →</a></div></section>'+
 '<section class="paper"><h2>Assembly files</h2><p>Extract STEP files in millimetres. Insert Zucrow and the expanded assembly at the same origin. The drawing archive uses metres.</p><div class="subnav">'+files+download(root+'Assembly-drawings.zip','DXFs and schedules')+download(root+'Link-modules.csv','Links')+download(root+'Link-furnishings.csv','Rack locations')+'</div></section></div></div>';
 const e=id=>el('cd'+id),canvas=e('Canvas'),ctx=canvas.getContext('2d'),temp=document.createElement('canvas'),buf=temp.getContext('2d'),draw=HabitatCAD.renderer();
 let key=location.hash.endsWith('/zucrow')?'ZC01':'LR2',mode='#control/cad'===location.hash||location.hash.endsWith('/walk')?'walk':'orbit',focus='F-C1',zone='ALL',lv=1,level=0,cut=false,split=false,stroke=1;
 let yaw,pitch,zoom,span,target,mesh,hit,drag,frame,timer,removed=false;
 const lists={};
 for(const k of ['LR1','LR2']){
   const links=ASSEMBLY.links.filter(r=>r[0]===k).map(([,tag,level,g,use,x,y,z,a,len,nest,ov,p,n])=>({tag,level,g,use,mid:[x,y],len,nest,ov,p,n,ang:a===-90?Math.PI:-Math.PI/2}));
   lists[k]=[...LAYOUTS.cases[k].bays,{tag:'HUB',level:1,mid:[0,0],use:'Vertical hub'},{tag:'AL',level:1,mid:[28.145,0],use:'Two-zone airlock'},...links];
 }
 const room=()=>lists[key]?.find(v=>v.tag===focus),walk=()=>mode==='walk',site=()=>key==='ZC01',model=()=>LAYOUTS.cases[key];
 function reset(){
    zoom=1;yaw=-.56;pitch=.71;target=key==='LR1'?[5,5,4]:[5,0,4];span=key==='LR1'?86:94;
    if(site()){target=zones[zone][1].slice();span=zones[zone][2];yaw=zone==='ALL'?-.28:-.52;pitch=zone==='ALL'?.97:.72;return}
    if(!lists[key]){span=key==='PACK'?21:24;pitch=.5;target=[0,0,key==='PACK'?4.6:3.05];return}
    const r=room();lv=r.level;
    if(split){span+=6;target[2]+=3}
    if(level===1)target[2]=2.7;
    if(level===2){target=[0,0,7.8];span=72}
    if(mode==='detail'){target=[...r.mid,ASSEMBLY.z[lv-1]+1.3];span=r.g?11.8:lv===2?17.8:13.1;yaw=-.91;pitch=.49}
    if(walk()){
       target=[...r.mid,ASSEMBLY.z[lv-1]+1.58];pitch=.09;
       yaw=r.g?r.ang:focus==='AL'?-Math.PI/2:r.mid[1]<0?Math.PI:0;
       if(focus==='AL')target[0]-=1.6;
       else if(!r.g&&focus!=='HUB')target[1]-=2.7*Math.cos(yaw);
    }
 }
 const renderReport=(title,desc,rows,end)=>{e('Report').innerHTML='<h2>'+esc(title)+'</h2><p>'+esc(desc)+'</p><dl>'+rows.map(([k,v])=>'<div><dt>'+esc(k)+'</dt><dd>'+esc(String(v))+'</dd></div>').join('')+'</dl><p>'+esc(end)+'</p>'};
 function report(){
   const r=room(),data=ASSEMBLY.info[key],demo=r?.ov&&mode==='detail';
   for(const k in modes)e(k).setAttribute('aria-pressed',String(k===key));
   for(const m of ['orbit','detail','walk'])e(m).setAttribute('aria-pressed',String(m===mode));
   e('Views').hidden=e('Menu').hidden=e('Short').hidden=!r;
   e('Options').hidden=!r||walk();e('Site').hidden=!site();e('Reach').hidden=!demo;
   e('Pad').hidden=e('Map').hidden=!walk();e('Plus').hidden=e('Minus').hidden=walk();
   e('Level').value=level;e('Level').hidden=mode!=='orbit';e('Split').hidden=mode!=='orbit';
   e('Split').disabled=!!level;e('Cut').disabled=stroke<1;
   e('Cut').setAttribute('aria-pressed',String(cut));e('Split').setAttribute('aria-pressed',String(split));
   if(demo)e('Travel').textContent=(r.nest+stroke*(r.len-r.nest)).toFixed(2)+' m';
   e('Label').textContent=key+'  /  '+(site()?zones[zone][0]:!r?modes[key]:walk()?'L'+lv+' · '+focus:mode==='detail'?focus:split?'Exploded levels':level?'Level '+level:'Assembled');
   e('Hint').textContent=walk()?'WASD to walk · drag to look · arrows to turn':'Drag to orbit · Shift + drag to pan'+(site()?' · pick a zone':r?' · pick a bay':'');
   e('Actions').innerHTML=download(root+'ASTRO-USA_'+key+'_P01.zip','Download '+key+' STEP','outline');
   e('Note').textContent=site()?'The 90 × 76 m proposal uses 6 m of the existing north reserve. Ownership, utilities, airport and propulsion test compatibility remain open.':r?'For spatial review only. Airlocks, load paths, service connections, pressure retention and evacuation still require engineering and physical trials.':'Samples are separated for inspection. Check mass, restraints and interfaces with the carrier.';
   if(site())return renderReport(zones[zone][0],zones[zone][3],[['Proposed pad','90 × 76 m'],['Mission Control','48 m²'],['Rover range','13,200 m²'],['Terrain yard','3,000 m²']],'The site download provides the surroundings. Load LR2 at the same origin.');
   if(!r)return renderReport(key==='PACK'?'Transport study':'Individual modules','Reference cylinder, vertical hub and airlock from left to right.',key==='PACK'?[['R package','Ø4.50 × 8.80 m'],['Hub package','Ø4.50 × 5.79 m'],['Lock package','Ø4.20 × 5.79 m'],['Adapter datum','0.40 m']]:[['R cylinder','Ø4.30 × 8.50 m'],['Hub','Ø4.30 × 5.49 m'],['Lock','Ø4.00 × 5.49 m'],['Deck height','1.531 m']],'The connecting sections and ground equipment require separate packaging.');
   const all=lists[key].filter(t=>!level||t.level===level);
   const stamp=key+level;
   if(e('Select').dataset.stamp!==stamp){
      e('Select').innerHTML=all.map(b=>opt(b.tag,b.tag+' · '+b.use)).join('');
      e('Select').dataset.stamp=stamp;
   }
   e('Select').value=focus;
   if(r.g)return renderReport(r.use,r.ov?'Two overlapping shells. The slider removes the interior fit-out before retraction.':'Side ports belong on a fixed section. The flat deck runs inside the circular shell.',[['Section',r.tag],[demo?'Extended span':'Span',r.len.toFixed(2)+' m'],['Side ports',r.p],['Rack units',demo&&stroke<1?'Removed':r.n]],'All lower passages reserve '+data.area.toFixed(2)+' m² of shelf area. Crop yield is unverified.');
   const pair=focus==='HUB'?'Side doors and secured top and bottom provisions.':focus==='AL'?'A faces the gallery and B faces the parked rover.':'Both ends accept a connection. '+(focus.startsWith('F')?'The rack aisle is 2.00 m wide.':'Keep both approaches clear.');
   renderReport(r.use,pair,walk()?[['Level',lv],['Eye height','1.58 m'],['Transfer','S1 or S2']]:[['Primary positions',model().bays.length+2],['Passage sections',data.links],['Telescoping',data.tel],['Plan allowance',model().stats.width.toFixed(2)+' × '+model().stats.depth.toFixed(2)+' m']],walk()?'Change floor jumps to the nearest stair entry.':split?'Upper level raised by 6.5 m for inspection.':'Gold highlights the selected cylinder. Racks occupy lower links and dry storage uses upper links.');
 }

 function map(){
   const s=model(),[x,y]=target;
   const lines=s.lines[lv-1].map(([[a,b],[c,d]])=>'<path d="M'+a+' '+(-b)+'L'+c+' '+(-d)+'" stroke="#8baec0" stroke-width="3.80"/>').join('');
   const bays=s.bays.filter(b=>b.level===lv).map(b=>'<rect x="'+b.box[0]+'" y="'+(-b.box[1]-8.5)+'" width="4.30" height="8.50" fill="'+(b.tag===focus?'#ffbc45':b.tag.startsWith('F')?'#8cd1b9':'#d9e4eb')+'"/>').join('');
   e('Map').innerHTML='<svg viewBox="-29 -34 63 68" aria-label="Position on floor '+lv+'">'+lines+bays+(lv===1?'<circle r="2.15" fill="#e1e5ee"/><rect x="25.4" y="-2" width="5.49" height="4" fill="#eda675"/>':'')+'<path d="M0 -2.2 L1.2 1.4L0 .9L-1.2 1.4Z" transform="translate('+x+' '+(-y)+') rotate('+(-yaw*180/Math.PI)+')" fill="#ff634f" stroke="#152d3f" stroke-width=".42"/></svg>';
 }
 function paint(fast=false){
    if(removed||!mesh)return;
    const cw=canvas.clientWidth,ch=canvas.clientHeight;
    if(!cw||!ch)return;
    const factor=Math.min(fast?.81:Math.min(1.6,window.devicePixelRatio||1.2),(fast?790:1470)/cw);
    const w=Math.round(cw*factor),h=Math.round(ch*factor);
    if(canvas.width!==w||canvas.height!==h){canvas.width=temp.width=w;canvas.height=temp.height=h}
    const scale=walk()?w*.72:Math.min(w,h*1.36)*zoom/span;
    const pic=draw(mesh,{target,yaw,pitch,scale,walk:walk(),fast},w,h);
    const callouts=[];
    hit=(x,y)=>callouts.find(q=>Math.abs(q.x-x)<=q.half&&Math.abs(q.y-y)<=12*factor)?.k||pic.hit(x,y);
    buf.putImageData(new ImageData(pic.image,w,h),0,0);
    ctx.clearRect(0,0,w,h);
    if(walk()){
       ctx.fillStyle='#1d3548';ctx.fillRect(0,0,w,h);ctx.drawImage(temp,0,0);map();
       e('Coord').textContent=target.slice(0,2).map(v=>v.toFixed(1)).join(', ')+' m';return;
    }
    const grid=site()?25:!model()||mode==='detail'?1:5;
    ctx.strokeStyle='#a4cdd51d';ctx.beginPath();
    for(let i=-30;i<=30;i++)for(const j of [0,1]){
       const a=i*grid,t=30*grid;
       ctx.moveTo(...pic.xy(j?a:-t,j?-t:a));ctx.lineTo(...pic.xy(j?a:t,j?t:a));
    }
    ctx.stroke();
    ctx.save();ctx.shadowColor='#071322b0';ctx.shadowOffsetY=6*factor;ctx.shadowBlur=fast?0:14*factor;
    ctx.drawImage(temp,0,0);ctx.restore();
    if(site()&&zone==='ALL'&&zoom<1.25){
       ctx.font='600 '+Math.round((cw<620?10:12)*factor)+'px Inter, sans-serif';ctx.textAlign='center';
       for(const [k,lab]of [['H','Habitat'],['MC','Control'],['Y','Yard'],['PV1','PV 1'],['PV2','PV 2'],['RV','Rover range']]){
          const [x,y]=pic.xy(...zones[k][1]),len=ctx.measureText(lab).width+factor*12;
          const yy=y+(k==='MC'?22:k==='Y'?-18:0)*factor;
          callouts.push({x,y:yy,half:len/2,k});
          ctx.fillStyle='#0e243adb';ctx.fillRect(x-len/2,yy-10*factor,len,20*factor);
          ctx.fillStyle='#ffe4a1';ctx.fillText(lab,x,yy+4*factor);
       }
    }
    e('Coord').textContent='Grid '+grid+' m   /   '+Math.round(zoom*100)+'%';
 }
 function refresh(){
    if(!frame)frame=requestAnimationFrame(()=>{frame=0;paint(true)});
    clearTimeout(timer);timer=setTimeout(()=>paint(),175);
 }
 function build(recenter=true){
    if(recenter){stroke=1;e('Stroke').value=100;reset()}
    mesh=HabitatCAD.geometry(key,{mode:split?'split':mode,level,focus,lv,cut,stroke});
    report();paint();
 }
 function select(t){
    focus=t;lv=room().level;if(mode!=='orbit')level=0;build(mode!=='orbit');
 }
 for(const k in modes)e(k).onclick=()=>{
   key=k;zone='ALL';e('Zone').value=zone;level=0;split=cut=false;mode='orbit';
   if(model()&&!room())focus=k==='LR1'?'F-A7':'F-C1';
   build();
 };
 for(const m of ['orbit','walk','detail'])e(m).onclick=()=>{
   mode=m;split=false;level=0;cut=m==='detail';build();if(walk())canvas.focus({preventScroll:true});
 };
 e('Zone').onchange=()=>{zone=e('Zone').value;reset();report();paint()};
 e('Select').onchange=()=>select(e('Select').value);
 e('Level').onchange=()=>{level=+e('Level').value;split=false;if(level&&room().level!==level)focus=level===1?'F-A7':'U-A3';build()};
 e('Stroke').oninput=()=>{stroke=+e('Stroke').value/100;cut=false;build(false)};
 for(const [id,cond] of [['Farm',b=>b.g&&b.level===1&&b.n>0&&!b.ov],['Slide',b=>b.g==='SLIDE720'&&b.level===1]]){
   e(id).onclick=()=>{mode='detail';split=false;level=0;cut=id==='Farm';select(lists[key].find(cond).tag)};
 }
 e('Cut').onclick=()=>{cut=!cut;build(false)};
 e('Split').onclick=()=>{split=!split;build()};
 e('Reset').onclick=()=>build();
 function zoomBy(v){zoom=Math.max(.55,Math.min(5.8,zoom*v));refresh()}
 e('Plus').onclick=()=>zoomBy(1.25);e('Minus').onclick=()=>zoomBy(.8);
 function turn(t){yaw+=t;refresh()}
 function advance(n,o=0){
   HabitatCAD.move(model(),lv,target,yaw+o,n);
   const r=lists[key].find(b=>b.level===lv&&!b.g&&Math.abs(b.mid[0]-target[0])<(b.tag==='AL'?2.74:1.72)&&Math.abs(b.mid[1]-target[1])<(['AL','HUB'].includes(b.tag)?1.98:4.25));
   if(r&&focus!==r.tag){focus=r.tag;report()}
   e('Label').textContent=key+'  /  L'+lv+' · '+(r?r.tag:'Connecting passage');refresh();
 }
 e('Stair').onclick=()=>{
   const [a,b]=model().landings.map(t=>t[0]);
   const p=Math.hypot(a[0]-target[0],a[1]-target[1])<=Math.hypot(b[0]-target[0],b[1]-target[1])?a:b;
   lv=3-lv;target=[...p,ASSEMBLY.z[lv-1]+1.58];yaw=p[0]<0?-Math.PI/2:Math.PI/2;pitch=.09;
   focus=p[0]<0?(lv===1?'C-A3':'U-A3'):(lv===1?'C-A6':'U-A6');
   build(false);e('Label').textContent=key+'  /  L'+lv+' · '+(p[0]<0?'S1':'S2')+' gallery';
 };
 for(const [id,action]of Object.entries({Left:()=>turn(.28),Right:()=>turn(-.28),Back:()=>advance(-.56),Fwd:()=>advance(.56)}))e(id).onclick=action;
 for(const k of ['A','B'])e(k).onclick=()=>{
   reset();const b=room();target[1]=b.mid[1];target[0]=b.mid[0]-(focus==='AL'?1:0);
   if(k==='A')yaw+=Math.PI;pitch=.06;paint();
 };
 canvas.onkeydown=ev=>{
   const keyName=ev.key.toLowerCase(),n=.36;
   const actions={arrowleft:()=>turn(.12),arrowright:()=>turn(-.12),arrowup:()=>walk()?advance(n):tilt(.07),arrowdown:()=>walk()?advance(-n):tilt(-.07),r:()=>build()};
   if(walk())Object.assign(actions,{w:()=>advance(n),s:()=>advance(-n),a:()=>advance(n,Math.PI/2),d:()=>advance(n,-Math.PI/2)});
   if(actions[keyName]){ev.preventDefault();actions[keyName]()}
 };
 function tilt(d){pitch=Math.max(walk()?-.98:.07,Math.min(1.51,pitch+d));refresh()}
 canvas.onpointerdown=ev=>{canvas.focus({preventScroll:true});canvas.setPointerCapture(ev.pointerId);drag={x:ev.clientX,y:ev.clientY,moved:0}};
 canvas.onpointermove=ev=>{
    if(!drag)return;
    const x=ev.clientX-drag.x,y=ev.clientY-drag.y;drag.x+=x;drag.y+=y;drag.moved+=Math.hypot(x,y);
    if(ev.shiftKey&&!walk()){
      const f=span/(zoom*canvas.clientWidth);
      target[0]-=(x*Math.cos(yaw)+y*Math.sin(yaw))*f;target[1]-=(x*Math.sin(yaw)-y*Math.cos(yaw))*f;refresh();
    }else{yaw-=x*.008;tilt(y*.007)}
 };
 canvas.onpointerup=ev=>{
   if(drag&&drag.moved<5&&!walk()&&hit){
      const r=canvas.getBoundingClientRect(),t=hit((ev.clientX-r.left)*canvas.width/r.width,(ev.clientY-r.top)*canvas.height/r.height);
      if(site()&&zones[t]){e('Zone').value=t;e('Zone').onchange()}
      else if(lists[key]?.some(b=>b.tag===t))select(t);
   }
   drag=null;
 };
 canvas.onpointercancel=()=>drag=null;
 const resize=new ResizeObserver(()=>refresh());resize.observe(canvas);
 clean=()=>{removed=true;resize.disconnect();clearTimeout(timer);cancelAnimationFrame(frame);mesh=null};
 e('Plus').setAttribute('aria-label','Zoom in');e('Minus').setAttribute('aria-label','Zoom out');
 build();
}
