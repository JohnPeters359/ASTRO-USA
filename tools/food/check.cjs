'use strict';
// Cross-check the actual browser calculator against the independently generated CSV tables.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const scripts=['library30','cad12','food-data','settlement11','farm12','cargo11','outage11','settlement-ui'];
const [s,c,m,o,f,b]=vm.runInNewContext(scripts.map(x=>fs.readFileSync('website/'+x+'.js','utf8')).join('\n')+'\n;[Settlement11,{...HARVEST12,scene:SOLIDS12.scene},{...HARVEST12,...HARVEST11},OUTAGE11,FILES30.filter(r=>r[0].includes("/food/")),CARGO11]');
function near(x,y,t=1e-6){assert.ok(Math.abs(x-y)<t,x+' vs '+y)}
function compare(r,args){
  const a=s.run(args);
  near(a.kcal,r.kcal);near(a.limit,r.factor);near(a.net,r.chamberNetO2);
  near(a.o*100,r.chamberPct);near(a.uptake,r.plantCO2);near(a.back,r.residueCO2);
  near(Math.max(0,a.need),r.makeupCO2);near(Math.max(0,-a.need),r.scrubCO2);
  near(a.energy,r.powerKWh);near(a.deficit,r.trimO2);
  near(s.run({...args,ratio:'crop'}).net,r.cropNetO2);
  assert.equal(+a.ok,+r.passAll);
}
const csv=fs.readFileSync('primary-habitat/water/Bay-outages.csv','utf8').trim().split(/\r?\n/);
const header=csv.shift().split(',');
assert.equal(csv.length,66);
for(const line of csv){
  const fields=line.split(',');
  assert.equal(fields.length,header.length);
  const r=Object.fromEntries(header.map((k,j)=>[k,fields[j]]));
  compare(r,{fail:r.off});
  near(1360-s.run({fail:r.off}).n,r.traysDown);
}
const cases=[{},null,{hold:true},{ret:95},{ret:99},{ret:100},{solids:false},{extra:false},
 {extra:false,ret:99},{extra:false,ret:100},{cost:1.1},{rate:70},...['W','E','S','all'].map(fail=>({fail}))];
const [head,...values]=fs.readFileSync('primary-habitat/water/Farm-sensitivity.csv','utf8').trim().split(/\r?\n/);
cases.forEach((args,i)=>{if(args)compare(Object.fromEntries(head.split(',').map((k,j)=>[k,values[i].split(',')[j]])),args)});
assert.equal(b.recycle.length,16);
for(const [ret,solids,q,net,pct,backup,co2,year] of b.recycle){
  const a=s.run({ret:ret*100,solids:solids>0,ratio:q>1.05?'crop':'prior'});
  near(a.net,net);near(a.o*100,pct);near(a.deficit,backup);
  near(a.need,co2);near(a.need*365,year);
}
assert.equal(m.plan.length,66);
assert.equal(m.nut.length,42);
for(const [tag,crop,tier,n] of m.plan){
  assert.equal(c.program[tag][1],tier);
  assert.equal(m.rows[c.program[tag][0]]?.name??'Replant reserve',crop);
  assert.ok(c.scene.some(p=>p[0]===tag));
  assert.ok(n<=tier*10);
}
assert.equal(s.run({fail:'all'}).kcal,0);
assert.ok(!s.run({extra:false}).ok);
assert.equal(f.length,fs.readdirSync('primary-habitat/food').length);
for(const [path,size]of f)assert.equal(fs.statSync(path).size,size,path);
console.log('Stage 11 browser passed 66 bay outages, 15 operating cases, 16 gas balances, placement assignments and download sizes.');
