from imgko import *
import gl
STG=dict(zip((1,2,4,6,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,27,28,31,32,34,35,36,37,39,40,41,42,43,44,45,46,47,48,49,50,51,52,53),
 'オデッサの激戦 ジャブローに散る 宇宙要塞ア・バオア・クー ソロモンの悪夢 ジャブローの風 ホンコン・シティ キリマンジャロの嵐 ゼダンの門 反乱の狼煙 小惑星アクシズ ジブラルタル空域 戦略衛星を叩け ラフレシア・プロジェクト 天使たちの昇天 流血へのシナリオ 決戦の場所南極へ 王国崩壊 リーブラ発進 ウィルゲム離陸 月の宮殿 世界の終わる時 ローエングリンを討て メサイア攻防戦 始まりの交錯 アレルヤ奪還作戦 メメントモリ攻略戦 散りゆく光の中で 未来のために ユニコーンの日 パラオ攻略戦 震える山 河を渡って木立を抜けて ノーラ崩壊 決死の共同戦線 ファーデーンの光と影 胎動する野心 終わらない明日へ 残る命散る命 白い狼 力天使の蜃気楼 リボンズの野望 新時代への序曲 人と神と'.split()))
_S=gl.L('tr/stage.txt')
_GREEN=lambda b:(b[...,1]>150)&(b[...,1]-b[...,0]>70)&(b[...,1]-b[...,2]>30)
def _all(a): 
    ys,xs=np.where(a[...,3]>30);return int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1
def _save(t):
    def f(a): tline(a,(26,32,190,50),t,fill=(0,255,120),ol=(0,24,12),mk=_GREEN,size=11.5)
    return f
def _wide(t,align,**k):
    def f(a):
        b=_all(a); put(a,b,t,align,clear=True,**k)
    return f
def _mapt(t):
    def f(a):   # 오른쪽 정렬이라 왼쪽 여백까지 써서 글자가 작아지지 않게
        b=list(_all(a)); x0=max(0,min(b[0],b[2]-165))
        if b[3]-b[1]!=21: c=(b[1]+b[3])//2; b[1]=max(0,c-10); b[3]=min(a.shape[0],b[1]+21)
        ink=a[b[1]:b[3],x0:b[2],3]>40; ink[0,0]=ink[-1,0]=True
        a[:b[1]]=0; a[b[3]:]=0
        put(a,(x0,b[1],b[2],b[3]),t,'r',ink=ink,ol=(8,12,40),r=1.5,fill=(255,255,255),wt='EB')
    return f
def _stage(a): oput(a,(1,64,25,80),'출격','w',lv=150,fill=(255,255,255))
def _two(ts):
    def f(a):
        b=_all(a); m=a[b[1]:b[3],b[0]:b[2],3]>60
        rr=runs(m.sum(1)>0)
        if len(ts)==2 and len(rr)<2:
            h=(b[3]-b[1])//2; rr=[[0,h],[h,b[3]-b[1]]]
        q=dict(fill=(255,255,70),ol=(10,30,90))
        if len(ts)==1: put(a,b,ts[0],**q);return
        for r,t in zip(rr,ts):
            if t: put(a,(b[0],b[1]+r[0],b[2],b[1]+r[1]),t,**q)
    return f
F2={}
for n,j in STG.items():
    k=_S[j]
    F2['stagetitle%03d'%n]=_wide(k,'c',ol=(16,104,200),r=2.5,wt='H'); F2['G_MAPtitle_%02d'%n]=_mapt(k); F2['iwata~save~tex~sys_savep%02d'%n]=_save(k); F2['stageimage%02d'%n]=_stage
for n in (0,54,55,56,57): F2['iwata~save~tex~sys_savep%02d'%n]=_save('마이 콜로니')
M='기동전사 건담'
for i,t in enumerate([[M],[M,'제08MS소대'],[M+' 0080','포켓 속의 전쟁'],[M+' 0083',None],['기동전사 Z건담'],[M+' ZZ'],[M,'역습의 샤아'],[M+' UC'],[M+' F91'],['기동전사 V건담'],['기동무투전 G건담'],['신기동전기 건담 W'],['신기동전기 건담 W',None],['기동신세기 건담 X'],['∀건담'],[M+' SEED'],[M+' SEED',None],[M+' SEED C.E.73',None],[M+' 00'],[M+' 00','세컨드 시즌'],['극장판 '+M+' 00',None],[M+' AGE'],['기동전사 크로스본 건담'],['기동전사 크로스본 건담','강철의 7인'],['모형전사 건프라 빌더즈','비기닝 G'],['GAME 계열']],1):
    F2['gallery_title_%02d'%i]=_two(t)
