"""watch.py 폴더 분 [간격초]: 조작 없이 달라진 화면만 저장"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import emu,numpy as np
D=os.path.dirname(emu.HERE)+'/orig/'+sys.argv[1]; os.makedirs(D,exist_ok=True); E=time.time()+60*float(sys.argv[2]); g=float(sys.argv[3]) if len(sys.argv)>3 else 3; last=None; n=len(os.listdir(D))
while time.time()<E:
    im=emu.shot(D+'/_t.png'); a=np.asarray(im.resize((120,68)).convert('L')).astype(int)
    if last is None or np.abs(a-last).mean()>3: im.save('%s/%04d.jpg'%(D,n),quality=88); n+=1; last=a
    time.sleep(g)
