# cap.py 초 동작... : 동작 후 전투 장면을 연속 캡처 → _view/bs.png
import sys,glob,os;sys.path.insert(0,'scripts');from cheat import *
for b in sys.argv[2:]: P(b,1.6)
F=[];t=time.time()
while time.time()-t<float(sys.argv[1]):
    r.save_screenshot('_view/_c.png');F.append(Image.open('_view/_c.png').convert('RGB').crop((0,0,400,240)).resize((240,144)));time.sleep(.1)
G=[F[0]]
for f in F[1:]:
    if np.abs(np.array(f).astype(int)-np.array(G[-1])).mean()>3: G.append(f)
G=G[:72];C=8;s=Image.new('RGB',(C*240,-(-len(G)//C)*144))
for i,f in enumerate(G): s.paste(f,(i%C*240,i//C*144))
s.save('_view/bs.png');print(len(F),len(G))
