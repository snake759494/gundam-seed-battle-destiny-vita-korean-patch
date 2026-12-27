import subprocess,os,sys,time
H=os.path.dirname(os.path.abspath(__file__)); E=H+'/vita3k/Vita3K.exe'
si=subprocess.STARTUPINFO(); si.dwFlags=1; si.wShowWindow=7
p=subprocess.Popen([E,os.path.abspath(sys.argv[1])],cwd=H+'/vita3k',startupinfo=si,env=dict(os.environ,SDL_AUDIO_DRIVER='dummy'),stdout=-3,stderr=-3)
open(H+'/../emu.pid','w').write(str(p.pid)); L=H+'/vita3k/vita3k.log'; n=0
for i in range(100):
    time.sleep(1)
    try: s=open(L,encoding='utf8',errors='replace').read()
    except OSError: s=''
    if len(s)!=n: print(i,s[n:][:3000]); n=len(s); q=i
    elif s and i-q>25: break
    if p.poll() is not None: print('exit',p.returncode); break
