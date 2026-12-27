"""dist.py [버전]: 배포 꾸러미. 게임 폴더에 rePatch 묶음과 xdelta 묶음을 만들고 되돌려 맞춰 본다(xdelta는 압축하지 않음)"""
import os,sys,shutil,hashlib,json,subprocess
from concurrent.futures import ThreadPoolExecutor
W=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); G=os.path.dirname(W)
VER=sys.argv[1] if len(sys.argv)>1 else 'v1.0'; T='PCSG00040'; XD=os.path.join(G,'xdelta.exe')
RP=G+'/SEED_BD_KR_rePatch'; XP=G+'/SEED_BD_KR_xdelta'; O=W+'/base/'+T; B=W+'/build'
def md(p,k='md5'):
    h=hashlib.new(k)
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
L=[]
for r,_,F in os.walk(B):
    for x in F:
        q=os.path.relpath(os.path.join(r,x),B).replace('\\','/'); L.append(('sys' if q.startswith('sce_sys/') else 'app',q))
OUT={'app':'rePatch/'+T,'sys':'선택_sce_sys/'+T}
for d in (RP,XP):
    if os.path.isdir(d): shutil.rmtree(d)   # 둘 다 이 스크립트가 만든 폴더
def one(e):
    k,q=e; o=f'{O}/{q}'; n=f'{B}/{q}'
    if not os.path.exists(o): print('원본 없음',q); return None
    if md(o)==md(n): print('바뀌지 않음',q); return None
    r=f'{RP}/{OUT[k]}/{q}'; x=f'{XP}/delta/{k}/{q}.xdelta'
    for p in (r,x): os.makedirs(os.path.dirname(p),exist_ok=True)
    shutil.copyfile(n,r); subprocess.run([XD,'-e','-f','-0','-S','none','-A','-s',o,n,x],check=True,capture_output=True)
    t=x+'.chk'; subprocess.run([XD,'-d','-f','-s',o,x,t],check=True,capture_output=True)
    ok=md(t,'sha256')==md(n,'sha256'); os.remove(t); assert ok,q
    return dict(kind=k,path=q,source_size=os.path.getsize(o),source_md5=md(o),xdelta_size=os.path.getsize(x),xdelta_sha256=md(x,'sha256'),output_size=os.path.getsize(n),output_sha256=md(n,'sha256'))
with ThreadPoolExecutor(3) as P: F=[r for r in P.map(one,L) if r]
F.sort(key=lambda r:(r['kind'],r['path']))
json.dump(dict(version=VER,game=f'機動戦士ガンダムSEED BATTLE DESTINY / {T} / PS Vita 1.01',xdelta_options='-e -0 -S none -A',files=F),open(W+'/release_manifest.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
with open(XP+'/list.txt','w',encoding='ascii',newline='\r\n') as f:
    for r in F: f.write(f"{r['kind']}|{r['path'].replace('/',chr(92))}|{r['source_md5']}\n")
open(XP+'/한글패치_적용.bat','w',encoding='utf8',newline='').write(open(W+'/tools/apply.bat',encoding='utf8',newline='').read().replace('@VER@',VER))
print(len(F),'개',{k:(sum(r['kind']==k for r in F),sum(r['xdelta_size'] for r in F if r['kind']==k)>>20) for k in OUT},'MB, 되돌려 맞춤 모두 일치')
