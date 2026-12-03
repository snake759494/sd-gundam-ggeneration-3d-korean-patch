import sys,glob,os,struct,pickle;sys.path.insert(0,'scripts')
import kotext as K,tbl,evs,fontko,codechk
from kotext import tr,enc,NL,MAP,norm
G='common/database/general/'
TBL=[G+f'gg3d_{x}.bin' for x in 'ability bonuslist chara controlnavi mapweapon missionlist navi_guidance sp_command unit warship weapon_ms weapon_ws'.split()]+\
 ['nakazawa/gallery/profile/sort/gg3d_prof_%s.bin'%x for x in('chara','ms','ws')]+['suzuki/database/condition/vod_condition.bin','suzuki/database/map_msg/map_msg.bin','suzuki/database/unitpiece/unit_piece.bin','iwata/dummy/location.bin']
LP=['common/database/comment/gg3d_navi_operator0%d.bin'%i for i in range(1,7)]+['nakazawa/text/ability/gg3d_ability_txt.bin','nakazawa/text/charaability/gg3d_charaability_txt.bin','nakazawa/text/damage/gg3d_damage_txt.bin']
PR=['nakazawa/gallery/profile/text/gg3d_prof_%s.bin'%x for x in('chara','ms','ws')]
def dlg(s):
    s=norm(s)
    return ''.join(chr(ord(c)+0xfee0) if 0x21<=ord(c)<0x7f and c not in '.,!?:-'+chr(39)+chr(34) else c for c in s.replace(NL,chr(1))).replace(chr(1),NL)
def dlgck(s,p):
    ls=s.split(NL);w=max(sum(1 if ord(c)<128 else 2 for c in l) for l in ls);n=sum(1 if ord(c)<128 else 2 for c in s.replace(NL,' '))
    if w>41 or n>126 or len(ls)>4: print('OVER',w,n,len(ls),p[-12:],s)
rd=lambda n:open('cpkx/'+n,'rb').read()
def prof_key(t):
    s=''
    for l in t.split('\r\n'): s+=l+(NL if l[-1:] in '。」）' and len(l)<24 else '')
    while s.endswith(NL): s=s[:-2]
    return s
ADV={}
def cw(c): return ADV.get(c,14 if ord(c)>127 else 7)
def wrap(p,W):
    out=[];cur='';w=0
    for word in p.split(' '):
        ww=sum(map(cw,word))
        if cur and w+cw(' ')+ww>W: out.append(cur);cur=word;w=ww
        elif cur: cur+=' '+word;w+=cw(' ')+ww
        else: cur=word;w=ww
        while w>W:   # 한 단어가 너무 김
            k=0;a=0
            while a+cw(cur[k])<=W: a+=cw(cur[k]);k+=1
            out.append(cur[:k]);cur=cur[k:];w-=a
    if cur: out.append(cur)
    return out
