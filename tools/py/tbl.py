import struct
def load(b):
    st,n,hs,so,nc=struct.unpack_from('<5I',b)
    cols=struct.unpack_from('<%dI'%nc,b,20)
    rows=[]
    for r in range(n):
        rows.append([struct.unpack_from('<I',b,hs+r*st+c)[0] for c in cols])
    return st,n,hs,so,cols,rows
def s(b,so,o):
    e=b.index(0,so+o); return b[so+o:e]
def strings(b):
    st,n,hs,so,cols,rows=load(b)
    return [[s(b,so,o) for o in r] for r in rows]
def rebuild(b,f):
    """f(bytes)->bytes"""
    st,n,hs,so,cols,rows=load(b)
    out=bytearray(b[:so]);pool={};tab=bytearray()
    for r,row in enumerate(rows):
        for c,o in zip(cols,row):
            t=f(s(b,so,o))
            if t not in pool: pool[t]=len(tab);tab+=t+b'\0'
            struct.pack_into('<I',out,hs+r*st+c,pool[t])
    return bytes(out)+bytes(tab)
def lp_load(b):
    n,=struct.unpack_from('<I',b);o=4+8*n;L=[]
    for i in range(n):
        k,l=struct.unpack_from('<II',b,4+8*i);L.append((k,b[o:o+l]));o+=l
    return L
def lp_build(L):
    return struct.pack('<I',len(L))+b''.join(struct.pack('<II',k,len(t)) for k,t in L)+b''.join(t for k,t in L)
