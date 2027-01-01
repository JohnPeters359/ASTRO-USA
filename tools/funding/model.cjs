'use strict';
const fs=require('node:fs'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const [M,F,A,D]=vm.runInNewContext(['data','capital-data','capital-model','operating-data','operating-model','funding-data','funding-model'].map(n=>read('website/'+n+'.js')).join('\n')+';[FundingModel,FUNDING26,ASTRO,CAPITAL24]');
module.exports={M,F,A,D,read};
if(require.main===module){
 const reports=[0,12,36].map(depth=>M.run({depth}));
 const path='primary-habitat/funding/';
 const slim=v=>{const {lines,key,months,...data}=v;return data};
 const out={date:F.date,units:'USD, relative months starting at 1. Package starts stored zero-based and ends exclusive.',actions:F.actions,references:F.references,cases:reports.map(slim)};
 fs.writeFileSync(path+'Funding-cases.json',JSON.stringify(out,(k,v)=>{
  if(typeof v==='number'&&!Number.isFinite(v))throw Error(k);return v;
 })+'\n');
 const b=reports[1];
 console.table(b.packs.map(r=>[r.id,r.start+1,r.end,r.float,Math.round(r.paid),Math.round(r.giftMax),r.quotes.join(' ')]));
 console.log('Study',b.first,'Base',b.base.paid,'Total',b.total.paid,'Peak',b.peak.quarter,b.peak.total,'Cash peak',b.peakCash.quarter,b.peakCash.expenses,'#',b.quotes.length,b.lines.length);
}
