// 使い方：node tools/確認/pick_t.js <アプリのURL>
// 「行を選んで報告」の動作確認（2026-12-02）。受け取り口への送信は横取りして、実際には送らない
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
const got=[];await p.route(/powerplatform\.com.*1e1ac60f/,r=>{got.push(JSON.parse(r.request().postData()));r.fulfill({status:202,body:''});});
await p.goto(process.argv[2]||'http://localhost:8765/index.html');await p.waitForTimeout(1500);
await p.evaluate(()=>{location.hash='#k='+KID_R['体液量の評価'];});await p.waitForTimeout(1200);
console.log('bar',await p.evaluate(()=>!!document.querySelector('details[open]>.body>.repbar')));
await p.evaluate(()=>window.scrollBy(0,500));await p.waitForTimeout(300);
await p.screenshot({path:'/home/claude/work/pick1.png'});
await p.click('details[open]>.body>.repbar .rb');await p.waitForTimeout(300);
await p.screenshot({path:'/home/claude/work/pick2.png'});
const lt=await p.evaluate(()=>{const li=[...document.querySelectorAll('details[open]>.body ul li')][3];li.scrollIntoView({block:'center'});return li.textContent.slice(0,40);});
await p.evaluate(()=>{const li=[...document.querySelectorAll('details[open]>.body ul li')][3];li.click();});await p.waitForTimeout(400);
console.log('sheet',await p.evaluate(()=>getComputedStyle(document.getElementById('repSheet')).display),'quote',(await p.textContent('.repq')).slice(0,60),'| li',lt);
await p.fill('#repTxt','テスト：行を選んで報告');await p.screenshot({path:'/home/claude/work/pick3.png'});
await p.click('#repSend');await p.waitForTimeout(1200);console.log('sent',JSON.stringify(got[0]&&got[0].rv));
console.log('card facts',JSON.stringify(got[0]&&got[0].attachments[0].content.body.find(x=>x.type==='FactSet').facts.map(f=>f.title)));
// 下の「間違いを報告」→ 行を選ぶ → 「行を選ばずに書く」
await p.evaluate(()=>document.querySelector('details[open] [data-rep]').click());await p.waitForTimeout(300);
console.log('pick by bottom',await p.evaluate(()=>!!document.querySelector('.body.reppick')));
await p.evaluate(()=>document.querySelector('.body.reppick [data-pk="all"]').click());await p.waitForTimeout(300);
console.log('no-line sheet quote',await p.evaluate(()=>!!document.querySelector('.repq')),await p.textContent('#repBody label'));
await p.click('#repClose');
// 薬剤各論
await p.evaluate(()=>{const d=Object.keys(KID).find(id=>document.querySelector(`#drugList [data-dk="${id}"]`));window.__drugDetail(d,null,true);});await p.waitForTimeout(800);
console.log('drug bar',await p.evaluate(()=>!!document.querySelector('.dkpanel>.body>.repbar')));
// 確認モードでは出さない
await p.evaluate(()=>document.documentElement.classList.add('rev'));console.log('rev hidden',await p.evaluate(()=>getComputedStyle(document.querySelector('.repbar')).display));
console.log('errs',JSON.stringify(errs));await b.close();})();
