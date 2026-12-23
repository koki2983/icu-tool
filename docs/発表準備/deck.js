const pptxgen=require('pptxgenjs');
const {applyTheme}=require('/root/.claude/skills/synced/58fdf45c-bd4e-479f-b69f-e9a20c732b84_05e49e53-d50a-4bde-9e46-47256105d7bc/pptx/scripts/apply_theme.js');
const THEME={name:'ICU Tool',headFontFace:'Yu Gothic',bodyFontFace:'Yu Gothic',colors:{dk1:'1F2A30',lt1:'FFFFFF',dk2:'12414C',lt2:'EAF3F5',accent1:'1F7A8C',accent2:'E0A030',accent3:'C0392B',accent4:'2E7D32',accent5:'6B7A80',accent6:'8E44AD',hlink:'1F7A8C',folHlink:'6B7A80'}};
const pres=new pptxgen();pres.layout='LAYOUT_16x9';pres.theme={headFontFace:THEME.headFontFace,bodyFontFace:THEME.bodyFontFace};
pres.author='小山田 光希';pres.title='ICU 看護師のためのベッドサイド支援 Web アプリの開発と導入';
const C=pres.SchemeColor;
const FOOT=(dark)=>[{text:'熊本労災病院 ICU　小山田',options:{x:0.5,y:5.2,w:5,h:0.3,fontSize:9,color:dark?C.background2:C.accent5,margin:0,isTextBox:true}}];
pres.defineSlideMaster({title:'DARK',background:{color:THEME.colors.dk2},objects:[{text:FOOT(true)[0]}],slideNumber:{x:9.2,y:5.2,w:0.4,h:0.3,fontSize:9,color:THEME.colors.lt2}});
pres.defineSlideMaster({title:'LIGHT',background:{color:THEME.colors.lt1},objects:[{text:FOOT(false)[0]},{placeholder:{options:{name:'title',type:'title',x:0.5,y:0.35,w:9,h:0.7,fontSize:26,bold:true,color:THEME.colors.dk2,margin:0,valign:'middle',align:'left'},text:''}}],slideNumber:{x:9.2,y:5.2,w:0.4,h:0.3,fontSize:9,color:THEME.colors.accent5}});
const sec=(t)=>pres.addSection({title:t});
const tx=(s,t,o)=>s.addText(t,Object.assign({isTextBox:true,margin:0,fontSize:14,color:C.text1},o));
const card=(s,x,y,w,h,title,body,col,fs)=>{s.addShape(pres.ShapeType.roundRect,{x,y,w,h,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
  tx(s,title,{x:x+0.2,y:y+0.12,w:w-0.4,h:0.4,fontSize:14,bold:true,color:col||C.accent1});
  tx(s,body,{x:x+0.2,y:y+0.5,w:w-0.4,h:h-0.6,fontSize:fs||11.5,color:C.text1,valign:'top'});};
const stat=(s,x,y,w,n,l,col)=>{tx(s,n,{x,y,w,h:0.75,fontSize:40,bold:true,color:col||C.accent1,align:'center'});tx(s,l,{x,y:y+0.75,w,h:0.35,fontSize:11,color:C.accent5,align:'center'});};
const tag=(s,t)=>tx(s,t,{x:6.3,y:0.08,w:3.4,h:0.28,fontSize:9,color:C.accent3,align:'right'});
/* 2026-12-03 作り直し（小山田の依頼）：結果（7〜9 枚目の数字）以外を、今の内容に合わせた。
   変えたこと：目的を「知識の標準化」中心に／先生方の確認（確認モード）と、使いながら直す仕組みの 1 枚を追加／評価をアプリ内のアンケート（運用前 12/3〜12/11、運用後は未定）に／
   設問・選択肢を今の文に／アプリの数を今の数に／手順書との食い違いは是々非々。結果の数字は「仮」のまま（運用後の集計で差し替える）
   2026-12-23：4 枚目の数を数え直した（計算 22＝お気に入りに入れられる単位、スコア 8、知識・薬剤各論 165、用語 734）。5・6 枚目に、12 月の指摘と全項目の見直しを入れた（指摘 125 件・問題なし 33 項目）
   2026-12-23（2 回目）：12 枚目の作り物の引用を空の枠に。6 枚目に印の内訳（96・36・33）、15 枚目の限界に 1 行
   使い方：node docs/発表準備/deck.js（画面の写しと QR は docs/発表準備/kit/） */
const path=require('path');
const KIT=n=>path.join(__dirname,'kit',n);
const IMG=n=>KIT(`s_${n}.png`);
const OUT=path.join(__dirname,'ICUツール_発表スライド_叩き台.pptx');
// 1 title
sec('導入');
let s=pres.addSlide({masterName:'DARK',sectionTitle:'導入'});
tx(s,'ICU 看護師のための\nベッドサイド支援 Web アプリの開発と導入',{x:0.6,y:1.0,w:8.8,h:1.7,fontSize:30,bold:true,color:C.background1,valign:'top'});
tx(s,'同じツールを共有し、ICU の知識の標準化をめざす',{x:0.6,y:2.8,w:8.8,h:0.5,fontSize:16,color:C.background2});
tx(s,'熊本労災病院　ICU　小山田 光希',{x:0.6,y:3.9,w:6,h:0.4,fontSize:14,color:C.background1});
tx(s,'看護部 ○○発表会　2026 年 ○月 ○日',{x:0.6,y:4.3,w:6,h:0.4,fontSize:12,color:C.background2});
s.addImage({path:KIT('qr.png'),x:8.0,y:3.5,w:1.4,h:1.4});
tx(s,'koki2983.github.io/icu-tool/',{x:7.3,y:4.95,w:2.5,h:0.25,fontSize:8,color:C.background2,align:'center'});
s.addNotes('タイトル。発表会名と日付は差し替え。');
// 2 background
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'導入'});s.addText('背景：ICU の「その場で調べる」は人によって違う',{placeholder:'title'});
const rows=[['📚','根拠が散らばり、答えが人で違う','書籍・紙のマニュアル・先輩の記憶・個人のメモ。同じ質問でも、聞く人によって答えが違う'],['🧮','計算と判定はベッドサイドで','γ 計算、配合変化、P/F 比、スコアの判定。急ぐときほど電卓とメモになる'],['🌱','新卒の ICU 配属が始まった','「何を・どこで調べればよいか」で止まる。先輩に聞く回数が増え、双方の負担になる']];
rows.forEach((r,i)=>{const y=1.3+i*1.2;s.addShape(pres.ShapeType.ellipse,{x:0.6,y:y+0.1,w:0.7,h:0.7,fill:{color:C.accent1},line:{color:C.accent1}});tx(s,r[0],{x:0.6,y:y+0.1,w:0.7,h:0.7,fontSize:20,align:'center',valign:'middle'});
  tx(s,r[1],{x:1.5,y:y,w:4.5,h:0.4,fontSize:15,bold:true,color:C.text2});tx(s,r[2],{x:1.5,y:y+0.42,w:4.5,h:0.65,fontSize:11.5,color:C.text1,valign:'top'});});
