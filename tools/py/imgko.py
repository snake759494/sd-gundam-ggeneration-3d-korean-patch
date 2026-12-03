import numpy as np,cv2,os,glob
from PIL import Image,ImageDraw,ImageFont
R_='../'
WF={'B':R_+'NanumSquareNeo-cBd.ttf','EB':R_+'NanumSquareNeo-dEb.ttf','H':R_+'NanumSquareNeo-eHv.ttf','R':R_+'NanumSquareNeo-bRg.ttf','S':R_+'SeoulHangangEB.ttf'}
G=[('tools/galmuri/Galmuri7.ttf',8,8),('tools/galmuri/Galmuri9.ttf',10,10),('tools/galmuri/Galmuri11.ttf',12,12)]
JF=ImageFont.truetype('C:/Windows/Fonts/msgothic.ttc',40)
def jw(s): return JF.getlength(s)/40
def runs(v,g=1):
    r=[];i=0;n=len(v)
    while i<n:
        if v[i]:
            j=i
            while j<n and v[j]: j+=1
            if r and i-r[-1][1]<g: r[-1][1]=j
            else: r.append([i,j])
            i=j
        else:i+=1
    return r
def split(colmask,words):
    """colmask: bool columns; words jp list -> list of (x0,x1)"""
    r=runs(colmask);K=len(words);n=len(r)
    if K==1: return [(r[0][0],r[-1][1])]
    if n<K: raise ValueError(f'run {n}<{K} {words}')
    p=[jw(w) for w in words];best=None
    tot=r[-1][1]-r[0][0]
    for s in np.linspace(0.55,1.15,25)*tot/sum(p):
        C=np.full((K+1,n+1),1e9);B=np.zeros((K+1,n+1),int);C[0,0]=0
        for k in range(1,K+1):
            for j in range(k,n+1):
                for i in range(k-1,j):
                    if C[k-1,i]>=1e9: continue
                    w=r[j-1][1]-r[i][0]
                    # 단어 사이 간격 보너스
                    gap=(r[i][0]-r[i-1][1]) if i>0 else 0
                    c=C[k-1,i]+abs(w-p[k-1]*s)-min(gap,8)*0.8
                    if c<C[k,j]: C[k,j]=c;B[k,j]=i
        if best is None or C[K,n]<best[0]:
            o=[];j=n
            for k in range(K,0,-1): i=B[k,j];o.append((r[i][0],r[j-1][1]));j=i
            best=(C[K,n],o[::-1])
    return best[1]
def style(a,ink):
    """안쪽(글자색)·바깥(외곽선)을 거리변환으로 구분"""
    rgb=a[...,:3].astype(np.float32);al=a[...,3]
    m=(al>60)
    dt=cv2.distanceTransform(np.pad(m.astype(np.uint8),2),cv2.DIST_L2,5)[2:-2,2:-2]
    mx=dt[m].max(); inn=m&(dt>=np.percentile(dt[m],72))&(al>150)
    out=m&(dt<=1.3)
    if inn.sum()<4: inn=m
    ci=np.median(rgb[inn],0)
    d=np.linalg.norm(rgb-ci,axis=2)
    if out.any():
        q=out&(d>=np.percentile(d[out],55)); co=np.median(rgb[q],0); oa=float(al[q].mean()/255)
    else: co=ci;oa=1
    D=np.linalg.norm(ci-co)
    if ink.shape[0]<22 and D>=60 and co.sum()>ci.sum()+90 and np.ptp(ci)<70 and np.ptp(co)<70: ci,co=co,ci
    if D<90: return dict(core=m&(al>150),ol=None,r=0,ci=ci)
    if ink.shape[0]<30:
        dd=np.linalg.norm(rgb-co,axis=2); w=m&(al>140)
        q=w&(dd>=np.percentile(dd[w],86)); ci=np.median(rgb[q],0); D=max(np.linalg.norm(ci-co),1)
    v=(co-ci)/D; t=((rgb-ci)@v)/D
    core=m&(t<0.33)&(al>120)
    ring=m&(t>=0.5)
    # 외곽선 두께 = 글자 면적 대비
    mix=core&(cv2.dilate(ring.astype(np.uint8),np.ones((3,3),np.uint8))>0)
    r=float(np.median(dt[mix])-1) if mix.any() else 1
    r=float(np.clip(round(r*2)/2,1,1 if ink.shape[0]<20 else 2 if ink.shape[0]<27 else 4))
    return dict(core=core&(t<0.2) if (core&(t<0.2)).sum()>10 else core,ol=co,r=r,oa=min(1,oa*1.15),ci=ci)
