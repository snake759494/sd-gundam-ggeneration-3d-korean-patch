import sys,re;sys.path.insert(0,'scripts')
import kotext as K,gl
D=gl.L('tr/credit_dict.txt')
T=open('tr/credit_jp.txt',encoding='utf8').read().split('\n')
FW=lambda s:''.join(chr(ord(c)+0xfee0) if 0x21<=ord(c)<0x7f and c not in '.,!?:-' else c for c in s)
W=lambda s:sum(1 if ord(c)<128 else 2 for c in s)
def look(s):
    r=D.get(s) or gl.name(s)
    if r is None and s in K.MAP: r=K.MAP[s]
    if r is None and not K.ASIS.search(s): r=s
    return r
def sp(n): return '　'*(n//2)+' '*(n%2)
out=[]
for l in T:
    if '@' in l or not l.strip('　 '): out.append(l);continue
    # segments with start pos
    body=l.rstrip('　 ');i=len(body)-len(body.lstrip('　 '));parts=body[i:].split('　');pos=i;segs=[];k=0
    while k<len(parts):
        if parts[k]=='': pos+=1;k+=1;continue
        for j in range(len(parts),k,-1):
            s='　'.join(parts[k:j]);r=look(s)
            if r: break
        else: raise SystemExit('? '+l)
        segs.append([pos*2,len(s)*2,FW(K.norm(r))]);pos+=len(s)+1;k=j
    # merge surname+given / 직책-이름 : 인접(한 칸) 이름 병합
    m=segs; jp=[l[x[0]//2:(x[0]+x[1])//2] for x in segs]
    if len(m)>1 and all(len(x)<=4 and x in D for x in jp[-2:]):
        a_,b_=m[-2:]; m=m[:-2]+[[a_[0],b_[0]+b_[1]-a_[0],a_[2]+' '+b_[2]]]
    m=[x+[0] for x in m]
    if len(m)==1:
        p,n,t,_=m[0]; st=max(0,p+(n-W(t))//2); o=sp(st)+t
    else:
        # 마지막 세그먼트는 왼쪽 정렬, 앞은 오른쪽 정렬
        (p,n,t,_),(q,n2,u,_)=m[0],m[-1]
        mid=' '.join(x[2] for x in m[1:-1]); t=t+(' '+mid if mid else '')
        endp=q-2; st=max(0,endp-W(t)); o=sp(st)+t; o+=sp(max(2,q-W(o)))+u
    tot=max(len(l)*2,44) if len(l) else 0
    o=o.rstrip('　 ')
    out.append(o)
s='\n'.join(out);open('tr/credit_ko.txt','w',encoding='utf8').write(s)
print(W(s),W('\n'.join(T)))
if __name__=='__main__': print('\n'.join(x for x in out[4:60]+out[700:800] if x.strip('　')))
