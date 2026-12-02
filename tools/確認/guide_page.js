// ICU ツールのかんたん説明書（A4 1 枚）。運用前アンケートの掲示・周知とひとつの Word に入れる（survey_card.js が読む）
// 目的：ICU の看護師が、お気に入り・検索などの使い方を 1 枚で分かるようにする（2026-12-02 小山田の依頼）
// 読む人：ICU の看護師。ゴール：よく使う機能を自分で使えるようになり、気づいたことを気軽に送ってもらう
// 書いてあるボタンの名前は、アプリの画面と同じにする（違うと探せないため）。画面のボタンの名前を変えたら、ここも直す
const fs=require('fs'),path=require('path');
const {Paragraph,TextRun,Table,TableRow,TableCell,WidthType,AlignmentType,BorderStyle,VerticalAlign,ShadingType}=require('docx');
const {deco}=require('./report_notice.js');
const F={ascii:'Arial',eastAsia:'游ゴシック',hAnsi:'Arial'};
const TEAL='1F7A8C',INK='1F2A44',GRAY='555555',RED='B03A2E';
const T=(t,o={})=>new TextRun(Object.assign({text:t,font:F,size:21,color:INK},o));
const P=(runs,o={})=>new Paragraph(Object.assign({children:Array.isArray(runs)?runs:[runs],spacing:{before:0,after:40,line:290,lineRule:'auto'}},o));
const H=t=>P(T(t,{bold:true,size:25,color:TEAL}),{spacing:{before:160,after:60},keepNext:true});
const mm=x=>Math.round(x*56.6929);
const NB={style:BorderStyle.NONE,size:0,color:'FFFFFF'};
const LINE={style:BorderStyle.SINGLE,size:4,color:'BFD7DD'};
// 太字にしたい所は 【 】 で囲む
const R=s=>s.split(/(【[^】]*】)/).filter(Boolean).map(x=>x.startsWith('【')?T(x.slice(1,-1),{bold:true}):T(x));
const B=s=>P([T('・'),...R(s)],{indent:{left:260,hanging:260}});
const N=(n,s)=>P([T(n+'. ',{bold:true,color:TEAL}),...R(s)],{indent:{left:300,hanging:300}});
// 下のタブの表（左：タブの名前、右：中身）
const tabTable=rows=>new Table({width:{size:mm(170),type:WidthType.DXA},columnWidths:[mm(24),mm(146)],
  borders:{top:LINE,bottom:LINE,left:NB,right:NB,insideHorizontal:LINE,insideVertical:NB},
  rows:rows.map(([a,b])=>new TableRow({cantSplit:true,children:[
    new TableCell({width:{size:mm(24),type:WidthType.DXA},shading:{type:ShadingType.CLEAR,fill:'F2F8F9',color:'auto'},margins:{top:mm(1),bottom:mm(1),left:mm(2),right:mm(1)},verticalAlign:VerticalAlign.CENTER,children:[P(T(a,{bold:true,color:TEAL}),{spacing:{before:0,after:0}})]}),
    new TableCell({width:{size:mm(146),type:WidthType.DXA},margins:{top:mm(1),bottom:mm(1),left:mm(2),right:mm(1)},verticalAlign:VerticalAlign.CENTER,children:[P(R(b),{spacing:{before:0,after:0,line:280,lineRule:'auto'}})]})]}))});
function guideBody(){return [
  P([...deco(),T('ICU の看護師の皆さんへ',{bold:true,size:26,color:TEAL})],{alignment:AlignmentType.CENTER}),
  P(T('ICU ツール　かんたん説明書',{bold:true,size:34}),{alignment:AlignmentType.CENTER,spacing:{before:40,after:120}}),
  H('はじめに'),
  B('「運用前アンケートのお願い」の QR から開き、答え終わったら【ホーム画面に追加】。次からはホーム画面のアイコンで開きます'),
  B('一度開いておけば、電波がなくても使えます（「AI に聞く」と外のページへのリンクだけは電波が必要）'),
  H('下のタブ'),
  tabTable([
    ['計算','γ 計算・P/F・血液ガス・電解質など。上の丸いボタンで計算を選ぶ'],
    ['輸液','輸液シート（IN/OUT とバランス）'],
    ['薬剤','薬ごとの作用・副作用・使い方'],
    ['スコア','GCS・RASS・CPOT など。by system シートと申し送り文もここ'],
    ['知識','病態・看護・当院のやり方。右下の【目次】から選ぶ'],
    ['用語','略語や用語の意味を引く']]),
  H('右上のボタン'),
  B('【★】：お気に入りの一覧　　【🔍 検索】：全部のタブから探す（例：「脱血不良」「カフ圧」）'),
  B('【文字 Aa】：文字の大きさを変える　　【🌙】：暗い画面にする（夜勤に）'),
  H('お気に入りの使い方'),
  N(1,'よく使う項目・計算・薬・用語の名前の右（スコアは名前の下）にある【☆】を押すと【★】になる'),
  N(2,'画面のいちばん上に、お気に入りの帯が出る。押すとすぐ開ける'),
  N(3,'右上の【★】から、並べ替え・外すができる'),
  H('知識の項目の見方'),
  B('【まず押さえる】：最初に読む要点　　【確認の印】：原本と未照合／AI が原本と照合／専門家が確認'),
  B('【自分のメモ】：自分用のメモを残せる（自分の端末の中だけ。ほかの人には見えない）'),
  B('【AI に聞く】：その項目について AI に質問できる（患者さんの情報は入れない）'),
  B('【✎ 報告】：項目を開くと右上に出る。押してから直したい行を押すと、その行を指定して送れる'),
  H('こんなときは'),
  B('新しい版が出ると、上に「新しい内容があります」→【更新する】。出ないときは、知識タブのいちばん下の【最新版を確認】'),
  B('スマホを替えるとき：右上の【★】→【書き出す（ファイルに保存）】→ 新しいスマホで【読みこむ】。お気に入りと自分のメモが移る'),
  P([T('気づいたことは、どんな小さなことでも送ってください。',{bold:true,color:RED}),T('項目の「✎ 報告」と、どのタブでもいちばん下の「💬 意見・要望を送る」から')],{spacing:{before:160,after:0}}),
  P(T('ICU　小山田',{size:20,color:GRAY}),{alignment:AlignmentType.RIGHT,spacing:{before:40,after:0}})];}
module.exports={guideBody};
