
'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>fs.readFileSync(p,'utf8');
const scripts=['launch-data','launch-files','launch'].map(k=>read('website/'+k+'.js')).join('\n');
const nodes={},el=id=>nodes[id]??={value:'',querySelectorAll(){return []}};
const host={};
const {L,M,render}=vm.runInNewContext(scripts+'\n({L:LAUNCH,M:LaunchMath,render:launchStudy})',{
 el,esc:String,outside:h=>h,download:h=>h,missionTable:(h,r)=>JSON.stringify(r)
});
function near(v,x,tol=.00001){assert.ok(Math.abs(v-x)<tol,v+' differs from '+x)}
for(const p of L.packages){
 const c=M.evaluate(p,L.a.r,p.kg,L.a.kit);
 for(const [key,val]of Object.entries(L.baseline[p.code])){
   if(val===null)assert.equal(c[key],null);else near(c[key],val);
 }
}
const R=L.packages[0];
near(M.evaluate(R,.1,14515,.1).ss,1566);
near(M.evaluate(R,.1,14515,.1).ng,864.05);
near(M.evaluate(R,.1,14515,.1).hi,-966.5);
near(M.evaluate(R,.1,14515,.1,7.3).ss,1750);
assert.equal(M.evaluate(R,.1,1,.2,18).ss,null);
assert.equal(M.evaluate(R,.1,1,.2,11).ng,null);
assert.ok(M.evaluate(R,.1,14515,.1,16).ss<0);
assert.ok(M.evaluate(L.packages.find(p=>p.code==='K'),.7,null,0).ng<0);
assert.ok(M.section(4.3,3.6576,0).margin<0);
near(M.section(4.3,3.20,.12).margin,18.421356);
near(M.section(4.7,3.6576,.12).margin,32.05594);
el('lxPkg').value='R';el('lxPlan').value=1;el('lxWall').value=120;
render(host);
el('lxReset').onclick();
assert.match(el('lxLegBars').innerHTML,/966\.5 kg over/);
let cases=0;
for(const p of L.packages){
 el('lxPkg').value=p.code;el('lxPkg').onchange();
 if(p.kg===null)assert.match(el('lxStats').innerHTML,/Unknown/);
 for(const dest of ['earth','moon','mars'])for(const l of [3,p.l,11,16,18])for(const r of [0,100,700]){
   el('lxLen').value=l;el('lxRad').value=r;el('lxLeg').value=dest;el('lxLeg').onchange();
   for(const id of ['lxStats','lxLegBars','lxDrawing','lxMatrix','lxLegCopy','lxOutcome'])assert.doesNotMatch(el(id).innerHTML,/undefined|NaN|Infinity/);
   cases++;
 }
}
for(const [i,g]of L.gates.entries()){
 el('lxGateButtons').onclick({target:{closest(){return {dataset:{idx:i}}}}});
 assert.ok(el('lxGate').innerHTML.includes(g[3]));
}
for(const n of [-1,0,6.25,'',150001]){
 el('lxMass').value=n;el('lxMass').oninput();assert.match(el('lxStats').innerHTML,/Unknown/);
}
assert.ok(host.innerHTML.includes('19 and 39'));
assert.ok(host.innerHTML.includes('ASTRO-USA_Launch_Review.zip'));
console.log(cases+' interactive cases, all baseline deltas, invalid input, both profile limits and 9 evidence gates passed.');
