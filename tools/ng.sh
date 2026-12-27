# ng.sh: 타이틀까지 기다렸다가 새 게임 → 튜토리얼 출격
. tools/env.sh; export SHOTWAIT=20
for i in $(seq 60); do grep -q bgm_38 tools/vita3k/vita3k.log && break; sleep 1; done; sleep 3
python tools/run.py k3 start w3 circle w4 circle w3 right w1 circle w3 t:가온 w1 c:829,78 w2 s up w1 circle w3 circle w3 s right w1 s circle w6 s