def texts():
    ch={}
    for n in TBL:
        b=rd(n)
        def f(t,n=n):
            s=t.decode('cp932')
            if n.endswith('bonuslist.bin') or 1: r=tr(s,os.path.basename(n))
            return t if r==s else enc(r)
        ch[n]=tbl.rebuild(b,f)
    for n in LP:
        L=[]
        for k,t in tbl.lp_load(rd(n)):
            s=t.decode('cp932'); 
            if not s.endswith(';\0'): L.append((k,t));continue
            s=s[:-2];tail=''
            while s.endswith('\r\n'): s=s[:-2];tail+='\r\n'
            r=tr(s,os.path.basename(n)); 
            d=r.count('\r\n')-s.count('\r\n')
            L.append((max(0,k+d),enc(r+tail+';')+b'\0'))
        ch[n]=tbl.lp_build(L)
    for n in PR:
        L=[]
        for k,t in tbl.lp_load(rd(n)):
            s=t.decode('cp932').rstrip('\0').rstrip(';');key=prof_key(s)
            if not s.strip() or key not in MAP:
                if s.strip(): K.miss.setdefault('prof',set()).add(s[:30])
                L.append((k,t));continue
            ls=[]
            for p in norm(MAP[key]).split(NL): ls+=wrap(p.strip(),334)
            L.append((len(ls),enc(''.join(l+'\r\n' for l in ls)+';')+b'\0'))
        ch[n]=tbl.lp_build(L)
    for p in sorted(glob.glob('cpkx/suzuki/mapscript/*/ev*.bin')):
        b=open(p,'rb').read()
        if len(b)<5: continue
        sub={};k=0
        for s,op,n,kind,inf in evs.parse(b):
            if op in(0x1d,0x24):
                t=inf.decode('cp932').rstrip('\0');e='%' if t.endswith('%') else ''
                t=t[:-1] if e else t
                if t in MAP:
                    q=dlg(MAP[t]); (dlgck(q,p) if op==0x1d and K.enc_map else 0); r=enc(q+e)+b'\0'
                    if len(r)>255: print('대사 너무 김',p,MAP[t]); r=inf
                    sub[k]=r
                elif K.ASIS.search(t): K.miss.setdefault('dlg',set()).add(t)
                k+=1
        if sub: ch[p.replace(os.sep,'/')[5:]]=evs.rebuild(b,sub)
    # code.bin
    b=bytearray(open('exefs/code.bin','rb').read());o=bytes(b);used=set()
    for j,k in sorted(codechk.entries(),key=lambda x:-len(x[0])):
        for p,c in codechk.find(o,j):
            if 0x2e8c64<=p<0x2edd6c or p in used: continue
            if p>=0x308000 and o[p-1]!=0: continue
            if p<0x308000 and p%4: continue
            r=enc(k); 
            if len(r)>c: print('code 초과',k);continue
            used|=set(range(p,p+c)); b[p:p+c]=r+bytes(c-len(r))
    assert b[0x16bbb4:0x16bbb8]==bytes.fromhex('020080e2'); b[0x16bbb4]=1  # 대사창 반각 문자 전진폭 7px
    if os.path.exists('tr/credit_ko.txt'):
        r=enc(open('tr/credit_ko.txt',encoding='utf8').read())
        c=o.index(0,0x2e8c64)-0x2e8c64
        print('credit',len(r),c); 
        if len(r)<=c: b[0x2e8c64:0x2e8c64+c]=r+bytes(c-len(r))
    return ch,bytes(b)
if __name__=='__main__':
    for _ in range(1): texts()
    P=fontko.pool(); cs=sorted(K.chars); print('글자',len(cs),'/',len(P)); assert len(cs)<=len(P)
    K.enc_map={c:P[i] for i,c in enumerate(cs)}
    fonts={f+'.bcfnt':fontko.build(f,K.enc_map) for f in fontko.FONTS}
    f=fontko.parse(fonts['framework/font/font16a.bcfnt'])
    for c,k in K.enc_map.items(): ADV[c]=f['widths'][f['cmap_d'][k]][2]
    for i in range(0x20,0x7f): ADV[chr(i)]=f['widths'][f['cmap_d'][i]][2]
    for c in '「」『』': ADV[c]=f['widths'][f['cmap_d'][int.from_bytes(c.encode('cp932'),'big')]][2]
    K.miss.clear()
    ch,code=texts(); ch.update(fonts)
    if os.path.exists('img_out.pkl'): ch.update(pickle.load(open('img_out.pkl','rb')))
    if os.path.exists('opening_kr.moflex'): ch['iwata/movie/3DS_Convert.moflex']=open('opening_kr.moflex','rb').read()
    for c,s in K.miss.items(): print('미번역',c,len(s),list(s)[:6])
    pickle.dump(ch,open('changes.pkl','wb')); open('exefs_code_kr.bin','wb').write(code)
    print('바뀐 파일',len(ch),sum(map(len,ch.values())))
