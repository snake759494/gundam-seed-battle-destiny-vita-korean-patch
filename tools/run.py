"""run.py 출력 명령...: 키 이름 / w초 / s(찍기) / 키*횟수. 찍은 화면을 두 줄로 이어 orig/출력.png"""
import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu,subprocess
from PIL import Image
H=os.path.dirname(emu.HERE); S=[]; E=[sys.executable,os.path.join(emu.HERE,'emu.py')]
def shot():
    p='%s/orig/_s%d.png'%(H,len(S)); emu.shot(p); S.append(p); time.sleep(1)
import numpy as np
def look(n=None):
    p=H+'/orig/_l.png'; im=emu.shot(p); return im
def same(im,n):
    r=Image.open(H+'/orig/ref/'+n+'.png').convert('RGB'); b=r.getbbox(); a=np.asarray(im.crop(b)).astype(int); c=np.asarray(r.crop(b)).astype(int); return np.abs(a-c).mean()<14
for a in sys.argv[2:]:
    if a[:2]=='u:':      # u:이름[,키] 기준 화면(orig/ref)이 나올 때까지 기다리고 그동안 4초마다 키를 누름
        n,_,k=a[2:].partition(','); T=time.time()
        while time.time()-T<240 and not same(look(),n):
            if k: emu.key(k)
            time.sleep(2 if k else .5)
        print(n,round(time.time()-T),'초'); continue
    if a=='s': shot()
    elif a[:2]=='t:': subprocess.run(E+['text',a[2:]])
    elif a[:2]=='c:': emu.click(emu.hwnd(),*map(int,a[2:].split(',')))
    elif a[0]=='w' and a[1:].replace('.','').isdigit(): time.sleep(float(a[1:]))
    else:
        k,_,n=a.partition('*')
        for _ in range(int(n or 1)): emu.key(k); time.sleep(.1)
if S:
    I=[Image.open(p).convert('RGB') for p in S]; w,h=I[0].size; c=2 if len(I)>1 else 1
    o=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
    for i,x in enumerate(I): o.paste(x,(i%c*w,i//c*h))
    if len(I)>4: o=o.resize((o.width*3//4,o.height*3//4))
    o.save('%s/orig/%s.png'%(H,sys.argv[1]))
    for p in S: os.remove(p)
