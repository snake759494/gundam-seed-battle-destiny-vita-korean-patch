import zipfile,sys,os,time,shutil
from concurrent.futures import ThreadPoolExecutor
z=sys.argv[1]; out=sys.argv[2]; t=time.time()
infos=[i for i in zipfile.ZipFile(z).infolist() if not i.is_dir()]
root=os.path.abspath(out)
def go(i):
    p=os.path.abspath(os.path.join(out,i.filename)); assert p.startswith(root+os.sep)
    if os.path.exists(p) and os.path.getsize(p)==i.file_size:
        import zlib; c=0
        with open(p,'rb') as f:
            while b:=f.read(1<<22): c=zlib.crc32(b,c)
        if c==i.CRC: return 0
    os.makedirs(os.path.dirname(p),exist_ok=True)
    with zipfile.ZipFile(z) as Z, Z.open(i) as s, open(p,'wb') as d: shutil.copyfileobj(s,d,1<<22)  # CRC는 읽기 끝에서 검사됨
    return 1
infos.sort(key=lambda i:-i.file_size)
with ThreadPoolExecutor(6) as ex: r=list(ex.map(go,infos))
print(len(r),'files',sum(r),'written',round(time.time()-t,1),'s')
