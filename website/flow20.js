'use strict';
// All views sample precomputed P11 gas cells. The page sends no commands to equipment.
const Flow20=(()=>{
 const root='primary-habitat/flow/',get=(f,title)=>download(root+f,title),pdf=()=>outside(root+'ASTRO-USA_Airflow20.pdf','Airflow report','outline'),docs=()=>pdf()+get('Stage20-Review.zip','Review package');
 const id=k=>document.getElementById('cf'+k);
 const rooms={'C-A5':'Exercise bay','U-A3':'Sleep cabin','U-B4':'Dining room',HUB:'Central hub','F-W01':'Wheat · two tiers','F-W05':'Turnip greens · three tiers',Inner:'Inner lock',Outer:'Outer lock',Open:'Both locks · divider open'};
 const options={A:'Train A',B:'Train B',half:'Half flow',off:'All fans off',short:'Nearby return','dryer off':'Dryer off · main on',bridge:'Inner train only'};
 const names={4:['CO₂ · one-hour average','mmHg',2],5:['Moisture · 60 min','% at 22 °C',1],8:['Air speed','m/s',3],3:['Temperature rise','K',2],6:['Original air · 60 min','%',1],7:['Outer air · 60 min','%',1]};
 const planes={long:[1,2,0,'Length','Height','Across'],plan:[1,0,2,'Length','Width','Height'],end:[0,2,1,'Width','Height','Along']};
 const modes={long:'Longitudinal',plan:'Plan',end:'Cross section'};
 const stops=[[20,50,94],[31,100,154],[20,155,159],[111,202,158],[248,213,105],[238,132,59],[175,44,48]];
 const entry=Object.entries(FIELDS20);
 function unpack(obj){
   const raw=atob(obj.grid),n=raw.length/9,v=new Float32Array(n*9);
   const dims=obj.dim,step=[dims[1]*dims[2],dims[2],1];
   let max=0;
   for(let i=0;i<n;i++){
     const j=9*i;if(!raw.charCodeAt(j))continue;
     for(let a=0;a<8;a++){
       const code=raw.charCodeAt(j+a+1),[l,h]=obj.scale[a],d=(code-127)/127;
       v[j+a]=a<3?Math.sign(d)*d*d*h:l+code*(h-l)/255;
     }
     v[j+8]=Math.hypot(v[j],v[j+1],v[j+2]);max=Math.max(max,v[j+8]);
   }
   return {raw,v,step,dims,max};
 }
 function fieldRange(d,k,o){
   if(k===8)return [0,d.max];
   if(k===4)return [+o.r['Min cell 1h mmHg']<1.999?Math.min(1.8,+o.r['Min cell 1h mmHg']):2,Math.max(2.5,+o.r['Peak cell 1h mmHg'])];
   if(k===5)return [50,100];
   if(k===3)return [0,Math.max(.1,+o.r['Peak delta K'])];
   return [0,100];
 }
 const items=o=>Object.entries(o).map(([k,n])=>`<option value="${k}">${n}</option>`).join('');
 const sel=(k,n,o)=>`<label>${n}<select id="cf${k}">${items(o)}</select></label>`;
 const sheet=a=>`<section class="paper zafter"><div class="zey">Stage 20 · Ventilation</div><h2>Airflow inside P11</h2><p>Explore the cabin, exercise and dining spaces, central hub, crop bays and both airlock chambers. The STEP overlay contains 624 proposed flow planes at the P11 origin.</p><div class="zlinks">${a('#habitat/whole','Whole assembly FEA and CFD')}${a('#habitat/flow','Open room study') }${docs()}${get('P11-Flow-planes.zip','Grille STEP') }${get('Terminals.csv','Terminal schedule') }${get('Flow-Crew.zip','Crew VTK') }${get('Flow-Lock.zip','Airlock VTK') }${get('Flow-Farm.zip','Farm VTK')}</div></section>`;
 function page({frame,fmt,metrics,a},detail){
  frame('Airflow inside P11','flow',`<div class="c20">
   <div class="cfpresets"><a class="textlink" href="#habitat/whole/Duty">Whole habitat CFD</a><span>Compare</span><button data-cf="gym-A">Exercise</button><button data-cf="gym-off">Fan failure</button><button data-cf="wheat-dryer-off">Dryer failure</button><button data-cf="door-A">Open divider</button><button data-cf="bunk-luna-a">Lunar cabin</button></div>
   <div class="cfsel">${sel('zone','Location',rooms)}${sel('run','Operating case',{})}${sel('quantity','Field',{})}${sel('plane','View',modes)}</div>
   <div class="zgrid">
    <section class="paper cfmap"><div class="zey" id="cfcode"></div><h2 id="cfheading"></h2>
    <div class="cfchart"><canvas id="cfmap" width="1160" height="572" role="img" aria-label="Selected cross section with colored CFD cells and in-plane flow arrows"></canvas><div id="cfprobe" aria-live="off"></div></div>
    <div class="cflegend"></div><div id="cfscale"></div>
    <div class="cfslice"><label for="cfslice" id="cfaxis"></label><input type="range" id="cfslice" min="0" step="1" aria-label="Move slice through the air volume"><button id="cfpeak">Peak slice</button></div>
    <p id="cfexplain"></p><p class="cfsmall">Arrows show the direction of the mean velocity in this slice. S and R mark nearby supply and return planes. Hatch marks identify porous foliage. Dark cells are outside the modeled air.</p></section>
    <aside class="zpanel"><div class="zey">Entire selected volume</div><h2 id="cfsummary"></h2><div id="cfmetrics"></div><p id="cfnotice" role="status"></p>
    <div class="zlinks" id="cfdownload"></div></aside>
   </div>
   <section class="paper zafter"><div class="zey">Same room · different operating conditions</div><h2>Compare the full hour</h2><div class="cftable"><table><thead><tr><th>Case</th><th>Main m³/h</th><th>Dryer m³/h</th><th>Peak cell CO₂<br>mmHg</th><th>Peak moisture<br>at 22 °C</th><th>Original air<br>remaining</th></tr></thead><tbody id="cfrows"></tbody></table></div>
    <p>CO₂ is the highest first-hour mean among cells. Moisture and tracer are end values. The last column averages the volume. Color ranges can change between cases. Use the table for comparisons.</p></section>
   <div class="zgrid"><section class="paper"><div class="zey">How to read the results</div><h2>Circulation and exposure</h2>
   <p>The model starts at 22 °C, 50% relative humidity and 2 mmHg CO₂. It resolves a 90-second flow and heat transient, then holds the average velocity from the final 30 seconds fixed while it transports gases for an hour. Real fans, diffusers, crop drag and heat removal need measurements.</p>
   <p>NASA uses 3 mmHg as a one-hour cabin CO₂ limit. This comparison highlights local cells. It cannot establish personal exposure or safe occupancy. The moisture view reports vapor relative to saturation at 22 °C. Red at 100% indicates that condensation could start. The model does not predict liquid water.</p>
   <p>The 31 operating cases have 21 numerical comparisons and six additional failure checks. In the added checks, the highest exercise cell with no forced flow ranged from 3.13 to 3.15 mmHg. Wheat reached the saturation reference in 23.5 to 26 minutes with its dryer off. Mesh pitch, time step, startup length and mixing strength can change local peaks. No opening or support was added to the pressure shell.</p>
   <div class="zlinks">${get('Failure-sensitivity.csv','Failure checks') }${get('Mixed-check.csv','Room averages') }${get('Sensitivity.csv','Mesh and timing') }${get('Iteration.csv','Velocity history') }${get('Balance.csv','Scalar balances') }${outside('https://www.nasa.gov/ochmo-tb-004-carbon-dioxide-2/','NASA CO₂ guidance','outline')}</div></section>
   <aside class="zpanel"><div class="zey">Airlock exchange</div><h2>One shared outer volume</h2>
   <p>The original estimate was 20.09 m³. The revised gas solid gives 24.84 m³ in the outer chamber and 24.00 m³ in the inner chamber before people or loose gear. One complete outer cycle at 95% recovery loses the equivalent of 1.24 m³ of cabin gas. Count each cycle once across the rover and EVA routes.</p>
   <p>Open-divider runs assume equal pressures with both exterior doors shut. The mean marker in the inner chamber peaks at 29.8% with both loops available and 38.0% with only the inner loop. Pressure cycling, depressurization and dust removal require separate testing.</p>
   <div class="zlinks">${a('#habitat/air/inventory','Gas and makeup') }${a('#habitat/air/backup','72-hour reserve') }${a('#habitat/structure','Shell loads') }${get('P11-Flow-planes.zip','Plane STEP') }${get('Exchange.csv','Exchange cases')}</div></aside></div>
   </div>`,docs());
  let o,d,zone,run,k,plane,selected;
  const name=(key,q)=>key==='bunk-isothermal'?'No buoyancy':q.r.World==='Earth'?options[q.r.Mode]:q.r.World==='Mars'?'Mars · 70.3 kPa':q.r.World==='Moon A'?'Moon · 8.2 psia':'Moon · 10.2 psia';
  const display=(n,k)=>k===5&&n>=100?'≥100%':fmt(n,names[k][2])+' '+names[k][1];
  
  function draw(){
    const [i,j,a,xLabel,yLabel,label]=plane,h=o.h,f=+id('slice').value,c=id('map'),g=c.getContext('2d'),W=c.width,H=c.height;
    const [lo,hi]=fieldRange(d,k,o),w=d.dims[i],b=d.dims[j],s=Math.min((W-140)/w,(H-124)/b),l=(W-s*w)/2,top=(H-s*b)/2;
    const X=x=>l+(x+.5)*s,Y=y=>top+s*(b-y-.5);
    const ix=(x,y)=>9*(x*d.step[i]+y*d.step[j]+f*d.step[a]);
    const at=(i,n)=>o.start[i]+n*h;
    id('axis').textContent=label+' '+fmt(at(a,f),2)+' m';
    id('slice').setAttribute('aria-valuetext',id('axis').textContent);
    g.fillStyle='#0e2538';g.fillRect(0,0,W,H);
    g.font='600 23px Inter, sans-serif';g.fillStyle='#c9dce6';g.textAlign='center';
    g.fillText(xLabel+'  '+fmt(w*h,2)+' m',W/2,H-15);
    g.save();g.translate(l-22,H/2);g.rotate(-Math.PI/2);g.fillText(yLabel+'  '+fmt(b*h,2)+' m',0,0);g.restore();
    const palette=v=>{
      const z=Math.max(0,Math.min(5.9999,6*(v-lo)/(hi-lo||1))),idx=Math.floor(z);
      return 'rgb('+stops[idx].map((n,a)=>Math.round(n+(stops[idx+1][a]-n)*(z-idx))).join(',')+')';
    };
    for(let x=0;x<w;x++)for(let y=0;y<b;y++){
       const n=ix(x,y);if(!d.raw.charCodeAt(n))continue;
       const u=X(x),v=Y(y);
       g.fillStyle=palette(d.v[n+k]);g.fillRect(u-s/2,v-s/2,s+.55,s+.55);
       if(d.raw.charCodeAt(n)===2){
         g.strokeStyle='rgba(6,26,33,.3)';g.lineWidth=1.7;
         g.beginPath();g.moveTo(u-s/2,v+s/2);g.lineTo(u+s/2,v-s/2);g.stroke();
       }
    }
    for(let x=1;x<w;x+=2)for(let y=1;y<b;y+=2){
       const n=ix(x,y),u=d.v[n+i],v=-d.v[n+j],m=Math.hypot(u,v);
       if(!d.raw.charCodeAt(n)||m<.002)continue;
       g.save();g.translate(X(x),Y(y));g.rotate(Math.atan2(v,u));
       const r=Math.min(s*.72,6+80*m);
       for(const [col,width]of [['rgba(0,20,39,.62)',5],['#fff',2.55]]){
        g.lineWidth=width;g.strokeStyle=col;g.beginPath();g.moveTo(-r,0);g.lineTo(r,0);g.lineTo(.4*r,-.44*r);g.moveTo(r,0);g.lineTo(.4*r,.44*r);g.stroke();
       }g.restore();
    }
    for(const pair of o.ports)for(let h0=0;h0<2;h0++){
       const p=pair.slice(3+3*h0,6+3*h0);
       if(Math.abs(p[a]-at(a,f))>.24)continue;
       const u=X((p[i]-o.start[i])/h),v=Y((p[j]-o.start[j])/h);
       g.fillStyle=h0?'#ffbb64':'#6cedeb';g.strokeStyle='#152c43';g.lineWidth=3;g.beginPath();g.arc(u,v,17,0,Math.PI*2);g.fill();g.stroke();g.fillStyle='#102940';g.font='bold 22px Inter,sans-serif';g.fillText(h0?'R':'S',u,v+8);
    }
    id('scale').innerHTML=[0,.25,.5,.75,1].map(p=>`<span>${fmt(lo+p*(hi-lo),names[k][2])}</span>`).join('');
    const help='Point to a cell to inspect its value · '+names[k][1];
    id('probe').textContent=help;
    c.onpointermove=c.onpointerdown=e=>{
      const box=c.getBoundingClientRect(),x=Math.floor(((e.clientX-box.left)*W/box.width-l)/s),y=b-1-Math.floor(((e.clientY-box.top)*H/box.height-top)/s);
      const n=ix(x,y);
      id('probe').textContent=x<0||x>=w||y<0||y>=b||!d.raw.charCodeAt(n)?help:fmt(at(i,x),2)+' m  /  '+fmt(at(j,y),2)+' m   ·   '+display(d.v[n+k],k);
    };
    c.onpointerleave=()=>id('probe').textContent=help;
  }
  function slice(peak=true){
    k=+id('quantity').value;plane=planes[id('plane').value];
    const a=plane[2];let pos=Math.floor(d.dims[a]/2);
    if(peak){
       let high=-Infinity;
       for(let j=0;j<d.raw.length;j+=9)if(d.raw.charCodeAt(j)&&d.v[j+k]>high){high=d.v[j+k];pos=Math.floor(j/9/d.step[a])%d.dims[a]}
    }
    id('slice').max=d.dims[a]-1;id('slice').value=pos;
    id('heading').textContent=names[k][0]+' · '+names[k][1];
    id('explain').textContent=({4:'Each cell averages CO₂ over the same 60 minutes. A local maximum near a source can exceed the room mean.',5:'A 22 °C reference keeps the comparison consistent. Saturation is the limit of this vapor calculation.',6:'All air is marked at startup. Conditioned main supply enters unmarked. A dryer returns the marker with its air.',7:'Initially only the outer chamber is marked. The divider opens at equal pressure. Both exterior hatches stay shut.',8:'Speed includes all three directions. Arrows project only the two components visible in this view.',3:'Temperature rise above the 22 °C start, averaged over the final 30 seconds of the 90-second flow calculation.'})[k];
    draw();
  }
  function result(key,field){
    run=key;o=FIELDS20[key];d=unpack(o);const r=o.r;
    const target=field??(id('quantity').value||'4');
    id('quantity').innerHTML=items(Object.fromEntries([4,5,8,3,6,...(zone==='Open'?[7]:[])].map(i=>[i,names[i][0]])));
    id('quantity').value=target==7&&zone!=='Open'?'4':target;
    id('code').textContent=(zone==='Open'?'Airlock':zone)+'  /  '+name(key,o)+'  /  '+fmt(r.Cells,0)+' cells';
    id('summary').textContent=rooms[zone];
    const rows=[['Main supply',fmt(r['Supply m3h'],0)+' m³/h'],['Local dryer',fmt(r['Dryer m3h'],0)+' m³/h'],['Room mean CO₂',fmt(r['Mean 1h mmHg'],2)+' mmHg'],['Peak cell CO₂',fmt(r['Peak cell 1h mmHg'],2)+' mmHg'],['Peak moisture at 22 °C',r['First sat s']?'Saturation by '+fmt(r['First sat s']/60,1)+' min':fmt(r['Peak RH22 pct'],1)+'%'],['Mean air speed',fmt(r['Mean speed mps'],3)+' m/s'],['Original air remaining',fmt(r['Tracer left pct'],1)+'%']];
    if(zone==='Open')rows.push(['Peak outer tracer in inner',fmt(r['Peak inside pulse pct'],1)+'%']);
    id('metrics').innerHTML=metrics(rows);
    const limits=[];
    if(+r['Peak cell 1h mmHg']>3)limits.push('A local cell exceeds the 3 mmHg comparison. Check the source zone and backup flow.');
    if(+r['First sat s'])limits.push('Vapor reaches the saturation threshold. Later values show unmet drying demand.');
    id('notice').className=limits.length?'cfalert':'';
    const desc={'U-A3':'Two sleepers. The nearby return case tests a short path back to the inlet end.','C-A5':'Two people share a one-hour slot. The source averages 30 minutes of exercise and 30 minutes of recovery per person.','U-B4':'Six people share the dining room for one hour.',HUB:'Two people, with the access ports closed.','F-W01':'Wheat under lights. Crop vapor enters the bay continuously. An operating dryer returns air to the same bay.','F-W05':'Turnip greens under lights with three crop levels. An operating dryer returns air to the same bay.',Inner:'Two people in the isolated inner lock. The divider is shut.',Outer:'Two people in the isolated outer lock. The divider and both exterior hatches are shut.',Open:'Two people in the outer chamber. The central hatch is open. The rover and EVA doors stay closed.'}[zone];
    id('notice').textContent=limits.join(' ')+(limits.length?' ':'')+desc;
    id('download').innerHTML=get(o.file,'3D fields · VTK')+get('Cases.csv','52 runs')+get('Minute-history.csv','Minute history');
    id('rows').innerHTML=selected.map(([k1,q])=>`<tr class="${k1===key?'cfselrow':''}"><td><button data-key="${k1}" aria-pressed="${k1===key}">${name(k1,q)}</button></td>${['Supply m3h','Dryer m3h','Peak cell 1h mmHg','Peak RH22 pct','Tracer left pct'].map((c,i)=>`<td>${i===3&&+q.r[c]>=100?'≥100%':fmt(q.r[c],[0,0,2,1,1][i])+(i>=3?'%':'')}</td>`).join('')}</tr>`).join('');
    id('rows').querySelectorAll('button').forEach(b=>b.onclick=()=>{id('run').value=b.dataset.key;result(b.dataset.key)});
    slice();
  }
  function pick(key,field){
    zone=FIELDS20[key].r.Room;id('zone').value=zone;
    selected=entry.filter(([,q])=>q.r.Room===zone);
    id('run').innerHTML=items(Object.fromEntries(selected.map(([k,q])=>[k,name(k,q)])));
    id('run').value=key;result(key,field);
  }
  id('zone').onchange=()=>pick(entry.find(([,q])=>q.r.Room===id('zone').value)[0]);
  id('quantity').onchange=()=>slice();id('plane').onchange=()=>slice();
  id('slice').oninput=draw;id('peak').onclick=()=>slice();
  id('run').onchange=()=>result(id('run').value);
  const jump=key=>{id('plane').value='long';pick(key,/^(wheat|leaf)-/.test(key)?5:key.startsWith('door-')?7:4)};
  document.querySelectorAll('[data-cf]').forEach(bt=>bt.onclick=()=>jump(bt.dataset.cf));
  jump(Object.hasOwn(FIELDS20,detail)?detail:'gym-A');
 }
 return {page,sheet,docs,unpack,fieldRange};
})();
