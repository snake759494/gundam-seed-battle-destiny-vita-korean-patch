# boot.sh: 에뮬을 다시 켜고 저장을 불러와 메인 메뉴까지
. tools/env.sh; python tools/emu.py kill; sleep 2; rm -f tools/vita3k/vita3k.log; python tools/emu.py launch
until grep -q bgm_35 tools/vita3k/vita3k.log; do sleep 1; done; sleep 4
python tools/run.py k3 start w3 circle w2 down w1 cross w2 right w1 cross w4 cross w6 s
