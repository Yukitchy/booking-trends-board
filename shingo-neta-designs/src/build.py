#!/usr/bin/env python3
"""しんごさんネタ帳 5案を生成する: python3 build.py → ../../shingo-neta-v1〜v5/index.html と ../index.html（見比べボード）
中身(事実・文面)は SECTIONS だけ。見た目は RENDER[v] だけ。本番 shingo-neta-20261205/ には触らない。"""
import html, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
IMG = "../shingo-neta-designs/img/"
B = "https://yukitchy.github.io/booking-trends-board/"
PF = "https://yukitchy.github.io/ai-portfolio/"
TITLE = "しんごさんと話したいネタ — 2026/12/5 忘年会"

HERO = dict(
    chips=["Shingo Travel 忘年会", "燻煙 Smoke Dining 新宿三丁目", "12名"],
    meta="2026-12-05（土）19:00〜 ／ 相手：中村慎吾さん（Shingo Travel）＝ AI活用コンサルの第1号<br>狙い：実物を見せて「うちでもできる？」を引き出す",
    lead="本命は<strong>つあろぐ</strong>の実演。ツアー中の録音が、ゲストごとの「ゲスト帳」に自動でなる仕組みが形になった。もう1本は、ここ1ヶ月で大きく変わった<strong>AI作業環境</strong>（AI社員＋コントローラー操作）。どちらも画面を見せながら話すのが一番早い。",
)

# 画像: (src, キャプション, リンク)。全部 m2 内の実物（公開済みページのスクショ・OGP）
SECTIONS = [
  dict(id="tourlog", kicker="DEMO — 本命", title="つあろぐ（TOUR LOG）",
    sub="胸ポケットのレコーダーでツアーを録るだけ。あとはAIが全部やる。",
    imgs=[(IMG+"gb-pc.jpg", "ゲスト帳の一覧（ゲストごとに録音・写真・本音が束になる）", B+"tsuarogu-guestbook/"),
          (IMG+"gb-read.jpg", "1ゲスト分の読み物（目次→シーンごとに写真つき）", B+"tsuarogu-guestbook/read/victor.html"),
          (IMG+"hiro-og.jpg", "広島ピースツアーのプレビュー", "https://yukitchy.github.io/hiroshima-tsuarogu-preview/")],
    cards=[dict(tags=["実演OK", "本番稼働中"], when="", h="ツアーの録音が、ゲストごとの「ゲスト帳」に自動でなる", items=[
      "<strong>録る</strong> — ツアー中、胸レコで会話を録音するだけ（特別な操作なし）",
      "<strong>AIが整理</strong> — 文字起こし→目次・見どころ・朱書き・ガイドの本音メモまで自動生成",
      "<strong>合体</strong> — だんどりーのゲスト情報（名前・人数・予約経路・ツアー日）と、当日の写真ギャラリーが自動でくっつく",
      "<strong>実績</strong> — 実録10本をゲスト単位で束ねる「ゲスト帳」が本番稼働中"])],
    note="しんごさんへの刺さりどころ：<strong>ガイドが複数いる会社ほど効く</strong>。誰が回したツアーでも同じ品質で記録が残るから、振り返り・引き継ぎ・レビュー返信の材料が勝手に貯まる。「ガイドの経験を資産にする」話。",
    links=[("見た目のサンプル（広島ピースツアーのプレビュー）", "https://yukitchy.github.io/hiroshima-tsuarogu-preview/"),
           ("ゲスト帳の一覧", B+"tsuarogu-guestbook/"), ("1ゲスト分の読み物", B+"tsuarogu-guestbook/read/victor.html")],
    foot="※ 実演は自分のスマホでゲスト帳を直接開いて見せる（録音→ゲスト帳の流れを1ゲスト分スクロール）。"),
  dict(id="aienv", kicker="AI WORK ENV", title="直近のAI作業環境",
    sub="「秘書AI＋AI社員＋外出先から全部操作」の3点セットが現在の形。",
    imgs=[], links=[],
    cards=[
      dict(tags=["仕組み"], when="常時稼働", h="Muse（秘書）＋AI社員", items=[
        "窓口は受付の「セイ」。依頼を判別して専門の部屋へ振り分ける",
        "社員は役割別：現場（だんどりー開発）／デザイン／SEO／音声編集／配線／書記",
        "実作業は自宅MacのClaudeが担当。モデルは仕事で使い分け（機械チェック=Haiku／制作=Sonnet／判断=Opus）",
        "急がない量産物は夜間バッチへ。昼の枠は対話と当日物に残す"]),
      dict(tags=["合言葉"], when="運用ルール", h="一言で仕事が起動する", items=[
        "<q>進捗！</q> — 並行中の全タスクの状態を実物確認して一覧で出す",
        "<q>俺の玉！</q> — 自分の判断待ちだけを抜き出して一覧化",
        "<q>immichいつもの</q> — その日のツアー写真の後処理ワンセットを起動",
        "ポイントは「合言葉＝定型フロー」。思いつきの指示を型にしていく運用"]),
      dict(tags=["近日"], when="12/9〜16 到着", h="サーバーまわりの近況", items=[
        "自宅サーバー（MacBook）がImmichとだんどりーを配信。先日フリーズ→原因はWi-Fiスタックのハングと特定",
        "Mac mini（M6）が12/9〜16に到着予定。来たらサーバー役を移して無人復旧まで仕上げる",
        "「止まっても勝手に起き上がる」まで含めて自動化、が最近のテーマ"])]),
  dict(id="ipad", kicker="REMOTE — 実演向き", title="iPad＋コントローラーでMacを操作",
    sub="外出先から自宅Macをそのまま操作。LBを押しながらスティックを倒すとホイールが出る自作フォーク。",
    imgs=[(IMG+"wheel.jpg", "実際のホイール画面（左=起動ホイール／右=定型文ホイール）", B+"moonlight-lb-designs/"),
          (IMG+"ctrl-map.jpg", "コントローラーの全割り当て（GameSir G8 Plus × Moonlight）", B+"controller-map/"),
          (B+"controller-wheel/og.jpg", "ホイール設定UIの見比べボード", B+"controller-wheel/")],
    cards=[dict(tags=["実演向き"], when="実機あり", h="iPad＋コントローラーでMacを操作", items=[
      "<a href=\"https://moonlight-stream.org\" target=\"_blank\" rel=\"noopener\">Moonlight</a>＋<a href=\"https://tailscale.com\" target=\"_blank\" rel=\"noopener\">Tailscale</a>で、外出先から自宅Macをそのまま操作（テザリングでも可）",
      "LBを押しながらスティックを倒すとラジアルホイールが出る自作フォーク",
      "右スティック＝定型文ホイール（「俺の玉！」「再開！」など、送信まで自動）",
      "左スティック＝起動ホイール（だんどりー／つあろぐ／俺すたぐらむ等を一発起動）"])],
    links=[("ホイール設定UI 5案", B+"controller-wheel/"), ("コントローラー設定一覧", B+"controller-map/"),
           ("LB押しっぱなし中のボタン一覧", B+"moonlight-lb-designs/"),
           ("Moonlight 公式", "https://moonlight-stream.org"), ("Tailscale 公式", "https://tailscale.com")]),
  dict(id="ops", kicker="TOUR OPS", title="ツアー運営の自動化ネタ",
    sub="同業者トークで一番盛り上がる層。今日の実話つき。",
    imgs=[], links=[("作ったもの一覧（ai-portfolio）", PF)],
    cards=[
      dict(tags=["今日の実話"], when="2026/12/5", h="レビュー返信はAI下書き＋承認→自動投稿", img=(PF+"thumbs/app-129.jpg", "レビュー返信BOT", PF), items=[
        "Tripadvisor／Viator／Google／Airbnb のレビュー<strong>381件</strong>をだんどりーで一元管理",
        "新着は自動取り込み、返信案はAIが作成。自分は承認ボタンを押すだけ→夜間に自動投稿",
        "今日も未返信13件を処理したばかり（Google分はその場で投稿まで完了）",
        "取り込みが止まったら朝晩のチェックが検知して知らせる仕組みも今日入れた"]),
      dict(tags=["全自動"], when="30分ごと監視", h="予約が入ったら、押さえまで自動", img=(PF+"thumbs/app-128.jpg", "予約かぶり番", PF), items=[
        "Viator／Airbnb／GYG／Cal.com の新規予約を30分ごとに検知",
        "本編の予定＋前後1時間の移動バッファ＋OTA販売ブロックを自動で入れて読み直し確認まで",
        "キャンセルは消さずに通知だけ（事故防止）"]),
      dict(tags=["今日送信"], when="2026/12/5", h="ゲスト専用ページを1人ずつ作る", img=(B+"robles-akiba-day/ogp1.jpg", "今日送った実物ページ", B+"robles-akiba-day/"), items=[
        "事前アンケートの回答から、そのゲスト専用の案内ページを生成（行き先・集合場所・おすすめの店）",
        "今日も明日のツアーのゲスト（Victorさん一家）にViator経由で送信したばかり",
        "娘さんの誕生日旅行と聞いて、好きな作品に寄せたルートに組み替えてある"],
        link=("今日送った実物ページ", B+"robles-akiba-day/")),
      dict(tags=["合言葉連動"], when="ツアー後ルーチン", h="写真の後処理「いつもの形」", img=(PF+"thumbs/tour-photo-selector.jpg", "ツアー写真の選抜ツール", PF), items=[
        "Immichの当日写真→ギャラリー作成・選抜（上限100枚）→写真ページ公開→Instagram下書きまで一気通貫",
        "ギャラリーのブランドは「Quest Memories」。ダウンロード期限の注意バナーつき",
        "Instagramの実投稿だけは自分の下見確認を挟む（事故防止の線引き）"])]),
]

