'use strict';
// The instrument schedule backs both simulated desks. No hardware drivers.
const InstStudy=(()=>{
 const d=INSTRUMENTS,choices=new Map(),list=Object.values(d.parts);
 const unit=p=>choices.has(p.id)?choices.get(p.id):p.rate;
 const cash=n=>n===null?'Open':n.toLocaleString('en-US',{style:'currency',currency:'USD'});
 function price(period){
    const rows=list.filter(p=>p.period===period),priced=rows.filter(p=>unit(p)!==null);
    const sum=priced.reduce((n,p)=>n+Math.round(unit(p)*100)*p.buy,0)/100;
    return {sum,open:rows.length-priced.length,all:rows.length,
      paid:sum+d.job.reduce((n,r)=>n+r[6],0),student:sum+d.job.reduce((n,r)=>n+r[7],0)};
 }
 function change(id,value){
    if(!Object.hasOwn(d.parts,id))return false;
    if(value===''){choices.delete(id);return true}
    if(!/^\d{1,8}(\.\d{1,2})?$/.test(value))return false;
    choices.set(id,+value);return true
 }
 function csv(){
    const rows=[['SKU','Description','Period','Quantity','Catalog USD','Trial USD','Extended USD','Source ID','Origin'],
      ...list.map(p=>[p.id,p.name,p.period,p.buy,p.rate,unit(p),unit(p)===null?'':(p.buy*unit(p)).toFixed(2),p.source,choices.has(p.id)?'Session':p.rate===null?'Open':'Benchmark'])];
    return rows.map(row=>row.map(x=>'"'+String(x??'').replaceAll('"','""')+'"').join(',')).join('\r\n')
 }
 return {price,cash,list,unit,choices,change,csv};
})();
function instrumentPage(){
 const d=INSTRUMENTS, {price,cash,list,unit,choices,change}=InstStudy, path='primary-habitat/food/';
 const local=(file,label)=>download(path+file,label);
 const tab=location.hash.split('/')[2]||'map',labs={map:'Device map',budget:'Parts & cost',wiring:'Connections',service:'Service & evidence'};
 const name=Object.hasOwn(labs,tab)?tab:'map';
 const link=(t,s)=>'<a href="#control/instruments/'+t+'" '+(name===t?'aria-current="page"':'')+'>'+s+'</a>';
 const file=key=>local(key+'.csv',key.replaceAll('-',' '));
 const val=v=>esc(String(v));
 const options=a=>a.map(([v,t])=>'<option value="'+val(v)+'">'+val(t)+'</option>').join('');
 const ref=rid=>{const a=d.refs.find(t=>t[0]===rid);return a?outside(a[3],val(a[0])+' ↗'):'Quote'};
 const cards=items=>'<div class="insStats">'+items.map(([n,t])=>'<div><b>'+val(n)+'</b><span>'+val(t)+'</span></div>').join('')+'</div>';
 main.innerHTML='<div class="sheet mission ins">'+toolbar('Instrumentation','',outside(path+'ASTRO-USA_Food.pdf','Review drawings','outline')+'<a class="primary" href="#habitat/assembly/quarters">3D quarters →</a>','STAGE 11  /  ZUCROW   •   ZR1 P05')+
   '<nav class="mnav">'+Object.entries(labs).map(([k,v])=>link(k,v)).join('')+'<a href="#control/ground/cameras">Camera desk ↗</a></nav><div id="insMain"></div>'+
   '<section class="paper insFiles"><h2>Team files</h2><div class="subnav">'+file('Instrumentation-BOM')+file('Device-schedule')+local('Cabin-fitout.csv','Cabin fit-out')+file('Service-log')+local('Stage11-Review.zip','DXF and data package')+download('primary-habitat/materials/ASTRO-USA_ZR7_M23.zip','Current M23 habitat STEP')+'</div><p>Earth analog concept for review. Coordinates are reservations in metres. Verify mounting, privacy, cable paths, licensing and life safety independently before installation.</p></section></div>';
 const out=el('insMain');
 function map(){
    const l=ZUCROW_ONE.layout;
    let t=location.hash.split('/')[3];if(!Object.hasOwn(d.units,t))t='CQ-03';
    const field=['MC','Y','RV','PV1','PV2'],box=(x,y,w,h,c,r=3)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+c+'"/>';
    out.innerHTML='<div class="insLayout"><section class="insView"><div><b id="insMapHead"></b><div><button id="insCabin">Habitat</button><button id="insField">Site</button></div></div><div id="insMap"></div><div class="insLegend"><span>F · crops</span><span>ECL · backup</span><span>PK-01 · food inspection</span><span>LG · gallery</span><span>X · exits</span></div></section>'+
    '<aside class="paper"><label>Station<select id="insZone">'+options(Object.entries(d.units).map(([k,v])=>[k,k+' · '+v[3]]))+'</select></label><div id="insSummary"></div></aside></div>'+
    '<section class="paper"><div class="insHead"><h2 id="insTitle"></h2><label>Find tag or equipment<input id="insFind" type="search" placeholder="Try CAM-04 or pH"></label><button id="insAll" class="outline">All stations</button></div><div id="insRows" class="insRows"></div></section>';
    function draw(){
      const site=field.includes(t);
      const pick=(k,x,y,w,h,fill,sz=12)=>'<g data-station="'+k+'" class="insSpace" tabindex="0" role="button" aria-label="'+k+' '+val(d.units[k][3])+'">'+box(x-w/2,y-h/2,w,h,k===t?'#ffbd49':fill,5)+'<text x="'+x+'" y="'+(y+sz*.33)+'" font-size="'+sz+'" fill="'+(k===t?'#0e253a':'white')+'">'+k+'</text></g>';
      const X=x=>333+9*x,Y=y=>302-8.7*y;
      let art='';
      if(site){
         const xx=x=>104+(x+84.755)*1.42,yy=y=>574-(y+204)*1.35;
         const z=ZC_CURRENT.zones;
         for(const k of ['H',...field]){
            const [x,y,w,h]=z[k];
            art+=pick(k==='H'?'HUB':k,xx(x+w/2-84.755),yy(y+h/2-204),Math.max(w*1.42,43),Math.max(h*1.35,32),k==='MC'?'#996433':k==='H'?'#257b77':k.startsWith('PV')?'#305583':'#855d4a',15);
         }
         art+='<text x="366" y="598" fill="#d5e7ed" font-size="14">Local planning grid · MC marker enlarged</text>';
      }else{
         for(const [[a,b],[x,y]]of l.lines[0])art+='<path d="M'+X(a)+' '+Y(b)+'L'+X(x)+' '+Y(y)+'" stroke="#36516a" stroke-width="32" stroke-linecap="round"/>';
         for(const b of l.bays)art+=pick(b.tag,X(b.mid[0]),Y(b.mid[1]),40,66,ZUCROW_ONE.cabin?.crew[b.tag]?'#14668b':b.tag.startsWith('FX')?'#805ead':b.tag.startsWith('F-')?'#16736b':b.tag[0]==='M'?'#87583e':'#466c92',11.8);
         for(const [k,[x,y]]of Object.entries(d.units))if(k.startsWith('LG')||k==='AL'||k==='HUB'||/^X\d/.test(k)||k.startsWith('IDF')){
             const offset=k.startsWith('LG')?39:0;
             art+=pick(k,X(x)+offset,Y(y),k==='AL'?52:k.startsWith('IDF')?44:34,24,k.startsWith('X')?'#92533c':'#152c41',11);
         }
      }
      el('insMap').innerHTML='<svg viewBox="0 0 700 610" aria-label="Interactive station plan" role="group">'+art+'</svg>';
      el('insMapHead').textContent=site?'Zucrow   /   Field stations':'ZR1   /   42 primary positions';
      el('insField').setAttribute('aria-pressed',String(site));el('insCabin').setAttribute('aria-pressed',String(!site));
      el('insZone').value=t;
      const here=d.tags.filter(r=>r[2]===t),[x,y,z,use]=d.units[t],rack=d.routes.filter(r=>here.some(tag=>tag[0]===r[0]));
      const coord=[x,y,z].map(a=>a.toFixed(2)).join(' / ');
      el('insSummary').innerHTML='<h2>'+val(use)+'</h2><div class="insBig">'+here.length+'<small> location tags</small></div><p>Hub X / Y / Z in m<br><b>'+coord+'</b></p>'+
         '<p>'+val(rack.length?'Cable assignments · '+rack.map(r=>r[1]+':'+r[2]).join(', '):'See device schedule for the connection boundary.')+'</p><p>'+val(ZUCROW_ONE.cabin?.crew[t]?'Two berths with a local display and independent gas allowance. Exclude all camera sightlines.':t.startsWith('FX')?'A and B remain open for passage. Only common services are included. A change of mission needs a fit and load review.':site?'The station point represents a service area. Verify field positions and routes on site.':'Tag anchors identify the room or interface. Positions sharing an anchor still need a mounting survey.')+'</p><a class="textlink" href="#control/instruments/budget">Price the equipment →</a>';
      for(const el0 of $$('[data-station]',out)){el0.onclick=()=>choose(el0.dataset.station);el0.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();el0.click()}}}
      rows();
    }
    let all=false;
    function rows(){
       const q=el('insFind').value.trim().toLowerCase(),sel=d.tags.filter(r=>(all||r[2]===t)&&(r.join(' ')+' '+d.parts[r[1]].name).toLowerCase().includes(q));
       el('insTitle').textContent=(all?'All stations':t)+' · '+sel.length+' tags';
       el('insAll').textContent=all?'Selected station':'All stations';
       el('insRows').innerHTML=sel.length?missionTable(['Tag','Equipment','Station','Reference','Connection'],sel.map(([id,c,u,x,y,z,v,l])=>[id,d.parts[c].name,u,v,l])):'<p>No matching tags. Try all stations or another search.</p>';
    }
    function choose(k){all=false;t=k;el('insFind').value='';draw()}
    el('insAll').onclick=()=>{all=!all;rows()};el('insFind').oninput=rows;
    el('insZone').onchange=e=>choose(e.target.value);el('insField').onclick=()=>choose('MC');el('insCabin').onclick=()=>choose('CQ-03');draw();
 }
 function budget(){
    out.innerHTML='<div id="insCash"></div><section class="paper"><h2>Equipment prices · USD</h2><p id="insStatus"></p><p>Replace a benchmark or fill an open quote to compare costs. Clear a field to restore its original value. Session edits last until refresh. USD, excluding taxes, freight and unquoted labor.</p>'+
        '<div class="insHead"><label>Equipment group<select id="insFilter">'+options([['','All groups'],...[...new Set(list.map(p=>p.group))].map(v=>[v,v])])+'</select></label><label>Show<select id="insOpen">'+options([['','All items'],['Open','Unpriced only'],['Build','Initial equipment'],['Annual','Annual service']])+'</select></label><label>Search<input type="search" id="insQuery" placeholder="Name or SKU"></label><button class="outline" id="insReset">Reset prices</button><button class="primary" id="insCSV">Export prices</button></div><div class="insScroll" id="insPrices"></div></section>'+
        '<section class="paper"><h2>Setup and verification labor</h2><p>Both cases retain technical review. Paid setup uses $31.87/h as a local trade proxy. Review uses $46.08/h. May 2023 BLS wage data exclude overhead. Durations are planning assumptions. Licensed work, recurring staffing and facilities remain open.</p>'+missionTable(['Work','Units','h each','Hours','Class','USD/h','Paid','Students'],d.job.map(r=>[...r.slice(0,5),...r.slice(5).map(cash)]))+'<div class="subnav">'+file('Integration-labor')+file('Mission-crosswalk')+'</div></section>';
    function totals(){
       const b=price('Build'),a=price('Annual');
       el('insCash').innerHTML=cards([[cash(b.sum),'Equipment + spares'],[cash(b.paid),'With paid setup'],[cash(b.student),'With donated setup'],[cash(a.sum),'Annual priced portion']]);
       el('insStatus').textContent='Partial estimates across all groups. '+b.open+' of '+b.all+' build lines and '+a.open+' of '+a.all+' annual lines still need prices. '+choices.size+(choices.size===1?' edit':' edits')+'. Filters only change the rows below.';
    }
    function renderPrices(){
       const q=el('insQuery').value.trim().toLowerCase(),g=el('insFilter').value,mode=el('insOpen').value;
       const sel=list.filter(p=>(!g||g===p.group)&&(!mode||(mode==='Open'?unit(p)===null:p.period===mode))&&(p.name+' '+p.model+' '+p.id+' '+p.how).toLowerCase().includes(q));
       el('insPrices').innerHTML=sel.length?'<table><thead><tr>'+['Item / specification','Scope','Base','Spare','Buy','Unit USD','Extended','Source'].map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+sel.map(p=>'<tr><td><details><summary>'+p.id+' · '+val(p.name)+'</summary><p>'+val(p.model)+'<br>'+val(p.how)+'</p><p>'+val(p.basis)+' · '+val(p.quote)+'<br>'+val(p.check)+'</p></details></td><td>'+p.period+'</td><td>'+p.alloc+'</td><td>'+p.reserve+'</td><td>'+p.buy+' '+p.unit+'</td><td><input inputmode="decimal" data-price="'+p.id+'" aria-label="Price for '+p.id+'" placeholder="'+(p.rate===null?'Quote':p.rate.toFixed(2))+'" value="'+(choices.get(p.id)??'')+'"></td><td id="amt'+p.id+'">'+cash(unit(p)===null?null:unit(p)*p.buy)+'</td><td>'+ref(p.source)+'</td></tr>').join('')+'</tbody></table>':'<p>No matching lines.</p>';
       for(const box of $$('[data-price]',out)){
          const p=d.parts[box.dataset.price];
          box.oninput=()=>{
            const ok=change(p.id,box.value.trim());
            box.setAttribute('aria-invalid',String(!ok));el('insCSV').disabled=!!out.querySelector('[aria-invalid="true"]');
            el('amt'+p.id).textContent=ok?cash(unit(p)===null?null:unit(p)*p.buy):'Use 0.00';
            totals();
          };
          box.onchange=()=>{if(mode==='Open'&&box.getAttribute('aria-invalid')!=='true')renderPrices()};
       }
       el('insCSV').disabled=false;
    }
    el('insReset').onclick=()=>{choices.clear();renderPrices();totals()};
    el('insQuery').oninput=el('insFilter').onchange=el('insOpen').onchange=renderPrices;
    el('insCSV').onclick=()=>{
       const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff',InstStudy.csv()],{type:'text/csv;charset=utf-8'}));a.download='ZR1-P05-prices.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
    };
    totals();renderPrices();
 }
 function wiring(){
    out.innerHTML=cards([['49','Local acquisition nodes'],['90','Door-state contacts'],['76','Copper connections'],['8 / 8','Optical ports used']])+
    '<section class="paper"><h2>From a sensor to the crew</h2><div class="insPath"><div><b>01 · Measure</b>Short local leads feed an isolated edge enclosure. Door-state contacts go through isolators to five 24-input cards.</div><div><b>02 · Collect</b>The local gateway joins timestamp, units, quality and tag ID for the onboard record. Verify the Opto 22 and SIMOC Live interfaces.</div><div><b>03 · Display</b>The crew terminal in U-A6 reads the local service. The detached Mission Control room receives a read-only mirror over fiber.</div></div><p>Research network only. Mechanical releases and independent alarms must operate without the broker, cameras or displays. All 12 demo tags use synthetic readings.</p>'+file('Demo-map')+'</section>'+
    '<section class="paper"><h2>Cabinet and fiber budget</h2><p>Cabinet B has the smallest PoE margin. Validate negotiated classes before ordering. The central switch has no spare optical port. The 301 m PV2 allowance uses OM4. Confirm route, loss budget and cable rating.</p>'+
    missionTable(['Cabinet','Ports','PoE budget','Reserve','Fiber allowance'],d.summary.map(([k,x,y,u,n,f,p,w,r])=>[k,u+' / '+n,p+' / '+w+' W',r+' W',d.links.find(a=>a[0]===k)[5]+' m']))+
    '<div class="subnav">'+file('Copper-drops')+file('Fiber-links')+file('Cabinet-budget')+'</div></section>'+
    '<section class="paper"><h2>P03 archive · 15 proposed views</h2><p>Six interior work areas and nine external points. No private quarters, hygiene rooms, medical areas or changing spaces. No audio or default recording. Obtain campus and research review before activating any real feed. Open the <a href="#control/ground/cameras">current 112 views</a> in Mission Control.</p>'+
    missionTable(['Tag','Location','View','Proposed frame'],d.cameras.map(r=>[r[0],r[1],r[2],r[4]]))+file('Camera-privacy')+'</section>';
 }
 function service(){
    out.innerHTML='<section class="paper"><h2>Acceptance and service</h2><p>Every item is proposed. Set a responsible owner, record the serial number, check against the required reference, log as-found and as-left values and set the next due date from the approved program. No acceptance tests are recorded.</p><div class="insRows">'+missionTable(['SKU','Equipment','Required checks','Interface'],list.map(p=>[p.id,p.name,p.check,p.flow]))+'</div></section>'+
      '<section class="paper"><h2>Price and engineering references</h2><p>Public US reference prices reviewed December 28, 2026. Confirm packaging, surcharges, compatibility and stock. Independent safety systems require professional design and separate quotes.</p><div class="insRefs">'+d.refs.map(([id,title,rate,url])=>outside(url,val(id+' · '+title+(rate===null?'':' · '+cash(rate)))+' ↗')).join('')+'</div></section>';
 }
 ({map,budget,wiring,service})[name]();
}
