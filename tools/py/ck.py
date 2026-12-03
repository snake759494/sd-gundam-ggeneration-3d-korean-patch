# usage: ck.py name  -> 번역 파일 검사
import sys,glob,re
B=chr(92)
def load(n):
    o={}
    for p in sorted(glob.glob(f'tr/{n}_ko*.txt')):
        for l in open(p,encoding='utf-8-sig'):
            l=l.rstrip('\r\n')
            if '\t' in l:
                i,t=l.split('\t',1)
                if i.strip().isdigit(): o[int(i)]=t.strip('\t')
    return o
def jp(n): return [tuple(l.rstrip('\n').split('\t')) for l in open(f'tr/{n}_jp.txt',encoding='utf8')]
def w(s): return sum(.5 if ord(c)<128 else 1 for c in s)
if __name__=='__main__':
    for n in sys.argv[1:]:
        K=load(n);J=jp(n);e=0
        for i,inf,t in J:
            i=int(i);k=K.get(i);m=[]
            if k is None: m=['누락']
            else:
                if re.search('[ぁ-ゖァ-ヺ一-鿿]',k) and not re.fullmatch('.*改.*',k): m.append('가나/한자')
                if '%' in k or B in k.replace(B+'n',''): m.append('금지문자')
                for c in k:
                    if '가'<=c<='힣':
                        try:
                            if len(c.encode('euc-kr'))!=2: m.append('완성형아님 '+c)
                        except UnicodeEncodeError: m.append('완성형아님 '+c)
                    elif ord(c)>127:
                        try: c.encode('cp932')
                        except UnicodeEncodeError: m.append('사용불가문자 '+c)
                if n[0]!='p':
                    a=t.split(B+'n');b=k.split(B+'n')
                    if len(b)>len(a) and not(n[0] in 'dm' and len(b)<=3): m.append('줄수초과')
                    lim=20 if n[0] in 'dm' else max(8,max(map(w,a))*(1.4 if n=='u3' else 1.1)+1)
                    x=max(map(w,b))
                    if x>lim: m.append(f'폭초과 {x}>{lim:.0f}')
            if m:
                e+=1
                if e<=60: print(n,i,', '.join(m),'|',(k or '')[:60])
        print(n,'항목',len(J),'문제',e)
