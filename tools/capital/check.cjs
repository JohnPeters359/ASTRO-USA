'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8');
const [D,M,C,A,files]=vm.runInNewContext(['website/capital-data.js','website/materials-data.js','website/data.js','website/capital-model.js','website/capital-files.js'].map(read).join('\n')+'\n;[CAPITAL24,MATERIAL23,CapitalModel,ASTRO,CAPITAL_FILES]');
const path='primary-habitat/capital/',saved=JSON.parse(read(path+'Capital-cases.json'));
assert.equal(JSON.stringify(D),JSON.stringify(JSON.parse(read(path+'Capital-basis.json'))));
const cost=C.run(D),near=(x,y)=>assert(Math.abs(x-y)<.005, x+' vs '+y);
const total=(r,k)=>r.reduce((t,i)=>t+i[k],0);
const ids=new Set(D.audit.map(r=>r.id));
assert.equal(ids.size,443);
assert.equal(new Set(D.ledger.map(r=>r.id)).size,353);
assert.equal(D.audit.filter(r=>r.basis==='Open').length,31);
assert.equal(D.audit.filter(r=>r.treatment.startsWith('Stage 25')).length,3);
assert.equal(D.audit.filter(r=>r.basis==='Reference').length,98);
assert.equal(D.audit.filter(r=>r.basis==='Option').length,2);
for(const [id,cat,item,location,q,u,sp,total,basis,scope]of M.bill){
 const t=D.audit.find(r=>r.id===id);
 assert(t&&t.basis===basis&&t.item===item&&t.scope===scope);
 if(basis==='Reference'||basis==='Option'||id.startsWith('90-'))assert(!t.rows.length);
 else assert(t.rows.length||t.treatment.startsWith('Included in'));
 if(t.rows.length)assert(t.rows.every(k=>D.ledger.find(r=>r.id===k).bom===id));
}
for(const r of D.ledger){
 assert(ids.has(r.bom)&&r.n>0&&r.rate>=0&&D.sources[r.source]&&D.reserves[r.risk]);
 assert(['All','0','12','36','Covered'].includes(r.scope));
 assert(A.quotes.some(q=>q[0]===r.quote&&q[6]==='Unpriced'));
 assert(!r.bundle||!(r.trade+r.pro+r.prep));
 assert(!r.gift||!r.bundle);
 if(r.prep)assert(/Food production|Startup stores|Crew & research|Mission Control|Rover & training|Instrumentation|Cover monitoring/.test(r.group));
}
for(const [key,[title,url]] of Object.entries(D.sources))if(url&&!url.startsWith('https://'))assert(fs.existsSync(url),url);
for(const [i,r]of cost.entries()){
 const L=r.lines,dep=r.depth;
 assert.equal(dep,[0,12,36][i]);
 const get=k=>L.find(x=>x.id===k);
 assert.deepEqual(JSON.parse(JSON.stringify((({lines,...s})=>s)(r))),saved.results[i]);
 for(const row of L){
    assert(row.scope==='All'||(row.scope==='Covered'&&dep>0)||row.scope===String(dep));
    near(row.direct,row.n*(row.rate+row.trade*85+row.prep*35+row.pro*145));
    near(row.reserve,row.direct*D.reserves[row.risk]);
    assert(row.eligible<=row.purchases+.001);
 }
 for(const family of ['quotes','groups','risks'])for(const k of ['direct','reserve','gross','saved'])near(total(Object.values(r[family]),k),r[k]);
 assert.equal(Object.keys(r.quotes).length,17);
 near(total(L.filter(t=>t.group==='Pressure shell'),'n'),3106399.069732);
 near(get('GAL').n,975.5);near(get('FLR').n,2141.184);
 near(total(L.filter(t=>t.bom.startsWith('RK-')),'purchases'),351739.84251969);
 near(total(L.filter(t=>t.bom.startsWith('LT-')),'purchases'),880011);
 near(get('FP-3').purchases,35356.86);
 near(total(L.filter(t=>t.bom.startsWith('MC03')),'n'),dep?112:107);
 near(total(L.filter(t=>t.bom.startsWith('I-CAM')),'n'),dep?113:108);
 near(total(L.filter(t=>t.unit==='W DC'),'n'),(dep?10042:8512)*440);
 near(total(L.filter(t=>t.unit==='kWh'),'n'),[165500,43250,41500][i]);
 near(total(L.filter(t=>t.unit==='kW'),'n'),[2400,2000,1975][i]);
 near(r.pcsKW,[2400,2000,1975][i]);
 near(total(L.filter(t=>t.id.startsWith('B'+dep+'-')),'direct'),241*r.energy+372*r.pcsKW);
 near(r.soil,r.area*dep*.0254*1.25);
 near(direct('Earthwork'),r.soil*45);
 function direct(k){return r.groups[k]?.direct||0}
 assert.equal(!!r.works,dep>0);
 assert.equal(!!get('UP-M'),dep>0);
 near(r.annualDelta,(r.hvac-cost[0].hvac)*137+(r.annualH-120)*145);
 near(r.paid,r.direct+r.reserve);near(r.saved,(dep?6458.5:6454)*(35-8.5));near(r.student,r.paid-r.saved);
 near(C.run(D,{share:0})[i].student,r.paid);
 near(C.run(D,{share:50})[i].student,r.paid-r.saved/2);
 near(C.run(D,{risk:0})[i].paid,r.direct);
 near(C.run(D,{gift:1e9})[i].paid,r.paid-r.eligible);
 near(C.run(D,{gift:250000})[i].student,r.student-250000);
 near(C.run(D,{escalation:10})[i].paid,1.10*r.paid);
 near(C.run(D,{kwh:.4})[i].paid,r.paid);
 near(C.run(D,{shop:120})[i].paid-r.paid,3106399.069732*.06*85*1.35);
 near(C.run(D,{metal:9})[i].paid-r.paid,3106399.069732*1.15*1.35);
}
assert(cost[1].paid<cost[0].paid&&cost[1].paid<cost[2].paid);
const breakEven=C.crossing(D,{},0,1),at=C.run(D,{cell:breakEven});
near(at[0].paid,at[1].paid);near(breakEven,108.983);
const test=C.run(D,{cell:90});assert(test[0].paid<test[1].paid);
for(const x of [{cell:0},{metal:NaN},{share:101},{trade:-1},{gift:-1},{risk:null}])assert.throws(()=>C.run(D,x));
for(const [p,size] of files)assert.equal(fs.statSync(p).size,size,p);
assert.equal(files.length,4);
const stage=+read('website/main.js').match(/const reviewed=(\d+);/)[1];
assert(stage>=24);
if(stage===24)assert(read('REVIEW_QUEUE.md').includes('| 1 | 25 |'));
console.log('443 M23 lines, 353 cost entries, 3 cover depths, 17 quote groups, all labor, gift, escalation and break-even checks passed.');
