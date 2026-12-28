'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const code=['assembly-data','zucrow-flex','zucrow-site','assembly','mockup-data','mockup'].map(x=>fs.readFileSync('website/'+x+'.js','utf8')).join('\n');
const [engine,lab]=vm.runInNewContext(code+'\n[HabitatCAD,FitLab]',{Math});
const dir=process.argv[2];if(!dir)throw Error('Pass an output folder');
fs.mkdirSync(dir,{recursive:true});
const render=engine.renderer(),w=+process.argv[3]||1500,h=Math.round(w*.74);
function pic(name,scene,cam){
 const v=render(scene,cam,w,h);
 execFileSync('python3',['-c','import sys\nfrom PIL import Image\nImage.frombytes("RGBA",(int(sys.argv[1]),int(sys.argv[2])),sys.stdin.buffer.read()).save(sys.argv[3])',String(w),String(h),path.join(dir,name+'.png')],{input:Buffer.from(v.image)});
 console.log(name,scene.idx.length/3);
}
pic('P02',engine.geometry('ZR1'),{target:[3,0,2.7],scale:w/108,yaw:.76,pitch:.78});
pic('flex',engine.geometry('ZR1',{mode:'detail',focus:'FX-01',cut:true}),{target:[-24.75,23,2.8],scale:w/12,yaw:-.93,pitch:.58});