def rowcol(a,core):
    h=a.shape[0];cols=np.zeros((h,3),np.float32);ok=np.zeros(h,bool)
    for y in range(h):
        m=core[y]
        if m.sum()>=2: cols[y]=np.median(a[y,m,:3],0);ok[y]=True
    if not ok.any(): return np.tile(np.array([255,255,255],np.float32),(h,1))
    ys=np.where(ok)[0]
    for c in range(3): cols[:,c]=np.interp(np.arange(h),ys,cols[ys,c])
    k=min(5,h); 
    if k>2: cols=cv2.blur(cols.reshape(h,1,3),(1,3)).reshape(h,3)
    return cols
def glyphs(text,h,w,wt,shear=0,minsx=0.70,S=6):
    """float mask (h',w') fit ink height h and width<=w"""
    f=ImageFont.truetype(WF[wt],120)
    im=Image.new('L',(int(f.getlength(text))+200,220));ImageDraw.Draw(im).text((60,30),text,font=f,fill=255)
    if shear: im=im.transform(im.size,Image.AFFINE,(1,shear,-shear*110,0,1,0),Image.BICUBIC)
    A=np.array(im);ref=Image.new('L',(600,220));ImageDraw.Draw(ref).text((60,30),'한글를',font=f,fill=255)
    ry=np.where(np.array(ref).max(1)>30)[0];yy=np.where(A.max(1)>30)[0];xx=np.where(A.max(0)>30)[0]
    y0=min(ry[0],yy[0]) if any('가'<=c<='힣' for c in text) else yy[0]; y1=max(ry[-1],yy[-1])+1 if any('가'<=c<='힣' for c in text) else yy[-1]+1
    ink=A[y0:y1,xx[0]:xx[-1]+1]
    sc=h/ink.shape[0];tw=ink.shape[1]*sc;sx=min(1,w/tw)
    if sx<minsx: sc*=sx/minsx;sx=minsx
    ow=max(1,int(round(ink.shape[1]*sc*sx)));oh=max(1,int(round(ink.shape[0]*sc)))
    return cv2.resize(ink,(ow*S,oh*S),interpolation=cv2.INTER_AREA).astype(np.float32)/255,ow,oh
def pixel(text,h,w):
    for p,s,hh in (G[::-1]):
        if hh<=h+2:
            f=ImageFont.truetype(p,s)
            if f.getlength(text)<=w+1:
                im=Image.new('L',(int(f.getlength(text))+8,24));ImageDraw.Draw(im).text((2,4),text,font=f,fill=255)
                A=np.array(im);yy=np.where(A.max(1)>0)[0];xx=np.where(A.max(0)>0)[0]
                return (A[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]>127).astype(np.float32)
    return None
