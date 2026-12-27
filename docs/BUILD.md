# 제작 방법

이 저장소의 소스는 패치를 어떻게 만들었는지 보여 주기 위한 것입니다. 일본어 원문 목록은 공개하지 않으므로, 저장소만으로 완성 파일을 그대로 다시 만들 수는 없습니다. 패치를 적용하려는 분은 릴리즈의 xdelta를 쓰면 됩니다.

## 준비물
- Python 3.10 이상, NumPy, Pillow, SciPy
- 나눔스퀘어 네오, 서울한강체 (작업 폴더의 상위 폴더에 둠)
- 일본판 PCSG00040 1.01의 복호화된 원본 → `base/PCSG00040`

## 파일 구조
게임 자료는 아트딩크의 묶음 파일(`data.apk`, `mission.apk` 등, 머리글 `ENDILTLE`/`PACKHEDR`)에 들어 있습니다. `PACKTOC`는 zlib으로 압축한 낱개 파일, `PACKFSLS`는 MD5가 붙은 하위 묶음이고, `pack.idx`는 모든 묶음의 목차를 합친 파일입니다. 같은 파일이 여러 하위 묶음에 겹쳐 들어 있어 전부 고쳐야 합니다.

| 도구 | 하는 일 |
| --- | --- |
| `tools/apk.py`, `tools/pack.py` | 묶음 읽기와 다시 만들기(`pack.idx`의 위치·크기·MD5 포함) |
| `tools/gop.py`, `tools/text.py` | 문자열표(GOP), 미션 배치표의 이름, 스크립트에 번역(`text/ko`)을 넣음 |
| `tools/font.py` | 비트맵 글꼴 `font_j24x24`에 한글 2,350자를 넣음 |
| `tools/gxt.py`, `tools/dxt.py` | GXT 텍스처 읽기·쓰기(BC1~3, 32비트, 24비트) |
| `tools/draw.py`, `tools/images.py`, `tools/spec*.py` | 원본 글자의 색·테두리·번짐·크기를 재서 같은 모양의 한글로 다시 그림 |
| `tools/man.py`, `tools/mantext.py`, `tools/sce.py` | 전자 설명서와 라이브 영역 그림 |
| `tools/eb.py`, `tools/mkself.py` | 실행 파일 안의 문자열 |
| `tools/build.py` | 전체 빌드 |
| `tools/dist.py` | 배포 꾸러미를 만들고 xdelta를 되돌려 맞춰 봄 |

`text/ko`의 형식은 `번호|번역`이고 줄바꿈은 `\n`입니다.

## 알아 두면 좋은 점
- 전투 안내문은 글자 아래 끝이 원본 한자(22화소)보다 내려가면 **셋째 줄이 통째로 안 나옵니다.** 한글도 이 선에 맞춰야 합니다.
- 기체 해설과 스킬 설명은 상자 폭을 넘으면 낱말 중간에서 줄이 바뀝니다. 빌드할 때 낱말 단위로 줄을 나눕니다.
