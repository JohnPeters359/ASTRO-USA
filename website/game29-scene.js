'use strict';
// Draw registered M23 meshes near the observer, with simpler silhouettes across the site.
// The CPU depth buffer also works with hardware acceleration switched off.
const Scene29=(()=>{
 const G=HANDOVER27,J=Motion29,L=LAND12,pi=Math.PI,sin=Math.sin,cos=Math.cos;
 const paint={steel:'9daebe',night:'1e3143',window29:'20546d',rim29:'c4d2dc',gold29:'ffae32',rubber:'17222a',lug:'363e46',white29:'f1f3ec',flare:'ff5a2b',cyan29:'63ddd9',display:'dbfdff',glass29:'307c93',cell:'15426a',bus:'7399b2',soil:'60894d',leaf29:'486f40',bark:'775838',seam:'50768a',line29:'f5eed2',dark29:'142f42',ice:'9ddde3',chart:'37d9db',bandW:'43b99e',bandE:'76b2e3',bandS:'ffc255',bandC:'92a6bc'};
 const shape=(parts,colors=paint,mode='orbit')=>HabitatCAD.geometry('ZR7',{mode,catalog:{scene:[['unit','unit',0,0,0,0,1,0]],parts:{unit:parts},colors}});
 const quad=(m,...v)=>[m,v.flat(),[0,1,2,0,2,3]];
 const tile=(m,x,y,z,w,d)=>quad(m,[x-w/2,y-d/2,z],[x+w/2,y-d/2,z],[x+w/2,y+d/2,z],[x-w/2,y+d/2,z]);
 function barrel(m,x,y,z,r,len,axis='y',n=14,r2=r){
   const v=[],t=[];
   for(let i=0;i<n;i++){
     const a=i*2*pi/n;
     for(let j=0;j<2;j++){
       const u=cos(a)*(j?r2:r),k=sin(a)*(j?r2:r),f=(j-.5)*len;
       v.push(...(axis==='x'?[x+f,y+u,z+k]:axis==='z'?[x+u,y+k,z+f]:[x+u,y+f,z+k]));
     }
     const l=i*2,h=(l+2)%(2*n);
     if(axis==='y')t.push(l,l+1,h+1,l,h+1,h);
     else t.push(l,h,h+1,l,h+1,l+1);
     if(i>0&&i<n-1)t.push(0,l+2,l,1,l+1,l+3);
   }
   return [m,v,t];
 }
 function terrain(world){
   const moon=world==='Moon',earth=world==='Earth';
   const pal={...L.colors,...Terrain13.palettes[world],...Walk17.outer(world),...paint,
    soil:earth?'779651':moon?'979696':'c6774f',bank:earth?'8c9c5e':moon?'86898a':'ad6241',field:earth?'8b9b64':moon?'959797':'b56d4b',
    fence:moon?'c5cad3':'4e5d58',shade29:moon?'1b1c24':earth?'445435':'854125',shadeRoad:moon?'15181c':earth?'65604d':'854833',light:moon?'f0f2f6':'ffdf9a'};
   const p=L.parts;
   const base=[tile('soil',0,0,-.079,2300,2300),p['Z-PV1'][0],p['Z-PV2'][0],...p['Z-H'],...p['Z-T'],...p['Z-L'],...p['Z-N'],...p['Z-RV'].filter(r=>r[0]!=='dark'),...p['Z-Y'],...Walk17.perimeter];
   // Draw the lane to the apron. Paint and cones follow the two semicircles and straights.
   const route=[];
   for(let i=0;i<80;i++){
     const a=i*pi/40,dy=i<40?13.5:-13.5;
     route.push([-29+34*cos(a),121+dy+34*sin(a),a]);
     if(i%5===0)for(const r of [29,39]){
       const x=-29+r*cos(a),y=121+dy+r*sin(a);
       if(Math.abs(x)<4&&y<97)continue;
       base.push(['night',x,y,.096,.45,.45,.1],barrel('flare',x,y,.46,.18,.68,'z',8,.045),barrel('white29',x,y,.5,.117,.13,'z',8,.093));
     }
   }
   for(let y=108;y<=134;y+=2.7)route.push([5,y,0],[-63,y,pi]);
   for(const [x,y,a] of route){
      const q=(u,v)=>[x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a),.096];
      base.push(quad('line29',q(-.07,-.77),q(.07,-.77),q(.07,.77),q(-.07,.77)));
   }
   for(let y=56;y<86;y+=3.5)base.push(tile('line29',0,y,.086,.14,1.6));
   // Keep off-site scenery outside the entire study polygon.
   for(let i=0;i<112;i++){
      const a=i*2.39996,r=320+60*cos(i*5),x=60+cos(a)*r,y=24+sin(a)*r;
      if(J.inPoly(G.trace,x,y))continue;
      const h=8+5*sin(17*i);
      if(earth)base.push(barrel('bark',x,y,h/3,.35,h*.7,'z',5),barrel('leaf29',x,y,h*.76,.34*h,.85*h,'z',7,.3));
      else base.push(barrel(i%3?'rust':'basalt',x,y,h*.4,2*h,h*.9,'z',7,h*.3));
   }
   // Ground contact and directional cast shadows, kept out of the interior.
   const shadow=(x,y,w,d,z,h,m='shade29')=>{
     const a=x-w/2,b=x+w/2,c=y-d/2,e=y+d/2,l=h*(moon?1.17:.59),k=l*.54;
     base.push(tile(m,x,y,z,w,d),quad(m,[b,c,z],[b+l,c+k,z],[b+l,e+k,z],[b,e,z]),quad(m,[a,e,z],[b,e,z],[b+l,e+k,z],[a+l,e+k,z]));
   };
   shadow(151,-43,8,6,.017,3.35,'shadeRoad');
   for(const [,x,y,,w,d,h] of p['Z-Y'].filter(r=>r[0]==='metal'&&r[6]>1))shadow(x,y,w,d,.085,h);
   return {base:shape(base,pal),pal};
 }
 function craft(){
   const p=[['night',0,0,.73,3.18,4.7,.54],['white29',0,0,1.33,3.16,4.46,.86],
     ['gold29',0,0,1.24,3.22,4.5,.18],['night',0,-.18,2.04,3.08,3.64,.99],
     ['white29',0,-.2,2.59,3.2,3.9,.18],['steel',0,-.14,2.7,2.64,2.93,.08],
     ['night',0,-.14,2.75,2.55,2.84,.048],['white29',0,-2.12,1.92,2.98,.2,1.25],
     ['night',0,-2.24,1.54,1.52,.1,1.85],['steel',0,-2.31,1.57,1.32,.06,1.63],
     ['window29',0,-2.36,1.95,.85,.055,.48],['gold29',0,-2.36,1.42,.43,.064,.094],
     ['night',0,2.3,.87,3.55,.27,.23],['night',0,-2.3,.84,3.55,.27,.23],
     ['steel',-.99,-1.71,3.03,.044,.044,.93],barrel('flare',-.99,-1.71,3.51,.061,.12,'z'),
     barrel('night',0,1.38,2.74,.235,.14,'z'),barrel('gold29',0,1.38,2.88,.175,.15,'z')];
   for(let i=0;i<4;i++)for(let j=0;j<4;j++)p.push(tile('cell',(i-1.5)*.63,(j-1.5)*.7-.14,2.78,.605,.68));
   for(const k of [-1,1]){
      const lo=k*.04,hi=k*1.45;
      p.push(quad('window29',[lo,2.22,1.66],[hi,2.22,1.66],[hi,1.69,2.53],[lo,1.69,2.53]),
        ['display',k*1.13,2.247,1.43,.63,.07,.14],['gold29',k*1.43,2.29,1.17,.19,.065,.14],
        ['night',k*1.29,-2.26,1.69,.35,.08,1.08],['flare',k*1.29,-2.32,1.92,.235,.065,.35],
        ['display',k*1.29,-2.316,1.53,.2,.062,.23],['steel',k*1.58,0,1.67,.13,4.2,.12],
        ['gold29',k*1.607,-.46,1.89,.083,.085,1.38],['night',1.68*k,0,.57,.56,1.47,.11],
        ['white29',k*1.46,1.953,2.06,.083,.7,.97],['gold29',k*1.458,-.09,2.71,.079,3.58,.1]);
      for(const y of [-1.3,.05,1.14])p.push(['glass29',k*1.551,y,2.128,.047,y===.05?1.28:.766,.618],['ice',k*1.584,y,2.36,.03,.65,.035]);
      for(const y of [-1.5,1.5])p.push(['night',1.71*k,y,1.093,.488,1.26,.102],['white29',1.696*k,y,1.16,.52,1.25,.05]);
      for(let i=-1;i<=1;i++)p.push(['steel',k*.96,-2.28,1.5+i*.32,.26,.048,.115]);
   }
   for(let i=0;i<8;i++)p.push(['night',(i-3.5)*.14,2.25,1.43,.081,.055,.28]);
   const tire=[barrel('rubber',0,0,0,.498,.34,'x',20)];
   for(const k of [-1,1])tire.push(barrel('steel',k*.178,0,0,.314,.04,'x',16),barrel('night',k*.202,0,0,.202,.027,'x',12),barrel('gold29',k*.211,0,0,.102,.019,'x',8));
   for(let i=0;i<20;i++){
     const a=i*pi/10;
     tire.push(quad('lug',[-.184,.52*cos(a),.52*sin(a)],[.184,.52*cos(a+.11),.52*sin(a+.11)],[.184,.52*cos(a+.28),.52*sin(a+.28)],[-.184,.52*cos(a+.17),.52*sin(a+.17)]));
   }
   return {cab:shape(p),wheel:shape(tire)};
 }
 function control(){
   const c=Control23.catalog('walk'),p=c.scene.flatMap(([,k])=>k==='Ground'?[]:c.parts[k]);
   for(const tag of ['Video tile','Screen glass']){
     let n=0;
     for(const [,x,y,z,w,d,h] of c.parts[tag]){
       const face=y-d/2-.004;
       p.push(['ice',x-w*.18,face,z+h*.36,w*.49,.004,.034*h]);
       for(let i=0;i<15;i++){
         const f=.24+.15*Math.sin(n+6*i/15)+.052*Math.sin(n+i*3.45);
         p.push([n%2?'gold29':'chart',x+w*(i-7)/17,face,z+h*(f-.32),.043*w,.005,h*(n%2?.055:2*f)]);
       }
       n++;
     }
   }
   p.push(['night',1.65,-.035,2.48,2.99,.11,.35],['gold29',1.65,-.101,2.38,2.99,.021,.046]);
   return shape(p,{...c.colors,...paint},'walk');
 }
 function leaf(d){
   const flat=d.w>d.h,p=[];
   const plank=(m,u,v,z,w,t,h)=>p.push([m,flat?u:v,flat?v:u,z,flat?w:t,flat?t:w,h]);
   const w=Math.max(d.w,d.h),t=Math.min(d.w,d.h),h=d.id==='front'?2.3:d.zone==='ground'?2.2:2.1;
   plank('steel',0,0,h/2,w,t,h);
   for(const k of [-1,1]){
     plank('night',0,k*t*.51,1.35,.61*w,.02,.64);
     plank('glass29',0,k*(t*.51+.011),1.36,.54*w,.013,.55);
     plank('gold29',0,k*(t*.51+.015),.81,w,.026,.082);
     plank('night',-.395*w,k*(t*.51+.03),1.02,.096,.067,.31);
     plank('cyan29',-.395*w,k*(t*.51+.075),1.07,.063,.032,.063);
   }
   return shape(p);
 }

 function tables(){
   // Same starting edge, rise and run as Z-PV1. The brush parks on the west side.
   const cache=new Map();
   return G.racks.map(([zone,x,y,w,d,n])=>{
     if(!cache.has(w)){
       const slice=(mat,u,v,a=0,b=1,off=0)=>{
         const point=(x,t)=>[x,t*(d-.0276)+off,.692+1.622*t];
         return quad(mat,point(u,a),point(v,a),point(v,b),point(u,b));
       };
       const legs=[1,w/2,w-1].map(a=>quad('steel',[a-.054,.372,0],[a+.054,.372,0],[a+.054,.372,1.55],[a-.054,.372,1.55]));
       const far=shape([slice('cell',0,w),slice('seam',w,0,0,1,.025),...legs]);
       const p=[['white29',w/2,.008,.69,w,.09,.063],['white29',w/2,d-.03,2.315,w,.09,.063],slice('gold29',-.22,-.014,0,1,-.04),slice('gold29',-.014,-.22,0,1,.04)];
       for(const a of [1,w/2,w-1])p.push(['steel',a,.372,.692,.09,.09,1.385]);
       for(let i=0;i<=n;i++){
         const k=i*w/n;
         p.push(slice('rim29',k-.021,k+.021,0,1,-.012),slice('steel',k+.019,k-.019,0,1,.048));
         if(i<n)p.push(slice('bus',k+w/n/2-.012,k+w/n/2+.012,0,1,-.009));
       }
       for(let i=1;i<6;i++)p.push(slice('bus',0,w,i/6-.004,i/6+.004,-.008));
       cache.set(w,{far,detail:shape(p)});
     }
     return {x,y,w,roof:!zone.startsWith('PV'),...cache.get(w)};
   });
 }
 function arrayShadows(pal,moon){
   const byWidth=new Map();
   return w=>{
     if(!byWidth.has(w)){
       const a=moon?1.25:.7,b=moon?.94:.44;
       const lo=.69,hi=2.31;
       byWidth.set(w,shape([quad('shade29',[lo*a,lo*b,.014],[w+lo*a,lo*b,.014],[w+hi*a,.69+hi*b,.014],[hi*a,.69+hi*b,.014])],pal));
     }
     return byWidth.get(w);
   };
 }
 function envelope(pal){
    const rows=[],shadows=[];
    for(const [tag,x,y,w,d,k] of G.bays){
      const ax=w>d?'x':'y',u=ax==='x'?1:0,v=1-u;
      rows.push(barrel('white29',x,y,2.75,2.15,8.5,ax,16));
      for(const l of [-3.85,0,3.85]){
        rows.push(barrel('band'+k,x+u*l,y+v*l,2.75,2.195,.25,ax,16),['steel',x+u*l,y+v*l,.56,3.2-.1*u,3.2-.1*v,1.1]);
      }
      shadows.push(tile('shadeRoad',x+1.1,y+.85,.012,w+1.65,d+1.12));
    }
    for(const [x,y,a,b] of RADIAL12.links){
       if(Math.max(y,b)>38.76)continue;
       const h=Math.hypot(a-x,b-y);
       rows.push(barrel('rim29',(x+a)/2,(y+b)/2,2.63,1.575,h+.12,x===a?'y':'x',10));
    }
    rows.push(barrel('white29',0,0,2.75,2.15,4.3,'z',16));
    for(const [,x,y,h] of AIR14.stacks)rows.push(barrel('steel',x,y,(h+4)/2,.32,h-4,'z',12),barrel('gold29',x,y,h,.39,.22,'z',12));
    return shape([...rows,...shadows],pal);
 }
 function camera(s,ratio){
    let {x,y,a,tilt}=s.player,z=(s.player.air??J.height(s.player,s.depth))+1.57;
    if(s.seat){x=s.seat==='systems'?148.71:150.8;y=-42.91;a=0;tilt=.02;z=1.27}
    if(s.drive){
      const b=s.rover,k=J.clamp((Math.hypot(b.x,b.y-50))/12,0,1);
      a=b.a+s.look;
      if(s.cam==='chase'){
        const d=6.05+2.8*k;
        x=b.x-d*sin(a);y=b.y-d*cos(a);z=Math.max(7.85-2.69*k,J.surface(x,y,s.depth)+1.9);tilt=Math.atan2(z-1.14,d+1.83)+s.tilt;
      }else{
        [x,y]=J.xy(b,0,1.48);z=2.18;tilt=.105+s.tilt;
      }
    }
    return {x,y,z,a,tilt:J.clamp(tilt,-1.23,1.37),scale:Math.min(.68,1.1/ratio)};
 }
 function batch(){
    let v,idx,sh,ids;
    return list=>{
      let nv=0,nt=0;
      for(const [m] of list){nv+=m.v.length;nt+=m.sh.length}
      if(!v||v.length<nv||sh.length<nt){
        v=new Float32Array(nv+120000);idx=new Uint32Array(3*nt+120000);sh=new Uint32Array(nt+40000);
        ids=new Uint16Array(nt+40000).fill(1);
      }
      let off=0,k=0;
      for(const [m,x=0,y=0,z=0,a=0,spin=0] of list){
        if(!x&&!y&&!z&&!a&&!spin)v.set(m.v,off);
        else{
          const u=cos(a),t=sin(a),q=cos(spin),r=sin(spin),mv=m.v;
          for(let i=0;i<mv.length;i+=3){
            const l=mv[i],f=mv[i+1]*q+mv[i+2]*r;
            v[off+i]=x+l*u+f*t;v[off+i+1]=y-l*t+f*u;v[off+i+2]=z-mv[i+1]*r+mv[i+2]*q;
          }
        }
        sh.set(m.sh,k);
        for(let i=0;i<m.idx.length;i++)idx[k*3+i]=m.idx[i]+off;
        off+=m.v.length;k+=m.sh.length;
      }
      return {v:v.subarray(0,nv),idx:idx.subarray(0,nt*3),sh:sh.subarray(0,nt),ids};
    };
 }
 function build(){
    const grades=['Z-L','Z-T','Z-Y','Z-N','Z-H','Z-PV1','Z-PV2','Z-RV'].map(k=>L.parts[k][0]);
    function axleBase(b){
       if(Math.abs(J.dial(b.x,b.y)-34)<4||Math.abs(b.x)<5&&b.y>=44.24&&b.y<=54.24)return .096;
       if(J.lane(b.x,b.y))return .061;
       if(b.x>=144.5&&b.x<157.5&&b.y>=-53&&b.y<=-46)return .041;
       for(const [,x,y,z,w,d,h] of grades)if(Math.abs(b.x-x)<=w/2&&Math.abs(b.y-y)<=d/2)return z+h*.5+.012;
       return -.067;
    }
    const fields=tables(),car=craft(),mc=control(),doors=J.doors.map(d=>[d,leaf(d)]);
    const parts={...SOLIDS12.parts,...FIT23.parts},colors={...SOLIDS12.colors,...FIT23.colors};
    const deck=FIT23.scene.filter(r=>!['SUPPORT','BASE','SHORT','APRON'].includes(r[1]));
    const partMap=new Map(),merge=batch();
    function module(r){
       const [,k,x,y,z,yaw,,roll]=r,key=[k,yaw,roll].join();
       if(!partMap.has(key))partMap.set(key,HabitatCAD.geometry('ZR7',{mode:'walk',catalog:{scene:[['unit','unit',0,0,0,yaw,1,roll]],parts:{unit:parts[k]},colors}}));
       return [partMap.get(key),x,y,z];
    }
    // Interior bay leaves open on proximity. The pressure lock and building doors are manual.
    const slider=new Map();
    function bayDoors(list,r,c){
      const [,k,x,y,z,yaw]=r;
      for(const side of [-1,1]){
        const a=yaw*pi/180,dx=x-side*4.165*sin(a)-c.x,dy=y+side*4.165*cos(a)-c.y;
        const d=Math.hypot(dx,dy),gap=J.clamp((3.45-d)/1.55,0,1);
        if(gap>=1||d>16)continue;
        const id=[k,side,yaw].join();
        if(!slider.has(id)){
          const panels=parts[k].filter(row=>row[0]==='door'&&row[1][1]*side>0);
          slider.set(id,HabitatCAD.geometry('ZR7',{catalog:{scene:[['unit','unit',0,0,0,yaw,1,0]],parts:{unit:panels},colors}}));
        }
        list.push([slider.get(id),x+gap*1.32*cos(a),y+gap*1.32*sin(a),z]);
      }
    }
    const ramp=['RAMP17','EVA17','TUNNEL','AL'];
    const port=FIT23.scene.filter(r=>ramp.includes(r[1])||['SHORT','APRON'].includes(r[1])).map(module);
    const skins=new Map(),land=new Map();
    const stacks=shape(AIR14.stacks.flatMap(([,x,y,h])=>[barrel('steel',x,y,(h+5)/2,.35,h-5,'z',14),barrel('gold29',x,y,h,.38,.17,'z',16)]));
    function field(world){
      if(!land.has(world)){
        const t=terrain(world);
        t.hab=envelope(t.pal);t.cast=arrayShadows(t.pal,world==='Moon');t.shadow=shape([tile('shadeRoad',0,0,0,3.86,4.92),tile('shadeRoad',world==='Moon'?1.66:.95,.72,.001,4.62,4.72)],t.pal);
        land.set(world,t);
      }
      return land.get(world);
    }
    return (s,c)=>{
       const {x,y,a}=c,sx=sin(a),sy=cos(a),t=field(s.world),list=[];
       const inside=!s.drive&&s.player.zone==='deck',out=!inside||s.player.y>32;
       if(inside){
         for(const r of deck){
           if(ramp.includes(r[1]))continue;
           const dx=r[2]-x,dy=r[3]-y,d=Math.hypot(dx,dy);
           if(d>19||d>6&&dx*sx+dy*sy<.43*d-6.5)continue;
           if(d>12&&r[1].startsWith('FIT'))continue;
           list.push(module(r));
           if(['RC','RW','RS','RE'].includes(r[1]))bayDoors(list,r,c);
         }
       }
       if(out){
         list.push([t.base]);
         if(!inside||s.player.y>=38.7){
           if(s.depth){
             const id=s.world+s.depth;
             if(!skins.has(id))skins.set(id,shape(Terrain13.skin(s.depth).parts,t.pal));
             list.push([skins.get(id)],[stacks]);
           }else if(!inside&&(x*sx+y*sy<105||Math.abs(x)<78&&Math.abs(y)<78))list.push([t.hab]);
         }
         if(Math.hypot(x-151,y+43)<230&&(151-x)*sx+(-43-y)*sy> -15)list.push([mc,147,-46]);
         const roof=J.worldZ(s.depth);
         for(const row of fields){
           const {x:u,y:v,w,far,roof:top,detail}=row;
           if(top&&!roof)continue;
           const dx=u+w/2-x,dy=v-y,d=Math.hypot(dx,dy),h=top?roof:0;
           if(d>275||dx*sx+dy*sy<d*.34-w*.6)continue;
           list.push([far,u,v,h]);
           if(d<95)list.push([t.cast(w),u,v,h]);
           if(d<44)list.push([detail,u,v,h]);
         }
         const b=s.rover;
         if(Math.hypot(x-b.x,y-b.y)<167){
           const z=axleBase(b);
           list.push([t.shadow,b.x,b.y,z+.008,b.a]);
           if(!s.drive||s.cam==='chase'){
             list.push([car.cab,b.x,b.y,z,b.a]);
             for(const k of [-1,1])for(const f of [-1.5,1.5])list.push([car.wheel,...J.xy(b,k*1.753,f),z+.52,b.a+(f>0?b.steer:0),b.spin]);
           }
         }
       }
       if((out||y>20)&&(-x*sx+(45-y)*sy> -35||inside))list.push(...port);
       for(const [d,m] of doors)if(!s.open.has(d.id)&&Math.hypot(x-d.x,y-d.y)<95)list.push([m,d.x,d.y,d.z]);
       return merge(list);
    };
 }
 // Stable world-space grain and haze use the same inverse camera depth as CAD picking.
 function grain(){
    const b=new Int8Array(65536);let n=431;
    for(let i=0;i<b.length;i++){n=(Math.imul(1664525,n)+1013904223)>>>0;b[i]=(n>>>27)-15}
    return b;
 }
 const noise=grain();
 function weather(s,c,w,h,scale,{image,depth}){
   const moon=s.world==='Moon',mars=s.world==='Mars',dust=mars?[241,177,127]:moon?[91,95,104]:[201,222,225],fog=mars?.006:moon?.00024:.00145;
   const ca=cos(c.a),sa=sin(c.a),ct=cos(c.tilt),st=sin(c.tilt),top=J.worldZ(s.depth);
   for(let y=0,i=0;y<h;y++){
     const k=(y+.5-h*.5)/scale,forward=ct-k*st,down=st+k*ct;
     for(let x=0;x<w;x++,i++){
       if(depth[i]<=0)continue;
       const q=1/depth[i],z=c.z-q*down,j=i*4;
       let d=0;
       if((z<.122||top&&Math.abs(z-top)<.02)&&q<84){
          const r=(x+.5-w*.5)*q/scale,l=q*forward;
          const u=(c.x+r*ca+l*sa)*40|0,v=(c.y-r*sa+l*ca)*40|0;
          d=(noise[(u&255)+(v&255)*256]+.53*noise[((u>>3)&255)+((v>>3)&255)*256]+.45*noise[((u>>5)&255)+((v>>5)&255)*256])*(1-q/84);
       }
       const t=Math.min(.97,fog*Math.max(0,q-4)),a=1-t;
       if(t||d){
         image[j]=(image[j]+d)*a+dust[0]*t;image[j+1]=(image[j+1]+d)*a+dust[1]*t;image[j+2]=(image[j+2]+d)*a+dust[2]*t;
       }
     }
   }
 }
 function sky(ctx,c,w,h,scale,world){
   const moon=world==='Moon',mars=world==='Mars',hor=h*.5-Math.tan(c.tilt)*scale;
   const g=ctx.createLinearGradient(0,hor-scale*.88,0,hor);
   g.addColorStop(0,moon?'#020308':mars?'#9d4c39':'#2474b4');
   g.addColorStop(.77,moon?'#04050a':mars?'#e19a62':'#8fcaf2');
   g.addColorStop(1,moon?'#050607':mars?'#f8bf94':'#e1e9ea');
   ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
   if(moon)for(let i=0;i<270;i++){
      const x=w/2+Math.tan(J.wrap(i*2.39996-c.a))*scale;
      if(x<0||x>w)continue;
      ctx.fillStyle=i%4?'#818998':'#f1f5fd';ctx.fillRect(x,hor-scale*(.07+Math.abs(sin(i*28.4))),1.25,1.25);
   }
   for(let j=0;j<2;j++){
      ctx.fillStyle=moon?['#717480','#434750'][j]:mars?['#d99772','#c38967'][j]:['#a9c3cf','#8da68c'][j];
      ctx.beginPath();ctx.moveTo(0,h);
      for(let i=0;i<=w+8;i+=6){
        const a=c.a+Math.atan((i-w*.5)/scale),r=.046+.023*sin(a*11+j)+.014*sin(a*31+j*8)+.006*sin(a*77)+.004*sin(a*170);
        ctx.lineTo(i,hor-scale*(r*(mars?1.7:moon?1.3:.44)-j*.008));
      }
      ctx.lineTo(w,h);ctx.fill();
   }
 }
 function create(canvas){
   const ctx=canvas.getContext('2d'),scene=build(),render=HabitatCAD.renderer();
   return (s,fast=false)=>{
     const ratio=canvas.clientWidth/Math.max(1,canvas.clientHeight);
     if(!ratio)return;
     const w=Math.max(1,Math.round(Math.min(canvas.clientWidth*(fast?1:1.35),fast?576:1500,(fast?512:1250)*ratio))),h=Math.round(w/ratio);
     if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
     const c=camera(s,ratio),scale=c.scale*w;
     const res=render(scene(s,c),{walk:true,game:true,far:590,scale,yaw:-c.a,pitch:c.tilt,target:[c.x,c.y,c.z],fast},w,h);
     weather(s,c,w,h,scale,res);
     ctx.putImageData(new ImageData(res.image,w,h),0,0);
     ctx.save();ctx.globalCompositeOperation='destination-over';sky(ctx,c,w,h,scale,s.world);ctx.restore();
     if(s.drive&&s.cam==='cab'){
       ctx.fillStyle='#192733';ctx.beginPath();ctx.moveTo(0,h*.77);ctx.lineTo(w*.27,h*.87);ctx.lineTo(w*.73,h*.87);ctx.lineTo(w,h*.77);ctx.lineTo(w,h);ctx.lineTo(0,h);ctx.fill();
       ctx.strokeStyle='#b7c7c9';ctx.lineWidth=w*.008;ctx.stroke();
       ctx.lineWidth=w*.033;ctx.strokeStyle='#263643';ctx.beginPath();ctx.arc(w*.5,h*1.047,w*.137,pi,2*pi);ctx.stroke();
     }
   };
 }
 return {create,camera,build};
})();
