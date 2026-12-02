// 「間違いを報告」「意見・要望を送る」の周知の紙（A4 1 枚）を Word で作る
// 目的：ICU の看護師に、使いながら気づいたことをアプリから送れると知らせる（2026-12-02 版 10:17 で入れたしくみ）
// 読む人：ICU の看護師。ゴール：気づいたときに、その場でボタンから送ってもらう
// 使い方：node tools/確認/report_notice.js 出力先フォルダ   （npm の docx と qrcode が要る）
// 運用前アンケートの掲示とセットで貼る。QR が 2 つあると迷うので、この紙には QR を載せない（2026-12-02 小山田が決めた）。アンケートの掲示を外すときは「アプリをまだ入れていない人」の文を直す
const fs=require('fs'),path=require('path'),QR=require('qrcode');
const {Document,Packer,Paragraph,TextRun,Table,TableRow,TableCell,WidthType,AlignmentType,BorderStyle,ImageRun,VerticalAlign,ShadingType,HorizontalPositionRelativeFrom,VerticalPositionRelativeFrom,TextWrappingType}=require('docx');
/* 飾りの絵（2026-12-02）：Canva の画像生成で描いた文字なしの水彩の絵（スマホと聴診器／クリップボードとメジャー）を、ページの上の左右の角に、文字の後ろに置く。
   絵は AI、文字は Word（AI に文字を描かせると日本語が崩れ、元にない文言が入るため）。元の絵：Canva の media MAHcifKJIbM */
