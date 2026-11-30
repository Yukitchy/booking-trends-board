import sys; sys.path.insert(0,'src')
from trace import *
from text import *
from fontTools.pens.boundsPen import BoundsPen
C={'white':(250,250,250),'green':(0,74,34),'cream':(250,242,226),'orange':(250,148,34)}
cen=list(C.values())
crop=(0,0,354,365)
a=np.array(Image.open('src/lock_src.png').convert('RGB').crop(crop)).astype(float)
lab0=((a[:,:,None,:]-np.array(cen)[None,None])**2).sum(-1).argmin(-1)
cen=[tuple(int(v) for v in np.median(a[lab0==i],axis=0).round()) for i in range(4)]; print(cen)
lab=classify('src/lock_src.png',cen,crop)
W_,G,Cr,O=[lab==i for i in range(4)]
hx=lambda c:'#%02X%02X%02X'%tuple(c)
sil=~W_
lw=ndi.label(W_)[0]; ids=np.unique(np.concatenate([lw[0],lw[-1],lw[:,0],lw[:,-1]])); ids=ids[ids>0]
BG=np.isin(lw,ids); near=ndi.binary_dilation(BG,iterations=9)
G=ndi.binary_opening(G,iterations=3)
Cr=ndi.binary_closing(Cr|O,iterations=3)&~G&~near; O=ndi.binary_closing(O,iterations=3)&~G
Cr=Cr&~O; O=O&~near; sil=~BG
H,W=lab.shape
layers=[(sil,hx(cen[1])),(Cr,hx(cen[2])),(O,hx(cen[3])),(G,hx(cen[1]))]
mark=''.join(layer(*trace(m),c) for m,c in layers)
mh=H//S; mw=W//S
# text
SIZE=205; TRK=[0,-4,-30,0]
d,w=setline(TOP,'食ベメモ',SIZE,TRK)
f=load(TOP);cmap=f.getBestCmap();gs=f.getGlyphSet();bp=BoundsPen(gs);sc=SIZE/f['head'].unitsPerEm
x0=0
for ch in 'ベ': pass
# bbox of whole string via 食 top / モ bottom approx using each glyph
ys=[];xs=[]
x=0
for ch in '食ベメモ':
    bp=BoundsPen(gs);gs[cmap[ord(ch)]].draw(bp);b=bp.bounds
    ys+=[-b[3]*sc,-b[1]*sc];xs+=[x+b[0]*sc,x+b[2]*sc];x+=gs[cmap[ord(ch)]].width*sc+(TRK['食ベメモ'.index(ch)])
top,bot=min(ys),max(ys);left,right=min(xs),max(xs)
gap=40; pad=16
tx=mw+gap-left; ty=mh/2-(top+bot)/2
TW=int(mw+gap+(right-left)+pad)
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {mh}" width="{TW}" height="{mh}">'
svg+=f'<g id="mark">{mark}</g><path id="logotype" transform="translate({tx:.1f},{ty:.1f})" fill="{hx(cen[1])}" d="{d}"/></svg>'
open('tabememo-lockup.svg','w').write(svg);print(TW,mh,'text h',bot-top)
