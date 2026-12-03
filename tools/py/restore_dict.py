"""text/dict/*.txt(해시=한국어)를 사용자의 원본에서 찾은 문자열로 tr/*.txt(원문=한국어) 사전으로 되돌린다.
_work 폴더에서 ext.py, names.py 를 실행한 뒤 쓴다: python scripts/restore_dict.py <저장소>/text/dict"""
import sys,os,re,glob,hashlib
NL=chr(92)+'n'
H=lambda s:hashlib.sha1(('gg3d'+s).encode('utf8')).hexdigest()[:14]
def candidates(tr='tr',sc='scripts',write=True):
    C=set();b=open('exefs/code.bin','rb').read()
    # 실행 파일 문자열
    p=0
    while p<len(b):
        e=b.find(b'\0',p)
        if e<0: break
        if 1<e-p<600:
            for q in [p]+list(range((p+3)&~3,e,4)):
                try: C.add(b[q:e].decode('cp932').replace('\n',NL))
                except UnicodeDecodeError: pass
        p=e+1
    # 스태프롤
    o=0x2e8c64;t=b[o:b.index(0,o)].decode('cp932').replace('\r\n','\n')
    if write: open(tr+'/credit_jp.txt','w',encoding='utf8').write(t)
    for l in t.split('\n'):
        w=l.strip('　 ').split('　')
        for i in range(len(w)):
            for j in range(i+1,len(w)+1): C.add('　'.join(w[i:j]))
    # 이름 표, 이름 뒤 괄호 속 구분
    for f in glob.glob(tr+'/n_*.txt'):
        for s in open(f,encoding='utf8').read().split('\n'):
            C|={s,s.strip('　')}
            while (m:=re.match(r'^(.+?)([［（\[])([^［（\[\]］）]*)([］）\]])$',s)): C|={m[1],m[3]};s=m[1]
            C|=set(re.split(r'[［（\[\]］）]',s))
    for s in list(C):
        if len(s)<60: C|=set(re.split(r'[［（\[\]］）]',s))
    # 그림 글자 라벨(스크립트 안)
    for f in glob.glob(sc+'/spec*.py')+[sc+'/imgko.py']:
        s=open(f,encoding='utf8').read()
        for d in ("['\"|=,]","['\"|=, ]"):
            for x in re.split(d,s): C|={x,x.replace('　','').replace(' ','')}
    return C
if __name__=='__main__':
    C={H(s):s for s in candidates()}
    for f in glob.glob(sys.argv[1]+'/*.txt'):
        o=[];miss=0
        for l in open(f,encoding='utf8'):
            k,v=l.rstrip('\n').split('=',1)
            if k in C: o.append(C[k]+'='+v)
            else: miss+=1
        open('tr/'+os.path.basename(f),'w',encoding='utf8').write('\n'.join(o)+'\n');print(os.path.basename(f),len(o),'못 찾음',miss)
