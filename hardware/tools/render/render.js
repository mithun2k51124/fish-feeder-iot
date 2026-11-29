const { chromium } = require('playwright'); const fs=require('fs'); const path=require('path');
// Usage: copy ../../model/*.glb here, npm i three@0.160.0, mkdir out, node render.js
const S=__dirname, NM=path.join(S,'node_modules','three');
(async()=>{
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 const p=await b.newPage({viewport:{width:1600,height:1000}});
 p.on('pageerror',e=>console.log('ERR',e.message)); p.on('console',m=>{if(m.type()==='error')console.log('CONSOLE',m.text())});
 await p.route('https://r.local/**',r=>{const u=new URL(r.request().url());let f;
   if(u.pathname==='/') f=path.join(S,'index.html'); else if(u.pathname.startsWith('/three/')) f=path.join(NM,u.pathname.slice(7)); else f=path.join(S,u.pathname.slice(5));
   r.fulfill({path:f,contentType:f.endsWith('.html')?'text/html':f.endsWith('.glb')?'model/gltf-binary':'application/javascript'});});
 await p.goto('https://r.local/'); await p.waitForFunction(()=>window.ready,null,{timeout:60000});
 const jobs=JSON.parse(fs.readFileSync(path.join(S,'jobs.json')));
 for(const j of jobs){ await p.evaluate(a=>window.setup(a.variant,a.opts||{}),j);
   const d=await p.evaluate(a=>window.shot(a.pos,a.look,a.fov),j);
   fs.writeFileSync(path.join(S,'out',j.name+'.png'),Buffer.from(d.split(',')[1],'base64')); console.log('ok',j.name);}
 await b.close();})();
