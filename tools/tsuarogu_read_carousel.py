# つあろぐ読み物: 場面写真 .phs を案1カルーセル（read/car.css + read/car.js）に包む。
# 新しい読み物ページを作ったら必ず通す: python3 tools/tsuarogu_read_carousel.py tsuarogu-guestbook/read/*.html
# 再実行しても同じ結果（包み済みは触らない）。応急の photo-cap-0612 は役目を終えたので外す（切り取り指定 --op は car.css が読む）
import re,sys
SVG=lambda d:'<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>'%d
BTN=('<button type="button" class="nav pv" data-go="-1" aria-label="前の写真">'+SVG('M15 5l-7 7 7 7')+'</button>'
     '<button type="button" class="nav nx" data-go="1" aria-label="次の写真">'+SVG('M9 5l7 7-7 7')+'</button>')
def wrap(m):
    figs=m.group(2)
    return '<div class="car"><div class="phs trk">'+figs+'</div>'+BTN+'</div>'
def run(s):
    s=re.sub(r'(?<!<div class="car">)<div class="phs"( style="[^"]*")?>((?:<figure[^>]*>.*?</figure>)+)</div>',wrap,s)
    s=re.sub(r'<style id="photo-cap-0612">.*?</style>\n?','',s,flags=re.S)
    if 'class="car"' in s and 'car.css' not in s:
        s=s.replace('</head>','<style id="photo-cap-hero">@media (max-width:640px){.hero{width:min(100%,calc(420px*var(--har,1.333)))}}@media (min-width:1024px){.hero{width:min(100%,calc(520px * var(--har,1.333)),calc(var(--hnw,9999)*1px))}}</style>\n<link rel="stylesheet" href="car.css">\n</head>',1)
        s=s.replace('</body>','<script src="car.js" defer></script>\n</body>',1)
    return s
if __name__=='__main__':
    if not sys.argv[1:]:  # 自己チェック
        t='<head></head><body><div class="phs" style="--rowcap:9px"><figure class="ph" style="--ar:1"><img src="a.jpg"></figure></div></body>'
        a=run(t); assert run(a)==a and a.count('class="car"')==1 and 'car.js' in a and 'rowcap' not in a; print('selftest ok'); sys.exit()
    for f in sys.argv[1:]:
        s=open(f).read(); n=run(s)
        if n!=s: open(f,'w').write(n)
        print(f,n.count('class="car"'))