def compose(a,x0,y0,core,cols_fn,ol,r,S,alpha=1.0,oa=1.0):
    """core mask at S scale placed with its top-left ink at (x0,y0)"""
    P=int(np.ceil(r))+1
    M=np.pad(core,P*S)
    if ol is not None and r>0:
        k=int(round(r*S));se=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*k+1,2*k+1))
        O=cv2.dilate(M,se)
    else: O=None
    dn=lambda m:m.reshape(m.shape[0]//S,S,m.shape[1]//S,S).mean((1,3))
    c=dn(M)**0.7;o=dn(O)*oa if O is not None else None
    H,W=c.shape;X=x0-P;Y=y0-P
    for y in range(H):
        yy=Y+y
        if not 0<=yy<a.shape[0]: continue
        fc=cols_fn(yy)
        for x in range(W):
            xx=X+x
            if not 0<=xx<a.shape[1]: continue
            ca=c[y,x];oa=o[y,x] if o is not None else 0
            t=max(ca,oa)*alpha
            if t<=0.01: continue
            col=fc*ca+(ol*(1-ca) if ol is not None else 0) if ol is not None else fc
            b=a[yy,xx].astype(np.float32);ba=b[3]/255
            na=t+ba*(1-t); rc=(col*t+b[:3]*ba*(1-t))/max(na,1e-3)
            a[yy,xx,:3]=np.clip(rc,0,255);a[yy,xx,3]=min(255,na*255+.5)
def snap(a,box,g=5):
    """상자에 절반 넘게 들어온 글자 성분은 전체를 포함하도록 상자를 넓힘"""
    x0,y0,x1,y1=box;X0,Y0,X1,Y1=max(0,x0-g),max(0,y0-g),min(a.shape[1],x1+g),min(a.shape[0],y1+g)
    m=(a[Y0:Y1,X0:X1,3]>40).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    ins=np.zeros_like(m);ins[y0-Y0:y1-Y0,x0-X0:x1-X0]=1
    for k in range(1,n):
        cx,cy,cw,ch,ar=st[k]
        if cx<=0 or cy<=0 or cx+cw>=m.shape[1] or cy+ch>=m.shape[0]: continue
        if (ins[lab==k].sum())>0.6*ar:
            x0=min(x0,X0+cx);y0=min(y0,Y0+cy);x1=max(x1,X0+cx+cw);y1=max(y1,Y0+cy+ch)
    return int(x0),int(y0),int(x1),int(y1)
def put(a,box,ko,align='c',wt=None,ink=None,clear=True,shear=0,fit=None,ol=None,fill=None,r=None,minsx=0.7,grow=0):
    """box 안 원본 글자를 지우고 같은 스타일로 한글을 그린다 (투명 배경)"""
    if ink is None: box=snap(a,box)
    x0,y0,x1,y1=box;reg=a[y0:y1,x0:x1].copy()
    if ink is None: ink=reg[...,3]>40
    ys,xs=np.where(ink);by0,by1,bx0,bx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    st=style(reg,ink)
    cy=np.where(st['core'].any(1))[0]
    rc=rowcol(reg,st['core'])
    if by1-by0<24 and st['ol'] is not None: rc=rc*.35+st['ci']*.65
    if fill is not None: rc[:]=fill
    if ol is not None: st['ol']=np.array(ol,np.float32) if ol else None; st['r']=max(st['r'],1) if ol else 0
    if r is not None: st['r']=r
    R=st['r'];
    if clear:
        a[y0:y1,x0:x1]=0
        Y0,Y1,X0,X1=max(0,y0-2),y1+2,max(0,x0-2),x1+2
        q=a[Y0:Y1,X0:X1]; q[q[...,3]<90]=0
    h=(by1-by0)-2*R;w=(bx1-bx0)-2*R
    if fit: w=fit-2*R
    m8=np.pad(st['core'].astype(np.uint8),1);edge=m8&~cv2.erode(m8,np.ones((3,3),np.uint8))
    sw=2*m8.sum()/max(1,edge.sum())
    wt=wt or ('H' if sw>3.6 and h>17 else 'EB')
    S=6;px=None
    if h<9.6: px=pixel(ko,h,w)
    if px is not None:
        core=np.kron(px,np.ones((S,S),np.float32));ow,oh=px.shape[1],px.shape[0]
    else: core,ow,oh=glyphs(ko,h+grow,w,wt,shear,minsx)
    bx=x0+bx0+R+({'l':0,'c':(w-ow)/2,'r':w-ow}[align]);byy=y0+by0+R+(h-oh)/2
    compose(a,int(round(bx)),int(round(byy)),core,lambda yy:rc[min(max(yy-y0,0),len(rc)-1)],st['ol'],R,S,oa=st.get('oa',1))
def rows(a,region,lines,align='c',thr=40,log='',**kw):
    """lines: ['jp=ko|jp=ko',...]"""
    x0,y0,x1,y1=region
    for tt in (thr,60,90,130,170,200,230,250):
        m=a[y0:y1,x0:x1,3]>tt
        rr=[r for r in runs(m.sum(1)>(0 if tt<150 else 1)) if r[1]-r[0]>=5]
        if len(rr)==len(lines): break
    else:
        print(log,'행 수 불일치',len(lines),[(r[0]+y0,r[1]+y0) for r in runs((a[y0:y1,x0:x1,3]>90).sum(1)>0)]); return
    # 그림자까지 포함하도록 행 경계를 이웃 행 중간까지 넓힘
    e=[]
    for i,(p,q) in enumerate(rr):
        lo=(rr[i-1][1]+p+1)//2 if i else 0; hi=(q+rr[i+1][0]+1)//2 if i+1<len(rr) else y1-y0
        e.append((max(lo,p-2),min(hi,q+3)))
    rr=e
    for (ya,yb),l in zip(rr,lines):
        if not l: continue
        it=[w.split('=') if '=' in w else [w,ko(w)] for w in l.split('|')]
        al=a[y0+ya:y0+yb,x0:x1,3];sp=None
        for t2 in (thr,90,130,170,210,245):
            cm=(al>t2).sum(0)>(0 if t2<200 else 1)
            try: sp=split(cm,[i[0] for i in it]);break
            except ValueError as e: err=e
        if sp is None: print(log,err);continue
        sp=[list(q) for q in sp]
        for q in range(len(sp)):
            lo=(sp[q-1][1]+sp[q][0]+1)//2 if q else max(0,sp[q][0]-3)
            hi=(sp[q][1]+sp[q+1][0]+1)//2 if q+1<len(sp) else min(al.shape[1],sp[q][1]+3)
            sp[q]+=[max(lo,sp[q][0]-3),min(hi,sp[q][1]+3)]
        sp=[(q[2],q[3]) for q in sp]
        for (xa,xb),(j,k) in zip(sp,it):
            if k and k!=j: put(a,(x0+xa,y0+ya,x0+xb,y0+yb),k,align,**kw)
def bgfill(a,box,mode,mask=None):
    x0,y0,x1,y1=box;f=a.astype(np.float32);H,W=a.shape[:2]
    if mode=='h':
        L=f[y0:y1,max(0,x0-1)];Rr=f[y0:y1,min(W-1,x1)];t=np.linspace(0,1,x1-x0)[None,:,None]
        return L[:,None]*(1-t)+Rr[:,None]*t
    if mode=='l': return np.repeat(f[y0:y1,max(0,x0-1)][:,None],x1-x0,1)
    if mode=='r': return np.repeat(f[y0:y1,min(W-1,x1)][:,None],x1-x0,1)
    if mode=='v':
        T=f[max(0,y0-1),x0:x1];B=f[min(H-1,y1),x0:x1];t=np.linspace(0,1,y1-y0)[:,None,None]
        return T[None]*(1-t)+B[None]*t
    if mode=='m':  # 행별 중앙값
        return np.repeat(np.median(f[y0:y1,x0:x1],1)[:,None],x1-x0,1)
def oput(a,box,ko,mode='h',align='c',thr=60,dil=1,**kw):
    """불투명 배경 위 글자 교체. mode h/l/r/v/m/i(inpaint)"""
    x0,y0,x1,y1=box
    if mode=='x':   # mk(big)->mask 으로 고른 글자를 inpaint
        P=8;X0,Y0,X1,Y1=max(0,x0-P),max(0,y0-P),min(a.shape[1],x1+P),min(a.shape[0],y1+P)
        big=a[Y0:Y1,X0:X1,:3].copy();q=np.zeros(big.shape[:2],np.uint8);q[y0-Y0:y1-Y0,x0-X0:x1-X0]=1
        m=kw.pop('mk')(big.astype(int)).astype(np.uint8)&q
        ink0=m[y0-Y0:y1-Y0,x0-X0:x1-X0]>0
        m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=dil)&q
        bg=cv2.inpaint(np.ascontiguousarray(big),m*255,3,cv2.INPAINT_TELEA)[y0-Y0:y1-Y0,x0-X0:x1-X0].astype(np.float32)
        bg=np.concatenate([bg,a[y0:y1,x0:x1,3:].astype(np.float32)],2)
    elif mode=='w':   # 흰 글자(+그림자)만 골라 주변으로 메움
        P=6;X0,Y0,X1,Y1=max(0,x0-P),max(0,y0-P),min(a.shape[1],x1+P),min(a.shape[0],y1+P)
        big=a[Y0:Y1,X0:X1,:3].copy();q=np.zeros(big.shape[:2],np.uint8);q[y0-Y0:y1-Y0,x0-X0:x1-X0]=1
        w=(big.min(2)>=kw.pop('lv',165)).astype(np.uint8)&q
        m=cv2.dilate(w,np.ones((3,3),np.uint8),iterations=kw.pop('grow_m',2))&q
        res=big.astype(np.float32).copy()
        for y in range(big.shape[0]):   # 행 방향 보간 (버튼은 가로로 매끈함)
            mm=m[y]>0
            if mm.any() and (~mm).sum()>1:
                xs=np.arange(len(mm))
                for c in range(3): res[y,mm,c]=np.interp(xs[mm],xs[~mm],res[y,~mm,c])
        bg=np.concatenate([res[y0-Y0:y1-Y0,x0-X0:x1-X0],a[y0:y1,x0:x1,3:].astype(np.float32)],2)
    elif mode=='i':
        P=10;X0,Y0,X1,Y1=max(0,x0-P),max(0,y0-P),min(a.shape[1],x1+P),min(a.shape[0],y1+P)
        big=a[Y0:Y1,X0:X1,:3].copy();k=kw.pop('k',9)
        g=cv2.cvtColor(big,cv2.COLOR_RGB2GRAY).astype(np.float32)
        med=np.stack([cv2.medianBlur(big[...,c],2*k+1) for c in range(3)],2).astype(np.float32)
        m=(np.abs(big.astype(np.float32)-med).sum(2)>thr)
        q=np.zeros_like(m);q[y0-Y0:y1-Y0,x0-X0:x1-X0]=True;m&=q
        m=cv2.dilate(m.astype(np.uint8),np.ones((3,3),np.uint8),iterations=dil)&q.astype(np.uint8)
        res=cv2.inpaint(big,m*255,3,cv2.INPAINT_TELEA)
        bg=res[y0-Y0:y1-Y0,x0-X0:x1-X0].astype(np.float32);bg=np.concatenate([bg,a[y0:y1,x0:x1,3:].astype(np.float32)],2)
    else: bg=bgfill(a,box,mode)
    reg=a[y0:y1,x0:x1].copy()
    df=np.abs(reg.astype(np.float32)-bg)[...,:3].sum(2)
    ink=df>thr
    if ink.sum()<6: print('글자 없음',box,ko);return
    tmp=np.zeros_like(a);tmp[y0:y1,x0:x1]=reg;tmp[y0:y1,x0:x1,3]=np.where(ink,255,0)
    a[y0:y1,x0:x1]=np.clip(bg,0,255).astype(np.uint8)
    lay=tmp.copy();put(lay,box,ko,align,ink=ink,**kw)
    # 합성 (원래 알파 유지)
    al=lay[...,3:].astype(np.float32)/255
    a[...,:3]=np.clip(lay[...,:3]*al+a[...,:3]*(1-al),0,255).astype(np.uint8)
    a[...,3]=np.maximum(a[...,3],lay[...,3])
