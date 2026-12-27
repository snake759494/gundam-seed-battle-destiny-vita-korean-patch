"""qa.py auto [OM|CL|ZA]|gallery|lose|off: 설치된 data.apk의 event_mission.lua를 검수용으로 바꾸거나 되돌린다(배포본 build/는 그대로)
auto=시작 직후 자동 승리, gallery=전투 안내문 전부 차례로 표시"""
import sys,os,re,glob,struct,hashlib,shutil,mmap
import apk,pack
H=pack.H; A=H+'/v3kpref/ux0/app/PCSG00040/data/'; B=H+'/build/data/'; mode=sys.argv[1]
shutil.copyfile(B+'pack.idx',A+'pack.idx')
if os.path.getsize(A+'data.apk')!=os.path.getsize(B+'data.apk'): os.truncate(A+'data.apk',os.path.getsize(B+'data.apk'))
N='data/script/common/event_mission.lua'
src=open(H+'/orig/x/data/common_script/'+N,'rb').read()
ids=[];fin={};own={}
for f in sorted(glob.glob(H+'/orig/x/mission/mission_m*/data/script/*.lua')):
    s=re.sub(r'--\[\[.*?\]\]|--[^\n]*','',open(f,encoding='utf8').read(),flags=re.S)
    k=os.path.basename(f)[:-4]; ids=list(dict.fromkeys(ids+re.findall(r'"(TEXT_\w+)"',s)))
    own[k]=list(dict.fromkeys(re.findall(r'"(TEXT_\w+)"',s)))
    fs=re.findall(r'function (BATTLEFINISH\w*|\w*FINISH\w*|\w*CLEAR\w*)\(\)',s)
    if 'BATTLEFINISH' not in fs: fin[k]=fs
if mode=='show': print(len(ids),ids[:5],fin); sys.exit()
q='\r\nlocal _r=_retry\r\nfunction _retry(f,...)\r\n local a=...\r\n if f==EQVoice or f==EQCharaVoice or f==EQWaitVoice or f==EQFace or f==EQDeleteFace or f==WaitMusic or f==EQWait then return true end\r\n if (f==WaitTime or f==WaitElapsedTime) and type(a)==\"number\" and a>0.6 then return _r(f,a*0.35) end\r\n return _r(f,...)\r\nend\r\nlocal _q=MISSION_START_EVENT\r\nfunction MISSION_START_EVENT(a)\r\n _q(a)\r\n'
if mode=='gallery': q+=' local T={%s}\r\n local t=T[GetSystemVar(SVS_SCRIPT_FILENAME)] or {}\r\n for i=1,#t do CreateText(t[i]); _retry(WaitTime,0.5); DeleteText(); _retry(WaitTime,0.05) end\r\n'%','.join('%s={%s}'%(k,','.join('"%s"'%x for x in v)) for k,v in own.items() if v)
if mode=='lose': q+=' TIMER_FAIL_OVER()\r\nend\r\n'
else:
    if len(sys.argv)>2:  # auto 71편세력 [73편세력]
        F=sys.argv[2:]; F=F+F[:1] if len(F)<2 else F; ix=lambda x:('OM','CL','ZA').index(x)
        q+=' local d=string.sub(tostring(GetSystemVar(SVS_SCRIPT_FILENAME)),1,3)=="mc3" local n=d and %d or %d\r\n for i=0,5 do if (i>=3)==d and i~=n then pcall(SetScenarioFlag,i,OFF) end end SetSystemVar(SVS_FORCE_SELECT,d and "%s" or "%s")\r\n'%(ix(F[1])+3,ix(F[0]),F[1],F[0])
    q+=' local f=BATTLEFINISH or BATTLEFINISH1\r\n if f and GetSystemVar(SVN_MISSION_TEST)~=9 then SetSystemVar(SVN_MISSION_TEST,GetSystemVar(SVN_MISSION_TEST)); if string.find(tostring(GetSystemVar(SVS_SCRIPT_FILENAME)),"mc1cl_003_1") then SetSystemVar(SVN_SCRIPT_VAR2,1) end f() end\r\nend\r\n'
def put(rep):
    F=open(B+'data.apk','rb'); m=mmap.mmap(F.fileno(),0,access=mmap.ACCESS_READ); S=apk.fsls(m); g=open(A+'data.apk','r+b')
    idx=bytearray(open(B+'pack.idx','rb').read()); C=apk.info(idx); fp,_=C['PACKFSLS']; IF={}
    for k in range(struct.unpack_from('<I',idx,fp)[0]):
        p=fp+16+40*k; nm,pk,o=struct.unpack_from('<IIQ',idx,p); IF[pk,o]=p
    end=len(m); c=0
    for nm,pos,o,s in S:
        b=m[o:o+s]
        if mode=='off':
            if nm=='common_script' or 'script' in nm: g.seek(pos+8); g.write(m[pos+8:pos+40])
            continue
        if 'script' not in nm: continue
        r=pack.bundle(b,rep)
        if r is None: continue
        no=end+(-end%2048); g.seek(no); g.write(r); end=no+len(r); g.write(b'\0'*(-end%16))
        e=struct.pack('<QQ',no,len(r))+hashlib.md5(r).digest(); g.seek(pos+8); g.write(e); p=IF[1,o]; idx[p+8:p+40]=e; c+=1
    open(A+'pack.idx','wb').write(idx); print(mode,c,'묶음')
put({N:src+q.encode()})
