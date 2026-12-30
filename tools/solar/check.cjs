'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),vm=require('node:vm');
const read=f=>fs.readFileSync(f,'utf8');
const scripts=[...read('index.html').matchAll(/<script defer src="([^"]+)"/g)].map(m=>read(m[1]));
new vm.Script(scripts.join('\n'));
const [solar,files,z,t,rad,pv]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Solar17,SOLAR_FILES,ZR7,Terrain13,RADIAL12,PV17]');
for(const [file,n]of files)assert.equal(fs.statSync(file).size,n);
assert.equal(files.length,fs.readdirSync('primary-habitat/solar').length);
const near=(a,b,t=.005)=>assert.ok(Math.abs(a-b)<t,a+' vs '+b);
const sum=a=>a.reduce((x,y)=>x+y,0);
for(const [name,mwh,net,missing,end]of [['base',259.87845,5.52734,0,3.00063],['snow',232.69285,-19.75536,17.60586,2.01357],['dim',184.51370,-62.53750,52.67234,0],['lost',150.02688,-93.78641,82.64410,0]]){
    const v=solar.solve('Earth',12,'both',name,12,12500,1);
    near(sum(v.q)/1000,236.794875);near(sum(v.pv)/1000,mwh);near(v.balance/1000,net);near(sum(v.def)/1000,missing);near(v.charge.at(-1)/1000,end);
    if(name==='base'){near(v.draw/1000,11.15546);near(v.minimum/1000,5.31315)}
}
for(const [layout,n,out]of [['pads',8512,219.70],['original',6240,166.63],['add',7770,206.81],['dense',9850,238.54],['both',10042,259.88]]){
    const v=solar.solve('Earth',12,layout,'base',12,0,0);
    assert.equal(v.count,n);near(sum(v.pv)/1000,out,.01);near(sum(v.def),v.remaining);
}
let scenarios=0;
for(const world of Object.keys(pv.worlds))for(const cover of [0,12,36]){
    const earth=world==='Earth',n=world==='Moon'?8505:earth?8760:16488;
    for(const layout of earth?['both','original','pads','add','dense']:['fixed','track'])for(const c of earth?['base','dim','snow','lost']:['base','bad']){
       const v=solar.solve(world,cover,layout,c,0,12500,.5);
       assert.equal(v.q.length,n);assert(v.pv.every(x=>x>=0));
       assert(v.charge.every(x=>x>=0&&x<=12500));near(sum(v.q)-v.direct,v.remaining);
       near(v.charge.at(-1)-6250,(v.excess-sum(v.spill))*Math.sqrt(.9)-(v.remaining-sum(v.def))/Math.sqrt(.9));
       if(earth&&!cover)assert(v.count<=8512);
       let total=0;
       for(let period=1;period<=12;period++)total+=sum(solar.solve(world,cover,layout,c,period,0,0).pv);
       near(total,sum(v.pv));scenarios+=13;
    }
    t.set(world,cover===12?.3048:cover===36?.9144:0);
    const map=z.siteMap('H');
    assert.equal((map.match(/data-roof=/g)||[]).length,cover?108:0);
    assert.equal((map.match(/data-field=/g)||[]).length,304);
    assert(map.includes('East EVA door'));
}
assert.equal(Object.keys(rad.exits).length,14);
for(const [site,zone,eye,cap]of [[true,'all',false,.9144],[false,'N',false,0],[false,'N',false,.3048],[false,'all',true,0]]){
  const mesh=z.multi(site,zone,'',eye,false,false,cap,'Earth');
  assert(mesh.labels.includes('EVA')&&mesh.labels.includes('RAMP'));
  assert.equal(mesh.labels.filter(x=>x.startsWith('ROOF-')).length,cap?5:0);
  assert(mesh.v.every(Number.isFinite));
}
assert(z.deckSVG({zone:'N'}).includes('Three runs to grade'));
console.log('Passed',scenarios,'power windows,',files.length,'files, 9 site maps and 4 CAD scenes.');
const [walk,cad]=vm.runInNewContext(scripts.slice(0,-1).join('\n')+'\n[Walk17,HabitatCAD]');
const eye=cad.renderer();
for(const w of ['Earth','Moon','Mars'])for(const d of [.3048,.9144]){
    t.set(w,d);
    const skin=t.skin(d);near(skin.z,d+6.09,.00001);
    for(const [id,[x,y]]of Object.entries(walk.pin))assert(walk.free(x,y,skin,true,w),id);
    for(const id of ['WEST','EAST']){
       const [x,y0]=walk.pin[id];
       for(let y=y0;y<32.6;y+=.08)assert(walk.free(x,y,skin,true,w),id+' aisle at '+y);
    }
    for(let y=-64;y<37;y+=.25)assert(walk.free(0,y,skin,true,w)||w==='Earth'&&Math.abs(y+23)<.91);
    assert(!walk.free(90,3,skin,true,w));
    assert(!walk.free(0,45,skin,true,w));
    assert.equal(walk.free(8.25,29.25,skin,true,w),w!=='Earth');
    for(const [tag,x,y,b,h] of pv.racks.filter(r=>!r[0].startsWith('PV'))){
       assert(!walk.free(x+b/2,y+h/2,skin,true,w));assert(walk.free(x+b/2,y+h/2,skin,false,w));
    }
    const mesh=z.multi(true,'all','',true,false,false,d,w,true);
    for(const id of ['SURFACE','MOUND','FENCE','ROOF-W','ROOF-E','ROOF-S','PV1','PV2','RV','Y'])assert(mesh.labels.includes(id),id);
    const img=eye(mesh,{walk:true,far:600,target:[walk.pin.EAST[0],-32.75,skin.z+1.6492],yaw:0,pitch:.18,scale:154},250,149);
    assert(img.image.some(x=>x>0));assert(mesh.v.every(Number.isFinite));
}
console.log('Passed 6 walkable surface configurations, all 108 ridge table obstacles and the external boundary.');
