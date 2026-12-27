"""last.py 폴더 [시작 [끝]]: 녹화 폴더의 그림 12장(기본 마지막)을 orig/k5.png로"""
import sys,glob
from PIL import Image
f=sorted(glob.glob('orig/%s/*.jpg'%sys.argv[1])); f=f[int(sys.argv[2]):int(sys.argv[3])] if len(sys.argv)>3 else f[-12:]
c=3 if len(f)<=12 else 5 if len(f)<=30 else 6; w=1440//c if c==3 else 1920//c; h=w*17//30; o=Image.new('RGB',(w*c,h*-(-len(f)//c)))
for i,x in enumerate(f): o.paste(Image.open(x).resize((w,h),1),(i%c*w,i//c*h))
o.save('orig/k5.png'); print(len(f),f[-1])
