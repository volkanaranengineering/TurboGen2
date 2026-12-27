"""Half-section check drawing of the Design Revision 3 rotors from the exported geometry."""
import json,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Rectangle as Rc
O=str(__import__('pathlib').Path(__file__).resolve().parents[1])+'/';d=json.load(open(O+'TG200-core-r3.json'))
f,ax=plt.subplots(figsize=(15,4.8),dpi=130);C=dict(drum='#8a94a6',imp='#5b8fc9',bl='#c2703d',v='#d9b38c',sh='#6b7280',mag='#a14a5c',sl='#2f3437',st='#7fa37f',b='#e0a500')
P=lambda p,c:ax.add_patch(Polygon(p,fc=c,ec='k',lw=.5));B=lambda x0,x1,a,b,c:ax.add_patch(Rc((x0,a),x1-x0,b-a,fc=c,ec='k',lw=.5))
P(d['turbine_drum']['profile_x_r'],C['drum']);P(d['impeller']['profile_x_r'],C['imp'])
for r,R in zip([q for q in d['turbine_rows'] if q['row'][0]=='R'],d['turbine_drum']['rim_radius']):B(r['x_mid']-9,r['x_mid']+9,R,r['hub_dia']/2,'#b98a6a');B(r['x_mid']-11,r['x_mid']+11,r['hub_dia']/2,r['tip_dia']/2,C['bl'])
for r in d['turbine_rows']:
    if r['row'][0]=='V':B(r['x_mid']-10,r['x_mid']+10,r['hub_dia']/2,r['tip_dia']/2,C['v'])
t=d['shafts']['tunnel'];B(*t['x'][:2],t['id']/2,t['od']/2,C['sh']);w=t['bolt_web'];B(*w['x'],w['hole_dia']/2,t['id']/2,C['sh']);z=d['diffuser_turn'];v=z['deswirl_vanes'];B(*v['x'],v['inner_dia']/2,v['outer_dia']/2,C['v']);B(*z['case_x'],z['case_id']/2,z['case_od']/2,'#444');r=d['impeller_blade_ring'];B(*r['x'],r['inner_dia']/2,r['outer_dia']/2,'#444');B(*t['flange_x'],t['id']/2,t['flange_od']/2,C['sh']);q=d['shafts']['front'];B(*q['x'],q['id']/2,q['od']/2,C['sh'])
for n in('core_front','core_aft'):b=d['bearings'][n];B(b['x']-7,b['x']+7,b['bore']/2,b['od']/2,C['b'])
a=d['alternator'];B(0,290,7.2,16,C['sh'])
for k,c in(('rotor_yoke_dia','#9aa3ad'),('magnet_dia',C['mag']),('sleeve_dia',C['sl'])):B(*a['stack'],a[k][0]/2,a[k][1]/2,c)
B(*a['stack'],a['stator_bore']/2,a['stator_od']/2,C['st'])
for s in(-1,1):e=a['stack'][0]-35 if s<0 else a['stack'][1];B(e,e+35,a['stator_bore']/2+2,a['stator_bore']/2+18,'#c98a3d')
for x in d['bearings']['pma']['x']:B(x-7,x+7,16,31,C['b'])
[B(*z['x'],116,116+z['thickness'],'#444') for z in d['containment_ring']['steps']]
z=d['diffuser_vanes'];B(*z['x'],z['inner_radius'],z['outer_radius'],C['v'])
j=d['structural_joint'];P([[j['x'][0],j['radius'][0]],[j['x'][1],j['radius'][1]],[j['x'][1],j['radius'][1]-5],[j['x'][0],j['radius'][0]-5]],'#9fb7a5')
z=d['fire_zone'];B(z['bulkhead_x'],z['bulkhead_x']+1,187,237,'#b22')
ax.set_xlim(-10,910);ax.set_ylim(0,245);ax.set_aspect('equal');ax.set_xlabel('x (mm)');ax.set_ylabel('radius (mm)');ax.set_title('TG200 Design Revision 3 rotors, half section (stators, burner and casings mostly omitted)')
f.tight_layout();f.savefig(O+'TG200-rotor-section-r3.png')
