解剖の絵（Canva の AI で作った絵）の作り方

目的：アプリの解剖の絵を作り直す・直すときに、同じやり方で作れるようにする
読む人：絵を直す人（Claude を含む）
ゴール：下の順でやれば、名前の正しい絵ができる

決まり（理由つき）
1. AI（Canva の画像生成）には、文字・数字・矢印・ロゴのない絵だけを描かせる。
   AI に文字を描かせると字が崩れたり、ない名前を作ったりするため。
2. 名前と引き出し線は、label.js で重ねる。名前はアプリの図の説明文（PHOTOS の b）にある言葉だけを使う。
   説明文と絵の名前が食い違うと、読む人が迷うため。
3. AI の絵は形が実物と違うことがある。1 枚ずつ目で確かめ、名前を付ける構造が正しく描けていない絵は使わない。
   2026-12-01 に使わなかった絵とその理由：
   - 4 つの弁（valves）：僧帽弁が 2 枚の弁尖に描けなかった（2 回描かせた）
   - 胸部・腹部の静脈（thorv）：上大静脈と下大静脈が心臓を通らず 1 本につながっていた
   - 脳の動脈（brain）：脳底動脈が 1 本にならず 2 本のまま描かれた（2 回描かせた）
   - 脊椎（spine）：椎骨の数（頸 7・胸 12・腰 5）を確かめられなかった
   - 肝臓の区域（couinaud）：区域の線を正しく重ねられないため描かせていない
   - X 線・CT・心電図・エコー・病気の模式図：本物の画像や元の図の意味を AI で作り変えないため対象外
4. 出典の欄には「絵：Canva の画像生成（AI）で作成…」と出す（index.html の PHOTOCRED の ai）。

手順
1. Canva の generate-image で、文字なしの絵を描かせる（頼み文は「○○のリアルな医学イラスト。白い背景。文字・数字・矢印・ロゴは入れない」）。
2. 返ってくる絵は縮小版なので、create-design で「切り取らずに全体を収める」ページに置き、export-design で PDF を書き出す。
   pdftoppm -scale-to-x 1600 -scale-to-y -1 -png -singlefile で 1 枚の絵（作業用の xxx_bg.png）にする。
3. spec/xxx.json に、名前（t）・指す点（p：絵の座標）・札の側（side：L か R、F は自由な位置）・札の高さ（y）を書く。矢印は arrows に。
4. node label.js spec/xxx.json --mark で、指す点に緑の丸が付いた確認用ができる。点が構造の上に乗っているか見て直す。
5. node label.js spec/xxx.json → python3 tojpg.py xxx で、img/xxx.jpg（幅 1000）にする。

Canva の絵（media id。Canva で開き直すとき用）
kidney MAHcfVWNLVY／heartint MAHcfW7FAXs／heartwall MAHcfQHROeU／lungs MAHcfdBCFuE／lobes MAHcfebWNoI／stem MAHcfRLMDSQ／ventr MAHcfcEOMgU
heartsec MAHcfQjFMyQ／kidflow MAHcfZwU13k／nephron MAHcffu8qi8／cor2 MAHcff5gsdY
thorabd MAHcfd6clmQ／neckv MAHcfR9Ayh8／legart MAHcfU0f2Lw／pulm MAHcfSKpymM／sysart MAHcfa-uJFU
