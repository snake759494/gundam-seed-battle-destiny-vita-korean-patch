"""cont.py 출력 폴더 [시작] [끝]: 녹화한 그림을 모아 한 장으로"""
import sys,glob,os
from PIL import Image
f=sorted(glob.glob('orig/'+sys.argv[2]+'/[0-9]*.png')); a=int(sys.argv[3]) if len(sys.argv)>3 else 0; b=int(sys.argv[4]) if len(sys.argv)>4 else len(f); f=f[a:b]; n=len(f); c=3 if n<=12 else 4; f=f[::max(1,-(-n//24))]
o=Image.new('RGB',(c*480,-(-len(f)//c)*272))
for i,x in enumerate(f): o.paste(Image.open(x).convert('RGB').resize((480,272)),(i%c*480,i//c*272))
o.save('orig/'+sys.argv[1]+'.png'); print(n,o.size)
