"""auto.py 폴더 분: 스토리/프리 미션 목록에서 NEW 미션을 골라 출격→자동 승리→결과→알림을 되풀이. 달라진 화면을 orig/폴더에 저장"""
import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import emu,numpy as np
from PIL import Image
H=os.path.dirname(emu.HERE); D=H+'/orig/'+sys.argv[1]; os.makedirs(D,exist_ok=True); END=time.time()+60*float(sys.argv[2]); os.environ['SHOTWAIT']='20'
n=len(os.listdir(D)); last=None; idle=0; LOG=open(D+'.log','a',encoding='utf8')
def log(*a): print(time.strftime('%H:%M:%S'),*a,file=LOG,flush=True)
def snap(keep=True):
    global n,last
    im=emu.shot(D+'/_t.png'); a=np.asarray(im.resize((240,136)).convert('L')).astype(int)
    if keep and (last is None or np.abs(a-last).max()>45): im.save('%s/%04d.jpg'%(D,n),quality=88); n+=1; last=a
    return np.asarray(im).astype(int)
R={}
for f in os.listdir(H+'/orig/ref'): 
    r=Image.open(H+'/orig/ref/'+f).convert('RGB'); b=r.getbbox(); R[f[:-4]]=(b,np.asarray(r.crop(b)).astype(int))
def on(a,k,t=16): b,r=R[k]; return np.abs(a[b[1]:b[3],b[0]:b[2]]-r).mean()<t
def bar(a,k): # 맨 아래 안내줄: 밝은 글자 모양만 비교
    b,r=R[k]; x=a[b[1]:b[3],b[0]:b[2]].min(2)>200; y=r.min(2)>200; return (x&y).sum()/max(1,(x|y).sum())>.7
NM=None
def news(a):  # 목록 안 NEW 표시들의 (y, 선택된 줄인지)
    global NM
    m=a[:,372:412].min(2)>200
    if NM is None: q=np.asarray(Image.open(H+'/orig/ref/newmark.png').convert('L'))>128; NM=q
    r=[]; y=20
    while y<505:
        w=m[y:y+9]; u=(w|NM).sum(); 
        if u and (w&NM).sum()/u>.6: r.append((y,a[y+12:y+35,70:130,1].mean()>110)); y+=20
        else: y+=1
    return r
def sely(a): v=a[:,70:130,1].mean(1); g=[y for y in range(20,505) if v[y]>110]; return np.median(g) if g else 0
moves=0; tabs=0; K=emu.key
def press(*k):
    for x in k: K(x); time.sleep(1.3 if x in 'circle l r' else .5)
def swap(i):  # 두 사람의 기체를 다른 것으로 바꿈
    pick=['l'] if i==1 else ['down']*(i-1) if i<5 else ['r']+['down']*(i-5)
    for row in ([],['down','down']): press('left','left','right',*row,'right','circle',*pick); snap(); press('circle')
def main():
    global moves,tabs
    stuck=0
    while time.time()<END:
        a=snap()
        if bar(a,'b_list'):
            # 줄을 찾아 NEW면 출격
            if os.path.exists(H+'/STOP'): os.remove(H+'/STOP'); log('멈춤'); return
            N=news(a); log('목록',N,'이동',moves,'탭',tabs)
            if any(z for _,z in N): K('circle'); time.sleep(3); moves=0; continue
            if N: K('down' if N[0][0]>sely(a)-30 else 'up'); moves+=1; time.sleep(.8)
            if N and moves<14: continue
            if not N and moves<9: K('down'); moves+=1; time.sleep(.8); continue
            K('r'); time.sleep(2); moves=0; tabs+=1
            if tabs>9: log('더 없음'); return
        elif bar(a,'b_detail'):
            tabs=0; log('상세'); K('square'); time.sleep(2); a=snap()
            if on(a,'ok2',30): K('circle'); time.sleep(8)
            else:
                stuck+=1; log('출격 못함',stuck); K('circle'); time.sleep(1.5); swap(stuck)
                if stuck>8: return
        elif bar(a,'b_result'):
            log('결과'); stuck=0; K('circle'); time.sleep(3)
        elif on(a,'force',14): log('세력 선택'); K('right'); time.sleep(1); snap(); K('circle'); time.sleep(2)
        elif on(a,'cancel_sel',22): K('right'); time.sleep(1); K('circle'); time.sleep(3)
        else: K('circle'); time.sleep(1.2)
    log('시간 끝')
if __name__=='__main__': main()
