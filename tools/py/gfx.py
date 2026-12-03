# gfx.py N : 렌더러 선택 (0 소프트웨어, 1 OpenGL=기본, 2 Vulkan)
import sys,glob,re
f=glob.glob('tools/azahar/*/user/config/qt-config.ini')[0];s=open(f,encoding='utf8').read();n=sys.argv[1]
s=re.sub(r'graphics_api(.)default=\w+',lambda m:'graphics_api'+m[1]+'default='+('true' if n=='1' else 'false'),s)
s=re.sub(r'graphics_api=\d',f'graphics_api={n}',s)
open(f,'w',encoding='utf8',newline='\n').write(s)
