#!/usr/bin/env python3
"""ラジオSNSテンプレ生成（X=案2 3行要約カード／FB週刊=案3 一文ハイライト型）。

episodes.json と shows.json を読んで out/ に出す。実投稿はしない。
- out/x-<show>-<ep>.txt      Xメインポスト（Spotifyリンクのみ）
- out/x-<show>-<ep>-reply.txt X返信ポスト（メインポストへぶら下げ、bunko読み物版リンクのみ）
- out/x-card-<show>-<ep>.png X添付の3行要約カード（1200x675、左赤バー）
- out/fb-weekly.txt          FB週刊まとめ本文（案3：一文ハイライト＋最下部にコメント案内。箇条書きなし）
- out/fb-comments.txt        FBコメント欄へ1回ずつ貼るリンク文面（回ごとに1コメント）
FBコメントのOGP仕様：1コメントにつきリンクプレビューは1つで、最初のリンクが採用される。
そのため各コメントは必ず Spotify リンクを先、読み物版を後に置く（Spotifyのサムネイル優先）。
全回を1コメントにまとめると先頭回のSpotifyしかプレビューにならないので、回ごとに分ける。
XのOGP仕様：1ポストにつきリンクカードは1つ。メインにSpotifyとbunkoを両方入れると
片方しかカードにならないため、メイン＝Spotifyのみ、返信＝bunkoのみに分離する。
どちらにも画像を添付しない（画像添付するとリンクカードが出ない）。3行カードPNGは素材として生成するだけ。
リンクが空欄の回は {{spotify_url}} のまま残るので、投稿前に未確定に気づける。
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
PAPER, INK, RED, MUTED, LINE = "#F7F3EA", "#1A1A1A", "#D63A2F", "#7A7264", "#E4DCCB"

def font(p, s): return ImageFont.truetype(p, s)
def load(name): return json.load(open(os.path.join(HERE, name), encoding="utf-8"))

def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def x_text(show, ep):
    # メインポスト：Spotifyリンクのみ（SpotifyのOGPカードを出す）。bunkoは入れない。
    lines = [f"🎙 {show['name']} #{ep['ep']} 公開"]
    if ep.get("guest"): lines.append(ep["guest"])
    lines.append(f"Spotify はこちら {ep.get('spotify_url') or '{{spotify_url}}'}")
    lines.append("読み物版は返信に貼ります👇")
    lines.append(f"#{show['tag']}")
    body = "\n".join(lines) + "\n"
    assert "読み物版はこちら" not in body
    return body

def x_reply_text(show, ep):
    # 返信ポスト：bunko読み物版リンクのみ（bunkoのOGPカードを出す）。Spotifyは入れない。
    body = f"読み物版はこちら {ep.get('bunko_url') or '{{bunko_url}}'}\n"
    assert "Spotify" not in body
    return body

def x_card(show, ep, path):
    W, H = 1200, 675
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 16], fill=show["color"])          # 番組色帯
    d.text((72, 52), f"{show['name']} #{ep['ep']}", font=font(BOLD, 44), fill=INK)
    d.text((72, 116), f"{ep['date']} 公開", font=font(REG, 32), fill=MUTED)
    # タイトル（最大2行）
    y = 176
    for ln in wrap(d, ep["title"], font(BOLD, 40), W - 144)[:2]:
        d.text((72, y), ln, font=font(BOLD, 40), fill=INK); y += 56
    # 3行でいうと（左赤バー）
    top = max(y + 28, 330)
    d.rectangle([72, top, 84, H - 64], fill=RED)
    d.text((112, top), "3行でいうと", font=font(BOLD, 30), fill=RED)
    y = top + 52
    for ln in ep["sum3"][:3]:
        for wln in wrap(d, ln, font(BOLD, 37), W - 112 - 72)[:2]:
            d.text((112, y), wln, font=font(BOLD, 37), fill=INK); y += 52
    img.save(path)
    return path

FB_LINK_LINE = "👇 各回のリンクはコメント欄にまとめました。コメント欄からチェックお願いします！"

def fb_weekly(shows, data):
    # 案3「一文ハイライト型」：本文は週のハイライトを文章で短く。
    # 何をアップしたかはラインナップ画像に入るので箇条書きは置かない。
    highlight = data.get("fb_highlight") or f"今週のラジオ{len(data['episodes'])}本、現場の話がそろった1週間でした🎙"
    return highlight.rstrip() + "\n\n" + FB_LINK_LINE + "\n"

def fb_comments(shows, data):
    # 回ごとに1コメント。各コメントの最初のリンク＝Spotifyに固定し、
    # OGPプレビュー（1コメント1つ）がSpotifyのサムネイルになるようにする。
    blocks = []
    for i, ep in enumerate(data["episodes"]):
        s = shows[ep["show"]]
        lines = []
        if i == 0:
            lines += ["聴きたい回を選んでください👇 Spotifyと読み物版、両方あります。", ""]
        lines += [
            f"{s['emoji']} {s['name']} #{ep['ep']} {ep['title']}",
            f"Spotify はこちら {ep.get('spotify_url') or '{{spotify_url}}'}",
            f"読み物版はこちら {ep.get('bunko_url') or '{{bunko_url}}'}",
        ]
        block = "\n".join(lines)
        assert block.index("Spotify はこちら") < block.index("読み物版はこちら")
        blocks.append(block)
    return "\n\n---\n\n".join(blocks) + "\n"

def main():
    shows = load("shows.json")["shows"]
    data = load("episodes.json")
    os.makedirs(OUT, exist_ok=True)
    made = []
    for ep in data["episodes"]:
        s = shows[ep["show"]]
        t = os.path.join(OUT, f"x-{ep['show']}-{ep['ep']}.txt")
        open(t, "w", encoding="utf-8").write(x_text(s, ep)); made.append(t)
        r = os.path.join(OUT, f"x-{ep['show']}-{ep['ep']}-reply.txt")
        open(r, "w", encoding="utf-8").write(x_reply_text(s, ep)); made.append(r)
        c = os.path.join(OUT, f"x-card-{ep['show']}-{ep['ep']}.png")
        x_card(s, ep, c); made.append(c)
    for name, body in [("fb-weekly.txt", fb_weekly(shows, data)),
                       ("fb-comments.txt", fb_comments(shows, data))]:
        p = os.path.join(OUT, name)
        open(p, "w", encoding="utf-8").write(body); made.append(p)
    # og.jpg は先頭回のカードから
    first = data["episodes"][0]
    Image.open(os.path.join(OUT, f"x-card-{first['show']}-{first['ep']}.png")) \
        .convert("RGB").resize((1200, 630), Image.LANCZOS) \
        .save(os.path.join(HERE, "og.jpg"), quality=88)
    for m in made: print(m)

if __name__ == "__main__":
    main()