GEAR = [  # (名前, 何に使っているか, 補足, リンク or None, 画像 or None)  画像は公式製品画像を img/ に保存したもの  ※価格・日付・スペックはユウキ確認済みの範囲だけ
  ("iPad mini（A17 Pro・第7世代）", "Moonlightの手元端末", "コントローラーを付けて自宅Macを操作する", ("Apple公式", "https://www.apple.com/jp/ipad-mini/"), "gear-ipadmini.jpg"),
  ("GameSir G8 Plus（ワイヤレス版）", "iPad miniに挟んで使うコントローラー", "2026/11/20にメルカリで中古¥7,500で購入", ("Amazon商品ページ", "https://www.amazon.co.jp/dp/B0D8JJRCJN"), "gear-g8plus.jpg"),
  ("Mac mini（M6・メモリ32GB・1TB）", "最近買ったもの。次のサーバー兼作業ホスト", "2026/12/1注文（¥265,030・AppleCare+同時注文）、お届け予定<span style=\"white-space:nowrap\">12/9〜16</span>。到着後にサーバーと作業ホストの役目が移る", ("Apple公式", "https://www.apple.com/jp/shop/go/product/MHQV4J/A"), "gear-macmini.jpg"),
  ("Anker Soundcore Work（胸レコ）", "つあろぐの録音デバイス", "ツアー中に胸ポケットで録音する。Anker Japan公式ストアで購入（¥17,499）", ("Anker公式", "https://www.ankerjapan.com/products/d3200"), "gear-soundcore-work.jpg"),
  ("自宅Mac（m2）", "AI社員が働く作業ホスト", "", None, None),
  ("自宅サーバー（MacBook）", "だんどりーとImmichの配信役", "", None, None),
]
WORKS = [  # 現行の画像カードそのまま
  (PF, PF+"thumbs/app-5.jpg", "だんどりー", "ツアー運営の司令塔"),
  ("https://yukitchy.github.io/hiroshima-tsuarogu-preview/", "https://yukitchy.github.io/hiroshima-tsuarogu-preview/img/ogp-cycling-20261202-notsuarogu.png", "つあろぐ", "録音→ゲスト帳"),
  ("https://yukitchy.github.io/where-to-eat/", "https://yukitchy.github.io/where-to-eat/brand/og.png", "イートマップ", "手描き地図の店案内"),
  (B+"tabememo/", PF+"thumbs/tabememo.jpg", "食べメモ", "写真を送るとカロリー記録"),
  (PF, PF+"thumbs/orestagram.jpg", "俺すたぐらむ", "写真日記（6,614枚）"),
  ("https://yukitchy.github.io/money-setup-lp/", PF+"thumbs/keiri.jpg", "経理くん", "請求・経理まわり"),
  (B+"thrift-map/", B+"thrift-map/img/og-shimokitazawa-v3.jpg", "Thrift Map", "古着マップ"),
  (B+"wifi-map/", B+"wifi-map/ogp-20261122b.png", "ワイスピ", "Wi-Fiマップ"),
]
SHINGO = [
  ("金沢ツアー連携", "11/26に、しんごさん・ちほりさん（金沢で酒蔵ツアー）との3者LINEグループを作成して紹介済み。地方ツアーとの連携先探し×金沢のツアーを広げたい、のマッチング。その後の動きを聞く。"),
  ("あいこさん紹介", "金沢のガイドチーム「あいこさん」へ、しんごさんの知り合いのガイド志望者の件で紹介の段取りを進めた話。"),
  ("AIコンサル第1号", "雑談から始まったのがしんごさん。その後ケンイチさん（民泊＋体験ツアー）などにも広がっている。「最初の事例」として近況を報告すると喜ばれる。"),
  ("ラジオのゲスト打診（案）", "体験ツアーガイドラジオの「法律と資格」回（手配業・広告審査の話）でゲストに来てもらう案がある。場が温まったら軽く振ってみる。"),
]
ORDER = [
  ("序盤", "つあろぐ実演。画面を見せる系は、席が落ち着いた早い時間に。1ゲスト分をスクロールして「録るだけ」を体感してもらう。", "tourlog"),
  ("中盤", "AI作業環境。AI社員の振り分けと夜間バッチ、「合言葉で起動」の運用論はコンサルの入口になる。", "aienv"),
  ("同業者トーク", "レビュー381件・予約の自動押さえ・ゲストページ。数字と「今日の実話」で具体性を出す。", "ops"),
  ("締め", "金沢連携のその後と、ラジオゲスト打診。次の約束が1つできれば十分。", "shingo"),
]
FOOT = "このページはユウキ専用のネタ帳（noindex）。構成はアキバなう #36 ネタ帳と同型。"

