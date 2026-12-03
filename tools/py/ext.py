import sys,re;sys.path.insert(0,'scripts')
from cpk import *
c=CPK()
for n in c.files:
    if '#fcache' in n: continue
    if re.search(r'\.(bin|dat|tbl|pkd|txd|ofs|esm|prx|ini|bcfnt|txt)$',n):
        p='cpkx/'+n;os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(c.get(n))
