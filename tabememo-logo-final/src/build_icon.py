import sys; sys.path.insert(0,'src')
from trace import *
import numpy as np
C={'orange':(252,92,0),'cream':(250,242,228),'green':(10,58,18)}
names=list(C); cen=[C[n] for n in names]
# refine centers from big flat regions
a=np.array(Image.open('src/icon_src.png').convert('RGB')).astype(float)
lab0=((a[:,:,None,:]-np.array(cen)[None,None])**2).sum(-1).argmin(-1)
cen=[tuple(np.median(a[lab0==i],axis=0).round().astype(int)) for i in range(3)]; print(cen)
lab=classify('src/icon_src.png',cen)
H,W=lab.shape
O,Cr,G=[lab==i for i in range(3)]
bg=ndi.label(O)[0]; bgid=np.unique(np.concatenate([bg[0],bg[-1],bg[:,0],bg[:,-1]])); bgid=bgid[bgid>0]
BG=np.isin(bg,bgid); nb=O&~BG
hex=lambda c:'#%02X%02X%02X'%tuple(c)
sil=~BG
layers=[(sil,hex(cen[2])),(Cr,hex(cen[1])),(nb,hex(cen[0])),(G,hex(cen[2]))]
out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W//S} {H//S}" width="{W//S}" height="{H//S}"><rect width="{W//S}" height="{H//S}" fill="{hex(cen[0])}"/>']
for m,c in layers:
    d,h=trace(m); out.append(layer(d,h,c))
out.append('</svg>')
open('tabememo-icon.svg','w').write('\n'.join(out)); print('done')
