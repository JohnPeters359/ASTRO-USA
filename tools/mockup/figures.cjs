'use strict';
const fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const code=['assembly-data','zucrow-one','zucrow-site','assembly','mockup-data','mockup'].map(x=>fs.readFileSync('website/'+x+'.js','utf8')).join('\n');
const [engine,lab]=vm.runInNewContext(code+'\n[HabitatCAD,FitLab]',{Math});
const dir=process.argv[2];if(!dir)throw Error('Pass an output folder');
fs.mkdirSync(dir,{recursive:true});
const render=engine.renderer(),w=+process.argv[3]||1500,h=Math.round(w*.74);
function pic(name,scene,cam){
 const v=render(scene,cam,w,h);
 execFileSync('python3',['-c','import sys\nfrom PIL import Image\nImage.frombytes("RGBA",(int(sys.argv[1]),int(sys.argv[2])),sys.stdin.buffer.read()).save(sys.argv[3])',String(w),String(h),path.join(dir,name+'.png')],{input:Buffer.from(v.image)});
 console.log(name,scene.idx.length/3);
}
for(const [key,extra,suffix]of [...Object.keys(lab.views).map(k=>[k,{cut:k!=='LINK',explode:k==='RING'},'']),['SUIT',{explode:true},'-parts'],['BAY',{cut:false},'-all'],['LINK',{explode:true,cut:false},'-open'],['RING',{cut:false},'-face']]){
 pic(key+suffix,lab.mesh(key,extra),lab.camera(key,w,h,extra));
}
for(const [name,target,span,yaw,pitch]of [['ZR1',[5,0,2.7],102,-.56,.72],['site',[83,18,0],646,-.28,.97],['terrain',[-14,119,1],195,-.31,1.08],['moon',[-14,119,1],195,-.46,.84]]){
 pic(name,engine.geometry(name==='ZR1'?'ZR1':'ZC01',{lunar:name==='moon'}),{target,scale:w/span,yaw,pitch});
}

for(const [name,depth,soil]of [['soil',.3048,'Earth'],['regolith',.9144,'Moon'],['mars',.9144,'Mars']]){
 pic(name,engine.geometry('ZR1',{cover:depth,material:soil}),{target:[4,0,2.8],scale:w/111,yaw:.96,pitch:.5});
}
