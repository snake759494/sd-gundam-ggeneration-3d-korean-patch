import sys,struct,json,os;sys.path.insert(0,'scripts')
import numpy as np, tex
from bcfnt import parse
from PIL import Image,ImageDraw,ImageFont
FONTS={ # path: (ttf,size,baseline adj,gamma, advance trim)
 'framework/font/font16a':('../NanumSquareNeo-bRg.ttf',13.5,0.62),
 'framework/font/gg_font':('../NanumSquareNeo-bRg.ttf',11.8,0.50),
 'framework/font/gg_font_12p':('../NanumSquareNeo-bRg.ttf',11.8,0.50),
 'framework/font/font16':('../NanumSquareNeo-bRg.ttf',18.5,0.75),
 'iwata/font/ar_font':('tools/galmuri/Galmuri9.ttf',10,1)}
def pool():
    cms=[set(parse(open(f'cpkx/{p}.bcfnt','rb').read())['cmap_d']) for p in FONTS]
    ok=set.intersection(*cms)
    P=[]
    for hi in list(range(0x98,0xa0))+list(range(0xe0,0xeb)):
        for lo in range(0x80,0xfd):
            c=hi<<8|lo
            if c in ok and c>=0x989f: P.append(c)
    return P
def glyph(ch,ft,gamma,cw,ch_h,base,px):
    S=64
    im=Image.new('L',(S,S));d=ImageDraw.Draw(im)
    d.text((16,16+base),ch,font=ft,fill=255,anchor='ls')
    a=np.asarray(im).astype(float)/255
    a=np.clip(a,0,1)**gamma*255
    a=a.astype(np.uint8); xs=np.nonzero(a.max(0)>24)[0]
    adv=ft.getlength(ch)
    if len(xs)==0: return np.zeros((ch_h,0),np.uint8),0,adv
    x0,x1=xs[0],xs[-1]+1
    g=a[16:16+ch_h,x0:x1][:,:cw]
    return g,x0-16,adv
def build(path,mp,ascii_=True):
    ttf,size,gamma=FONTS[path]
    b=bytearray(open(f'cpkx/{path}.bcfnt','rb').read());f=parse(bytes(b))
    ft=ImageFont.truetype(ttf,size)
    cw,ch,cols,rows,sw,sh,ssz=(f[k] for k in('cellw','cellh','cols','rows','sw','sh','sheetsize'))
    t=f['tglp']-8; sdo,=struct.unpack_from('<I',b,t+8+0x14)
    sdo=struct.unpack_from('<I',b,t+0x1c)[0]
    sheets={}
    cm=f['cmap_d']
    # width table location
    def wpos(g):
        o=f['cwdh']
        while o:
            q=o-8;s,e,nx=struct.unpack_from('<HHI',b,q+8)
            if s<=g<=e: return q+0x10+3*(g-s)
            o=nx
    items=[(code,c) for c,code in mp.items()]
    if ascii_: items+=[(i,chr(i)) for i in range(0x21,0x7f)]
    pix='Galmuri' in ttf
    for code,c in items:
        if code not in cm: continue
        g=cm[code]; im,left,adv=glyph(c,ft,gamma,cw,ch,f['baseline'],pix)
        s,k=divmod(g,cols*rows); r,co=divmod(k,cols)
        if s not in sheets: sheets[s]=tex.decode(bytes(b[sdo+s*ssz:sdo+(s+1)*ssz]),sw,sh,11).copy()
        x=co*(cw+1)+1;y=r*(ch+1)+1
        sheets[s][y:y+ch,x:x+cw,3]=0
        sheets[s][y:y+im.shape[0],x:x+im.shape[1],3]=im
        a=min(int(round(adv)),f['width'])
        if '가'<=c<='힣': a=max(a,left+im.shape[1])
        left=max(0,left)
        if left+im.shape[1]>a: left=max(0,a-im.shape[1])
        if path.endswith('/font16'):   # AR/QR 화면은 고정폭으로 늘려 그리므로 원본 폭(20) 유지
            a=20; left=2 if c in '.,!' else max(0,(20-im.shape[1])//2)
        struct.pack_into('<bBB',b,wpos(g),left,im.shape[1],a)
    if ascii_ and not path.endswith('/font16'): struct.pack_into('<bBB',b,wpos(cm[0x20]),0,0,max(3,int(round(ft.getlength('가')*0.36))))
    for c in '「」『』【】［］（）':   # 괄호 여백 줄이기
        k=int.from_bytes(c.encode('cp932'),'big')
        if k in cm and path.endswith('font16a') and c in '「」『』':   # 14px 격자 대사창에서도 쓰므로 여는 쪽은 왼쪽 여백을 남김
            p=wpos(cm[k]);l,gw,a=struct.unpack_from('<bBB',b,p); l=3 if c in '「『' else 1; struct.pack_into('<bBB',b,p,l,gw,l+gw+(1 if l==3 else 3))
        elif k in cm and 'font16' not in path:
            p=wpos(cm[k]);l,gw,a=struct.unpack_from('<bBB',b,p); struct.pack_into('<bBB',b,p,1,gw,min(a,gw+3))
    for s,im in sheets.items(): b[sdo+s*ssz:sdo+(s+1)*ssz]=tex.encode(im,11)
    return bytes(b)
def preview(data,mp,text):
    f=parse(data);cm=f['cmap_d'];W=f['widths'];im=np.zeros((f['cellh']+3,420),np.uint8);x=0
    C={}
    for c in text:
        k=mp.get(c) or (ord(c) if ord(c)<128 else int.from_bytes(c.encode('cp932'),'big'))
        g=cm[k];s,q=divmod(g,f['cols']*f['rows']);r,co=divmod(q,f['cols'])
        if s not in C:C[s]=tex.decode(f['sheets'][s],f['sw'],f['sh'],11)[...,3]
        l,gw,a=W[g];X=co*(f['cellw']+1)+1;Y=r*(f['cellh']+1)+1
        cell=C[s][Y:Y+f['cellh'],X:X+gw]; 
        if x+a+20>420: break
        im[1:1+cell.shape[0],x+l:x+l+gw]=np.maximum(im[1:1+cell.shape[0],x+l:x+l+gw],cell);x+=a
    return im
if __name__=='__main__':
    P=pool();print(len(P),hex(P[0]))
    t='건담의 하얀 악마, 전장으로! 확률 쐈다 흩뿌려 「뉴타입」ABCabc123.?(가깨꿈)'
    mp={c:P[i] for i,c in enumerate(sorted({x for x in t if x>='가'}))}
    R=[]
    for p in FONTS: R.append(preview(build(p,mp),mp,t))
    im=np.concatenate(R);Image.fromarray(im).resize((im.shape[1]*4,im.shape[0]*4),0).save('_view/k.png')
