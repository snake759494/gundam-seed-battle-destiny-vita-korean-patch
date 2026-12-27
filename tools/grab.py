"""grab.py 이름: 지금 화면을 orig/shot/이름.png로"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import emu
for n in sys.argv[1:]: emu.shot(os.path.dirname(emu.HERE)+'/orig/shot/%s.png'%n)
