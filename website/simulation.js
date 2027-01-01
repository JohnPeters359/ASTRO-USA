const Field=(()=>{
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
 return {values,dt};
})();
