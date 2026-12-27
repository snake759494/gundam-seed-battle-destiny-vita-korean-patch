import json,glob,re,os
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
U=json.load(open(H+'/text/u.json',encoding='utf8'))
K={}
for f in sorted(glob.glob(H+'/text/ko/*.txt')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if l: a,b=l.split('|',1); assert int(a) not in K,(f,a); K[int(a)]=b.replace('\\n','\n')
back={u:K[i] for i,u in enumerate(U) if i in K}
for i,u in enumerate(U):
    if i in K: continue
    if u.startswith('EX ') and u[3:] in back: K[i]='EX '+back[u[3:]]
    m=re.fullmatch(r'戦闘(\d+)',u)
    if m: K[i]='전투 '+m[1]
