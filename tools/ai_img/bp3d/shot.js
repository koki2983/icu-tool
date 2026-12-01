// node shot.js render_conf.json → name_bg.png と name_pts.json
const {chromium}=require('playwright');const fs=require('fs');(async()=>{const R=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:R.w,height:R.h}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',m=>{if(m.type()==='error')console.log('CON',m.text())});
await p.goto('http://localhost:8767/r.html');await p.evaluate(R=>go(R),R);await p.waitForFunction(()=>window.done,null,{timeout:120000});
await p.screenshot({path:R.name+'_bg.png'});fs.writeFileSync(R.name+'_pts.json',JSON.stringify(await p.evaluate(()=>window.result)));console.log('ok',R.name);await b.close();})();
