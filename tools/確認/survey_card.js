// 運用前アンケートの掲示（A4 1 枚）、意見・要望の送り方の周知（A4 1 枚）、かんたん説明書（A4 1 枚）、配布カード（名刺サイズ 10 枚）をひとつの Word で作る
// 目的：QR を読むと「アンケート（3 分）→ ホーム画面に追加 → アプリ」と進む紙を配る・貼る
// 使い方：node tools/確認/survey_card.js 出力先フォルダ   （npm の docx と qrcode が要る）
// 期間を変えたら PERIOD を直す。QR の行き先は #survey=pre（アプリの「アンケート（運用前・運用後）」）
const fs=require('fs'),path=require('path'),QR=require('qrcode');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,AlignmentType,BorderStyle,ImageRun,VerticalAlign,PageBreak,HeightRule}=require('docx');
const URL='https://koki2983.github.io/icu-tool/#survey=pre';
const PERIOD='12 月 3 日（木）〜 12 月 11 日（金）';
const PERIOD_S='12/3（木）〜12/11（金）'; // カード用の短い書き方
const OUT=process.argv[2]||'.';
const {deco,noticeBody,NOTICE_PAGE}=require('./report_notice.js');
const {guideBody}=require('./guide_page.js');
const F={ascii:'Arial',eastAsia:'游ゴシック',hAnsi:'Arial'};
const TEAL='1F7A8C',INK='1F2A44',GRAY='555555',RED='B03A2E';
const T=(t,o={})=>new TextRun(Object.assign({text:t,font:F,size:22,color:INK},o));
const P=(runs,o={})=>new Paragraph(Object.assign({children:Array.isArray(runs)?runs:[runs],spacing:{before:0,after:60,line:300,lineRule:'auto'}},o));
const mm=x=>Math.round(x*56.6929); // DXA
const NB={style:BorderStyle.NONE,size:0,color:'FFFFFF'};
(async()=>{
  const png=await QR.toBuffer(URL,{errorCorrectionLevel:'M',margin:1,width:900});
  // ---- 1 枚目：掲示（A4）
  const step=(n,t,sub)=>new TableRow({children:[
    new TableCell({width:{size:mm(14),type:WidthType.DXA},borders:{top:NB,bottom:NB,left:NB,right:NB},verticalAlign:VerticalAlign.TOP,
      children:[P(T(String(n),{bold:true,size:40,color:TEAL}),{alignment:AlignmentType.CENTER})]}),
    new TableCell({width:{size:mm(156),type:WidthType.DXA},borders:{top:NB,bottom:NB,left:NB,right:NB},
      children:[P(T(t,{bold:true,size:28})),...[].concat(sub||[]).map((x,i,a)=>P(T(x,{size:21,color:GRAY}),{spacing:{before:0,after:i===a.length-1?120:0,line:280,lineRule:'auto'}}))]})]});
  const page1=[
    // 上の左右の角に飾りの絵（文字なし。report_notice.js の deco）。見出しは絵の間に収まるよう中央にして 2 行に分ける
    P([...deco(),T('ICU の看護師の皆さんへ',{bold:true,size:26,color:TEAL})],{alignment:AlignmentType.CENTER}),
    P(T('ICU ツール',{bold:true,size:40}),{alignment:AlignmentType.CENTER,spacing:{before:40,after:0,line:340,lineRule:'auto'}}),
    P(T('正式運用前アンケートのお願い',{bold:true,size:40}),{alignment:AlignmentType.CENTER,spacing:{before:0,after:120,line:340,lineRule:'auto'}}),
    P([T('回答期間　',{bold:true,size:26}),T(PERIOD,{bold:true,size:30,color:RED})],{alignment:AlignmentType.CENTER,spacing:{before:0,after:120}}),
    P(new ImageRun({type:'png',data:png,transformation:{width:250,height:250}}),{alignment:AlignmentType.CENTER,spacing:{before:0,after:40}}),
    P(T('スマホのカメラで読み取ってください（約 3 分）',{size:22,color:GRAY}),{alignment:AlignmentType.CENTER,spacing:{before:0,after:120}}),
    new Table({width:{size:mm(170),type:WidthType.DXA},columnWidths:[mm(14),mm(156)],borders:{top:NB,bottom:NB,left:NB,right:NB,insideHorizontal:NB,insideVertical:NB},rows:[
      step(1,'QR を読み取ると、アンケートが開きます','無記名です。答えた内容は、評価や勤務に一切関係しません'),
      step(2,'答え終わったら、そのまま「ホーム画面に追加」',['iPhone：下の共有ボタン（□に↑）→「ホーム画面に追加」','Android：右上の︙ →「ホーム画面に追加」']),
      step(3,'ホーム画面のアイコンから、ICU ツールを使い始めてください','計算・スコア・知識・当院のやり方をスマホで。ログイン不要・無料・電波がなくても使えます')]}),
    P(T('使うときのお願い',{bold:true,size:24,color:RED}),{spacing:{before:240,after:60}}),
    P(T('・患者さんの氏名・ID・生年月日は入力しないでください',{size:22})),
    P(T('・中身は一般的な目安です。当院の基準と医師の指示が優先です。迷ったら、これまでどおり先輩・医師・薬剤師に確認してください',{size:22})),
    P(T('・間違いや要望は、項目の右上の「✎ 報告」か、どのタブでもいちばん下の「💬 意見・要望を送る」から。押すだけで小山田に届きます',{size:22})),
    P(T('・帯を消してしまった人や、もう一度開きたい人は、Teams の ICU のチームに貼ったリンクから開いてください',{size:22})),
    P([T('ICU　小山田',{size:20,color:GRAY})],{alignment:AlignmentType.RIGHT,spacing:{before:80,after:0}})]; // 改ページは署名の段落の中に入れる（別の段落にすると、1 枚目がちょうど埋まったときに白紙が 1 枚できる）
  // ---- 2 枚目：配布カード（91×55 mm を 2 列 × 5 段。点線で切る）
  const DS={style:BorderStyle.DASHED,size:4,color:'AAAAAA'};
  const qrCell=()=>new TableCell({width:{size:mm(40),type:WidthType.DXA},borders:{top:DS,bottom:DS,left:DS,right:NB},verticalAlign:VerticalAlign.CENTER,margins:{left:mm(3),right:0,top:0,bottom:0},
    children:[P(new ImageRun({type:'png',data:png,transformation:{width:132,height:132}}),{alignment:AlignmentType.CENTER,spacing:{before:0,after:0}})]});
  const L=(t,o={},sp=20)=>P(T(t,Object.assign({size:15},o)),{spacing:{before:0,after:sp,line:240,lineRule:'auto'}});
  const txCell=()=>new TableCell({width:{size:mm(51),type:WidthType.DXA},borders:{top:DS,bottom:DS,left:NB,right:DS},verticalAlign:VerticalAlign.CENTER,margins:{left:mm(1.5),right:mm(2),top:0,bottom:0},
    children:[L('ICU ツール',{bold:true,size:24,color:TEAL},40),L('① 読み取るとアンケート（約 3 分）',{bold:true},10),L('　'+PERIOD_S+' に回答',{size:13,color:RED,bold:true},40),
      L('② そのまま「ホーム画面に追加」',{bold:true},60),L('計算・スコア・知識・当院のやり方',{size:13}),L('ログイン不要・無料・電波がなくても使える',{size:13},50),
      L('患者の氏名・ID は入力しない',{size:12,color:GRAY},0),L('当院の基準・医師の指示が優先',{size:12,color:GRAY},0)]});
  const rows=[];for(let r=0;r<5;r++)rows.push(new TableRow({height:{value:mm(55),rule:HeightRule.EXACT},cantSplit:true,children:[qrCell(),txCell(),qrCell(),txCell()]}));
  const cards=new Table({width:{size:mm(182),type:WidthType.DXA},columnWidths:[mm(40),mm(51),mm(40),mm(51)],rows});
  const doc=new Document({styles:{default:{document:{run:{font:F,size:22}}}},sections:[
    {properties:{page:{size:{width:11906,height:16838},margin:{top:mm(18),bottom:mm(14),left:mm(20),right:mm(20)}}},children:page1},
    {properties:{page:NOTICE_PAGE},children:noticeBody()}, // 2 枚目：意見・要望の送り方（アンケートの掲示とセットで貼る。2026-12-02）
    {properties:{page:NOTICE_PAGE},children:guideBody()}, // 3 枚目：かんたん説明書（お気に入りなどの使い方。2026-12-02）
    {properties:{page:{size:{width:11906,height:16838},margin:{top:mm(10),bottom:mm(8),left:mm(14),right:mm(14)}}},children:[cards,P(T(''),{spacing:{before:0,after:0,line:20,lineRule:'exact'}})]}]});
  const f=path.join(OUT,'ICUツール_運用前アンケート_掲示・周知・配布カード.docx');
  fs.writeFileSync(f,await Packer.toBuffer(doc));console.log(f);
})();