# ---------- 部品 ----------
A = lambda u: f'href="{u}" target="_blank" rel="noopener"'
def fig(i, cls="fig"):
    src, cap, url = i
    return f'<a class="{cls}" {A(url)}><img src="{src}" alt="{html.escape(cap)}" loading="lazy"><span class="cap">{cap}</span></a>'
def card(c, with_img=True):
    tags = "".join(f'<span class="tag">{t}</span>' for t in c["tags"])
    when = f'<span class="when">{c["when"]}</span>' if c["when"] else ""
    img = fig(c["img"], "cimg") if with_img and c.get("img") else ""
    lk = f'<div class="links"><a {A(c["link"][1])}>{c["link"][0]}</a></div>' if c.get("link") else ""
    lis = "".join(f"<li>{x}</li>" for x in c["items"])
    return f'<article class="card">{img}<div class="tags">{tags}{when}</div><h3>{c["h"]}</h3><ul>{lis}</ul>{lk}</article>'
def links(s):
    return f'<div class="links">{"".join(f"<a {A(u)}>{t}</a>" for t, u in s["links"])}</div>' if s["links"] else ""
def gear():
    th = lambda i, n, l: (f'<a class="th" {A(l[1])}><img src="{IMG}{i}" alt="{n}" loading="lazy"></a>' if l else f'<span class="th"><img src="{IMG}{i}" alt="{n}" loading="lazy"></span>') if i else '<span class="th none"></span>'
    r = "".join(f'<div class="row">{th(i, n, l)}<span class="k">{n}<small>{u}</small></span><span class="v">{x}{f" <a {A(l[1])}>{l[0]} ↗</a>" if l else ""}</span></div>' for n, u, x, l, i in GEAR)
    return f'<div class="gear"><h3>使っているガジェット／最近買ったもの</h3><div class="rows">{r}</div></div>'
def secwrap(s, body):
    if s["id"] == "aienv": body += gear()
    note = f'<p class="note">{s["note"]}</p>' if s.get("note") else ""
    foot = f'<p class="small">{s["foot"]}</p>' if s.get("foot") else ""
    return f'<section class="sec" id="{s["id"]}"><div class="sec-h"><span class="kicker">{s["kicker"]}</span><h2>{s["title"]}</h2><p>{s["sub"]}</p></div>{body}{note}{links(s)}{foot}</section>'
def works():
    return '<section class="sec" id="works"><div class="sec-h"><span class="kicker">WORKS</span><h2>作ったものカード</h2><p>タップで実物が開く。会話の流れで拾えたら見せる用。</p></div><div class="aigrid">' + "".join(
        f'<a class="aicard" {A(u)}><img src="{i}" alt="{t}" loading="lazy"><span class="b"><span class="t">{t}</span><span class="d">{d}</span></span></a>' for u, i, t, d in WORKS) + "</div></section>"
