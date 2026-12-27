"""gxt.py: GXT <-> RGBA. enc()는 바뀐 블록만 다시 압축한다"""
import struct,io,numpy as np
from PIL import Image
def order(bw,bh):
    """저장 순서 → (x,y). 직사각형은 짧은 변 크기의 정사각 모튼 덩어리가 이어짐"""
    m=min(bw,bh); b=m.bit_length()-1; n=bw*bh; i=np.arange(n); x=np.zeros(n,np.int64); y=x.copy()
    for k in range(b): y|=((i>>(2*k))&1)<<k; x|=((i>>(2*k+1))&1)<<k
    r=i>>(2*b)
    if bw>bh: x+=r*m
    else: y+=r*m
    return x,y
def head(d,i=0):
    o,sz,_,_,t,f,w,h,m,_=struct.unpack_from('<6I4H',d,32+32*i); return o,sz,t,f,w,h,m
def p2(v): return 1<<(v-1).bit_length()
def layout(d,i=0):
    o,sz,t,f,w,h,m=head(d,i); bs={0x85:8,0x86:16,0x87:16}[f>>24]; bw,bh=p2(w)//4,p2(h)//4
    if t==0x60000000: bw=(w+3)//4;bh=(h+3)//4;y,x=np.divmod(np.arange(bw*bh),bw)
    else: x,y=order(bw,bh)
    return bs,bw,bh,x,y
def dec(d,i=0):
    o,sz,t,f,w,h,m=head(d,i); F=f>>24
    if F in(0x85,0x86,0x87):
        bs,bw,bh,x,y=layout(d,i); b=np.frombuffer(d,np.uint8,bw*bh*bs,o).reshape(-1,bs); L=np.zeros((bh,bw,bs),np.uint8); L[y,x]=b
        cc={0x85:b'DXT1',0x86:b'DXT3',0x87:b'DXT5'}[F]
        H=b'DDS '+struct.pack('<7I',124,0x81007,bh*4,bw*4,bw*bh*bs,0,0)+b'\0'*44+struct.pack('<2I4s5I',32,4,cc,0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)
        return np.array(Image.open(io.BytesIO(H+L.tobytes())).convert('RGBA'))[:h,:w].copy()
    if F==0x0c:
        if t==0x60000000:
            st=(w+7)&~7; a=np.frombuffer(d,np.uint8,st*h*4,o).reshape(h,st,4)[:,:w]
        else:
            W,Hh=p2(w),p2(h); x,y=order(W,Hh); a=np.zeros((Hh,W,4),np.uint8); a[y,x]=np.frombuffer(d,np.uint8,W*Hh*4,o).reshape(-1,4); a=a[:h,:w]
        return a[:,:,[2,1,0,3]].copy()
    if F==0x98:
        if t==0x60000000: st=sz//h//3; a=np.frombuffer(d,np.uint8,st*h*3,o).reshape(h,st,3)[:,:w]
        else: W,Hh=p2(w),p2(h); x,y=order(W,Hh); a=np.zeros((Hh,W,3),np.uint8); a[y,x]=np.frombuffer(d,np.uint8,W*Hh*3,o).reshape(-1,3); a=a[:h,:w]
        return np.dstack([a[:,:,::-1],np.full((h,w),255,np.uint8)])
    raise ValueError(hex(f))
def _c565(c):
    r=(c>>11)&31;g=(c>>5)&63;b=c&31; return np.stack([r<<3|r>>2,g<<2|g>>4,b<<3|b>>2],-1).astype(np.float32)
def bc1(px,wt):
    """px (n,16,3) float, wt (n,16) → 8바이트 색 블록(4색 방식)"""
    n=len(px); W=np.maximum(wt,1e-3)[:,:,None]; mu=(px*W).sum(1)/W.sum(1); q=(px-mu[:,None])*np.sqrt(W)
    C=np.einsum('nij,nik->njk',q,q)+np.eye(3)*1e-3; v=np.linalg.eigh(C)[1][:,:,2]
    best=None
    p=np.einsum('nij,nj->ni',px-mu[:,None],v); big=np.where(wt>0.02,p,np.nan); allz=~(wt>0.02).any(1); big[allz]=0
    lo=np.nanmin(big,1);hi=np.nanmax(big,1)
    for sh in (0,1/16,1/8):
        a=mu+v*(hi-(hi-lo)*sh)[:,None]; b=mu+v*(lo+(hi-lo)*sh)[:,None]
        for it in range(2):
            Q=lambda z:(np.clip(np.rint(z[:,0]*31/255),0,31).astype(np.int64)<<11)|(np.clip(np.rint(z[:,1]*63/255),0,63).astype(np.int64)<<5)|np.clip(np.rint(z[:,2]*31/255),0,31).astype(np.int64)
            c0,c1=Q(a),Q(b); s=c0<c1; c0,c1=np.where(s,c1,c0),np.where(s,c0,c1)
            A,B=_c565(c0),_c565(c1); P=np.stack([A,B,(2*A+B)/3,(A+2*B)/3],1); D=((px[:,:,None]-P[:,None])**2).sum(3); ix=D.argmin(2); ix[c0==c1]=0
            e=(np.take_along_axis(D,ix[:,:,None],2)[:,:,0]*wt).sum(1)
            if best is None: best=[e.copy(),c0.copy(),c1.copy(),ix.copy()]
            else:
                k=e<best[0]
                for z,zz in zip(best,(e,c0,c1,ix)): z[k]=zz[k]
            t=np.array([1,0,2/3,1/3])[ix]; w=np.maximum(wt,1e-4); aa=(w*t*t).sum(1);bb=(w*(1-t)**2).sum(1);ab=(w*t*(1-t)).sum(1); det=aa*bb-ab*ab; ok=det>1e-6; det=np.where(ok,det,1)
            X=(px*(w*t)[:,:,None]).sum(1);Y=(px*(w*(1-t))[:,:,None]).sum(1)
            a=np.where(ok[:,None],np.clip((X*bb[:,None]-Y*ab[:,None])/det[:,None],0,255),A); b=np.where(ok[:,None],np.clip((Y*aa[:,None]-X*ab[:,None])/det[:,None],0,255),B)
    _,c0,c1,ix=best; out=np.zeros((n,8),np.uint8); out[:,0]=c0&255;out[:,1]=c0>>8;out[:,2]=c1&255;out[:,3]=c1>>8
    bits=(ix.astype(np.uint64)<<(np.arange(16,dtype=np.uint64)*np.uint64(2))).sum(1).astype(np.uint32)
    for k in range(4): out[:,4+k]=(bits>>np.uint32(8*k))&np.uint32(255)
    return out
