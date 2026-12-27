"""ov.py 폴더 시작 [개수]: 저장된 화면을 5열로 모아 orig/a1.png (까만 화면은 뺌)"""
import sys,glob
from PIL import Image,ImageDraw,ImageStat
f=sorted(glob.glob('orig/%s/[0-9]*.jpg'%sys.argv[1])); s=int(sys.argv[2]); n=int(sys.argv[3]) if len(sys.argv)>3 else 25; L=[]
i=s
while i<len(f) and len(L)<n:
    m=Image.open(f[i]).convert('RGB').resize((384,218),1)
    if ImageStat.Stat(m).stddev[1]>6: L.append((f[i][-8:-4],m))
    i+=1
o=Image.new('RGB',(1920,218*((len(L)+4)//5))); d=ImageDraw.Draw(o)
for k,(t,m) in enumerate(L): p=(k%5*384,k//5*218); o.paste(m,p); d.text((p[0]+4,p[1]+4),t,(255,0,0))
o.save('orig/a1.png'); print('다음',i,'/',len(f))
