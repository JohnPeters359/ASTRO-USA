// Exercise the static view with local data. No browser or network required.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=f=>fs.readFileSync(f,'utf8');
const main=read('website/main.js');
const SC=['site-files','site-geometry','site-study'].map(n=>read('website/'+n+'.js')).join('\n')+
 main.slice(main.indexOf('const docnames='),main.indexOf('function library('))+
 main.slice(main.indexOf('const queue='),main.indexOf('const tid='))+
 '\n;({siteStudy,SITE_GEOMETRY,reviewed,queue})';
for(const [key,area] of Object.entries({pilot:'1,679',expanded:'2,676',discovery:'12.79 ac',zucrow:'16.91 ac',drawings:''})){
 const nodes={},mainDOM={},el=id=>nodes[id]??={checked:true,value:'0',classList:{toggle(){}}};
 const {siteStudy,SITE_GEOMETRY:G,reviewed,queue}=vm.runInNewContext(SC,{el,main:mainDOM,esc:String,num:n=>n.toLocaleString('en-US'),$:()=>({}),toolbar:()=>'',ico:()=>'',casesBar:()=>'',outside:h=>h,download:h=>h});
 assert.equal(reviewed,4);assert.equal(queue.length,28);assert.match(queue[27][1],/Training tab/);assert.match(queue[27][1],/only multiple-choice/);assert.match(queue[26][1],/Zucrow/);
 siteStudy(key);
 assert.ok(mainDOM.innerHTML.includes('Builder')||mainDOM.innerHTML.includes('Review issue')||mainDOM.innerHTML.includes('Mission Control'));
 if(key==='drawings'){
    assert.equal((mainDOM.innerHTML.match(/\.dxf"/g)||[]).length,12);
    for(const p of mainDOM.innerHTML.matchAll(/href="(primary-habitat[^"]+)"/g))assert.ok(fs.existsSync(p[1]));
    continue;
 }
 assert.ok(el('smetrics').innerHTML.includes(area));
 const candidate=G.cases[key]||(key==='discovery'?G.tract:G.zucrow);
 for(const zone of candidate.blocks){
    el('sChoice').value=zone.id;el('sChoice').oninput();
    assert.ok(el('sInfo').innerHTML.includes(zone.note));assert.ok(el('sScene').innerHTML.includes('data-zone="'+zone.id+'"'));
    assert.doesNotMatch(el('sScene').innerHTML,/NaN|undefined|Infinity/);
 }
 el('sRange').value=30;el('sRange').oninput();assert.match(el('sTest').textContent,/Inside test/);
 if(!G.cases[key]){
    el('sChoice').value='PV2';el('sOptional').checked=false;el('sOptional').oninput();
    assert.equal(el('sChoice').value,'D');
    assert.ok(!el('sScene').innerHTML.includes('data-zone="PV2"'));
    assert.ok(el('smetrics').innerHTML.includes(((candidate.occupied-17956)/G.acre).toFixed(2)));
    assert.ok(el('sTable').innerHTML.includes(((candidate.left+17956)/G.acre).toFixed(2)));
 }else assert.ok(mainDOM.innerHTML.includes('inside ADM'));
}
console.log('All five site views, zone selections, optional field accounting, downloads and review sequence passed.');
