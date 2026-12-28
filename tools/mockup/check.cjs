'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=k=>fs.readFileSync('website/'+k+'.js','utf8');
const src=['assembly-data','zucrow-one','zucrow-site','assembly','mockup-probes','mockup-data','mockup-plan','mockup-files','mockup'].map(read).join('\n');
const [e,lab,s,files,info]=vm.runInNewContext(src+'\n[HabitatCAD,FitLab,ZUCROW_ONE.layout,MOCK_FILES,ZUCROW_ONE.info]',{Math});
const eq=(x,y)=>assert.ok(Math.abs(x-y)<.00001,x+' vs '+y);
for(const [p,n]of files)assert.equal(fs.statSync(p).size,n);
assert.equal(s.bays.length,37);assert.equal(info.farm,176);eq(info.area,322.68);
for(const b of s.bays){
    assert.equal(b.level,1);
    for(const [x,y] of b.ends){
        const p=[...b.mid,0],ang=y>p[1]?0:Math.PI;
        e.move(s,1,p,ang,6.25);eq(p[0],x);eq(p[1],y);
        e.move(s,1,p,ang,-6.25);eq(p[1],b.mid[1]);
    }
}
assert.ok(e.free(s,1,34.5,0)&&!e.free(s,1,36.39,0));
const render=e.renderer();
function verify(m){
    eq(m.idx.length,m.sh.length*3);eq(m.ids.length,m.sh.length);
    assert.ok(m.sh.length&&m.v.every(Number.isFinite)&&m.idx.every(x=>x<m.v.length&&x%3===0));
}
const bare=e.geometry('ZR1');verify(bare);
for(const depth of [.3048,.9144]){
    for(const [, [x,y]]of s.goals[0])for(let i=0;i<=15;i++)for(let j=-10;j<=10;j++)
        eq(e.relief('ZR1',x+Math.sign(x)*i/5,y+j/5,depth),0);
    for(let i=31;i<=46;i++)for(let j=-2;j<=2;j++)eq(e.relief('ZR1',i,j,depth),0);
    eq(e.relief('ZR1',0,0,depth),0);
    assert.ok(e.relief('ZR1',-31,0,depth)>4.90&&e.relief('ZR1',2,3,depth)>4.90);
    for(const b of s.bays)assert.ok(e.relief('ZR1',...b.mid,depth)>4.90+depth);
    const colors=new Set();
    for(const material of ['Earth','Moon','Mars']){
        const m=e.geometry('ZR1',{cover:depth,material});verify(m);
        assert.ok(m.idx.length>bare.idx.length);colors.add(m.sh[bare.sh.length]);
        if(material==='Earth'){
            const rim=new Map();
            for(let i=bare.v.length;i<m.v.length;i+=3){
                const x=m.v[i],y=m.v[i+1],z=m.v[i+2];
                if(!z)continue;
                const id=x+'/'+y;
                if(rim.has(id))eq(z,rim.get(id));
                rim.set(id,z);
                assert.ok(Math.abs(x)>=1||Math.abs(y)>=1);
                assert.ok(x<=30.5||Math.abs(y)>=2.5);
                assert.ok(Math.abs(x)<=30.5||Math.abs(Math.abs(y)-16.75)>=2.25);
            }
        }
        const view=render(m,{yaw:.96,pitch:.5,target:[4,0,2.8],scale:3},336,248);
        assert.ok(view.image.some(x=>x>0));
    }
    eq(colors.size,3);
}
for(const args of [{cut:true},{mode:'detail',focus:'AL'},{mode:'walk'},{mode:'split'}]){
    eq(e.geometry('ZR1',args).idx.length,e.geometry('ZR1',{...args,cover:.9144}).idx.length);
}
for(const key of ['ZC01','LR1','LR2']){
    const m=e.geometry(key,{cover:.3048,material:'Moon'});verify(m);
    assert.ok(m.sh.length>e.geometry(key).sh.length);
}
for(const k of Object.keys(lab.views))for(const opt of [{angle:0,cut:false},{angle:55,stroke:20},{explode:true},{cut:true}]){
    const m=lab.mesh(k,opt);verify(m);
    assert.ok(render(m,lab.camera(k,360,268,opt),360,268).image.some(x=>x>0));
}
const cost=lab.estimate(20,4,27.28,46.08);
eq(cost.materials,67.34);eq(cost.student,251.66);eq(cost.paid,797.26);
eq(lab.clearance(0,0).side,50);assert.ok(lab.clearance(4,0).side<0);
eq(Math.round(lab.clearance(0,10).side*100),691);assert.ok(lab.clearance(2,0).turn>2000&&lab.clearance(3,0).turn<1560);
console.log('One deck, 74 portal round trips, four landing corridors, hub, apron, three cover palettes, six fit models and cost checks passed.');
