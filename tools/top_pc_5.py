#!/usr/bin/env python3
"""トップページ（animesenseijp.com/）PC版 5案の触れる試作を生成する。
スマホ（999px以下）は今の本番と同じ。PC幅1000px以上だけ各案のCSSで切り替わる。
元：tools/top_pc_5.src.html（2026-12-14取得の本番HTML）"""
import re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'top-pc-5'
SITE = 'https://www.animesenseijp.com'
BOARD = 'https://yukitchy.github.io/booking-trends-board/top-pc-5/'
src = (ROOT / 'tools/top_pc_5.src.html').read_text()

def base(html):
    # 計測タグを外す
    html = re.sub(r'<script async src="https://www.googletagmanager.com[^>]*></script>', '', html)
    html = re.sub(r'<script>\(function\(\)\{const GA4_ID.*?</script>', '', html, flags=re.S)
    html = re.sub(r'<script>\(function\(\)\{const META_PIXEL_ID.*?</script>', '', html, flags=re.S)
    html = re.sub(r'<noscript><img height="1".*?</noscript>', '', html, flags=re.S)
    html = re.sub(r'<link rel="(canonical|alternate|sitemap)"[^>]*>', '', html)
    html = re.sub(r'<meta property="og:[^>]*>|<meta name="twitter:[^>]*>|<meta name="description"[^>]*>', '', html)
    # 相対パスを本番の絶対URLへ
    html = re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{SITE}/', html)
    return html

PLANS = {}


# ---- 共通（1〜5）：PCで本文の幅を980→1200pxに。あわせて本番の320px幅のはみ出し（ヘッダーとフッターの公式リンク列）を359px以下だけ詰める
COMMON = '''
@media (max-width:359px){
 .site-head .in{gap:8px;padding:0 14px}
 .site-head nav{gap:8px}
 .site-head .logo{font-size:14px;white-space:nowrap}
 .site-head .btn-sm{padding:7px 12px}
 .site-foot .official{flex-wrap:wrap}
}
@media (min-width:1000px){
 .wrap{max-width:1200px;padding:0 40px}
 .wrap.narrow{max-width:1200px}
}
'''

PLANS['p1'] = dict(name='予約カード追従', tag='予約カードを右に止め、どこまで読んでもすぐ予約できる', css=COMMON + '''
@media (min-width:1000px){
 :root{--rail:380px}
 .bk-top h2{white-space:nowrap}
 main .wrap,.site-foot .wrap{padding-right:calc(40px + var(--rail) + 48px)}
 .hero-split{grid-template-columns:1fr}
 .hero h1{font-size:56px}
 #book.bk{position:fixed;z-index:40;top:86px;width:var(--rail);right:max(40px,calc((100vw - 1200px)/2 + 40px));max-height:calc(100vh - 110px);overflow:auto;transition:opacity .25s}
 body.p1-foot #book.bk{opacity:0;pointer-events:none}
 .bkbar{display:none!important}
 .wrap.narrow[style]{text-align:left!important}
 .wrap.narrow[style] .lead{margin-left:0!important}
 .reviews{grid-template-columns:1fr 1fr}
 .shelfrow{max-width:none}
}
''', js='''
(()=>{const f=document.querySelector('.site-foot');if(!f)return;new IntersectionObserver(e=>document.body.classList.toggle('p1-foot',e[0].isIntersecting),{rootMargin:'0px 0px -35% 0px'}).observe(f)})();
''')

