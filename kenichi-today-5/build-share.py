#!/usr/bin/env python3
"""本人用ページを相手ごとに分離生成する。

管理ページ index.html は2人分を含むため、そのまま共有すると
OGP（リンクのプレビュー画像・タイトル）に相手の名前と写真が出る。
このスクリプトは相手ごとの静的ページ share/<person>-<token>/ を作り、
他方の名前・内容・合言葉をソースから完全に除去し、
本人専用の og:title / og:description / og:image を付ける。

index.html を更新したら、このスクリプトを再実行して再生成すること。
"""
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BASE = "https://yukitchy.github.io/booking-trends-board/kenichi-today-5/"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

PERSONS = {
    "kenichi": {
        "token": "550f77186cf2b6764b555da3",
        "name": "けんいちさん",
        "role": "民泊 × 体験ツアー",
        "role_long": "民泊オーナー × 体験ツアーガイド",
        "face": "kenichi-face-20261213.jpg",
        "og": "og-kenichi-20261213.jpg",
        "desc": "けんいちさんの現在地・抱えている問題・前回をまとめた本人用ページ。",
        "pill": "今日やること／前回",
        "default_sub": "today",
        "hash_sub": {"#previous": "previous", "#problems": "today"},
        "section_map": {
            "kenichi-top": "#kenichi-top", "p1": "#p1", "problems": "#problems",
            "p2": "#p2", "p3": "#p3", "p4": "#p4", "p5": "#p5", "links": "#links",
        },
        "lane_sub": {"#previous": "previous"},
    },
    "chihori": {
        "token": "af71765f6d1583a772c1faba",
        "name": "ちほりさん",
        "role": "toaru・金沢",
        "role_long": "Cafe & Sake Bar toaru（金沢）",
        "face": "chihori-face-20261213b.jpg",
        "og": "og-chihori-20261213.jpg",
        "desc": "ちほりさんの現在地・抱えている問題・前回をまとめた本人用ページ。",
        "pill": "現在地・問題・前回",
        "default_sub": "chihori-now",
        "hash_sub": {"#chihori-problems": "chihori-problems",
                     "#chihori-previous": "chihori-previous"},
        "section_map": {
            "chihori-state": "#chihori-now", "chihori-next": "#chihori-next",
            "chihori-links": "#chihori-links",
        },
        "lane_sub": {"#chihori-problems": "chihori-problems",
                     "#chihori-previous": "chihori-previous"},
    },
}

NAVY = (11, 42, 122)
BLUE = (37, 99, 235)
YELLOW = (255, 228, 92)
CREAM = (255, 250, 240)
INK = (22, 22, 22)
GRAY = (82, 98, 122)


def font(size):
    return ImageFont.truetype(FONT, size)


def pill(d, xy, text, fnt, fill, fg, pad_x=28, h=52):
    tw = d.textlength(text, font=fnt)
    x, y = xy
    d.rounded_rectangle([x, y, x + tw + pad_x * 2, y + h], radius=h // 2,
                        fill=fill, outline=INK, width=3)
    d.text((x + pad_x + tw / 2, y + h / 2), text, font=fnt, fill=fg, anchor="mm")
    return tw + pad_x * 2


