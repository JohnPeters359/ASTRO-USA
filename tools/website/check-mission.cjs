// Project-root tests for the offline console, evidence register and site calculations.
'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=p=>fs.readFileSync(p,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const src=read('website/main.js');
const {F,M,A,queue,reviewed,titles,cams,roomSet}=vm.runInNewContext(
 scripts.slice(0,-1).join('\n')+src.slice(src.indexOf('const queue='),src.indexOf('const tid='))+
 src.slice(src.indexOf('const docnames='),src.indexOf('function library('))+
 '({F:Field,M:MISSION,A:ASTRO,queue,reviewed,titles:docnames,cams,roomSet})'
);
const near=(x,y,err=1e-5)=>assert(Math.abs(x-y)<err,x+' vs '+y);
for(const [p,n] of M.files){assert.equal(fs.statSync(p).size,n);assert.ok(titles[p.split('/').pop().split('.')[0]])}
assert.equal(M.files.length,10);
assert.equal(M.Mission_requirements.length,35);
const use=new Set(),tasks=new Set(A.tasks.map(row=>row[0]));
for(const [id,title,realm,blocks,basis,pass,lead,task,stages] of M.Mission_requirements){
 for(const item of blocks.split(' '))if(item!=='—')use.add(item);
 assert.ok(task.split(' ').every(t=>tasks.has(t)),id);
 assert.ok(stages.split(' ').every(n=>queue[n-1]),id);
 assert.ok([basis,pass,title,lead,realm].every(Boolean));
}
assert.equal(use.size,20);
assert.equal(M.Crew_day.reduce((a,r)=>a+Number(r[1]),0),24);
assert.equal(M.Asset_audit.length,12);
assert.equal(M.Control_equipment.length,25);assert.equal(M.Field_equipment.length,25);
assert.equal(M.Telemetry.length,12);
for(const r of M.Control_equipment)assert(r[5].split(' ').every(k=>A.quotes.some(q=>q[0]===k)));
assert.equal(A.links.filter(r=>r[10]==="Check direction").length,5);
assert.equal(M.Control_equipment[8][2],'2');
const files=[...Object.keys(roomSet),...cams.map(k=>'cam-'+k),'B-mars','B-off','cam-B-mars','cam-B-off','window-B','window-B-off','window-B-mars'];
for(const f of files){
 const b=fs.readFileSync('views/interior/'+f+'.webp');assert.equal(b.toString('ascii',8,12),'WEBP');assert.ok(b.length>12000)
}
for(let t=-60;t<1440;t+=2){
 const v=F.values(t);assert.equal(v.length,12);assert.ok(v.every(Number.isFinite));assert.ok(v[10]>=.249999&&v[10]<=.450001);
}
assert.equal(F.demand(90)[0],540);near(F.demand(90)[3],442.8);near(F.demand(30)[7],1440);
near(F.gross,5308.2902,.001);
const a=F.estimate();assert.equal(a.farm,26);assert.equal(a.ground,31);
near(a.footprint,1169.532,.001);near(a.available,173.077,.001);near(a.short,11260.465,.001);
near(F.estimate({roof:50}).covered,27.2839,.001);
assert.equal(F.estimate({field:12000}).short,0);
assert(F.estimate({site:1977.64,tiers:1}).buildingGap>0);
let cases=0;
for(const tier of [1,2,3,4])for(const decks of [1,2])for(const site of [1977.64,F.acre,F.gross,4*F.acre])for(const wet of [false,true])for(const roof of [0,25,50])for(const ca of [0,1])for(const bays of [0,1,2,3,4]){
 const r=F.estimate({site,wet,roof,tiers:tier,decks,case:ca,bays});
 assert(r.capacity>=r.canopy);assert(r.count<=decks*r.ground);
 assert(r.short>=0&&r.covered<=100);near(r.need*r.s.gcr+r.roofArea,r.gen/.19);
 if(!wet)assert(r.ground>=r.farm+5);cases++;
}
assert.equal(reviewed,5);assert.equal(queue.length,28);for(const term of ['Training tab','crew','Mission Control','SEARCH students','only multiple-choice','retries','mastery'])assert.ok(queue[27][1].includes(term));
assert.match(queue[27][1],/Training tab/);assert.match(queue[27][1],/only multiple-choice/);
console.log(cases+' land cases, '+files.length+' interior views, 12 channels, asset, cost, timing and traceability checks passed.');
