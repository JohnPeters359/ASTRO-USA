
'use strict';
// Profiles are historical mission planning aids. Null always means unverified.
const LaunchMath=(()=>{
 function minGap(profile,z,d){
  for(let i=1;i<profile.length;i++){
   const [x,r]=profile[i-1],[x1,r1]=profile[i];
   if(z>=x&&z<=x1)return 1000*(r+(z-x)*(r1-r)/(x1-x)-d/2);
  }
  return null;
 }
 function evaluate(p,r,kg,kit,length=p.l){
  const {a,limits:L,ss,ng}=LAUNCH;
  const d=p.d+2*r,h=length+2*a.end,top=h+a.below;
  const m=Number.isFinite(kg)&&kg>0?kg*(1+kit):null;
  const delta=x=>m===null?null:x-m;
  return {d,length:h,top,road:(p.code==='S'?p.outD*Math.sin(Math.PI/a.sectors):p.d)+2*r,cg:a.below+h/2,
    m,ss:minGap(ss,top,d),ng:minGap(ng,top,d),ngMass:delta(L.ng),ngTLI:delta(L.ngtli),fh:delta(L.f2),lo:delta(L.moon[0]),hi:delta(L.moon[1])};
 }
 function section(d,w,t){
  const diag=Math.hypot(w,LAUNCH.a.height),id=d-2*t;
  return {diag,id,margin:500*(id-diag),gap:LAUNCH.a.pitch-d};
 }
 return {evaluate,section};
})();