def make_og(person, cfg):
    """本人専用OGP 1200x630。その人の顔写真と名前だけを載せる。"""
    img = Image.new("RGB", (1200, 630), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 26, 630], fill=YELLOW)
    d.rectangle([0, 0, 1200, 14], fill=BLUE)

    pill(d, (72, 56), "本人用ページ", font(30), BLUE, (255, 255, 255))
    d.text((72, 150), "ユウキの", font=font(76), fill=NAVY)
    # AI相談室＋黄マーカー
    d.rectangle([72, 322, 470, 348], fill=YELLOW)
    d.text((72, 238), "AI相談室", font=font(92), fill=NAVY)
    d.text((72, 372), cfg["name"], font=font(54), fill=INK)
    d.text((72, 442), cfg["role_long"], font=font(32), fill=GRAY)
    pill(d, (72, 512), "いいアイデアは複数の問題を解く", font(28), YELLOW, INK, h=56)

    # 右カード（本人の顔写真だけ）
    card = [680, 110, 1130, 520]
    d.rounded_rectangle([card[0] + 10, card[1] + 10, card[2] + 10, card[3] + 10],
                        radius=28, fill=YELLOW)
    d.rounded_rectangle(card, radius=28, fill=(255, 255, 255), outline=INK, width=4)
    face = Image.open(HERE / cfg["face"]).convert("RGB")
    side = min(face.size)
    face = face.crop(((face.width - side) // 2, (face.height - side) // 2,
                      (face.width + side) // 2, (face.height + side) // 2))
    face = face.resize((220, 220), Image.LANCZOS)
    mask = Image.new("L", (220, 220), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 220, 220], radius=24, fill=255)
    img.paste(face, (795, 140), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([795, 140, 1015, 360], radius=24, outline=INK, width=4)
    name = cfg["name"]
    f = font(46)
    d.text((905, 378), name, font=f, fill=NAVY, anchor="ma")
    # 青ピルは中央寄せ
    label = cfg["pill"]
    pf = font(26)
    tw = d.textlength(label, font=pf)
    w = tw + 48
    x = 905 - w / 2
    d.rounded_rectangle([x, 478 - 26, x + w, 478 + 26], radius=26, fill=BLUE)
    d.text((905, 478), label, font=pf, fill=(255, 255, 255), anchor="mm")

    img.save(HERE / cfg["og"], quality=90)
    print("og:", cfg["og"])


def make_neutral_og():
    """管理ページ用OGP。誰の名前も写真も載せない（旧?share=リンク対策）。"""
    img = Image.new("RGB", (1200, 630), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 26, 630], fill=YELLOW)
    d.rectangle([0, 0, 1200, 14], fill=BLUE)
    d.text((600, 150), "ユウキの", font=font(84), fill=NAVY, anchor="ma")
    d.rectangle([360, 372, 840, 402], fill=YELLOW)
    d.text((600, 248), "AI相談室", font=font(110), fill=NAVY, anchor="ma")
    d.text((600, 440), "現在地・抱えている問題・前回", font=font(38), fill=GRAY, anchor="ma")
    label = "いいアイデアは複数の問題を解く"
    pf = font(30)
    tw = d.textlength(label, font=pf)
    w = tw + 64
    d.rounded_rectangle([600 - w / 2, 512, 600 + w / 2, 572], radius=30,
                        fill=YELLOW, outline=INK, width=3)
    d.text((600, 542), label, font=pf, fill=INK, anchor="mm")
    img.save(HERE / "og-neutral-20261213.jpg", quality=90)
    print("og: og-neutral-20261213.jpg")


SHARE_JS = """
<script>
(function(){
  var cfg=__CFG__;
  var currentSub=cfg.default_sub;
  function setActiveLane(href){
    document.querySelectorAll('.lane').forEach(function(a){
      var on=a.getAttribute('href')===href;
      a.classList.toggle('on',on);
      if(on) a.setAttribute('aria-current','true'); else a.removeAttribute('aria-current');
      if(on&&window.innerWidth<=720) a.scrollIntoView({inline:'center',block:'nearest'});
    });
  }
  function showSub(name){
    document.querySelectorAll('.tabs button[data-tab]').forEach(function(b){
      var on=b.getAttribute('data-tab')===name;
      b.classList.toggle('on',on); b.setAttribute('aria-selected',on?'true':'false');
    });
    document.querySelectorAll('[data-subpanel]').forEach(function(p){
      p.hidden=p.getAttribute('data-subpanel')!==name;
    });
    currentSub=name;
  }
  document.querySelectorAll('.tabs button[data-tab]').forEach(function(b){
    b.addEventListener('click',function(){ showSub(b.getAttribute('data-tab')); });
  });
  document.querySelectorAll('.lane').forEach(function(a){
    a.addEventListener('click',function(){
      var href=a.getAttribute('href');
      var target=a.getAttribute('data-tablink')||cfg.lane_sub[href]||cfg.default_sub;
      showSub(target);
      setActiveLane(href);
      if(target!==cfg.default_sub) window.scrollTo({top:0,behavior:'smooth'});
    });
  });
  if('IntersectionObserver' in window){
    var observer=new IntersectionObserver(function(entries){
      entries.forEach(function(entry){
        if(!entry.isIntersecting) return;
        var sub=entry.target.closest('[data-subpanel]');
        if(sub&&sub.hidden) return;
        if(currentSub!==cfg.default_sub) return;
        var href=cfg.section_map[entry.target.id];
        if(href) setActiveLane(href);
      });
    },{rootMargin:'-28% 0px -58% 0px',threshold:0});
    Object.keys(cfg.section_map).forEach(function(id){
      var el=document.getElementById(id); if(el) observer.observe(el);
    });
  }
  var initial=cfg.hash_sub[location.hash];
  if(initial){ showSub(initial); setActiveLane(location.hash); }
  else showSub(cfg.default_sub);
  if(location.hash==='#problems'){
    var pe=document.getElementById('problems');
    if(pe) pe.scrollIntoView();
    setActiveLane('#problems');
  }
})();
</script>
"""


def build_page(person, cfg, src):
    other = [p for p in PERSONS if p != person][0]
    html = src

    # --- head: 本人専用OGP ---
    title = f"ユウキのAI相談室｜{cfg['name']}"
    url = f"{BASE}share/{person}-{cfg['token']}/"
    html = re.sub(r'<meta property="og:title" content="[^"]*">',
                  f'<meta property="og:title" content="{title}">', html)
    html = re.sub(r'<meta property="og:description" content="[^"]*">',
                  f'<meta property="og:description" content="{cfg["desc"]}">', html)
    html = re.sub(r'<meta property="og:url" content="[^"]*">',
                  f'<meta property="og:url" content="{url}">', html)
    html = re.sub(r'<meta property="og:image" content="[^"]*">',
                  f'<meta property="og:image" content="{BASE}{cfg["og"]}">', html)
    html = re.sub(r"<title>[^<]*</title>", f"<title>{title}</title>", html)

    # --- 他方の相手ボタン・メニュー・本文を丸ごと除去 ---
    html = re.sub(r'<button type="button" class="person-btn[^"]*" data-person="'
                  + other + r'"[^>]*>.*?</button>\n?', "", html, flags=re.S)
    html = re.sub(r'<nav class="navgroup" data-navgroup="' + other + r'"[^>]*>.*?</nav>\n?',
                  "", html, flags=re.S)
    if other == "chihori":
        html = re.sub(r'<section class="person-panel" id="person-chihori".*?(?=\n<script>)',
                      "", html, flags=re.S)
    else:
        html = re.sub(r'<section class="person-panel" id="person-kenichi".*?'
                      r'(?=<section class="person-panel" id="person-chihori")',
                      "", html, flags=re.S)

    # 本人側の hidden を外し、切替・共有ボタンは出さない
    html = html.replace(f'data-navgroup="{person}" aria-label=', f'data-navgroup="{person}" aria-label=')
    html = re.sub(r'(<nav class="navgroup" data-navgroup="' + person + r'"[^>]*?) hidden>', r"\1>", html)
    html = re.sub(r'(<section class="person-panel" id="person-' + person + r'"[^>]*?) hidden>', r"\1>", html)
    html = re.sub(r'<button type="button" class="share-ico".*?</button>', "", html, flags=re.S)
    html = html.replace("<body>", '<body class="share-mode">', 1)

    # --- 相対パスを share/<dir>/ から解決できる形へ ---
    html = html.replace('href="../', 'href="../../../')
    html = re.sub(r'src="(?![a-z]+:|//|#)([^"]+)"', r'src="../../\1"', html)

    # --- スクリプトを本人専用の最小版へ差し替え（他方の名前・合言葉を含めない） ---
    js_cfg = {k: cfg[k] for k in ("default_sub", "hash_sub", "section_map", "lane_sub")}
    html = re.sub(r"\n<script>.*?</script>\n", "\n" + SHARE_JS.replace(
        "__CFG__", json.dumps(js_cfg, ensure_ascii=False)) + "\n", html, flags=re.S)

    # --- 漏れ検査 ---
    other_cfg = PERSONS[other]
    # 注: 置き場所のスラッグ kenichi-today-5 はURLに残る（名前・内容・合言葉は残さない）
    for needle in (other_cfg["name"], other_cfg["token"], other_cfg["face"],
                   f'data-person="{other}"', f'person-{other}'):
        assert needle not in html, f"{person}: '{needle}' が残っている"
    assert cfg["name"] in html and cfg["og"] in html

    out = HERE / "share" / f"{person}-{cfg['token']}" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("page:", out.relative_to(HERE), len(html.encode()))


def main():
    src = (HERE / "index.html").read_text(encoding="utf-8")
    make_neutral_og()
    for person, cfg in PERSONS.items():
        make_og(person, cfg)
        build_page(person, cfg, src)


if __name__ == "__main__":
    main()
