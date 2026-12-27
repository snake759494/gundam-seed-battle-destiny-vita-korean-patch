"""wchk.py: 같은 파일·같은 종류 안에서 번역문의 가로 폭이 원문 최대 폭을 넘거나 줄 수가 원문 최대를 넘는 글을 찾는다"""
import glob,collections,gop,font
from ko import K,U
H=font.H; r,T,_=font.make(); ix={u:i for i,u in enumerate(U)}
def w(s): return max(sum(T[ord(c)][7] if ord(c) in T else 24 for c in l) for l in s.split('\n'))
seen=set()
for f in sorted(glob.glob(H+'/orig/x/**/*.gop',recursive=True)):
    n=f.replace('\\','/').split('/data/',2)[-1]
    if n in seen: continue
    seen.add(n); S=[s for s in gop.strs(open(f,'rb').read()) if s in ix and ix[s] in K]
    if not S: continue
    g=collections.defaultdict(list)
    for s in S: g[0 if 'event' in n and 'text' in n.lower() else ('L' if '\n' in s or w(s)>300 else 'S')].append(s)
    for k,L in g.items():
        mw=max(map(w,L)); ml=max(s.count('\n') for s in L); bad=[(w(K[ix[s]])-mw,ix[s],K[ix[s]]) for s in L if w(K[ix[s]])>mw or K[ix[s]].count('\n')>ml]
        if bad: print(n,k,'최대',mw,ml+1,'줄',len(L),'개 중',len(bad)); [print('   ',x[0],x[1],repr(x[2])) for x in sorted(bad,reverse=True)[:12]]
