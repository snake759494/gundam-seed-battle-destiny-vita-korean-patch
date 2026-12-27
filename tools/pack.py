"""pack.py: base 자료에 바뀐 파일을 넣어 build/에 apk와 pack.idx를 만든다"""
import struct,zlib,hashlib,os,shutil,mmap,sys
import apk
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B=H+'/base/PCSG00040/data/'; O=H+'/build/data/'
NUM={'character':0,'data':1,'field':2,'mission':3,'sound':4,'unit':5}
def bundle(b,rep):
    """하위 묶음에서 rep에 있는 파일을 바꾼 새 묶음(없으면 None)"""
    X=apk.fshd(b); hit=[x for x in X if x[0] in rep]
    if not hit: return None
    first=min(x[3] for x in X); out=bytearray(b[:first])
    for nm,pos,f,o,s,z in sorted(X,key=lambda x:x[3]):
        out+=b'\0'*(-len(out)%16)
        if nm in rep:
            n=rep[nm]; c=zlib.compress(n,6)
            if z==0: c=n; z2=0
            else: z2=len(c)
            struct.pack_into('<QQQ',out,pos+8,len(out),len(n),z2); out+=c
        else:
            struct.pack_into('<Q',out,pos+8,len(out)); out+=b[o:o+(z or s)]
    out+=b'\0'*(-len(out)%16)
    return bytes(out)
def build(rep,packs=('data','mission','character','field','unit')):
    os.makedirs(O,exist_ok=True); used=set(); idx=bytearray(open(B+'pack.idx','rb').read()); C=apk.info(idx)
    ip,_=C['PACKTOC']; es,n=struct.unpack_from('<2I',idx,ip); IT={}
    for k in range(n):
        q=ip+16+es*k; f,nm,pk,_,o=struct.unpack_from('<IIIIQ',idx,q)
        if not f&1: IT.setdefault((pk,o),[]).append(q)
    fp,_=C['PACKFSLS']; IF={}
    for k in range(struct.unpack_from('<I',idx,fp)[0]):
        q=fp+16+40*k; nm,pk,o=struct.unpack_from('<IIQ',idx,q); IF[pk,o]=q
    done=[]
    for p in packs:
        num=NUM[p]; F=open(B+p+'.apk','rb'); m=mmap.mmap(F.fileno(),0,access=mmap.ACCESS_READ); T=apk.toc(m); S=apk.fsls(m); L=len(m)
        starts=sorted({x[3] for x in T}|{x[2] for x in S}|{L}); import bisect
        slot=lambda o:starts[bisect.bisect_right(starts,o)]-o
        W=[]; end=[L]
        def place(o,data,al):
            if len(data)<=slot(o): W.append((o,data)); return o
            e=end[0]+(-end[0]%al); W.append((e,data)); end[0]=e+len(data); return e
        for nm,pos,f,o,s,z in T:
            if nm not in rep: continue
            used.add(nm); d=rep[nm]; c=zlib.compress(d,9) if f&512 and z else d; z2=len(c) if f&512 and z else z
            no=place(o,c,512); W.append((pos+16,struct.pack('<QQQ',no,len(d),z2)))
            for q in IT[num,o]: struct.pack_into('<QQQ',idx,q+16,no,len(d),z2)
        for nm,pos,o,s in S:
            b=m[o:o+s]; r=bundle(b,rep)
            if r is None: continue
            used|={x[0] for x in apk.fshd(b)}&rep.keys(); no=place(o,r,2048); e=struct.pack('<QQ',no,len(r))+hashlib.md5(r).digest()
            W.append((pos+8,e)); q=IF[num,o]; idx[q+8:q+40]=e
        if not W: continue
        t=O+p+'.apk'; shutil.copyfile(B+p+'.apk',t)
        with open(t,'r+b') as g:
            for o,d in W: g.seek(o); g.write(d)
            g.seek(0,2); 
            if g.tell()%16: g.write(b'\0'*(-g.tell()%16))
        done.append((p,len(W),L,os.path.getsize(t)))
    open(O+'pack.idx','wb').write(idx)
    print(done,'못 찾은 파일:',sorted(set(rep)-used)[:10])
