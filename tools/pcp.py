"""pcp.py 원본 대상 [제외폴더...] : 여러 스레드로 폴더 복사"""
import os,sys,shutil,time
from concurrent.futures import ThreadPoolExecutor
s,d,*ex=sys.argv[1:]; t=time.time(); J=[]
for r,ds,fs in os.walk(s):
    rel=os.path.relpath(r,s).replace('\\','/')
    ds[:]=[x for x in ds if (rel+'/'+x).lstrip('./') not in ex]
    os.makedirs(os.path.join(d,rel),exist_ok=True)
    J+=[(os.path.join(r,f),os.path.join(d,rel,f)) for f in fs]
with ThreadPoolExecutor(8) as e: list(e.map(lambda a:shutil.copyfile(*a),J))
print(len(J),'files',round(time.time()-t,1),'s')
