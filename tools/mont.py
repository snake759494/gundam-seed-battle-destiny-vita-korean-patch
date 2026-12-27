"""mont.py 출력 폭 파일...: 줄여지지 않게 이어 붙임"""
import sys
from PIL import Image
W=int(sys.argv[2]); x=y=h=0; P=[]
for f in sys.argv[3:]:
    im=Image.open(f).convert('RGBA'); 
    if x and x+im.width>W: x=0;y+=h+6;h=0
    P.append((im,x,y)); x+=im.width+6; h=max(h,im.height)
o=Image.new('RGBA',(max(a.width+x for a,x,_ in P),y+h),(70,90,110,255))
for a,x,y in P: o.alpha_composite(a,(x,y))
o.convert('RGB').save(sys.argv[1]); print(o.size)