def rows(lst):
    return '<div class="rows">' + "".join(f'<div class="row"><span class="k">{k}</span><span class="v">{v}</span></div>' for k, v, *_ in lst) + "</div>"
def shingo():
    return f'<section class="sec" id="shingo"><div class="sec-h"><span class="kicker">SHINGO</span><h2>しんごさん絡みの答え合わせ</h2><p>前回からの続きになっている話。近況報告として自然に触れられる。</p></div>{rows(SHINGO)}</section>'
def order():
    return f'<section class="sec" id="order"><div class="sec-h"><span class="kicker">ORDER</span><h2>話す順番メモ</h2></div>{rows(ORDER)}<p class="small">{FOOT}</p></section>'
def chips():
    return "".join(f'<span class="chip">{c}</span>' for c in HERO["chips"])
S = {s["id"]: s for s in SECTIONS}

BASE_CSS = """*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font:15px/1.8 "Zen Kaku Gothic New","Hiragino Sans","Yu Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
img{display:block;max-width:100%}h1,h2,h3,p,ul{margin:0}
.disp{font-family:"Dela Gothic One","Hiragino Sans",sans-serif;font-weight:400}
.sec{display:flex;flex-direction:column;gap:16px}.sec-h{display:flex;flex-direction:column;gap:6px}
.kicker{font:700 12px/1 "JetBrains Mono",ui-monospace,monospace;letter-spacing:.16em}
.sec-h h2{font:400 clamp(22px,3.4vw,32px)/1.25 "Dela Gothic One","Hiragino Sans",sans-serif}
.sec-h p{font-size:13.5px;opacity:.75}
.card{display:flex;flex-direction:column;gap:8px;min-width:0}.card h3{font-size:17px;line-height:1.5}
.card ul{padding-left:1.1em;display:flex;flex-direction:column;gap:3px;font-size:14px}
.card q{quotes:"「" "」"}
.tags{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.tag{font-size:11px;font-weight:700;padding:5px 8px;border-radius:4px;line-height:1}
.when{font:500 11px/1 "JetBrains Mono",monospace;opacity:.7}
.links{display:flex;flex-wrap:wrap;gap:8px}.links a{font-size:13px;font-weight:700;text-decoration:none;padding:8px 12px;border-radius:8px}
.links a::after{content:" ↗";opacity:.6}
.fig,.cimg{display:flex;flex-direction:column;gap:6px;text-decoration:none;color:inherit;min-width:0}
.fig img,.cimg img{width:100%;border-radius:10px;object-fit:cover;object-position:top}
.cap{font-size:12px;line-height:1.5;opacity:.75}
.note{font-size:14px}.small{font-size:12.5px;opacity:.75}
.rows{border-radius:12px}.row{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:12px;padding:11px 16px;font-size:14px}
.row .k{font-weight:700}.row .v{opacity:.8}@media(max-width:560px){.row{grid-template-columns:1fr;gap:2px}}
.aigrid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}@media(max-width:700px){.aigrid{grid-template-columns:1fr 1fr}}
.aicard{border-radius:10px;overflow:hidden;text-decoration:none;color:inherit}.aicard img{width:100%;aspect-ratio:1200/630;object-fit:cover}
.aicard .b{padding:9px 11px;display:block}.aicard .t{font-weight:800;font-size:13.5px;line-height:1.4;display:block}.aicard .d{font-size:11px;opacity:.65;margin-top:3px;display:block}
.chip{display:inline-flex;align-items:center;border-radius:999px;padding:6px 14px;font-size:13px;font-weight:700}
img[src*="hiro-og"]{object-position:left center!important}img[src*="wheel."]{object-fit:contain!important;background:#10131A}
.gear{display:flex;flex-direction:column;gap:10px}.gear h3{font-size:16px}.gear .k small{display:block;font-weight:400;font-size:12.5px;opacity:.7}.gear .v a{font-weight:700;white-space:nowrap}
.gear .row{grid-template-columns:76px minmax(0,1fr) minmax(0,1.5fr);align-items:center}.gear .th{width:76px;height:76px;border-radius:10px;background:#fff;overflow:hidden;display:block;box-shadow:inset 0 0 0 1px rgba(0,0,0,.08)}.gear .th img{width:100%;height:100%;object-fit:contain}.gear .th.none{background:none;box-shadow:none;height:0}
@media(max-width:560px){.gear .row{grid-template-columns:64px minmax(0,1fr);column-gap:12px;row-gap:4px}.gear .th{width:64px;height:64px;grid-row:span 2}.gear .th.none{grid-row:auto;height:0}.gear .row .v{grid-column:2}}
.meta{font:500 12px/1.7 "JetBrains Mono",ui-monospace,monospace;opacity:.75}
"""

def page(v, name, css, body):
    og = f"{B}shingo-neta-designs/og-{v}.jpg"
    return f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="robots" content="noindex,nofollow,noarchive,nosnippet"><meta name="referrer" content="no-referrer">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta property="og:title" content="{TITLE}"><meta property="og:description" content="つあろぐ実演と、直近のAI作業環境の紹介のためのネタまとめ。">
