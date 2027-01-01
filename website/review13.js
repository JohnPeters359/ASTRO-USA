'use strict';
// Stage 13 concept loads and daily mass balances. No connection to controls.
const Review13=(()=>{
 const D='primary-habitat/waste/';
 const file=(n,t)=>download(D+n,t),csv=(n,t)=>file(n+'.csv',t);
 const actions=()=>outside('primary-habitat/handover/ASTRO-USA_Handover27.pdf','Handover PDF','outline')+file('Review-gates.csv','Review gates');
 const select=(id,label,rows,sel=0)=>`<label class="zselect">${label}<select id="${id}">${rows.map((x,i)=>`<option value="${i}" ${i===sel?'selected':''}>${x}</option>`).join('')}</select></label>`;
 function loadCase(pin,pout){
    const d=pin-pout,{r,opening}=PRESSURE13;
    return {d,hoop:d*r,axial:d*r/2,end:d*Math.PI*r*r,hatch:d*opening};
 }
 function pressure({frame,metrics,fmt,a}){
   const {points,outside:env,sources}=PRESSURE13;
   const labels=['0.5 atm · minimum','8.2 psia · lunar A','10.2 psia · lunar B','1.0 atm','2.0 atm · maximum'];
   const places=['Vacuum','Zucrow estimate','Standard Earth','Mars · low','Mars · high'];
   frame('Habitat pressure loads','pressure',`<div class="zgrid">
    <section class="zblue" aria-live="polite" id="dload"></section>
    <aside class="zpanel"><div class="zey">ZR7 / Pressure screen</div><h2>Compare pressure cases</h2>
    <p>Design range of <strong>0.5–2.0 atm absolute</strong> inside the habitat. Select the air pressure on each side of the boundary.</p>
    ${select('pin13','Interior pressure',labels,3)}
    ${select('pout13','Exterior pressure',places.map((v,i)=>v+' · '+env[i][1]+' kPa'))}
    <div class="zbuttons">${[[0,'0.5 atm'],[3,'1 atm'],[4,'2 atm']].map(([i,t])=>`<button data-vac="${i}">${t} / vacuum</button>`).join('')}</div>
    <div class="warn13">Model loads only. Shell strength, pressure tests and occupied operation remain unapproved.</div>
    </aside></div>
    <section class="paper zafter"><h2>What the structure must handle</h2>
    <div class="pcomparison">${[0,3,4].map(i=>`<div><b>${[.5,0,0,1,2][i]} atm inside</b>${metrics([['Vacuum outside','+'+points[i][1]+' kPa'],['1 atm outside',(i===4?'+':'')+fmt(points[i][1]-101.325,4)+' kPa']])}</div>`).join('')}</div>
    <p>Use interior minus exterior pressure. A positive result pushes out. A negative result loads the shell inward and requires a buckling analysis. At 1 atm outdoors, a 2 atm interior reproduces the pressure difference of 1 atm against vacuum. The two environments have different internal gas conditions.</p>
    <p>Check the hub, all 82 bays, galleries, four tunnels, sleeve locks, airlock and seals. Two isolated rooms at opposite ends of the range impose 151.9875 kPa across a closed boundary. A failed compartment can increase this to 202.65 kPa. Include both directions.</p>
    <div class="zlinks">${csv('Pressure-cases','75 pressure and cover cases') }${download('primary-habitat/reinforce/P11-closures.csv','Partition loads') }${download('primary-habitat/handover/Shell-screen.csv','P11 shell checks') }${download('primary-habitat/reinforce/P11-masses.csv','P11 masses')}</div></section>
    <section class="paper zafter"><h2>New opening at the rover port</h2><p>The P11 EVA hatch uses the 2.52 m² gross opening above. The selected inner pressure represents the outer chamber while isolated. Check each door against the pressure on its far side. A docked rover can differ from the exterior. Verify the new penetration, divider, interlocks and seals separately. The panel supports, snow and wind loads need a structural review of the covered habitat.</p>
    <div class="zlinks">${a('#habitat/structure','Explore structural FEA')}${a('#habitat/assembly/rover','See both doors')}${a('#habitat/areas/N','Port and ramp plan')}${download('primary-habitat/solar/EVA-door-loads.csv','Door load cases')}</div></section>
    <section class="paper zafter"><h2>Lunar operating conditions</h2>
    <p>NASA’s reference surface habitat includes 8.2 and 10.2 psia. Both fall inside the design range. The team still needs to select a crew atmosphere and evaluate oxygen partial pressure, fire risk, decompression, isolation and rescue. Physical mock-ups remain at ordinary room pressure.</p>
    <p>These estimates use a 2.03 m reference radius. For a closed cylinder, hoop force per unit length equals the pressure difference times the radius. Axial force per unit length is half that value. End and hatch loads use projected area. The full end and closed hatch are separate comparisons. A hatch between equal-pressure rooms sees zero differential.</p>
    <p>P11 combines gas pressure, shell weight, soil and upper PV loads. Coupled thermal fatigue and imperfection-sensitive collapse remain open. Soil weight cannot be subtracted uniformly from gas pressure. No material strength has been assumed.</p>
    <div class="zlinks">${outside(sources[1][3],'NASA lunar reference') }${outside(sources[5][3],'ASME PVHO-1') }${csv('Pressure-sources','Sources') }${a('#habitat/air/inventory','Compare breathing atmospheres') }${a('#site/zucrow/cover','Inspect the mound')}</div></section>`,actions());
   function update(){
     const i=+el('pin13').value,j=+el('pout13').value,pin=points[i][1],pout=env[j][1];
     const {d,hoop,axial,end,hatch}=loadCase(pin,pout);
     const sign=d>0?'+':d<0?'−':'',dir=d>0?'Outward':d<0?'Inward':'Balanced',c=d<0?'#ffbc78':'#79e1c7';
     const delta=sign+String(+Math.abs(d).toFixed(4));
     el('dload').innerHTML=`<div class="zey">${dir} load / ${places[j]} outside</div>
     <div class="znum">${delta} <span>kPa</span></div>
     <svg viewBox="0 0 540 174" class="psection" role="img" aria-label="${dir} load on a cylindrical room">
      <g fill="#304e65" stroke="#abc4d9" stroke-width="2.5"><rect x="102" y="39" height="96" width="336" rx="44"/><path d="M153 39V135 M387 39V135" stroke-width="6"/></g>
      <g fill="white" text-anchor="middle" font-family="Inter" font-size="16"><text x="270" y="81">${+pin.toFixed(4)} kPa inside</text><text x="270" y="106" fill="#bcdbec">${pout} kPa outside</text></g>
      ${d?[[101,87,180],[439,87,0],...[196,270,344].flatMap(x=>[[x,39,-90],[x,135,90]])].map(([x,y,r])=>`<path transform="translate(${x} ${y}) rotate(${r})" fill="${c}" d="${d>0?'M4 -2H19V-8L31 0L19 8V2H4Z':'M31 -2H16V-8L4 0L16 8V2H31Z'}"/>`).join(''):''}
     </svg>
     ${metrics([['Hoop force per unit length',fmt(hoop,2)+' kN/m'],['Axial force per unit length',fmt(axial,2)+' kN/m'],['Circular end · 4.06 m diameter',fmt(end,2)+' kN'],['EVA hatch · 1.20 × 2.10 m',fmt(hatch,2)+' kN']])}
     <p>${d<0?'External air pressure can buckle the shell. Check stability separately.':d>0?'The shell carries tension. Check end restraints, penetrations and sealed interfaces.':'No net gas load. Gravity, cover and other external loads still apply.'}</p>`;
     for(const b of $$('[data-vac]',main))b.setAttribute('aria-pressed',String(j===0&&i===+b.dataset.vac));
   }
   el('pin13').onchange=el('pout13').onchange=update;
   for(const b of $$('[data-vac]',main))b.onclick=()=>{el('pin13').value=b.dataset.vac;el('pout13').value=0;update()};update();
 }
 function gas({ret=.96,sol=.9,stock=0,loss=0,off='none',liquid=true,extra=true,oxy=1}={}){
    const {rows,t,plan,program}=HARVEST12,source=6.24+(t.carbon-6.24)*liquid+sol*WASTE13.solid;
    const f=rows.map(r=>1-plan.reduce((n,[k,c,,q])=>n+(r.name===c&&(off==='all'||off===k||program[k][2]===off)?q:0),0)/r.tray);
    function part(yieldScale){
       let uptake=0,menuEq=0,foodHeldEq=0,foodLostEq=0,usableKcal=0,replaceKg=0,heldKg=0,lostKg=0;
       rows.forEach((r,i)=>{
          const q=.006*r.g,flow=f[i]*yieldScale,qty=flow*r.kg,g=qty*(1-loss),eat=Math.min(q,g),keep=stock*(g-eat),unit=r.h/q;
          uptake+=r.c*flow;menuEq+=unit*eat;foodHeldEq+=unit*keep;foodLostEq+=unit*qty*loss;
          usableKcal+=r.kcal*flow*(1-loss);replaceKg+=q-eat;lostKg+=qty*loss;heldKg+=keep;
       });
       const cropReturned=ret*(uptake-menuEq-foodHeldEq-foodLostEq);
       const delta=uptake-source-cropReturned;
       const netO2=(uptake*FOOD11.prior-cropReturned*oxy-sol*WASTE13.solid)*32/44-(t.oxygen-4.92)*liquid;
       return {yieldScale,uptake,menuEq,foodHeldEq,foodLostEq,cropReturned,usableKcal,replaceKg,lostKg,heldKg,netO2,source,makeupCO2:Math.max(0,delta),removeCO2:Math.max(0,-delta),addO2:Math.max(0,4.92-netO2),netPct:Math.max(0,Math.min(100,netO2/4.92*100))};
    }
    let v=part(1);
    if(!extra&&v.makeupCO2>0){
       let a=0,b=1;
       for(let j=0;j<56;j++){const m=(a+b)/2;if(part(m).makeupCO2>0)b=m;else a=m}
       v=part(a);
    }
    return v;
 }
 function bins(test,fill){
   return WASTE13.holds.map(([tag,name,room,unit,mean,n,size,,base])=>{
     if(test===1&&tag==='RJ')base=3*WASTE13.allwater;
     if(test===2&&tag==='PK')base=WASTE13.fullpeak;
     if(test===3&&!['UR','FS','HY'].includes(tag))base=0;
     const need=base*1.15,free=(n-(test===4?0:1))*size*(1-fill);
     return {tag,name,room,unit,need,free,spare:free-need};
   });
 }
 function recovery({frame,metrics,fmt,deckSVG,a}){
    const {routes,ledger:L}=WASTE13;
    const ranges=[['crop','Crop carbon returned',96,100],['solids','Separate solids carbon returned',90,100],['stock','Surplus kept in storage',0,100],['loss','Food lost in storage',0,30]];
    function range(k,name,v,m){
      return `<label class="zrange">${name}<output id="o${k}"></output><input type="range" min="0" max="${m}" value="${v}" id="r${k}"></label>`;
    }
    frame('Waste and resource recovery','waste',`<div class="zgrid">
     <section class="zblue" id="rbal" aria-live="polite"></section>
     <aside class="zpanel"><div class="zey">Six crew / P07</div><h2>Test the carbon balance</h2>
     <div class="zbuttons"><button id="rbase">Reset</button><button id="rstore">Store surplus</button><button id="rstop">Stop recovery</button></div>
     ${select('roff','Farm offline',['None','West','East','South','All three wings'])}
     ${select('rdays','Mission length',['14 days','30 days','90 days'],1)}
     ${ranges.map(q=>range(...q)).join('')}
     <label class="pr13"><input type="checkbox" checked id="rliq">Liquid treatment online</label>
     <label class="pr13"><input type="checkbox" checked id="rextra">Supply additional CO₂</label>
     <p>Recovery fractions are assumptions. Storage loss applies to usable harvest after handling. Lost food is quarantined. Stored food supplies no carbon in the current interval.</p></aside></div>
     <section class="paper zafter"><h2>Can collection continue for 72 hours?</h2>
     <p>These tests use proposed independent receivers. Each stream needs its own free space, including a 15% margin. The crop and food rows use three-day harvest peaks. Each test starts from the reference harvest schedule.</p>
     <div class="pfilter">${select('rtest','Collection test',['One set unavailable per stream','All condensate rejected · one set out','Whole harvest held · one set out','All biology offline · one set out','All sets available'])}${range('fill','Capacity already in use',0,100)}</div>
     <div id="rhold" aria-live="polite"></div>
     <p>Dry mass does not establish wet container size. Verify wet density, headspace, access, existing stocks, liners, temporary holds and peak volumes. An offline farm stops new flow in the model. Stored waste remains the crew’s responsibility.</p>
     <div class="zlinks">${csv('Outage-tests','48 collection checks') }${csv('Collection','Proposed receivers') }${csv('Harvest-holds','Harvest peaks') }${a('#habitat/water','Water balance')}</div></section>
     <section class="paper zafter"><h2>Follow a segregated stream</h2>
     <div class="zgrid"><div class="zpipe" id="rmap"></div><div>
     ${select('rfrom','Source or service',routes.map(r=>r.tag+' · '+r.name),7)}
     <div id="rtrace"></div><p>Red shows the proposed route to a dedicated hold in C-A4. Transfer paths share galleries. They require clearance checks and separation from food and crew traffic.</p></div></div>
     <div class="zlinks">${csv('Transfer-routes','Route coordinates') }${csv('Segregation','Containment and disposal') }${file('R-1002.dxf','Transfer plan DXF')}</div></section>
     <section class="paper zafter"><h2>Nutrients and process gases</h2>
     <p>Daily harvest exports at the P07 reference yield, in grams of each element. The menu and surplus add to the edible harvest. Roots, other residues, purge, filters and stored nutrients have to be measured separately.</p>
     ${missionTable(['Element','Harvest','Menu','Surplus','Fertilizer credit'],['Nitrogen','Phosphorus','Potassium'].map((e,j)=>[e,...L.slice(10+3*j,13+3*j).map(v=>fmt(v,2)),'0']))}
     <p>Record the composition and total flow at every gas inlet, outlet and bypass. Keep unknown gases and unverified returns isolated. The logs are blank because this review has no measured gas data. The independent 72-hour case requires 16.974 kg usable O₂ and capacity to remove 21.528 kg CO₂.</p>
     <div class="zlinks">${csv('Gas-points','Monitoring locations') }${csv('Gas-log','Blank gas log') }${csv('Stock-log','Blank inventory log') }${csv('Utility-budget','Utility allowances') }${csv('Crop-exports','Nutrient calculations') }${csv('Sources','Sources')}</div></section>`,actions());
    const val=id=>+el('r'+id).value;
    function update(){
      const off=['none','W','E','S','all'][val('off')],ret=val('crop')/100,sol=val('solids')/100,stock=val('stock')/100,loss=val('loss')/100;
      const extra=el('rextra').checked,liquid=el('rliq').checked,days=[14,30,90][val('days')];
      const g=gas({ret,sol,stock,loss,off,extra,liquid});
      const back=g.cropReturned,remove=g.removeCO2>1e-7,amount=remove?g.removeCO2:g.makeupCO2;
      for(const [k] of ranges)el('o'+k).value=val(k)+'%';
      const bars=[[back,'#75d6bf'],[g.source,'#9fcfff'],[g.makeupCO2,'#f2ba6e']];
      el('rbal').innerHTML=`<div class="zey">${remove?'CO₂ to remove':'Additional CO₂ required'} / day</div>
       <div class="znum">${fmt(amount,3)} <span>kg CO₂</span></div>
       <p>${fmt(amount*days,2)} kg to ${remove?'remove':'supply'} over ${days} days. ${g.yieldScale<.99999?'Without makeup the harvest scales to '+fmt(g.yieldScale*100,1)+'% of the available yield.':'This calculation assumes steady flows and no gas leaks.'}</p>
       <div class="pbar" aria-hidden="true">${bars.map(([n,col])=>`<i style="width:${100*n/(back+g.source+g.makeupCO2)}%;background:${col}"></i>`).join('')}</div>
       <div class="zey">Daily CO₂ ledger · kg</div>
       ${metrics([['Crop uptake',fmt(g.uptake,3)],['Crop residues returned',fmt(back,3)],['Crew respiration','6.240'],['Liquid treatment',fmt(g.source-6.24-sol*WASTE13.solid,3)],['Separate crew solids',fmt(sol*WASTE13.solid,3)]])}
       <div class="zey">Food and air</div>
       ${metrics([['Usable harvest',fmt(g.usableKcal,0)+' kcal/day'],['Outside food needed for menu',fmt(g.replaceKg,3)+' kg/day'],['Stored surplus',fmt(g.heldKg*days,2)+' kg'],['Quarantined storage losses',fmt(g.lostKg*days,2)+' kg'],['Net oxygen vs. crew',fmt(g.netPct,2)+'%'],[g.netO2>4.92?'O₂ surplus':'O₂ shortfall',fmt(Math.abs(4.92-g.netO2),3)+' kg/day']])}
       <p>${g.replaceKg>1e-6?'Use separate food stocks to replace missing ingredients.':'All seven ingredient quantities are covered at the modeled mean.'} Net oxygen includes oxidation. No credit for unverified recovery in emergency sizing.</p>
       <div class="zlinks">${csv('Daily-balances','Daily cases') }${csv('Mission-stocks','Mission totals') }${csv('Recovery-grid','Sensitivity')}${a('#habitat/air','Model hourly gas balance')}</div>`;
    }
    function holds(){
      el('ofill').value=val('fill')+'%';
      const rows=bins(val('test'),val('fill')/100);
      const fail=rows.filter(r=>r.spare<0);
      el('rhold').innerHTML=`<div class="warn13">${fail.length?'Short on capacity for '+fail.map(r=>r.name).join(', ')+'.':'The proposed mass and volume allowances cover the modeled inputs.'} ${val('test')===1?'Full rejection exceeds the separate 72-hour allowance. The crew needs independent supplies and a stop or diversion plan.':''}</div>`+missionTable(['Source','Stream','Unit','72 h need','Free','Spare'],rows.map(r=>[r.room,r.name,r.unit,fmt(r.need,2),fmt(r.free,2),fmt(r.spare,2)]));
    }
    function trace(){
      const v=routes[val('from')];el('rmap').innerHTML=deckSVG({active:v.source,route:v.points,small:true});
      el('rtrace').innerHTML=metrics([['From → to',v.source+' → C-A4'],['Centerline',fmt(v.length,2)+' m'],['Mode',v.service]])+`<p>${v.note}</p>`;
    }
    for(const k of ['off','days','liq','extra',...ranges.map(q=>q[0])])el('r'+k).oninput=update;
    el('rbase').onclick=()=>{for(const [k,,v] of ranges)el('r'+k).value=v;el('roff').value=0;el('rdays').value=1;el('rliq').checked=el('rextra').checked=true;update()};
    el('rstore').onclick=()=>{el('rstock').value=100;update()};
    el('rstop').onclick=()=>{el('rcrop').value=el('rsolids').value=0;el('rliq').checked=false;update()};
    el('rfill').oninput=el('rtest').onchange=holds;el('rfrom').onchange=trace;update();holds();trace();
 }
 return {pressure,recovery,gas,loadCase,bins,actions};
})();
