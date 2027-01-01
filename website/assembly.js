'use strict';
// Offline triangle rasterizer. Source solids and placements are shared with the STEP export.
// ZR1 and the original two-level mock-ups share the shell catalogue.
if(typeof ZUCROW_ONE!=='undefined'){
 ASSEMBLY.scenes.ZR1=ZUCROW_ONE.scene;
 ASSEMBLY.info.ZR1=ZUCROW_ONE.info;
 ASSEMBLY.links.push(...ZUCROW_ONE.links);
 Object.assign(ASSEMBLY.parts,ZUCROW_ONE.parts);
}
const HabitatCAD=(()=>{
 const boxFaces=[0,2,1,0,3,2,4,5,6,4,6,7,0,1,5,0,5,4,1,2,6,1,6,5,2,3,7,2,7,6,3,0,4,3,4,7];
 const signs=[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]];
 const outer=new Set('skin rib hub cap jacket neck sleeve join riser bulkhead'.split(' '));
 const siteOut=new Set([...outer,'step','apron','accent','band','door','trim']);
 const mix=(v,f)=>0xff000000|Math.min(255,(v&255)*f)<<16|Math.min(255,((v>>8)&255)*f)<<8|Math.min(255,(v>>16)*f);
 // Visual envelope only. Keep corridors open to the outside, including their landings.
 function relief(key,x,y,depth,cutouts=true){
   const one=key==='ZR1',pilot=key==='LR1',end=one?30.9:25.4;
   const exit=one?Math.abs(Math.abs(y)-16.75)<2.45:
     Math.abs(y-(x<0?16.75:-16.75))<2.45;
   if(cutouts&&((exit&&Math.abs(x)>end-.5)||(x>end-.6&&Math.abs(y)<2.6)))return 0;
   // Hatch access through the top of the vertical hub.
   if(cutouts&&Math.abs(x)<1.2&&Math.abs(y)<1.05)return 0;
   const low=pilot?-18.75:-31.25;
   const dx=Math.max(0,Math.abs(x)-end-depth*.45),dy=Math.max(0,y-31.25-depth*.45,low-y-depth*.45);
   const d=Math.hypot(dx,dy);
   const z=4.91+depth;
   const terrace=one?0:5.1*Math.max(0,Math.min(1,(25.7-Math.abs(y))/6.5));
   const slope=Math.min(1,d/(4.6+depth+.3*Math.cos(.6*x+.23*y)));
   const p=1-slope*slope*(3-2*slope);
   const ripple=.13+.055*Math.sin(.45*x+.27*y)+.04*Math.cos(.22*x-.62*y)+.021*Math.cos(1.2*y+.33*x);
   const hub=Math.min(1,Math.max(0,(4-Math.hypot(x,y))/1.8));
   return Math.max(0,p*(z+terrace+ripple+hub*1.2));
 }
 function berm(key,depth,material,out){
   const {v,idx,sh,ids,labels}=out;
   const tag=labels.push('H')-1,step=.5,cols=154,rows=152;
   const tint=({Earth:[158,126,87],Mars:[193,109,72],Moon:[156,161,173]})[material];
   const xs=i=>step*i-38.5,ys=j=>step*j-38;
   const live=(i,j)=>relief(key,xs(i)+.25,ys(j)+.25,depth)>0;
   function facet(a,b,c,scale){
      const x=v[b]-v[a],y=v[b+1]-v[a+1],z=v[b+2]-v[a+2],p=v[c]-v[a],q=v[c+1]-v[a+1],r=v[c+2]-v[a+2];
      const I=y*r-z*q,J=z*p-x*r,K=x*q-y*p,normal=Math.hypot(I,J,K);
      if(normal<1e-7)return;
      const f=scale*(.74+.35*(.78*K-.39*I-.5*J)/normal);
      const rgb=tint.map(n=>Math.min(255,Math.round(n*f)));
      idx.push(a,b,c);ids.push(tag);sh.push(0xff000000|rgb[2]<<16|rgb[1]<<8|rgb[0]);
   }
   for(let i=0;i<cols;i++)for(let j=0;j<rows;j++){
     if(!live(i,j))continue;
     const x=xs(i),y=ys(j),start=v.length;
     const grain=1+.014*Math.sin(81*i+193*j+i*j*.17)+.010*Math.cos(113*i+37*j+i*i*.31);
     for(const [dx,dy]of [[0,0],[step,0],[step,step],[0,step]]){
       // Cut whole cells, then sample one shared height at each rim vertex.
       // Adjacent walls must match even on steep slopes by the landings.
       v.push(x+dx,y+dy,relief(key,x+dx,y+dy,depth,false));
     }
     facet(start,start+3,start+6,grain);facet(start,start+6,start+9,grain);
     for(const [side,di,dj]of [[0,0,-1],[1,1,0],[2,0,1],[3,-1,0]]){
       if(live(i+di,j+dj))continue;
       const a=start+side*3,b=start+(side+1)%4*3,l=v.length;
       v.push(v[a],v[a+1],0,v[b],v[b+1],0);
       facet(a,l,l+3,grain*.85);facet(a,l+3,b,grain*.85);
     }
   }
 }
 function geometry(key,{catalog=null,mode='orbit',level=0,focus='',lv=1,cut=false,stroke=1,lunar=false,cover=0,material='Earth'}={}){
  const site=key==='ZC01',walk=mode==='walk',solo=mode==='detail',v=[],idx=[],sh=[],ids=[],labels=[''];
  const terrain=site?(typeof ZC_CURRENT==='undefined'?ZC_SITE:ZC_CURRENT):null;
  const rows=catalog?catalog.scene:site?[...terrain.scene,...(ASSEMBLY.scenes.ZR1||ASSEMBLY.scenes.LR2)]:ASSEMBLY.scenes[key];
  for(const [id,g,x,y,Z,yaw,f,roll] of rows){
   const landscape=g.startsWith('Z-'),tray=g.startsWith('TRAY'),slide=g.startsWith('SLIDE');
   const tag=tray?id.split('-').slice(0,3).join('-'):id;
   if(solo&&focus!==tag||walk&&f!==lv||!walk&&!solo&&level&&level!==f)continue;
   if(walk&&['SUPPORT','STACK','BASE','APRON','SHORT','TUNNEL','EXIT'].includes(g))continue;
   if(solo&&stroke<1&&tray)continue;
   if(site&&!landscape&&(['SUPPORT','STACK','BASE','SHORT','SERVICE','FARM','MYCO','ROOM','PAIR','FLEX'].includes(g)||tray))continue;
   const n=labels.push(site&&!landscape?'H':tag)-1,lib=catalog||(landscape?terrain:ASSEMBLY);
   const z=Z+(mode==='split'&&f===2?6.5:0);
   for(const [m,a,b,c,w,d,h] of lib.parts[g]){
    if(site&&!landscape&&!siteOut.has(m)&&!(g==='RFLEX'&&m==='rack'))continue;
    if(solo&&slide&&stroke<1&&!['jacket','sleeve','join','trim'].includes(m))continue;
    if(cut&&!walk&&(outer.has(m)||g==='RFLEX'&&m==='rack'||['duct','light','door'].includes(m)||slide&&m==='trim'))continue;
    if(walk&&m==='door'&&(catalog||g==='R'||g==='RFLEX'||g==='AL'&&b<2.5||g==='HUB'&&Math.abs(b)>1))continue;
    const delta=solo&&slide&&m==='sleeve'?(1-stroke)*(g==='SLIDE720'?3.4:.95):0;
    const at=v.length,tri=h===undefined?b:boxFaces;
    function vertex(i,j,k){
      if(roll)[j,k]=[-k,j];i-=delta;
      if(yaw===180){i=-i;j=-j}
      if(yaw===-90||yaw===270)[i,j]=[j,-i];
      if(yaw===90||yaw===-270)[i,j]=[-j,i];
      v.push(i+x,j+y,k+z);
    }
    if(h===undefined){for(let i=0;i<a.length;i+=3)vertex(a[i],a[i+1],a[i+2])}
    else for(const [i,j,k]of signs)vertex(a+i*w/2,b+j*d/2,c+k*h/2);
    let rgb=parseInt(lib.colors[m],16);
    if(site&&lunar&&['RV','Y'].includes(tag))rgb=({dune:0x9a9b9d,sand:0xb5b8bc,dust:0xd2d2d6,lip:0x747b81,rust:0x6e737c,clay:0xb7b9be,basalt:0x53565b,lane:0xbabfc2,light:0xececed})[m]??rgb;
    if(site&&!landscape&&m==='skin')rgb=tag[0]==='U'?0xb5cbdc:tag[0]==='F'?0xd1e7df:0xe5e9ec;
    if(!walk&&!site&&!solo&&focus===tag&&['skin','jacket','hub','sleeve','cap'].includes(m))rgb=0xffbd4b;
    if(!walk&&m==='rib')rgb=tag.startsWith('F-')?0x318b79:tag.startsWith('U')?0x7b79b7:0x497696;
    if(g==='R'&&!walk&&['ZR1','ZC01'].includes(key)&&Object.hasOwn(quarters9,tag)){
       if(m==='skin'&&(site||focus!==tag))rgb=0x9bd7dc;
       if(['rib','band'].includes(m))rgb=0x247785;
    }
    if(tag==='ECL-01'&&!walk&&m==='rib')rgb=0xd69443;
    if(catalog&&!walk){
       if(g.length===2&&g[0]==='R'&&m==='skin')rgb=({RW:0xaddfce,RE:0xaccfe8,RS:0xf0cf92,RC:0xc3ccd6})[g];
       if(g.length===2&&g[0]==='R'&&m==='rib')rgb=parseInt(catalog.colors['rim'+g[1]],16);
       if(m==='jacket'||m==='sleeve')rgb=id.startsWith('TN-')?0xe2a651:0xa6b7c7;
       if((g==='AL'||g==='TUNNEL')&&m==='skin')rgb=0xe69a78;
       if(focus===tag&&!solo&&['skin','jacket','cap','hub'].includes(m))rgb=0xffb83c;
    }
    if(g==='RFLEX'&&!walk){
       if(m==='skin'&&(site||focus!==tag))rgb=0xd6cced;
       if(['rib','rack'].includes(m))rgb=0x7c5daa;
    }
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
  if(cover&&!level&&mode==='orbit'&&!cut&&(site||['ZR1','LR1','LR2'].includes(key)))
    berm(site?'ZR1':key,cover,material,{v,idx,sh,ids,labels});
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
          if(d>(cam.far||48)&&e>(cam.far||48)&&f>(cam.far||48))continue;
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
    return {image,depth:cam.game?depth:undefined,hit:(x,y)=>scene.labels[pick[Math.floor(y)*W+Math.floor(x)]],
        xy:(x,y,z=0)=>[X+scale*((x-cx)*u+(y-cy)*t),Y-scale*(((y-cy)*u-(x-cx)*t)*b+(z-cz)*a)]};
  };
 }
 function free(s,lv,x,y){
   if(lv===1&&(Math.abs(x)<.34&&Math.abs(y)<4.25||Math.abs(y)<.34&&x>=s.j&&x<(s.lockCentre||28.145)+2.415))return true;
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
 return {geometry,renderer,free,move,relief};
})();

const quarters9=typeof ZUCROW_ONE==='undefined'?{}:ZUCROW_ONE.cabin?.crew||{};
function assemblyPage(){
 const root='primary-habitat/assembly/',pdf=root+'ASTRO-USA_Assembly_Review.pdf';
 const modes={ZR1:'Zucrow · 1 floor',ZC01:'Zucrow site',LR2:'Stacked',LR1:'Pilot',PACK:'Stowed',DEPLOY:'Deployed'};
 const pathFor=k=>k==='ZC01'?'primary-habitat/mockup/ASTRO-USA_ZC01_P02.zip':k==='ZR1'?'primary-habitat/materials/ASTRO-USA_ZR7_M23.zip':root+'ASTRO-USA_'+k+'_P01.zip';
 const zones={ALL:['Full site',[83,18,0],646,'Select a label or choose a zone. All 42 habitat positions share one floor. The 28.27-acre team outline is approximate.'],H:['One-story habitat',[6,0,2.6],108,'42 primary positions on one deck with four side landings. The nearest pad edge is 4.855 m away.'],MC:['Mission Control',[157,-16,1],30,'A detached 8 × 6 m building with an operations room, break room and restroom. See A-103.'],Y:['Crew Moon / Mars yard',[114,-10,2],96,'Proposed 50 × 60 m terrain area above PV2. The gantry represents a research envelope only.'],RV:['Rover Moon / Mars yard',[-14,119,1],188,'Vehicle-only terrain with a loop, crater rims, rough ground, corrugations and west staging. Review the route before any driving.'],PV1:['Solar field',[6,-113,0],226,'A 134 × 134 m allowance. Row spacing is illustrative. Sizing and winter output remain open.'],PV2:['Solar expansion',[156,-119,0],224,'The lighter field reserves 134 × 134 m. No generation credited.']};
 const btn=(id,t)=>'<button type="button" id="cd'+id+'">'+t+'</button>';
 const opt=(id,n)=>'<option value="'+id+'">'+esc(n)+'</option>';
 const keys=o=>Object.entries(o).map(([id,t])=>btn(id,t)).join('');
 const files=Object.keys(modes).map(k=>download(pathFor(k),k==='ZR1'?'Current M23 habitat STEP':modes[k]+' STEP')).join('');
 main.innerHTML='<div class="sheet cd">'+toolbar('Habitat assembly','',outside('primary-habitat/food/ASTRO-USA_Food.pdf','Zucrow drawings','outline')+'<a class="primary" href="#habitat/food/campus">Full farm CAD</a>','STAGES ZR1 P05  /  CORE STUDY')+
 '<div class="cdTabs mSix">'+keys(modes)+'</div><div class="cdGrid"><section class="cdView"><div class="cdTop"><b id="cdLabel"></b><div>'+keys({Minus:'−',Plus:'+',Reset:'Reset view'})+'</div></div>'+
 '<div class="cdFrame"><canvas id="cdCanvas" tabindex="0" aria-label="Interactive habitat model. Drag to look. Focus the model to walk with WASD."></canvas><div id="cdMap"></div></div><div class="cdFoot"><span id="cdHint"></span><span id="cdCoord"></span></div></section>'+
 '<aside class="cdRight"><div class="overline">Inspect the model</div><div id="cdViews" class="cdLine">'+keys({orbit:'Orbit',detail:'Isolate',walk:'Walk inside'})+'</div>'+
 '<label id="cdMenu">Module or link<select id="cdSelect"></select></label><label id="cdSite">Explore the site<select id="cdZone">'+Object.keys(zones).map(k=>opt(k,zones[k][0])).join('')+'</select></label>'+
 '<div id="cdSurface" class="cdLine">'+keys({Mars:'Mars terrain',Moon:'Moon terrain'})+'</div>'+
 '<div id="cdFlex"><div class="overline">Crew quarters · 2 per bay</div><div class="cdLine sleep9">'+keys({Q1:'U-A3',Q2:'U-A4',Q3:'CQ-03'})+'</div><div class="overline">Backup · food release</div><div class="cdLine">'+keys({Backup:'ECL-01',FX3:'PK-01'})+'</div><span id="cdFlexNote">All primary rooms have assigned functions.</span></div>'+
 '<div id="cdCover"><div class="overline">Soil / regolith</div><div class="cdLine">'+keys({Bare:'Exposed',Thin:'12 in',Deep:'3 ft'})+'</div><label id="cdSoil">Cover appearance<select id="cdMaterial"><option>Earth</option><option>Moon</option><option>Mars</option></select></label><div class="cdLine" id="cdKey">'+btn('Access','Access labels')+'</div><p id="cdCaption" aria-live="polite"></p></div>'+
 '<div id="cdOptions" class="cdLine">'+keys({Cut:'Cutaway',Split:'Separate levels'})+'<select id="cdLevel" aria-label="Visible level"><option value="0">Both levels</option><option value="1">Lower level</option><option value="2">Upper level</option></select></div>'+
 '<div id="cdShort" class="cdLine">'+keys({Farm:'Farm link',Slide:'Telescope'})+'</div>'+
 '<label id="cdReach">Shell extension <output id="cdTravel"></output><input id="cdStroke" aria-label="Telescoping shell extension" type="range" min="0" max="100" value="100"></label>'+
 '<div id="cdPad"><div class="cdLine">'+keys({Left:'Turn left',Fwd:'Forward',Right:'Turn right',Back:'Back'})+'</div><div class="cdLine">'+keys({A:'Face A',B:'Face B',Stair:'Change floor'})+'</div></div>'+
 '<div id="cdReport" aria-live="polite"></div><div id="cdActions"></div></aside></div>'+
 '<div class="cdNote"><b>Spatial study</b> <span id="cdNote"></span></div>'+
 '<div class="cdInfo"><section class="paper"><h2>Working passages</h2><a class="textlink" href="#control/views">Interior cameras from CAD →</a><p>Round shells enclose a flat deck. Select <b>Farm link</b> to inspect a growing rack. Select <b>Telescope</b> to retract the sleeve without equipment. Zucrow uses one level. The stacked alternative has a separate upper storage level. Junctions stay clear.</p>'+
 '<p>U-A3, U-A4 and CQ-03 sleep two each. ECL-01 holds backup services. PK-01 receives food for inspection. Galleries accommodate 135 displaced dry units. Verify temporary storage before moving a sleeve. <a class="textlink" href="#habitat/farm">Review farm and air loads →</a> Port loads, dust, sealing, deployment, heat loss and pressure survival still need testing. The interior view assumes open doors and skips vertical travel.</p>'+
 '<div class="subnav"><a class="textlink" href="#habitat/assembly/zucrow">Site plan →</a><a class="textlink" href="#control/crew/lights">Crew lighting →</a><a class="textlink" href="#control/instruments">Instrument map →</a><a class="textlink" href="#habitat/mockup/cover">Cover studies →</a><a class="textlink" href="#mission/layout">Stacked routes →</a><a class="textlink" href="#mission/launch">Shipping study →</a><a class="textlink" href="#control/walk/H">Concept panoramas →</a></div></section>'+
 '<section class="paper"><h2>Assembly files</h2><p>Extract STEP files in millimetres. This earlier layout remains available for comparison. Use the M23 site and habitat together for current work. The stacked reference uses LR2. The drawing archive uses metres.</p><div class="subnav">'+files+download('primary-habitat/food/ASTRO-USA_BAY_P03.zip','Two-person detail STEP')+download('primary-habitat/food/ZR1-P05-routes.csv','Zucrow exit paths')+outside(pdf,'Stacked drawings','outline')+download('primary-habitat/food/Stage11-Review.zip','Zucrow DXFs and schedules')+download(root+'Assembly-drawings.zip','Stacked DXFs')+download('primary-habitat/food/ZR1-P05-Link-modules.csv','Zucrow links')+download('primary-habitat/food/ZR1-P05-Link-furnishings.csv','Zucrow racks')+download(root+'Link-modules.csv','Stacked links')+download(root+'Link-furnishings.csv','Stacked racks')+'</div></section></div></div>';
 const e=id=>el('cd'+id),canvas=e('Canvas'),ctx=canvas.getContext('2d'),temp=document.createElement('canvas'),buf=temp.getContext('2d'),draw=HabitatCAD.renderer();
 let lunar=false,access=true,cover=location.hash.endsWith('/cover')?.9144:0,material='Earth';
 let key=location.hash.endsWith('/zucrow')||location.hash.endsWith('/rover')?'ZC01':location.hash.endsWith('/stacked')?'LR2':'ZR1',mode='#control/cad'===location.hash||location.hash.endsWith('/walk')?'walk':'orbit',focus=location.hash.endsWith('/flex')?'PK-01':'F-C1',zone=location.hash.endsWith('/rover')?'RV':'ALL',lv=1,level=0,cut=false,split=false,stroke=1;
 let yaw,pitch,zoom,span,target,mesh,hit,drag,frame,timer,removed=false;
 const lists={};
 for(const k of ['LR1','LR2','ZR1']){
   const links=ASSEMBLY.links.filter(r=>r[0]===k).map(([,tag,level,g,use,x,y,z,a,len,nest,ov,p,n])=>({tag,level,g,use,mid:[x,y],len,nest,ov,p,n,ang:a===-90?Math.PI:-Math.PI/2}));
   lists[k]=[...(k==="ZR1"?ZUCROW_ONE.layout:LAYOUTS.cases[k]).bays,{tag:'HUB',level:1,mid:[0,0],use:'Vertical hub'},{tag:'AL',level:1,mid:[k==='ZR1'?33.645:28.145,0],use:'Two-zone airlock'},...links];
 }
 const room=()=>lists[key]?.find(v=>v.tag===focus),walk=()=>mode==='walk',site=()=>key==='ZC01',model=()=>key==='ZR1'?ZUCROW_ONE.layout:LAYOUTS.cases[key];
 function reset(){
    zoom=1;yaw=-.56;pitch=.71;target=key==='LR1'?[5,5,4]:[5,0,4];span=key==='LR1'?86:key==='ZR1'?105:94;
    if(key==='ZR1'){target=[2,0,2.65];yaw=.96;pitch=.56;span=114}
    if(site()&&zone==='H'){target=[2,0,2.65];yaw=.96;pitch=.56;span=114;return}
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
   e('Flex').hidden=key!=='ZR1'&&!(site()&&zone==='H');
   const sleeper=key==='ZR1'&&Object.hasOwn(quarters9,focus);
   Object.keys(quarters9).forEach((t,j)=>e('Q'+(j+1)).setAttribute('aria-pressed',String(sleeper&&focus===t)));
   e('FX3').setAttribute('aria-pressed',String(focus==='PK-01'));
   e('Backup').setAttribute('aria-pressed',String(focus==='ECL-01'));
   e('Cover').hidden=!site()&&!r;
   for(const [label,n]of [['Bare',0],['Thin',.3048],['Deep',.9144]]) e(label).setAttribute('aria-pressed',String(n===cover));
   e('Soil').hidden=!cover;e('Material').value=material;
   e('Key').hidden=!cover||!((site()&&zone==='H')||(key==='ZR1'&&mode==='orbit'&&!cut));
   e('Access').setAttribute('aria-pressed',String(access));
   e('Caption').textContent=!cover?'':(!site()&&(mode!=='orbit'||split||level||cut))?'Hidden for inspection. Return to Orbit for cover.':(cover===.3048?'304.8':'914.4')+' mm nominal cover. Exits, hub hatch and rover approach stay open. Visual only.';
   e('Options').hidden=!r||walk();e('Site').hidden=!site();e('Reach').hidden=!demo;
   e('Pad').hidden=e('Map').hidden=!walk();e('Plus').hidden=e('Minus').hidden=walk();
   e('Level').value=level;e('Level').hidden=e('Split').hidden=mode!=='orbit'||key==='ZR1';
   e('Stair').hidden=key==='ZR1';e('Surface').hidden=!site();e('Zone').value=zone;
   e('Moon').setAttribute('aria-pressed',String(lunar));e('Mars').setAttribute('aria-pressed',String(!lunar));
   e('Split').disabled=!!level;e('Cut').disabled=stroke<1;
   e('Cut').setAttribute('aria-pressed',String(cut));e('Split').setAttribute('aria-pressed',String(split));
   if(demo)e('Travel').textContent=(r.nest+stroke*(r.len-r.nest)).toFixed(2)+' m';
   e('Label').textContent=key+'  /  '+(site()?zones[zone][0]:!r?modes[key]:walk()?'L'+lv+' · '+focus:mode==='detail'?focus:split?'Exploded levels':level?'Level '+level:'Assembled');
   e('Hint').textContent=walk()?'WASD to walk · drag to look · arrows to turn':'Drag to orbit · Shift + drag to pan'+(site()?' · pick a zone':r?' · pick a bay':'');
   e('Actions').innerHTML=download(pathFor(key),key==='ZR1'?'Current M23 habitat STEP':'Download '+key+' STEP','outline');
   e('Note').textContent=site()?'The 90 × 76 m proposal uses 6 m of the existing north reserve. Ownership, utilities, airport and propulsion test compatibility remain open.':r?'For spatial review only. Airlocks, load paths, service connections, pressure retention and evacuation still require engineering and physical trials.':'Samples are separated for inspection. Check mass, restraints and interfaces with the carrier.';
   if(site())return renderReport(zones[zone][0],zones[zone][3],[['Proposed pad','90 × 76 m'],['Mission Control','48 m²'],['Rover yard','13,200 m²'],['Crew yard','3,000 m²']],'Terrain colours are illustrative. The P02 site belongs to the earlier ZR1 study. Neither yard is cleared for use.');
   if(!r)return renderReport(key==='PACK'?'Transport study':'Individual modules','Reference cylinder, vertical hub and airlock from left to right.',key==='PACK'?[['R package','Ø4.50 × 8.80 m'],['Hub package','Ø4.50 × 5.79 m'],['Lock package','Ø4.20 × 5.79 m'],['Adapter datum','0.40 m']]:[['R cylinder','Ø4.30 × 8.50 m'],['Hub','Ø4.30 × 5.49 m'],['Lock','Ø4.00 × 5.49 m'],['Deck height','1.531 m']],'The connecting sections and ground equipment require separate packaging.');
   const all=lists[key].filter(t=>!level||t.level===level);
   const stamp=key+level;
   if(e('Select').dataset.stamp!==stamp){
      e('Select').innerHTML=all.map(b=>opt(b.tag,b.tag+' · '+b.use)).join('');
      e('Select').dataset.stamp=stamp;
   }
   e('Select').value=focus;
   if(sleeper)return renderReport(focus+' · Crew quarters','Two opposite berths, privacy tracks, lockers, worktop and a framed display. No camera.',[['Crew',quarters9[focus].join(' & ')],['Mattresses','2.04 × 0.73 m'],['Aisle at pulls','1.56 m'],['End doors','A and B']], 'Use Isolate to inspect the fit. The crew can blank the display independently.');
   if(focus==='ECL-01')return renderReport('ECL-01 · Independent backup','Six service envelopes reserved for full loss of biological support.',[['Crew',6],['CO₂ removal','7.176 kg/day'],['O₂ supply','5.658 kg/day'],['Margin','15% on metabolism']],'Design targets only. Separate power, gas handling, cooling, distribution and reserves need verification.');
   if(r.g)return renderReport(r.use,r.ov?'Two overlapping shells. The slider removes the interior fit-out before retraction.':'Side ports belong on a fixed section. The flat deck runs inside the circular shell.',[['Section',r.tag],[demo?'Extended span':'Span',r.len.toFixed(2)+' m'],['Side ports',r.p],['Rack units',demo&&stroke<1?'Removed':r.n]],key==='ZR1'?'135 storage positions and 35 conditional growing positions. No tower credit in the base plan.':'All lower passages reserve '+data.area.toFixed(2)+' m² of shelf area. Crop yield is unverified.');
   const pair=focus==='HUB'?'Side doors and secured top and bottom provisions.':focus==='AL'?'A faces the gallery and B faces the parked rover.':'Both ends accept a connection. '+(focus.startsWith('F-')?key==='ZR1'?'Ten towers flank a 1.60 m aisle across 20 crop trays.':'The rack aisle is 2.00 m wide.':'Keep both approaches clear.');
   renderReport(r.use,pair,walk()?[['Level',lv],['Eye height','1.58 m'],['Transfer',key==='ZR1'?'Single floor':'S1 or S2']]:[['Primary positions',model().bays.length+2],['Passage sections',data.links],['Telescoping',data.tel],['Plan allowance',model().stats.width.toFixed(2)+' × '+model().stats.depth.toFixed(2)+' m']],key==='ZR1'?'Teal marks crew quarters, amber marks ECL-01 and violet marks PK-01. Exit paths stop at the four proposed landings.':walk()?'Change floor jumps to the nearest stair entry.':split?'Upper level raised by 6.5 m for inspection.':'Gold highlights the selected cylinder. Racks occupy lower links and dry storage uses upper links.');
 }

 function map(){
   const s=model(),[x,y]=target;
   const lines=s.lines[lv-1].map(([[a,b],[c,d]])=>'<path d="M'+a+' '+(-b)+'L'+c+' '+(-d)+'" stroke="#8baec0" stroke-width="3.80"/>').join('');
   const bays=s.bays.filter(b=>b.level===lv).map(b=>'<rect x="'+b.box[0]+'" y="'+(-b.box[1]-8.5)+'" width="4.30" height="8.50" fill="'+(b.tag===focus?'#ffbc45':key==='ZR1'&&Object.hasOwn(quarters9,b.tag)?'#85deea':b.tag==='PK-01'?'#c2a5ed':b.tag.startsWith('F-')?'#8cd1b9':'#d9e4eb')+'"/>').join('');
   e('Map').innerHTML='<svg viewBox="-37 -35 79 70" aria-label="Position on floor '+lv+'">'+lines+bays+(lv===1?'<circle r="2.15" fill="#e1e5ee"/><rect x="'+(key==='ZR1'?30.9:25.4)+'" y="-2" width="5.49" height="4" fill="#eda675"/>':'')+'<path d="M0 -2.2 L1.2 1.4L0 .9L-1.2 1.4Z" transform="translate('+x+' '+(-y)+') rotate('+(-yaw*180/Math.PI)+')" fill="#ff634f" stroke="#152d3f" stroke-width=".42"/></svg>';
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
    if(!cover&&!cut&&mode==='orbit'&&(key==='ZR1'||site()&&zone==='H')){
       ctx.font='600 '+Math.round(12*factor)+'px Inter, sans-serif';ctx.textAlign='center';
       for(const b of ZUCROW_ONE.layout.bays.filter(t=>t.tag==='ECL-01'||t.tag==='PK-01'||Object.hasOwn(quarters9,t.tag))){
          const [x,y]=pic.xy(...b.mid,5.3),w=49*factor;
          ctx.fillStyle=b.tag===focus&&!site()?'#ffbe49':Object.hasOwn(quarters9,b.tag)?'#096573':b.tag==='ECL-01'?'#955812':'#57457e';ctx.fillRect(x-w/2,y-11*factor,w,22*factor);
          ctx.fillStyle=b.tag===focus&&!site()?'#132b41':'white';ctx.fillText(b.tag,x,y+4*factor);
          callouts.push({x,y,half:w/2,k:b.tag});
       }
    }
    if(access&&!e('Key').hidden){
       const markers=ZUCROW_ONE.layout.goals[0].map(([k,[x,y]])=>[k,x+Math.sign(x)*1.55,y,1.53]);
       markers.push(['Hub',0,0,6.09],[cw<470?'AL':'Airlock',35.9,0,2.6]);
       const f=factor*(cw<500?.82:1);
       ctx.font='600 '+Math.round(12*f)+'px Inter, sans-serif';ctx.textAlign='center';
       for(const [lab,u,v,z]of markers){
          const [x,y]=pic.xy(u,v,z),len=ctx.measureText(lab).width+14*f;
          const top=y<52*f?y+17*f:y-39*f;
          ctx.strokeStyle='#ffcf64';ctx.lineWidth=1.4*f;ctx.beginPath();
          ctx.moveTo(x,y);ctx.lineTo(x,top+11*f);ctx.stroke();
          ctx.fillStyle='#ffc14d';ctx.beginPath();ctx.arc(x,y,3.4*f,0,Math.PI*2);ctx.fill();
          ctx.fillStyle='#112c41ed';ctx.fillRect(x-len/2,top,len,22*f);
          ctx.fillStyle='#ffda8f';ctx.fillText(lab,x,top+15*f);
       }
    }
    if(site()&&zone==='ALL'&&zoom<1.25){
       ctx.font='600 '+Math.round((cw<620?10:12)*factor)+'px Inter, sans-serif';ctx.textAlign='center';
       for(const [k,lab]of [['H','Habitat'],['MC','Control'],['Y','Crew yard'],['PV1','PV 1'],['PV2','PV 2'],['RV','Rover yard']]){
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
    mesh=HabitatCAD.geometry(key,{mode:split?'split':mode,level,focus,lv,cut,stroke,lunar,cover,material});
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
 for(const title of ['Mars','Moon'])e(title).onclick=()=>{lunar=title==='Moon';material=title;build(false)};
 for(const [id,value]of [['Bare',0],['Thin',.3048],['Deep',.9144]])e(id).onclick=()=>{
    const fresh=mode!=='orbit'||split||!!level||cut;
    mode='orbit';split=cut=false;level=0;cover=value;build(fresh)
 };
 e('Access').onclick=()=>{access=!access;report();paint()};
 e('Material').onchange=()=>{material=e('Material').value;build(false)};
 e('Zone').onchange=()=>{zone=e('Zone').value;reset();report();paint()};
 Object.keys(quarters9).forEach((t,j)=>e('Q'+(j+1)).onclick=()=>{
    key='ZR1';level=0;split=false;cover=0;mode='detail';cut=true;focus=t;build();
 });
 e('FX3').onclick=()=>{
    key='ZR1';level=0;split=false;cover=0;mode='detail';cut=true;focus='PK-01';build();
 };
 e('Backup').onclick=()=>{key='ZR1';level=0;split=false;cover=0;mode='detail';cut=true;focus='ECL-01';build()};
 e('Select').onchange=()=>select(e('Select').value);
 e('Level').onchange=()=>{level=+e('Level').value;split=false;if(level&&room().level!==level)focus=level===1?'F-A7':'U-A3';build()};
 e('Stroke').oninput=()=>{stroke=+e('Stroke').value/100;cut=false;build(false)};
 for(const [id,cond] of [['Farm',b=>b.g&&b.level===1&&b.n>0&&!b.ov&&(key!=='ZR1'||ZUCROW_ONE.scene.some(([id,g])=>id.startsWith(b.tag+'-')&&g.startsWith('TRAYwet')))],['Slide',b=>b.g==='SLIDE720'&&b.level===1]]){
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
      if(site()&&Object.hasOwn(quarters9,t)){e('Q'+(Object.keys(quarters9).indexOf(t)+1)).click()}else if(site()&&t==='ECL-01'){e('Backup').click()}else if(site()&&t==='PK-01'){e('FX3').click()}else if(site()&&zones[t]){e('Zone').value=t;e('Zone').onchange()}
      else if(lists[key]?.some(b=>b.tag===t))select(t);
   }
   drag=null;
 };
 canvas.onpointercancel=()=>drag=null;
 if(location.hash.endsWith('/food')){focus='F-A1';mode='detail';cut=true}
 if(location.hash.startsWith('#habitat/assembly/bay/')&&ZUCROW_ONE.layout.bays.some(b=>b.tag===location.hash.split('/')[3])){focus=location.hash.split('/')[3];mode='detail';cut=true}
 if(location.hash.endsWith('/backup')){focus='ECL-01';mode='detail';cut=true}
 if(location.hash.includes('/quarters')){
    const tag=location.hash.split('/')[3];
    focus=Object.hasOwn(quarters9,tag)?tag:'CQ-03';mode='detail';cut=true;
 }
 const resize=new ResizeObserver(()=>refresh());resize.observe(canvas);
 clean=()=>{removed=true;resize.disconnect();clearTimeout(timer);cancelAnimationFrame(frame);mesh=null};
 e('Plus').setAttribute('aria-label','Zoom in');e('Minus').setAttribute('aria-label','Zoom out');
 build();
}
