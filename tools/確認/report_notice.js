// 「間違いを報告」「意見・要望を送る」の周知の紙（A4 1 枚）を Word で作る
// 目的：ICU の看護師に、使いながら気づいたことをアプリから送れると知らせる（2026-12-02 版 10:17 で入れたしくみ）
// 読む人：ICU の看護師。ゴール：気づいたときに、その場でボタンから送ってもらう
// 使い方：node tools/確認/report_notice.js 出力先フォルダ   （npm の docx と qrcode が要る）
// アンケートの期間を変えたら PERIOD を直す。期間が終わったら URL を #survey=pre のない形にし、「アプリをまだ入れていない人」の文も直す
const fs=require('fs'),path=require('path'),QR=require('qrcode');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,AlignmentType,BorderStyle,ImageRun,VerticalAlign,ShadingType}=require('docx');
const URL='https://koki2983.github.io/icu-tool/#survey=pre';
const PERIOD='12/3（木）〜12/11（金）';
const OUT=process.argv[2]||'.';
const F={ascii:'Arial',eastAsia:'游ゴシック',hAnsi:'Arial'};
const TEAL='1F7A8C',INK='1F2A44',GRAY='555555',RED='B03A2E';
const T=(t,o={})=>new TextRun(Object.assign({text:t,font:F,size:22,color:INK},o));
const P=(runs,o={})=>new Paragraph(Object.assign({children:Array.isArray(runs)?runs:[runs],spacing:{before:0,after:60,line:300,lineRule:'auto'}},o));
const H=t=>P(T(t,{bold:true,size:26,color:TEAL}),{spacing:{before:220,after:80},keepNext:true});
const B=t=>P(T('・'+t),{indent:{left:280,hanging:280}});
const mm=x=>Math.round(x*56.6929);
const NB={style:BorderStyle.NONE,size:0,color:'FFFFFF'};
const LINE={style:BorderStyle.SINGLE,size:6,color:'BFD7DD'};
// 送り方の枠（番号・見出し・手順）
const box=(n,title,steps)=>new TableCell({width:{size:mm(83),type:WidthType.DXA},borders:{top:LINE,bottom:LINE,left:LINE,right:LINE},
  shading:{type:ShadingType.CLEAR,fill:'F2F8F9',color:'auto'},margins:{top:mm(3),bottom:mm(3),left:mm(3),right:mm(3)},verticalAlign:VerticalAlign.TOP,
  children:[P([T(n+'　',{bold:true,size:28,color:TEAL}),T(title,{bold:true,size:24})],{spacing:{before:0,after:100}}),
    ...steps.map((s,i)=>P([T(i?'→ ':'',{color:TEAL,bold:true}),...[].concat(s).map(x=>typeof x==='string'?T(x):x)],{spacing:{before:0,after:60,line:300,lineRule:'auto'}}))]});
(async()=>{
  const png=await QR.toBuffer(URL,{errorCorrectionLevel:'M',margin:1,width:600});
  const how=new Table({width:{size:mm(170),type:WidthType.DXA},columnWidths:[mm(83),mm(4),mm(83)],borders:{top:NB,bottom:NB,left:NB,right:NB,insideHorizontal:NB,insideVertical:NB},rows:[new TableRow({cantSplit:true,children:[
    box('1','項目についての指摘',[[T('各項目の'),T('「間違いを報告」',{bold:true}),T('を押す')],'種類を選ぶ（間違い／古い情報／当院と違う／わかりにくい／追加してほしい）',[T('内容を書いて'),T('「送る」',{bold:true})]]),
    new TableCell({width:{size:mm(4),type:WidthType.DXA},borders:{top:NB,bottom:NB,left:NB,right:NB},children:[P(T(''))]}),
    box('2','項目に関係ない意見・要望',[[T('知識タブのいちばん下の'),T('「意見・要望を送る」',{bold:true}),T('を押す')],'種類を選ぶ（追加してほしい／使いにくい／間違い／その他）',[T('内容を書いて'),T('「送る」',{bold:true})]])]})]});
  const qr=new Table({width:{size:mm(170),type:WidthType.DXA},columnWidths:[mm(40),mm(130)],borders:{top:NB,bottom:NB,left:NB,right:NB,insideHorizontal:NB,insideVertical:NB},rows:[new TableRow({cantSplit:true,children:[
    new TableCell({width:{size:mm(40),type:WidthType.DXA},borders:{top:NB,bottom:NB,left:NB,right:NB},children:[P(new ImageRun({type:'png',data:png,transformation:{width:130,height:130}}))]}),
    new TableCell({width:{size:mm(130),type:WidthType.DXA},borders:{top:NB,bottom:NB,left:NB,right:NB},verticalAlign:VerticalAlign.CENTER,children:[
      P(T('運用前アンケート（'+PERIOD+'）の QR から開いて、答え終わったら「ホーム画面に追加」してください。')),
      P(T(URL,{size:18,color:GRAY}))]})]})]});
  const body=[
    P(T('ICU の看護師の皆さんへ　ICU ツールのお知らせ',{bold:true,size:26,color:TEAL})),
    P(T('気づいたことを、その場で送れるようになりました',{bold:true,size:36}),{spacing:{before:40,after:160,line:360,lineRule:'auto'}}),
    P(T('ICU ツールに、使いながら気づいたことを送れるボタンを付けました。')),
    P(T('「ここが違う」「こんな計算がほしい」など、気づいたときにその場で送ってください。'),{spacing:{before:0,after:120,line:300,lineRule:'auto'}}),
    H('送り方'),how,
    H('知っておいてほしいこと'),
    B('「送る」を押すだけで小山田に届きます。LINE などで送り直す必要はありません'),
    B('名前は書かなくても送れます。返事がほしい人は名前を書いてください'),
    B('電波がないときは端末にためて、つながったら自動で送ります'),
    P(T('・患者さんの氏名・ID・生年月日は書かないでください',{bold:true,color:RED}),{indent:{left:280,hanging:280}}),
    B('届いた内容は確かめてから直します。直した内容はアプリの「更新の履歴」で見られます'),
    H('アプリをまだ入れていない人'),qr,
    P(T('ICU　小山田',{size:20,color:GRAY}),{alignment:AlignmentType.RIGHT,spacing:{before:200,after:0}})];
  const doc=new Document({styles:{default:{document:{run:{font:F,size:22}}}},sections:[
    {properties:{page:{size:{width:11906,height:16838},margin:{top:mm(18),bottom:mm(16),left:mm(20),right:mm(20)}}},children:body}]});
  const f=path.join(OUT,'ICUツール_意見・要望の送り方_周知.docx');
  fs.writeFileSync(f,await Packer.toBuffer(doc));console.log(f);
})();
