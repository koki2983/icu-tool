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
tx(s,'運用前アンケートより（仮）',{x:6.5,y:1.45,w:2.9,h:0.35,fontSize:12,bold:true,color:C.accent1});
stat(s,6.5,1.9,2.9,'○ 回','1 勤務あたり調べる回数');
stat(s,6.5,3.1,2.9,'○ 分','1 回にかかる時間');
tx(s,'【仮置き：集計後に差し替え】',{x:6.5,y:4.35,w:2.9,h:0.3,fontSize:9,color:C.accent3,align:'center'});
s.addNotes('背景。右の数字は運用前アンケート（12/3〜12/11）の集計で差し替える。');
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
stat(s,6.4,1.25,1.6,'23','計算');stat(s,8.0,1.25,1.6,'8','スコア');
stat(s,6.4,2.5,1.6,'160','知識・薬剤各論');stat(s,8.0,2.5,1.6,'717','用語');
tx(s,'当院のやり方：心外帰室の流れ、配合変化表、抗菌薬 × 輸液、各科ドレーン、嚥下スクリーニング、デバイス管理台帳 など',{x:6.4,y:3.75,w:3.2,h:0.7,fontSize:9.5,color:C.text1,valign:'top'});
tx(s,'ほかに：NEWS2、冠動脈の 3D 模型、解剖の図、輸液シート、by system 申し送り、全文検索、お気に入り、電波がなくても動作',{x:6.4,y:4.45,w:3.2,h:0.7,fontSize:9.5,color:C.accent5,valign:'top'});
s.addNotes('アプリの中身。数は 2026-12-03 時点（発表前にもう一度数える）。');
// 5 method: how built
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'方法'});s.addText('方法②　作り方と、安全への配慮',{placeholder:'title'});
card(s,0.5,1.25,2.9,1.85,'仕組み','1 枚の HTML ファイル。GitHub Pages で公開（無料）。iPhone・Android のブラウザで動き、ホーム画面に追加するとアプリのように使える');
card(s,3.55,1.25,2.9,1.85,'内容の根拠','ガイドライン（JSICM・JCS・JRC ほか）と公開文献。当院の基準は薬剤部の表・院内の手順を反映。改訂は月 1 回見直す');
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
tx(s,'正式運用前の確認（11 月）',{x:0.7,y:1.37,w:3.0,h:0.35,fontSize:12.5,bold:true,color:C.accent1});
tx(s,'医師・薬剤師・臨床工学技士・看護師に、項目ごとの確認を依頼',{x:0.7,y:1.75,w:3.0,h:0.5,fontSize:10.5,color:C.text1,valign:'top'});
stat(s,0.7,2.3,1.45,'70','指摘（件）');stat(s,2.25,2.3,1.45,'14','問題なし（項目）');
tx(s,'指摘はすべて仕分けて反映。問題なしの項目には「専門家が確認（職種・日付）」の印',{x:0.7,y:3.55,w:3.0,h:0.6,fontSize:10,color:C.text1,valign:'top'});
const mk=[['原本と未照合','6B7A80'],['AI が原本と照合','E0A030'],['専門家が確認','2E7D32']];
mk.forEach((m,i)=>{const y=4.22+i*0.27;s.addShape(pres.ShapeType.ellipse,{x:0.75,y:y+0.05,w:0.15,h:0.15,fill:{color:m[1]},line:{color:m[1]}});tx(s,m[0],{x:1.0,y,w:2.5,h:0.25,fontSize:9.5,color:C.text1});});
tx(s,'運用中：気づいたら、その場で報告',{x:4.15,y:1.3,w:5.3,h:0.35,fontSize:12.5,bold:true,color:C.accent1});
const fl=[['✎','報告する','項目の「✎ 報告」で直したい行を押す。意見・要望はどのタブからでも'],['📨','すぐ届く','行の文つきで Teams と Excel に自動で届く（名前は任意）'],['🔍','確かめる','月 1 回、根拠を確かめて直すかを決める。急ぎはその日のうちに'],['🔄','直して返す','直したら「更新の履歴」に残し、本人に返す']];
fl.forEach((f,i)=>{const y=1.75+i*0.68;s.addShape(pres.ShapeType.ellipse,{x:4.15,y,w:0.5,h:0.5,fill:{color:C.accent1},line:{color:C.accent1}});tx(s,f[0],{x:4.15,y,w:0.5,h:0.5,fontSize:14,align:'center',valign:'middle',color:C.background1});
  tx(s,f[1],{x:4.8,y:y-0.02,w:1.1,h:0.5,fontSize:12,bold:true,color:C.text2,valign:'middle'});tx(s,f[2],{x:5.9,y:y-0.02,w:3.6,h:0.55,fontSize:10,color:C.text1,valign:'middle'});});
