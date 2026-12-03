import re
def L(p): return dict(l.rstrip('\n').split('=',1) for l in open(p,encoding='utf8') if '=' in l)
N=L('tr/g_names.txt');X=L('tr/g_suffix.txt')
R=re.compile(r'^(.+?)([［（\[])([^［（\[\]］）]*)([］）\]])$')
def name(s):
    if s in N: return N[s]
    if s.strip('　') in N: return N[s.strip('　')]+'　'
    m=R.match(s)
    if not m: return None
    b=name(m[1]); x=X.get(m[3])
    if b is None or x is None: return None
    return b+m[2]+x+m[4]
if __name__=='__main__':
    for f in('ch','un'):
        for l in open(f'tr/n_{f}.txt',encoding='utf8').read().split('\n'):
            if name(l) is None: print(f,l)
