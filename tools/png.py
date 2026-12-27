"""png.py: apk에서 바로 읽어 고유 그림을 orig/png/로. 이어하기 가능"""
import sys,os,mmap,pickle,hashlib,time; sys.path.insert(0,'tools'); import gxt,apk
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
SK=('model/','shader/','effect/')
def jobs():
    J=[];S=set()
    for n in ('data','mission'):
        d=open(apk.D+n+'.apk','rb'); m=mmap.mmap(d.fileno(),0,access=1); F={a:o for a,p,o,s in apk.fsls(m)}
        for _,k,nm,p,fl,o,s,z in pickle.load(open('orig/ls_%s.pkl'%n,'rb')):
            r=nm[5:] if nm.startswith('data/') else nm
            if not nm.endswith('.gxt') or r.startswith(SK) or '/ms_vs/' in r or r in S: continue
            S.add(r); J.append((n,o+(F[k] if k else 0),z,s,'orig/png/'+r[:-4].replace('/','~')+'.png'))
    return J
M={}
def go(a):
    n,o,z,s,q=a
    if os.path.exists(q): return
    if n not in M: f=open(apk.D+n+'.apk','rb'); M[n]=mmap.mmap(f.fileno(),0,access=1)
    try:
        b=M[n][o:o+z]; b=apk.zlib.decompress(b) if z else M[n][o:o+s]; Image.fromarray(gxt.dec(b)).save(q+'.t','PNG',compress_level=1); os.replace(q+'.t',q)
    except Exception as e: return q+' '+repr(e)
if __name__=='__main__':
    t=time.time(); J=jobs(); os.makedirs('orig/png',exist_ok=True); print(len(J),'그림',round(time.time()-t,1),'s',flush=True)
    with ProcessPoolExecutor(5) as e: R=[x for x in e.map(go,J,chunksize=8) if x]
    print('오류',len(R),R[:8],round(time.time()-t,1),'s')