s.addShape(pres.ShapeType.roundRect,{x:4.15,y:4.5,w:5.35,h:0.55,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.06});
tx(s,'当院の手順書と食い違うときは、どちらが正しいかをその都度確かめ、アプリか手順書を直す',{x:4.3,y:4.52,w:5.1,h:0.5,fontSize:10,color:C.text2,valign:'middle'});
s.addNotes('内容の担保。確認の依頼と反映、印の 3 段階。運用中の報告の流れ。手順書は改訂が追いついていないこともあるので、是々非々で直す。役割分担（看護副部長＝承認、作成者＝修正、師長補佐＝現場の判断）は案なので、口頭で触れる程度に。');
// 7 method: evaluation
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'方法'});s.addText('方法④　評価の方法',{placeholder:'title'});
card(s,0.5,1.25,4.4,1.6,'対象と期間','当院 ICU の看護師 26 名（1 年目〜）。12 月から正式運用。運用前アンケート 12/3〜12/11、運用後アンケート ○月（運用 1〜2 か月後）');
card(s,5.1,1.25,4.4,1.6,'倫理的配慮','無記名（経験年数のみ）。回答は任意で、評価・勤務に影響しないと明記。師長・看護副部長の了承を得て実施。患者さんの情報は扱わない');
s.addShape(pres.ShapeType.roundRect,{x:0.5,y:3.05,w:9,h:2.0,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});
tx(s,'前後比較（アプリの中で回答。運用前と運用後は端末ごとの番号で結ぶ）',{x:0.7,y:3.15,w:8.6,h:0.35,fontSize:13,bold:true,color:C.accent1});
const ev=[['調べる回数','1 勤務あたり'],['調べる時間','1 回あたり'],['調べる手段','先輩に聞く／アプリ'],['自信（10 項目）','5 段階'],['あいまい・遅れ','この 1 か月'],['利用の記録','本人が選んだときだけ']];
ev.forEach((e,i)=>{const x=0.7+i*1.47;s.addShape(pres.ShapeType.roundRect,{x,y:3.6,w:1.35,h:1.25,fill:{color:C.background1},line:{color:C.background1},rectRadius:0.06});tx(s,e[0],{x:x+0.08,y:3.68,w:1.2,h:0.6,fontSize:10.5,bold:true,color:C.text2,align:'center',valign:'middle'});tx(s,e[1],{x:x+0.08,y:4.3,w:1.2,h:0.45,fontSize:9,color:C.accent5,align:'center'});});
s.addNotes('評価方法。運用後の期間は決まり次第入れる。利用の記録は端末の中だけにたまり、運用後アンケートで本人がチェックしたときだけ送られる。');
// 8 results usage
sec('結果');
const AX={catAxisLabelColor:THEME.colors.dk1,valAxisLabelColor:THEME.colors.accent5,catAxisLabelFontFace:'+mn-lt',valAxisLabelFontFace:'+mn-lt',dataLabelFontFace:'+mn-lt',valGridLine:{color:THEME.colors.lt2,size:0.5},catGridLine:{style:'none'},dataLabelFontSize:10,dataLabelColor:THEME.colors.dk1};
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果①　利用状況',{placeholder:'title'});tag(s,'【仮置き：集計後に差し替え】');
s.addChart(pres.ChartType.bar,[{name:'人数',labels:['ほぼ毎勤務','週 2〜3 回','週 1 回くらい','数回だけ','使わなかった'],values:[8,9,4,3,2]}],Object.assign({x:0.5,y:1.2,w:4.4,h:3.9,barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title:'使った頻度（n＝26・仮）',titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent1],showValue:true,dataLabelPosition:'outEnd',showLegend:false,catAxisLabelFontSize:10,valAxisLabelFontSize:9},AX));
s.addChart(pres.ChartType.bar,[{name:'人数',labels:['計算','知識の項目','スコア','薬剤・薬剤各論','検索','「当院：」の項目','輸液シート','by system','図・3D 模型','用語集'],values:[20,15,14,12,9,8,6,5,5,4]}],Object.assign({x:5.1,y:1.2,w:4.4,h:3.9,barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title:'よく使ったもの（複数回答・仮）',titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent2],showValue:true,dataLabelPosition:'outEnd',showLegend:false,catAxisLabelFontSize:9,valAxisLabelFontSize:9},AX));
s.addNotes('運用後アンケート A1（使った頻度）・A3（よく使ったもの）と、利用の記録（送った人のみ）を集計して差し替える。');
// 9 results before/after
const Q7=['γ 計算・流量','配合変化','血液ガス','酸素化の評価','スコアの判定','人工呼吸器','補助循環・血液浄化','すぐ報告の判断','病態から観察','新人への説明'];
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果②　運用の前後で変わったこと',{placeholder:'title'});tag(s,'【仮置き：集計後に差し替え】');
s.addChart(pres.ChartType.bar,[{name:'運用前',labels:Q7,values:[3.1,2.4,2.8,3.0,3.4,2.6,2.2,3.0,2.7,2.5]},{name:'運用後',labels:Q7,values:[3.8,3.3,3.1,3.5,3.9,3.0,2.6,3.4,3.1,3.0]}],Object.assign({x:0.5,y:1.2,w:6.0,h:3.95,barDir:'bar',catAxisOrientation:'maxMin',showTitle:true,title:'自信の平均（1〜5・仮）',titleFontSize:12,titleColor:THEME.colors.dk2,titleFontFace:'+mn-lt',chartColors:[THEME.colors.accent5,THEME.colors.accent1],showValue:false,showLegend:true,legendPos:'b',legendFontSize:9,legendFontFace:'+mn-lt',valAxisMaxVal:5,valAxisMinVal:0,catAxisLabelFontSize:8,valAxisLabelFontSize:9},AX));
card(s,6.7,1.2,2.8,1.2,'調べる回数','○ 回 → ○ 回／勤務');
card(s,6.7,2.55,2.8,1.2,'1 回の時間','○ 分 → ○ 分');
card(s,6.7,3.9,2.8,1.2,'先輩に聞く','○ 人 → ○ 人（手段として選択）');
s.addNotes('運用前・運用後の★設問（Q4〜Q9）を比べる。端末の番号で結べた人は一人ずつの変化、結べない人は全体の平均で。経験年数別は補足か口頭で。');
// 10 results voices
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'結果'});s.addText('結果③　役に立った場面・課題（自由記述）',{placeholder:'title'});tag(s,'【仮置き：引用可の回答から選ぶ】');
const q=[['「ノルアドの流量変更のとき、γ をその場で確認できて、桁の間違いに気づけた」','（3 年目・仮）'],['「配合変化表を見て、薬剤部に電話せずに側管の可否を判断できた」','（7 年目以上・仮）'],['「人工呼吸器の図を 1 年目に見せながら説明した。自分の説明が整理された」','（4〜6 年目・仮）'],['「夜勤で“すぐ報告”の目安を見て、早めに報告できた」','（1 年目・仮）'],['「人によって言うことが違う、が減った」','（2〜3 年目・仮）']];
q.forEach((e,i)=>{const y=1.25+i*0.76;s.addShape(pres.ShapeType.roundRect,{x:0.5,y,w:5.9,h:0.68,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.06});tx(s,e[0],{x:0.7,y:y+0.06,w:5.5,h:0.4,fontSize:11.5,color:C.text1,valign:'middle'});tx(s,e[1],{x:0.7,y:y+0.42,w:5.5,h:0.22,fontSize:9,color:C.accent5,align:'right'});});
card(s,6.6,1.25,2.9,1.75,'使いにくかった点（仮）','・開くまでの手順が分かりにくい\n・知識が多くて目当てに届きにくい',C.accent3);
card(s,6.6,3.15,2.9,1.9,'運用中に届いた報告（仮）','○ 件（間違い ○・要望 ○）\n→ ○ 件を直して「更新の履歴」に');
s.addNotes('自由記述は運用後アンケート A5〜A7。引用は A8 で「よい」と答えた人のものだけ。運用中の報告の件数は指摘の Excel（記号 S）から数える。');
// 11 discussion
sec('考察');
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'考察'});s.addText('考察',{placeholder:'title'});
const dc=[['同じものを見ることで標準化が進んだ','調べる先が 1 つになり、「人によって答えが違う」が減った（仮）。聞かれる側の負担も減る'],['経験の浅い看護師に効いた','自信の上がり幅は経験年数が浅いほど大きい（仮）。「調べ方の型」を持てることが大きい'],['当院のやり方を同じ画面で見られた','ガイドラインと当院の決まりを並べて示せた。手順書との食い違いに気づくきっかけにもなった'],['内容の責任は人が持つ','生成 AI は下書きの道具。専門家の確認、確認の印、運用中の報告で直し続けることで担保した']];
dc.forEach((d,i)=>{const x=0.5+(i%2)*4.6,y=1.25+Math.floor(i/2)*1.95;s.addShape(pres.ShapeType.roundRect,{x,y,w:4.4,h:1.8,fill:{color:C.background2},line:{color:C.background2},rectRadius:0.08});s.addShape(pres.ShapeType.ellipse,{x:x+0.2,y:y+0.2,w:0.5,h:0.5,fill:{color:C.accent1},line:{color:C.accent1}});tx(s,String(i+1),{x:x+0.2,y:y+0.2,w:0.5,h:0.5,fontSize:14,bold:true,color:C.background1,align:'center',valign:'middle'});
  tx(s,d[0],{x:x+0.85,y:y+0.2,w:3.4,h:0.5,fontSize:13.5,bold:true,color:C.text2,valign:'middle'});tx(s,d[1],{x:x+0.3,y:y+0.85,w:3.85,h:0.85,fontSize:11,color:C.text1,valign:'top'});});
s.addNotes('考察。結果が出たら「仮」を外し、数字で言い換える。');
// 12 limitations & next
s=pres.addSlide({masterName:'LIGHT',sectionTitle:'考察'});s.addText('限界と今後',{placeholder:'title'});
card(s,0.5,1.25,4.4,3.8,'限界','・1 部署・26 名の前後比較で、対照群はない\n・自己申告の変化で、インシデントや記録の質は測っていない\n・利用の記録は送った人だけで、よく使った人に偏りうる\n・内容の更新と責任が作成者に集中しやすい（役割分担を整えている）\n・患者さんの情報は扱わないので、電子カルテの代わりにはならない',C.accent3,11);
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
