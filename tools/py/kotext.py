import sys,glob,os,re,struct,json;sys.path.insert(0,'scripts')
import tbl,evs,gl,ck,codechk,fontko
NL=chr(92)+'n'
def norm(s,names=False):
    o=''
    for c in s:
        k=ord(c)
        if 0xff01<=k<=0xff5e and c not in '％＼［］；': c=chr(k-0xfee0)
        elif c=='　' and not names: c=' '
        elif c in '’‘': c="'"
        elif c in '“”': c='"'
        elif c=='—' or c=='–': c='-'
        elif c=='·': c='・'
        elif c==';': c=','
        o+=c
    return o
MAP={}   # jp text (NL form) -> ko
def loadall():
    for p in glob.glob('tr/*_jp.txt'):
        n=os.path.basename(p)[:-7]
        if n=='credit': continue
        K=ck.load(n)
        for i,inf,t in ck.jp(n):
            if int(i) in K: MAP[t]=K[int(i)]
loadall()
chars=set()
enc_map=None
def enc(s):
    out=b''
    for c in s:
        if '가'<=c<='힣':
            chars.add(c); out+=b'\x98\x9f' if enc_map is None else enc_map[c].to_bytes(2,'big')
        elif c=='改': out+=enc('개')
        else:
            try: out+=c.encode('cp932')
            except UnicodeEncodeError: print('인코딩 불가',repr(c),s[:40]); out+=b'?'
    return out
miss={}
ASIS=re.compile('[ぁ-ヿ一-鿿]')
def tr(t,cat=''):
    """t: 일본어(개행 포함) -> 한국어(개행 포함)"""
    crlf='\r\n' in t
    k=t.replace('\r\n',NL).replace('\n',NL)
    n=gl.name(t)
    if n is not None: return norm(n)
    if k in MAP: r=MAP[k].replace(NL,'\n')
    elif not ASIS.search(t): return norm(t) if t.strip() and '□' not in t and '①' not in t and cat!='md' else t
    else:
        if '□' not in t and '①' not in t and t!='dammy': miss.setdefault(cat,set()).add(t)
        return t
    r=norm(r)
    return r.replace('\n','\r\n') if crlf else r
