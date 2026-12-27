"""rec.py 폴더 초 [간격]: 화면을 계속 찍어 앞 장과 다르면 orig/폴더/번호.png로 저장"""
import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu,numpy as np
H=os.path.dirname(emu.HERE); D=H+'/orig/'+sys.argv[1]; os.makedirs(D,exist_ok=True); T=time.time()+float(sys.argv[2]); g=float(sys.argv[3]) if len(sys.argv)>3 else 1
n=len(os.listdir(D)); last=None; t=D+'/_t.png'
while time.time()<T:
    im=emu.shot(t); a=np.asarray(im.resize((240,136)).convert('L')).astype(int)
    if last is None or np.abs(a-last).max()>40: im.save('%s/%04d.png'%(D,n)); n+=1; last=a
    time.sleep(g)
if os.path.exists(t): os.remove(t)
print(n)
