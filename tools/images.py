"""images.py: spec*.py대로 그림을 고쳐 {경로: gxt} 를 만든다. 인자(그림 이름 일부) → orig/n/에 PNG와 비교 시트"""
import sys,os,glob,importlib,pickle,hashlib,inspect
import numpy as np
from PIL import Image
import draw,gxt
H=draw.H; sys.path.insert(0,H+'/tools')
def specs():
    S={}
    for f in sorted(glob.glob(H+'/tools/spec*.py')): S.update(importlib.import_module(os.path.basename(f)[:-3]).S)
    return S
_A=None
def wipe(n,im,ops,m=4):
    """글자 상자 바로 바깥에 남는 번짐을 지운다(다른 사각형 안은 건드리지 않음)"""
    global _A
    if _A is None: import rects; _A=rects.all_()
    keep=np.zeros(im.shape[:2],bool); B=[o[0] for o in ops if not callable(o) and str(o[2].get('bg','clear'))=='clear' and 'use' not in o[2]]
    if n not in _A: return
    for y,x,w,h in _A[n]: keep[y:y+h,x:x+w]=1
    for x,y,w,h in B: keep[y:y+h,x:x+w]=1
    for x,y,w,h in B:
        a=slice(max(0,y-m),y+h+m),slice(max(0,x-m),x+w+m); k=keep[a]|(im[a][...,3]>250); im[a]=np.where(k[...,None],im[a],0)
def make(n,ops):
    im=np.asarray(Image.open(H+'/orig/png/'+n+'.png').convert('RGBA')).astype(np.float32).copy(); st={}; wipe(n,im,ops)
    for op in ops:
        if callable(op): r=op(im); im=im if r is None else r; continue
        b,s,k=op; k=dict(k); 
        if 'use' in k: k['style']=st[k.pop('use')]
        sv=k.pop('save',None)
        try: r=draw.text(im,b,s,**k)
        except Exception as e: print('!!',n,b,s,repr(e)); continue
        if sv: st[sv]=r
    return np.clip(np.rint(im),0,255).astype(np.uint8)
_P=None
def paths():
    global _P
    if _P is None:
        _P={}
        for f in glob.glob(H+'/orig/x/**/*.gxt',recursive=True):
            n='data/'+f.replace('\\','/').split('/data/',2)[-1]; _P.setdefault(n[5:-4].replace('/','~'),(n,f))
    return _P
def one(a):
    n,ops=a; p,f=paths()[n]; key=hashlib.md5((repr([o if not callable(o) else (repr(o) if hasattr(o,'t') else inspect.getsource(o)) for o in ops])+open(H+'/tools/draw.py',encoding='utf8').read()).encode()).hexdigest(); c=H+'/orig/c/'+n+'.'+key
    if os.path.exists(c): return p,open(c,'rb').read()
    d=gxt.enc(open(f,'rb').read(),make(n,ops))
    for o in glob.glob(H+'/orig/c/'+n+'.*'): os.remove(o)
    open(c,'wb').write(d); return p,d
def key1(n): return one((n,specs()[n]))
def files(): 
    os.makedirs(H+'/orig/c',exist_ok=True); 
    S=specs(); return dict(one(x) for x in S.items())
def png(n): Image.fromarray(make(n,specs()[n])).save(H+'/orig/n/'+n+'.png')
if __name__=='__main__':
    os.makedirs(H+'/orig/n',exist_ok=True); S=specs(); L=[n for n in S if any(a in n for a in sys.argv[2:])]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as e: list(e.map(png,L))
    import sheet; sheet.sheet(H+'/orig/sh/'+sys.argv[1]+'.png',1400,[H+'/orig/n/'+n+'.png' for n in L])
