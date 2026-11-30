from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import glob
TOP=glob.glob('/System/Library/AssetsV2/com_apple_MobileAsset_Font8/*/AssetData/ToppanBunkyuMidashiGothicStdN-ExtraBold.otf')[0]
HIRA='/System/Library/Fonts/ヒラギノ角ゴシック W9.ttc'
def load(p): return TTFont(p,fontNumber=0) if p.endswith('.ttc') else TTFont(p)
def setline(fontpath,text,size,tracking=0):
    f=load(fontpath); cmap=f.getBestCmap(); gs=f.getGlyphSet(); upm=f['head'].unitsPerEm
    sc=size/upm; x=0; ds=[]
    for i,ch in enumerate(text):
        g=cmap[ord(ch)]; pen=SVGPathPen(gs)
        gs[g].draw(TransformPen(pen,(sc,0,0,-sc,x,0))); ds.append(pen.getCommands())
        x+=gs[g].width*sc+(tracking[i] if isinstance(tracking,(list,tuple)) else tracking)
    return ' '.join(ds), x
