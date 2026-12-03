# tour2.py 초 R수:오른쪽수 ... : 저장 상태 3(전 스테이지 클리어, 스테이지 선택)에서 골라 자동 플레이 → _view/t_R_n
import sys,time,subprocess;sys.path.insert(0,'scripts')
from mem import *
import mem
def press(b,w): mem.r.set_input(buttons=(b,));time.sleep(.12);mem.r.set_input();time.sleep(w)
for c in sys.argv[2:]:
    R,k=map(int,c.split(':'))
    for t in range(6):
        try: mem.r.load_state(3);break
        except Exception: time.sleep(3);mem.r=AzaharRPC(timeout=5)
    time.sleep(7);mem.r=AzaharRPC(timeout=5)
    for _ in range(R): press('R',2)
    for _ in range(k): press('RIGHT',1.3)
    press('A',3);mem.r.save_screenshot(f'_view/tt_{R}_{k}.png');press('START',6)
    subprocess.run([sys.executable,'scripts/bot.py',sys.argv[1],f'_view/t_{R}_{k}'])
    print(c,flush=True)