SP='열혼번철집필가각봐저직행노'
def cell(a,cx,cy,ko,w=10,h=10,f='tools/galmuri/Galmuri9.ttf'):
    """정신 커맨드 한 글자 칸"""
    x0=int(round(cx-w/2));y0=int(round(cy-h/2));reg=a[y0:y0+h,x0:x0+w].astype(np.float32)
    lum=reg[...,:3].sum(2);lo=np.percentile(lum,35);hi=np.percentile(lum,93)
    bgc=np.median(reg[lum<=lo],0);fg=reg[lum>=hi].mean(0)
    th=lo+(hi-lo)*0.3
    for y in range(h):
        row=reg[y][lum[y]<th]; c=np.median(row,0) if len(row)>=2 else bgc
        a[y0+y,x0:x0+w]=np.clip(c,0,255)
    ft=ImageFont.truetype(f,10);im=Image.new('L',(16,16));ImageDraw.Draw(im).text((3,2),ko,font=ft,fill=255)
    A=np.array(im);yy=np.where(A.max(1)>0)[0];xx=np.where(A.max(0)>0)[0];A=A[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]>127
    ox=x0+(w-A.shape[1]+1)//2;oy=y0+(h-A.shape[0]+1)//2
    for y,x in zip(*np.where(A)):
        a[oy+y,ox+x,:3]=np.clip(fg[:3],0,255)
