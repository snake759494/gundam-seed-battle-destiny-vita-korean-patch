"""text.py: 번역문·글꼴·스크립트 → {게임 안 경로: 새 내용}"""
import os,json,glob
import gop,apk,font
from ko import K,U,back
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# (일본어 원문이 든 줄이라 공개판에서는 뺐습니다)
# 배치표(csv)의 표시 이름 열: 전투 중 이름표·아군 게이지
NM=dict(x.split('=') for x in """アークエンジェル=아크엔젤
イージス艦（オーブ）=이지스함(오브)
エターナル=이터널
ガーティ・ルー=가티 루
ガーティー・ルー=가티 루
クサナギ=쿠사나기
ケルベロスバクゥハウンド=케르베로스 바쿠 하운드
シャトル=셔틀
シャトル（セイラン）=셔틀(세이란)
ドミニオン=도미니온
ミネルバ=미네르바
アマギ=아마기
アレックス・ディノ=알렉스 디노
イケヤ=이케야
イライジャ・キール=일라이저 킬
カノウ=카노
ガモフ=가모프
キクチ=키쿠치
コートニー・ヒエロニムス=코트니 히에로니무스
ゴウ=고
シャトル脱出=셔틀 탈출
トール・ケーニヒ=톨 쾨니히
ナナバルク=나나바르크
ニシザワ=니시자와
ハイネ・ヴェステンフルス=하이네 베스텐플루스
ババ=바바
バルサム・アーレンド=발삼 아렌드
ヒルダ・ハーケン=힐다 하켄
フォー・ソキウス=포 소키우스
フレイ・アルスター=프레이 알스터
ヘルダーリン=횔덜린
# (일본어 원문이 든 줄이라 공개판에서는 뺐습니다)
ホイジンガー=호이징거
ボギーワン=보기 원
マーズ・シメオン=마즈 시메온
マーレ・ストロード=마레 스트로드
ミゲル・アイマン=미겔 아이만
ミハイル・コースト=미하일 코스트
メサイア破壊=메사이어 파괴
メネラオス=메넬라오스
リーカ・シェダー=리카 셰더
ルカス・オドネル=루카스 오도넬
# (일본어 원문이 든 줄이라 공개판에서는 뺐습니다)
ルナ・イメリア=루나 이멜리아
レセップス=레셉스
レドニル・キサカ=레도닐 키사카
レナ・イメリア=레나 이멜리아
ヴェサリウス=베살리우스
母艦=모함
演習用標的=연습용 표적""".split('\n'))
def csvko(d):
    L=d.decode('utf8').split('\n')
    for i,l in enumerate(L):
        c=l.split(',')
        if len(c)>6 and c[0]=='' and c[5].lstrip('#') in NM: c[5]='#'*c[5].startswith('#')+NM[c[5].lstrip('#')]; L[i]=','.join(c)
    return '\n'.join(L).encode()
def wd(T,s): return sum(T[ord(c)][7] for c in s)
def wrap(T,s,w):
    out=[]
    for p in s.split('\n'):
        cur=''
        for word in p.split(' '):
            t=cur+' '+word if cur else word
            if cur and wd(T,t)>w: out.append(cur); cur=word
            else: cur=t
        out.append(cur)
    return '\n'.join(out)
def files():
    r,T,_=font.make(); tr={}; over=[]
    for i,u in enumerate(U):
        if i not in K: continue
        s=K[i]
        if 1590<=i<=2027 and len(u)>40:   # 기체 해설: 전각 32자 × 3줄
            s=wrap(T,s,570)
            if s.count('\n')>max(2,u.count('\n')): over.append((i,s.count('\n')+1))
        if 1276<=i<=1368: s=wrap(T,s,233)   # 파일럿 스킬 설명 칸(넘으면 글자 중간에서 꺾임)
        tr[u]=s
    if over: print('줄 넘침',over)
    seen={}
    for f in glob.glob(H+'/orig/x/**/*.gop',recursive=True)+glob.glob(H+'/orig/x/**/*.lua',recursive=True)+glob.glob(H+'/orig/x/**/*_l.csv',recursive=True):
        n='data/'+f.replace('\\','/').split('/data/',2)[-1]
        if n in seen: continue
        d=open(f,'rb').read(); seen[n]=1
        if n.endswith('.csv'): e=csvko(d)
        elif n.endswith('.lua'):
            e=d
            for a,b in LUA.items(): e=e.replace(a.encode(),b.encode())
        else:
            S=gop.strs(d); new={i:tr[s] for i,s in enumerate(S) if s in tr}
            e=gop.rebuild(d,new) if new else d
        if e!=d: r[n]=e
    return r
if __name__=='__main__': r=files(); print(len(r),[k for k in r if '.lua' in k],list(r)[:8])
