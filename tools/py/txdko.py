# 동방불패 계열 전투 연출의 한자 글자 그림 → 한글 (img_out.pkl 에 덧붙임)
import sys,pickle,io,zipfile,struct;sys.path.insert(0,'scripts')
from cpk import *;import bctex,etcenc,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
FT='../SeoulHangangB.ttf'
def glyph(ch,w,h):
    f=ImageFont.truetype(FT,200);b=f.getbbox(ch,stroke_width=0);m=Image.new('L',(b[2]-b[0],b[3]-b[1]))
    ImageDraw.Draw(m).text((-b[0],-b[1]),ch,font=f,fill=255,stroke_width=0);return m.resize((int(w),int(h)),Image.LANCZOS)
def mask(W,H,ch,box,pad=0):
    x0,y0,x1,y1=box;m=Image.new('L',(W,H));m.paste(glyph(ch,x1-x0-2*pad,y1-y0-2*pad),(x0+pad,y0+pad));return m
def over(a,m,rgb):
    m=np.asarray(m).astype(float)/255;A=a[...,3]/255.;o=m+A*(1-m)
    for c in range(3): a[...,c]=np.where(o>0,(rgb[c]*m+a[...,c]*A*(1-m))/np.maximum(o,1e-6),a[...,c])
    a[...,3]=o*255
def cells(a,L,fill,edge=None,blur=0):
    H,W=a.shape[:2]
    for ch,x0,y0,x1,y1 in L:
        s=a[y0:y1,x0:x1,3]>60;ys=np.nonzero(s.any(1))[0];xs=np.nonzero(s.any(0))[0]
        if len(ys)==0: print('빈칸',ch);continue
        bx=(x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1)
        # 한자가 아주 납작하면 높이를 칸에 맞춤
        if (bx[3]-bx[1])<.75*(bx[2]-bx[0]): bx=(bx[0],max(y0,(y0+y1-(bx[2]-bx[0]))//2),bx[2],min(y1,(y0+y1+(bx[2]-bx[0]))//2))
        a[y0:y1,x0:x1]=0;a[y0:y1,x0:x1,:3]=edge or fill
        m=mask(W,H,ch,bx,2 if edge else (3 if blur else 0))
        if blur: m=m.filter(ImageFilter.GaussianBlur(blur))
        if edge: over(a,m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.6)),edge)
        over(a,m,fill)
def ssd1(a): cells(a,[('강',192,294,280,382),('호',286,290,378,382)],(255,255,255),(70,70,70))
def ssd2(a): cells(a,[('취',4,286,100,384),('무',102,286,186,384),('재',187,286,279,384),('현',281,286,379,384)],(255,255,255),(70,70,70))
def hit3(a):
    cells(a,[('동',0,1,32,31),('서',33,1,64,31),('북',64,1,96,31),('남',97,1,128,31),('중',0,32,32,59),('앙',33,32,64,59)],(255,255,255))
    cells(a,[('불',3,62,102,161),('패',112,62,214,161)],(255,28,12))
def jy(a):
    cells(a,[('십',2,2,64,62),('이',66,2,129,54),('왕',131,2,192,54),('방',194,2,255,58),('패',257,2,314,64),('대',315,2,376,64),('차',2,68,62,152)],(255,255,255))
    cells(a,[('십',72,56,116,100),('이',126,54,171,100),('왕',180,62,226,104),('방',236,72,278,118),('패',288,74,330,120),('대',70,104,114,154),('차',126,102,172,154)],(255,255,255),blur=2)
def ouja(a):
    H,W=a.shape[:2]
    sm=[((36,212,130,326),'L'),((132,212,215,326),'R'),((216,218,302,330),'L'),((304,218,388,330),'R')]
    col=[a[y0:y1,x0:x1][a[y0:y1,x0:x1,3]>200][:,:3].mean(0) for (x0,y0,x1,y1),_ in sm];bb=[]
    for (x0,y0,x1,y1),_ in sm:
        s=a[y0:y1,x0:x1,3]>60;ys=np.nonzero(s.any(1))[0];xs=np.nonzero(s.any(0))[0];bb.append((x0+xs[0],y0+ys[0],x0+xs[-1]+1,y0+ys[-1]+1))
    G={'L':[('왕',156,3,216,60),('자',158,62,212,114),('지',158,116,212,164),('풍',55,94,152,210)],'R':[('동',320,4,380,62),('방',322,66,378,124),('불',244,68,316,134),('패',236,138,340,212)]}
    a[:332,30:392]=0
    for k,L in G.items():
        m=Image.new('L',(W,H))
        for ch,*b in L: m.paste(glyph(ch,b[2]-b[0],b[3]-b[1]),tuple(b[:2]))
        e=m.filter(ImageFilter.MaxFilter(3));from PIL import ImageChops
        over(a,ImageChops.offset(e,2,2).filter(ImageFilter.GaussianBlur(.5)),(255,255,255));over(a,m,(0,0,0))
        box=m.getbbox();src=m.crop(box)
        for (b,c,(_,q)) in zip(bb,col,sm):
            if q==k: t=Image.new('L',(W,H));t.paste(src.resize((b[2]-b[0]-2,b[3]-b[1]-2),Image.LANCZOS),(b[0]+1,b[1]+1));over(a,t,tuple(c))
T={'05440_SsD_1.txd':ssd1,'05440_SsD_2.txd':ssd2,'05440_Hit_3.txd':hit3,'jyuuni_01.txd':jy,'oujyanokaze.txd':ouja}
Z='05190/05190_rat54_v01 05190/05190_rsm54_v01 05200/05200_mat1_b3v1c1 05200/05200_mat1_b3v2c1 05440/05440_atk_b2 05440/05440_atk_b5 05440/05440_mat3_b3v1c1_z 05440/05440_mat3_b3v2c1_z'.split()
def run(out):
    c=CPK();pv={}
    for z in Z:
        n=f'data/battle/scene/unit/{z}.zip';zi=zipfile.ZipFile(io.BytesIO(c.get(n)));bo=io.BytesIO();w=zipfile.ZipFile(bo,'w',zipfile.ZIP_DEFLATED);k=0
        for i in zi.infolist():
            d=zi.read(i)
            if i.filename in T:
                f,W,H=struct.unpack_from('<IHH',d,0x2c);assert f==13
                raw=np.frombuffer(d[0x80:],np.uint8);old=bctex._etc(raw,W,H,True,bctex.MOD);a=old[::-1].copy();T[i.filename](a)
                new=np.ascontiguousarray(a[::-1]);r=etcenc.enc(raw,new,old,W,H,True,bctex.MOD).tobytes();assert len(r)==len(raw)
                d=d[:0x80]+r;k+=1;pv[i.filename]=bctex._etc(np.frombuffer(r,np.uint8),W,H,True,bctex.MOD)[::-1]
            q=zipfile.ZipInfo(i.filename,i.date_time);q.compress_type=i.compress_type;q.external_attr=i.external_attr;w.writestr(q,d)
        w.close();out[n]=bo.getvalue();print(n,k,len(c.get(n)),len(out[n]))
    s=Image.new('RGB',(1560,1040),(70,70,95))
    for j,(k,v) in enumerate(pv.items()): im=Image.fromarray(v.copy());s.paste(im,(j%3*520,j//3*520),im)
    s.save('_view/zz.png')
if __name__=='__main__':
    o=pickle.load(open('img_out.pkl','rb'));run(o);pickle.dump(o,open('img_out.pkl','wb'))
