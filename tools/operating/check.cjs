'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(p,'utf8'),sum=(rs,key)=>rs.reduce((t,r)=>t+r[key],0);
const [D,C,O,M,downloads]=vm.runInNewContext(['capital-data','capital-model','operating-data','operating-model','operating-files'].map(f=>read('website/'+f+'.js')).join('\n')+';[CAPITAL24,CapitalModel,OPERATING25,OperatingModel,OPERATING_FILES]');
const caps=C.run(D),rows=M.compare(O,caps),[,b,c]=rows,near=(x,y,e=.0001)=>assert(Math.abs(x-y)<e,x+' vs '+y);
const report=JSON.parse(read('primary-habitat/operating/Operating-cases.json'));
assert.equal(JSON.stringify(rows),JSON.stringify(report.cases));
for(const [path,n]of downloads)assert.equal(fs.statSync(path).size,n);
assert.equal(downloads.length,3);
assert.equal(O.hours+O.overlap,49.5);near(b.control,5346);near(b.overlap,135);near(b.relief,891);near(b.seatH,4320);
near(b.donated,716);near(b.oversight,71.6);near(b.paid-b.student,18974);
near(b.control*55,294030);near(b.added,387947.23,.01);near(b.addedStudent,385509.23,.01);
near(b.cashPaid,2114338.97,.01);near(b.annual,1988275.50,.01);near(b.paid,4102614.47,.01);near(b.student,4083640.47,.01);
near(b.services,43250*241+2000*372);near(b.energy.imported,0);near(b.bank.brush,412.661816);
assert.equal(b.peak.year,30);assert(c.paid<b.paid&&c.capital+30*c.paid>b.capital+30*b.paid);
for(const k of ['water_L','N2_need_kg','CO2_feed_kg']){
 const t=D.audit.find(i=>i.id==='90-'+k);
 assert.equal(t.treatment,'Stage 25 operating supply');near(O.resources['12/90'][k],+t.total);
}
assert.equal(Object.keys(O.power).length,468);
for(const [k,v]of Object.entries(O.power)){
 const [d,days,runs,always,dim]=k.split('/').map(Number),cap=caps.find(x=>x.depth===d);
 assert(days*runs+runs*2<=365&&v.length===10);
 const r=M.run(O,cap,{days,runs,always,dim});
 const {load,pv,imported,spill,loss,gapHours,peak,start,minimum,december}=r.energy;
 near(pv+imported,load+spill+loss);
 assert(v.every(x=>Number.isFinite(x)&&x>=0));assert(start<=r.bank.usable&&minimum<=start);
 assert(gapHours<=8760&&peak*gapHours+.05>=imported&&december<=imported);
 assert.equal(r.days+r.idle,365);assert.equal(r.days,days*runs);assert.equal(r.crew,6*r.days);
 assert.equal(r.bank.cams,d?112:107);
 assert.equal(r.lines.length,55);assert.equal(r.assets.length,22);assert.equal(r.groups.length,9);
 near(r.control,(always?365:r.days)*59.4);
 near(r.cashPaid+r.annual,r.paid);near(r.cashStudent+r.annual,r.student);
 near(sum(r.groups,'paid'),r.paid);near(sum(r.groups,'student'),r.student);
 near(r.paid-r.student,r.donated*35-r.oversight*85);near(r.studentHours,r.paidHours-r.donated+r.oversight);
 near(sum(r.assets,'annual'),r.annual);
 near(r.services,cap.energy*241+cap.pcsKW*372);
 near(r.lines.find(l=>l.name==='Shell, deck and drainage review').qty,cap.annualH);
 near(sum(r.lines.filter(l=>l.unit==='kWh'),'qty'),imported);
 const noCrew=O.resources[d+'/90'],live=O.resources[d+'/'+days];
 near(1000*sum(r.lines.filter(l=>['Farm make-up','Additional water'].includes(l.name)),'qty'),noCrew.farm_L*r.idle/90+live.water_L*runs);
 for(const key of ['N2_need_kg','CO2_feed_kg']){
    near(r.lines.find(l=>l.name===(key==='N2_need_kg'?'Nitrogen':'Carbon dioxide')+' replacement').qty,live[key]*runs);
 }
 for(const i of r.lines)if(i.role!=='prep')near(i.paid,i.student);
 if(!runs){near(sum(r.lines.filter(l=>['Q54','Q56'].includes(l.q)),'paid'),0);near(r.crew,0)}
}
for(const row of rows){
 const shares={};
 for(const it of row.assets){
   near(it.annual*it.life,it.cost);
   for(const id of it.ids.split(' '))shares[id]=(shares[id]||0)+it.fraction;
 }
 assert(Object.values(shares).every(n=>n<=1));assert.equal(shares['FP-3'],660/693);
 let cash=0;
 for(const y of row.years){
   near(y.cost,sum(row.assets.filter(z=>y.year%z.life===0),'cost'));
   cash+=row.annual-y.cost;assert(cash>=-.01);
 }
}
const calc=x=>M.compare(O,[caps[1]],x)[0];
const idle=calc({runs:0});assert.equal(idle.added,null);assert.equal(idle.allocatedStudent,null);near(idle.paid,b.paid-b.added);
for(const {inputs,paid,student,name}of report.sets){
 const v=calc(inputs);near(v.paid,paid);near(v.student,student);
 if(name==='dim'){near(v.bought,59179.65429);assert.equal(v.energy.gapHours,208)}
}
near(calc({share:0}).student,b.paid);near(calc({share:50}).student,b.paid-9487);
near(calc({battery:2}).paid,b.paid-b.services*.02);
near(calc({grid:1}).paid,b.paid+b.energy.load*.137);
near(calc({always:1}).paid-b.paid,898425);
near(calc({renew:0}).paid,b.cashPaid);near(calc({stipend:100}).paid-b.paid,54000);
for(const days of [14,30,90])for(let n=1;n<=M.maxRuns(days);n++){
 const v=calc({days,runs:n,dim:1,share:65});
 near(v.allocated*n,v.paid);near(v.allocatedStudent*n,v.student);
 near(v.idlePaid+v.added*n,v.cashPaid);near(v.idleStudent+v.addedStudent*n,v.cashStudent);
}
for(const invalid of [{life:0},{life:2.5},{runs:4},{days:60},{share:101},{operator:NaN},{runs:-1},{electric:-1},{grid:5},{dim:'1'},{always:3}])assert.throws(()=>calc(invalid));
const ui=read('website/main.js'),queue=read('REVIEW_QUEUE.md'),site=read('website/site-study.js');
const stage=+ui.match(/const reviewed=(\d+);/)[1];assert(stage>=25);
if(stage===25)assert(queue.includes('| 1 | 26 |'));
if(stage<27)assert(queue.includes('Use the existing Zucrow design only.'));
assert(ui.includes('Use the existing Zucrow design only.')&&ui.includes('has not been confirmed or secured'));
assert(!/campus (site )?search|scout Purdue/i.test(ui+queue+site));assert(ui.includes('Operating25.show()'));
console.log('O25 verified · 468 hourly scenarios, 55 operating lines, 22 renewal groups, both labor cases and Zucrow scope.');
