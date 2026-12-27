"""apk.py: PACK(.apk)·PACKFSHD 읽기"""
import struct,zlib,sys,os
D='v3kpref/ux0/app/PCSG00040/data/'
def chunks(d,p=0):
    while p+16<=len(d):
        t=bytes(d[p:p+8]); s=struct.unpack_from('<Q',d,p+8)[0]
        if not t.strip(b'\0'): break
        yield t.decode().strip(),p+16,s
        if t==b'GENEEOF ': break
        p+=16+s
def info(d):
    C={}
    for t,p,s in chunks(d): C.setdefault(t,(p,s))
    return C
def strs(d,C):
    p,s=C['GENESTRT']; n,a,b,sz=struct.unpack_from('<4I',d,p); offs=struct.unpack_from('<%dI'%n,d,p+a); base=p+b
    return [bytes(d[base+o:d.find(b'\0',base+o)]).decode('utf8') for o in offs]
def get(d,flag,o,size,z):
    return zlib.decompress(d[o:o+z]) if flag&512 and z else bytes(d[o:o+size])
def toc(d):
    """[(경로, 목차 항목 위치, flag, 오프셋, 크기, 압축크기)]"""
    C=info(d); S=strs(d,C); p,s=C['PACKTOC']; es,n=struct.unpack_from('<2I',d,p)
    T=[struct.unpack_from('<IIQQQQ',d,p+16+es*i) for i in range(n)]; out=[]
    def walk(i,path):
        f,nm,_,a,b,c=T[i]
        nm=(path+'/' if path else '')+S[nm] if i else ''
        if f&1:
            cnt=T[i][3]>>32
            for k in range(a&0xffffffff,(a&0xffffffff)+(a>>32)): walk(k,nm)
        else: out.append((nm,p+16+es*i,f,a,b,c))
    if n>0: walk(0,'')
    return out
def fsls(d):
    C=info(d); S=strs(d,C); p,s=C['PACKFSLS']; n=struct.unpack_from('<I',d,p)[0]
    return [(S[struct.unpack_from('<I',d,p+16+40*i)[0]],p+16+40*i)+struct.unpack_from('<QQ',d,p+24+40*i) for i in range(n)]
def fshd(b):
    """하위 묶음: [(이름, 항목위치, flag, 오프셋, 크기, 압축크기)]"""
    C=info(b); S=strs(b,C); p,_=C['PACKFSHD']; v,es,n,a=struct.unpack_from('<4I',b,p)
    r=[]
    for i in range(n):
        nm,f,o,s,z=struct.unpack_from('<IIQQQ',b,p+32+es*i); r.append((S[nm],p+32+es*i,f,o,s,z))
    return r
