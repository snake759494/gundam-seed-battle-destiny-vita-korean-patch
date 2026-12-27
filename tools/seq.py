"""seq.py 키...: 키 하나마다 2.5초 뒤 찍어 6장씩 orig/k5.png 한 장으로 (키 앞 -면 찍지 않음)"""
import sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import emu
from PIL import Image
H=os.path.dirname(emu.HERE); ims=[]
def s(): ims.append(emu.shot(H+'/orig/_a.png').convert('RGB').resize((640,363)))
for k in sys.argv[1:]:
    if k=='s': s(); continue
    q=k[0]=='-'; emu.key(k.lstrip('-')); time.sleep(.7 if q else 2.5)
    if not q: s()
o=Image.new('RGB',(1920,363*((len(ims)+2)//3)))
for i,m in enumerate(ims): o.paste(m,(i%3*640,i//3*363))
o.save(H+'/orig/k5.png')
