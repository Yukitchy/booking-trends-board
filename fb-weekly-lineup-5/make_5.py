#!/usr/bin/env python3
"""FB週刊ラインナップ画像 サムネ入り5案。1080x1350。
番組サムネは mini podcast-edit-pipeline/assets/<show>/cover_thumb.png の実物（128px）。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
W, H = 1080, 1350
PAPER, INK, RED, MUTED, CARD, LINE = "#F7F3EA", "#1A1A1A", "#D63A2F", "#7A7264", "#FFFFFF", "#E4DCCB"
WEEK = "12/13（日）〜12/20（日）"
EPS = [
    dict(date="12/13", dow="日", show="体験ツアーガイドラジオ #154", title="大学生ガイドがインスタ8ヶ月でフォロワー3万人超", thumb="tourguide", color="#D63A2F"),
    dict(date="12/18", dow="金", show="みんらじ #161", title="Kenさんゲスト回・前編", thumb="minradi", color="#2E7D6B"),
    dict(date="12/18", dow="金", show="メンタルよわよわラジオ #12", title="AIを使った仕事効率化のリアル", thumb="mental-yowayowa", color="#C98A1B"),
    dict(date="12/18", dow="金", show="厚木トーク #113", title="セブ島20日間出張のリアルと、ジョリビー愛", thumb="atsugi", color="#1A1A1A"),
    dict(date="12/20", dow="日", show="体験ツアーガイドラジオ #155", title="Yumaさんゲスト回・後編", thumb="tourguide", color="#D63A2F"),
]

def F(size, bold=True): return ImageFont.truetype(BOLD if bold else REG, size)

def thumb(name, size):
    im = Image.open(os.path.join(HERE, "thumbs", name + ".png")).convert("RGB")
    im = im.resize((size, size), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))

def paste_round(img, th, x, y, radius=18):
    mask = Image.new("L", th.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, th.size[0], th.size[1]], radius=radius, fill=255)
    img.paste(th, (x, y), mask)

def wrap(d, text, f, maxw, maxlines=2):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=f) > maxw and cur:
            lines.append(cur); cur = ch
        else: cur += ch
    if cur: lines.append(cur)
    return lines[:maxlines]

def header(d, dark=False):
    fg = "#FFFFFF" if dark else INK
    d.text((64, 52), "YUUKI PODCAST WEEKLY", font=F(30), fill=RED if not dark else "#FF7A6B")
    d.text((64, 94), "今週のラインナップ", font=F(74), fill=fg)
    d.text((64, 186), WEEK + " 公開分", font=F(36, False), fill="#B9B2A4" if dark else MUTED)
    d.rectangle([64, 244, 220, 256], fill=RED)

def footer(d, dark=False):
    fg = "#FFFFFF" if dark else INK
    d.text((64, 1246), "▶ 各回のリンクはコメント欄へ", font=F(38), fill=fg)
    d.text((64, 1300), "Spotifyで配信中", font=F(30, False), fill="#B9B2A4" if dark else MUTED)

# ---- 案1 左サムネ列リスト ----
def plan1():
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=RED); header(d)
    top, bottom, gap = 288, 1214, 16
    ch = (bottom - top - gap * 4) // 5
    y = top
    for ep in EPS:
        d.rounded_rectangle([64, y, W - 64, y + ch], radius=24, fill=CARD, outline=LINE, width=2)
        ts = ch - 36
        paste_round(img, thumb(ep["thumb"], ts), 82, y + 18)
        d = ImageDraw.Draw(img)
        # date chip
        chip = f'{ep["date"]}（{ep["dow"]}）'
        cf = F(28); cw = d.textlength(chip, font=cf) + 36
        d.rounded_rectangle([82 + ts + 24, y + 20, 82 + ts + 24 + cw, y + 68], radius=24, fill=ep["color"])
        d.text((82 + ts + 24 + cw / 2, y + 44), chip, font=cf, fill="#FFFFFF", anchor="mm")
        d.text((82 + ts + 24 + cw + 18, y + 44), ep["show"], font=F(29), fill=MUTED, anchor="lm")
        tf = F(35)
        for i, ln in enumerate(wrap(d, ep["title"], tf, W - 64 - (82 + ts + 24) - 24)):
            d.text((82 + ts + 24, y + 76 + i * 44), ln, font=tf, fill=INK)
        y += ch + gap
    footer(d); img.save(os.path.join(HERE, "plan1.png"))

# ---- 案2 曜日タイムライン ----
def plan2():
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=RED); header(d)
    x_line = 196
    d.line([x_line, 310, x_line, 1190], fill=LINE, width=6)
    top, bottom = 288, 1214
    rh = (bottom - top) // 5
    y = top
    for ep in EPS:
        cy = y + rh // 2
        d.ellipse([x_line - 62, cy - 62, x_line + 62, cy + 62], fill=ep["color"])
        d.text((x_line, cy - 22), ep["date"], font=F(34), fill="#FFFFFF", anchor="mm")
        d.text((x_line, cy + 26), ep["dow"] + "曜", font=F(28), fill="#FFFFFF", anchor="mm")
        ts = rh - 44
        paste_round(img, thumb(ep["thumb"], ts), W - 64 - ts, y + 22)
        d = ImageDraw.Draw(img)
        d.line([x_line, 310, x_line, 1190], fill=LINE, width=6)
        for ep2 in EPS[:EPS.index(ep) + 1]:
            pass
        tx = x_line + 96
        d.text((tx, y + 30), ep["show"], font=F(29), fill=ep["color"])
        tf = F(37)
        for i, ln in enumerate(wrap(d, ep["title"], tf, W - 64 - ts - 24 - tx)):
            d.text((tx, y + 78 + i * 49), ln, font=tf, fill=INK)
        y += rh
    # redraw circles on top of line
    y = top
    for ep in EPS:
        cy = y + rh // 2
        d.ellipse([x_line - 62, cy - 62, x_line + 62, cy + 62], fill=ep["color"])
        d.text((x_line, cy - 22), ep["date"], font=F(34), fill="#FFFFFF", anchor="mm")
        d.text((x_line, cy + 26), ep["dow"] + "曜", font=F(28), fill="#FFFFFF", anchor="mm")
        y += rh
    footer(d); img.save(os.path.join(HERE, "plan2.png"))

# ---- 案3 カードグリッド ----
def plan3():
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=RED); header(d)
    # 1枚目ワイド + 2x2
    y = 288
    ep = EPS[0]
    d.rounded_rectangle([64, y, W - 64, y + 300], radius=24, fill=CARD, outline=LINE, width=2)
    paste_round(img, thumb(ep["thumb"], 264), 82, y + 18)
    d = ImageDraw.Draw(img)
    d.text((374, y + 36), f'{ep["date"]}（{ep["dow"]}） {ep["show"]}', font=F(30), fill=ep["color"])
    for i, ln in enumerate(wrap(d, ep["title"], F(44), W - 64 - 374 - 28, 3)):
        d.text((374, y + 92 + i * 60), ln, font=F(44), fill=INK)
    y += 324
    cw = (W - 128 - 20) // 2; chh = 292
    for i, ep in enumerate(EPS[1:]):
        x = 64 + (i % 2) * (cw + 20); yy = y + (i // 2) * (chh + 20)
        d.rounded_rectangle([x, yy, x + cw, yy + chh], radius=24, fill=CARD, outline=LINE, width=2)
        paste_round(img, thumb(ep["thumb"], 120), x + 20, yy + 20)
        d = ImageDraw.Draw(img)
        d.text((x + 160, yy + 34), f'{ep["date"]}（{ep["dow"]}）', font=F(32), fill=ep["color"])
        for j, ln in enumerate(wrap(d, ep["show"], F(27), cw - 184)):
            d.text((x + 160, yy + 84 + j * 38), ln, font=F(27), fill=MUTED)
        for j, ln in enumerate(wrap(d, ep["title"], F(34), cw - 44)):
            d.text((x + 22, yy + 168 + j * 47), ln, font=F(34), fill=INK)
    footer(d); img.save(os.path.join(HERE, "plan3.png"))

# ---- 案4 サムネ帯ヒーロー＋コンパクトリスト ----
def plan4():
    img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    # hero strip: 4 thumbs across top
    names = ["tourguide", "minradi", "mental-yowayowa", "atsugi"]
    sw = W // 4
    for i, n in enumerate(names):
        img.paste(thumb(n, sw), (i * sw, 0))
    d = ImageDraw.Draw(img)
    d.rectangle([0, sw, W, sw + 10], fill=RED)
    y = sw + 44
    d.text((64, y), "YUUKI PODCAST WEEKLY", font=F(30), fill=RED)
    d.text((64, y + 42), "今週のラインナップ", font=F(70), fill=INK)
    d.text((64, y + 128), WEEK + " 公開分", font=F(34, False), fill=MUTED)
    y += 192
    rh = (1214 - y) // 5
    for ep in EPS:
        d.line([64, y, W - 64, y], fill=LINE, width=2)
        paste_round(img, thumb(ep["thumb"], rh - 28), 64, y + 14, radius=14)
        d = ImageDraw.Draw(img)
        d.text((64 + rh + 8, y + rh // 2), f'{ep["date"]}（{ep["dow"]}）', font=F(34), fill=ep["color"], anchor="lm")
        tx = 64 + rh + 190
        d.text((tx, y + 12), ep["show"], font=F(26), fill=MUTED)
        for i, ln in enumerate(wrap(d, ep["title"], F(33), W - 64 - tx)):
            d.text((tx, y + 50 + i * 42), ln, font=F(33), fill=INK)
        y += rh
    d.line([64, y, W - 64, y], fill=LINE, width=2)
    footer(d); img.save(os.path.join(HERE, "plan4.png"))

# ---- 案5 黒地ポスター・ポラロイド ----
def plan5():
    img = Image.new("RGB", (W, H), "#141414"); d = ImageDraw.Draw(img)
    header(d, dark=True)
    # polaroid row
    names = ["tourguide", "minradi", "mental-yowayowa", "atsugi"]
    pw, ph, gap = 216, 268, 24
    total = pw * 4 + gap * 3; x0 = (W - total) // 2; y0 = 292
    angles = [-4, 3, -2, 4]
    for i, n in enumerate(names):
        card = Image.new("RGB", (pw, ph), "#FFFFFF")
        card.paste(thumb(n, pw - 24), (12, 12))
        card = card.rotate(angles[i], expand=True, fillcolor="#141414")
        img.paste(card, (x0 + i * (pw + gap) - (card.size[0] - pw) // 2, y0 - (card.size[1] - ph) // 2))
    d = ImageDraw.Draw(img)
    y = y0 + ph + 56
    rh = (1214 - y) // 5
    for ep in EPS:
        d.ellipse([72, y + rh // 2 - 9, 90, y + rh // 2 + 9], fill=ep["color"] if ep["color"] != INK else "#FFFFFF")
        d.text((116, y + rh // 2), f'{ep["date"]}（{ep["dow"]}）', font=F(34), fill="#FFC9C2", anchor="lm")
        tx = 116 + 176
        d.text((tx, y + 6), ep["show"], font=F(26), fill="#B9B2A4")
        for i, ln in enumerate(wrap(d, ep["title"], F(33), W - 64 - tx)):
            d.text((tx, y + 44 + i * 42), ln, font=F(33), fill="#FFFFFF")
        y += rh
    footer(d, dark=True); img.save(os.path.join(HERE, "plan5.png"))

def og():
    img = Image.new("RGB", (1200, 630), "#141414"); d = ImageDraw.Draw(img)
    d.text((64, 56), "FB週刊ラインナップ画像", font=F(58), fill="#FFFFFF")
    d.text((64, 136), "番組サムネ入り 5案", font=F(58), fill="#FFFFFF")
    d.rectangle([64, 222, 300, 236], fill=RED)
    for i in range(5):
        p = Image.open(os.path.join(HERE, f"plan{i+1}.png")).resize((196, 245), Image.LANCZOS)
        img.paste(p, (64 + i * 216, 300))
    img.save(os.path.join(HERE, "og.jpg"), quality=88)

if __name__ == "__main__":
    plan1(); plan2(); plan3(); plan4(); plan5(); og()
    print("done")
