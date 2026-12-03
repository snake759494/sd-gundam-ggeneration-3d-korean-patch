import sys,pickle,io,zipfile,struct;sys.path.insert(0,'scripts')
from cpk import *;from imgko import *
import spec,bctex,etcenc,tex
c=CPK();out={};done=set();err=[]
for n in c.files:
    if not n.endswith('.bctex'): continue
    k=n.replace('/','~')[:-6];s=k.split('~')[-1]
    f=spec.F.get(k) or (spec.F.get(s) if not(s.startswith('sys_savep')) else None)
    if not f: continue
    b=c.get(n);o=bctex.decode(b);a=o.copy();f(a);done.add(k if k in spec.F else s)
    out[n]=etcenc.encode(b,a)
    q=bctex.decode(out[n]).astype(int);m=a[...,3]>20
    e=np.abs(q-a)[...,:3][m].mean()
    if e>14: err.append((s,round(float(e),1)))
print('그림',len(out),'미사용',set(spec.F)-done,'오차 큼',err[:20])
# 전투 txd
def txd(d,fn):
    f,w,h=struct.unpack_from('<IHH',d,0x2c);a=tex.decode(d[0x80:],w,h,f)[::-1].copy();fn(a);return d[:0x80]+tex.encode(a[::-1],f)+d[0x80+w*h*4:]
def b6(a): put(a,(2,98,232,128),'추격 찬스!',shear=.2)
def b1(a): 
    y=a.shape[0]; put(a,(14,88,162,128),'추격 성공',ol=(0,235,220),r=2,fill=(255,255,255))
Z={}
for n in c.files:
    if n.startswith('data/battle/scene/system/') and n.endswith('zip'):
        z=zipfile.ZipFile(io.BytesIO(c.get(n)));ch=False;bo=io.BytesIO();w=zipfile.ZipFile(bo,'w',zipfile.ZIP_DEFLATED)
        for i in z.infolist():
            d=z.read(i)
            if i.filename in('btl1.txd','btl6.txd'):
                key=(i.filename,d)
                if key not in Z: Z[key]=txd(d,b6 if '6' in i.filename else b1)
                d=Z[key];ch=True
            zi=zipfile.ZipInfo(i.filename,i.date_time);zi.compress_type=i.compress_type;zi.external_attr=i.external_attr;w.writestr(zi,d)
        w.close()
        if ch: out[n]=bo.getvalue();print(n)
for (k,_),d in Z.items():
    f,w,h=struct.unpack_from('<IHH',d,0x2c);Image.fromarray(tex.decode(d[0x80:],w,h,f)[::-1]).save('_view/'+k+'.png')
pickle.dump(out,open('img_out.pkl','wb'))
import txdko;o=pickle.load(open('img_out.pkl','rb'));txdko.run(o);pickle.dump(o,open('img_out.pkl','wb'))
