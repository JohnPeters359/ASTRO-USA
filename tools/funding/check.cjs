'use strict';
const {M,F,D,read}=require('./model.cjs'),fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const sum=(rows,k)=>rows.reduce((s,r)=>s+r[k],0),near=(x,y,e=.0001)=>assert(Math.abs(x-y)<e,x+' vs '+y);
const load=rel=>JSON.parse(read('primary-habitat/'+rel+'.json'));
const caps=load('capital/Capital-cases').results,ops=load('operating/Operating-cases').cases,report=load('funding/Funding-cases');
const files=vm.runInNewContext(read('website/funding-files.js')+';FUNDING_FILES');
assert.equal(files.length,3);
for(const [path,n]of files)assert.equal(fs.statSync(path).size,n);
for(const f of ['funding-model','funding-data','funding-files','funding26'])assert(read('index.html').includes('website/'+f+'.js'));
const queue=read('REVIEW_QUEUE.md'),stage=+queue.match(/(\d+) of 30/)[1];
assert(stage>=26);if(stage===26)assert(queue.includes('| 1 | 27 | Builder handover and Zucrow verification'));
assert.equal(F.actions.length,9);assert.equal(F.packages.length,15);
function verify(v){
 const {key,packs,lines,months,quarters,quotes,a,total}=v;
 const selected=a.student?'withStudents':'paid';
 assert.equal(months.length,key.Y.end);assert.equal(quarters.length,Math.ceil(months.length/3));
 for(const p of packs){
   assert(p.start>=0&&p.len>0&&p.lead<=p.len&&(p.float===null||p.float>=0));
   assert(p.expenses>=0&&p.gap>=0&&p.gift<=p.giftMax&&p.assigned<=p.need+.001);
   for(const pred of p.before)assert(p.start>=key[pred].end+p.wait);
   near(p.assigned+p.gap,p.need);near(p.expenses+p.hold+p.renewal,p.need);
   assert(p.gate&&p.stop&&p.scope&&p.partner&&p.owner&&p.quotes.length);
 }
 for(const g of [months,quarters]){
   for(const [k,val]of Object.entries({total:total.need,release:total.need,assigned:total.assigned,gap:total.gap,expenses:total.expenses,hold:total.hold,renewal:total.renewal}))near(sum(g,k),val);
   near(g.at(-1).cumulative,total.need);
 }
 near(total.assigned+v.unallocated,Object.values(a.cash).reduce((s,x)=>s+x,0)+a.flex);
 near(total.gift+v.rejected,Object.values(a.goods).reduce((s,x)=>s+x,0));
 near(sum(lines,selected),total[selected]);near(total.gift+total.need,total[selected]);
 near(sum(quotes.filter(q=>q.counted),'amount'),total[selected]);
 assert.equal(quotes.length,30);assert(quotes.every(q=>q.ids&&q.by>=1&&Number.isFinite(q.lead)));
 assert.equal(quotes.filter(q=>!q.counted).map(q=>q.id).join(','),'Q01,Q02');
 near(quotes.find(q=>q.id==='Q39').amount,total.hold);near(quotes.find(q=>q.id==='Q52').amount,total.renewal);
 near(key.P.start,key.D.start);near(key.P.end,key.V.end);near(key.Y.flex,0);
 return v;
}
for(const [j,depth]of [0,12,36].entries()){
 const v=verify(M.run({depth})),{lines,key,months,...short}=v;
 assert.equal(JSON.stringify(short),JSON.stringify(report.cases[j]));
 const c=caps.find(r=>r.depth===depth),o=ops.find(r=>r.depth===depth);
 near(v.base.paid,c.paid);near(v.base.withStudents,c.student);near(v.base.giftMax,c.eligible);
 near(key.Y.paid,o.paid);near(key.Y.withStudents,o.student);
 near(v.first.paid,103346.01);near(v.first.withStudents,101756.01);near(key.S.paid,73950);
 near(key.M.paid,29396.01);near(v.first.hold,34448.67);near(v.first.expenses,68897.34);
 near(v.total.paid,c.paid+o.paid+29396.01);near(v.total.withStudents,c.student+o.student+27806.01);
 near(v.total.assigned,0);near(v.total.gift,0);near(v.total.gap,v.total.paid);
 assert.equal(v.packs.length,depth?15:14);assert.equal(lines.length,depth?407:393);
 assert.equal(v.handover,60);assert.equal(v.critical.join(''),'SMDHLUFIV');assert.equal(!!key.R,!!depth);
 for(const [id,count]of Object.entries({'SP-2':14000,'SP-6':3800,'SP-4':2100,'SP-1':12000,PM:16000}))near(sum(lines.filter(x=>x.id===id),'qty'),count);
 for(const l of lines)if(l.from==='C24')assert(l.source in D.sources);
 for(const days of [14,30,90])for(const runs of [0,1,Math.floor(365/(days+2))]){
    const x=verify(M.run({depth,days,runs,student:1,goods:{F:1e9,B:1e9,I:1e9,E:100},cash:{M:1e5,Y:1500},flex:125000}));
    near(x.total.gift,c.eligible);near(x.key.M.gap,0);near(x.total.restricted,29396.01-1590+1500);
    near(x.key.Y.gap,x.key.Y.withStudents-1500);near(x.key.E.gift,0);
 }
}
const b=M.run();near(b.total.giftMax,2308582.10,.01);near(b.total.paid,221944465.30,.01);
near(b.peak.quarter,5);near(b.peakCash.quarter,5);near(b.peak.total,57771558.44,.01);
near(b.peakCash.expenses,27540930.35,.01);near(b.peak.release,b.key.H.paid+b.key.C.paid);
near(verify(M.run({flex:1e9})).total.gap,b.key.Y.paid);
near(verify(M.run({cash:{M:1e4}})).first.gap,93346.01);
near(verify(M.run({depth:0,cash:{R:123}})).unallocated,123);
near(verify(M.run({cash:{S:90000},flex:20000})).key.M.gap,9396.01);
for(const [delay,n]of [[{H:6},66],[{C:10},60],[{C:11},61],[{E:18},60],[{R:9},61],[{M:2},62],[{Y:4},60],[{L:1,U:1},62]]){
 const x=verify(M.run({delay}));assert.equal(x.handover,n);near(x.total.paid,b.total.paid);
}
for(const args of [{depth:3},{student:2},{cash:{S:-1}},{flex:Infinity},{goods:{X:1}},{delay:{P:1}},{delay:{B:2.1}},{delay:{H:25}},{days:30,runs:12}])assert.throws(()=>M.run(args));
console.log('F26 OK · 3 cover budgets, quote allocations, labor, sponsor caps, operating schedules, delays and download checks.');

