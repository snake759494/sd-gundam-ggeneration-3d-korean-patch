import struct,glob,os,sys
sys.path.insert(0,'scripts')
from oplen import OP
JT={0x06:'ibJ',0x07:'J',0x0e:'IJ',0x10:'IJ',0x11:'iIJ'}
SZ={'b':1,'h':2,'i':4,'I':4,'J':4,'f':4}
def parse(b):
    """list of (off,op,size,kind,info); info: string bytes or jump field off"""
    p=0;out=[]
    while p<len(b):
        s=p;op=b[p];p+=1
        if op>=0x54: raise ValueError('op %x @%x'%(op,s))
        sig=JT.get(op,OP[op])
        if sig=='s':
            n=b[p]; out.append((s,op,2+n,'s',b[p+1:p+1+n])); p+=1+n
        else:
            j=None
            for c in sig:
                if c=='J': j=p
                p+=SZ[c]
            out.append((s,op,p-s,'j' if j else '',j))
    return out
def rebuild(b,sub):
    """sub: {index_of_text: newbytes incl NUL}"""
    L=parse(b);o=bytearray();mp={};fix=[];k=0
    for s,op,n,kind,inf in L:
        mp[s]=len(o)
        if op in(0x1d,0x24):
            t=sub.get(k,inf);k+=1
            assert len(t)<256,len(t)
            o+=bytes([op,len(t)])+t
        else:
            if kind=='j': fix.append((len(o)+inf-s,struct.unpack_from('<I',b,inf)[0]))
            o+=b[s:s+n]
    mp[len(b)]=len(o)
    for p,t in fix: struct.pack_into('<I',o,p,mp[t])
    return bytes(o)
if __name__=='__main__':
    ok=bad=txt=jm=0;S={}
    for p in sorted(glob.glob('cpkx/suzuki/mapscript/*/*.bin')):
        b=open(p,'rb').read()
        if len(b)<5: continue
        try:
            L=parse(b); assert rebuild(b,{})==b; ok+=1; txt+=sum(x[1] in(0x1d,0x24) for x in L)
            jm+=sum(x[3]=='j' for x in L); S[os.path.basename(p)[:2]]=S.get(os.path.basename(p)[:2],0)+1
            for x in L:
                if x[1] in(0xb,) and len(x[4])<30 and 0: print(x[4])
        except Exception as e:
            bad+=1
            k=os.path.basename(p)
            if k.startswith('ev') : print(p,len(b),repr(e))
    print(ok,bad,txt,jm,S)
