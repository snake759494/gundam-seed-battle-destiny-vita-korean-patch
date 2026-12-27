"""fake/decrypted SELF -> per segment data"""
import struct,zlib,sys
def segs(d):
    elf_off=struct.unpack_from('<Q',d,0x40)[0]; ph_off=struct.unpack_from('<Q',d,0x48)[0]; si=struct.unpack_from('<Q',d,0x58)[0]
    n=struct.unpack_from('<H',d,elf_off+0x2c)[0]; r=[]
    for i in range(n):
        ph=struct.unpack_from('<8I',d,ph_off+32*i); off,sz,comp,_,enc,_=struct.unpack_from('<QQIIII',d,si+32*i)
        raw=d[off:off+sz]; dd=zlib.decompress(raw) if comp==2 else raw
        r.append(dict(ph=ph,off=off,sz=sz,comp=comp,enc=enc,data=dd,sioff=si+32*i))
    return r
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    for i,s in enumerate(segs(d)):
        print(i,[hex(x) for x in s['ph']],hex(s['off']),hex(s['sz']),s['comp'],s['enc'],len(s['data']))
        if len(sys.argv)>2: open(sys.argv[2]+'%d.bin'%i,'wb').write(s['data'])
