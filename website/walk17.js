'use strict';
// Surface positions and the plot outline are always in metres relative to the hub.
const Walk17=(()=>{
 const racks=PV17.racks.filter(([k])=>!k.startsWith('PV'));
 const east=racks.filter(([tag])=>tag==='E').slice(0,2);
 const center=(east[0][1]+east[0][3]+east[1][1])/2;
 const pin={TOP:[0,0,-90,'Cover · Central hub'],WEST:[-center,-32.75,0,'Cover · West array'],EAST:[center,-32.75,0,'Cover · East array'],SOUTH:[0,-63,0,'Cover · South array'],NORTH:[0,37,0,'Cover · North overlook']};
 const trail=LAND12.trace.map(([x,y])=>[x-LAND12.origin[0],y-LAND12.origin[1]]);
 const notice='<p class="z17notice"><strong>Proposed Zucrow site</strong> This is the preferred plot we hope to secure and build on. The layout is hypothetical. The site has not been confirmed or secured.</p>';
 const sky={Earth:'linear-gradient(#689fc9,#c2e1f1 42%,#dce8d5 68%)',Moon:'linear-gradient(#030710,#080c16 80%,#242b37)',Mars:'linear-gradient(#9f5944,#e2aa84 48%,#f0c7a6)'};
 function inside(rim,x,y){
   let ok=false;
   for(let i=0,j=rim.length-1;i<rim.length;j=i++){
     const [a,b]=rim[j],[u,v]=rim[i];
     if((b>y)!==(v>y)&&x<a+(u-a)*(y-b)/(v-b))ok=!ok;
     const dx=u-a,dy=v-b,t=Math.max(0,Math.min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy||1)));
     if((x-a-t*dx)**2+(y-b-t*dy)**2<.55**2)return false;
   }
   return ok;
 }
 function free(x,y,s=Terrain13.skin(Terrain13.depth),solar=Terrain13.solar,world=Terrain13.world){
   if(!s||!inside(s.rim[0],x,y))return false;
   if(world==='Earth'&&AIR14.stacks.some(([,u,v])=>Math.max(Math.abs(x-u),Math.abs(y-v))<.9))return false;
   // Apply the existing visitor margin to the full cleaner sweep, including the drive housing.
   return !solar||!racks.some(([,a,b,w,d])=>x>a-.42-BRUSH11.extra&&x<a+w+.42+BRUSH11.extra&&y>b-.42-.198&&y<b+d+.42+.021);
 }
 function minimap(){
   return `<svg viewBox="-78 -55 156 133" class="zdeck" role="img" aria-label="Walking position on the level cover. North up.">${Terrain13.bermSVG()}
    ${Terrain13.world==='Earth'?AIR14.stacks.map(([k,x,y])=>`<circle cx="${x}" cy="${-y}" r="1.65" fill="#833a22" stroke="#fff" stroke-width=".5"/>`).join(''):''}
    <g style="font:700 5.5px Inter" fill="#20394a"><text x="-57" y="-40">W</text><text x="50" y="-40">E</text><text y="-47" x="57">N ↑</text><text y="77" x="-2">S</text></g>
    <g id="zghost"><circle r="4.1" fill="#fff" stroke="#173456" stroke-width=".7"/><path d="M0 -6 L3.3 3.6 L0 2.1 L-3.3 3.6Z" fill="#c03817"/></g></svg>`;
 }
 // Rails follow the seven-segment image trace, with no additional fences inside the plot.
 function fence(){
   const f=[],rail=['fence',[],[]],p=rail[1],tri=rail[2];
   for(let i=0;i<trail.length;i++){
      const [x,y]=trail[i],[a,b]=trail[(i+1)%trail.length],n=Math.ceil(Math.hypot(a-x,b-y)/5);
      for(let j=0;j<n;j++)f.push(['fence',x+(a-x)*j/n,y+(b-y)*j/n,.94,.115,.115,2.08]);
      for(let h of [.18,1.06,1.91]){
        const q=p.length/3;
        p.push(x,y,h,a,b,h,a,b,h+.075,x,y,h+.075);tri.push(q,q+1,q+2,q,q+2,q+3);
      }
   }
   return [...f,rail];
 }
 const perimeter=fence();
 function outer(world){
    const p=Terrain13.palettes[world];
    return {fence:'334652',...(world==='Earth'?{pad:'ac936c'}:{pad:p.sand,field:p.top,grass:p.dune,bank:p.bank0,edge:p.face,road:p.lane,track:p.basalt})};
 }
 function detail(s,world,solar){
    const cols=Terrain13.palettes[world],z=s.z,items=[];
    // Thin joints between individual modules on each tilted face.
    if(solar){
      const seam=['rail17',[],[]],v=seam[1],tri=seam[2];
      for(const [,x,y,w,d,n]of racks){
        for(let j=1;j<n;j++){
          const a=x+j*1.154-.01,b=v.length/3;
          v.push(a-.016,y,z+.697,a+.016,y,z+.697,a+.016,y+d-.0277,z+2.32,a-.016,y+d-.0277,z+2.32);
          tri.push(b,b+1,b+2,b,b+2,b+3);
        }
        items.push(['shade17',x+w/2,y+d+.41,z+.002,w,.84,.003]);
      }
      items.push(seam);
    }
    // A thin, deterministic surface pattern provides scale in first person.
    const grains=[['dustA',[],[]],['dustB',[],[]]];
    let seed=1743;
    function rnd(){seed=seed*16807%2147483647;return seed/2147483647}
    for(let j=0;j<5800;j++){
       const x=132*rnd()-66,y=111*rnd()-67;
       if(!inside(s.rim[0],x,y))continue;
       const [,v,t]=grains[j%2],n=v.length/3,w=.025+rnd()*.12,d=.018+rnd()*.06;
       v.push(x-w,y,z+.001,x,y-d,z+.001,x+w,y+d,z+.001);t.push(n,n+1,n+2);
    }
    return {items:items.concat(grains),colors:{dustA:cols.dust,dustB:cols.bank1,rail17:'ceebf5',shade17:cols.bank1}};
 }
 return {pin,free,inside,notice,sky,perimeter,outer,detail,minimap,trail};
})();