def strip(a,cx,cy,pitch=13.6):
    for i,c in enumerate(SP): cell(a,cx+pitch*i,cy,c)

DICT={}
for _l in open('tr/imgdict.txt',encoding='utf8'):
    if '=' in _l: _k,_v=_l.rstrip('\n').split('=',1);DICT[_k]=_v
def ko(j):
    k=j.replace('　','').replace(' ','') if len(j)<6 else j
    r=DICT.get(j) or DICT.get(k)
    if r is None:
        if any('\u3041'<=c<='\u9fff' for c in j): print('사전 없음',j)
        return None
    for q in '　 ':
        if q in j and len(j)==3 and len(r)==2: r=r[0]+q+r[1]
    return r
def glow(a,box,t,h,sig=2.2,dil=2,like=None):
    """box 의 흐릿한 빛 실루엣을 한글 모양으로 다시 만든다. h=글자 높이"""
    x0,y0,x1,y1=box;r=a[y0:y1,x0:x1].copy();al=r[...,3]
    hi=np.median(r[al>=np.percentile(al[al>10],80)],0)[:3];lo=np.median(r[(al>10)&(al<120)],0)[:3] if ((al>10)&(al<120)).any() else hi
    top=al.max()
    ys,xs=np.where(al>40);cx=(xs.min()+xs.max()+1)/2;cy=(ys.min()+ys.max()+1)/2
    S=4;core,ow,oh=glyphs(t,h,xs.max()-xs.min()-8,'EB',S=S)
    M=np.zeros(((y1-y0)*S,(x1-x0)*S),np.float32);X=int((cx-ow/2)*S);Y=int((cy-oh/2)*S)
    M[Y:Y+core.shape[0],X:X+core.shape[1]]=core[:M.shape[0]-Y,:M.shape[1]-X]
    k=dil*S*2+1;M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)));M=cv2.GaussianBlur(M,(0,0),sig*S*0.6)
    m=np.clip(M.reshape(y1-y0,S,x1-x0,S).mean((1,3))*1.25,0,1)
    c=lo*(1-m[...,None])+hi*m[...,None]
    a[y0:y1,x0:x1,:3]=np.clip(c,0,255);a[y0:y1,x0:x1,3]=(m*top)

