'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const code=['assembly-data','assembly-site','assembly'].map(x=>fs.readFileSync('website/'+x+'.js','utf8')).join('\n');
const engine=vm.runInNewContext(code+'\nHabitatCAD',{Math});
const dir=process.argv[2];if(!dir)throw Error('Pass an output folder');
fs.mkdirSync(dir,{recursive:true});
const render=engine.renderer(),size=Number(process.argv[3]||1800);
for(const [k,name,mode,target,span,yaw,pitch,focus,cut,stroke=1]of [
 ['LR2','complete','orbit',[4,0,4],94,-.59,.68,'',false],
 ['LR1','split','split',[4,4.5,6],92,-.59,.68,'',false],
 ['LR2','farm','detail',[-19.25,23,2.75],11.6,-.99,.50,'F-C1',true],
 ['LR2','inside','walk',[-19.25,20.3,3.11],1.37,0,.09,'F-C1',false],
 ['LR2','passage','detail',[-23.4,-23,2.70],11,-.88,.48,'T1-1-02',true],
 ['LR2','length','detail',[-23.4,-23,2.70],11,-.88,.48,'T1-1-02',false],
 ['LR2','nested','detail',[-23.4,-21.3,2.70],11,-.88,.48,'T1-1-02',false,0],
 ['LR2','floor','walk',[-23.4,-26,3.11],1.37,0,.09,'T1-1-02',false],
 ['ZC01','zucrow','orbit',[83,18,0],646,-.28,.97,'',false],
 ['PACK','kit','orbit',[0,0,4.7],21,-.40,.5,'',false],
 ['DEPLOY','set','orbit',[0,0,3.1],23,-.52,.62,'',false]]){
    const scene=engine.geometry(k,{mode,lv:1,focus,cut,stroke}),height=Math.round(size*.74);
    const v=render(scene,{target,scale:size/span,yaw,pitch,walk:mode==='walk'},size,height);
    console.log(name,scene.idx.length/3);
    execFileSync('python3',['-c','import sys\nfrom PIL import Image\nImage.frombytes("RGBA",(int(sys.argv[1]),int(sys.argv[2])),sys.stdin.buffer.read()).save(sys.argv[3])',String(size),String(height),path.join(dir,name+'.png')],{input:Buffer.from(v.image)});
}
