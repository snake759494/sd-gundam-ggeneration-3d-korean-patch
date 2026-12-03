import sys,struct,shutil,os;sys.path.insert(0,'scripts')
from cpk import *
def patch(changes,out,src='romfs/data.cpk'):
    """append changed files, fix TOC"""
    c=CPK(src); shutil.copyfile(src,out)
    f=open(out,'r+b'); f.seek(0,2); end=f.tell()
    # @UTF 패킷은 toco+16, 행 오프셋은 utf() 시작 기준
    for n,d in sorted(changes.items()):
        r=c.files[n]
        end=(end+2047)&~2047
        f.seek(end); f.write(d)
        o=c.toco+16
        for k,v,fm in (('@FileSize',len(d),'>I'),('@ExtractSize',len(d),'>I'),('@FileOffset',end-c.base,'>Q')):
            f.seek(o+r[k]); f.write(struct.pack(fm,v))
        end+=len(d)
    pad=(-end)%2048
    f.seek(end); f.write(bytes(pad)); f.close()