s.addShape(pres.ShapeType.roundRect,{x:6.3,y:1.3,w:3.2,h:3.5,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
tx(s,'運用前アンケートより（n＝24）',{x:6.5,y:1.45,w:2.9,h:0.35,fontSize:12,bold:true,color:C.accent1});
stat(s,6.5,1.9,2.9,'12 人','調べきれず、あいまいなまま進めた');
stat(s,6.5,3.1,2.9,'12 人','1 回の調べものに 3 分以上');
tx(s,'24 人中（この 1 か月・1 回あたり）',{x:6.5,y:4.35,w:2.9,h:0.3,fontSize:9,color:C.accent5,align:'center'});
s.addNotes('背景。右の数字は運用前アンケート（24 人。2026-12-18 までの回答）。あいまいなまま進めた 12 人＝1〜2 回 11、3 回以上 1。3 分以上 12 人＝3〜5 分 10、5〜10 分 2。');
// 3 purpose
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'導入'});s.addText('目的',{placeholder:'title'});
s.addShape(pres.ShapeType.roundRect,{x:0.6,y:1.25,w:8.8,h:1.65,fill:{color:C.accent1},line:{color:C.accent1},rectRadius:0.1});
tx(s,'同じツールを ICU 全員で共有し、知識と当院のやり方の標準化をめざす',{x:0.85,y:1.38,w:8.3,h:0.5,fontSize:18,bold:true,color:C.background1});
tx(s,'あわせて、勤務中の調べものの時間と「あいまいなまま進める」ことを減らし、1 年目・異動者の学びと教える人の説明を助ける。その変化と、使いやすさ・課題を評価する',{x:0.85,y:1.92,w:8.3,h:0.9,fontSize:12.5,color:C.background1,valign:'top'});
card(s,0.6,3.1,2.8,1.75,'① 作る','計算・スコア・知識・当院のやり方を 1 つに。医師・薬剤師・看護師などの確認を経て、正式運用へ');
card(s,3.6,3.1,2.8,1.75,'② 共有して使う','12 月から ICU で正式運用。気づいたことは、その場でアプリから報告してもらい、直し続ける');
card(s,6.6,3.1,2.8,1.75,'③ 評価する','運用の前後に同じ設問でアンケート。本人が選んだときだけ、アプリの利用の記録も');
s.addNotes('目的。中心は「知識の標準化」。先々は新人・異動者の教育のしくみとつなげる構想（11 枚目の今後で触れる）。');
// 4 method: app overview
sec('方法');
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'方法'});s.addText('方法①　作ったもの：ICU ツール（Web アプリ）',{placeholder:'title'});
[['calc',0.5],['know',2.45],['score',4.4]].forEach(([n,x])=>s.addImage({path:IMG(n),x,y:1.2,w:1.8,h:3.7}));
tx(s,'計算（γ・配合変化・P/F ほか）',{x:0.5,y:4.93,w:1.8,h:0.25,fontSize:8,color:C.accent5,align:'center'});
tx(s,'知識（要点・すぐ報告・確認の印）',{x:2.45,y:4.93,w:1.8,h:0.25,fontSize:8,color:C.accent5,align:'center'});
tx(s,'スコア（基準を選ぶだけ）',{x:4.4,y:4.93,w:1.8,h:0.25,fontSize:8,color:C.accent5,align:'center'});
stat(s,6.4,1.25,1.6,'22','計算');stat(s,8.0,1.25,1.6,'8','スコア');
stat(s,6.4,2.5,1.6,'165','知識・薬剤各論');stat(s,8.0,2.5,1.6,'734','用語');
tx(s,'当院のやり方：心外帰室の流れ、配合変化表、抗菌薬 × 輸液、各科ドレーン、嚥下スクリーニング、デバイス管理台帳 など',{x:6.4,y:3.75,w:3.2,h:0.7,fontSize:9.5,color:C.text1,valign:'top'});
tx(s,'ほかに：NEWS2、冠動脈の 3D 模型、解剖の図、輸液シート、by system 申し送り、全文検索、お気に入り、電波がなくても動作',{x:6.4,y:4.45,w:3.2,h:0.7,fontSize:9.5,color:C.accent5,valign:'top'});
s.addNotes('アプリの中身。数は 2026-12-23 時点（発表前にもう一度数える）。計算は、お気に入りに入れられる単位で数えた（早見表・酸素流量の表は P/F や γ 計算の中に含む）。スコアは GCS・JCS・RASS・CPOT・Child-Pugh・NIHSS・OHAT・NEWS2。');
// 5 method: how built
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'方法'});s.addText('方法②　作り方と、安全への配慮',{placeholder:'title'});
card(s,0.5,1.25,2.9,1.85,'仕組み','1 枚の HTML ファイル。GitHub Pages で公開（無料）。iPhone・Android のブラウザで動き、ホーム画面に追加するとアプリのように使える');
card(s,3.55,1.25,2.9,1.85,'内容の根拠','ガイドライン（JSICM・JCS・JRC ほか）・添付文書・公開文献。当院の基準は薬剤部の表・院内の手順を反映。12 月に全項目を最新版と照らして見直し、以後は月 1 回');
card(s,6.6,1.25,2.9,1.85,'生成 AI の使い方','コードと文章の下書きに生成 AI（Claude）を使用。内容は作成者と専門家が確認。各項目に確認の段階を表示');
card(s,0.5,3.3,2.9,1.75,'安全への配慮','患者さんを特定できる情報は入れない。数値は目安で、当院の基準と医師の指示が優先と各項目に明記',C.accent3);
s.addShape(pres.ShapeType.roundRect,{x:3.55,y:3.3,w:5.95,h:1.75,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
tx(s,'開発の流れ',{x:3.75,y:3.42,w:3,h:0.35,fontSize:14,bold:true,color:C.accent1});
const tl=[['9 月','第 1 版（γ 計算・スコア）'],['10 月','当院のやり方・配合変化表'],['11 月','医師・薬剤師などの確認'],['12 月','正式運用・運用前アンケート'],['○ 月','運用後アンケート・集計']];
tl.forEach((t,i)=>{const x=3.75+i*1.15;s.addShape(pres.ShapeType.ellipse,{x:x+0.35,y:3.9,w:0.3,h:0.3,fill:{color:C.accent1},line:{color:C.accent1}});if(i<tl.length-1)s.addShape(pres.ShapeType.line,{x:x+0.65,y:4.05,w:0.85,h:0,line:{color:C.accent1,width:1.5}});
  tx(s,t[0],{x,y:4.25,w:1.0,h:0.25,fontSize:9,bold:true,color:C.text2,align:'center'});tx(s,t[1],{x:x-0.05,y:4.5,w:1.1,h:0.5,fontSize:8,color:C.text1,align:'center',valign:'top'});});
s.addNotes('作り方。生成 AI を使ったことは隠さず、内容の担保（次の 1 枚）とセットで説明する。');
// 6 method: review & update cycle（新）
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'方法'});s.addText('方法③　内容の確認と、使いながら直す仕組み',{placeholder:'title'});
s.addShape(pres.ShapeType.roundRect,{x:0.5,y:1.25,w:3.4,h:3.8,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
tx(s,'専門家の確認と、全項目の見直し',{x:0.7,y:1.37,w:3.0,h:0.35,fontSize:12.5,bold:true,color:C.accent1});
tx(s,'医師・薬剤師・臨床工学技士・看護師に、項目ごとの確認を依頼',{x:0.7,y:1.75,w:3.0,h:0.5,fontSize:10.5,color:C.text1,valign:'top'});
stat(s,0.7,2.3,1.45,'125','指摘（件）');stat(s,2.25,2.3,1.45,'33','問題なし（項目）');
tx(s,'指摘は仕分けて反映（1 件は資料待ち）。12 月に全 165 項目を最新のガイドライン・添付文書と照らして見直した',{x:0.7,y:3.55,w:3.0,h:0.6,fontSize:10,color:C.text1,valign:'top'});
const mk=[['原本と未照合　27 項目','6B7A80'],['AI が原本と照合　105 項目','2F6FB0'],['専門家が確認　33 項目','2E7D32']];
mk.forEach((m,i)=>{const y=4.22+i*0.27;s.addShape(pres.ShapeType.ellipse,{x:0.75,y:y+0.05,w:0.15,h:0.15,fill:{color:m[1]},line:{color:m[1]}});tx(s,m[0],{x:1.0,y,w:2.5,h:0.25,fontSize:9.5,color:C.text1});});
tx(s,'運用中：気づいたら、その場で報告',{x:4.15,y:1.3,w:5.3,h:0.35,fontSize:12.5,bold:true,color:C.accent1});
const fl=[['✎','報告する','項目の「✎ 報告」で直したい行を押す。意見・要望はどのタブからでも'],['📨','すぐ届く','行の文つきで Teams と Excel に自動で届く（名前は任意）'],['🔍','確かめる','月 1 回、根拠を確かめて直すかを決める。急ぎはその日のうちに'],['🔄','直して返す','直したら「更新の履歴」に残し、本人に返す']];
fl.forEach((f,i)=>{const y=1.75+i*0.68;s.addShape(pres.ShapeType.ellipse,{x:4.15,y,w:0.5,h:0.5,fill:{color:C.accent1},line:{color:C.accent1}});tx(s,f[0],{x:4.15,y,w:0.5,h:0.5,fontSize:14,align:'center',valign:'middle',color:C.background1});
  tx(s,f[1],{x:4.8,y:y-0.02,w:1.1,h:0.5,fontSize:12,bold:true,color:C.text2,valign:'middle'});tx(s,f[2],{x:5.9,y:y-0.02,w:3.6,h:0.55,fontSize:10,color:C.text1,valign:'middle'});});
s.addShape(pres.ShapeType.roundRect,{x:4.15,y:4.5,w:5.35,h:0.55,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.06});
tx(s,'当院の手順書と食い違うときは、どちらが正しいかをその都度確かめ、アプリか手順書を直す',{x:4.3,y:4.52,w:5.1,h:0.5,fontSize:10,color:C.text2,valign:'middle'});
s.addNotes('内容の担保。確認の依頼と反映、印の 3 段階。運用中の報告の流れ。数は 2026-12-23 時点：指摘 125 件（11 月の締めまで 70、12 月 55）、問題なし 33 項目（印は「専門家が確認（職種・日付）」）。資料待ちの 1 件は一時ペースメーカーの取扱説明書。12 月 22〜23 日に、全 165 項目を最新のガイドライン・添付文書と照らして見直した（作成者が生成 AI と実施。読んで気になった所を資料で確かめた。当院の手順の行は対象外）。確認のあとに本文を直した項目は、印の下に「この印のあとに本文が直されています」と出る（今 34 項目）。印の内訳（2026-12-23）：未照合 96、AI が照合 36（薬 7 項目を 12-23 に添付文書と照合して足した）、専門家が確認 33。印の色はアプリと同じ（灰・青・緑）。手順書は改訂が追いついていないこともあるので、是々非々で直す。役割分担（看護副部長＝承認、作成者＝修正、師長補佐＝現場の判断）は案なので、口頭で触れる程度に。');
// 7 method: evaluation
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'方法'});s.addText('方法④　評価の方法',{placeholder:'title'});
card(s,0.5,1.25,4.4,1.6,'対象と期間','当院 ICU の看護師 26 名（1 年目〜）。12 月から正式運用。運用前アンケート 12/3〜12/18（24 名が回答、92%）、運用後アンケート ○月（運用 1〜2 か月後）');
card(s,5.1,1.25,4.4,1.6,'倫理的配慮','無記名（経験年数のみ）。回答は任意で、評価・勤務に影響しないと明記。師長・看護副部長の了承を得て実施。患者さんの情報は扱わない');
s.addShape(pres.ShapeType.roundRect,{x:0.5,y:3.05,w:9,h:2.0,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
tx(s,'前後比較（アプリの中で回答。運用前と運用後は端末ごとの番号で結ぶ）',{x:0.7,y:3.15,w:8.6,h:0.35,fontSize:13,bold:true,color:C.accent1});
const ev=[['調べる回数','1 勤務あたり'],['調べる時間','1 回あたり'],['調べる手段','先輩に聞く／アプリ'],['自信（10 項目）','5 段階'],['あいまい・遅れ','この 1 か月'],['利用の記録','本人が選んだときだけ']];
ev.forEach((e,i)=>{const x=0.7+i*1.47;s.addShape(pres.ShapeType.roundRect,{x,y:3.6,w:1.35,h:1.25,fill:{color:C.background1},line:{color:C.background1},rectRadius:0.06});tx(s,e[0],{x:x+0.08,y:3.68,w:1.2,h:0.6,fontSize:10.5,bold:true,color:C.text2,align:'center',valign:'middle'});tx(s,e[1],{x:x+0.08,y:4.3,w:1.2,h:0.45,fontSize:9,color:C.accent5,align:'center'});});
s.addNotes('評価方法。運用後の期間は決まり次第入れる。利用の記録は端末の中だけにたまり、運用後アンケートで本人がチェックしたときだけ送られる。');
// 8 results usage
sec('結果');
const AX={catAxisLabelColor:THEME.colors.dk1,valAxisLabelColor:THEME.colors.accent5,catAxisLabelFontFace:'+mn-lt',valAxisLabelFontFace:'+mn-lt',dataLabelFontFace:'+mn-lt',valGridLine:{color:THEME.colors.lt2,size:0.5},catGridLine:{style:'none'},dataLabelFontSize:10,dataLabelColor:THEME.colors.dk1};
const HB=(s,title,labels,values,o)=>s.addChart(pres.ChartType.bar,[{name:'人数',labels,values}],Object.assign({barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title,titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent1],showValue:true,dataLabelPosition:'outEnd',showLegend:false,catAxisLabelFontSize:9.5,valAxisLabelFontSize:9,valAxisMinVal:0},AX,o));
// 運用前①（2026-12-18：24 人の集計。出し直しは最新の 1 件だけ）
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果①　運用前：調べものの今（n＝24）',{placeholder:'title'});
HB(s,'調べるときによく使うもの（複数回答・人）',['書籍・参考書','インターネット検索','先輩・同僚に聞く','院内のマニュアル・手順書','ナーシング・スキル','薬剤師・臨床工学技士に聞く','自分のメモ','医師に聞く','このアプリ（ICU ツール）','ほかのアプリ'],[19,18,13,10,10,9,8,4,3,2],{x:0.5,y:1.2,w:5.0,h:3.95,valAxisMaxVal:24});
HB(s,'1 回の調べものにかかる時間（人）',['1 分未満','1〜3 分','3〜5 分','5〜10 分','10 分以上'],[2,10,10,2,0],{x:5.7,y:1.2,w:3.8,h:2.15,valAxisMaxVal:24});
s.addShape(pres.ShapeType.roundRect,{x:5.7,y:3.5,w:3.8,h:1.6,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
stat(s,5.75,3.6,1.85,'12 人','あいまいなまま進めた');stat(s,7.6,3.6,1.85,'12 人','ケアや処置が遅れた');
tx(s,'この 1 か月で「あった」と答えた人（24 人中）',{x:5.8,y:4.75,w:3.6,h:0.28,fontSize:9,color:C.accent5,align:'center'});
s.addNotes('運用前アンケート（24 人、回答率 92%）。調べる回数は 1 勤務あたり 1〜2 回が 17 人、3〜5 回が 6 人、ほぼない 1 人。時間は 3 分以上が 12 人。あいまいなまま進めた：1〜2 回 11・3 回以上 1（なかった 9、覚えていない 3）。ケアが遅れた：1〜2 回 10・3 回以上 2（なかった 9、覚えていない 3）。');
// 運用前②
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果②　運用前：自信とスマホ（n＝24）',{placeholder:'title'});
HB(s,'今の自信（1〜5 の平均、低い順）',['γ 計算・流量の換算','薬剤の配合変化','補助循環・血液浄化','新人・異動者への説明','血液ガスの読み方','すぐ報告するかの判断','病態から観察の要点','人工呼吸器','スコアの判定','酸素化の評価'],[2.21,2.33,2.42,2.5,2.75,3.04,3.04,3.25,3.5,3.54],{x:0.5,y:1.2,w:5.4,h:3.95,valAxisMaxVal:5,dataLabelFormatCode:'0.0',chartColors:[THEME.colors.accent1]});
HB(s,'勤務中にスマホで調べること（人）',['抵抗なくできる','周りの目が気になる','使ってよいか分からない','持ち歩いていない'],[8,11,2,3],{x:6.1,y:1.2,w:3.4,h:2.3,valAxisMaxVal:24,chartColors:[THEME.colors.accent2],catAxisLabelFontSize:9});
card(s,6.1,3.65,3.4,1.45,'自信が低い 3 つ','γ 計算に 1〜2 を付けた人は 15 人、配合変化は 13 人、補助循環は 10 人（24 人中）',C.accent3,10.5);
s.addNotes('自信の 10 項目。低いのは γ 計算 2.2、配合変化 2.3、補助循環・血液浄化 2.4、新人への説明 2.5。高いのは酸素化 3.5、スコア 3.5。全部同じ数字で答えた 4 人を除いても順番は同じ（γ 2.25、配合変化 2.40、補助循環 2.50）。スマホ：抵抗なくできるは 8 人で、16 人は何かの理由で使いにくい。経験年数ごとの結果は、人数が少ないので出さない（アンケートの説明文での約束）。');
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果③　利用状況',{placeholder:'title'});tag(s,'【仮置き：集計後に差し替え】');
s.addChart(pres.ChartType.bar,[{name:'人数',labels:['ほぼ毎勤務','週 2〜3 回','週 1 回くらい','数回だけ','使わなかった'],values:[8,9,4,3,2]}],Object.assign({x:0.5,y:1.2,w:4.4,h:3.9,barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title:'使った頻度（n＝26・仮）',titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent1],showValue:true,dataLabelPosition:'outEnd',showLegend:false,catAxisLabelFontSize:10,valAxisLabelFontSize:9},AX));
s.addChart(pres.ChartType.bar,[{name:'人数',labels:['計算','知識の項目','スコア','薬剤・薬剤各論','検索','「当院：」の項目','輸液シート','by system','図・3D 模型','用語集'],values:[20,15,14,12,9,8,6,5,5,4]}],Object.assign({x:5.1,y:1.2,w:4.4,h:3.9,barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title:'よく使ったもの（複数回答・仮）',titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent2],showValue:true,dataLabelPosition:'outEnd',showLegend:false,catAxisLabelFontSize:9,valAxisLabelFontSize:9},AX));
s.addNotes('運用後アンケート A1（使った頻度）・A3（よく使ったもの）と、利用の記録（送った人のみ）を集計して差し替える。');
// 9 results before/after
const Q7=['γ 計算・流量','配合変化','血液ガス','酸素化の評価','スコアの判定','人工呼吸器','補助循環・血液浄化','すぐ報告の判断','病態から観察','新人への説明'];
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果④　運用の前後で変わったこと',{placeholder:'title'});tag(s,'【仮置き：集計後に差し替え】');
s.addChart(pres.ChartType.bar,[{name:'運用前（n＝24）',labels:Q7,values:[2.21,2.33,2.75,3.54,3.5,3.25,2.42,3.04,3.04,2.5]},{name:'運用後',labels:Q7,values:[3.8,3.3,3.1,3.5,3.9,3.0,2.6,3.4,3.1,3.0]}],Object.assign({x:0.5,y:1.2,w:6.0,h:3.95,barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title:'自信の平均（1〜5。運用前は実数、運用後は仮）',titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent5,THEME.colors.accent1],showValue:false,showLegend:true,legendPos:'b',legendFontSize:9,legendFontFace:'+mn-lt',valAxisMaxVal:5,valAxisMinVal:0,catAxisLabelFontSize:8,valAxisLabelFontSize:9},AX));
card(s,6.7,1.2,2.8,1.2,'調べる回数','○ 回 → ○ 回／勤務');
card(s,6.7,2.55,2.8,1.2,'1 回の時間','○ 分 → ○ 分');
card(s,6.7,3.9,2.8,1.2,'先輩に聞く','○ 人 → ○ 人（手段として選択）');
s.addNotes('運用前・運用後の★設問（Q4〜Q9）を比べる。端末の番号で結べた人は一人ずつの変化、結べない人は全体の平均で。経験年数別は補足か口頭で。');
// 10 results voices
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果⑤　役に立った場面・課題（自由記述）',{placeholder:'title'});tag(s,'【未記入：運用後アンケートの、引用してよいと答えた人の回答を入れる】');
const q=[1,2,3,4,5];
q.forEach((e,i)=>{const y=1.25+i*0.76;s.addShape(pres.ShapeType.roundRect,{x:0.5,y,w:5.9,h:0.68,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.06});tx(s,'（運用後アンケートの回答をここに入れる）',{x:0.7,y:y+0.06,w:5.5,h:0.4,fontSize:11,color:C.accent5,valign:'middle'});tx(s,'（経験年数）',{x:0.7,y:y+0.42,w:5.5,h:0.22,fontSize:9,color:C.accent5,align:'right'});});
card(s,6.6,1.25,2.9,1.75,'使いにくかった点','（運用後アンケートの回答から。まだ集めていない）',C.accent3);
card(s,6.6,3.15,2.9,1.9,'運用中に届いた報告','○ 件（間違い ○・要望 ○）\n→ ○ 件を直して「更新の履歴」に');
s.addNotes('2026-12-23：作り物の引用（仮）を消して空の枠にした。本物の声に見えてしまうため。回答が集まるまで、この 1 枚は人に見せない。自由記述は運用後アンケート A5〜A7。引用は A8 で「よい」と答えた人のものだけ。運用中の報告の件数は指摘の Excel（記号 S）から数える。');
// 11 discussion
sec('考察');
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'考察'});s.addText('考察①　運用前アンケートから見えたこと',{placeholder:'title'});
const dp=[['自信が低いのは「計算・照合」の場面','γ 計算 2.2、配合変化 2.3、補助循環 2.4。覚える知識より、その場で計算する・表と照らす作業で低い。道具で補える所で、アプリの計算と配合変化表が直接当たる'],['回数より、1 回の「速さと確かさ」','調べるのは 1 勤務 1〜2 回が 17 人と多くない。一方で半数が 1 回に 3 分以上かかり、半数があいまいなまま進めた・ケアが遅れたと答えた'],['調べる先が人によって違う','書籍 19、ネット 18、先輩 13、院内マニュアル 10。同じ疑問でも行き着く答えが変わりうる。調べる先を 1 つにそろえることが標準化の入口になる'],['道具より先に「使ってよい空気」','スマホを抵抗なく使えるのは 8 人。16 人は周りの目・使ってよいか分からない・持ち歩かない。内容の出来とは別に、職場としての周知が要る']];
dp.forEach((d,i)=>{const x=0.5+(i%2)*4.6,y=1.25+Math.floor(i/2)*1.95;s.addShape(pres.ShapeType.roundRect,{x,y,w:4.4,h:1.8,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});s.addShape(pres.ShapeType.ellipse,{x:x+0.2,y:y+0.2,w:0.5,h:0.5,fill:{color:C.accent1},line:{color:C.accent1}});tx(s,String(i+1),{x:x+0.2,y:y+0.2,w:0.5,h:0.5,fontSize:14,bold:true,color:C.background1,align:'center',valign:'middle'});
  tx(s,d[0],{x:x+0.85,y:y+0.2,w:3.4,h:0.5,fontSize:13,bold:true,color:C.text2,valign:'middle'});tx(s,d[1],{x:x+0.3,y:y+0.8,w:3.85,h:0.95,fontSize:10.5,color:C.text1,valign:'top'});});
