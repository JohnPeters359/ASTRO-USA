'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=x=>fs.readFileSync(x,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const dom={},el=id=>dom[id]??={innerHTML:'',setAttribute(k,v){this[k]=v}};
const helpers={el,document:{getElementById:el},outside:p=>p,download:p=>p};
const [v,r,files]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[POWER16,Electrical16,POWER_FILES]',helpers);
const fmt=(x,d=1)=>Number(x).toFixed(d),metrics=x=>x.toString(),a=p=>p;
const frame=(t,key,body)=>{assert(key==='electrical'&&body.includes('e16cursor')===false&&body.includes('e16world'))};
const near=(x,y,t=.003)=>assert(Math.abs(x-y)<t,x+' != '+y);
for(const [p,n]of files)assert.equal(fs.statSync(p).size,n);
assert.equal(files.length,fs.readdirSync('primary-habitat/power').length);
assert(r.sheet(a).includes('E-1604.dxf'));
let hours=0;
for(const z of v.runs){
 el('e16world').value=z.w;el('e16cap').value=z.d;el('e16mode').value=z.mode;
 near(z.cost.reduce((a,b)=>a+b),z.days);
 near(z.panel.reduce((a,b)=>a+b[3],0),z.load);
 for(const view of ['day','trace']){
  el('e16view').value=view;el('e16cursor').value=0;
  r.page({frame,fmt,metrics,a});
  const chart=el('e16main').innerHTML,card=el('e16bottom').innerHTML;
  assert(!/NaN|undefined/.test(chart+card+el('e16summary').innerHTML));
  assert(chart.includes([z.w,z.d+'in',z.mode].join('-')+'.zip'));
  const [start,N,A,B,S]=z[view];assert.equal(S.length,view==='day'?24:72);
  for(let i=0;i<S.length;i++){
    el('e16cursor').value=i;el('e16cursor').oninput();hours++;
    near(N[i]+A[i]+B[i],S[i]);
    assert(el('e16time').textContent.includes(String(start+i)));
    assert(!/NaN|undefined/.test(el('e16tree').innerHTML));
  }
  if(view==='day')near(Math.max(...S),z.peak);
  else near(S.reduce((a,b)=>a+b),z.windows[2][1],.004);
 }
}
assert.equal(hours,2592);
console.log('Verified '+files.length+' downloads, all 54 power views and '+hours+' slider positions.');
const [site,rad,info]=vm.runInContext('[ZR7,RADIAL12,SOLAR16]',helpers);
assert.equal(Object.keys(rad.exits).length,14);
let plan=site.siteMap('H');
assert.equal((plan.match(/data-field="PV1"/g)||[]).length,120);
assert.equal((plan.match(/data-field="PV2"/g)||[]).length,120);
assert(!plan.includes('C-X2A')&&!plan.includes('C-X2B')&&!plan.includes('PV reserve'));
for(let d of [0,12,36]){
  el('e16world').value='Earth';el('e16cap').value=d;el('e16mode').value='Full';el('e16view').value='day';el('e16cursor').value=0;
  r.page({frame,fmt,metrics,a});
  const block=el('e16pv').innerHTML;
  assert(!/NaN|undefined/.test(block));
  assert(block.includes(String(info.summary[d].minAnnual-3120)));
  assert(block.includes(String(info.summary[d].minDec-6240)));
}
console.log('Verified 240 ground tables, 14 active landings and three demand comparisons.');
