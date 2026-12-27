#!/bin/bash
# TG200 Revision 4: regenerate and build both models. r4.sh [JSON]
cd /home/user/gen; SR=/mnt/project-files/turbogen2-design-r4-externals
python3 routes_r3.py $SR/TG200-systems-r4.json 1 s200r4.json
for v in closed cut; do
 s=$([ $v = closed ] && echo ../v_closed || echo ../r); d=../x_$v
 [ -f $d/project/manifest.txt ] || { rm -rf $d; mkdir $d; cp -r $s/project $d/project; }
 rm -f $d/project/*.part.txt $d/project/main.asm.txt
 python3 generate.py tg200.json $d/project --name TG200 --systems s200r4.json $([ $v = closed ] && echo --closed) || exit 1
 (cd ..; rm -f /tmp/overlaps.txt; ./cad x_$v/project --picture x_$v/look.png >x_$v/log.txt 2>&1; echo "== $v"; grep -E "^ERROR|FAULT|KERNEL|empty|PROBLEM|removes nothing" x_$v/log.txt | cut -c1-300; python3 review/ov.py; cp /tmp/overlaps.txt x_$v/)
done
