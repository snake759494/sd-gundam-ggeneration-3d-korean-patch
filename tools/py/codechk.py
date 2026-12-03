import re
NL=chr(92)+'n'
def klen(s): return sum(1 if ord(c)<128 else 2 for c in s)
def entries():
    for l in open('tr/code.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if '=' in l:
            i=l.index('='); yield l[:i].replace(NL,'\n'),l[i+1:].replace(NL,'\n')
def find(b,jp):
    t=jp.encode('cp932')+b'\0';p=0;R=[]
    while True:
        p=b.find(t,p)
        if p<0: return R
        e=p+len(t);cap=len(t)-1
        if p<0x308000:
            while e%4 and b[e]==0: e+=1;cap+=1
        R.append((p,cap)); p+=1
if __name__=='__main__':
    b=open('exefs/code.bin','rb').read()
    for j,k in entries():
        F=find(b,j)
        if not F: print('없음',j)
        for p,c in F:
            if p>=0x2e8c64 and p<0x2edd6c: print('credit안',j)
            if klen(k)>c: print('초과',hex(p),c,klen(k),k)
            # 앞부분이 한자/가나면 부분일치
            q=b[p-2:p]
            try:
                u=q.decode('cp932')
                if len(u)==1 and 'ぁ'<=u<='鿿' and b[p-1]!=0: print('부분일치?',hex(p),u,j)
            except: pass
