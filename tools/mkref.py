"""mkref.py 이름 x0 y0 x1 y1 [그림 [x오프셋 y오프셋]]: 기준 화면 저장(그림 없으면 지금 화면)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu
from PIL import Image
H=os.path.dirname(emu.HERE); a=sys.argv; b=tuple(map(int,a[2:6]))
if len(a)>6: i=Image.open(a[6]).convert('RGB'); ox,oy=(int(a[7]),int(a[8])) if len(a)>8 else (0,0)
else: i=emu.shot(H+'/orig/_l.png').convert('RGB'); ox=oy=0
o=Image.new('RGB',(960,544)); o.paste(i.crop((ox+b[0],oy+b[1],ox+b[2],oy+b[3])),b[:2]); o.save(H+'/orig/ref/%s.png'%a[1])
