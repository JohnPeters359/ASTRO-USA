'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),crypto=require('node:crypto');
const read=p=>fs.readFileSync(p,'utf8'),index=read('index.html'),src=read('website/main.js');
const scripts=[...index.matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [A,F,T,Q,n]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n'+src.slice(src.indexOf('const queue='),src.indexOf('const tid='))+'\n;[ASTRO,FILES30,Tour30,queue,reviewed]');
const manifests=new Map(read('SHA256SUMS').trim().split(/\r?\n/).map(x=>[x.slice(66),x.slice(0,64)]));
assert.equal(manifests.size,F.length);
for(const [path,size] of F){
 assert(!/^(Old|tools|website)\//.test(path));
 const b=fs.readFileSync(path);assert.equal(b.length,size,path);
 assert.equal(crypto.createHash('sha256').update(b).digest('hex'),manifests.get(path),path);
}
for(const [,path] of index.matchAll(/(?:src|href)="([^"]+)"/g)){
 if(!path.startsWith('#')&&!path.startsWith('https:'))assert(fs.existsSync(path),path);
}
const diagram=read('systems/flowchart/ASTRO-USA_Interactive.html'),paths=new Set(A.links.map(r=>r[1]));
assert.equal(A.links.length,136);assert.equal(paths.size,125);
for(const key of paths)assert(diagram.includes('data-e="'+key+'"'),key);
assert.equal(A.quotes.length,30);assert.equal(A.tasks.length,35);
assert.equal(Q.length,30);assert.equal(n,30);
assert(Q.findIndex(q=>q[0].includes('Launch packaging'))<Q.findIndex(q=>q[0].includes('CAD assembly')));
const stops=T.stops.map(r=>r.path);
assert.equal(stops.length,68);assert.equal(new Set(stops).size,stops.length);assert.equal(stops[0],'#overview');
for(const s of T.stops){assert.equal(T.canonical(s.path),s.path);assert(s.chapter&&s.title&&s.text)}
for(const [,h]of index.split('<nav id="nav"')[1].split('</nav>')[0].matchAll(/href="([^"]+)"/g))assert(stops.includes(h),h);
for(const [a,b]of [['#site/discovery','#site'],['#habitat/assembly/stacked','#habitat'],['#mission/layout/archive','#mission/layout'],['#habitat/food/P06','#habitat/food'],['#control/kit','#habitat/materials'],['#habitat/structure/p10','#habitat/structure']])assert.equal(T.canonical(a),b);
assert(stops.indexOf('#habitat/structure')<stops.indexOf('#habitat/flow'));
for(const k of ['#training/crew','#training/build','#training/ground','#game','#site/handover/models','#control/ground/cameras','#mission/launch','#costs/requests','#habitat/battery/moon','#plan/queue'])assert(stops.includes(k));
console.log(F.length+' downloads with checksums, '+stops.length+' stops, 30 stages, 35 actions and 125 interface paths verified.');

