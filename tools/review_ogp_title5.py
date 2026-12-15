#!/usr/bin/env python3
"""復習ページOGP 5案（題「Japanese Lessons with Yuuki — Your Review Notebook」版）を描き出す。
各案を1200x630のHTMLで組み、chrome-headless-shellでPNG化→JPG化して review-ogp-title-5/ に置く。
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "review-ogp-title-5")
STAMP = "20261215b"
SHELL = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell")))[-1]

BASE = """<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{font-family:"Noto Sans","Noto Sans CJK JP",sans-serif;color:#0b2a7a;position:relative;-webkit-font-smoothing:antialiased}
.abs{position:absolute}
%s
</style></head><body>%s</body></html>"""

PLANS = {}

# 1 ノートの表紙：青い表紙＋黄色い背＋生成りのラベル。主役は Your Review Notebook
PLANS[1] = ("""
body{background:#2563eb}
.spine{left:0;top:0;width:64px;height:630px;background:#ffe45c}
.label{left:152px;top:135px;width:960px;height:360px;background:#fffdf4;border-radius:28px;box-shadow:0 10px 0 #1d4fc4;
 display:flex;flex-direction:column;align-items:center;justify-content:center}
.k{font-weight:800;font-size:32px;letter-spacing:.06em;text-indent:.06em;color:#2563eb;line-height:1}
.rule{width:96px;height:8px;border-radius:8px;background:#ffe45c;margin:26px 0 24px}
.t{font-weight:900;font-size:68px;line-height:1;letter-spacing:-.01em;white-space:nowrap}
""", """<div class="abs spine"></div>
<div class="abs label"><div class="k">Japanese Lessons with Yuuki</div><div class="rule"></div><div class="t">Your Review Notebook</div></div>""")

# 2 先生の名前が主役：生成り地の真ん中に2行、Yuuki に黄マーカー、下に青いピル
PLANS[2] = ("""
body{background:#fffdf4;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-bottom:18px}
.t{font-weight:900;font-size:98px;line-height:1.08;text-align:center;letter-spacing:-.01em}
.hl{background:linear-gradient(transparent 60%,#ffe45c 60%);padding:0 calc(.1em - 2px) 0 calc(.1em + 1px)}
.pill{margin-top:40px;background:#2563eb;color:#fff;font-weight:800;font-size:38px;line-height:1;border-radius:999px;padding:20px 40px 22px}
""", """<div class="t">Japanese Lessons<br>with <span class="hl">Yuuki</span></div><div class="pill">Your Review Notebook</div>""")

# 3 先生のはんこ：左寄せの題＋右に「ゆうき」の朱色のはんこ
PLANS[3] = ("""
body{background:#fffdf4}
.k{left:96px;top:150px;font-weight:800;font-size:36px;color:#2563eb;line-height:1}
.t{left:92px;top:208px;font-weight:900;font-size:112px;line-height:1.02;letter-spacing:-.015em}
.bar{left:96px;top:466px;width:120px;height:10px;border-radius:10px;background:#ffe45c}
.stamp{left:858px;top:170px;width:250px;height:250px;border-radius:50%;border:12px solid #d6453d;color:#d6453d;
 display:flex;align-items:center;justify-content:center;transform:rotate(-8deg);
 font-family:"Noto Serif CJK JP",serif;font-weight:900;font-size:60px;line-height:1;writing-mode:vertical-rl;letter-spacing:.02em}
""", """<div class="abs k">Japanese Lessons with Yuuki</div>
<div class="abs t">Your Review<br>Notebook</div><div class="abs bar"></div>
<div class="abs stamp">ゆうき</div>""")

# 4 ノートの1ページ：罫線の上に題を乗せる、左にリングの穴
PLANS[4] = ("""
body{background:#fffdf4;
 background-image:repeating-linear-gradient(to bottom,transparent 0,transparent 104px,#c9d8fb 104px,#c9d8fb 106px);
 background-position:0 0}
.margin{left:176px;top:0;width:4px;height:630px;background:#ffe45c}
.hole{left:58px;width:38px;height:38px;border-radius:50%;background:#e6ecfa;box-shadow:inset 0 3px 0 #c9d8fb}
.k{left:220px;font-weight:800;font-size:38px;color:#2563eb;line-height:1}
.t{left:216px;font-weight:900;font-size:96px;line-height:1;letter-spacing:-.01em;white-space:nowrap}
""", """<div class="abs margin"></div>
<div class="abs hole" style="top:138px"></div><div class="abs hole" style="top:456px"></div>
<div class="abs k" id="k">Japanese Lessons with Yuuki</div>
<div class="abs t" id="t1">Your Review</div><div class="abs t" id="t2">Notebook</div>""")

# 5 黄色ベタ：黄色い面いっぱいに大きな題、下に濃紺の帯で先生の名前
PLANS[5] = ("""
body{background:#ffe45c}
.t{left:86px;top:58px;font-weight:900;font-size:128px;line-height:1;letter-spacing:-.02em}
.band{left:0;bottom:0;width:1200px;height:118px;background:#0b2a7a;display:flex;align-items:center;padding-left:90px;gap:22px}
.dot{width:22px;height:22px;border-radius:50%;background:#ffe45c;flex:none}
.k{color:#fff;font-weight:800;font-size:44px;line-height:1}
.ic{left:842px;top:136px;width:240px;height:240px;border-radius:52px;background:#2563eb;transform:rotate(6deg);box-shadow:0 10px 0 #0b2a7a}
.pg{position:absolute;left:58px;top:42px;width:124px;height:156px;border-radius:14px;background:#fffdf4}
.ln{position:absolute;left:84px;height:16px;border-radius:16px;background:#ffe45c}
""", """<div class="abs ic"><div class="pg"></div><div class="ln" style="top:82px;width:72px"></div><div class="ln" style="top:112px;width:72px"></div><div class="ln" style="top:142px;width:46px"></div></div>
<div class="abs t">Your<br>Review<br>Notebook</div>
<div class="abs band"><span class="dot"></span><span class="k">Japanese Lessons with Yuuki</span></div>""")


def baseline_fix(html, n):
    """案4：罫線（y=104,210,316,422,528 の上端）に文字のベースラインを乗せる。
    Noto Sans の ascender≈1.069em。line-height:1 の箱では上端から約0.81emがベースライン付近なので JS で実測して合わせる。"""
    if n != 4:
        return html
    js = """<script>
function sit(id,lineY){const e=document.getElementById(id);const r=document.createRange();r.selectNodeContents(e);
 const c=document.createElement('canvas').getContext('2d');const cs=getComputedStyle(e);c.font=cs.fontWeight+' '+cs.fontSize+' '+cs.fontFamily;
 const m=c.measureText(e.textContent);e.style.top='0px';const top=e.getBoundingClientRect().top;
 const half=(e.getBoundingClientRect().height-(m.fontBoundingBoxAscent+m.fontBoundingBoxDescent))/2;
 const base=top+half+m.fontBoundingBoxAscent;e.style.top=(lineY-6-base)+'px';}
sit('k',104);sit('t1',316);sit('t2',422);
</script>"""
    return html.replace("</body>", js + "</body>")


def render(n):
    css, body = PLANS[n]
    html = baseline_fix(BASE % (css, body), n)
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "o.html"); png = os.path.join(d, "o.png")
        open(src, "w").write(html)
        subprocess.run([SHELL, "--no-sandbox", "--hide-scrollbars", "--window-size=1200,630",
                        "--force-device-scale-factor=1", f"--screenshot={png}", "file://" + src],
                       check=True, capture_output=True)
        im = Image.open(png).convert("RGB")
        assert im.size == (1200, 630), im.size
        dst = os.path.join(OUT, f"ogp{n}-{STAMP}.jpg")
        im.save(dst, quality=90, optimize=True)
        return dst


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in (sys.argv[1:] and map(int, sys.argv[1:]) or PLANS):
        print(render(n))
