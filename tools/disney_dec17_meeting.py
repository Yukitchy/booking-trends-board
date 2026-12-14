#!/usr/bin/env python3
"""12/17 ランド作戦会議ページ生成（宿坊テンプレ×ディズニー配色）
使い方: python3 tools/disney_dec17_meeting.py
吸着スクリプトは lesson-cockpit-5 の正本から抜き出して使う。"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "disney-dec17-meeting" / "index.html"
src = (ROOT / "lesson-cockpit-5" / "index.html").read_text()
m = re.search(r"/\* きっちり吸着.*?\},\{passive:false\}\);\n\}\)\(\);", src, re.S)
SNAP = m.group(0).replace(
    "const els=[document.querySelector('.kicker'),document.getElementById('compare'),...document.querySelectorAll('.plan'),document.querySelector('.final')];",
    "const els=[document.getElementById('plans'),...document.querySelectorAll('.plan'),document.getElementById('agenda')];")
assert "getElementById('agenda')" in SNAP

BASE = "https://yukitchy.github.io/booking-trends-board/disney-dec17-meeting/"
OFFICIAL_DAY = "https://www.tokyodisneyresort.jp/tdl/daily/calendar/20261217/"
XMAS = "https://www.tokyodisneyresort.jp/treasure/christmas2026/tdl/"
BAYOU = "https://www.tokyodisneyresort.jp/tdl/restaurant/detail/318/"
RESERVE = "https://reserve.tokyodisneyresort.jp/"
SHEET = "https://docs.google.com/spreadsheets/d/14sbgZIz3OmW_7N2nacNGf-6YEvxeDUUauK3071wu3Es/edit"
OLD = "https://yukitchy.github.io/disney-dec17-plans/"

def ref(url, label):
    return f'<a class="ref" href="{url}" target="_blank" rel="noopener">{label}</a>'

# kind: r=乗り物 s=ショー p=パレード f=食事 m=準備
PLANS = [
  dict(id="plan01", num="01", title="シートどおり時計回り", rec="まずこれ",
       tag="山場を全部、無理なく1回ずつ取る", img="tree", cap="ワールドバザールのツリー",
       flow=[("9:00","m","アプリ3点（エントリー／美女と野獣DPA／スタンバイパス）"),
             ("9:15","r","ホーンテッドマンション“ホリデーナイトメアー”"),
             ("10:15","s","カントリーベア“ジングルベル・ジャンボリー”"),
             ("11:00","m","ツリーで写真、おみやげの下見"),
             ("12:45","p","トイズ・ワンダラス・クリスマス！"),
             ("13:50","f","ブルーバイユー【予約済み】"),
             ("15:30","p","ハーモニー・イン・カラー（または空いた乗り物）"),
             ("17:10","s","マジカルミュージックワールド（当たれば）"),
             ("17:30","r","美女と野獣（DPA）"),
             ("19:00","p","エレクトリカルパレード"),
             ("20:30","p","スターブライト・クリスマス（花火）")],
       good=["季節ものを朝のうちに2つ済ませられる","パレード3回と花火まで全部入っている","シートの回り方そのままなので準備が少ない"],
       care=["17:10のショーと美女と野獣が続くので、ショーが当たったらDPAの時刻を18時台にずらす","夜まで歩くので15000歩を超えやすい"],
       score=90, walk="ふつう", parade="3回＋花火", ride="3つ", dpa="美女と野獣のみ"),
  dict(id="plan02", num="02", title="パレード全部見る", rec="",
       tag="クリスマスの見せ場を主役にする", img="parade", cap="トイズ・ワンダラス・クリスマス！",
       flow=[("9:00","m","アプリ3点＋パレード鑑賞エリアのDPAを確認"),
             ("9:15","r","ホーンテッドマンション“ホリデーナイトメアー”"),
             ("10:30","m","ツリーで写真、城前で軽食"),
             ("12:45","p","トイズ・ワンダラス・クリスマス！（鑑賞エリア）"),
             ("13:50","f","ブルーバイユー【予約済み】"),
             ("15:30","p","ハーモニー・イン・カラー"),
             ("16:30","r","美女と野獣（DPA）"),
             ("18:30","m","エレパレの場所取り（30分前）"),
             ("19:00","p","エレクトリカルパレード"),
             ("20:30","p","スターブライト・クリスマス（花火）")],
       good=["1日1回のトイズを良い場所で確実に見られる","座って待つ時間が多く、足が休まる"],
       care=["鑑賞エリアのDPA代が増える","乗り物は2つだけになる"],
       score=80, walk="少なめ", parade="3回＋花火", ride="2つ", dpa="美女と野獣＋鑑賞エリア"),
  dict(id="plan03", num="03", title="乗り物多め", rec="",
       tag="昼のパレード以外は乗り物で回す", img="haunted", cap="ホリデーナイトメアー",
       flow=[("9:00","m","アプリ3点（スタンバイパス優先）"),
             ("9:15","r","ホーンテッドマンション“ホリデーナイトメアー”"),
             ("10:15","r","プーさんのハニーハント"),
             ("11:15","r","ビッグサンダー・マウンテン"),
             ("12:45","p","トイズ・ワンダラス・クリスマス！"),
             ("13:50","f","ブルーバイユー【予約済み】"),
             ("15:00","r","カリブの海賊（ブルーバイユーのとなり）"),
             ("16:00","r","カントリーベア“ジングルベル・ジャンボリー”"),
             ("17:30","r","美女と野獣（DPA）"),
             ("20:30","p","スターブライト・クリスマス（花火）")],
       good=["乗り物の数がいちばん多い","昼食のあとすぐカリブの海賊へ移れる"],
       care=["待ち時間しだいで崩れやすい。当日アプリで順番を入れ替える","エレパレと昼のハーモニーは見送りになる"],
       score=72, walk="多め", parade="1回＋花火", ride="6つ", dpa="美女と野獣のみ"),
  dict(id="plan04", num="04", title="ゆったり15000歩", rec="",
       tag="座れる時間で体力を守る", img="beauty", cap="美女と野獣の城",
       flow=[("9:00","m","アプリ3点（めしあぴ式の15000歩ルールで回る）"),
             ("9:15","r","ホーンテッドマンション“ホリデーナイトメアー”"),
             ("10:15","s","カントリーベア“ジングルベル・ジャンボリー”（座れる）"),
             ("11:00","m","ツリーで写真のあと、ベンチで休憩"),
             ("12:45","p","トイズ・ワンダラス・クリスマス！"),
             ("13:50","f","ブルーバイユー【予約済み】（長めに休む）"),
             ("15:45","s","マジカルミュージックワールド（座れる）"),
             ("17:30","r","美女と野獣（DPA）"),
             ("19:00","p","エレクトリカルパレード"),
             ("20:30","p","花火を見たら混む前に帰る")],
       good=["歩数を抑えて、夜まで元気でいられる","座れるショーとレストランを休憩に使える"],
       care=["15000歩を超えそうなら、その場で次の予定を1つ削る決まりにする","乗り物は少なめ"],
       score=84, walk="少なめ", parade="2回＋花火", ride="2つ", dpa="美女と野獣のみ"),
  dict(id="plan05", num="05", title="ショー全部狙う", rec="",
       tag="抽選のショーを3つ入れる", img="fireworks", cap="スターブライト・クリスマス",
       flow=[("9:00","m","アプリでショーのエントリー＋DPA"),
             ("10:50","s","マジカルミュージックワールド"),
             ("12:45","p","トイズ・ワンダラス・クリスマス！"),
             ("13:50","f","ブルーバイユー【予約済み】"),
             ("15:00","s","ジャンボリミッキー！レッツ・ダンス！"),
             ("17:05","s","The D-Groovationz4 Live"),
             ("18:00","r","美女と野獣（DPA）"),
             ("19:00","p","エレクトリカルパレード"),
             ("20:30","p","スターブライト・クリスマス（花火）")],
       good=["ショーを3本見られる","ショーの間は座って休める"],
       care=["エントリーは抽選なので、外れた回は乗り物に差し替える","ショーのDPAを足すと費用が上がる"],
       score=74, walk="ふつう", parade="2回＋花火", ride="1つ", dpa="美女と野獣＋ショー"),
]
KIND = {"r":"乗り物","s":"ショー","p":"パレード","f":"食事","m":"準備"}

def recb(p):
    return f' <span class="rec">{p["rec"]}</span>' if p["rec"] else ""

def plan_card(p):
    flow = "".join(f'<div class="k{k}"><i>{t}</i><span><em>{KIND[k]}</em>{txt}</span></div>' for t,k,txt in p["flow"])
    good = "".join(f"<li>{x}</li>" for x in p["good"])
    care = "".join(f"<li>{x}</li>" for x in p["care"])
    return f'''<article class="plan" id="{p["id"]}">
<div class="planhead"><div class="num">{p["num"]}</div><div><h3>{p["title"]}{recb(p)}</h3><p class="tag">{p["tag"]}</p></div></div>
<div class="planbody">
<div class="ph"><img src="img/{p["img"]}-20261214.jpg" alt="{p["cap"]}" loading="lazy"><span>{p["cap"]}</span></div>
<div class="pflow">{flow}</div>
</div>
<div class="grid"><div class="cell"><h4>いいところ</h4><ul>{good}</ul></div>
<div class="cell"><h4>気をつける点</h4><ul>{care}</ul></div></div>
<div class="meter"><span>総合</span><div class="bar"><i style="width:{p["score"]}%"></i></div><b>{p["score"]}</b></div>
<button class="pick" type="button">{p["num"]} これでいく</button>
</article>'''

rows = "".join(
    f'<tr><td><a href="#{p["id"]}">{p["num"]} {p["title"]}</a>{recb(p)}</td>'
    f'<td>{p["tag"]}</td><td>{p["walk"]}</td><td>{p["parade"]}</td><td>{p["ride"]}</td><td>{p["dpa"]}</td><td><b>{p["score"]}</b></td></tr>'
    for p in PLANS)
mrows = "".join(
    f'<a class="srow" href="#{p["id"]}"><b>{p["num"]}</b><span class="nm">{p["title"]}</span><span class="bar"><i style="width:{p["score"]}%"></i></span><em>{p["score"]}</em></a>'
    for p in sorted(PLANS, key=lambda p: -p["score"]))

AGENDA = [
 ("DPAをどこまで買うか","美女と野獣のみ／＋パレード鑑賞エリア／＋マジカルミュージックワールド"),
 ("絶対乗りたいアトラクション3つずつ","各自3つ出して優先順位を決める"),
 ("パレードの見方","場所取りして座る／立ち見で流す／DPA鑑賞エリア"),
 ("食事","ブルーバイユー13:50は確定。朝食・軽食・夜食がいるか"),
 ("グッズ予算とほしいもの","各自ほしいものをシートに書く"),
 ("写真","ツリー前・城前など撮りたい場所"),
 ("体力配分","15000歩ルールを使うか、休憩ポイント"),
 ("当日の連絡・集合","はぐれた時の待ち合わせ場所（ワールドバザールのツリー等）"),
 ("天気・防寒","前日の予報で服装を最終確認"),
 ("帰り","閉園までいるか、早めに出るか"),
]
agenda = "".join(f'<label class="ag"><input type="checkbox"><i>{i}</i><span><b>{a}</b><small>{b}</small></span></label>' for i,(a,b) in enumerate(AGENDA,1))

ITEMS = ["モバイルバッテリー","防寒（手袋・マフラー・カイロ）","歩きやすい靴","ウェットティッシュ","雨具（予報しだい）","チケット（アプリ表示を確認）"]
items = "".join(f'<tr><td>{x}</td><td><input type="checkbox" aria-label="ユウキ {x}"></td><td><input type="checkbox" aria-label="ゆりっぺ {x}"></td></tr>' for x in ITEMS)

CSS = (ROOT / "tools" / "disney_dec17_meeting.css").read_text()
TPL = (ROOT / "tools" / "disney_dec17_meeting.tpl.html").read_text()
HTML = TPL
for k, v in dict(CSS=CSS, BASE=BASE, OFFICIAL_DAY=OFFICIAL_DAY, XMAS=XMAS, BAYOU=BAYOU, RESERVE=RESERVE,
                 SHEET=SHEET, OLD=OLD, ROWS=rows, MROWS=mrows, PLANS="\n".join(plan_card(p) for p in PLANS),
                 AGENDA=agenda, ITEMS=items, SNAP=SNAP,
                 REF_DAY=ref(OFFICIAL_DAY,"12/17の公式カレンダー"), REF_XMAS=ref(XMAS,"ランドのクリスマス特設"),
                 REF_RESERVE=ref(RESERVE,"レストラン予約サイト"), REF_SHEET=ref(SHEET,"自分たち用シート"),
                 REF_OLD=ref(OLD,"前の作戦ページ"), REF_SHEET_OPEN=ref(SHEET,"自分たち用シートを開く")).items():
    HTML = HTML.replace("{{" + k + "}}", v)
assert "{{" not in HTML, re.findall(r"\{\{\w+\}\}", HTML)
OUT.write_text(HTML)
print("wrote", OUT, len(HTML))
