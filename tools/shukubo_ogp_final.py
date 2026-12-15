"""宿坊プロジェクト 本番OGP：案1の写真（本堂のお勤め）に案2の黒幕＋縦書き明朝＋朱の判子。
usage: python3 tools/shukubo_ogp_final.py <out.jpg>
"""
import sys
from PIL import Image, ImageDraw, ImageFont

ROOT = __file__.rsplit('/tools/', 1)[0]
BASE = f'{ROOT}/shukubo-ogp-5/ogp1-20261215.jpg'
SERIF_B = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SERIF_R = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
JP = 0  # index of JP face in the ttc is searched below


def jp_font(path, size):
    for i in range(10):
        f = ImageFont.truetype(path, size, index=i)
        if f.getname()[0].endswith('JP'):
            return f
    raise SystemExit('JP face not found')


img = Image.open(BASE).convert('RGB')
W, H = img.size

# 黒幕：右側を横グラデーションで暗く（案2と同じ考え方。ゲストの女性にはかけない）
shade = Image.new('L', (W, H), 0)
px = shade.load()
x0, x1, amax = 905, 1000, 200
for x in range(W):
    if x <= x0:
        a = 0
    elif x >= x1:
        a = amax
    else:
        t = (x - x0) / (x1 - x0)
        a = int(amax * (t * t * (3 - 2 * t)))
    for y in range(H):
        px[x, y] = a
black = Image.new('RGB', (W, H), (8, 6, 5))
img = Image.composite(black, img, shade)

d = ImageDraw.Draw(img)
title_f = jp_font(SERIF_B, 64)
sub_f = jp_font(SERIF_R, 25)
seal_f = jp_font(SERIF_B, 24)

# 題名（右列）
tx, ty = 1110, 62
d.text((tx, ty), '宿坊プロジェクト', font=title_f, fill=(255, 255, 255),
       direction='ttb', features=['vert'], anchor='mt')
# 一言（左列）
sx, sy = 1012, 142
d.text((sx, sy), 'お寺に泊まる旅を、海外の人へ。', font=sub_f, fill=(236, 230, 220),
       direction='ttb', features=['vert'], anchor='mt')

# 朱の判子「宿」：角丸四角の中央に文字（描画アンカー mm で中央合わせ）
s = 40
cx, cy = sx, 96
d.rounded_rectangle((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2), radius=6,
                    fill=(196, 48, 36))
d.text((cx, cy - 2), '宿', font=seal_f, fill=(255, 255, 255), anchor='mm')

out = sys.argv[1]
img.save(out, quality=90, optimize=True, progressive=True)
print(out, img.size)
