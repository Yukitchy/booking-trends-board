#!/usr/bin/env python3
"""ラジオSNSテンプレ生成（X=案2 3行要約カード／FB=案4 番組別カラー＋曜日固定）。

episodes.json と shows.json を読んで out/ に出す。実投稿はしない。
- out/x-<show>-<ep>.txt      X投稿文（1話ごと、公開当日朝）
- out/x-card-<show>-<ep>.png X添付の3行要約カード（1200x675、左赤バー）
- out/fb-weekly.txt          FB週刊まとめ本文（日曜20:00、番組別セクション＋来週予告）
- out/fb-comments.txt        FBコメント欄へ1回ずつ貼るリンク文面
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
    lines = [f"🎙 {show['name']} #{ep['ep']} 公開"]
    if ep.get("guest"): lines.append(ep["guest"])
    lines.append(f"Spotify はこちら {ep.get('spotify_url') or '{{spotify_url}}'}")
    lines.append(f"読み物版はこちら {ep.get('bunko_url') or '{{bunko_url}}'}")
    lines.append(f"#{show['tag']}")
    return "\n".join(lines) + "\n"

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

def fb_weekly(shows, data):
    eps = data["episodes"]
    out = [f"今週アップしたラジオ{len(eps)}本です🎙（{data['week_label']}）", ""]
    for ep in eps:
        s = shows[ep["show"]]
        out.append(f"{s['emoji']} {s['name']}（{s['weekday']}曜）")
        out.append(f"#{ep['ep']} {ep['title']}")
        if ep.get("guest"): out.append(ep["guest"])
        out.append("")
    out.append("各回のリンクはコメント欄にまとめました。")
    if data.get("next_week"):
        out.append("")
        out.append("来週予告")
        for ep in data["next_week"]:
            s = shows[ep["show"]]
            out.append(f"{s['emoji']} {ep['date']} {s['short']} #{ep['ep']} {ep['title']}")
    return "\n".join(out) + "\n"

def fb_comments(shows, data):
    blocks = []
    for ep in data["episodes"]:
        s = shows[ep["show"]]
        blocks.append("\n".join([
            f"{s['emoji']} {s['name']} #{ep['ep']} {ep['title']}",
            f"Spotify はこちら {ep.get('spotify_url') or '{{spotify_url}}'}",
            f"読み物版はこちら {ep.get('bunko_url') or '{{bunko_url}}'}",
        ]))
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
