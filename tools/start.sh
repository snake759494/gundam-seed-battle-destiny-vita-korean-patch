# start.sh 이름 [go]: (go 없으면 에뮬 실행하고) 새 게임 → 출격까지
. tools/env.sh; export SHOTWAIT=10
if [ "$2" != go ]; then rm -f tools/vita3k/vita3k.log; python tools/emu.py launch; for i in $(seq 90); do grep -q bgm_38 tools/vita3k/vita3k.log 2>/dev/null && break; sleep 1; done; fi
python tools/run.py k3 u:title,start circle w4 circle w3 right w1 circle w3 t:$1 w1 c:829,78 w3 s up w1.5 circle w2.5 circle w3 circle w2.5 right w1 s circle w6
