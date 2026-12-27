"""ext.py 묶음 확장자,.. : orig/x/<묶음>/<하위|_>/경로 로 추출"""
import sys,mmap,os,pickle; sys.path.insert(0,'tools'); import apk
from concurrent.futures import ThreadPoolExecutor
n=sys.argv[1]; ex=sys.argv[2].split(','); f=open(apk.D+n+'.apk','rb'); d=mmap.mmap(f.fileno(),0,access=1)
F={a:o for a,p,o,s in apk.fsls(d)}; L=[x for x in pickle.load(open('orig/ls_%s.pkl'%n,'rb')) if os.path.splitext(x[2])[1][1:] in ex]
def go(x):
    _,k,nm,p,fl,o,s,z=x; o+=F.get(k,0) if k else 0
    b=apk.zlib.decompress(d[o:o+z]) if z else d[o:o+s]
    assert len(b)==s,(nm,len(b),s)
    q=os.path.join('orig/x',n,k or '_',nm); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(b)
with ThreadPoolExecutor(4) as e: list(e.map(go,L))
print(n,len(L))
