import struct,mmap,os
import numpy as np
from numba import njit
def utf(b):
    assert b[:4]==b'@UTF'
    size,ro,so,do,nm,nc,rl,nr=struct.unpack('>IIIIIHHI',b[4:32])
    ro&=0xffff
    b=b[8:]
    def S(o): e=b.index(0,so+o); return b[so+o:e].decode('cp932','replace')
    F={0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'Q',7:'q',8:'f',9:'d',10:'I',11:'II'}
    p=24;cols=[]
    def rd(t,p):
        f='>'+F[t];v=struct.unpack_from(f,b,p);n=struct.calcsize(f)
        v=v[0] if t!=11 else v
        return (S(v) if t==10 else v),p+n
    for i in range(nc):
        fl=b[p];no=struct.unpack_from('>I',b,p+1)[0];p+=5;c=None
        if fl&0xf0==0x30: c,p=rd(fl&15,p)
        cols.append((S(no),fl,c))
    rows=[]
    for r in range(nr):
        q=ro+r*rl;d={}
        for n,fl,c in cols:
            s=fl&0xf0
            if s==0x50:
                off=q; v,q=rd(fl&15,q); d[n]=v; d['@'+n]=off+8
            else: d[n]=c if s==0x30 else 0
        rows.append(d)
    return rows
@njit
def _layla(src,out):
    n=out.size-1; pos=src.size-1; bp=0; bl=0
    def_=0
    lens=np.array([2,3,5,8])
    i=n
    # bit reader
    while i>=256:
        # 1 bit
        if bl==0: bp=src[pos];pos-=1;bl=8
        bl-=1
        if (bp>>bl)&1:
            v=0
            for _ in range(13):
                if bl==0: bp=src[pos];pos-=1;bl=8
                bl-=1; v=(v<<1)|((bp>>bl)&1)
            off=v+3; L=3; lv=0
            while True:
                nb=lens[lv] if lv<4 else 8
                v=0
                for _ in range(nb):
                    if bl==0: bp=src[pos];pos-=1;bl=8
                    bl-=1; v=(v<<1)|((bp>>bl)&1)
                L+=v
                if v!=(1<<nb)-1: break
                lv+=1
            for _ in range(L):
                out[i]=out[i+off]; i-=1
                if i<256: break
        else:
            v=0
            for _ in range(8):
                if bl==0: bp=src[pos];pos-=1;bl=8
                bl-=1; v=(v<<1)|((bp>>bl)&1)
            out[i]=v;i-=1
def unlayla(d):
    if d[:8]!=b'CRILAYLA': return d
    us,cs=struct.unpack('<II',d[8:16])
    src=np.frombuffer(d,np.uint8,cs,16)
    out=np.zeros(us+256,np.uint8)
    _layla(src,out)
    out[:256]=np.frombuffer(d,np.uint8,256,16+cs)
    return out.tobytes()
class CPK:
    def __init__(s,path='romfs/data.cpk'):
        s.f=open(path,'rb');s.m=mmap.mmap(s.f.fileno(),0,access=mmap.ACCESS_READ)
        s.h=utf(s.m[16:0x800])[0]
        o=s.h['TocOffset'];assert s.m[o:o+4]==b'TOC '
        s.toco=o;s.base=min(o,s.h['ContentOffset'])
        s.toc=utf(s.m[o+16:o+s.h['TocSize']])
        s.files={(r['DirName']+'/'+r['FileName']).lstrip('/'):r for r in s.toc}
    def raw(s,r):
        o=s.base+r['FileOffset'];return s.m[o:o+r['FileSize']]
    def get(s,n): return unlayla(s.raw(s.files[n]))
