'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [fea,shell,night,lunar,bank,files,s]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Structure19,SHELL19,Night19,LUNAR19,B18,STRUCTURE_FILES,S19]',{outside:href=>href,download:href=>href});
assert.equal(files.length,fs.readdirSync('primary-habitat/structure').length);
for(const [file,n]of files)assert.equal(fs.statSync(file).size,n);
assert.equal(files.some(([path])=>path.includes('Firm-power')),false);
let fmt=(x,n)=>Number(x).toFixed(n),count=0;
for(const [part,{Vacuum2:v}]of Object.entries(shell)){
 assert.equal(v.grid.length,v.i.length);
 assert.equal(new Set(v.i).size,v.i.length);
 assert.ok(Math.max(...v.i)<(v.x.length-1)*(v.y.length-1));
 assert.ok(Math.abs(Math.max(...v.grid)/10-v.peak)<=.051);
 for(const ext of ['Vacuum','Standard Earth','Zucrow proxy','Mars low','Mars high'])for(let p=0;p<5;p++){
  const r=fea.lookup(part,ext,p);
  assert.ok(Math.abs(r[9]-v.peak*Math.abs(r[5])/202.65)<.0001);
  count++;
 }
}
assert.equal(count,100);
assert.equal(s.Layouts.length,18);
assert.equal(s['Cover-FE'].length,228);
assert.ok(+fea.lookup('Bay','Standard Earth',0)[5]<0);
assert.equal(+fea.lookup('Bay','Standard Earth',3)[5],0);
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
console.log('Checked '+count+' pressures and '+n+' lunar diagrams, all '+files.length+' structural downloads.');
