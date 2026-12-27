"""enc.py [동시 개수]: 바뀐 그림을 미리 GXT로 압축(orig/c에 재사용 저장). build.py 전에 실행"""
import sys,time,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import images
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    t=time.time(); L=list(images.specs()); os.makedirs(images.H+'/orig/c',exist_ok=True)
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 4) as e: list(e.map(images.key1,L))
    print(len(L),'개',round(time.time()-t),'초')
