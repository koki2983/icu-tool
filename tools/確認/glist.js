// 月 1 回の見直しで使う「ガイドラインの一覧」を書き出す。
// 目的：アプリが根拠にしているガイドライン（名前・年・公式ページ）を、小さいテキストにして docs/見直し/ に置く。
// 理由：index.html は約 3 MB あり、月 1 回の見直しの予約（別の Claude）がそのまま読めないから。
// 使い方： node tools/確認/glist.js index.html docs/見直し/ガイドライン一覧.md
const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(process.argv[2],'utf8');const vc=new VirtualConsole();
const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,url:'https://koki2983.github.io/icu-tool/',virtualConsole:vc});
setTimeout(()=>{const w=dom.window;
const g=w.eval(`GLINK.map(x=>({n:x.n,u:x.u,k:x.k}))`);
const ref=w.eval(`(()=>{const k=KNOW.find(x=>x.t===KID['references']);return k?k.s.map(s=>({h:s.h,b:s.b})):[]})()`);
const roots=w.eval(`Object.keys(KID).map(id=>{const k=KNOW.find(x=>x.t===KID[id]);if(!k)return null;const s=k.s.find(s=>s.h==='主な根拠');return s?{id,t:k.t,b:s.b}:null}).filter(Boolean)`);
const build=w.eval('APP_BUILD');
const L=[];L.push('# ガイドラインの一覧（月 1 回の見直し用）','','アプリの版：'+build+'　／　この一覧は tools/確認/glist.js が index.html から書き出す（手で直さない）','');
L.push('## 1. 公式ページへのリンク（'+g.length+' 本。リンク切れと、新しい版が出ていないかを確かめる）','');
g.forEach((x,i)=>L.push((i+1)+'. '+x.n+'｜'+x.u));
L.push('','## 2. 「出典・参考ガイドライン」の項目に書いてあるもの','');
ref.forEach(s=>{L.push('### '+s.h);s.b.forEach(b=>L.push('- '+b));L.push('')});
L.push('## 3. 項目ごとの「主な根拠」（'+roots.length+' 項目）','');
roots.forEach(r=>{L.push('- '+r.id+'｜'+r.t+'：'+r.b.join(' ／ '))});
fs.writeFileSync(process.argv[3],L.join('\n')+'\n');console.log('glist',g.length,ref.length,roots.length);process.exit(0)},1500);
