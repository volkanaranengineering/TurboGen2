cd /home/user/op; for a in $(seq 0 150 10050); do echo "$a $((a+150))"; done | nl -v8400 | xargs -P4 -L1 bash -c 'node go.mjs frames $1 $2 fr $0 > q_$1.log 2>&1'; echo done > q.done
