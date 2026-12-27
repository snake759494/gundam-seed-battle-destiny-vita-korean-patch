"""build.py: 전체 빌드 → build/ → 에뮬 설치(v3kpref). 인자 noinst면 설치 안 함"""
import sys,os,time,shutil
import text,eb,pack
H=pack.H; t=time.time()
r=text.files()
try:
    import images; r.update(images.files())
except ImportError: pass
pack.build(r); eb.main()
if 'noinst' not in sys.argv:
    A=H+'/v3kpref/ux0/app/PCSG00040/'
    for n in os.listdir(H+'/build/data'): shutil.copyfile(H+'/build/data/'+n,A+'data/'+n)
    shutil.copyfile(H+'/build/eboot.bin',A+'eboot.bin')
print('%.0f초'%(time.time()-t))
