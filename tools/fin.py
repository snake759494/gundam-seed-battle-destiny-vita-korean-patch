"""fin.py 버전 날짜: README 채움, 배포 목록 복사, 릴리즈 zip 만들기"""
import sys,os,shutil,zipfile
V,D=sys.argv[1:3]; W=os.path.abspath(os.path.join(os.path.dirname(__file__),'..')); G=os.path.dirname(W); Z=f'Gundam_SEED_Battle_Destiny_Vita_KO_{V}.zip'
R=W+'/repo/README.md'; s=open(W+'/text/README.tpl.md',encoding='utf8').read()
sh=[l.strip().split('|') for l in open(W+'/text/shots.txt',encoding='utf8') if '|' in l][1:]
rows=['| | |','|:-:|:-:|']
for i in range(0,len(sh),2):
    c=[f'![{t}](docs/images/{f})<br>{t}' for f,t in sh[i:i+2]]+['']; rows.append(f'| {c[0]} | {c[1]} |')
s=s.replace('@VER@',V).replace('@DATE@',D).replace('@ZIP@',Z).replace('@LIMITS@','\n'.join('- '+l.strip().replace('<b>','**').replace('</b>','**') for l in open(W+'/text/limits.txt',encoding='utf8') if l.strip())).replace('@SHOTS@','\n'.join(rows))
open(R,'w',encoding='utf8',newline='\n').write(s); shutil.copyfile(W+'/release_manifest.json',W+'/repo/release_manifest.json'); shutil.copyfile(R,G+'/README.md')
X=G+'/SEED_BD_KR_xdelta'
with zipfile.ZipFile(f'{G}/{Z}','w',zipfile.ZIP_STORED) as z:
    for r,_,F in os.walk(X):
        for f in F: p=os.path.join(r,f); z.write(p,os.path.relpath(p,X))
    z.write(R,'README.md'); z.write(G+'/xdelta.exe','xdelta3.exe')
print(Z,os.path.getsize(f'{G}/{Z}'),len(zipfile.ZipFile(f'{G}/{Z}').namelist()))
