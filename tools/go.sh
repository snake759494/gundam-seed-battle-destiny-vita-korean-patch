# go.sh 이름 대기초 키...  : 키를 누르고 찍기
. tools/env.sh; n=$1; w=$2; shift 2
for k in "$@"; do case $k in w*) sleep ${k#w};; *) python tools/emu.py key $k; sleep 0.6;; esac; done; sleep $w; python tools/emu.py shot orig/$n.png
