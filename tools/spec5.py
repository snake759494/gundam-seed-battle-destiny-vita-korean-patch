"""spec5.py: 로고 병기, 안내문, 제작 표기"""
import numpy as np, draw
from PIL import Image,ImageDraw,ImageFont
S={}
def put(im,t,cx,cy,h,font='E',fill=(255,255,255),edge=(16,32,72),ew=2,al='c',sl=0):
    """테두리 있는 작은 글자를 (cx,cy)에 얹는다"""
    from scipy.ndimage import distance_transform_edt as edt
    Q=4; draw.ALIGN[0]='l'; M=draw.mask(t,h,font,sl); p=(ew+1)*Q; M=np.pad(M,p); w=(M.shape[1]+3)//4*4; hh=(M.shape[0]+3)//4*4; N=np.zeros((hh,w),bool); N[:M.shape[0],:M.shape[1]]=M
    E=edt(~N)<=ew*Q; e=lambda a:a.astype(float).reshape(hh//4,4,w//4,4).mean((1,3))[...,None]; f,a=e(N),e(E)
    x=int(round(cx-(w/8 if al=='c' else 0))); y=int(round(cy-hh/8)); r=im[y:y+hh//4,x:x+w//4]; f=f[:r.shape[0],:r.shape[1]]; a=a[:r.shape[0],:r.shape[1]]
    B=r[...,:3]*r[...,3:]/255; al_=a+(1-a)*r[...,3:]/255; c=(np.array(fill)*f+np.array(edge)*(1-f))*a+B*(1-a); r[...,:3]=np.where(al_>0,c/np.maximum(al_,1e-3),0); r[...,3:]=al_*255
class Op:
    def __init__(s,f,t): s.f=f; s.t=t
    def __repr__(s): return 'Op1'+s.t
    def __call__(s,im): return s.f(im)
TT='기동전사 건담 SEED 배틀 데스티니'
S['menu~title~op_logo']=[Op(lambda im:put(im,TT,340,265,18),'logo340,265,18')]
def lg(im): put(im,'기동전사 건담 SEED DESTINY',255,118+0,13); 
def notice(im):
    a=Image.new('RGB',(960,544)); D=ImageDraw.Draw(a); f=lambda s:draw.fnt('E',s); W=(255,255,255); R=(255,0,0)
    D.text((480,72),'주의',R,font=f(36),anchor='mm')
    for y,t in ((170,'권리자의 허락 없이 게임 소프트를'),(212,'인터넷으로 전송·배포하는 것은'),(307,'또한 저작권법 개정으로 2010년 1월부터'),(349,'위법한 인터넷 전송임을 알면서 다운로드하는 행위도'),(391,'사적 복제로 인정되지 않아 위법이 되었습니다.'),(433,'여러분의 이해와 협력을 부탁드립니다.')): D.text((480,y),t,W,font=f(24),anchor='mm')
    A='저작권법 제113조 제1항에 반하는 위법 행위'; B='입니다.'; wa=f(29).getlength(A); wb=f(24).getlength(B); x=480-(wa+wb)/2; D.text((x,268),A,R,font=f(29),anchor='ls'); D.text((x+wa,268),B,W,font=f(24),anchor='ls'); im[...,:3]=np.asarray(a); im[...,3]=255
S['logo~notice']=[Op(notice,'notice2')]
S['event_ending~produce']=[((160,0,364,28),'(주)반다이 남코 게임스',dict(al='l',pad=0))]
def l3(im):
    for y,t in ((150,'기동전사 건담 SEED DESTINY'),(168+150,'기동전사 건담 SEED'),(336+152,'기동전사 건담 SEED 배틀 데스티니')): put(im,t,100 if '배틀' in t else 62 if 'DES' not in t else 50,y,11,al='c') if 0 else put(im,t,{150:278,318:300,488:125}[y],y if y<400 else 494,12)
S['menu~s_mission~logo']=[Op(l3,'l3c')]
for _i,(_x,_y) in enumerate(((690,234),(265,240),(690,256),(228,508),(228,508)),1): S['load~loading_wall_%d'%_i]=[Op(lambda im,x=_x,y=_y:put(im,TT,x,y,14),'wall%d,%d,14'%(_x,_y))]
