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

# 相手ではなくサービス紹介の欄（本人用ページには含めない）
MENUS = ["taiken"]

PERSONS = {
    "kenichi": {
        "token": "550f77186cf2b6764b555da3",
        "name": "けんいちさん",
        "role": "民泊 × 体験ツアー",
        "role_long": "民泊オーナー × 体験ツアーガイド",
        "face": "kenichi-face-20261213.jpg",
        "og": "og-kenichi-20261213b.jpg",
        "desc": "けんいちさんの現在地・抱えている問題・前回をまとめた本人用ページ。",
        "pill": "今日やること／前回／前々回",
        "default_sub": "today",
        "initial_sub": "previous",
        "initial_lane": "#previous",
        "hash_sub": {"#previous": "previous", "#previous2": "previous2", "#problems": "today"},
        "section_map": {
            "kenichi-top": "#kenichi-top", "p1": "#p1", "problems": "#problems",
            "p2": "#p2", "p3": "#p3", "p4": "#p4", "p5": "#p5", "links": "#links",
        },
        "lane_sub": {"#previous": "previous", "#previous2": "previous2"},
    },
    "chihori": {
        "token": "af71765f6d1583a772c1faba",
        "name": "ちほりさん",
        "role": "toaru・金沢",
        "role_long": "Cafe & Sake Bar toaru（金沢）",
        "face": "chihori-face-20261213b.jpg",
        "og": "og-chihori-20261213b.jpg",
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
    "yoshi": {
        "token": "50d4737fc6d14b735323bab6",
        "name": "ヨシさん",
        "role": "Japan Local Experience",
        "role_long": "Japan Local Experience 代表",
        "face": "yoshi-face-20261215.jpg",
        "og": "og-yoshi-20261215.jpg",
        "desc": "ヨシさんの12/21ミーティングの事前準備・抱えている問題・これまでをまとめた本人用ページ。",
        "pill": "12/21 MTG準備・問題・これまで",
        "default_sub": "yoshi-mtg",
        "hash_sub": {"#yoshi-problems": "yoshi-problems",
                     "#yoshi-history": "yoshi-history"},
        "section_map": {
            "yoshi-agenda": "#yoshi-agenda", "yoshi-m2": "#yoshi-agenda",
            "yoshi-prep": "#yoshi-prep", "yoshi-links": "#yoshi-links",
        },
        "lane_sub": {"#yoshi-problems": "yoshi-problems",
                     "#yoshi-history": "yoshi-history"},
    },
    "moeka": {
        "token": "56a0e3a5b4577be8fe1928b9",
        "name": "萌花さん",
        "role": "Manga Dojo Tokyo",
        "role_long": "Manga Dojo Tokyo・合同会社Symbi",
        "face": None,
        "initial": "萌",
        "og": "og-moeka-20261216.jpg",
        "desc": "萌花さんの12/16ミーティング議事録・提案・進め方と料金・ロードマップをまとめた本人用ページ。",
        "pill": "議事録・提案・ロードマップ",
        "default_sub": "moeka-mtg",
        "hash_sub": {"#moeka-problems": "moeka-problems",
                     "#moeka-next": "moeka-next",
                     "#moeka-waiting": "moeka-next",
                     "#moeka-proposal": "moeka-proposal",
                     "#moeka-how": "moeka-proposal",
                     "#moeka-roadmap": "moeka-proposal"},
        "section_map": {
            "moeka-decided": "#moeka-decided",
            "moeka-problems-summary": "#moeka-problems",
            "moeka-next-summary": "#moeka-next",
            "moeka-waiting-summary": "#moeka-waiting",
            "moeka-links": "#moeka-links",
        },
        "lane_sub": {"#moeka-problems": "moeka-problems",
                     "#moeka-next": "moeka-next",
                     "#moeka-waiting": "moeka-next",
                     "#moeka-proposal": "moeka-proposal",
                     "#moeka-how": "moeka-proposal",
                     "#moeka-roadmap": "moeka-proposal"},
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
    """本人専用OGP 1200x630。案1「最小構成」: 題名と名前と丸い顔写真だけ。
    けんいちさんは選ばれた候補ファイルそのものを使う。"""
    if person == "kenichi":
        src = HERE.parent / "ai-consult-ogp-5" / "ogp1-20261213.jpg"
        (HERE / cfg["og"]).write_bytes(src.read_bytes())
        print("og:", cfg["og"], "(候補ファイルそのもの)")
        return
    img = Image.new("RGB", (1200, 630), (255, 253, 244))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 18, 630], fill=YELLOW)
    d.text((92, 158), "ユウキの", font=font(76), fill=NAVY)
    d.rectangle([92, 322, 468, 348], fill=YELLOW)
    d.text((92, 248), "AI相談室", font=font(92), fill=NAVY)
    d.text((92, 392), cfg["name"], font=font(54), fill=NAVY)
    if cfg.get("face"):
        face = Image.open(HERE / cfg["face"]).convert("RGB")
        side = min(face.size)
        face = face.crop(((face.width - side) // 2, (face.height - side) // 2,
                          (face.width + side) // 2, (face.height + side) // 2))
        face = face.resize((430, 430), Image.LANCZOS)
        mask = Image.new("L", (430, 430), 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 430, 430], fill=255)
        img.paste(face, (700, 100), mask)
    else:
        d.ellipse([700, 100, 1130, 530], fill=BLUE, outline=INK, width=6)
        d.text((915, 315), cfg.get("initial", "?"), font=font(220),
               fill=(255, 255, 255), anchor="mm")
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
      var el=document.getElementById(href.slice(1));
      if(el&&target!==cfg.default_sub) setTimeout(function(){ el.scrollIntoView({behavior:'smooth'}); },30);
      else if(target!==cfg.default_sub) window.scrollTo({top:0,behavior:'smooth'});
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
  else { showSub(cfg.initial_sub||cfg.default_sub); if(cfg.initial_lane) setActiveLane(cfg.initial_lane); }
  if(location.hash==='#problems'){
    var pe=document.getElementById('problems');
    if(pe) pe.scrollIntoView();
    setActiveLane('#problems');
  }
})();
</script>
"""


def build_page(person, cfg, src):
    others = [p for p in PERSONS if p != person]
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

    # --- 他の相手のボタン・メニュー・本文を丸ごと除去（サービス紹介の欄も本人用には出さない） ---
    for other in others + MENUS:
        html = re.sub(r'<button type="button" class="person-btn[^"]*" data-person="'
                      + other + r'"[^>]*>.*?</button>\n?', "", html, flags=re.S)
        html = re.sub(r'<nav class="navgroup" data-navgroup="' + other + r'"[^>]*>.*?</nav>\n?',
                      "", html, flags=re.S)
        html = re.sub(r'<section class="person-panel" id="person-' + other + r'".*?</section>\n?',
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
    js_cfg = {k: cfg[k] for k in ("default_sub", "hash_sub", "section_map", "lane_sub") if k in cfg}
    for k in ("initial_sub", "initial_lane"):
        if k in cfg:
            js_cfg[k] = cfg[k]
    html = re.sub(r"\n<script>.*?</script>\n", "\n" + SHARE_JS.replace(
        "__CFG__", json.dumps(js_cfg, ensure_ascii=False)) + "\n", html, flags=re.S)

    # --- 漏れ検査 ---
    # 注: 置き場所のスラッグ kenichi-today-5 はURLに残る（名前・内容・合言葉は残さない）
    for other in others:
        other_cfg = PERSONS[other]
        for needle in (other_cfg["name"], other_cfg["token"], other_cfg["face"],
                       f'data-person="{other}"', f'person-{other}'):
            if not needle:
                continue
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
