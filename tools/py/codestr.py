import re
b=open('exefs/code.bin','rb').read()
L=[]
for l in open('code_sjis.txt',encoding='utf8'):
    a,s=l.rstrip('\n').split(' ',1); L.append(int(a,16))
# refine start: extend search window; list candidates with capacity
S=re.compile(rb'(?:[\x20-\x7e\n]|\x81[\x40-\xac\xb8-\xf7]|\x82[\x4f-\x58\x60-\x79\x81-\x9a\x9f-\xf1]|\x83[\x40-\x96\x9f-\xd6]|\x87[\x40-\x5d]|[\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc])+\0')
out=[]
for m in S.finditer(b):
    t=m.group()[:-1]
    try:u=t.decode('cp932')
    except: continue
    st=m.start()
    if sum('ぁ'<=c<='ヿ' or '０'<=c<='ｚ' or c=='？' for c in u)<2 and not(st>0x309000 and len(u)>=2): continue
    e=m.end(); pad=0
    while e+pad<len(b) and b[e+pad]==0 and (e+pad)%4: pad+=1
    out.append((st,len(t)+pad,u))
open('code_all.txt','w',encoding='utf8').write('\n'.join('%x\t%d\t%s'%(a,c,u.replace(chr(10),chr(92)+'n')) for a,c,u in out))
print(len(out))
