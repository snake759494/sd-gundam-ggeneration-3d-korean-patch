import sys,json;sys.path.insert(0,'scripts')
import tbl
D='cpkx/common/database/general/'
def col(p,c=0): return [r[c].decode('cp932') for r in tbl.strings(open(p,'rb').read())]
P='cpkx/nakazawa/gallery/profile/sort/'
def u(*ls):
    o=[]
    for l in ls:
        for x in l:
            if x not in o:o.append(x)
    return o
ch=u(col(D+'gg3d_chara.bin'),col(P+'gg3d_prof_chara.bin'))
un=u(col(D+'gg3d_unit.bin'),col(P+'gg3d_prof_ms.bin'),col(D+'gg3d_warship.bin'),col(P+'gg3d_prof_ws.bin'),col('cpkx/suzuki/database/unitpiece/unit_piece.bin'))
un=[x for x in un if x not in ch]
wp=[x for x in u(col(D+'gg3d_weapon_ms.bin'),col(D+'gg3d_weapon_ws.bin'),col(D+'gg3d_mapweapon.bin')) if x not in un+ch]
cv=[x for x in u(col(P+'gg3d_prof_chara.bin',1)) if x not in ch]
md=[x for x in u(col(P+'gg3d_prof_ms.bin',1),col(P+'gg3d_prof_ws.bin',1)) if x not in un]
if __name__=='__main__':
    for k,l in dict(ch=ch,un=un,wp=wp,cv=cv,md=md).items():
        print(k,len(l)); open(f'tr/n_{k}.txt','w',encoding='utf8').write('\n'.join(l))
