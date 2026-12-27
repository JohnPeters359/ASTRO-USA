'use strict';
// Deterministic screening calculations. Inputs and provenance appear in the brief.
const Field = (() => {
 const acre=4046.8564224, base={site:acre,case:1,decks:2,tiers:3,bays:4,wet:false,roof:0,reserve:600,extra:0,ratio:.52,gcr:.4,field:0};
 const plots=[[373,351],[411,368],[442,373],[556,376],[560,401],[565,415],[565,476],[571,522],[534,535],[514,547],[472,538],[439,525],[410,503],[388,476],[373,441],[369,405]];
 const gross=Math.abs(plots.reduce((a,[x,y],i)=>{const [u,v]=plots[(i+1)%plots.length];return a+x*v-y*u},0)/2)*(80/187)**2;
 function estimate(input={}){
  const s={...base,...input},[canopy,lights]=[[129.43,613.81],[561,1978.6]][s.case],ft=.09290304;
  const wall=s.bays*2*.45*s.tiers,cell=2*6*.60*s.tiers;
  const core=Math.ceil(((1800-120)*ft+wall/s.tiers)/(3.2*7.2*.70));
  const farm=Math.max(Math.ceil(300*ft/(3.2*7.2*.70)),Math.ceil((canopy-wall)/cell));
  const count=core+farm+1;
  // Keep medical and utilities on grade. Reserve one segregated fungal bay.
  const ground=Math.max(Math.ceil(count/s.decks),4+1+(s.wet?0:farm));
  const projection=ground*8.5*4.3, footprint=projection+5.49*4+Math.PI*(4.3/2)**2;
  const roofArea=projection*s.roof/100,gen=(lights+s.extra)*s.ratio;
  const onSite=Math.max(0,s.site-s.reserve-footprint),need=Math.max(0,gen/.19-roofArea)/s.gcr;
  const pvLand=onSite+s.field,available=(roofArea+pvLand*s.gcr)*.19;
  return {s,canopy,lights,wall,cell,core,farm,count,ground,footprint,roofArea,gen,onSite,need,available,capacity:cell*farm+wall,
   buildingGap:Math.max(0,footprint+s.reserve-s.site),short:Math.max(0,need-pvLand),area:footprint+need+s.reserve,covered:Math.min(100,100*available/gen)};
 }
 const demand=days=>[6*days,6*3035*days,16155*days,4.92*days,6.24*days,15*days,2.4*days,48*days];
 // Smooth periodic test traces, one common synthetic timestamp. No hazard thresholds.
 const dt=2, p0=99.2, liters=8.31446*295.15/p0, airflow=3000*.09290304*2.4*.65;
 function values(t){
   const a=t*Math.PI/720, b=t*Math.PI/120, drift=Math.sin(.037*t)+.39*Math.cos(.22*t),
     air=airflow*(1+.045*Math.cos(b)), x=liters*6/24/1000/air;
   return [p0+.03*Math.sin(a)+.004*drift,20.95-100*(820/32)*x+.0012*drift,
    420+1e6*(1040/44.01)*x+3*drift,44+2*Math.sin(a)+.23*drift,21+.4*Math.sin(a-1)+.04*drift,
    22+.52*Math.sin(a)+.05*drift,23.5+1.3*Math.sin(a-.55)+.08*drift,63-4*Math.sin(a-.55)+.4*drift,
    24+.8*Math.sin(a-.4)+.06*drift,82-10*((t%360+360)%360)/360,
    .35+.1*Math.sin(a),20-2.4*Math.exp(-((1+Math.cos(b))*14))+.04*drift];
 }
 return {estimate,base,acre,plots,gross,demand,values,dt};
})();
