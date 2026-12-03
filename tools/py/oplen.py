import struct,re,glob,collections
b=open('exefs/code.bin','rb').read()
T=struct.unpack_from('<84I',b,0x2ace34)
L=[l.split(' ',1) for l in open('dis_int.txt')]
A=[int(x[0],16) for x in L];S=[x[1].strip() for x in L]
starts=sorted(set(T)|{0x3aec04})
SZ={0:('b',1),4:('h',2),8:('i',4),0xc:('B',1),0x10:('H',2),0x14:('I',4),0x18:('f',4),0x1c:('?',4),0x20:('J',0)}
OP={}
for op,h in enumerate(T):
    if h==0x3aec04: OP[op]='';continue
    e=starts[starts.index(h)+1]; i=A.index(h);sig='';pend=None
    while A[i]<e and i<len(A):
        s=S[i]
        m=re.match(r'ldr (r\d|\w+), \[r5, #0x10\]',s)
        if m:
            v=m.group(1)
            for k in range(i+1,i+9):
                q=re.match(r'ldr \w+, \['+v+r'(?:, #(\w+))?\]',S[k])
                if q: sig+=SZ[int(q.group(1) or '0',0)][0]; break
        i+=1
    if op in(0x0b,0x1d,0x24): sig='s'
    OP[op]=sig
if __name__=='__main__':
    for k,v in OP.items(): print(hex(k),v,hex(T[k]))