WHITE=lambda b:(b.min(2)>=165)
YEL=lambda b:(b[...,0]>190)&(b[...,1]>170)&(b[...,2]<150)
WY=lambda b:WHITE(b)|YEL(b)
def tline(a,box,text,align='l',size=None,dil=2,fill=(255,255,255),hi=(255,240,0),ol=(0,16,80),mk=WY,wt='EB',defer=False):
    """튜토리얼 문장: 지우고 [강조] 표시가 있는 한글 문장을 한 줄로 그린다"""
    x0,y0,x1,y1=box;P=8;X0,Y0,X1,Y1=max(0,x0-P),max(0,y0-P),min(a.shape[1],x1+P),min(a.shape[0],y1+P)
    big=a[Y0:Y1,X0:X1,:3].copy();q=np.zeros(big.shape[:2],np.uint8);q[y0-Y0:y1-Y0,x0-X0:x1-X0]=1
    m=mk(big.astype(int)).astype(np.uint8)&q
    ys,xs=np.where(m)
    if len(xs)<10: print('글자 없음',box,text);return (lambda:None)
    ty0,ty1,tx0,tx1=Y0+ys.min(),Y0+ys.max()+1,X0+xs.min(),X0+xs.max()+1
    m=cv2.dilate(m,np.ones((3,3),np.uint8),iterations=dil)
    a[Y0:Y1,X0:X1,:3]=cv2.inpaint(np.ascontiguousarray(big),m*255,3,cv2.INPAINT_TELEA)
    def draw():
        h=size or (11.5 if 10<=ty1-ty0<=15 else min(16,ty1-ty0)); S=6; W=tx1-tx0+6
        for s in np.arange(h*1.12,6,-0.25):
            f=ImageFont.truetype(WF[wt],int(s*S)); plain=text.replace('[','').replace(']','')
            if f.getlength(plain)/S<=W or s<h*0.8: break
        tw=f.getlength(plain)/S; sx=min(1,W/tw)
        M=np.zeros(((ty1-ty0+12)*S,int(tw+10)*S),np.uint8);C=np.zeros_like(M)
        im=Image.fromarray(M);d=ImageDraw.Draw(im);ic=Image.fromarray(C);dc=ImageDraw.Draw(ic)
        x=3*S;on=False;import re as _r
        yy=M.shape[0]//2
        for p in _r.split(r'([\[\]])',text):
            if p=='[':on=True;continue
            if p==']':on=False;continue
            if not p: continue
            d.text((x,yy),p,font=f,fill=255,anchor='lm')
            if on: dc.rectangle((x,0,x+f.getlength(p),M.shape[0]),fill=255)
            x+=f.getlength(p)
        M=np.array(im);C=np.array(ic)
        if sx<1: M=cv2.resize(M,(int(M.shape[1]*sx)//S*S,M.shape[0]),interpolation=cv2.INTER_AREA);C=cv2.resize(C,(M.shape[1],M.shape[0]))
        M=M.astype(np.float32)/255;O=cv2.dilate(M,np.ones((2*S+1,2*S+1),np.uint8)) if ol else M*0
        dn=lambda q_:q_.reshape(q_.shape[0]//S,S,q_.shape[1]//S,S).mean((1,3))
        c=dn(M)**.75;o=dn(O)*.85;k=dn(C.astype(np.float32)/255)[...,None]
        fw=M.shape[1]/S-6
        px=tx0-3 if align=='l' else (tx0+tx1)/2-fw/2-3 if align=='c' else tx1-fw-3
        px=int(round(px));py=int(round((ty0+ty1)/2-M.shape[0]/S/2))
        H,Wd=c.shape
        X0,Y0=max(0,px),max(0,py);X1,Y1=min(a.shape[1],px+Wd),min(a.shape[0],py+H)
        sl=(slice(Y0-py,Y1-py),slice(X0-px,X1-px));r=a[Y0:Y1,X0:X1,:3].astype(np.float32)
        fc=np.array(fill,np.float32)*(1-k)+np.array(hi,np.float32)*k
        r=r*(1-o[sl][...,None])+np.array(ol or (0,0,0),np.float32)*o[sl][...,None]
        r=r*(1-c[sl][...,None])+fc[sl]*c[sl][...,None]
        a[Y0:Y1,X0:X1,:3]=np.clip(r,0,255)

    if defer: return draw
    draw()

def pixmask(t,size):
    f=ImageFont.truetype({8:'tools/galmuri/Galmuri7.ttf',10:'tools/galmuri/Galmuri9.ttf',12:'tools/galmuri/Galmuri11.ttf'}[size],size)
    im=Image.new('L',(int(f.getlength(t))+8,24));ImageDraw.Draw(im).text((2,4),t,font=f,fill=255)
    A=np.array(im)>127;yy=np.where(A.any(1))[0];xx=np.where(A.any(0))[0];return A[yy[0]:yy[-1]+1,xx[0]:xx[-1]+1]
def subtext(a,t,box,size=10,align='c',fill=(255,255,255),ol=(0,0,40)):
    """자막처럼 덧쓰는 작은 글자(외곽선 1px)"""
    m=pixmask(t,size);h,w=m.shape;x0,y0,x1,y1=box
    x={'l':x0,'c':(x0+x1-w)//2,'r':x1-w}[align];y=(y0+y1-h)//2
    M=np.zeros((h+2,w+2),bool);M[1:-1,1:-1]=m;O=cv2.dilate(M.astype(np.uint8),np.ones((3,3),np.uint8))>0
    for yy,xx in zip(*np.where(O)):
        Y,X=y-1+yy,x-1+xx
        if 0<=Y<a.shape[0] and 0<=X<a.shape[1]: a[Y,X]=(*(fill if M[yy,xx] else ol),255)
def sublogo(a,lines,size):
    """로고와 겹치지 않는 빈자리를 찾아 제목 자막을 넣는다"""
    H,W=a.shape[:2];I=cv2.integral((a[...,3]>40).astype(np.uint8));best=None
    one=' '.join(lines);two=lines if len(lines)==2 else None
    if two is None:
        k=one.rfind(' ');two=[one[:k],one[k+1:]] if k>0 else None
    for sz in ((size,) if size==8 else (size,8)):
        for L in [x for x in([one],two) if x]:
            ms=[pixmask(t,sz).shape for t in L];w=max(m[1] for m in ms)+2;h=(sz+1)*len(L)+1
            if w>W or h>H: continue
            for y in range(0,H-h+1):
                for x in range(0,W-w+1,2):
                    o=I[y+h,x+w]-I[y,x+w]-I[y+h,x]+I[y,x]
                    c=o*10+abs(x+w/2-W/2)*.3-(y>H//2)*6+(len(L)-1)*4
                    if best is None or c<best[0]: best=(c,o,sz,L,x,y,w)
        if best and best[1]==0: break
    c,o,sz,L,x,y,w=best
    if o>w*2: return o    # 겹치면 넣지 않음
    for i,t in enumerate(L): subtext(a,t,(x,y+(sz+1)*i,x+w,y+(sz+1)*(i+1)),sz)
    return 0
