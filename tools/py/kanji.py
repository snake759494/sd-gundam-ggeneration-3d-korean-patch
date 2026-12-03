# 널로 끝나는 문자열 중 1수준 한자(번역 안 된 한자)가 남은 것
import pickle,re,os
c=pickle.load(open('changes.pkl','rb'))
def walk(s):
    i=0;k=0;n=0
    while i<len(s):
        a=s[i]
        if a<0x80:
            if a<0x20 and a not in(10,13): return None
            i+=1;n+=1;continue
        if i+1>=len(s) or 0xa0<=a<=0xdf: return None
        b=s[i+1]
        if b<0x40 or b==0x7f or b>0xfc or a>0xfc or a==0x80: return None
        if 0x88<=a<=0x97 or (a==0x98 and b<=0x72): k+=1
        i+=2;n+=1
    return k,n
R=[]
def scan(n,b):
    for m in re.finditer(rb'[^\0]{2,600}',b):
        w=walk(m.group())
        if w and w[0]: R.append((n,hex(m.start()),m.group().decode('cp932','replace')))
scan('CODE',open('exefs_code_kr.bin','rb').read())
for r,d,f in os.walk('cpkx'):
    for x in f:
        n=os.path.join(r,x).replace(chr(92),'/')[5:]
        if re.search('foundation/|bcfnt|mapscript/|battle/|btlbg|tmap|dbgmenu',n): continue
        scan(n,c.get(n) or open('cpkx/'+n,'rb').read())
import sys;sys.path.insert(0,'scripts');import evs,glob
for p in glob.glob('cpkx/suzuki/mapscript/*/*.bin'):
    n=p.replace(chr(92),'/')[5:];b=c.get(n) or open(p,'rb').read()
    if len(b)<5: continue
    try:
        for x in evs.parse(b):
            if x[1] in(0x1d,0x24):
                w=walk(x[4].rstrip(b'\0'))
                if w and w[0]: R.append((n,x[0],x[4].decode('cp932','replace')))
    except Exception as e: pass
print(len(R))
for r in R: print(*r)
