#!/usr/bin/env python3
"""OGP 5枚（ワイスピ式: 左=マーク+題、右=実物スクショ、下=帯）: python3 og.py → ../og-v1〜v5.jpg"""
import pathlib, subprocess
D = pathlib.Path(__file__).resolve().parent
C = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# 背景, 文字, アクセント, 帯の地, 帯の文字
PAL = {"v1": ("#F6F4EF", "#17181D", "#E0282F", "#E0282F", "#fff"),
       "v2": ("#FFFFFF", "#14273C", "#D84A35", "#14273C", "#fff"),
       "v3": ("#0D0E12", "#ECEDF2", "#FF4D55", "#FFB938", "#15161C"),
       "v4": ("#EEF0F4", "#15161C", "#1D6FE0", "#15161C", "#fff"),
       "v5": ("#FFFDF8", "#1A1A1A", "#E0282F", "#F2A20C", "#1A1A1A")}
for v, (bg, ink, ac, band, bink) in PAL.items():
    h = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Kaku+Gothic+New:wght@700;900&family=JetBrains+Mono:wght@700&display=swap">
<style>*{{box-sizing:border-box;margin:0}}body{{width:1200px;height:630px;background:{bg};color:{ink};font-family:"Zen Kaku Gothic New",sans-serif;position:relative;overflow:hidden}}
.l{{position:absolute;left:64px;top:56px;width:560px;display:flex;flex-direction:column;gap:22px}}
.row{{display:flex;align-items:center;gap:18px}}.row img{{width:104px}}.dk .row img{{background:#fff;border-radius:22px;padding:10px}}.time{{font:700 26px/1 "JetBrains Mono",monospace;color:{ac};letter-spacing:.04em}}.time small{{display:block;font-size:15px;opacity:.75;color:{ink};margin-top:8px;letter-spacing:.1em}}
h1{{font:400 60px/1.16 "Dela Gothic One",sans-serif;letter-spacing:.01em}}h1 em{{font-style:normal;color:{ac}}}
.sub{{font-weight:900;font-size:27px;line-height:1.45}}
.ph{{position:absolute;border-radius:14px;overflow:hidden;border:3px solid #15161C;background:#fff;box-shadow:0 14px 30px rgba(0,0,0,.18)}}.ph img{{width:100%;height:100%;object-fit:cover;object-position:top;display:block}}
.p1{{left:660px;top:40px;width:310px;height:470px;border-radius:30px;border-width:8px}}.p2{{left:900px;top:70px;width:260px;height:150px}}.p3{{left:900px;top:250px;width:260px;height:250px;border-radius:26px;border-width:7px}}
.band{{position:absolute;left:0;right:0;bottom:0;height:86px;background:{band};color:{bink};display:flex;align-items:center;padding:0 64px;font-weight:900;font-size:26px;gap:18px}}.band span{{opacity:.85;font-size:21px}}</style></head><body class="{'dk' if v=='v3' else ''}">
<div class="l"><div class="row"><img src="../img/mark.png"><div class="time">TONIGHT 19:00<small>2026.12.5 SAT</small></div></div>
<h1>しんごさんと<br>話したい<em>ネタ</em></h1><p class="sub">つあろぐの実演と<br>AI作業環境の見せ方メモ</p></div>
<div class="ph p1"><img src="../img/gb-read.jpg"></div><div class="ph p2"><img src="../img/ctrl-map.jpg" style="object-position:50% 8%"></div><div class="ph p3"><img src="../img/robles-sp.jpg"></div>
<div class="band">Shingo Travel 忘年会<span>燻煙 Smoke Dining 新宿三丁目</span></div></body></html>"""
    f = D / f"og-{v}.html"; f.write_text(h)
    png = D / f"og-{v}.png"
    subprocess.run([C, "--headless=new", "--hide-scrollbars", "--window-size=1200,630", "--virtual-time-budget=8000", f"--screenshot={png}", f.as_uri()], capture_output=True)
    subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "88", str(png), "--out", str(D.parent / f"og-{v}.jpg")], capture_output=True)
    png.unlink()
print("ok")
