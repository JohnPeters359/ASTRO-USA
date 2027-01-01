'use strict';
// Hub-relative metres. Heading is clockwise from study north. State is local to one visit.
const Motion29=(()=>{
 const g=HANDOVER27,R=RADIAL12,C=Control23,t=g.track,pi=Math.PI,TAU=2*pi;
 const clamp=(v,l,h)=>Math.min(h,Math.max(l,v)),wrap=a=>Math.atan2(Math.sin(a),Math.cos(a));
 const near=(p,x,y)=>Math.hypot(p.x-x,p.y-y),dist=(x,y,a,b,u,v)=>Math.hypot(x-clamp(x,Math.min(a,u),Math.max(a,u)),y-clamp(y,Math.min(b,v),Math.max(b,v)));
 const at=(x,y,a,b,u,v,r=.255)=>dist(x,y,a,b,u,v)<r;
 const inPoly=(ring,x,y,r=0)=>{
   let ok=false;
   for(let j=ring.length-1,i=0;i<ring.length;j=i++){
     const [a,b]=ring[j],[u,v]=ring[i],s=u-a,l=v-b;
     if((b>y)!==(v>y)&&x<a+s*(y-b)/l)ok=!ok;
     const q=clamp(((x-a)*s+(y-b)*l)/(s*s+l*l||1),0,1);
     if((x-a-q*s)**2+(y-b-q*l)**2<r*r)return false;
   }
   return ok;
 };
 const bounds=p=>[0,1,2].flatMap(i=>{let a=p.filter((_,j)=>j%3===i);return [Math.min(...a),Math.max(...a)]});
 const earthworks=['Z-Y','Z-RV'].flatMap(zone=>LAND12.parts[zone].filter(([tag])=>['dust','rust','clay','basalt'].includes(tag)).map(part=>{
    const [,x,y,z,w,d,h]=part;
    const [a,u,b,v,,top]=part.length===3?bounds(x):[x-w/2,x+w/2,y-d/2,y+d/2,0,z+h/2];
    return [(a+u)/2,(b+v)/2,(u-a)/2,(v-b)/2,top];
 }));
 const doors=C.entries.map(([name,x,y,w,h],i)=>({id:['front','wc','break'][i],name:['Mission Control','restroom','break room'][i],x:x+w/2+147,y:y+h/2-46,w,h,z:.03,zone:'ground'}));
 const hatch=(id,name,x,y,side=false)=>({id,name,x,y,w:side?.08:1.2,h:side?1.2:.08,z:1.5308,zone:'deck'});
 doors.push(hatch('inner','habitat lock',0,38.835),hatch('transfer','transfer chamber',0,41.495),hatch('dock','rover connector',0,44.15),hatch('eva','EVA ramp',2.14,42.86,true));
 const outsideRows=g.sweeps.filter(([k])=>k.startsWith('PV'));
 const yard=LAND12.parts['Z-Y'].filter(r=>r[0]==='metal');
 const deckPaths=R.links.filter(r=>r[1]<51&&r[3]<51);
 // Index centerlines by 4 m squares so a walking step examines just its nearby segments.
 const grid=new Map(),cell=(x,y)=>x+256*y;
 for(const row of R.links){
   const [a,b,u,v]=row;
   for(let x=Math.floor((Math.min(a,u)-.38)/4);x<=Math.floor((Math.max(a,u)+.38)/4);x++)
   for(let y=Math.floor((Math.min(b,v)-.38)/4);y<=Math.floor((Math.max(b,v)+.38)/4);y++){
     const k=cell(x,y);
     if(!grid.has(k))grid.set(k,[]);
     grid.get(k).push(row);
   }
 }
 const aisle=g.bays.map(([tag,x,y,w,h])=>[x-w/2,y-h/2,x+w/2,y+h/2]);
 const roomName=b=>MATERIAL23.names[b.tag]||b.name;
 const worldZ=d=>d?Terrain13.skin(d).z:0;
 const rampZ=x=>1.5308*(1-[5.05,14.25,23.45].reduce((n,k)=>n+clamp((x-k)/7.2,0,1)/3,0));
 const dial=(x,y)=>Math.hypot(x-t.x,Math.max(0,Math.abs(y-t.y)-t.straight/2));
 const lane=(x,y)=>Math.abs(dial(x,y)-t.r)<=t.width/2+1e-7||Math.abs(x)<=2.75&&y>=48&&y<=91;
 const xy=(b,l,f)=>[b.x+l*Math.cos(b.a)+f*Math.sin(b.a),b.y-l*Math.sin(b.a)+f*Math.cos(b.a)];
 // The collision envelope includes all four wheels and the 4.9 m body. Subdivide at the lane merge.
 function onRoad(b){
   if(b.x < -68||b.x>10||b.y<50.45||b.y>173)return false;
   const c=Math.cos(b.a),s=Math.sin(b.a);
   for(let i=0;i<=12;i++){
     const f=-2.45+4.90*i/12;
     for(let j=0;j<=10;j++){
       const l=-1.98+3.96*j/10;
       if(!lane(b.x+l*c+f*s,b.y-l*s+f*c))return false;
     }
   }
   return true;
 }
 // XY buckets contain the actual sloping triangles used to draw the cover.
 // Faces with no plan area are retaining walls, never a walkable floor.
 const terrainCache=new Map(),upper=g.sweeps.filter(([k])=>!k.startsWith('PV'));
 const bucket=(x,y)=>Math.floor(x/4)+256*Math.floor(y/4);
 function terrain(depth){
   if(terrainCache.has(depth))return terrainCache.get(depth);
   const bins=new Map();
   for(const [,v,idx] of Terrain13.skin(depth).parts){
     for(let j=0;j<idx.length;j+=3){
       const i=3*idx[j],u=3*idx[j+1],w=3*idx[j+2];
       const x=v[i],y=v[i+1],z=v[i+2],a=v[u]-x,b=v[u+1]-y,c=v[w]-x,d=v[w+1]-y;
       const det=a*d-b*c;
       if(Math.abs(det)<1e-9)continue;
       const tri=[x,y,z,d/det,-c/det,-b/det,a/det,v[u+2]-z,v[w+2]-z];
       for(let k=Math.floor(Math.min(x,v[u],v[w])/4);k<=Math.floor(Math.max(x,v[u],v[w])/4);k++)
       for(let l=Math.floor(Math.min(y,v[u+1],v[w+1])/4);l<=Math.floor(Math.max(y,v[u+1],v[w+1])/4);l++){
         const key=k+l*256;
         if(!bins.has(key))bins.set(key,[]);
         bins.get(key).push(tri);
       }
     }
   }
   terrainCache.set(depth,bins);return bins;
 }
 function surface(x,y,depth){
   if(!depth||Math.abs(x)>75||y>51||y< -74)return 0;
   const bin=terrain(depth).get(bucket(x,y));
   if(!bin)return 0;
   let h=0;
   for(const [a,b,z,l,m,n,r,g,k] of bin){
     const u=(x-a)*l+(y-b)*m,v=(x-a)*n+(y-b)*r;
     if(u>=-1e-7&&v>=-1e-7&&u+v<=1.0000001)h=Math.max(h,z+u*g+v*k);
   }
   return h;
 }
 function roofClear(s,x,y){
    if(!surface(x,y,s.depth)||footOnRover(s,x,y))return false;
    if(AIR14.stacks.some(([,a,b])=>Math.max(Math.abs(x-a),Math.abs(y-b))<.9))return false;
    return !upper.some(([,a,b,u,v])=>x>a-.42&&x<u+.42&&y>b-.42&&y<v+.42);
 }
 function leap(s){
   const p=s.player;
   if(s.drive||s.seat||p.air!=null)return false;
   p.air=height(p,s.depth);
   // Shorter hops under the pressure shell keep the eye below the ceiling.
   p.vz=p.zone==='deck'&&p.y<51.5||inControl(p)?2.12:4.65;
   s.bump='';return true;
 }
 function inControl(p){return p.x>=147&&p.x<=155&&p.y>=-46&&p.y<=-40}
 function flight(s,dt){
   const p=s.player;
   if(p.air==null)return;
   p.air+=p.vz*dt-4.905*dt*dt;p.vz-=9.81*dt;
   if(p.air<=height(p,s.depth)){delete p.air;delete p.vz}
 }
 // Only physical obstacles constrain manual driving. Use the two world axes and
 // both rover axes to test the full rectangular footprint against equipment.
 const fixed=[];
 function obstacle(a,b,u,v,pad=0){
   fixed.push([(a+u)/2,(b+v)/2,Math.abs(u-a)/2+pad,Math.abs(v-b)/2+pad]);
 }
 for(const r of aisle)obstacle(...r,.15);
 for(const [a,b,u,v] of deckPaths){
   const dx=a===u?1.63:0,dy=b===v?1.63:0;
   obstacle(Math.min(a,u)-dx,Math.min(b,v)-dy,Math.max(a,u)+dx,Math.max(b,v)+dy,.07);
 }
 for(const [,a,b,u,v] of outsideRows)obstacle(a,b,u,v,.13);
 for(const [,x,y,,w,d] of yard)obstacle(x-w/2,y-d/2,x+w/2,y+d/2,.1);
 for(const [x,y,w,d] of earthworks)obstacle(x-w,y-d,x+w,y+d);
 obstacle(147,-46,155,-40,.26);obstacle(-2.65,38.75,2.65,44.24);
 obstacle(3.05,41.61,5.05,53.5);obstacle(5.05,51.5,32.65,53.5);
 const blocks=new Map();
 for(const rect of fixed){
    const [x,y,w,d]=rect;
    for(let a=Math.floor((x-w-3.3)/10);a<=Math.floor((x+w+3.3)/10);a++)
    for(let b=Math.floor((y-d-3.3)/10);b<=Math.floor((y+d+3.3)/10);b++){
       const k=a+256*b;
       if(!blocks.has(k))blocks.set(k,[]);
       blocks.get(k).push(rect);
    }
 }
 function driveClear(s,b){
   const {x,y,a}=b;
   if(!inPoly(g.trace,x,y,3.23))return false;
   if(s.depth&&Math.abs(x)<78&&y> -77&&y<54&&
     (inPoly(g.toe,x,y)||touchesBank(x,y)))return false;
   const u=Math.cos(a),v=Math.sin(a),l=Math.abs(u),m=Math.abs(v),w=1.98*l+2.45*m,d=1.98*m+2.45*l;
   const rows=blocks.get(Math.floor(x/10)+256*Math.floor(y/10));
   if(!rows)return true;
   for(const [cx,cy,h,k] of rows){
     const dx=cx-x,dy=cy-y;
     if(Math.abs(dx)>=w+h||Math.abs(dy)>=d+k)continue;
     if(Math.abs(dx*u-dy*v)<1.98+h*l+k*m&&Math.abs(dx*v+dy*u)<2.45+h*m+k*l)return false;
   }
   return true;
 }
 function touchesBank(x,y){
    const ring=g.toe;
    for(let i=0;i<ring.length;i++){
       const [a,b]=ring[i],[u,v]=ring[(i+1)%ring.length];
       const t=clamp(((x-a)*(u-a)+(y-b)*(v-b))/((u-a)**2+(v-b)**2||1),0,1);
       if((x-a-t*(u-a))**2+(y-b-t*(v-b))**2<10.24)return true;
    }
    return false;
 }
 function assistance(s){
   if(!s.drive||!s.assist&&!onRoad(s.rover))return false;
   s.assist=!s.assist;return true;
 }
 function freshRover(){return {x:0,y:50.55,a:0,v:0,park:true,steer:0,spin:0,dist:0,gates:0,laps:0,course:false}}
 function start(world='Earth',depth=0){
   const s={world,depth,player:{x:-5.65,y:56.38,a:2.395,tilt:.054,zone:'ground'},rover:freshRover(),open:new Set(),drive:false,assist:false,cam:'chase',look:0,tilt:0,seat:'',lastRoom:'HUB',hint:'',bump:'',clock:0};
   return s;
 }
 const blockedDoor=(s,x,y,z)=>doors.some(d=>z===d.zone&&!s.open.has(d.id)&&Math.abs(d.x-x)<d.w/2+.235&&Math.abs(d.y-y)<d.h/2+.235);
 function footOnRover(s,x,y,pad=.22){
   const b=s.rover,c=Math.cos(b.a),sn=Math.sin(b.a),dx=x-b.x,dy=y-b.y;
   return Math.abs(dx*c-dy*sn)<1.98+pad&&Math.abs(dx*sn+dy*c)<2.45+pad;
 }
 function free(s,x,y,zone=s.player.zone){
   if(zone==='roof')return roofClear(s,x,y);
   if(blockedDoor(s,x,y,zone))return false;
   if(zone==='deck'){
     return (grid.get(cell(Math.floor(x/4),Math.floor(y/4)))||[]).some(r=>at(x,y,...r,.375))&&y<53.08&&(y<51.5||x<32.94)&&!(y>47.59&&x<1.6);
   }
   if(!inPoly(g.trace,x,y,.38)||footOnRover(s,x,y))return false;
   if(x>143&&x<159&&y> -54&&y< -38&&!C.clear(x-147,y+46))return false;
   if(x>=-76&&x<=76&&y>=-75&&y<=55){
     if(surface(x,y,s.depth)>.001)return false;
     if(aisle.some(r=>at(x,y,...r,.45))||deckPaths.some(r=>at(x,y,...r,1.76)))return false;
     if(at(x,y,-2.65,38.75,2.65,44.24)||at(x,y,3.05,41.61,5.05,53.5)||at(x,y,5.05,51.5,30.65,53.5))return false;
   }
   if(y< -79&&outsideRows.some(([,a,b,u,v])=>at(x,y,a,b,u,v,.32)))return false;
   if(y>60||x>81&&y<0){
     if(yard.some(([,u,v,,w,h])=>at(x,y,u-w/2,v-h/2,u+w/2,v+h/2)))return false;
     if(earthworks.some(([a,b,w,d])=>((x-a)/(w+.32))**2+((y-b)/(d+.32))**2<1))return false;
   }
   return true;
 }
 function height(p,depth){
   if(p.zone==='roof')return Math.max(.048,surface(p.x,p.y,depth));
   if(p.zone==='deck')return p.y>51.5?rampZ(p.x):1.5308;
   if(p.y>61)return lane(p.x,p.y)?.09:.05;
   return p.x>144&&p.y< -39?.04:.048;
 }
 function move(s,dx,dy){
    if(s.drive||s.seat)return;
    const p=s.player,n=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.075));
    function tryStep(x,y){
       let zone=p.zone;
       if(zone==='deck'&&x>=32.39&&p.x>32.2&&Math.abs(y-52.5)<.75)zone='ground';
       if(zone==='ground'&&x<32.39&&x>30.62&&Math.abs(y-52.5)<.58&&p.x>=32.39)zone='deck';
       if(zone==='ground'&&x<32.39&&at(x,y,30.65,51.5,32.38,53.5,.25))return false;
       if(zone!=='deck')zone=surface(x,y,s.depth)>.001?'roof':'ground';
       if(!free(s,x,y,zone))return false;
       const oldZ=height(p,s.depth),newZ=height({x,y,zone},s.depth);
       if(newZ>(p.air??oldZ)+.39)return false;
       if(oldZ-newZ>.39&&p.air==null){p.air=oldZ;p.vz=0}
       if(p.air!=null&&newZ>=p.air&&p.vz<=0){delete p.air;delete p.vz}
       Object.assign(p,{x,y,zone});return true;
    }
    s.bump='';
    for(let i=0;i<n;i++){
       if(!tryStep(p.x+dx/n,p.y+dy/n)){
         const a=dx&&tryStep(p.x+dx/n,p.y),b=dy&&tryStep(p.x,p.y+dy/n);
         if(!a&&!b){s.bump='Path blocked';break}
       }
    }
 }
 const spots={
   ROVER:[-5.65,56.38,2.395,.054,'ground','Rover port'],
   BANK:[77,0,-Math.PI/2,-.14,'ground','Cover slope · east base'],
   COURSE:[-2.55,81,.12,.1,'ground','Course approach'],
   OVAL:[-29,175,Math.PI,.09,'ground','North bend'],
   YARD:[111,-50,.19,.01,'ground','Crew yard'],
   MC:[148.65,-50,0,-.08,'ground','Mission Control apron'],
   PV1:[0,-78,Math.PI,.13,'ground','PV1 · west field'],
   PV2:[149,-77.5,Math.PI,.13,'ground','PV2 · east field'],
   OUT:[34.8,52.5,-1.57,.09,'ground','EVA ramp foot'],
   HUB:[0,-1.23,0,.055,'deck','Central hub'],
   AL:[0,39.65,0,.09,'deck','North lock'],
   EVA:[4.05,52.5,Math.PI/2,.15,'deck','EVA ramp'],
   PORT:[0,45,0,.04,'deck','Rover sleeve'],
   ...Object.fromEntries(Object.entries(C.stops).filter(([id])=>id!=='entry').map(([id,[x,y,yaw,pitch,name]])=>['MC-'+id,[x+147,y-46,-yaw,pitch,'ground','Control · '+name]])),
   ...Object.fromEntries(Object.entries(Walk17.pin).map(([k,[x,y,yaw,name]])=>[k,[x,y,-yaw*pi/180,.18,'roof',name]])),
   ...Object.fromEntries(R.bays.map(b=>{const a=-b.yaw*pi/180;return [b.tag,[b.mid[0]-3.05*Math.sin(a),b.mid[1]-3.05*Math.cos(a),a,.08,'deck',b.tag+' · '+roomName(b)]]}))
 };
 function jump(s,key){
   if(s.drive)return 'Park and exit the rover before changing location.';
   const row=Object.hasOwn(spots,key)&&spots[key];
   if(!row)return 'Choose a location.';
   let [x,y,a,tilt,zone]=row;
   const oldDepth=s.depth;
   if((zone==='roof'||key==='BANK')&&!s.depth&&!driveClear({...s,depth:.3048},s.rover))return 'Move clear of the cover footprint or reset the rover first.';
   if((zone==='roof'||key==='BANK')&&!s.depth)s.depth=.3048;
   if(key==='ROVER'&&near(s.rover,0,50.55)>.5){
      const q=exitSpot(s);
      if(!q)return 'No clear space beside the rover. Reset it at the port.';
      x=q.x;y=q.y;a=q.a;
   }
   if(!free(s,x,y,zone)){s.depth=oldDepth;return 'Location occupied. Choose another position.'}
   s.seat='';s.player={x,y,a,tilt,zone};s.bump='';
   if(zone==='deck')s.lastRoom=key;
   return '';
 }
 function cover(s,d){
   if(![0,.3048,.9144].includes(d))return false;
   const p=s.player,old=s.depth;
   s.depth=d;
   if(!driveClear(s,s.rover)){s.depth=old;return false}
   if(p.zone==='roof'&&!d){jump(s,'HUB');return true}
   if(!s.drive&&!s.seat&&!free(s,p.x,p.y)){s.depth=old;return false}
   if(old!==d&&p.air!=null){delete p.air;delete p.vz}
   return true;
 }
 function closestDoor(s){
   const p=s.player;
   return doors.filter(d=>p.zone===d.zone&&near(p,d.x,d.y)<2.55).sort((a,b)=>near(p,a.x,a.y)-near(p,b.x,b.y))[0];
 }
 function toggle(s){
   const d=closestDoor(s);if(!d||s.drive||s.seat)return false;
   const p=s.player;
   if(s.open.has(d.id)){
     if(Math.abs(d.x-p.x)<d.w/2+.3&&Math.abs(d.y-p.y)<d.h/2+.3)return false;
     s.open.delete(d.id);
   }else s.open.add(d.id);
   return true;
 }
 function atDesk(s){
   const p=s.player;
   return !s.drive&&!s.seat&&p.zone==='ground'&&p.x>147.16&&p.x<152.18&&p.y> -45.1&&p.y< -41.1;
 }
 function seat(s){
   if(s.seat){s.seat='';return true}
   if(s.player.air!=null)return false;
   const p=s.player;
   if(!atDesk(s))return false;
   s.seat=p.x<149.75?'systems':'communications';
   return true;
 }
 function canBoard(s){
   const p=s.player;
   if(s.drive||s.seat||s.player.air!=null)return false;
   if(p.zone==='deck')return s.open.has('dock')&&p.y>=44.45&&Math.abs(p.x)<.5&&near(s.rover,0,50.55)<.07&&Math.abs(wrap(s.rover.a))<.05;
   if(p.zone!=='ground'||near(p,s.rover.x,s.rover.y)>8.4)return false;
   // A nearby player on the far side of the ramp, a mound or a wall cannot board through it.
   for(let n=1;n<24;n++){
     const x=p.x+(s.rover.x-p.x)*n/24,y=p.y+(s.rover.y-p.y)*n/24;
     if(footOnRover(s,x,y))break;
     if(!free(s,x,y,'ground'))return false;
   }
   return true;
 }
 function exitSpot(s,valid=free){
   const b=s.rover;
   for(const [l,f] of [[-2.59,0],[2.59,0],[-2.59,1.5],[2.59,1.5],[-2.59,-1.55],[2.59,-1.55],[0,3.22],[0,-3.22]]){
      const [x,y]=xy(b,l,f);
      if(!valid(s,x,y,'ground'))continue;
      let clear=true;
      for(let u=-.3;u<=.3;u+=.15)for(let v=-.3;v<=.3;v+=.15)if(!valid(s,x+u,y+v,'ground'))clear=false;
      if(clear)return {x,y,zone:'ground',a:Math.atan2(b.x-x,b.y-y),tilt:.09};
   }
   return null;
 }
 function board(s,valid=free){
   if(!s.drive){
     if(!canBoard(s))return 'Move closer to the parked rover.';
     s.drive=true;s.look=s.tilt=0;s.bump='';return '';
   }
   if(!s.rover.park||Math.abs(s.rover.v)>.01)return 'Stop and engage park before getting out.';
   const p=exitSpot(s,valid);
   if(!p)return 'No clear exit. Stay aboard and reset the rover.';
   s.player=p;s.drive=false;s.bump='';return '';
 }
 function reset(s){
   const b=freshRover();
   if(!s.drive&&s.player.zone==='ground'&&footOnRover({rover:b},s.player.x,s.player.y,.35))return false;
   s.rover=b;s.look=s.tilt=0;s.bump='';return true;
 }
 function park(s){
   const b=s.rover;
   if(!s.drive||Math.abs(b.v)>.14)return false;
   b.park=!b.park;b.v=0;b.steer=0;s.bump='';return true;
 }

 function guide(b){
   // Blend the straight connector into the eastern arc. Follow the closest point on the stadium beyond the merge.
   if(!b.course&&b.y<94&&b.x> -3.5&&b.x<7){
     const v=clamp((b.y-86)/8,0,1);
     return Math.atan(.46*v)+clamp((1.84*v*v-b.x)*.48,-.56,.56);
   }
   const dy=b.y-clamp(b.y,t.y-13.5,t.y+13.5);
   const phi=Math.atan2(dy,b.x-t.x);
   return -phi+clamp((34-dial(b.x,b.y))*.3,-.54,.54);
 }
 function drive(s,dt,throttle,steer,brake){
   const b=s.rover;
   if(b.park&&throttle&&!brake)b.park=false;
   if(b.park)return;
   const n=Math.max(1,Math.ceil(dt*120)),tick=dt/n;
   const approach=(x,target,amount)=>x+clamp(target-x,-amount,amount);
   for(let i=0;i<n;i++){
     b.v=brake?approach(b.v,0,9*tick):throttle?approach(b.v,throttle>0?9:-3.5,(throttle*b.v<0?6:2.55)*tick):approach(b.v,0,1.25*tick);
     if(!b.v){b.steer=0;continue}
     const m=b.v*tick;
     let goal=steer*clamp(.72-.034*Math.abs(b.v),.35,.72);
     if(s.assist&&!steer&&b.v>0){
       const error=wrap(guide(b)-b.a);
       goal=clamp(Math.atan(error*3.3),-.69,.69);
     }
     b.steer=approach(b.steer,goal,2.9*tick);
     const a=wrap(b.a+m*Math.tan(b.steer)/3);
     const x=b.x+Math.sin(a)*m,y=b.y+Math.cos(a)*m;
     if(!driveClear(s,{x,y,a})){b.v=0;b.steer=0;s.bump='Obstacle or fence · back away or reset';break}
     if(!lane(x,y)){s.assist=false;b.gates=0}
     s.bump='';b.x=x;b.y=y;b.a=a;b.spin+=m/.52;b.dist+=Math.abs(m);
     if(y>98)b.course=true;
     if(y<85&&Math.abs(x)<3)b.course=false;
     const pts=[[5,121],[-29,168.5],[-63,121],[-29,73.5],[5,121]];
     if(lane(x,y)&&near(b,...pts[b.gates])<6){
       b.gates++;
       if(b.gates===5){b.laps++;b.gates=1}
     }
   }
 }
 function step(s,dt,i){
   if(!s.drive&&!s.seat&&dt>1/45&&(s.player.air!=null||s.player.zone==='roof')){
     const n=Math.ceil(dt*60);for(let j=0;j<n;j++)step(s,dt/n,i);
     return;
   }
   s.clock+=dt;
   if(s.seat)return;
   const p=s.player,v=(i.w?1:0)-(i.s?1:0),turn=(i.d?1:0)-(i.a?1:0);
   if(s.drive){drive(s,dt,v,turn,!!i.brake);return}
   p.a=wrap(p.a+turn*dt*1.85);
   const strafe=(i.east?1:0)-(i.west?1:0);
   const dist=dt*(i.fast?5.9:2.65)/Math.max(1,Math.hypot(v,strafe));
   flight(s,dt);
   if(v||strafe)move(s,(v*Math.sin(p.a)+strafe*Math.cos(p.a))*dist,(v*Math.cos(p.a)-strafe*Math.sin(p.a))*dist);
 }
 function place(s){
   const p=s.player,b=s.rover;
   if(s.drive&&!lane(b.x,b.y))return g.site.find(z=>z.id!=='RV'&&b.x>z.x&&b.x<z.x+z.width&&b.y>z.y&&b.y<z.y+z.depth)?.use||'Zucrow grounds';
   if(s.drive)return b.y<61?'Rover port':b.y<88&&Math.abs(b.x)<3?'Approach lane':'Rover course';
   if(p.zone==='roof'&&height(p,s.depth)<worldZ(s.depth)-.02)return 'Cover slope';
   if(p.zone==='roof')return p.y< -35?'South array':p.x< -32?'West array':p.x>32?'East array':'Habitat cover';
   if(p.zone==='deck'){
     const room=R.bays.find(b=>near(p,...b.mid)<4.26);
     if(room)return room.tag+' · '+roomName(room);
     if(p.y>38.75)return p.x>2.14?(p.y>51.5?'EVA ramp':'EVA walkway'):p.y>=44.15?'Rover sleeve':'North airlock';
     const u=R.tunnels.find(t=>at(p.x,p.y,...t.a,...t.b,.65));
     return u?u.tag+' · Transfer tunnel':near(p,0,0)<2.3?'Central hub':'Habitat gallery';
   }
   const z=g.site.find(z=>p.x>z.x&&p.y>z.y&&p.x<z.x+z.width&&p.y<z.y+z.depth);
   return z?.id==='MC'?p.x>152.35?p.y> -43?'Break room':'Restroom':'Mission Control':z?.id==='H'&&p.y>44?'Rover port':z?.use||'Zucrow grounds';
 }
 return {start,free,move,step,place,cover,leap,driveClear,assistance,surface,jump,spots,doors,closestDoor,toggle,atDesk,seat,board,canBoard,exitSpot,park,reset,onRoad,guide,lane,xy,dial,near,clamp,wrap,worldZ,height,rampZ,inPoly};
})();

