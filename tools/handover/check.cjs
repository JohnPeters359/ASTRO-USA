'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8'),js=f=>read('website/'+f+'.js');
const nodes={},el=id=>nodes[id]??={value:id==='z27group'?'All':''};
const w=js('handover27').replace('return {show};','return {show,drawings,engineering,models,reviews,refresh,set(d,v,w){depth=d;view=v;weather=w}};');
const [g,files,app]=vm.runInNewContext([js('handover-data'),js('handover-files'),w,';[HANDOVER27,HANDOVER_FILES,Handover27]'].join('\n'),
 {esc:String,el,outside:(url,label)=>label});
const sum=(a,f=x=>x)=>a.reduce((s,r)=>s+f(r),0),near=(x,y,t=1e-4)=>assert.ok(Math.abs(x-y)<t,String(x)+' vs '+y);
for(const [k,n] of Object.entries({trace:7,site:10,links:11,bays:82,paths:363,tunnels:4,exits:14,conflicts:2,racks:412,sweeps:412,extent:3,cad:10,winter:6,daily:540,loads:4,pairs:6,shell:54,frame:8,air:5,resources:6,reviews:24,open:31,risers:5}))assert.equal(g[k].length,n,k);
near(g.acre,28.27);near(g.perimeter,1477.66217,.001);
assert.equal(String(g.bb),'-65,-67,65,54.24');
for(const wing of 'CWES')assert.equal(g.bays.filter(r=>r[5]===wing).length,wing==='C'?16:22);
assert.equal(sum(g.bays,r=>r[7]),1360);
for(const p of g.conflicts)near(p.m2,19.36);
assert.equal(g.modules.PV1,4256);assert.equal(g.modules.PV2,4256);
assert.equal(sum(Object.values(g.modules)),10042);
near(g.minSweep.Pad,2.806);near(g.minSweep.Rim,2.00748);
assert.equal(sum(g.shell.filter(x=>x.env!=='Vacuum'),x=>x.uplift),60);
for(const p of g.pairs){
 near(p.difference_kPa,(p.inside_atm-p.outside_atm)*101.325);
 near(p.outward_kN,p.difference_kPa*p.opening_m2);
}
for(const x of [.5,1,2])for(const y of [0,1])assert(g.pairs.some(p=>p.inside_atm===x&&p.outside_atm===y));
for(const r of g.reviews)assert(r.status==='Open'&&r.evidence&&r.lead);
for(const [id,item,issue] of g.open)assert(g.reviews.some(x=>x.id===issue),id);
const verify=html=>{
 assert(!/undefined|NaN|Infinity|Old\//.test(html),html.match(/.{0,28}(undefined|NaN|Infinity|Old\/).{0,30}/)?.[0]);
 for(const [,p] of html.matchAll(/href="(primary-habitat\/[^"]+)"/g))assert(fs.existsSync(p),p);
};
for(const d of [0,12,36]){
 for(const view of ['site','habitat','roof','access']){
  app.set(d,view,'Reference');
  const html=app.drawings();verify(html);assert(html.includes('z27map'));
 }
 const count=d?6:3;
 assert.equal(g.cad.filter(r=>r.Case==='All'||Number(r.Case)===d).length,count);
 const models=app.models();verify(models);assert(models.includes('Assemble '+count+' model files'));
 for(const solar of ['Reference','Dim']){
  const record=g.winter.find(r=>r.depth===d&&r.solar===solar);
  const days=g.daily.filter(x=>x[0]===d&&x[1]===solar);
  assert.equal(days.length,90);near(sum(days.slice(0,31),r=>r[4]),record.short,.2);
  near(record.accessible,record.working*.576);
  near(record.pct,record.decPV/record.decLoad*100);
  assert.equal(record.panels,d?10042:8512);
  if(solar==='Reference')near(record.yearShort,0);
  if(d===12 && solar==='Dim'){
   near(record.short,56734.252,.01);assert.equal(record.shortHours,200);
   assert.equal(record.firstHour,121);near(record.nameplateFloor,139439.84,.01);
  }
  app.set(d,'site',solar);verify(app.engineering());
 }
}
verify(app.reviews());app.refresh();verify(el('z27list').innerHTML);
assert.equal(el('z27count').textContent,'24 of 24 open reviews');
el('z27query').value='Z12';app.refresh();assert.equal(el('z27count').textContent,'1 of 24 open reviews');
el('z27query').value='';el('z27group').value='Site decision';app.refresh();assert.equal(el('z27count').textContent,'8 of 24 open reviews');
assert.equal(files.length,22);
for(const [p,n]of files)assert(p.startsWith('primary-habitat/handover/')&&fs.statSync(p).size===n&&n>0,p);
for(const k of ['handover-data.js','handover-files.js','handover27.js','handover27.css'])assert(read('index.html').includes(k),k);
assert(js('zr7').includes('Handover27.show(detail)'));
const stage=Number(js('main').match(/const reviewed=(\d+)/)[1]);
assert(stage>=27);if(stage===27)assert(read('REVIEW_QUEUE.md').includes('| 1 | 28 |'));
console.log('Passed Stage 27 geometry, resources, loads, dispatch, review filtering, four views and 22 downloads.');
