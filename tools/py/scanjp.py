import sys,re,zipfile,io;sys.path.insert(0,'scripts')
from cpk import *
from collections import defaultdict
c=CPK()
K8=re.compile(rb'(?:\xe3[\x81-\x83][\x80-\xbf]|[\xe4-\xe9][\x80-\xbf]{2}|\xef\xbc[\x80-\xbf]){4,}')
KS=re.compile(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81[\x40-\x49\x5b]){4,}|(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|[\x88-\x97][\x40-\x7e\x80-\xfc]){6,}')
K16=re.compile(rb'(?:[\x01-\xff]\x30){4,}')
D=defaultdict(lambda:[0,0,0,0,''])
def chk(k,b,nm):
    a=len(K8.findall(b));s=0;u=len(K16.findall(b))
    ms=KS.findall(b);s=len(ms)
    if a or s or u:
        d=D[k];d[0]+=1;d[1]+=a;d[2]+=s;d[3]+=u
        if len(d[4])<90:
            x=K8.search(b); y=KS.search(b)
            d[4]+=nm.split('/')[-1]+':'+(x.group().decode('utf8','replace')[:10] if x else y.group().decode('cp932','replace')[:10] if y else 'u16')+' '
for n,r in c.files.items():
    e=os.path.splitext(n)[1]
    if e in('.acx','.ahx','.adx','.aax','.bctex','.hca','.aix') or 'fcache' in n: continue
    b=c.get(n)
    k=os.path.dirname(n)+' '+e
    if e=='.zip':
        try:
            z=zipfile.ZipFile(io.BytesIO(b))
            for i in z.namelist(): chk('/'.join(n.split('/')[:4])+' ZIP'+os.path.splitext(i)[1],z.read(i),n+'!'+i)
        except Exception as x: chk(k+' badzip',b,n)
    else: chk(k,b,n)
for k,v in sorted(D.items()): print(k,v)
