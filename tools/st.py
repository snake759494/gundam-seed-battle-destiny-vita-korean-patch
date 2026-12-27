import pickle,collections,os
for n in 'data mission character field unit sound'.split():
    L=pickle.load(open('orig/ls_%s.pkl'%n,'rb')); c=collections.Counter((('pack' if x[1] else 'toc'),os.path.splitext(x[2])[1],x[4]) for x in L); print(n,len(L),dict(c))
L=pickle.load(open('orig/ls_data.pkl','rb')); c=collections.defaultdict(lambda:[0,0])
for x in L:
    k=(x[1],os.path.dirname(x[2]),os.path.splitext(x[2])[1]); c[k][0]+=1; c[k][1]+=x[6]
P=collections.defaultdict(list)
for (a,b,e),v in sorted(c.items()): P[a].append((b,e,v[0],v[1]//1024))
for a in P:
    print('##',a,len(P[a])); [print('  ',*x) for x in P[a][:90]]