PLANS['p2'] = dict(name='先生の顔で始める', tag='粗い横長写真をやめ、白地に先生の顔と大見出し。数字は見出しの下に1行', css=COMMON + '''
@media (min-width:1000px){
 .hero.photo{background-image:none;background:#fff}
 .hero.photo:after{display:none}
 .hero:before{mask-image:radial-gradient(60% 90% at 100% 0,#000,#0000 70%)}
 .hero{padding:72px 0 64px}
 .hero-split{grid-template-columns:1.15fr .85fr;gap:64px;align-items:center}
 .hero-split>div:first-child{position:relative;padding-left:0}
 .p2-face{display:flex;align-items:center;gap:16px;margin:0 0 22px}
 .p2-face img{width:96px;height:96px;border-radius:50%;object-fit:cover;border:4px solid var(--ac);box-shadow:0 8px 22px #d93b3133}
 .p2-face b{display:block;font-family:var(--maru);font-size:17px;font-weight:800;color:var(--txt)}
 .p2-face span{display:block;font-size:13.5px;color:var(--sub)}
 .hero .eyebrow{margin-bottom:14px}
 .hero h1{font-size:68px;line-height:1.12;letter-spacing:-.005em}
 .hero .lead{font-size:17.5px;max-width:52ch}
 .proof{background:none;border:0;border-top:1px solid var(--line);border-radius:0;grid-template-columns:repeat(4,1fr);gap:0;margin:44px 0 0;padding-top:26px}
 .proof>div{background:none!important;text-align:left!important;padding:2px 0 2px 28px!important;border-left:1px solid var(--line)}
 .proof>div:first-child{border-left:0;padding-left:0!important}
 .proof>div>div{text-align:left!important;padding:0!important;background:none!important;border:0!important}
 .stat-v{font-size:34px}
 .bk{box-shadow:0 24px 60px #5a1e1924}
 .sec{padding:88px 0}
 .sec h2{font-size:38px}
}
@media (max-width:999px){.p2-face{display:none}}
''', js='', inject=(r'(<p class="eyebrow"[^>]*>★ 5\.0)', r'<div class="p2-face"><img src="https://www.animesenseijp.com/yuuki-face.jpg" width="96" height="96" alt="Yuuki, your teacher"><div><b>Yuuki · Tokyo</b><span>Native Japanese teacher · 1,500+ anime watched</span></div></div>\1'))

PLANS['p3'] = dict(name='授業ノート3枚並べ', tag='レベル切り替えをやめ、初級・中級・上級のノートを横に3枚並べて一目で見せる', css=COMMON + '''
@media (min-width:1000px){
 #notes .notes-split{grid-template-columns:1fr;gap:34px}
 #notes .notes-split>div:first-child{display:grid;grid-template-columns:.9fr 1.1fr;column-gap:56px;align-items:start}
 #notes .notes-split>div:first-child .eyebrow,#notes .notes-split>div:first-child h2{grid-column:1}
 #notes .notes-split>div:first-child .lead{grid-column:2;grid-row:1 / span 2}
 #notes .notes-split>div:first-child .lead+.lead{grid-row:3}
 #notes h2{font-size:38px}
 .notes{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));background:var(--bg-2)}
 .notes>.notes-cap{grid-column:1/-1}
 .notes>.notes-cap .fn{display:none!important}
 .notes>.notes-cap:after{content:"3 students · 3 levels · shared Google Docs";font-size:12px;color:var(--sub);margin-left:6px}
 .notes>.lvsw{display:none}
 .notes .notes-body[data-lv]{display:block!important;max-height:560px;background:#fff;border-right:1px solid var(--line);padding-top:0}
 .notes .notes-body[data-lv]:last-child{border-right:0}
 .notes .notes-body[data-lv]:before{display:block;margin:0 -18px 16px;padding:11px 18px;font-family:var(--maru);font-weight:800;font-size:13px;letter-spacing:.06em;color:#fff;background:var(--ac);position:sticky;top:0;z-index:1}
 .notes .notes-body[data-lv=a]:before{content:"BEGINNER · N5 — Emma, lesson #3";background:#f26b5e}
 .notes .notes-body[data-lv=b]:before{content:"INTERMEDIATE · N4–N3 — Alex, lesson #12";background:var(--ac)}
 .notes .notes-body[data-lv=c]:before{content:"ADVANCED · N2+ — Daniel, lesson #47";background:var(--ac-deep)}
 .notes .ntbl td:first-child{width:38%}
}
''', js='')

