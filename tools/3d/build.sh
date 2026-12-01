#!/bin/sh
# 3D 模型を 1 つのファイルにまとめる。three.js と esbuild は npm で入れる（リポジトリには入れない）
#   mkdir -p /tmp/three && cd /tmp/three && npm i three esbuild
set -e
cd "$(dirname "$0")/../.."
NODE_PATH=/tmp/three/node_modules /tmp/three/node_modules/.bin/esbuild tools/3d/heart3d_src.js --bundle --minify --format=esm --target=es2019 --outfile=vendor/heart3d.js --log-level=warning
ls -l vendor/heart3d.js
