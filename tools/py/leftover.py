# 최종 데이터에 남은 일본어(가나 2자 이상 연속) 검사
import pickle,re,os,sys
c=pickle.load(open('changes.pkl','rb'))
pat=re.compile(rb'(?:(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]|\x81\x5b|[\x88-\x97][\x40-\x7e\x80-\xfc]|\x98[\x40-\x72]|\x82[\x4f-\x9a]|\x81[\x40-\xac]){3,})')
kana=re.compile('[ぁ-んァ-ヶ]{2,}')
tot={}
def scan(n,b):
    for m in pat.finditer(b):
        try:s=m.group().decode('cp932')
        except:continue
        if len(kana.findall(s)) and len(re.findall('[ぁ-んァ-ヶー]',s))*2>=len(s)*.8: tot.setdefault(n,[]).append((m.start(),s))
for r,d,f in os.walk('cpkx'):
    for x in f:
        p=os.path.join(r,x).replace(chr(92),'/');n=p[5:]
        if re.search(r'\.(bctex|bcstm|bcwav|bcsar|bcfnt|moflex|aac|adx|hca)$',x,re.I):continue
        b=c.get(n) or open(p,'rb').read()
        scan(n,b)
scan('CODE',open('exefs_code_kr.bin','rb').read())
for n,l in sorted(tot.items(),key=lambda t:-len(t[1])):
    print(len(l),n,l[:4])
