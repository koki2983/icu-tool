// 使い方：node label.js spec/xxx.json [--mark]
// 文字なしの AI の絵に、日本語の名前と引き出し線を重ねて PNG にする。
// spec：bg（絵）、crop [x,y,w,h]、pad [上,右,下,左]、labels [{t, p:[x,y]（指す点・絵の座標）, side:'L'|'R', y（札の高さ・絵の座標）}]
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{
const specF=path.resolve(process.argv[2]);const mark=process.argv.includes('--mark');
const S=JSON.parse(fs.readFileSync(specF,'utf8'));
const dir=path.dirname(specF);const bg=path.resolve(process.env.BG_DIR||path.resolve(dir,'..'),S.bg);
const [W,H]=require('child_process').execSync(`python3 -c "from PIL import Image;print(*Image.open('${bg}').size)"`).toString().trim().split(' ').map(Number);
const crop=S.crop||[0,0,W,H];const pad=S.pad||[0,0,0,0];
const OW=crop[2]+pad[1]+pad[3], OH=crop[3]+pad[0]+pad[2];
const tmp=path.join(dir,'_tmp.html');
fs.writeFileSync(tmp,`<html><head><meta charset="utf-8"></head><body style="margin:0;background:#fff"><div id="c" style="position:relative;width:${OW}px;height:${OH}px;overflow:hidden;background:#fff">
<img src="${path.relative(dir,bg)}" style="position:absolute;left:${pad[3]-crop[0]}px;top:${pad[0]-crop[1]}px;width:${W}px;height:${H}px">
<svg id="s" width="${OW}" height="${OH}" style="position:absolute;left:0;top:0;font-family:'Noto Sans CJK JP','Noto Sans JP',sans-serif"></svg></div>
<script>
const S=${JSON.stringify(S)},mark=${mark},OW=${OW},OH=${OH},crop=${JSON.stringify(crop)},pad=${JSON.stringify(pad)};
const ns='http://www.w3.org/2000/svg',svg=document.getElementById('s');const fs1=S.font||30,col=S.color||'#1F2A44';
const el=(n,a)=>{const e=document.createElementNS(ns,n);for(const k in a)e.setAttribute(k,a[k]);svg.appendChild(e);return e;};
const X=x=>x-crop[0]+pad[3],Y=y=>y-crop[1]+pad[0];
const lines=[],texts=[];
const defs=el('defs',{});
(S.arrows||[]).forEach((A,i)=>{const id='ah'+i;const m=document.createElementNS(ns,'marker');m.setAttribute('id',id);m.setAttribute('markerWidth','5');m.setAttribute('markerHeight','5');m.setAttribute('refX','2.5');m.setAttribute('refY','2.5');m.setAttribute('orient','auto');m.setAttribute('markerUnits','strokeWidth');
  const pth=document.createElementNS(ns,'path');pth.setAttribute('d','M0,0 L5,2.5 L0,5 z');pth.setAttribute('fill',A.color);m.appendChild(pth);defs.appendChild(m);
  const P=A.pts.map(p=>[X(p[0]),Y(p[1])]);let d='M'+P[0].join(',');
  for(let k=1;k<P.length;k++){const p0=P[k-1],p1=P[k];const mx=(p0[0]+p1[0])/2,my=(p0[1]+p1[1])/2;d+=k<P.length-1?' Q'+p1.join(',')+' '+((p1[0]+P[k+1][0])/2)+','+((p1[1]+P[k+1][1])/2):' L'+p1.join(',');}
  el('path',{d,fill:'none',stroke:'#fff','stroke-width':(A.w||14)+10,'stroke-linecap':'round','stroke-linejoin':'round',opacity:1});
  el('path',{d,fill:'none',stroke:A.color,'stroke-width':A.w||14,'stroke-linecap':'round','stroke-linejoin':'round'});
  const e=P[P.length-1],q=P[P.length-2];const ang=Math.atan2(e[1]-q[1],e[0]-q[0]);const hl=(A.w||14)*3.2,hw=(A.w||14)*2.2;
  const tip=[e[0]+Math.cos(ang)*hl*0.6,e[1]+Math.sin(ang)*hl*0.6];
  const b1=[tip[0]-Math.cos(ang)*hl+Math.sin(ang)*hw,tip[1]-Math.sin(ang)*hl-Math.cos(ang)*hw];
  const b2=[tip[0]-Math.cos(ang)*hl-Math.sin(ang)*hw,tip[1]-Math.sin(ang)*hl+Math.cos(ang)*hw];
  el('polygon',{points:[tip,b1,b2].map(p=>p.join(',')).join(' '),fill:A.color,stroke:'#fff','stroke-width':4,'stroke-linejoin':'round'});});
for(const L of S.labels){
  const px=X(L.p[0]),py=Y(L.p[1]);const ly=Y(L.y);const parts=L.t.split('\\n');
  const g=[];let wmax=0;
  parts.forEach((t,i)=>{const yy=ly+fs1*0.36+(i-(parts.length-1)/2)*fs1*1.18;
    const tx=el('text',{y:yy,'font-size':fs1,'font-weight':700,fill:col,stroke:'#fff','stroke-width':7,'paint-order':'stroke','stroke-linejoin':'round'});tx.textContent=t;
    wmax=Math.max(wmax,tx.getComputedTextLength());g.push(tx);});
  let tx0,lx;
  if(L.side==='L'){tx0=(S.lm!=null?S.lm:18);lx=tx0+wmax+8;}else{tx0=OW-(S.rm!=null?S.rm:18)-wmax;lx=tx0-8;if(S.ralign==='left'){tx0=X(S.rx);lx=tx0-8;}}
  if(L.side==='L'&&S.lalign==='right'){tx0=X(S.lx)-wmax;lx=X(S.lx)+8;}
  if(L.side==='F'){const a=L.anchor||'start';const ax=X(L.at[0]);
    if(a==='start'){tx0=ax;lx=ax-8;}else if(a==='end'){tx0=ax-wmax;lx=ax+8;}else{tx0=ax-wmax/2;lx=ax;}
    if(L.lineFrom==='below'){lx=ax+(a==='start'?wmax/2:a==='end'?-wmax/2:0);}
  }
  let lyy=ly; if(L.side==='F'&&L.lineFrom==='below')lyy=ly+fs1*0.75; if(L.side==='F'&&L.lineFrom==='above')lyy=ly-fs1*0.75;
  g.forEach(t=>t.setAttribute('x',tx0));
  if(L.noline){continue;}
  const ln=el('line',{x1:lx,y1:lyy,x2:px,y2:py,stroke:col,'stroke-width':2.4});svg.insertBefore(ln,svg.firstChild);
  el('circle',{cx:px,cy:py,r:5,fill:col,stroke:'#fff','stroke-width':2});
  if(mark)el('circle',{cx:px,cy:py,r:14,fill:'none',stroke:'#0f0','stroke-width':3});
}
</script></body></html>`);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:OW,height:OH}});
await p.goto('file://'+tmp);await p.waitForTimeout(500);
const out=path.resolve(dir,'..',S.out);
await p.screenshot({path:out,clip:{x:0,y:0,width:OW,height:OH}});await b.close();fs.unlinkSync(tmp);
console.log(out,OW,OH);
})();
