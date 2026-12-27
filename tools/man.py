"""man.py [쪽...]: 전자 설명서를 한글로 다시 그린다 → orig/mk/NNN.png, 네 쪽씩 모아 orig/man/kN.png
쪽 자료(mantext.py): T(번호) 안에 명령 목록
 ('bg',(x,y,w,h),글,크기)          바탕 위 글(흰 글자+짙은 테두리)
 ('t',(x0,y0,x1,y1),[칸 글...])    표(칸은 색 덩어리로 찾아 위→아래, 왼→오른 순)
 ('p',(x,y,w,h),글,크기)           어두운 상자 안 글
 ('b',(x,y,w,h),글,크기,색)        제목 띠(양옆 색으로 이어 메움)
아이콘: {o}{x}{t}{s}{L}{R}{^}{v}{<}{>}{1}.."""
import os,sys,re,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import label,find_objects
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=H+'/base/PCSG00040/sce_sys/manual/'
F={'R':'NanumSquareNeo-bRg','B':'NanumSquareNeo-cBd','E':'NanumSquareNeo-dEb','S':'SeoulHangangEB'}; Q=4
_f={}
def fnt(w,s):
    k=(w,s)
    if k not in _f: _f[k]=ImageFont.truetype(H+'/../'+F[w]+'.ttf',s)
    return _f[k]
TK=re.compile(r'\{[^}]+\}|.',re.S)
def adv(t,f,s):
    if t[0]=='{' and len(t)>2: return s*(1.75 if t[1:-1] in 'LR' else 1.0)
    return f.getlength(t)-s*.03
def width(l,f,s): return sum(adv(t,f,s) for t in TK.findall(l))
def wrap(txt,w,f,s):
    out=[]
    for para in txt.split('\n'):
        cur=''
        for wd in para.split(' '):
            n=cur+' '+wd if cur else wd
            if cur and width(n,f,s)>w: out.append(cur); cur=wd
            else: cur=n
        out.append(cur)
    return out
def icon(D,t,x,y,s,fg,bg):
    """x,y=왼쪽 위(큰 화소), s=글자 크기"""
    k=t[1:-1]; c=(x+s*.5,y+s*.5); r=s*.44; lw=max(2,int(s*.09))
    if k in 'LR':
        D.rectangle((x+s*.06,y+s*.12,x+s*1.68,y+s*.9),fill=fg); f=fnt('E',int(s*.62)); D.text((x+s*.87,y+s*.51),k,bg,font=f,anchor='mm')
    elif k in 'oxts':
        D.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=fg); q=r*.55
        if k=='o': D.ellipse((c[0]-q,c[1]-q,c[0]+q,c[1]+q),outline=bg,width=lw)
        if k=='x': D.line((c[0]-q,c[1]-q,c[0]+q,c[1]+q),bg,lw); D.line((c[0]-q,c[1]+q,c[0]+q,c[1]-q),bg,lw)
        if k=='s': D.rectangle((c[0]-q*.9,c[1]-q*.9,c[0]+q*.9,c[1]+q*.9),outline=bg,width=lw)
        if k=='t': D.polygon([(c[0],c[1]-q*1.15),(c[0]+q*1.1,c[1]+q*.7),(c[0]-q*1.1,c[1]+q*.7)],outline=bg,width=lw)
    elif k in '^v<>':
        a=s*.42; P=[(0,-a),(a*.85,-a*.05),(a*.32,-a*.05),(a*.32,a),(-a*.32,a),(-a*.32,-a*.05),(-a*.85,-a*.05)]
        R={'^':lambda p:p,'v':lambda p:(p[0],-p[1]),'<':lambda p:(p[1],p[0]),'>':lambda p:(-p[1],p[0])}[k]
        D.polygon([(c[0]+R(p)[0],c[1]+R(p)[1]) for p in P],fill=fg)
    else:
        D.ellipse((c[0]-r,c[1]-r,c[0]+r,c[1]+r),fill=fg); D.text((c[0],c[1]),k,bg,font=fnt('E',int(s*(.62 if len(k)<2 else .5))),anchor='mm')
