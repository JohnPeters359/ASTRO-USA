'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=p=>fs.readFileSync(p,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const src=read('website/main.js');
const [F,M,A,queue,launch,p]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n'+src.slice(src.indexOf('const queue='),src.indexOf('const tid='))+'\n;[Field,MISSION,ASTRO,queue,LaunchMath,P11_INFO]');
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
for(const r of M.Control_equipment)assert(r[5].split(' ').every(k=>A.quotes.some(q=>q[0]===k)));
assert.equal(A.links.filter(r=>r[10]==="Check direction").length,5);
assert.equal(M.Control_equipment[8][2],'2');
for(let t=-60;t<1440;t+=2){
 const v=F.values(t);assert.equal(v.length,12);assert.ok(v.every(Number.isFinite));assert.ok(v[10]>=.249999&&v[10]<=.450001);
}
for(const [days,people,cal,,ox,co2,water,,hours] of M.Crew_totals){
 assert.equal(+people,6*days);assert.equal(+cal,18210*days);assert.equal(+hours,48*days);
 assert(Math.abs(ox-4.92*days)<1e-6);assert(Math.abs(co2-6.24*days)<1e-6);
 assert.equal(+water,15*days);
}
const r=launch.evaluate({code:'R',d:4.3,l:8.5},.1,p.mass.Room,.1);
assert.equal(r.d,4.5);assert.equal(r.length,8.8);
assert(r.m>30337&&r.m<30338&&r.hi<0);
assert.equal(queue.length,30);assert.match(queue[27][1],/only multiple-choice/);
console.log('Mission demand, 35 requirements, equipment, 12 channels and launch package checked.');
