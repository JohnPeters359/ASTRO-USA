'use strict';
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const files=['assembly-data','zucrow-flex','zucrow-site','assembly','instrument-data','instruments','instrument-files'];
const src=files.map(k=>fs.readFileSync('website/'+k+'.js','utf8')).join('\n');
const [e,z,v,d,c,downloads]=vm.runInNewContext(src+'\n[HabitatCAD,ZUCROW_ONE,InstStudy,INSTRUMENTS,ZC_CURRENT,INSTRUMENT_FILES]',{Math});
for(const [f,n] of downloads)assert.equal(fs.statSync(f).size,n);
const near=(n,y)=>assert.ok(Math.abs(n-y)<.000001,n+' vs '+y);
const s=z.layout,render=e.renderer();
const expected={'FX-01':[-24.75,23],'FX-02':[24.75,23],'FX-03':[-24.75,-23]};
assert.equal(s.bays.length,40);
assert.equal(s.bays.filter(b=>b.tag.startsWith('F-')).length,26);
assert.equal(z.info.farm,170);near(z.info.area,300.36);
for(const k of ['H','Y','MC','RV','PV1','PV2'])assert.ok(c.zones[k]&&d.units[k==='H'?'HUB':k]);
for(const b of s.bays){
    assert.equal(b.level,1);
    assert.equal(b.ends.length,2);
    const zone=d.units[b.tag];
    near(zone[0],b.mid[0]);near(zone[1],b.mid[1]);
    for(const [x,y]of b.ends){
        const p=[...b.mid,0],ang=y>p[1]?0:Math.PI;
        e.move(s,1,p,ang,6.25);near(p[0],x);near(p[1],y);
        e.move(s,1,p,ang,-6.25);near(p[1],b.mid[1]);
    }
    for(const dep of [.3048,.9144])assert.ok(e.relief('ZR1',...b.mid,dep)>4.9+dep);
}
for(const [id,mid] of Object.entries(expected)){
    const b=s.bays.find(b=>b.tag===id);
    assert.equal(b.mid.join(),mid.join());
    assert.equal(b.use,'Mission flex');
    const services=d.tags.filter(r=>r[2]===id);
    assert.equal(services.length,13);
    for(const code of ['POS','REL'])for(const side of ['A','B'])
        assert.ok(services.some(r=>r[0]===code+'-'+id+'-'+side));
    for(const cut of [false,true]){
        const m=e.geometry('ZR1',{mode:'detail',focus:id,cut});
        assert.ok(m.idx.length&&m.v.every(Number.isFinite)&&m.idx.every(x=>x<m.v.length&&x%3===0));
        const view=render(m,{target:[...mid,2.8],scale:26,yaw:-.93,pitch:.58},336,248);
        assert.ok(view.image.some(x=>x>0));
    }
}
for(const dep of [.3048,.9144]){
    for(const [, [x,y]] of s.goals[0])for(let i=0;i<=15;i++)for(let j=-10;j<=10;j++)
        near(e.relief('ZR1',x+Math.sign(x)*i/5,y+j/5,dep),0);
    for(let x=31;x<=46;x++)for(let y=-2;y<=2;y++)near(e.relief('ZR1',x,y,dep),0);
    near(e.relief('ZR1',0,0,dep),0);
}
assert.ok(d.tags.every(([tag,id,zone])=>d.parts[id]&&d.units[zone]));
assert.equal(d.tags.length,1287);
assert.equal(new Set(d.tags.map(r=>r[0])).size,d.tags.length);
assert.ok(d.summary.every(r=>d.links.find(a=>a[0]===r[0])));
const b=v.price('Build'),a=v.price('Annual');
near(b.sum,81743.76);near(b.student,84577.68);near(b.paid,87899.44);
near(a.sum,1147.17);assert.equal(b.open,37);assert.equal(b.all,72);assert.equal(a.open,4);
assert.equal(v.csv().split('\r\n').length,81);
assert.ok(v.change('AIR','100'));
near(v.price('Build').sum,b.sum+(100-49.95)*54);
for(const test of ['1e4','-12','<tag>','1.001'])assert.ok(!v.change('AIR',test));
assert.ok(!v.change('constructor','5'));
assert.ok(v.change('AIR',''));
near(v.price('Build').sum,b.sum);
const missing=v.list.find(p=>p.period==='Build'&&p.rate===null);
assert.ok(v.change(missing.id,'123.45'));
near(v.price('Build').sum,b.sum+123.45*missing.buy);
assert.equal(v.price('Build').open,36);
assert.ok(v.csv().includes('"Session"'));
assert.ok(v.change(missing.id,''));
assert.equal(v.price('Build').open,37);
console.log('Stage 08 checks passed. 80 portal round trips, three flex bays, two covers, open approaches, tag map, pricing and '+downloads.length+' downloads.');