s.addNotes('運用前アンケート（24 人）の考察。読むときの注意：①自己申告で、実際の間違いや遅れを測ったものではない。②24 人中 17 人はすでにアプリを開いた・使ったことがあり、まっさらな「使う前」ではない。③3 人は正式運用が始まったあと（12/17・12/18）の回答。④全部同じ数字で答えた人が 4 人いる（除いても順番は同じ）。⑤「調べる回数が少ない」は、調べる必要が少ないのか、調べずに済ませているのかは、この設問からは分からない。');
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'考察'});s.addText('考察②　運用後に確かめること（仮）',{placeholder:'title'});
const dc=[['同じものを見ることで標準化が進んだ','調べる先が 1 つになり、「人によって答えが違う」が減った（仮）。聞かれる側の負担も減る'],['経験の浅い看護師に効いた','自信の上がり幅は経験年数が浅いほど大きい（仮）。「調べ方の型」を持てることが大きい'],['当院のやり方を同じ画面で見られた','ガイドラインと当院の決まりを並べて示せた。手順書との食い違いに気づくきっかけにもなった'],['内容の責任は人が持つ','生成 AI は下書きの道具。専門家の確認、確認の印、運用中の報告で直し続けることで担保した']];
dc.forEach((d,i)=>{const x=0.5+(i%2)*4.6,y=1.25+Math.floor(i/2)*1.95;s.addShape(pres.ShapeType.roundRect,{x,y,w:4.4,h:1.8,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});s.addShape(pres.ShapeType.ellipse,{x:x+0.2,y:y+0.2,w:0.5,h:0.5,fill:{color:C.accent1},line:{color:C.accent1}});tx(s,String(i+1),{x:x+0.2,y:y+0.2,w:0.5,h:0.5,fontSize:14,bold:true,color:C.background1,align:'center',valign:'middle'});
  tx(s,d[0],{x:x+0.85,y:y+0.2,w:3.4,h:0.5,fontSize:13.5,bold:true,color:C.text2,valign:'middle'});tx(s,d[1],{x:x+0.3,y:y+0.85,w:3.85,h:0.85,fontSize:11,color:C.text1,valign:'top'});});
