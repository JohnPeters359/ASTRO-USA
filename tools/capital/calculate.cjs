'use strict';
const fs=require('node:fs'),vm=require('node:vm');
const path='primary-habitat/capital/';
const D=JSON.parse(fs.readFileSync(path+'Capital-basis.json','utf8'));
const calc=vm.runInNewContext(fs.readFileSync('website/capital-model.js','utf8')+'\nCapitalModel;');
const cases=calc.run(D);
const results=cases.map(({lines,...other})=>other);
const tests=[['Base',{}],['Fabrication at 30 h per tonne',{shop:30}],['Fabrication at 120 h per tonne',{shop:120}],['Stock at $6/kg',{metal:6}],['Stock at $12/kg',{metal:12}],['Storage at $120/kWh',{cell:120}],['Storage at $360/kWh',{cell:360}],['Deck rates doubled',{deck12:1240,deck36:1960}],['Half of eligible work',{share:50}],['Equipment gift of $250,000',{gift:250000}],['No risk reserve',{risk:0}],['10% price uplift',{escalation:10}]];
const sensitivity=tests.map(([name,change])=>({name,change,totals:calc.run(D,change).map(({depth,paid,student,saved})=>({depth,paid,student,saved}))}));
const thresholds=[calc.crossing(D,{},0,1),calc.crossing(D,{},1,2)];
fs.writeFileSync(path+'Capital-cases.json',JSON.stringify({date:D.asof,inputs:D.defaults,results,sensitivity,thresholds},null,1)+'\n');
for(const v of results){console.log(v.depth,'direct reserve paid student hours savings',...[v.direct,v.reserve,v.paid,v.student,v.tradeH,v.proH,v.prepH,v.saved,v.works,v.power,v.annualDelta,v.eligible].map(x=>Math.round(x)));}
console.log('crossings',thresholds);
console.table(Object.fromEntries(Object.entries(results[1].groups).map(([k,t])=>[k,[t.purchases,t.direct,t.reserve,t.prepH].map(Math.round)])))
