"""Writes try_it.tab.txt: a run-up of the cutaway. Gas streams are illustrated, not solved."""
import json,sys
from math import cos,sin,radians
K=float(sys.argv[2]) if len(sys.argv)>2 else 1
RPM,KW=(45000,200) if K==1 else (31820,400)
def pt(x,r,t): return [f"{x*K:.1f} mm",f"{r*cos(radians(t))*K:.1f} mm",f"{r*sin(radians(t))*K:.1f} mm"]
cold=[(40,215),(200,170),(290,125),(345,108),(390,52),(418,58),(436,84),(444,118),(445,160),(452,176),(484,179)]
hot=[(498,130),(540,132),(590,128),(630,105),(660,86),(700,87),(750,89),(803,92),(850,100),(900,115)]
ex=[(900,115),(1000,125),(1100,130),(1300,135),(1500,140)]
props={}
def stream(n,path,t,d,sp,fin,col,swirl=0):
    P=[pt(x,r,t) for x,r in path]
    s={"tube":P,"d":f"{d*K:.0f} mm","flow":sp,"color":col}
    if fin: s["finish"]=fin
    props[n]={"on":"inlet_case","at":[0,0,0],"opacity":0,"shapes":[{**s,"ghost":True}]}
A=(110,140,170)
for i,t in enumerate(A):
    stream(f"air{i}",cold,t,13,"1.6 m/s",None,"#7fc4ff")
    stream(f"gas{i}",hot,t,15,"2 m/s","glow",["#fff0b8","#ffb347","#ff7a2a","#d9531e"])
    stream(f"exh{i}",ex,t,22,"2 m/s",None,["#d98a5a","#b9a79a"])
outs=[{"motor":"core_spin","speed":"run * 240 rpm","most":"4000 N·m"}]
for i in range(3):
    outs+=[{"change":f"air{i}","opacity":"min(0.8, 1.3 * run)"},{"change":f"gas{i}","opacity":"min(0.95, 1.4 * burn)"},{"change":f"exh{i}","opacity":"0.5 * burn"}]
outs+=[{"noise":"turbine","spinSpeed":f"run * {RPM} rpm","count":15,"level":"0.8 * run"},{"noise":"roar","frequency":"320 Hz","level":"0.6 * burn"},
 {"heat":"liner_outer","temperature":"20 °C + 760 K * hot"},
 {"mark":"Rotor","at":["inlet_case",*pt(570,30,150)],"text":"{run * %d rpm as spin (rpm)}"%RPM,"when":"run > 0.02"},
 {"mark":"Electric power","at":["inlet_case",*pt(130,80,120)],"text":"{run^3 * load / 100 * %d kW as power (kW)}"%KW,"when":"run > 0.02"}]
sp=1250*K
# the radiator module sits below the mounts, so the engine is held fixed instead of standing on blocks
tab={"title":"Try it","show":"world","format":"4.159","physics":8,"result":"illustrated","dark":True,
 "about":"Gas, glow and sound are drawn. The rotor turns slower than shown. Power is the target, not a result.",
 "design":{"fixed":True,"flexible":["core_shaft","impeller","tunnel_shaft","turbine_drum","flange_bolts","stretch_bolts","blade1","blade2","blade3","coupling","pma_shaft","magnets","sleeve","core_brg_f_inner","core_brg_a_inner","core_brg_f_balls","core_brg_a_balls","pma_brg_f_inner","pma_brg_a_inner","pma_brg_f_balls","pma_brg_a_balls","coupling_bolts","bearing_nuts","core_brg_f_cage","core_brg_a_cage","pma_brg_f_cage","pma_brg_a_cage"]},"props":props,"scaleProp":False,
 "joints":{"core_spin":{"sound":"plain","friction":"0 N·m"}},
 "camera":{"from":["-24 deg","16 deg"],"at":["inlet_case",f"{560*K:.0f} mm",0,"-10 mm"],"span":f"{sp:.0f} mm"},
 "sliders":[{"name":"Electric load","id":"load","range":[0,100],"value":80,"unit":"%"}],
 "scenes":[
  {"title":"Run up","duration":"14 s","expect":["turns of core_spin over 5"],"inputs":[],
   "steps":[{"t":"0.5 s","for":"0.5 s","set":"on","to":1,"button":"Start it"},
            {"t":"10 s","for":"0.5 s","set":"on","to":0,"button":"Shut down"}],
   "electronics":{"loop":{"run":"smooth(on, 1.5 s)","burn":"smooth(is(run > 0.25, 1) * on * (0.6 + 0.4 * load / 100), 0.5 s)","hot":"smooth(burn, 2 s)"},"outputs":outs}},
  {"title":"Hot section","duration":"14 s","expect":["turns of core_spin over 5"],"inputs":[],
   "camera":{"from":["-22 deg","20 deg"],"at":["inlet_case",f"{690*K:.0f} mm","-30 mm","20 mm"],"span":f"{560*K:.0f} mm"},
   "steps":[{"t":"0.5 s","for":"0.5 s","set":"on","to":1,"button":"Start it"},
            {"t":"10 s","for":"0.5 s","set":"on","to":0,"button":"Shut down"}],
   "electronics":{"loop":{"run":"smooth(on, 1.5 s)","burn":"smooth(is(run > 0.25, 1) * on * (0.6 + 0.4 * load / 100), 0.5 s)","hot":"smooth(burn, 2 s)"},"outputs":[o for o in outs if o.get("mark")!="Electric power"]}}]}
json.dump(tab,open(sys.argv[1],'w'),indent=1,ensure_ascii=False)
