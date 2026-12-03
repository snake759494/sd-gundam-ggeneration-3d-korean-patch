import sys;from PIL import Image
n=sys.argv[2:];c=Image.new('RGB',(400*min(4,len(n)),480*-(-len(n)//4)))
for i,x in enumerate(n): c.paste(Image.open(f'_view/{x}.png').convert('RGB'),(i%4*400,i//4*480))
c.save(f'_view/{sys.argv[1]}.png')
