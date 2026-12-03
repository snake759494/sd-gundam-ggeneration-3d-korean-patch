import sys,numpy as np;sys.path.insert(0,'scripts');sys.path.insert(0,'tools/azahar/azahar-windows-msvc-2127.0.1/scripting')
from AzaharRPC import AzaharRPC
r=AzaharRPC(timeout=5)
def dump(a,n):
    o=bytearray()
    while len(o)<n:
        b=r.read_memory(a+len(o),min(32768,n-len(o)))
        if not b: break
        o+=b
    return bytes(o)
