# 役目終了（2026-12-06 案1カルーセルに置換・tools/tsuarogu_read_carousel.py）。再実行しないこと
# 応急(656本決定まで): 写真の巨大化防止。再実行しても同じ結果になる
import re,sys
H_PC=440  # PC/タブレットの写真1行の高さ上限(px)
CSS='''<style id="photo-cap-0612">
/* 2026-12-06 応急（656本決定まで）: 写真を巨大化させない。切り取り・回転はしない。
   PC/タブレット: 1行の高さ上限は生成済み --rowcap を「行高440px相当」に詰め直して実現。
   スマホ: 1枚目（全幅）と単体写真は高さ420pxまで。縦長はそのぶん細くして中央に置く */
/* 天井写真の切り取り位置（Pamela編 025/046）。この2枚だけ cover で下寄せ */
.scene .phs .ph.crop img{object-fit:cover;object-position:var(--op,50% 50%)}
@media (max-width:640px){
  .scene .phs{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
  .scene .phs .ph{min-width:0}
  .scene .phs .ph:first-child,.scene .phs .ph:only-child{width:min(100%,calc(var(--ar)*420px));justify-self:center}
  .hero{width:min(100%,calc(420px*var(--har,1.333)))}
}
@media (min-width:1024px){
  .hero{width:min(100%,calc(520px * var(--har,1.333)),calc(var(--hnw,9999)*1px))}
}
</style>'''
# 天井が大きく人物が下に寄る写真は、上を切って下寄せで見せる（src: (新しい縦横比, object-position)）
CROPS={'img/pamela/025.jpg':(1.0,'50% 100%'),'img/pamela/046.jpg':(0.75,'50% 80%')}
def crop_row(m):
    row=m.group(0)
    if not any(k in row for k in CROPS): return row
    figs=re.findall(r'<figure class="ph"[^>]*><img src="([^"]+)"[^>]*></figure>',row)
    ars_old=re.findall(r'--ar:([\d.]+)',row)
    new=[CROPS[src][0] if src in CROPS else float(a) for src,a in zip(figs,ars_old)]
    ars=sum(new); i=iter(new)
    row=re.sub(r'--ar:[\d.]+;--ars:[\d.]+',lambda k:'--ar:%.4f;--ars:%.4f'%(next(i),ars),row)
    for src,(ar,op) in CROPS.items():
        row=row.replace('<figure class="ph" style="--ar:%.4f'%ar+';--ars:%.4f;--gapn:'%ars, 'TMP',0)  # no-op guard
        row=re.sub(r'<figure class="ph" style="([^"]*)"><img src="%s"'%re.escape(src),r'<figure class="ph crop" style="\1;--op:%s"><img src="%s"'%(op,src),row)
    return row.replace('"--op','--op').replace(';;',';')
for f in sys.argv[1:]:
    s=open(f).read()
    if 'class="ph crop"' not in s: s=re.sub(r'<div class="phs"[^>]*>(?:<figure[^>]*><img[^>]*></figure>)+</div>',crop_row,s)
    s=re.sub(r'<style id="photo-cap-0612">.*?</style>','',s,flags=re.S)
    def fix(m):
        tag,body=m.group(1),m.group(2)
        ars=float(re.search(r'--ars:([\d.]+)',body).group(1))
        n=body.count('<figure'); gap=14*(n-1)
        cap=round(ars*H_PC+gap)
        tag=re.sub(r'--rowcap:[\d.]+px',lambda k:'--rowcap:%dpx'%min(int(re.search(r'[\d.]+',k.group(0)).group(0).split('.')[0]),cap),tag)
        return tag+body
    s=re.sub(r'(<div class="phs" style="[^"]*">)(.*?</div>)',fix,s)
    s=s.replace('</head>',CSS+'\n</head>',1)
    open(f,'w').write(s)
    print(f,'ok')
