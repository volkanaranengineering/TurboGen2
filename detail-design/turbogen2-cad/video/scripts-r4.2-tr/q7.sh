# renders every frame of both videos in blocks of 200 with 4 workers
cd /home/user; { for a in $(seq 0 200 6400); do echo "video7 $a $((a+200>6457?6457:a+200))"; done; for a in $(seq 0 200 6600); do echo "mfg7 $a $((a+200>6720?6720:a+200))"; done; } | nl -v8400 | xargs -P4 -L1 bash -c 'cd /home/user/$1; node go.mjs frames $2 $3 fr $0 >q_$2.log 2>&1'
