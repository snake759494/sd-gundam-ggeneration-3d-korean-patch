# cheat.py 쪽 항목... : 본거지에서 디버그 메뉴 실행 (쪽6: 0~6 전체 등록)
import sys,time,struct;sys.path.insert(0,'scripts')
from mem import *;import numpy as np;from PIL import Image
r.set_process(list(r.process_list())[0])
def P(b,w=.45,t=.08): r.set_input(buttons=(b,));time.sleep(t);r.set_input();time.sleep(w)
def S():
    r.save_screenshot('_view/_c.png');return np.array(Image.open('_view/_c.png').convert('RGB')).astype(int)
def tri():
    a=S()[458:474,336:352];return ((a[...,1]>180)&(a[...,0]<140)&(a[...,2]<120)).sum()>8
def settle():
    q=0
    while q<5:
        if tri(): P('A',.5);q=0
        else: q+=1;time.sleep(.7)
def opend(page):
    k=struct.pack('<I',0x406e4c);b=dump(0x14100000,0x100000);p=b.find(k);a=0x14100000+p
    r.write_memory(a+0x11d,b'\1')
    for _ in range(8):
        if r.read_memory(a+0x11f,1)[0]: break
        P('Y',.08,.06);P('Y',.8,.06)
    for _ in range(page): P('R',.35)
    return a
if __name__=='__main__':
    for _ in range(5): P('B',.8)
    settle();pg=int(sys.argv[1])
    for it in map(int,sys.argv[2:]):
        a=opend(pg);print(it,r.read_memory(a+0x118,8).hex())
        for _ in range(it): P('DOWN',.3,.06)
        P('A',1.2);settle()
        if r.read_memory(a+0x11f,1)[0]: P('B',1)
