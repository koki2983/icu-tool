// 使い方：node tools/確認/band_t.js <アプリのURL>   アンケートの帯の「もう答えた（今後出さない）」の動作確認（日付を 2026-12-05 にして試す）
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('dialog',d=>d.accept());
await p.addInitScript(()=>{const D=Date;const fake=new D('2026-12-05T10:00:00+09:00').getTime();class X extends D{constructor(...a){super(...(a.length?a:[fake]));}static now(){return fake;}}window.Date=X;});
await p.goto(process.argv[2]||'http://localhost:8765/index.html');await p.waitForTimeout(1800);
console.log('band',await p.evaluate(()=>getComputedStyle(document.getElementById('svBand')).display));
await p.screenshot({path:'/home/claude/work/band1.png'});
await p.click('#svBandDone');await p.waitForTimeout(300);console.log('msg',await p.textContent('#svBand'));
await p.screenshot({path:'/home/claude/work/band2.png'});
await p.click('#svBandUndo2');await p.waitForTimeout(400);console.log('after undo',await p.evaluate(()=>getComputedStyle(document.getElementById('svBand')).display),await p.evaluate(()=>localStorage.getItem('svself')));
await p.click('#svBandDone');await p.waitForTimeout(300);
await p.reload();await p.waitForTimeout(1800);console.log('after reload',await p.evaluate(()=>getComputedStyle(document.getElementById('svBand')).display),await p.evaluate(()=>localStorage.getItem('svself')));
await p.evaluate(()=>{location.hash='#survey=pre';});await p.waitForTimeout(800);console.log('link still opens survey',await p.evaluate(()=>getComputedStyle(document.getElementById('svSheet')).display),(await p.textContent('#svIn')).slice(0,30));
console.log('errs',JSON.stringify(errs));await b.close();})();
