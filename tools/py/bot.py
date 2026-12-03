import sys,time,os;sys.path.insert(0,'scripts');sys.path.insert(0,'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
from PIL import Image,ImageChops
import numpy as np
r=AzaharRPC(timeout=5);D=float(sys.argv[1]);out=sys.argv[2] if len(sys.argv)>2 else '_view/bot';os.makedirs(out,exist_ok=True)
for f in os.listdir(out): os.remove(out+'/'+f)
def press(b,t=.08,w=.5):
    r.set_input(buttons=(b,));time.sleep(t);r.set_input();time.sleep(w)
def shot():
    r.save_screenshot('_view/_b.png');return np.array(Image.open('_view/_b.png').convert('RGB')).astype(int)
def near(c,v,t=45): return abs(c-np.array(v)).max()<t
t0=time.time();n=0;seen=[];idle=0;log={}
while time.time()-t0<D:
    a=shot();top=a[:240]
    g=lambda x,y:top[max(0,y-1):y+2,x-1:x+2].reshape(-1,3).mean(0)
    s='?'
    cm=g(330,31)      # 커맨드 메뉴(맵) 첫 줄 하늘색
    tri=top[228:240,95:122];tri=((tri[...,1]>180)&(tri[...,0]<120)&(tri[...,2]<90)).sum()
    if tri>12: s='talk'
    elif near(g(300,199),(0,150,120),60) and near(g(290,210),(0,150,120),70): s='start'
    elif near(g(333,106),(250,200,10),60): s='counter'
    elif near(g(220,232),(0,60,190),50) and near(g(390,225),(0,60,190),50): s='weapon'
    elif near(g(105,160),(20,120,30),60) and near(g(295,160),(20,120,30),60): s='phase'
    elif near(g(306,31),(0,190,255),70) and near(g(395,120),(20,60,60),70): s='menu'
    elif top.max()<12: s='black'
    elif ((top[40:120,210:265,1]>80)&(top[40:120,210:265,0]<60)&(top[40:120,210:265,2]<80)).mean()>.35: s='unit'
    if near(a[3,218],(255,236,5),40) and near(a[20,5],(255,68,2),40): s='sally'
    rr=top[54:78:3,4:172:6];
    if ((rr[...,0]>190)&(rr[...,1]<110)&(rr[...,2]<120)).mean()>.45: s='battle'
    log[s]=log.get(s,0)+1
    if s in('talk',) or (s=='?' and n%4==0):
        k=top[::8,::8].mean(2) if s!='talk' else top[160:225:3,15:290:3].mean(2)
        if not any(x.shape==k.shape and abs(x-k).mean()<4 for x in seen[-40:]):
            seen.append(k);Image.fromarray(a.astype(np.uint8)).save(f'{out}/{len(seen):03d}_{s[0].replace("?","x")}.png')
    n+=1
    if s!='battle': bt=0
    if s=='talk': press('A',w=.25)
    elif s=='battle':
        bt=globals().get('bt',0)+1
        if bt%9 in(5,6): press('B',w=.4);press('B',w=.4);press('DOWN',w=.4)
        press('A',w=.5);press('Y',w=.7)
    elif s=='start': press('Y',w=1.2)
    elif s in('counter','weapon'): press('A',w=.6)
    elif s=='phase': press('A',w=2)
    elif s=='menu': press('A',w=.7)
    elif s=='unit': idle+=1;press('B',w=.4);press('B',w=.4);press('UP',w=.3);press('UP',w=.3);press('UP',w=.3)
    elif s=='sally':
        press('A',w=1.2);press('START',w=2)
    elif s=='black': time.sleep(.5)
    else:
        idle+=1
        hud=near(g(50,12),(0,90,200),90)
        if idle%6==0: press('START',w=.6);press('A',w=.5)
        else:
            press('B',w=.25);press('B',w=.25);press('UP',w=.25);press('UP' if idle%2 else 'RIGHT',w=.25);press('A',w=.6)
print(log,len(seen))
