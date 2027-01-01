'use strict';
const Structure19=(()=>{
 const base='primary-habitat/structure/',get=k=>document.getElementById('s19'+k);
 const packet=()=>outside(base+'ASTRO-USA_Structure19.pdf','Structure study','outline')+download(base+'Stage19-Review.zip','Review package');
 const menu=(k,title,vs,current)=>`<label>${title}<select id="s19${k}">${vs.map(([id,t])=>`<option value="${id}" ${id==current?'selected':''}>${t}</option>`).join('')}</select></label>`;
 const csv=(k,t)=>download(base+k+'.csv',t);
 const sheet=a=>`<section class="paper zafter"><h2>Earlier study · P10 geometry</h2>
 <p>Use P11 for current reviews. The earlier P10 assembly includes the full airlock divider and the revised side opening. The airlock archive also includes two closed air volumes for Stage 20. Keep air solids out of material takeoffs. Dimensions in STEP are millimeters.</p>
 <div class="zlinks">${a('#habitat/structure/p10','Earlier 20 mm model')}${packet()}${download(base+'ASTRO-USA_ZR7_P10.zip','ZR7 P10 · STEP')}${download(base+'Airlock-P10.zip','Lock and air volumes · STEP')}${download(base+'Shell-fields.zip','Stress fields and meshes')}${csv('Design-changes','Changes and open loads')}${csv('CFD-ports','CFD branch inputs')}${csv('References','Sources')}</div></section>`;
 const order=['Low limit','Lunar reference A','Lunar reference B','One atmosphere','High limit'];
 const colors=[[15,47,76],[26,98,126],[19,149,143],[163,199,137],[247,204,92],[223,112,48],[155,42,33]];
 function paint(canvas,record,scale,mesh){
    const c=canvas.getContext('2d'),{x,y,peak,grid,i}=record,ny=y.length-1;
    const X=v=>48+1104*(v-x[0])/(x.at(-1)-x[0]),Y=v=>57+532*(y.at(-1)-v)/(y.at(-1)-y[0]);
    c.fillStyle='#edf3f5';c.fillRect(0,0,1200,650);
    const palette=Array.from({length:201},(_,j)=>{
      let v=Math.sqrt(j/200)*5.9999,k=Math.floor(v);
      return 'rgb('+colors[k].map((a,z)=>Math.round(a+(colors[k+1][z]-a)*(v-k))).join(',')+')';
    });
    c.fillStyle='#fff';c.fillRect(48,57,1104,532);
    for(let j=0;j<i.length;j++){
        let s=Math.floor(i[j]/ny),t=i[j]%ny,x0=X(x[s]),y0=Y(y[t+1]),dx=X(x[s+1])-x0,dy=Y(y[t])-y0;
        c.fillStyle=palette[scale?Math.min(200,Math.round(grid[j]*20/peak)):0];c.fillRect(x0,y0,dx+.55,dy+.55);
        if(mesh){c.lineWidth=.6;c.strokeStyle='#ffffff65';c.strokeRect(x0,y0,dx,dy)}
    }
    c.fillStyle='#183549';c.font='bold 23px Inter, sans-serif';c.textAlign='left';c.fillText('North end',48,36);
    c.textAlign='right';c.fillText('South end',1152,626);c.textAlign='center';c.fillText('Crown',X(x.at(-1)/2),36);
    if(i.length<(x.length-1)*ny){c.fillStyle='#102f46';c.fillText('EVA',X(-.2),Y(1.365)+8)}
    c.fillStyle='#183549';c.fillText('Unwrapped circumference',600,626);
 }
 function lookup(k,env,state){return S19.Pressure.find(r=>r[0]===k&&r[1]===env&&r[2]===order[state]);}
 function page({frame,fmt,metrics,a}){
    frame('Earlier structural review · P10','structure',`<div class="e16 b18 s19">
      <div class="s19alert"><b>Archived P10 cases. ${a('#habitat/structure','Return to the reinforced P11 shell')} Pressure rating remains open.</b> These are linear simulations of individual components. At Purdue, keep the mock-up at room pressure. No pressure test or occupancy is authorized.</div>
      <div class="e16options">
       ${menu('part','Shell section',[['Band','EVA · thicker edge'],['Cut','EVA · plain opening'],['Plain','Lock · no opening'],['Bay','Room barrel']],'Band')}
       ${menu('pin','Inside · absolute',[[0,'0.5 atm'],[1,'8.2 psia · lunar A'],[2,'10.2 psia · lunar B'],[3,'1 atm'],[4,'2 atm']],4)}
       ${menu('env','Outside · absolute',[['Vacuum','Vacuum · 0 kPa'],['Standard Earth','Earth · 1 atm'],['Zucrow proxy','Zucrow · 99.2 kPa'],['Mars low','Mars · 0.6 kPa'],['Mars high','Mars · 1 kPa']],'Vacuum')}
       ${menu('mesh','Display',[['smooth','Stress field'],['grid','Stress and mesh']],'smooth')}
      </div>
      <div class="e16cards" id="s19result" aria-live="polite"></div>
      <div class="zgrid"><section class="paper s19plot"><div class="zey" id="s19title"></div><h2>Stress around the shell</h2>
      <canvas width="1200" height="650" id="s19canvas" role="img" aria-label="Unwrapped cylindrical shell, equivalent stress by element"></canvas>
      <div class="s19color"></div><div class="s19legend" id="s19key"></div>
      <p id="s19description"></p><div class="zlinks">${csv('Pressure','100 gas cases')}${csv('Mesh','Mesh sensitivity')}${csv('Materials','Material trials')}${a('#habitat/pressure','Pressure forces')}</div></section>
      <aside class="zpanel"><div class="zey">External pressure</div><h2 id="s19heading"></h2><div id="s19check"></div>
      <p id="s19warn"></p><p>The ring model omits openings, supports, closed ends, imperfections and plasticity. A pressure rating needs nonlinear analysis, measured material and joint properties, independent engineering review and controlled qualification.</p>
      <div class="zlinks">${csv('Stability','Ring modes')}${csv('Connections','Interface forces')}</div></aside></div>
      <section class="paper zafter"><div class="zey">Design change   /   Outer airlock</div><h2>What changed for airflow analysis</h2>
      <div class="b18banks"><div><b>Divider</b><strong>Full circular section</strong><span>The floor and overhead ducts stop on each side. The closed center hatch spans the opening.</span></div>
      <div><b>EVA port</b><strong>1.20 × 2.10 m clear</strong><span>A frame envelope surrounds the neck. The north rover door still uses the same outer lock.</span></div>
      <div><b>CFD starting volumes</b><strong>24.94 / 25.78 m³</strong><span>Inner / outer air space above the deck. Equipment and duct details remain open.</span></div></div>
      <p>At 2 atm against vacuum, the east door transfers 510.68 kN. The thicker edge reduces modeled distortion. Its calculated peak stress changes with mesh size, so final reinforcement, corner radii and connections remain open. The CAD frame reserves space. The analysis uses an equivalent band.</p>
      <div class="zlinks">${download(base+'Airlock-P10.zip','P10 detail and air volumes')}${a('#habitat/assembly/rover','Rover and EVA doors')}${a('#habitat/air','Air systems')}${a('#plan/queue','Next review · airflow CFD')}</div></section>
      <section class="paper zafter"><div class="zey">Independent gravity and cover study</div><h2>Where the weight goes</h2>
      <div class="e16options">${menu('world','Destination',[['Earth','Purdue · Earth'],['Moon','Moon'],['Mars','Mars']],'Earth')}${menu('cover','Depth above hub',[[0,'Exposed'],[12,'12 inches'],[36,'36 inches']],36)}
      ${menu('layout','Bay layout',[['ZR7','ZR7 · 82 bays'],['ZR1','ZR1 · 40 bays']],'ZR7')}
      ${menu('path','Room loading',[],0)}</div>
      <div id="s19ground"></div><div class="zlinks">${a('#site/zucrow/cover','Original level mound')}${csv('Cover-FE','Gravity cases')}${csv('Bridge','Bridge supports')}${csv('Footings','Bearing trials')}${csv('Tables','PV actions')}${csv('Yard','Separate yard study')}</div></section>
      <section class="paper zafter"><div class="zey">Radiation transport   /   ZR7</div><h2>How openings affect cover</h2>
      <div id="s19radiation"></div><p>The simple silica model tracks primary protons crossing an overhead slab. The fractions exclude walls, terrain, the atmosphere, heavy ions and secondary radiation. Interactions in shielding can produce secondary neutrons. A coupled radiation calculation is still needed for crew dose and shelter selection.</p>
      <div class="zlinks">${csv('Transport','Solar event and cosmic ray probes')}${csv('Sightlines','Openings and sight lines')}${a('#habitat/battery/moon','Lunar night and future power')}</div></section>
      ${sheet(a)}</div>`,packet());
    function update(){
       const k=get('part').value,r=lookup(k,get('env').value,+get('pin').value),p=+r[5],inward=p<0,wing=k==='Bay',v=SHELL19[k].Vacuum2,scale=Math.abs(p)/202.65;
       get('result').innerHTML=[['Pressure difference',fmt(p,2)+' kPa',inward?'Inward':p?'Outward':'Balanced'],['Closed end force',fmt(Math.abs(r[7]),1)+' kN',wing?'2.03 m radius':'1.88 m radius'],['Peak equivalent stress',fmt(r[9],1)+' MPa','Linear estimate'],['Peak displacement',fmt(r[12],2)+' mm','Gas load only']].map(([l,n,s])=>`<div><span>${l}</span><strong>${n}</strong><small>${s}</small></div>`).join('');
       get('title').textContent=fmt(v.grid.length,0)+' finite elements · 20 mm aluminum trial';
       paint(get('canvas'),v,scale,get('mesh').value==='grid');
       get('key').innerHTML=[0,.25,.5,.75,1].map(i=>`<span>${fmt(v.peak*scale*i*i,1)}${i===1?' MPa':''}</span>`).join('');
       get('description').textContent=(k==='Band'?'A 200 mm wide band doubles the nominal wall thickness around the opening. ':k==='Cut'?'The white space is the opening for the east EVA door. ':wing?'Two ideal circular supports restrain the room barrel. ':'The continuous lock is a reference for the effect of cutting the port. ')+'Colors rescale to this case. Each cell shows the larger inner or outer surface von Mises stress at its center. The peak is sensitive to idealized corners and restraints.';
       let b=S19.Stability.find(row=>row[0]===(wing?'Room or hub':'Lock')&&row[2]==='Al'&&+row[3]===20),cr=+b[5];
       get('heading').textContent=inward?(Math.abs(p)>=cr?'Inward load exceeds estimate':'Check collapse separately'):'Load reversal matters';
       get('check').innerHTML=metrics([['Inward pressure',fmt(Math.max(0,-p),2)+' kPa'],['Ideal ring estimate',fmt(cr,2)+' kPa'],['95th percentile stress',fmt(r[10],1)+' MPa'],['Nominal door force',fmt(Math.abs(r[8]),1)+' kN']]);
       get('warn').textContent=inward?'The selected pressure pushes the shell inward. Elastic stress alone cannot predict collapse.':'With 0.5 atm inside at sea level, the 50.66 kPa inward load exceeds the ideal 20 mm aluminum ring estimate. Compare that case before considering any hardware.';
    }
    function ground(){
       const w=get('world').value,d=+get('cover').value,k=get('layout').value,label=get('path').value;
       const L=S19.Layouts.find(t=>t[0]===k&&t[1]===w&&+t[2]===d),m=S19['Cover-FE'].find(t=>t[0]===w&&+t[1]===d&&t[2]===label&&+t[3]===101.325),b=S19.Bridge.find(t=>t[0]===w&&+t[1]===d&&t[2]==='Nominal'&&+t[3]===5.5);
       get('ground').innerHTML=`<p>These cases use 1 atm absolute inside, with ${w==='Earth'?'1 atm':w==='Moon'?'vacuum':'0.6 kPa'} outside. The controls above the pressure map are independent. Both layouts share this representative room section.</p>
       <div class="b18banks"><div><b>Bay footprint only</b><strong>${fmt(L[6],1)} m²</strong><span>${L[3]} rooms · ${L[4]} farm bays</span></div>
       <div><b>Room crown</b><strong>${fmt(L[8],2)} kPa</strong><span>${d?fmt(m[6],4)+' m direct fill':'No cover load'}</span></div>
       <div><b>Selected load path</b><strong>${fmt(m[14],2)} mm</strong><span>Peak motion · ${fmt(m[11],1)} MPa peak</span></div></div>
       <p>${d?'A bridge that carries the soil separately puts '+fmt(L[10],1)+' tonnes over the projected bay areas, versus '+fmt(L[9],1)+' tonnes using the deeper direct crown column. This comparison excludes shoulders, hub and galleries. A trial 5.5 m span gives '+fmt(b[6],1)+' kN per interior support. The resulting level crest at '+fmt(b[4],4)+' m is 0.92 m higher than the original mound. Recheck the rim, solar racks, risers, drainage, access and foundations before changing the site model.':'The exposed case has no cover or upper panels. Settlement is a separate imposed movement at one support.'}</p>
       <p>The direct case places soil on the shell. The separate case keeps it off the shell. Neither case uses soil weight to cancel gas pressure. The proposed 50 × 60 m crew yard remains separate from the 110 × 120 m rover course.</p>`;
       const rr=S19.Sightlines.filter(t=>t[0]===w&&+t[1]===d);
       get('radiation').innerHTML=`<p>${w} · ${d?d+' inches on the trial support deck':'exposed'} · The same ZR7 perimeter is used for all destinations. The percentages show directions with a clear path past the soil, weighted by projected area.</p><div class="s19bars">${rr.map(r=>`<div><label>${r[2]}</label><span><i style="width:${+r[6]}%"></i></span><b>${fmt(r[6],1)}%</b></div>`).join('')}</div>`;
    }
    function options(){
       const choices=['Separate','Settlement',...(+get('cover').value?['Direct','Half placement','Lateral',...(get('world').value==='Earth'?['Drain blocked']:[])]:[])];
       const old=get('path').value;
       get('path').innerHTML=choices.map(k=>`<option value="${k}" ${old===k?'selected':''}>${k==='Separate'?'No soil on shell':k==='Settlement'?'5 mm settlement':k}</option>`).join('');ground();
    }
    for(const id of ['pin','part','env','mesh'])get(id).onchange=update;
    for(const id of ['world','cover','layout'])get(id).onchange=options;
    get('path').onchange=ground;options();update();
 }
 return {page,sheet,lookup};
})();
