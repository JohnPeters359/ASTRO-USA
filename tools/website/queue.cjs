const fs=require('node:fs'),vm=require('node:vm');
const src=fs.readFileSync('website/main.js','utf8');
const {queue,reviewed}=vm.runInNewContext(src.slice(src.indexOf('const queue='),src.indexOf('const tid='))+'({queue,reviewed})');
fs.writeFileSync('REVIEW_QUEUE.md','# ASTRO-USA review sequence\n\n'+reviewed+' of '+queue.length+' stages released. Each “next” requests one reviewable package and one GitHub commit. The original 35 team actions still require named owners and physical evidence.\n\n| Next | Stage | Deliverable | Work covered |\n| --- | --- | --- | --- |\n'+queue.slice(reviewed).map(([n,d],i)=>'| '+(i+1)+' | '+(reviewed+i+1)+' | '+n+' | '+d+' |').join('\n')+'\n');