s.addNotes('考察。結果が出たら「仮」を外し、数字で言い換える。');
// 12 limitations & next
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'考察'});s.addText('限界と今後',{placeholder:'title'});
card(s,0.5,1.25,4.4,3.8,'限界','・1 部署・26 名の前後比較で、対照群はない\n・自己申告の変化で、インシデントや記録の質は測っていない\n・利用の記録は送った人だけで、よく使った人に偏りうる\n・165 項目のうち、専門家が確認したのは 33、AI が添付文書・ガイドラインと照合したのは 105。残りの 27 は未照合（印で区別して表示している）\n・内容の更新と責任が作成者に集中しやすい（役割分担を整えている）\n・患者さんの情報は扱わないので、電子カルテの代わりにはならない',C.accent3,11);
card(s,5.1,1.25,4.4,3.8,'今後','・新人・異動者の教育のしくみ（チェックリストなど）とつなげる\n・効果の測定：インシデント件数、スコアの記録率、新人の到達度\n・院内の公式ツールとしての承認（確認の体制、更新の手順、役割分担）\n・使いながら届く報告で、内容を直し続ける\n・看護部全体への展開',C.accent1,11);
s.addNotes('限界と今後。質疑で聞かれそうな点を先に言う。');
// 13 conclusion
sec('結論');
s=pres.addSlide({masterName:'DARK',sectionTitle:'結論'});
tx(s,'結論',{x:0.6,y:0.5,w:3,h:0.5,fontSize:18,bold:true,color:C.background2});
tx(s,'ICU で必要な計算・スコア・知識・当院のやり方を 1 つにまとめ、専門家の確認を経て、ICU 全員で共有して使い始めた。',{x:0.6,y:1.15,w:8.8,h:1.0,fontSize:18,bold:true,color:C.background1});
tx(s,'調べる時間と「先輩に聞く」回数が減り、自信は特に経験の浅い看護師で上がった（仮）。',{x:0.6,y:2.25,w:8.8,h:0.8,fontSize:16,color:C.background1});
tx(s,'使いながら届く報告で直し続け、\n新人・異動者の教育のしくみとの連動と、看護部全体への展開を進める。',{x:0.6,y:3.05,w:7.3,h:0.9,fontSize:15,color:C.background1});
s.addImage({path:KIT('qr.png'),x:8.0,y:3.6,w:1.4,h:1.4});
tx(s,'今日から使えます →',{x:5.8,y:4.3,w:2.1,h:0.4,fontSize:12,color:C.background2,align:'right'});
s.addNotes('結論。QR を出して終わる。');
(async()=>{await pres.writeFile({fileName:OUT});await applyTheme(OUT,THEME);console.log('done',OUT);})();
