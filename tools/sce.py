"""sce.py: 라이브 영역·pic0 한글 그림과 설명서(orig/mk)를 build/sce_sys에 8비트 팔레트 PNG로 저장"""
import os,glob,numpy as np
from PIL import Image
import man
H=man.H; S=H+'/base/PCSG00040/sce_sys/'; O=H+'/build/sce_sys/'
def save(im,rel,al=None):
    p=O+rel; os.makedirs(os.path.dirname(p),exist_ok=True); im=im.convert('RGB'); o=Image.open(S+rel); q=im.quantize(palette=o,dither=Image.Dither.NONE); print(rel,np.abs(np.asarray(q.convert('RGB')).astype(int)-np.asarray(im)).mean().round(2),end=' '); q.save(p,optimize=True)
def txt(a,cx,cy,t,s,w=600,c=(255,255,255)):
    Z=np.zeros((544,960,3),np.uint8); h,ww=a.shape[:2]; Z[:h,:ww]=a; man.draw(Z,(cx-w//2,cy-int(s),w,int(2*s)),t,s,c,al='c',va='c',w='E',ol=(8,14,40)); return Z[:h,:ww]
a=np.asarray(Image.open(S+'pic0.png').convert('RGB')); save(Image.fromarray(txt(a,205,526,'기동전사 건담 SEED 배틀 데스티니',14)),'pic0.png')
i=Image.open(S+'livearea/contents/startup.png'); print(i.info.get('transparency') is not None)
a=np.asarray(i.convert('RGB')); save(Image.fromarray(txt(a,140,130,'기동전사 건담 SEED 배틀 데스티니',15.5)),'livearea/contents/startup.png')
a=np.asarray(Image.open(S+'livearea/contents/bg0.png').convert('RGB')).copy(); b=(6,466,268,28); man.erase_in(a,b,30,2)
Z=np.zeros((544,960,3),np.uint8); Z[:500,:840]=a; man.draw(Z,(12,468,262,24),'주식회사 반다이 남코 게임스',19,(255,255,255),va='c',w='E'); save(Image.fromarray(Z[:500,:840]),'livearea/contents/bg0.png')
for p in glob.glob(H+'/orig/mk/*.png'): save(Image.open(p),'manual/'+os.path.basename(p))
