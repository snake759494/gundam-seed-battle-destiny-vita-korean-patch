import numpy as np,cv2
from PIL import Image
D='base/PCSG00040/sce_sys/manual/'
P={i:np.asarray(Image.open(D+'%03d.png'%i).convert('RGB')).astype(np.float32) for i in range(4,36)}
hd=[4,5,6,7,8,9,11,14,16,17,18,19,28,31,32,33]; nh=[i for i in range(15,36) if i not in hd]
def mode(S,ex=True,tol=14):
    S=np.stack(S); n=len(S); best=np.zeros(S.shape[1:]); bc=np.zeros(S.shape[1:3])-1
    bad=(S[...,2]-S[...,0]<45-30*(np.arange(S.shape[1])<64)[None,:,None])|(S[...,2]<148)|((S[...,1]>218)&(S[...,0]<235))|(S.min(-1)>225)
    for i in range(n):
        d=np.abs(S-S[i]).max(-1)<tol; d&=~bad; c=d.sum(0).astype(float)-(100*bad[i] if ex else 0); m=(S*d[...,None]).sum(0)/np.maximum(d.sum(0),1)[...,None]
        u=c>bc; bc[u]=c[u]; best[u]=m[u]
    return best,bc
L,c=mode([P[i] for i in list(range(5,34)) if i not in(9,)]+[P[9]]+[P[34]])
T,ct=mode([P[i][:64] for i in hd]); U,cu=mode([P[i][:64] for i in nh])
from scipy.ndimage import median_filter
def fix(I,c):
    I=np.clip(I,0,255).astype(np.uint8); g=np.stack([cv2.medianBlur(I[...,k],45) for k in range(3)],-1).astype(int); J=I.astype(int)
    bad=(c<2)|(J[...,2]<g[...,2]-22)|((J[...,0]>g[...,0]+16)&(J[...,1]<g[...,1]+6)); g2=(J[...,0]>g[...,0]+16)&(J[...,1]<g[...,1]+6); bad[366:]&=((c<2)|g2)[366:]; bad[:,868:]&=((c<2)|g2)[:,868:]; bad[:,:92]&=((c<2)|g2)[:,:92]; k=(J[...,0]>60)&(J[...,1]<150)&(np.arange(len(J))>150)[:,None]; bad|=k
    bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3)))>0
    M=I[:,::-1]; mb=bad[:,::-1]; u=bad&~mb; I=I.copy(); I[u]=M[u]; return cv2.inpaint(I,(bad&mb).astype(np.uint8),3,cv2.INPAINT_TELEA)
Lf=fix(L,c); H=Lf.copy(); N=Lf.copy()
# 머리띠: 어두운 얼룩만 메움
def top(T,c):
    I=np.clip(T,0,255).astype(np.uint8); g=np.stack([cv2.medianBlur(I[...,k],9) for k in range(3)],-1).astype(int); m=(c<2)|(np.abs(I-g).max(-1)>60)
    m[:, 890:]=0; m[:,:45]=0; m[:,320:]=0; return cv2.inpaint(I,cv2.dilate(m.astype(np.uint8),np.ones((3,3))),3,cv2.INPAINT_TELEA)
h=top(T,ct); H[:66]=np.clip(P[4][:66],0,255); H[:58,45:240]=h[:58,45:240]; r=np.stack(P[i][:64] for i in ()) if 0 else None
# 머리띠 없는 쪽: 위쪽 64줄은 쪽마다 비어 있는 곳의 최빈값, 나머지는 좌우 대칭
V=np.clip(U,0,255); q=fix(np.concatenate([V,Lf[64:].astype(float)]),np.concatenate([cu,np.full((480,960),9.)]))[:64]
x0,x1=50,900; q2=P[35][:62].copy(); N[:62]=np.clip(q2,0,255); N[62:66]=q[62:64].repeat(2,0) if 0 else N[66:67]
np.save('orig/man/H.npy',H);np.save('orig/man/N.npy',N)
Image.fromarray(np.concatenate([H,N],1)).save('orig/man/bg.png')
