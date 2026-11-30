import sys, re, subprocess, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as ndi
S=4
def classify(path, centers, crop=None):
    im=Image.open(path).convert('RGB')
    if crop: im=im.crop(crop)
    im=im.resize((im.width*S,im.height*S),Image.LANCZOS)
    a=np.array(im).astype(float)
    d=((a[:,:,None,:]-np.array(centers)[None,None,:,:])**2).sum(-1)
    lab=d.argmin(-1)
    # drop speckle: majority-ish smoothing
    lab=ndi.median_filter(lab,size=5)
    return lab
def trace(mask, tmp='/tmp/_m.pbm'):
    h,w=mask.shape
    Image.fromarray(np.where(mask,0,255).astype('uint8')).convert('1').save(tmp)
    svg=subprocess.run(['potrace','-s','-t','80','-a','1.1','-O','0.4','-u','10','-o','-',tmp],capture_output=True,text=True).stdout
    d=' '.join(re.findall(r'<path d="([^"]+)"',svg))
    # potrace -u 10: coords are in 1/10 px, y-up with translate(0,h) scale(.1,-.1)
    return d, h
def layer(d,h,fill):
    return f'<g fill="{fill}" transform="translate(0,{h/S:g}) scale({0.1/S:g},{-0.1/S:g})"><path d="{d}"/></g>'
