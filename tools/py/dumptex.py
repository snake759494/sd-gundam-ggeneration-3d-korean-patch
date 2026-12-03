import sys;sys.path.insert(0,'scripts')
from cpk import *; import bctex
from PIL import Image
c=CPK();import re
for n in c.files:
    if n.endswith('.bctex') and not re.match('common/(chara|unit)/|suzuki/(unit_piece|location_chip|minimap)',n):
        p='tex/'+n.replace('/','~')[:-6]+'.png'; os.makedirs('tex',exist_ok=True)
        Image.fromarray(bctex.decode(c.get(n))).save(p)
