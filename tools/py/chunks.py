import sys,glob,os,re,json;sys.path.insert(0,'scripts')
import tbl,evs
G='cpkx/common/database/general/'
def R(p): return [[t.decode('cp932') for t in r] for r in tbl.strings(open(p,'rb').read())]
chara=[r[0] for r in R(G+'gg3d_chara.bin')]
NL=chr(92)+'n'
def write(name,items):
    # items: (text,info)
    with open(f'tr/{name}_jp.txt','w',encoding='utf8') as f:
        for i,(t,inf) in enumerate(items): f.write(f'{i}\t{inf}\t{t}\n' if inf is not None else f'{i}\t{t}\n')
    print(name,len(items),sum(len(t) for t,_ in items))
import struct
def dialog():
    out=[];seen=set()
    for p in sorted(glob.glob('cpkx/suzuki/mapscript/*/ev*.bin')):
        b=open(p,'rb').read()
        if len(b)<5: continue
        who='';st=os.path.basename(os.path.dirname(p))
        for s,op,n,k,inf in evs.parse(b):
            if op in(0x1f,0x1b):
                c=struct.unpack_from('<H',b,s+1)[0]; who=chara[c] if c<len(chara) else '?'
            if op==0x1c: pass
            if op in(0x1d,0x24):
                t=inf.decode('cp932').rstrip('\0')
                if t.endswith('%'): t=t[:-1]
                if t in seen or not t.replace(NL,'').strip(): continue
                seen.add(t); out.append((t,(st+'/'+who.split('［')[0]) if op==0x1d else st+'/해설'))
    return out
def prof(f):
    out=[];seen=set()
    for (k,t),nm in zip(tbl.lp_load(open(f'cpkx/nakazawa/gallery/profile/text/gg3d_prof_{f}.bin','rb').read()),
        [r[0] for r in R(f'cpkx/nakazawa/gallery/profile/sort/gg3d_prof_{f}.bin')][1:]):
        t=t.decode('cp932').rstrip('\0').rstrip(';')
        if not t.strip() or t in seen: continue
        seen.add(t); ls=t.split('\r\n')
        s=''
        for l in ls: s+=l+(NL if l[-1:] in '。」）' and len(l)<24 else '')
        while s.endswith(NL): s=s[:-2]
        out.append((s,nm))
    return out
if __name__=='__main__':
    d=dialog(); n=-(-len(d)//3)
    for i in range(3): write(f'd{i}',d[i*n:(i+1)*n])
    m=[];seen=set()
    for r,nm in zip(R('cpkx/suzuki/database/map_msg/map_msg.bin'),chara):
        for t in r:
            t=t.replace('\n',NL)
            if t not in seen and t!='ナシ': seen.add(t);m.append((t,nm.split('［')[0]))
    write('m0',m)
    A=prof('chara');B=prof('ms')+prof('ws')
    for nm,L,k in(('pc',A,5),('pm',B,5)):
        tot=sum(len(t) for t,_ in L);acc=0;cur=[[] for _ in range(k)]
        for x in L: cur[min(k-1,acc*k//tot)].append(x);acc+=len(x[0])
        for i in range(k): write(f'{nm}{i}',cur[i])
    # UI
    from gl import name
    u=[];seen=set()
    def add(t,inf):
        t=t.replace('\r\n',NL).replace('\n',NL)
        if t in seen or name(t) or not re.search('[ぁ-ヿ一-鿿]',t) or '□' in t or '①' in t: return
        seen.add(t);u.append((t,inf))
    for f,c in(('ability','능력/파츠명'),('bonuslist','보너스명'),('missionlist','미션명'),('navi_guidance','하단 도움말'),('controlnavi','조작 안내'),('sp_command','정신커맨드')):
        for r in R(G+f'gg3d_{f}.bin'):
            for t in r:
                if t!='dammy': add(t,c)
    for r in R('cpkx/iwata/dummy/location.bin'): add(r[0],'지형명')
    def lp(p,c):
        for k,t in tbl.lp_load(open(p,'rb').read()):
            t=t.decode('cp932').rstrip('\0').rstrip(';')
            while t.endswith('\r\n'): t=t[:-2]
            add(t,c)
    lp('cpkx/nakazawa/text/ability/gg3d_ability_txt.bin','능력 설명');lp('cpkx/nakazawa/text/charaability/gg3d_charaability_txt.bin','캐릭터 능력 설명');lp('cpkx/nakazawa/text/damage/gg3d_damage_txt.bin','무장 속성 설명')
    write('u0',u);u=[]
    for r in R('cpkx/suzuki/database/condition/vod_condition.bin'):
        for t in r: add(t,'스테이지 조건')
    write('u1',u);u=[]
    for i in range(1,7): lp(f'cpkx/common/database/comment/gg3d_navi_operator0{i}.bin',f'오퍼레이터{i}')
    write('u2',u);u=[]
    for f,c in(('wp','무장명'),('cv','성우명'),('md','형식/함급')):
        for t in open(f'tr/n_{f}.txt',encoding='utf8').read().split('\n'): add(t,c)
    write('u3',u)
