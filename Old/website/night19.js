'use strict';
const Night19=(()=>{
 const root='primary-habitat/structure/';
 function describe(d,fmt){
   const v=LUNAR19[d].nights,night=v.reduce((a,b)=>a[2]>b[2]?a:b),peak=Math.max(...v.map(n=>n[4])),stress=Math.max(...v.map(n=>n[5])),core=Math.max(...v.map(n=>n[7]));
   const power=x=>fmt(x,1)+' kW';
   return `<section class="paper zafter n19why"><div class="zey">Future lunar surface option   /   No fission power in the model</div>
    <h2>Could fission carry a lunar night?</h2>
    <p>A surface power plant could produce electricity while the panels are dark. NASA and DOE demonstrated a small fission system on the ground in the KRUSTY test. In KRUSTY, Stirling engines converted heat from fission to electricity and the system responded to changes in demand. This process needs no sunlight. The test supports the principle. A lunar installation at this habitat’s scale still needs demonstration.</p>
    <div class="b18banks">${[['Highest night demand',fmt(night[2]/1000,2)+' MWh',night[1]+' hours without solar'],['Average at full operation',power(night[3]),power(peak)+' peak across all nights'],['Isolated core',power(core),'Peak with farms off']].map(([t,x,n])=>`<div><b>${t}</b><strong>${x}</strong><span>${n}</span></div>`).join('')}</div>
    <p>The night total and average use the ${+d?d+'-inch':'exposed'} reference layout with all 66 farm bays on their normal schedules. The isolated core is a separate emergency case. For scale, NASA’s proposed Lunar Reactor-1 targets 20 kW of electricity. This night’s average load is ${fmt(night[3]/20,1)} times that target, before any delivery losses. No NASA unit is assigned to ASTRO-USA.</p>
    <p>A future lunar base could expand its own generating capacity by connecting multiple independent units to a shared grid or by deploying a larger plant. During daylight the solar array could meet part of the load and recharge storage. After sunset a dedicated fission source could carry the steady demand while batteries handle brief peaks. With a buffer battery it would need to average at least ${power(night[3])} delivered over that ${night[1]}-hour night to finish at the same charge, plus losses. Without battery support it would need to follow the peaks. Severe demand reaches ${power(stress)} at night.</p>
    <p>Account for conversion and cable losses, cooling, maintenance and a source outage. A site study would also need to address transport, separation, shielding, heat rejection in vacuum and independent safety review. Keep solar and protected batteries available for failures. The alternate supply selector is a separate generic backup test.</p>
    <div class="zlinks">${outside(root+'ASTRO-USA_Structure19.pdf#page=7','Night analysis · page 7')}${outside('https://www.nasa.gov/technology/nasa-seeks-partners-to-design-first-nuclear-reactor-for-the-moon/','NASA · Lunar Reactor-1') }${outside('https://ntrs.nasa.gov/citations/20180007748','NASA · KRUSTY ground test')}${download(root+'Night-demand.csv','Night loads')}${download(root+'Lunar-night.csv','All 12 cycles')}</div></section>`;
 }
 function draw(d,label,cycle,cap,fmt){
    const all=LUNAR19[d].trace[label],rows=cycle?all.slice(cycle-1,cycle):all;
    const n=rows.reduce((a,r)=>a+r[0],0),x=i=>66+i*674/n,y=k=>243-196*k/cap;
    let step=0,low=cap,high=0,spent=0,empty=0;
    const points=[[0,rows[0][1]]],sun=[];
    for(const [duration,initial,peak,count,energy,k]of rows){
        high=Math.max(high,initial,peak);low=Math.min(low,initial,...k.map(p=>p[1]));spent+=energy;empty+=count;
        for(let j=0;j<k.length;j++){
            const [t,u,lit]=k[j];points.push([step+t,u]);
            if(lit&&(!j||!k[j-1][2])){
               const end=k.slice(j+1).find(r=>!r[2]);
               sun.push([x(step+t-1),x(step+(end?end[0]-1:duration))]);
            }
        }
        step+=duration;
    }
    const axis=cycle?[0,4,8,12,16,20,24,28].map(i=>[x(i*24),i]):rows.map((r,i)=>[x(n*(i+.5)/12),i+1]);
    const pts=points.map(([i,v])=>x(i).toFixed(2)+','+y(v).toFixed(2)).join(' ');
    return `<div class="b18key n19legend"><span>Stored energy</span><span>Sunlight</span><span>Darkness</span></div>
    <svg viewBox="0 0 760 300" role="img" aria-label="Stored energy in MWh across ${n} hours. Peak ${fmt(high/1000,2)} MWh. Empty in ${empty} hours.">
      <text x="66" y="28">Accessible charge · MWh</text><rect x="66" y="47" width="674" height="196" fill="#e5edf4"/>
      ${sun.map(([a,b])=>`<rect x="${a}" y="47" width="${b-a}" height="196" fill="#fff1c5"/>`).join('')}
      ${[0,.25,.5,.75,1].map(f=>`<path d="M66 ${y(f*cap)}H740" stroke="#bbcad1" stroke-dasharray="4 3"/><text x="58" y="${y(f*cap)+5}" text-anchor="end">${fmt(f*cap/1000,1)}</text>`).join('')}
      <polyline fill="none" points="${pts}" stroke="#00675f" stroke-width="3" stroke-linejoin="round"/>
      ${axis.map(([a,t])=>`<text x="${a}" y="266" text-anchor="middle">${t}</text>`).join('')}
      <text x="402" y="293" text-anchor="middle">${cycle?'Elapsed Earth days':'Lunar day and night cycles'}</text></svg>
      <p><b>${fmt(spent/1000,2)} MWh delivered by the working battery.</b> Charge ranged from ${fmt(low/1000,2)} to ${fmt(high/1000,2)} MWh. It reached its lower limit in ${fmt(empty,0)} of ${fmt(n,0)} hours.</p>
      <p>${spent>0?'The previous chart connected the lowest charge in each period. A zero minimum can hide an entire day of charging and discharging.':'Without any generation, the repeating record starts and ends with no working energy left.'} “Backup used” counts only a separate source. No fission generation is included.</p>`;
 }
 return {draw,describe};
})();
