// 使い方：node tools/確認/survey_t.js <アプリのURL>
// アンケートの動作確認：受け取り口への送信は横取りして、実際には送らない
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
const got=[];await p.route('https://sv.test/hook',r=>{got.push(JSON.parse(r.request().postData()));r.fulfill({status:202,body:''});});
const base=process.argv[2]||'http://localhost:8765/index.html';
await p.goto(base+'#survey=pre');await p.waitForTimeout(1500);
console.log('open', await p.evaluate(()=>getComputedStyle(document.getElementById('svSheet')).display), await p.evaluate(()=>location.hash));
await p.screenshot({path:'/home/claude/work/sv_pre1.png'});
// 未回答で送る → 必須の警告
await p.evaluate(()=>{window.__SV_HOOK_TEST='https://sv.test/hook';});
await p.click('#svSend');await p.waitForTimeout(400);console.log('miss',await p.evaluate(()=>document.querySelectorAll('.svq.miss').length),await p.textContent('#svMsg'));
// 全部答える
await p.evaluate(()=>{document.querySelectorAll('.svq[data-q]').forEach(q=>{const o=q.querySelector('.svo button');if(o)o.click();q.querySelectorAll('.svg .row').forEach(r=>r.querySelectorAll('[data-n]')[3].click());const t=q.querySelector('textarea');if(t){t.value='テスト<b>';t.dispatchEvent(new Event('input'));}});});
await p.screenshot({path:'/home/claude/work/sv_pre2.png',fullPage:false});
await p.click('#svSend');await p.waitForTimeout(1200);
console.log('sent',got.length,JSON.stringify(got[0]).slice(0,400));
await p.screenshot({path:'/home/claude/work/sv_pre3.png'});
await p.click('#svBack');await p.waitForTimeout(300);
// もう一度開く → 回答済み
await p.evaluate(()=>{location.hash='#survey=pre';});await p.waitForTimeout(600);console.log('done-screen',(await p.textContent('#svIn')).slice(0,40));
await p.click('#svBack');
// post：利用の記録付き
await p.evaluate(()=>{location.hash='#survey=post';});await p.waitForTimeout(600);
await p.evaluate(()=>{document.querySelectorAll('.svq[data-q]').forEach(q=>{if(q.dataset.q==='A2')return;const o=q.querySelector('.svo button');if(o)o.click();q.querySelectorAll('.svg .row').forEach(r=>r.querySelectorAll('[data-n]')[4].click());});document.getElementById('svUse').checked=true;});
await p.click('#svSend');await p.waitForTimeout(1200);console.log('post sent',got.length,got[1]&&got[1].phase,got[1]&&got[1].use.slice(0,30),Object.keys(JSON.parse(got[1].ans)).join(','));
// オフライン：ためて送り直す
await p.click('#svBack');await p.context().setOffline(true);
await p.evaluate(()=>{localStorage.removeItem('svdone');});await p.evaluate(()=>{location.hash='#survey=test';});await p.waitForTimeout(600);
await p.evaluate(()=>{document.querySelectorAll('.svq[data-q]').forEach(q=>{const o=q.querySelector('.svo button');if(o)o.click();q.querySelectorAll('.svg .row').forEach(r=>r.querySelectorAll('[data-n]')[0].click());});});
await p.click('#svSend');await p.waitForTimeout(800);console.log('offline queue',await p.evaluate(()=>__survey.queue().length),(await p.textContent('#svIn')).includes('自動で送ります'));
await p.context().setOffline(false);await p.evaluate(()=>window.dispatchEvent(new Event('online')));await p.waitForTimeout(1500);
console.log('after online',got.length,got[2]&&got[2].phase,await p.evaluate(()=>__survey.queue().length));
console.log('errs',JSON.stringify(errs));await b.close();})();
