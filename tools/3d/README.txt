冠動脈の 3D 模型の作り方

目的：アプリの「3D で回して見る」の模型（vendor/heart3d.glb と vendor/heart3d.js）を作り直せるようにする
読む人：模型を直す人（Claude を含む）
ゴール：下の順に動かせば、同じ模型ができる

形のデータ
  BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International
  https://dbarchive.biosciencedbc.jp/en/bodyparts3d/download.html
  使ったファイル：partof_BP3D_4.0_obj_99.zip（心臓・冠動脈・大血管）と isa_BP3D_4.0_obj_99.zip（心室の壁 FJ2428、中隔枝、心臓の静脈）
  この利用条件（CC BY 4.0）のため、アプリの模型の下に出典を必ず出す。消さないこと（消すと利用条件に反するため）
  元のデータから変えたところ：細かさを減らした。冠動脈を AHA の区域（#1〜#14）に分けた。下行大動脈・下大静脈は切り口が汚いので外した

手順
  1. 上の 2 つの zip を /tmp/bp3d/dl に置き、必要な obj を /tmp/bp3d/obj に出す（make/prev.py の上のほうと同じ。isa からは FJ2428・FJ2657〜2665・FJ2725・FJ2730・FJ2732〜2736）
  2. python3 make/prev.py → 確認用の prev.glb と、動脈の名前の一覧 prev.json
  3. python3 make/graph.py → 動脈の中心線 cl.json（make/cl.json に保存済み。作り直さなくてよい）
  4. python3 make/attach.py → 枝が幹のどこから出るかを表示。区域の境目はこの数字で決めた
       右冠動脈の幹 FJ2723：鋭縁枝が 0.471、後下行枝が 0.808 → #1 は 0〜0.235、#2 は〜0.471、#3 は〜0.808、その先は #4AV
       前下行枝の幹 FJ2631：第 1 対角枝 0.321、第 1 中隔枝 0.354、第 2 対角枝 0.492 → #6 は 0〜0.34、#7 は〜0.49、#8 はその先
       回旋枝 FJ2649：鈍縁枝・後側壁枝の元のデータは幹から離れた切れ端。前半を #11、後半と FJ2650 を #13、FJ2653・2654 を #12、FJ2651・2652 を #14 とした
       この模型は右優位なので #15 はない
  5. python3 make/build.py → heart_raw.glb と labels.json（札の位置）
  6. gltf-transform weld heart_raw.glb w.glb、gltf-transform meshopt w.glb heart.glb --level medium（npm の @gltf-transform/cli）
  7. heart.glb を vendor/heart3d.glb に、labels.json を tools/3d/labels.json に置き、sh tools/3d/build.sh
  8. sw.js の ASSETS に vendor/heart3d.js と vendor/heart3d.glb があることを確かめる
