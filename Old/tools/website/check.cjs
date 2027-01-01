// Run from the project root with Node 20 or later. No network calls.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const {readFileSync,existsSync} = require('node:fs');
const {createHash} = require('node:crypto');
const read = path => readFileSync(path, 'utf8');
const src = read('website/main.js');
const index = read('index.html');
new vm.Script(src);
// Extract the constant declarations only. No browser or server is required.
const workbook = vm.runInNewContext(
  read('website/data.js') + read('website/icons.js') +
  src.slice(src.indexOf('const zones='), src.indexOf('const tool=')) +
  src.slice(src.indexOf('const queue='),src.indexOf('const tid=')) +
  src.slice(src.indexOf('const docnames='),src.indexOf('function library(')) +
  '({ASTRO, ICONS, zones, areaTotal, queue, reviewed, docnames})'
);
const {ASTRO, ICONS, zones, areaTotal, queue, reviewed, docnames} = workbook;
const manifests = new Map(read('SHA256SUMS').trim().split(/\r?\n/).map(x=>[x.slice(66),x.slice(0,64)]));
assert.equal(ASTRO.files.length,35);
for (const [path,size] of ASTRO.files) {
  const content = readFileSync(path);
  assert.equal(content.length,size);
  assert.equal(createHash('sha256').update(content).digest('hex'), manifests.get(path),path);
  const name=path.split('/').pop().replace(/\.[^.]+$/,'');
  assert.ok(docnames[name],name);
}
for (const [,path] of index.matchAll(/(?:src|href)="([^"]+)"/g)){
  if(!path.startsWith('#')&&!path.startsWith('https:')) assert.ok(existsSync(path),path);
}
assert.equal(ASTRO.links.length,136);
const html = read('systems/flowchart/ASTRO-USA_Interactive.html');
const paths= new Set(ASTRO.links.map(x=>x[1]));
assert.equal(paths.size,125);
for(const key of paths)assert.ok(html.includes('data-e="'+key+'"'),key);
assert.equal(ASTRO.quotes.length,57);
assert.equal(areaTotal,2100);
for (const zone of Object.values(zones)){
  assert.equal(zone.rooms.reduce((a,b)=>a+b[1],0),zone.area);
  assert.ok(ICONS[zone.icon]);
}
for(let i=0;i<36;i++){
  const f=readFileSync('views/view-'+i+'.webp');
  assert.equal(f.toString('ascii',8,12),'WEBP');
  for (const key of Object.keys(zones)) {
    const [x,y]=ASTRO.anchors[i][key];
    assert.ok(x>0&&x<100&&y>0&&y<100);
  }
}
assert.equal(ASTRO.tasks.length,35);
const actionSet=new Set(queue.flatMap(q=>q[2]));
for(const task of ASTRO.tasks)assert.ok(actionSet.has(Number(task[0].slice(1))),task[0]);
assert.ok(reviewed<=queue.length);
assert.ok(queue.findIndex(q=>q[0].includes('Launch packaging')) < queue.findIndex(q=>q[0].includes('CAD assembly')));
console.log('All project links and checksums, path IDs, orbit views, room totals and work plan mappings passed.');
console.log((queue.length-reviewed)+' of '+queue.length+' stages remain.');
