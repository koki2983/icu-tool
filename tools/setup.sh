#!/bin/bash
# 点検の道具を入れる（作業する環境が新しくなったときに 1 回）。
# 目的：tools/確認/ のスクリプトが使う playwright・jsdom・qrcode・docx を、リポジトリの外（/tmp）に入れる。
# 理由：node_modules をリポジトリに入れないため（公開ページに余計なものを出さない）。
# 使い方： bash tools/setup.sh   → 最後に出る export の行を、そのあとの作業で使う。
set -e
mkdir -p /tmp/ckb /tmp/qrmod
[ -d /tmp/ckb/node_modules/playwright ] || npm i --prefix /tmp/ckb --no-audit --no-fund playwright@1.63.0 jsdom >/dev/null
[ -d /tmp/qrmod/node_modules/qrcode ] || npm i --prefix /tmp/qrmod --no-audit --no-fund qrcode docx >/dev/null
( cd /tmp/ckb && npx playwright install chromium >/dev/null 2>&1 ) || echo "chromium を入れられませんでした（google-chrome があれば、それを使ってください）"
echo 'export NODE_PATH=/tmp/ckb/node_modules:$(npm root -g):/tmp/qrmod/node_modules'
