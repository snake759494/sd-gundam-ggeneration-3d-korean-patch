import sys,numpy as np;sys.path.insert(0,'scripts')
import mvenc
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('../NanumSquareNeo-dEb.ttf',15);t='SD건담 G제네레이션 3D'
im=Image.new('RGBA',(400,240));d=ImageDraw.Draw(im);w=d.textlength(t,font=F)
d.text(((400-w)/2,217),t,font=F,fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,255))
o=np.array(im).astype(np.float32);a=o[...,3:]/255
def fn(n,f):
    s=n/60.0
    if s<83.6: return f
    k=a*min(1,(s-83.6)/0.4)
    return (f*(1-k)+o[...,:3]*k).astype(np.uint8)
print(mvenc.encode('romfs/3DS_Convert.moflex','opening_kr.moflex',fn,crf=float(sys.argv[1]),layout=int(sys.argv[2])))
