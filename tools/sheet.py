"""sheet.py 출력 폭 파일... : 그림 모아 보기(회색 바탕, 이름표)"""
import sys
from PIL import Image,ImageDraw
def sheet(out,W,files,maxw=None,H=1500):
    x=y=rh=0; S=Image.new('RGB',(W,9000),(70,90,110)); D=ImageDraw.Draw(S)
    for f in files:
        im=Image.open(f).convert('RGBA'); 
        if maxw and im.width>maxw: im=im.resize((maxw,max(1,im.height*maxw//im.width)))
        if x+im.width>W: x=0;y+=rh+14;rh=0
        S.paste(im,(x,y+12),im); D.text((x,y),f.replace('\\','/').split('/')[-1][:-4].split('~',1)[-1],fill=(255,255,0)); x+=im.width+4; rh=max(rh,im.height)
    S.crop((0,0,W,y+rh+14)).save(out); print(S.width,y+rh+14)
if __name__=='__main__': sheet(sys.argv[1],int(sys.argv[2]),sys.argv[4:],int(sys.argv[3]))
