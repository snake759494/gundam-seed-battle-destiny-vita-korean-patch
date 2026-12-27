import struct,apk
def strs(d): return apk.strs(d,apk.info(d))
def rebuild(d,new):
    """new: {문자열 번호: 새 글} → 새 파일. 문자열표만 다시 만든다"""
    out=bytearray(); C=list(apk.chunks(d)); p0=0
    out+=d[:C[0][1]-16]
    for t,p,s in C:
        if t!='GENESTRT': out+=d[p-16:p+s]; continue
        n,a,b,sz=struct.unpack_from('<4I',d,p); S=strs(d); of=[];body=bytearray(b'')
        old=struct.unpack_from('<%dI'%n,d,p+a)
        for i in range(n):
            of.append(len(body)); body+=(new.get(i,S[i])).encode()+b'\0'
        # 원본 문자열표의 남는 자리(정렬)는 0으로 채움
        body+=b'\0'*(-(b+len(body))%16); h=bytearray(d[p:p+b]); struct.pack_into('<I',h,12,b+len(body)); struct.pack_into('<%dI'%n,h,a,*of)
        out+=b'GENESTRT'+struct.pack('<Q',b+len(body))+h+body
    e=C[-1][1]+C[-1][2]; out+=d[e:]
    return bytes(out)
