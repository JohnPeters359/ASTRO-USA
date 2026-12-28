'use strict';
const vm = require('node:vm'), fs = require('node:fs'), assert = require('node:assert/strict');
const read = name => fs.readFileSync('website/'+name+'.js','utf8');
const code = ['assembly-data','assembly-site','assembly','layout-data','assembly-files'].map(read).join('\n');
const {engine,builds,files} = vm.runInNewContext(code+'\n({engine:HabitatCAD,builds:LAYOUTS.cases,files:ASSEMBLY_FILES})',{Math});
const close = (a,b) => assert.ok(Math.abs(a-b)<1e-5,a+' != '+b);
let paths=0;
for(const s of [builds.LR1,builds.LR2]){
  for(const b of s.bays) {
    for(const [u,v] of b.ends){
      const p=[...b.mid,0],yaw=v>p[1]?0:Math.PI,n=Math.abs(v-p[1]);
      engine.move(s,b.level,p,yaw,n);
      close(p[0],u);close(p[1],v);
      engine.move(s,b.level,p,yaw,-n);
      close(p[0],b.mid[0]);close(p[1],b.mid[1]);paths++;
    }
    const p=[...b.mid,0];
    engine.move(s,b.level,p,Math.PI/2,15);
    assert.ok(Math.abs(p[0]-b.mid[0])<=.551);
  }
  assert.ok(engine.free(s,1,0,0));
  assert.ok(engine.free(s,1,29,0));
  assert.ok(!engine.free(s,1,30.57,0));
  for(const x of [-23.4,-11.55,11.55,23.4]){
    const p=[x,-4.25,0];
    engine.move(s,1,p,0,8.5);close(p[1],4.25);
  }
}
assert.equal(paths,108);
for (const stroke of [0,.5,1]) {
  const y=engine.geometry('LR2',{focus:'T1-1-02',mode:'detail',stroke}).v.filter((_,i)=>i%3===1);
  close(Math.max(...y)-Math.min(...y),3.8+3.4*stroke);
}
const draw=engine.renderer();
let frames=0;
for(const [key,mode,target,span,cut=false] of [
  ['LR1','split',[4,4.5,6],92],['LR2','orbit',[4,0,4],94],['LR2','detail',[-19.25,23,2.75],11.6,true],
  ['LR2','walk',[-19.25,20.3,3.11],1.37],['ZC01','orbit',[83,18,0],646],
  ['PACK','orbit',[0,0,4.7],21],['DEPLOY','orbit',[0,0,3.1],23]
]){
  const m=engine.geometry(key,{mode,lv:1,focus:'F-C1',cut});
  assert.ok(m.idx.length>0&&m.v.every(Number.isFinite)&&m.idx.length===3*m.sh.length);
  const walk=mode==='walk';
  const p=draw(m,{target,scale:360/span,yaw:walk?0:-.56,pitch:walk?.09:.71,walk},360,260);
  assert.equal(p.image.length,360*260*4);
  let hits=0;
  for(let y=0;y<260;y+=6)for(let x=0;x<360;x+=6)if(p.hit(x,y))hits++;
  assert.ok(hits>5,key+' '+mode+' is empty');frames++;
}
for(const [path,bytes] of files)assert.equal(fs.statSync(path).size,bytes,path);
const main=read('main');
const {queue,reviewed}=vm.runInNewContext(main.slice(main.indexOf('const queue='),main.indexOf('const tid='))+'({queue,reviewed})');
assert.equal(queue.length,30);assert.ok(reviewed>=6);
for(const term of ['drivable rover','brake','reverse','Earth','Moon','Mars'])assert.ok(queue[28][1].includes(term));
assert.match(queue[29][1],/entire website/);
console.log('CAD viewer OK',paths,'door round trips, 3 sleeve lengths,',frames,'renders,',files.length,'downloads.');
