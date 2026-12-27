#!/bin/bash
# regenerate and build all models, list overlaps, export the meshes
cd /home/user/gen; SR=/mnt/project-files/turbogen2-design-r3-systems
python3 routes_r3.py $SR/TG200-systems-r3.json 1 s200.json; python3 routes_r3.py $SR/TG400-systems-r3.json 1.41421356 s400.json
gen(){ python3 generate.py $1.json ../$3/project --name $4 --systems $2.json "${@:5}" || exit 1; }
gen tg200 s200 r TG200; gen tg200 s200 v_closed TG200 --closed; gen tg400 s400 v_tg400 TG400 --scale 1.41421356; gen tg400 s400 v_closed400 TG400 --scale 1.41421356 --closed
cd ..
for v in r v_closed v_tg400 v_closed400; do ./cad $v/project --picture $v/look.png >$v/log.txt 2>&1; echo "== $v"; grep -E "^ERROR|FAULT|KERNEL|empty|PROBLEM" $v/log.txt | cut -c1-400; python3 review/ov.py; done
(./cad r/project --built r_built.json >/dev/null 2>&1)& (./cad v_tg400/project --built v_tg400/built.json >/dev/null 2>&1)& wait; (./cad v_closed/project --built v_closed/built.json >/dev/null 2>&1)& (./cad v_closed400/project --built v_closed400/built.json >/dev/null 2>&1)& wait