<meta property="og:image" content="{og}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta property="og:url" content="{B}shingo-neta-{v}/">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&family=JetBrains+Mono:wght@500;700&display=swap">
<style>{BASE_CSS}{css}</style></head>
<body class="{v}">{body}</body></html>"""

# ---------- v1 写真ファースト（各節の頭に大きな実物写真の帯）----------
def v1():
    css = """body{background:#F6F4EF;color:#17181D}.wrap{max-width:1080px;margin:0 auto;padding:20px 16px 72px;display:flex;flex-direction:column;gap:64px}
.kicker,.hero em{color:#E0282F}.hero em{font-style:normal}
.hero{display:grid;grid-template-columns:1.05fr 1fr;gap:28px;align-items:center}
.hero h1{font-size:clamp(30px,4.6vw,52px);line-height:1.18}.lamp{display:inline-flex;gap:10px;align-items:center;background:#E0282F;color:#fff;border-radius:10px;padding:10px 16px;font:700 28px/1 "JetBrains Mono",monospace}
.lamp b{font-size:12px;letter-spacing:.2em}.hero .txt{display:flex;flex-direction:column;gap:14px;align-items:flex-start}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{background:#fff;border:1px solid #E2DED5}
.lead{font-size:14px;border-left:3px solid #E0282F;padding-left:12px}
.collage{display:grid;grid-template-columns:1.6fr 1fr;grid-template-rows:1fr 1fr;gap:10px;aspect-ratio:4/3.2}
.collage img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:12px;border:1px solid #E2DED5}.collage a:first-child{grid-row:span 2}
.band{display:grid;grid-template-columns:2fr 1fr 1fr;gap:12px}.band .fig img{aspect-ratio:4/3}.band .fig:first-child img{aspect-ratio:auto;height:100%;max-height:360px}
.card{background:#fff;border:1px solid #E2DED5;border-radius:14px;padding:18px}.tag{background:#FDE8E9;color:#B81B22}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:14px}
.cards .cimg img{aspect-ratio:16/9}
.links a{background:#fff;border:1px solid #E2DED5;color:#1D4FB8}.rows{background:#fff;border:1px solid #E2DED5}.row+.row{border-top:1px solid #E2DED5}
.aicard{background:#fff;border:1px solid #E2DED5}
@media(max-width:760px){.hero{grid-template-columns:1fr}.band{grid-template-columns:1fr 1fr}.band .fig:first-child{grid-column:span 2}}"""
    hero = f"""<header class="hero"><div class="txt"><div class="lamp"><b>TONIGHT</b>19:00</div>
<h1 class="disp">しんごさんと<br>話したい<em>ネタ</em></h1><div class="chips">{chips()}</div><div class="meta">{HERO['meta']}</div><p class="lead">{HERO['lead']}</p></div>
<div class="collage">{''.join(f'<a {A(u)}><img src="{s}" alt="{c}"></a>' for s,c,u in [S['tourlog']['imgs'][0], S['ipad']['imgs'][0], (B+'robles-akiba-day/ogp1.jpg','ゲスト専用ページ',B+'robles-akiba-day/')])}</div></header>"""
    def sec(s):
        band = f'<div class="band">{"".join(fig(i) for i in s["imgs"])}</div>' if s["imgs"] else ""
        return secwrap(s, band + f'<div class="cards">{"".join(card(c) for c in s["cards"])}</div>')
    body = f'<div class="wrap">{hero}{"".join(sec(s) for s in SECTIONS)}{works()}{shingo()}{order()}</div>'
    return css, body

# ---------- v2 左に目次（PCは目次固定・本文は書類のように）----------
def v2():
    css = """body{background:#fff;color:#14273C}.lay{display:grid;grid-template-columns:240px minmax(0,1fr);max-width:1240px;margin:0 auto}
nav{position:sticky;top:0;height:100vh;padding:28px 20px;border-right:1.5px solid #14273C;display:flex;flex-direction:column;gap:18px}
nav .t{font:400 20px/1.3 "Dela Gothic One",sans-serif}nav .time{font:700 34px/1 "JetBrains Mono",monospace;color:#D84A35}
nav ol{list-style:none;padding:0;margin:0;display:flex;flex-direction:column;border-top:1.5px solid #14273C}
nav li a{display:flex;gap:10px;padding:10px 2px;border-bottom:1px dashed #C9D2DC;text-decoration:none;color:#14273C;font-size:13.5px;font-weight:700}
nav li a span{font:700 11px/2 "JetBrains Mono",monospace;color:#D84A35}
main{padding:32px 40px 80px;display:flex;flex-direction:column;gap:56px;min-width:0}
.kicker{color:#D84A35}.hero{display:flex;flex-direction:column;gap:12px;border-bottom:1.5px solid #14273C;padding-bottom:28px}
.hero h1{font-size:clamp(28px,3.6vw,44px);line-height:1.2}.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{border:1.5px solid #14273C}
.lead{font-size:14px;background:#F3F6F9;padding:12px 14px;border-radius:8px}
.media{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.media .fig img{aspect-ratio:4/3;border:1.5px solid #14273C;border-radius:6px}
.card{border:2px solid #14273C;border-radius:10px;padding:0 0 14px;overflow:hidden}.card .tags{background:#14273C;padding:9px 14px}.tag{color:#fff;padding:0}
.card .when{color:#C9D2DC;opacity:1;margin-left:auto}.card h3,.card ul,.card .links{padding:0 16px}.card ul{list-style:none;border-top:1.5px solid #14273C;margin:0 16px;padding:0}
.card li{padding:8px 2px;border-bottom:1px dashed #C9D2DC}.card .cimg{padding:0 16px}.card .cimg img{aspect-ratio:16/8;border:1px solid #C9D2DC;border-radius:6px}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.links a{background:#D84A35;color:#fff}.rows{border:2px solid #14273C;border-radius:10px}.row+.row{border-top:1px dashed #C9D2DC}
.aicard{border:1.5px solid #14273C}
@media(max-width:900px){.lay{grid-template-columns:1fr}nav{position:static;height:auto;border-right:0;border-bottom:1.5px solid #14273C}nav ol{display:none}main{padding:24px 16px 64px}.cards,.media{grid-template-columns:1fr}}"""
    toc = [(s["id"], s["title"]) for s in SECTIONS] + [("works", "作ったものカード"), ("shingo", "しんごさん絡み"), ("order", "話す順番メモ")]
    nav = f'<nav><div class="time">19:00</div><div class="t">しんごさんと<br>話したいネタ</div><ol>' + "".join(
        f'<li><a href="#{i}"><span>{n:02d}</span>{t}</a></li>' for n, (i, t) in enumerate(toc, 1)) + "</ol></nav>"
    hero = f'<header class="hero"><span class="kicker">TONIGHT 19:00 — 2026/12/5</span><h1 class="disp">しんごさんと話したいネタ</h1><div class="chips">{chips()}</div><div class="meta">{HERO["meta"]}</div><p class="lead">{HERO["lead"]}</p></header>'
    def sec(s):
        media = f'<div class="media">{"".join(fig(i) for i in s["imgs"])}</div>' if s["imgs"] else ""
        return secwrap(s, media + f'<div class="cards">{"".join(card(c) for c in s["cards"])}</div>')
    body = f'<div class="lay">{nav}<main>{hero}{"".join(sec(s) for s in SECTIONS)}{works()}{shingo()}{order()}</main></div>'
    return css, body

# ---------- v3 ダークステージ（夜の店で画面を見せる前提・写真大きめ）----------
def v3():
    css = """body{background:#0D0E12;color:#ECEDF2}.wrap{max-width:1160px;margin:0 auto;padding:0 16px 80px;display:flex;flex-direction:column;gap:80px}
.kicker{color:#FFB938}.hero{min-height:88vh;display:flex;flex-direction:column;justify-content:center;gap:18px;position:relative;padding:40px 0}
.hero .bg{position:absolute;inset:0;display:grid;grid-template-columns:repeat(3,1fr);gap:10px;opacity:.16;z-index:0;mask-image:linear-gradient(90deg,transparent 0,#000 70%)}
.hero .bg img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:12px}.hero>*:not(.bg){position:relative;z-index:1}
.hero h1{font-size:clamp(36px,6vw,76px);line-height:1.1}.hero h1 em{color:#FF4D55;font-style:normal}
.time{font:700 clamp(48px,8vw,96px)/1 "JetBrains Mono",monospace;color:#FF4D55}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{background:#1B1D25;border:1px solid #2B2E38}.lead{max-width:640px;font-size:15px}
.stage{display:grid;grid-template-columns:repeat(12,1fr);gap:14px}.stage .fig{grid-column:span 4}.stage .fig:first-child{grid-column:span 12}
.stage .fig:first-child img{max-height:520px}.stage .fig img{border:1px solid #2B2E38}
.card{background:#16181F;border:1px solid #2B2E38;border-radius:14px;padding:18px}.tag{background:#3A181B;color:#FF8A90}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:14px}.cards .cimg img{aspect-ratio:16/9;border:1px solid #2B2E38}
.links a{background:#1A2440;color:#9DBBFF}.rows{background:#16181F;border:1px solid #2B2E38}.row+.row{border-top:1px solid #2B2E38}
.aicard{background:#16181F;border:1px solid #2B2E38}a{color:#9DBBFF}
@media(max-width:760px){.stage .fig{grid-column:span 12}}"""
    bg = "".join(f'<img src="{i[0]}" alt="">' for i in [S["tourlog"]["imgs"][1], S["ipad"]["imgs"][0], S["tourlog"]["imgs"][0]])
    hero = f'<header class="hero"><div class="bg">{bg}</div><span class="kicker">SHINGO TRAVEL 忘年会 — 2026/12/5</span><div class="time">19:00</div><h1 class="disp">しんごさんと<br>話したい<em>ネタ</em></h1><div class="chips">{chips()}</div><div class="meta">{HERO["meta"]}</div><p class="lead">{HERO["lead"]}</p></header>'
    def sec(s):
        st = f'<div class="stage">{"".join(fig(i) for i in s["imgs"])}</div>' if s["imgs"] else ""
        return secwrap(s, st + f'<div class="cards">{"".join(card(c) for c in s["cards"])}</div>')
    body = f'<div class="wrap">{hero}{"".join(sec(s) for s in SECTIONS)}{works()}{shingo()}{order()}</div>'
    return css, body

# ---------- v4 ベントー（大小のタイルを敷き詰め・写真タイルと文字タイルが混ざる）----------
def v4():
    css = """body{background:#EEF0F4;color:#15161C}.wrap{max-width:1200px;margin:0 auto;padding:20px 14px 72px;display:flex;flex-direction:column;gap:44px}
.kicker{color:#1D6FE0}.bento{display:grid;grid-template-columns:repeat(4,1fr);grid-auto-flow:dense;gap:12px}
.tile{background:#fff;border-radius:18px;padding:18px;min-width:0;overflow:hidden;display:flex;flex-direction:column;gap:10px}
.w2{grid-column:span 2}.w4{grid-column:span 4}.h2{grid-row:span 2}
.tile.pic{padding:0;position:relative}.tile.pic img{width:100%;height:100%;object-fit:cover;object-position:center top;border-radius:0;min-height:200px}
.tile.pic .cap{position:absolute;left:10px;bottom:10px;right:10px;background:rgba(255,255,255,.94);padding:6px 10px;border-radius:8px;opacity:1;font-weight:700}
.tile.pic a{display:block;height:100%}.hero-t{background:#15161C;color:#fff}.hero-t h1{font-size:clamp(28px,3.4vw,42px);line-height:1.2}
.hero-t .time{font:700 44px/1 "JetBrains Mono",monospace;color:#FF4D55}.hero-t .chip{background:#2A2C35}.chips{display:flex;flex-wrap:wrap;gap:6px}
.tag{background:#E6EFFD;color:#1D6FE0}.card .cimg img{aspect-ratio:16/9}
.links a{background:#E6EFFD;color:#1D6FE0}.rows{background:#fff}.row+.row{border-top:1px solid #DFE1E8}.aicard{background:#fff}
@media(max-width:820px){.bento{grid-template-columns:1fr 1fr}.w4,.w2{grid-column:span 2}.h2{grid-row:auto}}"""
    def pic(i, cls=""):
        return f'<div class="tile pic {cls}"><a {A(i[2])}><img src="{i[0]}" alt="{i[1]}" loading="lazy"><span class="cap">{i[1]}</span></a></div>'
    def tcard(c, cls="w2"):
        return f'<div class="tile {cls}">{card(c, with_img=False)}</div>'
    head = f'<div class="tile w2 h2 hero-t"><div class="time">19:00</div><h1 class="disp">しんごさんと<br>話したいネタ</h1><div class="chips">{chips()}</div><div class="meta">{HERO["meta"]}</div><p style="font-size:14px">{HERO["lead"]}</p></div>'
    t, ip, op = S["tourlog"], S["ipad"], S["ops"]
    def h(s): return f'<div class="sec-h"><span class="kicker">{s["kicker"]}</span><h2>{s["title"]}</h2><p>{s["sub"]}</p></div>'
    top = f'<div class="bento">{head}{pic(t["imgs"][0], "w2")}{pic(op["cards"][2]["img"], "w2")}</div>'
    tl = f'<section class="sec" id="tourlog">{h(t)}<div class="bento">{pic(t["imgs"][1], "h2")}{tcard(t["cards"][0])}{pic(t["imgs"][2])}<div class="tile w2"><p class="note">{t["note"]}</p>{links(t)}<p class="small">{t["foot"]}</p></div>{pic(t["imgs"][0])}</div></section>'
    ai = S["aienv"]
    ae = f'<section class="sec" id="aienv">{h(ai)}<div class="bento">{tcard(ai["cards"][0])}{tcard(ai["cards"][1], "")}{tcard(ai["cards"][2], "")}<div class="tile w4">{gear()}</div></div></section>'
    ipd = f'<section class="sec" id="ipad">{h(ip)}<div class="bento">{pic(ip["imgs"][0], "w4")}{tcard(ip["cards"][0])}{pic(ip["imgs"][1], "h2")}{pic(ip["imgs"][2])}<div class="tile w2">{links(ip)}</div></div></section>'
    ops = f'<section class="sec" id="ops">{h(op)}<div class="bento">' + "".join(pic(c["img"]) + tcard(c, "") for c in op["cards"]) + f'<div class="tile w4">{links(op)}</div></div></section>'
    body = f'<div class="wrap">{top}{tl}{ae}{ipd}{ops}{works()}{shingo()}{order()}</div>'
    return css, body

# ---------- v5 カンペ・タイムライン（話す順番に沿って縦1本の線にぶら下げる）----------
def v5():
    css = """body{background:#FFFDF8;color:#1A1A1A}.wrap{max-width:900px;margin:0 auto;padding:24px 16px 80px}
.kicker{color:#E0282F}.hero{display:flex;flex-direction:column;gap:12px;padding-bottom:28px}.hero h1{font-size:clamp(30px,4.4vw,48px);line-height:1.2}
.chips{display:flex;flex-wrap:wrap;gap:8px}.chip{background:#FFF3D6;color:#8A5A00}.lead{font-size:14.5px}
.hero .strip{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:8px}.hero .strip img{aspect-ratio:4/3;object-fit:cover;object-position:top;border-radius:8px;border:1px solid #EAE3D2}
.tl{position:relative;padding-left:118px;display:flex;flex-direction:column;gap:56px}
.tl::before{content:"";position:absolute;left:84px;top:6px;bottom:0;width:2px;background:#1A1A1A}
.step{position:relative}.step>.at{position:absolute;left:-118px;top:2px;width:72px;text-align:right;font:700 13px/1.3 "Zen Kaku Gothic New",sans-serif}
.step>.at small{display:block;font:500 11px/1.4 "JetBrains Mono",monospace;opacity:.6}
.step::before{content:"";position:absolute;left:-41px;top:6px;width:14px;height:14px;border-radius:50%;background:#E0282F;box-shadow:0 0 0 4px #FFFDF8}
.say{background:#FFF3D6;border-radius:10px;padding:10px 14px;font-size:14px;font-weight:500}
.card{border-top:2px solid #1A1A1A;padding-top:12px}.tag{background:#1A1A1A;color:#fff}.cards{display:flex;flex-direction:column;gap:28px}
.card .cimg{flex-direction:row;gap:12px;align-items:flex-start}.card .cimg img{width:180px;aspect-ratio:16/10;flex:none}
.pics{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.pics .fig img{aspect-ratio:4/3;border:1px solid #EAE3D2}
.links a{background:#1A1A1A;color:#fff}.rows{border:1px solid #EAE3D2;background:#fff}.row+.row{border-top:1px solid #EAE3D2}
.aicard{border:1px solid #EAE3D2;background:#fff}#works,#order{margin-top:64px}
@media(max-width:640px){.tl{padding-left:28px}.tl::before{left:6px}.step::before{left:-27px}.step>.at{position:static;text-align:left;width:auto;margin-bottom:6px}.pics{grid-template-columns:1fr 1fr}.card .cimg{flex-direction:column}.card .cimg img{width:100%}}"""
    strip = "".join(f'<img src="{i[0]}" alt="{i[1]}">' for i in [S["tourlog"]["imgs"][1], S["ipad"]["imgs"][0], (B+"robles-akiba-day/ogp1.jpg", "ゲスト専用ページ", "")])
    hero = f'<header class="hero"><span class="kicker">TONIGHT 19:00 — 話す順に並べたカンペ</span><h1 class="disp">しんごさんと<br>話したいネタ</h1><div class="chips">{chips()}</div><div class="meta">{HERO["meta"]}</div><p class="lead">{HERO["lead"]}</p><div class="strip">{strip}</div></header>'
    def sec(s):
        pics = f'<div class="pics">{"".join(fig(i) for i in s["imgs"])}</div>' if s["imgs"] else ""
        return secwrap(s, pics + f'<div class="cards">{"".join(card(c) for c in s["cards"])}</div>')
    plan = [("序盤", "19:00頃", ["tourlog"]), ("中盤", "", ["aienv", "ipad"]), ("同業者トーク", "", ["ops"]), ("締め", "", ["shingo"])]
    say = {k: v for k, v, _ in ORDER}
    steps = ""
    for k, t, ids in plan:
        inner = "".join(shingo() if i == "shingo" else sec(S[i]) for i in ids)
        steps += f'<div class="step"><div class="at">{k}<small>{t}</small></div><div style="display:flex;flex-direction:column;gap:20px"><p class="say">{say[k]}</p>{inner}</div></div>'
    body = f'<div class="wrap">{hero}<div class="tl">{steps}</div>{works()}{order()}</div>'
    return css, body

VARIANTS = [
  ("v1", "写真ファースト", "各節の頭に実物スクショの大きな帯。ヒーローは3枚コラージュ。明るい紙色", v1),
  ("v2", "左目次＋カルテ", "PCは左に目次が固定。紺の罫線カードで書類のように読む。現行つあろぐ節の延長", v2),
  ("v3", "ダークステージ", "黒地で写真を大きく。夜の店でスマホを見せる前提。19:00を特大表示", v3),
  ("v4", "ベントー", "大小のタイルを敷き詰め、写真タイルと文字タイルが混ざる。一番画像が多く見える", v4),
  ("v5", "カンペ・タイムライン", "「話す順番」を縦の線にして、序盤→締めの順に各ネタをぶら下げる", v5),
]

def board():
    cards = "".join(f'''<article class="c"><a href="../shingo-neta-{v}/" target="_blank" rel="noopener"><img src="og-{v}.jpg" alt="{n} のOGP"></a>
<div class="b"><div class="n"><b>{i}</b>{n}<span style="margin-left:auto;font-size:11px;background:#FDE8E9;color:#B81B22;padding:4px 8px;border-radius:4px">ガジェット一覧（画像つき）</span></div><p>{d}</p><div class="sh"><a href="../shingo-neta-{v}/" target="_blank" rel="noopener"><img src="shot-{v}.jpg" alt="{n} PC"></a><a href="../shingo-neta-{v}/" target="_blank" rel="noopener"><img src="shot-{v}-sp.jpg" alt="{n} スマホ"></a></div>
<a class="go" href="../shingo-neta-{v}/" target="_blank" rel="noopener">案{i}を開く ↗</a></div></article>''' for i, (v, n, d, _) in enumerate(VARIANTS, 1))
    return f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow,noarchive,nosnippet"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>しんごさんネタ帳 デザイン5案</title><meta property="og:title" content="しんごさんネタ帳 デザイン5案"><meta property="og:image" content="{B}shingo-neta-designs/og-v1.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Kaku+Gothic+New:wght@400;700&display=swap">
<style>*{{box-sizing:border-box}}body{{margin:0;background:#F4F5F9;color:#15161C;font:15px/1.7 "Zen Kaku Gothic New","Hiragino Sans",sans-serif}}
.w{{max-width:1240px;margin:0 auto;padding:32px 16px 64px;display:flex;flex-direction:column;gap:24px}}h1{{margin:0;font:400 clamp(24px,3vw,34px)/1.3 "Dela Gothic One",sans-serif}}
.lead{{margin:0;color:#5A5E6B;font-size:14px}}.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,370px),1fr));gap:18px}}
.c{{background:#fff;border:1px solid #DFE1E8;border-radius:14px;overflow:hidden;display:flex;flex-direction:column}}.c>a img{{width:100%;aspect-ratio:1200/630;object-fit:cover;display:block;border-bottom:1px solid #DFE1E8}}
.b{{padding:14px 16px 16px;display:flex;flex-direction:column;gap:10px;flex:1}}.n{{display:flex;align-items:center;gap:10px;font-weight:700;font-size:17px}}.n b{{background:#E0282F;color:#fff;border-radius:50%;width:30px;height:30px;display:grid;place-items:center;font-size:15px}}
.b p{{margin:0;font-size:13.5px;color:#5A5E6B}}.sh{{display:grid;grid-template-columns:3fr 1fr;gap:8px;align-items:start}}.sh img{{width:100%;display:block;border:1px solid #DFE1E8;border-radius:6px;aspect-ratio:3/4;object-fit:cover;object-position:top}}.sh a:first-child img{{aspect-ratio:auto;height:100%;max-height:300px}}
.go{{margin-top:auto;text-align:center;background:#15161C;color:#fff;text-decoration:none;font-weight:700;padding:10px;border-radius:8px}}</style></head>
<body><div class="w"><h1>しんごさんネタ帳 デザイン5案</h1><p class="lead"><b>12/5更新：5案とも「AI作業環境」節にガジェット一覧（商品画像＋公式リンクつき）を追加済み。</b>上の画像がその案のOGP（LINE等で貼った時のカード）、下がPCとスマホの実画面。気に入った番号を返してください。中身（事実・文面）は5案とも同じで、本番ページは選んでから差し替えます。</p><div class="g">{cards}</div></div></body></html>"""

if __name__ == "__main__":
    for v, n, d, f in VARIANTS:
        css, body = f()
        out = ROOT / f"shingo-neta-{v}" / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(v, n, css, body))
    (ROOT / "shingo-neta-designs" / "index.html").write_text(board())
    print("ok")
