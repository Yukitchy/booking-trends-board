#!/usr/bin/env python3
"""FB週刊ラインナップ画像テンプレ。lineup.jsonを書き換えて再実行するだけ。"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 1080, 1350
PAPER, INK, RED, MUTED, CARD, LINE = "#F7F3EA", "#1A1A1A", "#D63A2F", "#7A7264", "#FFFFFF", "#E4DCCB"

def font(path, size): return ImageFont.truetype(path, size)
def wrap(draw, text, f, maxw):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch
        else: cur += ch
    if cur: lines.append(cur)
    return lines[:2]

def main():
    data = json.load(open(os.path.join(HERE, "lineup.json"), encoding="utf-8"))
    eps = data["episodes"][:6]
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=RED)
    d.text((64, 56), "YUUKI PODCAST WEEKLY", font=font(BOLD, 30), fill=RED)
    d.text((64, 98), "今週のラインナップ", font=font(BOLD, 76), fill=INK)
    d.text((64, 192), data["week_label"] + " 公開分", font=font(REG, 36), fill=MUTED)
    d.rectangle([64, 252, 220, 264], fill=RED)
    top, bottom = 296, 1210
    gap = 18
    ch = (bottom - top - gap * (len(eps) - 1)) // max(len(eps), 1)
    y = top
    for ep in eps:
        d.rounded_rectangle([64, y, W - 64, y + ch], radius=24, fill=CARD, outline=LINE, width=2)
        # date block
        d.rounded_rectangle([88, y + 22, 228, y + ch - 22], radius=18, fill=INK)
        db = font(BOLD, 40); dw = d.textlength(ep["date"], font=db)
        d.text((158 - dw / 2, y + ch / 2 - 52), ep["date"], font=db, fill="#FFFFFF")
        dow = font(BOLD, 30); ww = d.textlength(ep["dow"], font=dow)
        d.text((158 - ww / 2, y + ch / 2 + 4), ep["dow"], font=dow, fill="#FFC9C2")
        d.text((260, y + 24), ep["show"], font=font(BOLD, 30), fill=RED)
        tf = font(BOLD, 37)
        for i, ln in enumerate(wrap(d, ep["title"], tf, W - 64 - 260 - 28)):
            d.text((260, y + 66 + i * 47), ln, font=tf, fill=INK)
        y += ch + gap
    d.text((64, 1248), "▶ 各回のリンクはコメント欄へ", font=font(BOLD, 38), fill=INK)
    d.text((64, 1302), "Spotifyで配信中", font=font(REG, 30), fill=MUTED)
    out = os.path.join(HERE, "lineup.png"); img.save(out)
    img.convert("RGB").resize((1200, 630), Image.LANCZOS).save(os.path.join(HERE, "og.jpg"), quality=88)
    print(out, img.size)

if __name__ == "__main__": main()