const DECO_L=fs.readFileSync(path.join(__dirname,'img','deco_left.jpg')),DECO_R=fs.readFileSync(path.join(__dirname,'img','deco_right.jpg'));
const EMU=x=>Math.round(x*36000);
/* 下の縁の飾り（2026-12-02 追加。Canva の media MAHciey8Oco）：葉・ハート・心電図の線の帯を、ページの下の余白（本文の外）に 2 枚並べて置く。本文に重ねない（読みにくくなるため） */
const DECO_B=fs.readFileSync(path.join(__dirname,'img','deco_bottom.jpg'));
const deco=(h=34)=>{const fl=(x,y)=>({horizontalPosition:{relative:HorizontalPositionRelativeFrom.PAGE,offset:EMU(x)},verticalPosition:{relative:VerticalPositionRelativeFrom.PAGE,offset:EMU(y)},behindDocument:true,allowOverlap:true,wrap:{type:TextWrappingType.NONE}});
  const wl=h*990/1000,wr=h*920/1000,px=v=>Math.round(v*3.7795);
  return [new ImageRun({type:'jpg',data:DECO_L,transformation:{width:px(wl),height:px(h)},floating:fl(3,3)}),
          new ImageRun({type:'jpg',data:DECO_R,transformation:{width:px(wr),height:px(h)},floating:fl(210-3-wr,3)}),
          ...[0,105].map(x=>new ImageRun({type:'jpg',data:DECO_B,transformation:{width:px(105),height:px(105*196/1600)},floating:fl(x,297-105*196/1600-0.5)}))];};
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
function noticeBody(){
  const how=new Table({width:{size:mm(170),type:WidthType.DXA},columnWidths:[mm(83),mm(4),mm(83)],borders:{top:NB,bottom:NB,left:NB,right:NB,insideHorizontal:NB,insideVertical:NB},rows:[new TableRow({cantSplit:true,children:[
    box('1','項目についての指摘',[[T('項目を開くと右上に出る'),T('「✎ 報告」',{bold:true}),T('を押す')],'直したい行を押す（その行が送る画面に入る）','種類を選ぶ（間違い／古い情報／当院と違う／わかりにくい／追加してほしい）',[T('内容を書いて'),T('「送る」',{bold:true})]]),
    new TableCell({width:{size:mm(4),type:WidthType.DXA},borders:{top:NB,bottom:NB,left:NB,right:NB},children:[P(T(''))]}),
    box('2','項目に関係ない意見・要望',[[T('どのタブでも、いちばん下の'),T('「💬 意見・要望を送る」',{bold:true}),T('を押す')],'種類を選ぶ（追加してほしい／使いにくい／間違い／その他）',[T('内容を書いて'),T('「送る」',{bold:true})]])]})]});
  const body=[
    P([...deco(),T('ICU の看護師の皆さんへ',{bold:true,size:26,color:TEAL})],{alignment:AlignmentType.CENTER}),
    P(T('ICU ツールのお知らせ',{bold:true,size:34}),{alignment:AlignmentType.CENTER,spacing:{before:40,after:80}}),
    // 冒頭：コンセプトと目的（2026-12-02 小山田が決めた。目的 1 の「標準化」は小山田の言葉）
    // 手順書との食い違いは是々非々（手順書の改訂が追いついていないこともあるため。「手順書が正しい」と書かない）
    H('ICU ツールとは'),
    P(T('ICU で必要な計算・スコア・知識・当院のやり方を、スマホ 1 つですぐ確かめられるアプリです。')),
    H('作った目的'),
    P(T('1. 同じツールを ICU 全員で共有し、知識と当院のやり方の標準化を目指すため'),{indent:{left:320,hanging:320}}),
    P(T('2. 勤務中の調べものの時間と、「あいまいなまま進める」ことを減らすため'),{indent:{left:320,hanging:320}}),
    P(T('3. 1 年目・異動者の学びと、教える人の説明を助けるため'),{indent:{left:320,hanging:320}}),
    P(T('先々は、ICU の新人・異動者の教育のしくみとつなげていくことも考えています。',{color:GRAY}),{spacing:{before:40,after:60,line:300,lineRule:'auto'}}), // 小山田の構想（2026-12-02）
    H('使う目的（位置づけ）'),
    P(T('看護師の観察と報告を助ける、教育・参照用の道具です。治療を決めるものではありません。')),
    P(T('当院の基準と医師の指示が優先です。院内の手順書と食い違うときは、どちらが正しいかをその都度確かめ、アプリか手順書を直します（見つけたら「間違いを報告」へ）。'),{spacing:{before:0,after:120,line:300,lineRule:'auto'}}),
    P(T('気づいたことを、その場で送れるようになりました',{bold:true,size:32}),{spacing:{before:120,after:120,line:360,lineRule:'auto'},border:{top:{style:BorderStyle.SINGLE,size:6,color:'BFD7DD',space:8}}}),
    // 「些細なことでも何でもよい」を目立たせる（2026-12-02 小山田の依頼。遠慮して送らない人が多いと、間違いが残るため）
    P([T('どんな小さなことでも大歓迎です。',{bold:true,color:RED}),T('「誤字があった」「ボタンが押しにくい」「この言葉がわからない」「こんな機能がほしい」など、些細なことでも何でも送ってください。')],
      {shading:{type:ShadingType.CLEAR,fill:'FFF4E5',color:'auto'},border:{left:{style:BorderStyle.SINGLE,size:18,color:'E8A23B',space:6}},indent:{left:120,right:60},spacing:{before:0,after:80,line:300,lineRule:'auto'}}),
    H('送り方'),how,
    H('知っておいてほしいこと'),
    B('「送る」を押すだけで小山田に届きます（電波がないときは、つながったら自動で送ります）'),
    B('名前は書かなくても送れます。返事がほしい人は名前を書いてください'),
    P(T('・患者さんの氏名・ID・生年月日は書かないでください',{bold:true,color:RED}),{indent:{left:280,hanging:280}}),
    B('届いた内容は確かめてから直します。直した内容はアプリの「更新の履歴」で見られます'),
    P(T('ICU　小山田',{size:20,color:GRAY}),{alignment:AlignmentType.RIGHT,spacing:{before:80,after:0}})];
  return body;}
// 運用前アンケートの掲示とひとつの Word にまとめるときは survey_card.js がこれを読む
module.exports={deco,noticeBody,NOTICE_PAGE:{size:{width:11906,height:16838},margin:{top:mm(18),bottom:mm(16),left:mm(20),right:mm(20)}}};
if(require.main===module)(async()=>{
  const doc=new Document({styles:{default:{document:{run:{font:F,size:22}}}},sections:[
    {properties:{page:module.exports.NOTICE_PAGE},children:noticeBody()}]});
  const f=path.join(OUT,'ICUツール_意見・要望の送り方_周知.docx');
  fs.writeFileSync(f,await Packer.toBuffer(doc));console.log(f);
})();
