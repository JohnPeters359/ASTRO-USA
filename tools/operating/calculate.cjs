'use strict';
const fs=require('node:fs'),vm=require('node:vm');
const [D,C,O,M]=vm.runInNewContext(['capital-data','capital-model','operating-data','operating-model'].map(n=>fs.readFileSync('website/'+n+'.js','utf8')).join('\n')+';[CAPITAL24,CapitalModel,OPERATING25,OperatingModel]');
const caps=C.run(D);
const cases=M.compare(O,caps);
const tests={idle:{runs:0},short:{days:14},month:{days:30},base:{},two:{runs:2},three:{runs:3},dim:{dim:1},continuous:{always:1},fullBill:{grid:1},lowService:{battery:2},shortLife:{life:10},payCrew:{stipend:100},combined:{always:1,dim:1,life:10,battery:6,renew:125}};
const sets=Object.entries(tests).map(([name,inputs])=>{
 const r=M.compare(O,[caps[1]],inputs)[0];
 const {days,paid,student,cashPaid,cashStudent,added,addedStudent,allocated,allocatedStudent,annual,bought,control,paidHours,studentHours,peak,energy,donated}=r;
 return {name,inputs,days,paid,student,cashPaid,cashStudent,added,addedStudent,allocated,allocatedStudent,annual,bought,control,paidHours,studentHours,donated,peak:peak.cost,peakYear:peak.year,backup:energy.imported};
});
const out={asof:O.asof,defaults:M.defaults,fields:M.fields,sources:M.sources,cases,sets};
fs.writeFileSync('primary-habitat/operating/Operating-cases.json',JSON.stringify(out,(k,v)=>{
 if(typeof v==='number'&&!Number.isFinite(v))throw Error(k);
 return v;
})+'\n');
console.table(sets.map(r=>[r.name,...['cashPaid','added','addedStudent','annual','paid','student','bought','control'].map(k=>r[k]===null?'—':Math.round(r[k]))]));
console.table(cases[1].groups);
