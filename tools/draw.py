"""draw.py: 원본 글자의 색·테두리·광채(거리별 색 분포)를 재서 한글로 다시 그린다"""
import os,numpy as np
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT={'L':'NanumSquareNeo-aLt','R':'NanumSquareNeo-bRg','B':'NanumSquareNeo-cBd','E':'NanumSquareNeo-dEb','H':'NanumSquareNeo-eHv','S':'SeoulHangangEB','SB':'SeoulHangangB'}
Q=4
@lru_cache(None)
def fnt(w,s): return ImageFont.truetype(H+'/../'+FONT[w]+'.ttf',s)
def mask(text,h,font,sl=0,sq=1.0,sp=0.0,vert=False):
    """한글 높이가 h(원본 화소)인 글자 모양(4배). 반환: 배열, 글자 상자는 배열 전체"""
    lines=text.split('\n') if not vert else list(text)
    s=20; b=fnt(font,200).getbbox('가한를',anchor='ls'); s=max(4,h*Q/((b[3]-b[1])/200)); F=fnt(font,round(s,1)); asc=-F.getbbox('가한를',anchor='ls')[1]; full=int(round(h*Q)); lh=int(full*(1.02 if vert else 1.22)); T=sp*Q
    W=[sum(F.getlength(c)+T for c in l)-T for l in lines]; M=int(max(W))+2*full; im=Image.new('L',(M,lh*len(lines)+full),0); D=ImageDraw.Draw(im); al='c' if vert else ALIGN[0]
    for i,l in enumerate(lines):
        x=full+{'l':0,'c':(max(W)-W[i])/2,'r':max(W)-W[i]}[al]
        for c in l: D.text((x,i*lh+asc+2),c,255,font=F,anchor='ls'); x+=F.getlength(c)+T
    a=np.asarray(im)
    if sl:
        out=np.zeros_like(a); n=a.shape[0]
        for y in range(n):
            k=int(round((full-y%lh)*sl)); out[y]=np.roll(a[y],k)
        a=out
    if sq!=1: a=np.asarray(Image.fromarray(a).resize((max(1,int(a.shape[1]*sq)),a.shape[0]),Image.BICUBIC))
    xs=np.nonzero(a.max(0)>127)[0]; return a[:lh*(len(lines)-1)+full+4,xs[0]:xs[-1]+1]>127