def draw(im,box,txt,s,fg,al='l',va='t',w='R',lh=1.28,ol=None,bgc=(40,80,130),pad=0,mn=9,fit=True,sl=0):
    """im(배열)에 글. 상자에 안 들어가면 크기를 줄인다"""
    x,y,W,Hh=box; W-=2*pad; x+=pad
    while True:
        f=fnt(w,int(s*Q)); L=wrap(txt,W*Q,f,s*Q); h=len(L)*s*lh
        if not fit or s<=mn or (h<=Hh+s*.3 and max(width(l,f,s*Q) for l in L)<=W*Q+2): break
        s-=.5
    M=int(6); A=Image.new('L',((W+2*M)*Q,int(max(Hh,h)+2*M+4)*Q),0); B=Image.new('RGB',A.size,fg); D=ImageDraw.Draw(A); K=ImageDraw.Draw(B)
    y0=M*Q+(0 if va=='t' else (Hh-h)/2*Q)
    for i,l in enumerate(L):
        lw=width(l,f,s*Q); cx=M*Q+{'l':0,'c':(W*Q-lw)/2,'r':W*Q-lw}[al]; ty=y0+i*s*lh*Q+(lh-1)*s*Q/2
        for t in TK.findall(l):
            if t[0]=='{' and len(t)>2: icon(D,t,cx,ty,s*Q,255,0)
            else: D.text((cx,ty+s*Q*.86),t,255,font=f,anchor='ls')
            cx+=adv(t,f,s*Q)
    if sl: A=A.transform(A.size,Image.AFFINE,(1,sl,-sl*A.size[1]/2,0,1,0),Image.BICUBIC)
    a=np.asarray(A).astype(np.float32)/255
    X,Y=x-M,y-M; h2,w2=a.shape[0]//Q,a.shape[1]//Q; dn=lambda z:z[:h2*Q,:w2*Q].reshape(h2,Q,w2,Q).mean((1,3))
    ya,xa=max(0,-Y),max(0,-X); yb,xb=min(h2,544-Y),min(w2,960-X); R=im[Y+ya:Y+yb,X+xa:X+xb].astype(np.float32)
    if ol:
        o=cv2.GaussianBlur(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))),(0,0),3.2); o=dn(np.clip(o*1.25,0,1))[ya:yb,xa:xb,None]*.88; R=R*(1-o)+np.array(ol)*o
    c=dn(a)[ya:yb,xa:xb,None]; R=R*(1-c)+np.array(fg)*c; im[Y+ya:Y+yb,X+xa:X+xb]=np.clip(R,0,255).astype(np.uint8); return s
