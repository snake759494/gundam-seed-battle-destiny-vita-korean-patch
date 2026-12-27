import sys,mmap,os,collections,pickle; sys.path.insert(0,'tools'); import apk
n=sys.argv[1]; f=open(apk.D+n+'.apk','rb'); d=mmap.mmap(f.fileno(),0,access=1); L=[]
for t in apk.toc(d): L.append((n,'',)+t)
for nm,p,o,s in apk.fsls(d):
    try: h=apk.fshd(d[o:o+min(s,1<<20)])
    except Exception as e: print('!',nm,repr(e)); continue
    for t in h: L.append((n,nm)+t)
pickle.dump(L,open('orig/ls_%s.pkl'%n,'wb'))
