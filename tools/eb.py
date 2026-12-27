"""eb.py: 실행파일 문구 교체 → build/eboot.bin"""
import os,struct,mkself
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R={0x789f3c:'서버에서 아이템을 받기 위해 "near"를 실행하시겠습니까?',0x78a08c:'통신 오류가 발생했습니다.',0x78a604:'통신 오류가 발생했습니다.',
0x78b110:'%s(환장)',0x78b11c:'%s(변형)',0x78b128:'%s(퍼지)',0x78b240:'MS 선택(×로 뒤로)',0x78b25c:'건담',0x78b26c:'건캐논',0x78b280:'건탱크',0x78b290:'짐',0x78b298:'자쿠',0x78b2a0:'구프',0x78b2a8:'돔',
0x78b3e8:'MS 튜닝 화면(○로 무장 튜닝 화면으로 ×로 뒤로)',0x78b518:'애드혹 통신 플레이',0x78b83c:'투표 포인트 입력',0x78c264:'결과 화면(○로 미션 종료 ×로 재시도)',
0x78c6c0:'SEED 연합 프롤로그',0x78c6dc:'SEED 자프트 프롤로그',0x78c6fc:'SEED 클라인From자프트 프롤로그',0x78c72c:'SEED 클라인From연합 프롤로그',0x78c758:'DESTINY 프롤로그',
0x78c770:'DESTINY 클라인from연합\t프롤로그',0x78c7a0:'DESTINY 클라인from자프트 프롤로그',0x78c7d4:'SEED 연합 에필로그',0x78c7f0:'SEED 자프트 에필로그',0x78c810:'SEED 클라인 에필로그',0x78c834:'DESTINY 에필로그',
0x78e404:'프로그램을 정지합니다',0x78ed78:'이름을 입력하세요',0x790b30:'방 %02d',0x795b1c:'예',0x795b28:'아니요',0x795c34:'방 이름 입력',0x795cbc:'가산',0x795cc4:'종료',0x795ccc:'LIVEAREA등록',0x795cdc:'투표 화면',0x795cf0:'지난달 결과로'}
def make():
    d=bytearray(open(H+'/orig/eboot.elf','rb').read())
    for o,s in R.items():
        e=d.index(b'\0',o); k=e
        while d[k]==0: k+=1
        b=s.encode(); assert len(b)<k-o,(s,len(b),k-o); d[o:k]=b+b'\0'*(k-o-len(b))
    return bytes(d)
def main():
    os.makedirs(H+'/build',exist_ok=True); open(H+'/build/eboot.bin','wb').write(mkself.make(make(),open(H+'/base/PCSG00040/eboot.bin','rb').read()))
if __name__=='__main__': main()
