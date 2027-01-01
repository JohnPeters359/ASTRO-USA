'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
// Current P11 checks live in tools/reinforce. The retained Stage 19 data is lunar dispatch.
const [night,lunar,bank]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n;[Night19,LUNAR19,B18]',{outside:href=>href,download:href=>href});
assert.deepEqual(fs.readdirSync('primary-habitat/structure').sort(),['CFD-ports.csv','Farm-loads.csv','Lunar-night.csv','Night-demand.csv']);
const fmt=(x,n)=>Number(x).toFixed(n);
let n=0;
for(const [depth,cases] of Object.entries(lunar)){
 const html=night.describe(depth,fmt);
 assert.ok(html.includes('KRUSTY')&&html.includes('No NASA unit')&&html.includes('20 kW')&&html.includes('Night-demand.csv'));
 if(+depth===12)for(const t of ['112.71','318.4','334.3','381.7','50.3'])assert.ok(html.includes(t));
 const b=bank.Moon[depth];
 assert.equal(Object.keys(cases.trace).length,Object.keys(b.cases).length);
 for(const [name,r]of Object.entries(cases.trace)){
   assert.equal(r.length,12);
   for(let i=0;i<=12;i++){
    const z=night.draw(depth,name,i,b.use,fmt);
    assert.ok(z.includes('<polyline')&&z.includes('No fission generation')&&!/NaN|undefined|Infinity/.test(z));
    assert.ok(z.includes(i?'Elapsed Earth days':'Lunar day and night cycles'));
    if(+depth===12&&!i&&name==='Base')assert.ok(z.includes('272 of 8505')&&z.includes('131.09'));
    n++;
   }
 }
}
console.log('Checked '+n+' diagrams for the current lunar battery comparison.');
