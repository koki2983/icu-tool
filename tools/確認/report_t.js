// 使い方：node tools/確認/report_t.js <アプリのURL>
// 「間違い・要望を報告」「意見・要望を送る」の動作確認。受け取り口（RV_HOOK の powerplatform.com）への送信は横取りして、実際には送らない
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
const got=[];await p.route(/powerplatform\.com.*1e1ac60f/,r=>{got.push(JSON.parse(r.request().postData()));r.fulfill({status:202,body:''});});
const base=process.argv[2]||'http://localhost:8765/index.html';
await p.goto(base);await p.waitForTimeout(1500);
const t=await p.evaluate(()=>KNOW[3].t);
await p.evaluate(t=>__reportOpen(t),t);await p.waitForTimeout(300);
await p.click('#repSend');await p.waitForTimeout(300);console.log('empty msg',await p.textContent('#repMsg'),got.length);
await p.click('#repKind button[data-k="当院と違う"]');
await p.fill('#repTxt','テスト：副作用の 3 行目');await p.fill('#repWho','テスト');
await p.screenshot({path:'/home/claude/work/rep1.png'});
await p.click('#repSend');await p.waitForTimeout(1200);
const r0=got[0]&&got[0].rv;console.log('sent',got.length,JSON.stringify(r0));
console.log('sheet closed',await p.evaluate(()=>getComputedStyle(document.getElementById('repSheet')).display));
console.log('review sent not counted',await p.evaluate(()=>JSON.parse(localStorage.getItem('review')||'{}').sent||0),'who kept',await p.evaluate(()=>localStorage.getItem('repwho')));
// 全体への意見（どのタブでもいちばん下の大きなボタン）
await p.evaluate(()=>document.querySelector('[data-rep=""]').click());await p.waitForTimeout(300);
console.log('general head',await p.textContent('#repHd'),'who prefilled',await p.inputValue('#repWho'),'kinds',await p.evaluate(()=>[...document.querySelectorAll('#repKind button')].map(x=>x.textContent).join('/')));
await p.screenshot({path:'/home/claude/work/rep2.png'});
await p.fill('#repTxt','こんな計算がほしい');await p.click('#repSend');await p.waitForTimeout(1200);
console.log('general',JSON.stringify(got[1]&&got[1].rv));
// オフライン → ためて送り直す
await p.context().setOffline(true);await p.evaluate(t=>__reportOpen(t),t);await p.waitForTimeout(200);
await p.fill('#repTxt','オフライン');await p.click('#repSend');await p.waitForTimeout(1000);
console.log('offline queue',await p.evaluate(()=>__reviewQueue().length),got.length);
await p.context().setOffline(false);await p.evaluate(()=>window.dispatchEvent(new Event('online')));await p.waitForTimeout(1500);
console.log('after online',got.length,await p.evaluate(()=>__reviewQueue().length));
// アンケートの帯の判定に影響しないこと
console.log('notStaff after reports',await p.evaluate(()=>typeof __survey!=='undefined'&&__survey.notStaff?__survey.notStaff():'n/a'));
console.log('errs',JSON.stringify(errs));await b.close();})();