NAVY=(31,72,118)
def cells(P,box):
    x0,y0,x1,y1=box; R=P[y0:y1,x0:x1].astype(int); out=[]
    for col,kind in (((255,255,255),'w'),((205,254,255),'w'),((254,254,205),'w'),((44,83,126),'h')):
        m=np.abs(R-np.array(col)).max(-1)<22; lb,n=label(m)
        for i,s in enumerate(find_objects(lb),1):
            h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
            if w>=45 and h>=15 and (lb[s]==i).mean()>.35: out.append([y0+s[0].start,x0+s[1].start,w,h,kind,col])
    out.sort(); rows=[]
    out=[c for c in out if not any(o is not c and o[0]<=c[0] and o[1]<=c[1] and o[0]+o[3]>=c[0]+c[3] and o[1]+o[2]>=c[1]+c[2] for o in out)]
    return sorted(out,key=lambda c:(c[0]//5,c[1]))
bgH,bgN=np.load(H+'/orig/man/H.npy'),np.load(H+'/orig/man/N.npy')
WH=(255,255,255); OL=(22,62,110)
def erase_in(im,b,thr=36,grow=2):
    x,y,w,h=b; R=im[y:y+h,x:x+w]; g=cv2.medianBlur(R,min(31,(min(w,h)//2)*2-1 if min(w,h)<31 else 31)) if min(w,h)>8 else R
    m=(np.abs(R.astype(int)-g).max(-1)>thr).astype(np.uint8); m=cv2.dilate(m,np.ones((2*grow+1,)*2)); im[y:y+h,x:x+w]=cv2.inpaint(R,m,4,cv2.INPAINT_TELEA)
def strip(im,b,white):
    x,y,w,h=b; x-=10; w+=20; y-=2; h+=4; R=im[y:y+h,x:x+w].astype(np.float32); mn=R.min(-1)
    if white:
        base=np.median(mn,1)[:,None]; t=np.maximum(base+22,np.minimum(150,base+60)); m=mn>np.minimum(t,225)
        m&=R.max(-1)-mn<np.where(base>60,140,90); m=cv2.dilate(m.astype(np.uint8),np.ones((3,5)))>0
        X=np.arange(w)
        for r in range(h):
            g=~m[r]
            if g.sum()>2 and m[r].any():
                for c in range(3): R[r,~g,c]=np.interp(X[~g],X[g],R[r,g,c])
    else:
        for r in range(h):
            q=(R[r]//12).astype(int); k=q[:,0]*10000+q[:,1]*100+q[:,2]; v,c=np.unique(k,return_counts=True); md=np.median(R[r][k==v[c.argmax()]],0); z=slice(18,w-18); R[r,z]=md
    im[y:y+h,x:x+w]=np.clip(R,0,255).astype(np.uint8)
def frame(P,b,m=6):
    """어림 상자 → 흰 테두리 바깥에 맞춘 상자"""
    x,y,w,h=b; W=(P.min(-1)>200)
    def edge(a,lo,hi,first):
        v=[a(i) for i in range(lo,hi)]; t=max(v)*.6; I=[lo+i for i,q in enumerate(v) if q>=t]; return I[0] if first else I[-1]
    ys=slice(y+h//4,y+3*h//4); xs=slice(x+w//4,x+3*w//4)
    X0=edge(lambda i:W[ys,i].mean(),max(0,x-m),x+m,1); X1=edge(lambda i:W[ys,min(i,959)].mean(),x+w-m,x+w+m,0); Y0=edge(lambda i:W[i,xs].mean(),max(0,y-m),y+m,1); Y1=edge(lambda i:W[min(i,543),xs].mean(),y+h-m,y+h+m,0)
    return X0,Y0,X1-X0+1,Y1-Y0+1
def page(n,cmds,head=True):
    P=np.asarray(Image.open(S+'%03d.png'%n).convert('RGB')).copy(); im=P.copy(); BG=bgH if head else bgN
    tx=cv2.dilate((P.min(-1)>214).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))>0
    for c in cmds:
        if c[0]!='bg': continue
        x,y,w,h=c[1]; kw=c[-1] if isinstance(c[-1],dict) else {}
        e=kw.get('e',(x-6,y-6,w+12,h+12)); X0,Y0=max(e[0],0),max(e[1],0); X1,Y1=min(e[0]+e[2],960),min(e[1]+e[3],544); q=(slice(Y0,Y1),slice(X0,X1)); m=tx[q] if Y0>=62 and kw.get('ol',OL)==OL else np.ones(tx[q].shape,bool)
        if m.dtype==bool and not m.all(): m=m|(cv2.dilate(((BG[q].astype(int)-im[q].astype(int)).mean(-1)>9).astype(np.uint8),np.ones((3,3)))>0)
        im[q]=np.where(m[...,None],BG[q],im[q])
    for c in cmds:
        k,b=c[0],c[1]; kw=c[-1] if isinstance(c[-1],dict) else {}
        if k=='t':
            C=cells(P,b); T=c[2]
            if len(C)==len(T)-1:
                xa=min(c[1] for c in C); xb=max(c[1]+c[2] for c in C); y1=C[0][0]-1; C.insert(0,[y1-23,xa,xb-xa,23,'h',(44,83,126)])
            if len(C)!=len(T): print('쪽',n,'표',b,'칸',len(C),'글',len(T),[x[:4] for x in C])
            for q,t in zip(C,T):
                y,x,w,h,kd,col=q; m=1; s=kw.get('s',16)
                im[y+m:y+h-m,x+m:x+w-m]=col
                draw(im,(x,y,w,h),t,s,WH if kd=='h' else NAVY,al='c' if kd=='h' else 'l',va='c',w='E' if kd=='h' else 'B',lh=kw.get('lh',1.22),pad=6)
        elif k=='bg':
            x,y,w,h=b
            if c[2]: draw(im,b,c[2],c[3] if len(c)>3 and not isinstance(c[3],dict) else 17,kw.get('c',WH),ol=kw.get('ol',OL),al=kw.get('al','l'),w=kw.get('w','B'),lh=kw.get('lh',1.3),va=kw.get('va','t'),sl=kw.get('sl',0))
        elif k=='p':
            erase_in(im,b,kw.get('thr',36)); draw(im,b,c[2],c[3] if len(c)>3 and not isinstance(c[3],dict) else 16,kw.get('c',WH),w=kw.get('w','B'),lh=kw.get('lh',1.32),al=kw.get('al','l'),va=kw.get('va','t'))
        elif k=='q':  # 작은 화면 속 글자: 주변과 다른 화소를 메우고 작게 씀
            x,y,w,h=b; pd=3
            if kw.get('f'):
                R=im[y:y+h,x:x+w]; q=R.astype(int).sum(-1).argsort(1)[:,w//6:w//2]; im[y:y+h,x:x+w]=np.stack([R[i][q[i]].mean(0) for i in range(h)])[:,None].astype(np.uint8)
            else:
                R=im[y-pd:y+h+pd,x-pd:x+w+pd].copy(); kk=max(9,(h//2)*2+5); g=cv2.morphologyEx(R,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); m=(np.abs(R.astype(int)-g).max(-1)>16).astype(np.uint8); m[:pd]=m[-pd:]=0; m[:,:pd]=m[:,-pd:]=0
                m=cv2.dilate(m,np.ones((3,3))); im[y-pd:y+h+pd,x-pd:x+w+pd]=cv2.inpaint(R,m,3,cv2.INPAINT_TELEA)
            draw(im,b,c[2],c[3],kw['c'],al=kw.get('al','c'),va='c',w=kw.get('w','B'),lh=1.25,fit=False,sl=kw.get('sl',0))
        elif k=='b':
            strip(im,b,kw.get('c',WH)==WH)
            draw(im,b,c[2],c[3] if len(c)>3 and not isinstance(c[3],dict) else 18,kw.get('c',WH),al=kw.get('al','c'),va='c',w=kw.get('w','B'),ol=kw.get('ol'),sl=kw.get('sl',0))
        elif k=='f':
            x,y,w,h=b; im[y:y+h,x:x+w]=kw.get('bg',WH);
            if c[2]: draw(im,b,c[2],c[3],kw.get('c',NAVY),al=kw.get('al','c'),va=kw.get('va','c'),w=kw.get('w','B'),lh=kw.get('lh',1.25))
        elif k=='scr':  # 게임 화면 바꿔 넣기: 흰 테두리와 번호 표시는 원본 그대로
            b=frame(P,b,2 if n==31 else 6); x,y,w,h=b; O=P[y:y+h,x:x+w].astype(int)
            I=Image.open(H+'/orig/shot/'+c[2]).convert('RGB')
            if 'crop' in kw: I=I.crop(kw['crop'])
            I=np.asarray(I.resize((w,h),Image.LANCZOS))
            m=np.zeros((h,w),np.uint8); r=max(6,w//50); d=3; cv2.rectangle(m,(d+r,d),(w-1-d-r,h-1-d),1,-1); cv2.rectangle(m,(d,d+r),(w-1-d,h-1-d-r),1,-1)
            for px in (d+r,w-1-d-r):
                for py in (d+r,h-1-d-r): cv2.circle(m,(px,py),r,1,-1)
            if kw.get('mark'):
                g=(np.abs(O-np.array((133,46,79))).max(-1)<14).astype(np.uint8); n_,lb,st,_=cv2.connectedComponentsWithStats(g,connectivity=8)
                for i in range(1,n_):
                    X,Y,w2,h2,ar=st[i]
                    if 11<=w2<=24 and abs(w2-h2)<=3 and ar>60: cv2.circle(m,(int(X+w2/2),int(Y+h2/2)),int(round(max(w2,h2)/2+1.6)),0,-1)
                    elif max(w2,h2)>25: m[cv2.dilate((lb==i).astype(np.uint8),np.ones((3,3)))>0]=0
            z=cv2.GaussianBlur(m.astype(np.float32),(0,0),.6)[...,None]; im[y:y+h,x:x+w]=np.clip(O*(1-z)+I*z,0,255).astype(np.uint8)
        elif k=='img':
            x,y,w,h=b; I=Image.open(H+'/orig/shot/'+c[2]).convert('RGB').crop(kw.get('crop',(0,0,960,544))).resize((w,h),Image.LANCZOS); im[y:y+h,x:x+w]=np.asarray(I)
    return Image.fromarray(im)
if __name__=='__main__':
    import mantext; os.makedirs(H+'/orig/mk',exist_ok=True); A=[int(x) for x in sys.argv[1:]] or sorted(mantext.PG)
    for n in A: page(n,mantext.PG[n],n not in mantext.NOHEAD).save(H+'/orig/mk/%03d.png'%n)
    for k in sorted({(n-1)//4 for n in A}):
        o=Image.new('RGB',(1920,1088))
        for i in range(4):
            p=H+'/orig/mk/%03d.png'%(k*4+i+1); p=p if os.path.exists(p) else S+'%03d.png'%(k*4+i+1); o.paste(Image.open(p).convert('RGB'),(i%2*960,i//2*544))
        o.save(H+'/orig/man/k%d.png'%k)