def bc4(a):
    a=a.astype(np.int64); mx=a.max(1);mn=a.min(1); s=mx==mn; a0=np.where(s&(mx<255),mx+1,mx); a1=np.where(s&(mx==255),254,mn); n=len(a)
    P=np.zeros((n,8)); P[:,0]=a0;P[:,1]=a1
    for i in range(1,7): P[:,1+i]=((7-i)*a0+i*a1)//7
    ix=np.abs(a[:,:,None]-P[:,None]).argmin(2)
    # 0·255가 섞인 블록은 6단계+0/255 방식도 시도
    e1=(np.take_along_axis(np.abs(a[:,:,None]-P[:,None]),ix[:,:,None],2)**2).sum((1,2))
    in_=np.where((a>0)&(a<255),a,-1); lo=np.where(in_>=0,in_,999).min(1); hi=in_.max(1); ok=(hi>=0); lo=np.where(ok,lo,0);hi=np.where(ok,hi,0)
    R=np.zeros((n,8)); R[:,0]=lo;R[:,1]=hi
    for i in range(1,5): R[:,1+i]=((5-i)*lo+i*hi)//5
    R[:,6]=0;R[:,7]=255; D=np.abs(a[:,:,None]-R[:,None]); jx=D.argmin(2); e2=(np.take_along_axis(D,jx[:,:,None],2)**2).sum((1,2)); k=e2<e1
    a0=np.where(k,lo,a0);a1=np.where(k,hi,a1);ix=np.where(k[:,None],jx,ix)
    out=np.zeros((n,8),np.uint8); out[:,0]=a0;out[:,1]=a1; bits=(ix.astype(np.uint64)<<(np.arange(16,dtype=np.uint64)*np.uint64(3))).sum(1)
    for i in range(6): out[:,2+i]=(bits>>np.uint64(8*i))&np.uint64(255)
    return out
def enc(d,img,i=0):
    """원본 GXT d에 img(RGBA)를 넣는다. 원본과 같은 칸은 그대로 둔다"""
    o,sz,t,f,w,h,m=head(d,i); F=f>>24; old=dec(d,i); img=np.asarray(img); assert img.shape==old.shape,(img.shape,old.shape); out=bytearray(d)
    if F==0x0c:
        if t==0x60000000:
            st=(w+7)&~7; A=np.frombuffer(out,np.uint8,st*h*4,o).reshape(h,st,4); A[:,:w]=img[:,:,[2,1,0,3]]
        else:
            W,H=p2(w),p2(h); x,y=order(W,H); a=np.zeros((H,W,4),np.uint8); A=np.frombuffer(out,np.uint8,W*H*4,o).reshape(-1,4); a[y,x]=A; a[:h,:w]=img[:,:,[2,1,0,3]]; A[:]=a[y,x]
        return bytes(out)
    o,sz,t,f,w,h,m=head(d,i); F=f>>24
    if F in(0x98,0x0c):    # 압축 없는 그림
        n=3 if F==0x98 else 4; r=bytearray(d); px=np.asarray(img)[:,:,[2,1,0] if n==3 else [2,1,0,3]]
        if t==0x60000000:
            st=sz//h//3 if n==3 else (w+7)&~7; a=np.frombuffer(r,np.uint8,st*h*n,o).reshape(h,st,n); a[:,:w]=px
        else:
            W,Hh=p2(w),p2(h); x,y=order(W,Hh); A=np.zeros((Hh,W,n),np.uint8); A[:h,:w]=px; np.frombuffer(r,np.uint8,W*Hh*n,o).reshape(-1,n)[:]=A[y,x]
        return bytes(r)
    bs,bw,bh,x,y=layout(d,i); P=np.zeros((bh*4,bw*4,4),np.uint8); P[:h,:w]=img; O=P.copy(); O[:h,:w]=old
    T=lambda z:z.reshape(bh,4,bw,4,4).transpose(0,2,1,3,4).reshape(bh,bw,16,4)[y,x]
    N,Q=T(P),T(O); ch=np.nonzero((N!=Q).any((1,2)))[0]
    if len(ch)==0: return d
    B=np.frombuffer(out,np.uint8,bw*bh*bs,o).reshape(-1,bs); q=N[ch].astype(np.float32); al=q[:,:,3]/255 if bs==16 else np.ones(q.shape[:2],np.float32)
    B[ch,bs-8:]=bc1(q[:,:,:3],al)
    if F==0x87: B[ch,:8]=bc4(N[ch][:,:,3])
    if F==0x86:
        v=np.rint(N[ch][:,:,3]/17).astype(np.uint8); B[ch,:8]=v[:,::2]|(v[:,1::2]<<4)
    return bytes(out)
