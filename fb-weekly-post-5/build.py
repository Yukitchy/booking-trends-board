#!/usr/bin/env python3
import html, json, os
HERE=os.path.dirname(os.path.abspath(__file__))
LINK="👇 各回のリンクはコメント欄にまとめました。コメント欄からチェックお願いします！"
eps=[
 ("🎙","体験ツアーガイドラジオ #154","大学生ガイドがインスタ8ヶ月でフォロワー3万人超｜京都を一人で回す集客術"),
 ("🏠","みんらじ #161","Kenさん前編"),
 ("🍜","厚木トーク #113","セブ島20日間出張のリアルと、ジョリビー愛"),
]
def comment_all(head):
    lines=[head,""]
    for e,s,t in eps:
        lines += [f"{e} {s}　{t}","Spotify はこちら {{spotify_url}}","読み物版はこちら {{bunko_url}}",""]
    return "\n".join(lines).strip()
plans=[
 dict(n=1,name="編集後記型",tag="週の手触りを文章で残す・コメント1本に全リンク",
  body="今週のラジオ、京都と民泊とセブ島を行ったり来たりした1週間でした🎙\n\n京都の大学生ガイドYumaさんは、インスタを始めて8ヶ月でフォロワー3万人超。集客から案内まで一人で回すやり方を聞いて、投稿を「宣伝」じゃなく「記録」にすることの強さを改めて感じました。みんらじはKenさんを迎えた前編、厚木トークはセブ島20日間出張のリアルとジョリビー愛です。\n\n画像に今週の3本をまとめました。気になる回からどうぞ。\n\n"+LINK,
  comments=[comment_all("今週の3本はこちらです🎙")]),
 dict(n=2,name="問いかけ型",tag="最初の一文で止める・コメントは回ごとに3本",
  body="フォロワー3万人って、大学生ガイドが一人で作れる数字だと思いますか？\n\n今週の体験ツアーガイドラジオは、京都でそれをやっているYumaさんとの回でした。みんらじではKenさんとの前編が始まり、厚木トークではセブ島20日間出張の話とジョリビー愛をたっぷり。ジャンルはバラバラでも、現場で動いている人の話はどれも濃かったです。\n\n今週のラインナップは画像のとおりです。\n\n"+LINK,
  comments=[f"{e} {s}\n{t}\nSpotify はこちら {{{{spotify_url}}}}\n読み物版はこちら {{{{bunko_url}}}}" for e,s,t in eps]),
 dict(n=3,name="一文ハイライト型",tag="本文は最短・画像が主役・コメント冒頭に案内文",
  body="今週は、京都の大学生ガイドYumaさんの集客術、Kenさんとのみんらじ前編、セブ島20日間出張とジョリビー愛の厚木トーク。現場の話が3本そろった1週間でした🎙\n\n"+LINK,
  comments=[comment_all("聴きたい回を選んでください👇 Spotifyと読み物版、両方あります。")]),
 dict(n=4,name="来週予告つき型",tag="今週の山場＋来週の楽しみを文章で・コメントに来週分も一言",
  body="今週いちばん刺さったのは、京都の大学生ガイドYumaさんの「投稿は宣伝じゃなく記録」という考え方でした。みんらじのKenさん前編も始まり、厚木トークはセブ島出張のリアルで締め。来週はYumaさん後編にKenさん後編と、続きが2本待っています。\n\n今週の3本は画像にまとめました。\n\n"+LINK,
  comments=[comment_all("今週の3本はこちらです🎙")+"\n\n来週は火曜に素人AI、水曜にメンタルよわよわ、木曜に体験ツアーガイド後編、金曜にみんらじ後編、土曜に厚木トークの順で出ます。"]),
 dict(n=5,name="おすすめ案内型",tag="こんな人に、を文章で案内・コメントに一言添え",
  body="集客に悩んでいるガイドさんには今週のYumaさんの回を、民泊の現場の話が好きな人にはKenさんとのみんらじ前編を、海外出張やセブ島に興味がある人には厚木トークを。\n\n今週の3本は、どれも「現場でやってきた人」の話でした。画像にラインナップをまとめたので、気になるものから聴いてみてください🎙\n\n"+LINK,
  comments=["集客のヒントがほしい人へ👇\n🎙 体験ツアーガイドラジオ #154\nSpotify はこちら {{spotify_url}}\n読み物版はこちら {{bunko_url}}",
            "民泊の現場の話が好きな人へ👇\n🏠 みんらじ #161 Kenさん前編\nSpotify はこちら {{spotify_url}}\n読み物版はこちら {{bunko_url}}",
            "海外出張・セブ島に興味がある人へ👇\n🍜 厚木トーク #113\nSpotify はこちら {{spotify_url}}\n読み物版はこちら {{bunko_url}}"]),
]
def esc(s): return html.escape(s).replace("\n","<br>")
cards=""
for p in plans:
    coms="".join(f'<div class="comment"><div class="avatar small">市</div><div class="bubble"><b>市原 佑樹</b><p>{esc(c)}</p></div></div>' for c in p["comments"])
    copytext=p["body"]+"\n\n--- コメント欄 ---\n\n"+"\n\n".join(p["comments"])
    cards+=f"""
<section class="plan" id="plan{p['n']}">
 <div class="planhead"><span class="num">{p['n']}</span><div><h2>案{p['n']}　{p['name']}</h2><p>{p['tag']}</p></div></div>
 <div class="fb">
  <div class="fbhead"><div class="avatar">市</div><div><b>市原 佑樹</b><span>12月20日 8:00 · 🌐</span></div></div>
  <div class="body">{esc(p['body'])}</div>
  <img class="lineup" src="lineup.png" alt="今週のラインナップ画像（12/13〜12/19公開分3本）">
  <div class="actions"><span>👍 いいね！</span><span>💬 コメントする</span><span>↗ シェア</span></div>
  <div class="comments"><div class="clabel">コメント欄（{len(p['comments'])}本）</div>{coms}</div>
 </div>
 <button class="copy" onclick="cp('t{p['n']}',this)">投稿文＋コメント文をコピー</button>
 <pre id="t{p['n']}" hidden>{html.escape(copytext)}</pre>
</section>"""
doc=f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FB週刊投稿＋コメント 5案</title>
<meta property="og:title" content="FB週刊投稿＋コメント 5案">
<meta property="og:description" content="本文は週のハイライト、ラインナップは画像、リンクはコメント欄。投稿とコメントの組み合わせ5案。">
<meta property="og:image" content="https://yukitchy.github.io/booking-trends-board/fb-weekly-post-5/og.jpg">
<meta property="og:url" content="https://yukitchy.github.io/booking-trends-board/fb-weekly-post-5/">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><rect width='100' height='100' rx='20' fill='%231877F2'/><text x='50' y='72' font-size='62' text-anchor='middle' fill='white' font-family='sans-serif' font-weight='bold'>f</text></svg>">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#F0F2F5;color:#1c1e21;font-family:-apple-system,'Hiragino Sans','Noto Sans JP',sans-serif}}
header{{background:#141414;color:#fff;padding:28px 20px 22px}}header .k{{color:#ff5a4e;font-weight:800;letter-spacing:.12em;font-size:12px}}
header h1{{margin:6px 0 8px;font-size:clamp(22px,5vw,34px);line-height:1.2}}header p{{margin:0;color:#c9c4b8;font-size:14px;line-height:1.7;max-width:760px}}
.rule{{width:64px;height:5px;background:#D63A2F;margin:14px 0 0}}
main{{max-width:1180px;margin:0 auto;padding:22px 14px 60px;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));gap:26px;align-items:start}}
.planhead{{display:flex;gap:12px;align-items:center;margin:0 2px 10px}}.num{{width:38px;height:38px;border-radius:50%;background:#1877F2;color:#fff;font-weight:800;display:grid;place-items:center;font-size:19px;flex:none}}
.planhead h2{{margin:0;font-size:19px}}.planhead p{{margin:2px 0 0;color:#606770;font-size:13px}}
.fb{{background:#fff;border-radius:12px;box-shadow:0 1px 3px rgba(0,0,0,.18);overflow:hidden}}
.fbhead{{display:flex;gap:10px;align-items:center;padding:14px 16px 8px}}.fbhead b{{display:block;font-size:15px}}.fbhead span{{color:#606770;font-size:13px}}
.avatar{{width:42px;height:42px;border-radius:50%;background:#1877F2;color:#fff;display:grid;place-items:center;font-weight:800;flex:none}}
.avatar.small{{width:32px;height:32px;font-size:13px}}
.body{{padding:4px 16px 14px;font-size:15.5px;line-height:1.75}}
.lineup{{display:block;width:100%;height:auto;border-top:1px solid #e4e6eb;border-bottom:1px solid #e4e6eb}}
.actions{{display:flex;justify-content:space-around;padding:10px 8px;color:#606770;font-size:14px;font-weight:600;border-bottom:1px solid #e4e6eb}}
.comments{{padding:12px 14px 16px;background:#fff}}.clabel{{font-size:12px;font-weight:800;color:#606770;letter-spacing:.06em;margin-bottom:10px}}
.comment{{display:flex;gap:8px;margin-bottom:10px}}.bubble{{background:#F0F2F5;border-radius:16px;padding:9px 13px;font-size:13.5px;line-height:1.65;min-width:0;overflow-wrap:anywhere}}
.bubble b{{font-size:13px}}.bubble p{{margin:2px 0 0}}
.copy{{margin-top:12px;width:100%;padding:13px;border:0;border-radius:10px;background:#141414;color:#fff;font-size:15px;font-weight:800;cursor:pointer}}
.copy:active{{transform:scale(.99)}}
footer{{max-width:1180px;margin:0 auto;padding:0 16px 44px;color:#606770;font-size:13px;line-height:1.8}}
</style></head><body>
<header><div class="k">FACEBOOK WEEKLY</div><h1>FB週刊投稿＋コメント 5案</h1>
<p>本文はその週のハイライトを文章で。何をアップしたかは画像に入っているので、本文に箇条書きは置かない。リンクはコメント欄に入れ、投稿の一番下で「コメント欄からチェックお願いします」と案内する。見本は12月20日（日）朝投稿、今週分3本（体験#154・みんらじ#161・厚木#113）。実投稿はしていない。</p><div class="rule"></div></header>
<main>{cards}</main>
<footer>リンクの {{spotify_url}} / {{bunko_url}} は公開後に実リンクへ差し替わる前提のプレースホルダ。案の違いは本文の型（編集後記／問いかけ／一文／来週予告／おすすめ案内）と、コメントの分け方（1本まとめ／回ごと）の組み合わせ。</footer>
<script>
function cp(id,btn){{var t=document.getElementById(id).textContent;navigator.clipboard.writeText(t).then(function(){{btn.textContent='コピーしました';setTimeout(function(){{btn.textContent='投稿文＋コメント文をコピー'}},1600)}})}}
</script></body></html>"""
open(os.path.join(HERE,"index.html"),"w",encoding="utf-8").write(doc)
print("index.html",len(doc),"plans",len(plans))
