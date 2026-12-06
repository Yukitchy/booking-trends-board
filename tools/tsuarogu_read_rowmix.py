# つあろぐ読み物: 場面写真を案E「横と縦の組み合わせ」の静的行(.xe/.xr/.xp)に焼く（2026-12-06 ユウキ決定）。
# 新しい読み物ページを作ったら必ず通す: python3 tools/tsuarogu_read_rowmix.py tsuarogu-guestbook/read/*.html
# 再実行しても同じ結果（変換済みの場面は触らない）。旧カルーセル(car.css/js)・応急(photo-cap-0612)は外す。
import re,sys
def row(g):
    s=sum(a for _,a,_,_ in g)
    f=''.join('<figure class="xp" style="flex:%.4f 1 0"><img src="%s" alt="" loading="lazy" width="%d" height="%d"></figure>'%(a,src,w,h) for src,a,w,h in g)
    return '<div class="xr" style="--sum:%.4f;--n:%d">%s</div>'%(s,len(g),f)
def layout(ps):
    L=[p for p in ps if p[1]>=1]; P=[p for p in ps if p[1]<1]; gs=[]; k=0
    while L and P:
        gs.append([P.pop(0),L.pop(0)] if k%2 else [L.pop(0),P.pop(0)]); k+=1
    while P: gs.append(P[:3]); del P[:3]
    while L: gs.append(L[:2]); del L[:2]
    if len(gs)>1 and len(gs[-1])==1: gs[-2].append(gs.pop()[0])
    return '<div class="xe">'+''.join(row(g) for g in gs)+'</div>'
BLK=re.compile(r'<div class="car">.*?</button></div>|(?<!class="car">)<div class="phs"[^>]*>(?:<figure[^>]*>.*?</figure>)+</div>',re.S)
def scene(m):
    sc=m.group(0); bl=list(BLK.finditer(sc))
    if not bl: return sc
    ps=[];seen=set()
    for b in bl:
        for src,w,h in re.findall(r'<img src="([^"]+)"[^>]*?width="(\d+)" height="(\d+)"',b.group(0)):
            if src not in seen: seen.add(src); ps.append((src,int(w)/int(h),int(w),int(h)))
    html=layout(ps); first=[True]
    def rep(_):
        if first[0]: first[0]=False; return html
        return ''
    return BLK.sub(rep,sc)
def run(s):
    s=re.sub(r'<article class="scene".*?</article>',scene,s,flags=re.S)
    s=re.sub(r'<style id="photo-cap-0612">.*?</style>\n?','',s,flags=re.S)
    if 'class="xe"' in s:
        s=s.replace('<link rel="stylesheet" href="car.css">','<link rel="stylesheet" href="rowmix.css">').replace('<script src="car.js" defer></script>\n','').replace('<script src="car.js" defer></script>','')
        if 'rowmix.css' not in s: s=s.replace('</head>','<link rel="stylesheet" href="rowmix.css">\n</head>',1)
    return s
if __name__=='__main__':
    if not sys.argv[1:]:
        t='<head><link rel="stylesheet" href="car.css"></head><body><article class="scene"><div class="car"><div class="phs trk"><figure class="ph"><img src="a.jpg" alt="" width="4" height="3"></figure><figure class="ph"><img src="b.jpg" alt="" width="3" height="4"></figure></div><button>x</button></div></article><script src="car.js" defer></script></body>'
        a=run(t); assert run(a)==a and a.count('class="xr"')==1 and 'car.' not in a and 'rowmix.css' in a; print('selftest ok'); sys.exit()
    for f in sys.argv[1:]:
        s=open(f).read(); n=run(s)
        if n!=s: open(f,'w').write(n)
        print(f,n.count('class="xr"'))
