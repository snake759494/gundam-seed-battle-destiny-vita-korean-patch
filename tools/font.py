"""font.py: font_j24x24에 한글 2,350자와 번역에 쓴 글자를 더한다"""
import struct,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import gxt
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=H+'/orig/x/data/resident/data/font/font_j24x24/font_j24x24'; N='data/font/font_j24x24/font_j24x24'
SZ=19; ADV=17; BL=18.5
def table(f=None):
    f=f or open(P+'.abf','rb').read(); n=struct.unpack_from('>I',f,0xf8)[0]//32
    return {g[0]:g for g in (struct.unpack_from('>IHHHHhhHH',f,0x100+32*i) for i in range(n))}
def chars():
    s=set()
    for a in range(0xb0,0xc9):
        for b in range(0xa1,0xff): s.add(bytes([a,b]).decode('euc-kr'))
    from ko import K
    have=table(); s|={c for k in K.values() for c in k if '가'<=c<='힣'}
    bad={c for k in K.values() for c in k if ord(c) not in have and c not in '\n·' and c not in s}
    assert not bad,bad
    return sorted(s)+['·']
def make():
    f=open(P+'.abf','rb').read(); g=open(P+'_0.gxt','rb').read(); T=table(f); C=chars(); a=gxt.dec(g)
    F=ImageFont.truetype(H+'/../NanumSquareNeo-dEb.ttf',SZ*4); per=2048//20; y0=1200
    for i,c in enumerate(C):
        im=Image.new('L',(160,160),0); ImageDraw.Draw(im).text((40,120),c,255,font=F,anchor='ls')
        # 4배로 그려 줄인다. 기준선은 줄 위에서 BL화소. 아래 끝이 22를 넘으면 세 줄 안내문의 셋째 줄이 안 나온다
        A=8 if c=='·' else ADV; w=F.getlength(c)/4; dx=(A-w)/2
        m=np.asarray(im.crop((40-int(round(dx*4))-4,int(120-BL*4),40-int(round(dx*4))-4+96,int(120-BL*4)+96)).resize((24,24),Image.BOX))
        ys=np.nonzero(m.max(1)>12)[0]; xs=np.nonzero(m.max(0)>12)[0]; t,b,l,r=ys[0],ys[-1]+1,xs[0],xs[-1]+1; q=m[t:b,l:r]
        assert q.shape[0]<=20 and q.shape[1]<=20,(c,q.shape)
        X=(i%per)*20; Y=y0+i//per*20; a[Y:Y+q.shape[0],X:X+q.shape[1],3]=q; a[Y:Y+q.shape[0],X:X+q.shape[1],:3]=np.where(q[...,None]>0,255,0)
        T[ord(c)]=(ord(c),X,Y,q.shape[1],q.shape[0],l-1,t,A,15)
    for c,x,w in(('「',2,10),('」',1,10),('『',1,11),('』',1,11)):   # 전각 괄호의 빈 폭을 줄인다
        z=list(T[ord(c)]); z[5]=x; z[7]=w; T[ord(c)]=tuple(z)
    body=b''.join(struct.pack('>IHHHHhhHH',*T[k])+b'\xfd'*12 for k in sorted(T)); n=len(T)
    h=bytearray(f[:0x100]); p=h.find(b'BFNTHCMN'); assert struct.unpack_from('>I',h,p+16)[0]==7051
    struct.pack_into('>I',h,p+16,n); struct.pack_into('>II',h,0xf8,32*n,32*n+16)
    return {N+'.abf':bytes(h)+body+f[0x100+7051*32:],N+'_0.gxt':gxt.enc(g,a)},T,a
if __name__=='__main__':
    r,T,a=make(); print({k:len(v) for k,v in r.items()},len(T))
    b=gxt.dec(r[N+'_0.gxt']); 
    def line(s,x0=4):
        im=np.zeros((26,900),np.uint8); x=x0
        for c in s:
            g=T[ord(c)]; q=b[g[2]:g[2]+g[4],g[1]:g[1]+g[3],3]; im[g[6]:g[6]+g[4],x+g[5]:x+g[5]+g[3]]=np.maximum(im[g[6]:g[6]+g[4],x+g[5]:x+g[5]+g[3]],q); x+=g[7]
        return im
# (일본어 원문이 든 줄이라 공개판에서는 뺐습니다)
    Image.fromarray(np.vstack([line(s) for s in L])).resize((1800,208),0).save(H+'/orig/f3.png')