PLANS['p4'] = dict(name='2列に詰めて短く', tag='横の空きを使い、先生×質問・最後の予約×ツアーを左右に並べてページを短く', css=COMMON + '''
@media (min-width:1000px){
 main{display:grid;grid-template-columns:1fr 1fr}
 main>*{grid-column:1/-1}
 #teacher,#faq{grid-column:auto}
 #teacher .wrap{max-width:600px;margin:0 0 0 auto;padding:0 28px 0 40px;grid-template-columns:150px 1fr;gap:26px;align-items:start}
 #teacher .face{width:150px}
 #teacher h2{font-size:28px}
 #faq .wrap{max-width:600px;margin:0 auto 0 0;padding:0 40px 0 28px}
 #faq{border-left:1px solid var(--line)}
 #faq h2{font-size:28px}
 #ready{grid-column:auto!important;padding:56px 0!important;background:var(--ac)!important;color:#fff}
 #ready .wrap{max-width:600px!important;margin:0 0 0 auto!important;padding:0 28px 0 40px!important;text-align:left!important}
 #ready h2{color:#fff}
 #ready .lead{color:#ffffffd9!important;margin-left:0!important;margin-bottom:22px!important}
 #ready .btn{background:#fff;color:var(--ac)}
 #tour{grid-column:auto;padding:56px 0!important;display:flex;align-items:center}
 #tour .wrap{max-width:600px;margin:0 auto 0 0;padding:0 40px 0 28px;flex-direction:column;align-items:flex-start;width:100%}
 #stories .wrap{display:grid;grid-template-columns:1fr 1fr;column-gap:56px;align-items:center}
 #stories .wrap>*{grid-column:1}
 #stories .shelfrow{grid-column:2;grid-row:1 / span 4;max-width:none;margin:0}
 .reviews{grid-template-columns:repeat(4,1fr);gap:16px}
 .rv{display:flex;flex-direction:column;gap:10px}
 .rv .bubble{flex:1}
 .rv .bubble:before,.rv .bubble:after{display:none}
 .rv .av{width:48px;height:48px}
 .rv p{font-size:14px}
 .sec{padding:64px 0}
}
''', js='')

PLANS['p5'] = dict(name='左見出し＋目次バー', tag='見出しを左の列に、中身を右の列に。上に目次バーを止めて、どこへでも一発で飛べる', css=COMMON + '''
@media (min-width:1000px){
 .p5-toc{display:block;position:sticky;top:62px;z-index:45;background:#fffffff2;backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
 .p5-toc .wrap{display:flex;gap:6px;align-items:center;height:52px}
 .p5-toc a{font-family:var(--maru);font-weight:800;font-size:13.5px;color:var(--sub);text-decoration:none;padding:7px 14px;border-radius:999px}
 .p5-toc a:hover{color:var(--ac);background:var(--ac-tint)}
 .p5-toc a.go{margin-left:auto;background:var(--ac);color:#fff}
 section[id]{scroll-margin-top:118px}
 .p5 .wrap.p5g{display:grid;grid-template-columns:330px minmax(0,1fr);column-gap:64px;align-items:start}
 .p5 .wrap.p5g>.p5h{position:sticky;top:140px}
 .p5 .wrap.p5g>.p5h .lead{margin-bottom:0}
 .p5 .wrap.p5g h2{font-size:32px;line-height:1.25}
 .p5 #notes .notes-split{grid-template-columns:330px minmax(0,1fr);gap:64px}
 .p5 #notes .notes-split>div:first-child{position:sticky;top:140px}
 .p5 #notes h2{font-size:32px;line-height:1.25}
 .p5 .g3{grid-template-columns:1fr}
 .p5 .g3 .card{display:grid;grid-template-columns:48px 1fr;column-gap:12px;padding:20px 22px}
 .p5 .g3 .card .ico{grid-row:1/3;margin:0;font-size:28px}
 .p5 .shelfrow{max-width:none}
 .p5 #teacher .wrap{grid-template-columns:330px minmax(0,1fr);gap:64px}
 .p5 #teacher .face{width:230px}
}
@media (max-width:999px){.p5-toc{display:none}}
''', js='''
(()=>{if(!matchMedia('(min-width:1000px)').matches)return;document.body.classList.add('p5');
document.querySelectorAll('main>section.sec>.wrap').forEach(w=>{if(w.classList.contains('notes-split')||w.classList.contains('teacher')||w.classList.contains('tour-band')||w.hasAttribute('style'))return;
 const head=[...w.children].filter(c=>c.matches('.eyebrow,h2,.lead'));if(!head.length)return;
 const h=document.createElement('div');h.className='p5h';const b=document.createElement('div');b.className='p5b';
 [...w.children].forEach(c=>(head.includes(c)?h:b).appendChild(c));w.append(h,b);w.classList.add('p5g');});})();
''')

