#!/usr/bin/env python3
"""FB週刊ラインナップ画像テンプレ（案1 左サムネ列リストで確定 2026-12-12）。

使い方: lineup.json をその週分に書き換えて `python3 make_lineup.py`。
- episodes は最大7回（毎日1本編成でも1枚に収まる）。各回に date/dow/show/title/thumb/color。
- thumb は thumbs/<thumb>.png（番組カバー）。無い番組は色ブロックで代用される。
- 生成物は lineup.png（1080x1350）。FBへこの1枚を投稿し、各回リンクはコメント欄へ。
"""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 1080, 1350
PAPER, INK, RED, MUTED, CARD, LINE = "#F7F3EA", "#1A1A1A", "#D63A2F", "#7A7264", "#FFFFFF", "#E4DCCB"


def F(size, bold=True):
    return ImageFont.truetype(BOLD if bold else REG, size)


def thumb_img(name, size, color):
    path = os.path.join(HERE, "thumbs", str(name) + ".png")
    if name and os.path.exists(path):
        im = Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)
        return im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
    return Image.new("RGB", (size, size), color)


def paste_round(img, th, x, y, radius=18):
    mask = Image.new("L", th.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, th.size[0], th.size[1]], radius=radius, fill=255)
    img.paste(th, (x, y), mask)


def wrap(d, text, f, maxw, maxlines=2):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        lines[-1] = lines[-1][:-1] + "…"
    return lines


def main():
    data = json.load(open(os.path.join(HERE, "lineup.json"), encoding="utf-8"))
    eps = data["episodes"][:7]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=RED)
    d.text((64, 52), "YUUKI PODCAST WEEKLY", font=F(30), fill=RED)
    d.text((64, 94), "今週のラインナップ", font=F(74), fill=INK)
    d.text((64, 186), data["week_label"] + " 公開分", font=F(36, False), fill=MUTED)
    d.rectangle([64, 244, 220, 256], fill=RED)

    top, bottom, gap = 288, 1214, 16
    n = max(len(eps), 1)
    ch = (bottom - top - gap * (n - 1)) // n
    # 回数が多い週は文字を少し小さくして2行タイトルを収める
    title_size = 35 if n <= 5 else (32 if n == 6 else 29)
    line_h = title_size + 9
    y = top
    for ep in eps:
        color = ep.get("color", INK)
        d.rounded_rectangle([64, y, W - 64, y + ch], radius=24, fill=CARD, outline=LINE, width=2)
        ts = ch - 36
        paste_round(img, thumb_img(ep.get("thumb"), ts, color), 82, y + 18)
        d = ImageDraw.Draw(img)
        tx = 82 + ts + 24
        chip = f'{ep["date"]}（{ep["dow"]}）'
        cf = F(28); cw = d.textlength(chip, font=cf) + 36
        d.rounded_rectangle([tx, y + 20, tx + cw, y + 68], radius=24, fill=color)
        d.text((tx + cw / 2, y + 44), chip, font=cf, fill="#FFFFFF", anchor="mm")
        d.text((tx + cw + 18, y + 44), ep["show"], font=F(29), fill=MUTED, anchor="lm")
        tf = F(title_size)
        for i, ln in enumerate(wrap(d, ep["title"], tf, W - 64 - tx - 24)):
            d.text((tx, y + 76 + i * line_h), ln, font=tf, fill=INK)
        y += ch + gap

    d.text((64, 1246), "▶ 各回のリンクはコメント欄へ", font=F(38), fill=INK)
    d.text((64, 1300), "Spotifyで配信中", font=F(30, False), fill=MUTED)
    out = os.path.join(HERE, "lineup.png")
    img.save(out)
    # og: 黒地＋タイトル＋実物サムネ（半分ロゴ・半分スクショ型の簡易版）
    og = Image.new("RGB", (1200, 630), "#141414"); od = ImageDraw.Draw(og)
    od.text((64, 120), "今週のラインナップ", font=F(72), fill="#FFFFFF")
    od.text((64, 220), "FB週刊まとめ画像テンプレ", font=F(40, False), fill="#B9B2A4")
    od.rectangle([64, 300, 300, 314], fill=RED)
    og.paste(img.resize((420, 525), Image.LANCZOS), (700, 52))
    og.save(os.path.join(HERE, "og.jpg"), quality=88)
    print(out, img.size, f"{n} episodes")


if __name__ == "__main__":
    main()
