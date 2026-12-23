#!/bin/bash
# 公開前の点検を 1 回で回す。
# 目的：index.html を直したあと、公開してよい状態かを確かめる（文法・画面のエラー・直接リンク・計算の結果・印の数）。
# 使い方： bash tools/確認/check.sh        （リポジトリのどこから呼んでもよい）
#   道具（playwright・jsdom）が入っていなければ、先に bash tools/setup.sh を回す。NODE_PATH は setup.sh が教える。
# 終わり方：どれか 1 つでもだめなら、最後に「点検：NG」と出して終了コード 1。全部よければ「点検：OK」。
# 理由：GitHub の自動点検（.github/workflows/tenken.yml）と手元で、同じ点検を回すため。
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$ROOT" || exit 1
[ -z "$NODE_PATH" ] && export NODE_PATH="/tmp/ckb/node_modules:$(npm root -g 2>/dev/null):/tmp/qrmod/node_modules"
NG=0
# 1) <script> の文法
python3 - <<'P' || NG=1
import re,subprocess,tempfile,os,sys
s=open('index.html',encoding='utf-8').read()
bad=0
for i,b in enumerate(re.findall(r'<script(?![^>]*src)[^>]*>(.*?)</script>',s,re.S)):
    f=tempfile.NamedTemporaryFile('w',suffix='.js',delete=False,encoding='utf-8');f.write(b);f.close()
    r=subprocess.run(['node','--check',f.name],capture_output=True,text=True)
    if r.returncode: bad+=1;print('block',i,r.stderr[:400])
    os.unlink(f.name)
print('syntax errors',bad);sys.exit(1 if bad else 0)
P
# 2) 印の数と、確認のあとに変わった項目（知らせるだけ。数が変わっても NG にしない）
node tools/確認/verhash.js 2>&1 | head -1
# 3) 画面を開いたときのエラー
cat > /tmp/_pe.js <<J
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:390,height:844}});const e=[];p.on('pageerror',x=>e.push(x.message));
await p.goto('file://$ROOT/index.html');await p.waitForTimeout(1500);console.log('pageerrors',JSON.stringify(e));await b.close();process.exit(e.length?1:0)})();
J
node /tmp/_pe.js || NG=1
# 4) 直接リンク 12 本
T5=$(timeout 240 node tools/確認/t5.js "file://$ROOT/index.html" | tail -1); echo "t5: $T5"
echo "$T5" | grep -q "^ok 12 ng 0" || NG=1
# 5) 計算の結果（テストがあれば）
if [ -f tools/確認/calc_t.js ]; then timeout 600 node tools/確認/calc_t.js "file://$ROOT/index.html" | tail -25; [ "${PIPESTATUS[0]}" = "0" ] || NG=1; fi
[ "$NG" = "0" ] && echo "点検：OK" || { echo "点検：NG"; exit 1; }