TOC = ('<nav class="p5-toc" aria-label="Sections"><div class="wrap">'
       '<a href="#lesson">Lessons</a><a href="#notes">Notes</a><a href="#stories">Stories</a>'
       '<a href="#reviews">Reviews</a><a href="#teacher">Teacher</a><a href="#faq">FAQ</a>'
       '<a class="go" href="#book">Book a trial · $13</a></div></nav>')

def build(key, p):
    html = base(src)
    title = f'トップページ PC案{key[1]} {p["name"]}（触れる試作）| Anime Sensei' if key != 'p0' else 'トップページ 今のまま（比較用コピー）| Anime Sensei'
    html = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', html)
    meta = (f'<meta name="robots" content="noindex,nofollow">'
            f'<meta name="description" content="{p["tag"]}">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{title.split("|")[0].strip()}">'
            f'<meta property="og:description" content="{p["tag"]}。PC幅で開くと違いが出る試作（スマホは今と同じ）。">'
            f'<meta property="og:url" content="{BOARD}{key}/"><meta property="og:image" content="{BOARD}og-20261214.jpg">'
            f'<meta name="twitter:card" content="summary_large_image">')
    html = html.replace('<meta name="viewport"', meta + '<meta name="viewport"', 1)
    if p['css']:
        html = html.replace('</head>', f'<style>{p["css"]}</style></head>', 1)
    if p.get('inject'):
        a, b = p['inject']; html, n = re.subn(a, b, html, 1); assert n == 1
    # ページ内ジャンプ用のid
    html, n1 = re.subn(r'<section class="sec tint" (data-astro)', r'<section class="sec tint" id="lesson" \1', html, 1)
    html, n2 = re.subn(r'<section class="sec" (data-astro)', r'<section class="sec" id="reviews" \1', html, 1)
    html, n3 = re.subn(r'<section class="sec" (data-astro)', r'<section class="sec" id="ready" \1', html, 1)
    assert n1 == n2 == n3 == 1
    if key == 'p5':
        html = html.replace('</header>', '</header>' + TOC, 1)
    if p['js']:
        html = html.replace('</body>', f'<script>{p["js"]}</script></body>', 1)
    head_note = f'<!--\n  トップページ PC案 {key}「{p["name"]}」（2026-12-14）：{p["tag"]}\n  animesenseijp.com/ の本文をそのまま使い、PC幅1000px以上だけCSSで組み替えた試作。スマホは本番と同じ。\n  本番未反映。リンクは本番へ飛ぶ。計測タグ（GA・Meta Pixel）は外してある。生成：tools/top_pc_5.py\n-->\n'
    html = html.replace('<html', head_note + '<html', 1)
    d = OUT / key; d.mkdir(parents=True, exist_ok=True)
    (d / 'index.html').write_text(html)

for k, p in PLANS.items():
    build(k, p)
print('ok')
