# 猫パンチのゲストボードを体験ツアーガイドラジオ用に複製・置換する
import shutil,os
src=os.path.expanduser('~/orenara-podcast/guest-board/index.html')
h=open(src).read()
R=[("<title>愛の猫パンチ ゲストボード</title>","<title>ガイドラジオ Yumaさん</title>"),
("const KEY='nekopunch-guests';","const KEY='taiken-radio-guests';"),
("狙いどころ（ユウイチ用）","狙いどころ（ユウキ・ヨシさん用）"),
("| 愛の猫パンチ ゲストボード","| 体験ツアーガイドラジオ ゲストボード"),
("box('c12','LINEグループの履歴（取り込み）',lineView(g))","((g.linelog||[]).length?box('c12','IGグループDMの履歴',lineView(g)):'')"),
("${box('c7','価格表＋競合',pricesView(g))}","${(g.prices||[]).length?box('c7','価格表＋競合',pricesView(g)):''}"),
("${box('c5','予約導線の実走',funnelView(g))}","${(g.funnel||[]).length?box('c5','予約導線の実走',funnelView(g)):''}"),
("box('c12','お客さんの声',voicesView(g))","box('c12',g.voicesTitle||'お客さんの声',voicesView(g))"),
('<div class="brand">愛の<span>猫</span>パンチ<small>','<div class="brand">体験ツアー<span>ガイド</span>ラジオ<small>'),
]
for a,b in R:
    assert a in h,a; h=h.replace(a,b)
h=h.replace("LINEの全履歴","DMの全履歴")
open('index.html','w').write(h)
print('index.html ok')
