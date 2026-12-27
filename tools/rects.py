"""rects.py [이름...]: ARK의 사각형 목록과, 그림 위에 번호를 겹쳐 그린 그림(orig/r/)"""
import sys,struct,glob,os,collections
import apk
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def rects(d):
    C=apk.info(d); p,s=C['ARK TEXS']; n,es,a=struct.unpack_from('<3I',d,p); T=[bytes(d[p+a+es*i:p+a+es*i+es]).split(b'\0')[0].decode() for i in range(n)]
    p,s=C['ARK TXOS']; n,es,a=struct.unpack_from('<3I',d,p); R=[]
    for i in range(n):
        v=struct.unpack_from('<12I',d,p+a+es*i); R.append(v)
    return T,R
def all_():
    A=collections.defaultdict(set)
    for f in glob.glob(H+'/orig/x/**/*.ark',recursive=True):
        d=open(f,'rb').read(); q=f.replace('\\','/').split('/data/',2)[-1].rsplit('/',1)[0]
        try: T,R=rects(d)
        except Exception as e: continue
        for v in R:
            t=v[1]|v[2]
            if t<len(T): A[q.replace('/','~')+'~'+T[t][:-4]].add((v[4],v[3],v[5],v[6]))
    return A
if __name__=='__main__':
    A=all_(); os.makedirs(H+'/orig/r',exist_ok=True)
    for n in sys.argv[1:]:
        R=sorted(A[n]); im=Image.open(H+'/orig/png/'+n+'.png').convert('RGBA'); b=Image.new('RGBA',im.size,(70,90,110,255)); b.alpha_composite(im); b=b.convert('RGB').resize((im.width*2,im.height*2)); D=ImageDraw.Draw(b)
        for i,(y,x,w,h) in enumerate(R):
            D.rectangle((x*2,y*2,(x+w)*2-1,(y+h)*2-1),outline=(255,0,255)); D.text((x*2+2,y*2+1),str(i),fill=(255,255,0))
        b.save(H+'/orig/r/'+n+'.png'); print(n,im.size,' '.join('%d:%d,%d,%d,%d'%(i,x,y,w,h) for i,(y,x,w,h) in enumerate(R)))