ALIGN=['l']
def up(a): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((a.shape[1]*Q,a.shape[0]*Q),Image.BICUBIC))
def sdist(m): return np.where(m,-edt(m),edt(~m))/Q   # 안쪽 음수(화소 단위)
def text(img,box,s,al='l',bg='clear',core='w',th=.5,font='E',h=None,y=None,x=None,sl=0,sp=0,vert=False,pad=None,minsq=.8,style=None,far=14,inner=None,debug=False,rowk=6,mth=.45,fade=3.5):
    """img(float RGBA 0..255)의 box(x,y,w,h) 안 글자를 s로 바꾼다"""
    X,Y,W,Hh=box; R=img[Y:Y+Hh,X:X+W].copy(); A=R[...,3:]/255; P=np.concatenate([R[...,:3]*A,R[...,3:]],2)
    if isinstance(bg,str) and bg=='clear': B=np.zeros_like(P)
    elif isinstance(bg,str) and bg=='row':     # 좌우 끝 열로 채움
        l=np.median(P[:,:3],1);r=np.median(P[:,-3:],1); t=np.linspace(0,1,W)[None,:,None]; B=l[:,None]*(1-t)+r[:,None]*t
    elif isinstance(bg,str) and bg=='col':     # 위아래 끝 행으로 채움
        l=np.median(P[:2],0);r=np.median(P[-2:],0); t=np.linspace(0,1,Hh)[:,None,None]; B=l[None]*(1-t)+r[None]*t
    elif isinstance(bg,str) and bg.startswith('L'):  # 왼쪽 n열만으로
        n=int(bg[1:] or 2); B=np.repeat(P[:,:n].mean(1)[:,None],W,1)
    elif isinstance(bg,str) and bg.startswith('N'):
        n=int(bg[1:] or 2); B=np.repeat(P[:,-n:].mean(1)[:,None],W,1)
    elif isinstance(bg,str) and bg.startswith('in'):   # 글자(와 번짐)만 도려내고 행마다 양옆에서 이어 채움
        q=bg[2:]; vv='v' in q; q=q.replace('v',''); r=float(q or 3); k={'w':P[...,:3].min(2),'k':255-P[...,:3].max(2),'x':P[...,:3].max(2),'y':np.minimum(P[...,0],P[...,1]),'b':P[...,2],'a':P[...,3]}[core]
        lo=np.median(k); hi=np.percentile(k,99.5); mk=edt(~(k>lo+(hi-lo)*mth))<=r; B=P.copy()
        if vv: mk=mk.T; B=B.transpose(1,0,2).copy()
        xx=np.arange(mk.shape[1])
        for yy_ in range(mk.shape[0]):
            g=~mk[yy_]
            if g.sum()>=2:
                for c_ in range(4): B[yy_,~g,c_]=np.interp(xx[~g],xx[g],B[yy_,g,c_])
        if vv: B=B.transpose(1,0,2)
    else:   # (x,y): 같은 크기의 깨끗한 곳을 복사, 배열이면 그대로
        if isinstance(bg,tuple): G=img[bg[1]:bg[1]+Hh,bg[0]:bg[0]+W]; B=np.concatenate([G[...,:3]*G[...,3:]/255,G[...,3:]],2)
        else: B=bg
    D=P-B
    m={'w':lambda:P[...,:3].min(2),'a':lambda:P[...,3],'k':lambda:255-P[...,:3].max(2)*1.0,'d':lambda:np.abs(D[...,:3]).sum(2),'x':lambda:P[...,:3].max(2),'y':lambda:np.minimum(P[...,0],P[...,1]),'b':lambda:P[...,2]}[core]()
    base={'w':B[...,:3].min(2),'a':B[...,3],'k':255-B[...,:3].max(2),'d':0*m,'x':B[...,:3].max(2),'y':np.minimum(B[...,0],B[...,1]),'b':B[...,2]}[core]; m=np.maximum(m-base,0)
    if m.max()<8: raise ValueError('글자 없음 %s'%(box,))
    U=up(m)>np.percentile(m[m>m.max()*.4],80)*th; ys=np.nonzero(U.sum(1)>=2)[0]; xs=np.nonzero(U.sum(0)>=2)[0]; ot,ob,ol,or_=ys[0]/Q,(ys[-1]+1)/Q,xs[0]/Q,(xs[-1]+1)/Q
    if style is None:
        d=sdist(U); d1=np.maximum(d.reshape(Hh,Q,W,Q).mean((1,3)),-1.75); bi=np.clip(np.rint((d1+6)*2),0,2*(far+6)).astype(int); nb=2*(far+6)+1
        def tab(sel):
            c=np.bincount(bi[sel],minlength=nb).astype(float); return c,np.stack([np.bincount(bi[sel],D[sel][:,k],minlength=nb) for k in range(4)],1)
        c0,g0=tab(np.ones_like(bi,bool)); G=np.zeros((nb,4)); ok=c0>0; G[ok]=g0[ok]/c0[ok,None]
        idx=np.arange(nb); 
        for k in range(4): G[:,k]=np.interp(idx,idx[ok],G[ok,k])
        G[-3:]=0 if ok[-1] else G[-3:]
        Rw=np.zeros((Hh,nb,4)); 
        for r in range(Hh):
            sel=np.zeros_like(bi,bool); sel[max(0,r-1):r+2]=1; c,g=tab(sel); Rw[r]=(g+rowk*G)/(c+rowk)[:,None]
        ff=8 if isinstance(bg,str) and bg=='clear' else fade; Rw*=np.clip(1-((idx/2-6)-ff)/2,0,1)[None,:,None]
    else: Rw,ot,ob=style
    if debug: print(box,s,'상자',ot,ob,ol,or_)
    ALIGN[0]=al; n=1 if vert else s.count('\n')+1; p=2 if pad is None else pad
    hh=h or ((ob-ot) if not vert else (or_-ol)); 
    if n>1 and h is None: hh=(ob-ot)/(1.22*(n-1)+1)
    lim=(W-2*p) if not vert else W
    hh0=hh; M=mask(s,hh,font,sl,1,sp,vert)
    if M.shape[1]/Q>lim:
        q=lim*Q/M.shape[1]
        if q<minsq: hh*=q/minsq; q=minsq
        M=mask(s,hh,font,sl,1,sp,vert); q=min(1,(lim*Q-2)/M.shape[1]); M=mask(s,hh,font,sl,q,sp,vert)
    if vert and M.shape[0]/Q>Hh-2*p: hh*=(Hh-2*p)*Q/M.shape[0]; M=mask(s,hh,font,sl,1,sp,vert)
    mh,mw=M.shape
    cx={'c':(ol+or_)/2-mw/Q/2,'l':ol,'r':or_-mw/Q}[al] if x is None else {'c':x-X-mw/Q/2,'l':x-X,'r':x-X-mw/Q}[al]
    cx=min(max(cx,min(p,cx if x is not None else p)),max(p,W-p-mw/Q)); cy=(ot+ob)/2-mh/Q/2 if y is None else y-Y-mh/Q/2
    cy=min(max(cy,0),max(0,Hh-mh/Q))
    N=np.zeros((Hh*Q,W*Q),bool); iy,ix=int(round(cy*Q)),int(round(cx*Q)); q=M[:Hh*Q-iy,:W*Q-ix]; N[iy:iy+q.shape[0],ix:ix+q.shape[1]]=q
    d=np.clip((np.maximum(sdist(N),-1.75)+6)*2,0,Rw.shape[1]-1.001); i0=d.astype(int); f=(d-i0)[...,None]
    # 행: 새 글자 상자의 위아래를 원본 상자에 맞춰 대응
    yy=(np.arange(Hh*Q)+.5)/Q; r=np.interp(yy,[0,cy,cy+mh/Q,Hh],[0,ot,ob,Rw.shape[0]]) if n==1 and not vert else yy; r=np.clip(r.astype(int),0,Rw.shape[0]-1)[:,None]
    O=Rw[r,i0]*(1-f)+Rw[r,i0+1]*f; O=O.reshape(Hh,Q,W,Q,4).mean((1,3)); O=np.clip(B+O,0,255)
    a=O[...,3]; O[a<2]=0; a=O[...,3:]; c=np.where(a>0,O[...,:3]*255/np.maximum(a,1),0); 
    c=np.clip(c,0,255); img[Y:Y+Hh,X:X+W]=np.concatenate([c,a],2)
    return Rw,ot,ob