for i,t in enumerate(['아　행','카　행','사　행','타　행','나　행','하　행','마　행','야　행','라　행','와　행','높은 금액순','낮은 금액순',None,None,None,'공격력','방어력','기동력','이동력','만　능','우　주','공　중','지　상','수　중'],1):
    if t: F2['sort_title_%02d'%i]=_wide(t,'c')
for i in range(1,6):
    def _c(a,i=i):
        oput(a,(26,3,152,27),'플레이하기 전에','h',align='l')
        if i==2:
            for b,t in (((183,87,218,100),'뒤쪽'),((187,154,213,169),'앞쪽')): tline(a,b,t,align='c',fill=(0,0,0),ol=(255,255,255),mk=lambda q:q.max(2)<110,dil=1)
    F2['ar_caution_%02d'%i]=_c
def _ac(a):
    put(a,(230,78,275,94),'뒤쪽');put(a,(236,96,270,112),'앞쪽')
F2['ar_caution']=_ac
def _qr(a):
    k=dict(fill=(0,0,140),ol=None,mk=lambda b:(b[...,0]<110)&(b[...,1]<130),dil=1,size=13)
    d=[tline(a,(14,9,348,28),'이 상품 전용 QR 코드를 준비해 주세요.',defer=True,**k),tline(a,(14,28,334,46),'유닛과 캐릭터를 얻을 수 있습니다.',defer=True,**k)]
    for x in d:x()
F2['arqr02']=_qr

def _note(a):
    a[16:222,36:368]=(238,238,238,255)
    im=Image.fromarray(a);d=ImageDraw.Draw(im)
    d.text((200,30),'주의',font=ImageFont.truetype(WF['H'],19),fill=(205,60,30),anchor='mm')
    f=ImageFont.truetype(WF['B'],14)
    L=['게임 소프트를 권리자의 허락 없이','인터넷을 통해 전송, 배포하는 것은','*저작권법 제113조 제1항에 반하는 위법 행위*입니다.','또한 저작권법 개정에 따라 2010년 1월부터','위법한 인터넷 전송임을 알면서','다운로드하는 행위도 사적 사용 목적의','복제로 인정되지 않아 위법이 되었습니다.','여러분의 이해와 협력을 부탁드립니다.']
    for i,t in enumerate(L):
        x=48
        for k,s in enumerate(t.split('*')):
            d.text((x,61+21*i),s,font=f,fill=(205,60,30) if k%2 else (105,105,105),anchor='lm');x+=f.getlength(s)
    a[:]=np.array(im)
F2['logo_combine']=_note

_T=[['기동전사 건담'],['기동전사 건담','제08MS소대'],['기동전사 건담 0080','포켓 속의 전쟁'],['기동전사 건담 0083','스타더스트 메모리'],['기동전사 Z건담'],['기동전사 건담 ZZ'],['기동전사 건담','역습의 샤아'],['기동전사 건담 UC'],['기동전사 건담 F91'],['기동전사 V건담'],['기동무투전 G건담'],['신기동전기 건담 W'],['신기동전기 건담 W','엔드리스 왈츠'],['기동신세기 건담 X'],['∀건담'],['기동전사 건담 SEED'],['기동전사 건담 SEED','데스티니'],['기동전사 건담 SEED','스타게이저'],['기동전사 건담 00'],['기동전사 건담 00','세컨드 시즌'],['극장판','기동전사 건담 00'],['기동전사 건담 AGE'],['기동전사','크로스본 건담'],['크로스본 건담','강철의 7인'],['모형전사 건프라 빌더즈','비기닝 G'],['SD건담','G제네레이션 3D']]
for _i,_t in enumerate(_T,1):
    def _lg(a,t=_t,i=_i):
        if sublogo(a,t,10 if a.shape[1]>200 else 8): print('로고 자리 없음',i,a.shape)
    F2['logo_%02d'%_i]=_lg;F2['logofc_%02d'%_i]=_lg
