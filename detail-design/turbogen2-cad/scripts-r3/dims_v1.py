"""dims.json for generate.py from the version 1 geometry file. Lengths are divided by the scale, so TG200 and TG400 share one model.
   python3 dims_v1.py repo_dims.json TGxxx-geometry-v1.json out.json"""
import json, sys
from math import tan, radians, pi
from pathlib import Path
B = json.loads(Path(sys.argv[1]).read_text()); G = json.loads(Path(sys.argv[2]).read_text())
s = G['scale_from_TG200']
def sc(o): return [sc(v) for v in o] if isinstance(o, list) else round(o/s, 4)
D = dict(B); rows = {r['row']: r for r in G['turbine_rows']}
D.update(source=f"{G['machine']} geometry {G['version']}", version=G['version'], scale=s, rpm=G['speed_rpm']*s)
oldgap = [t['blade']['shroud_id'] - t['blade']['tip'] for t in B['turbine']]
turb = []
for i in (1, 2, 3):
    v, r = rows[f'V{i}'], rows[f'R{i}']; o = B['turbine'][i-1]
    U = D['rpm']*pi/30*sc(r['hub_dia'] + r['tip_dia'])/4000
    cx = U/(tan(radians(v['gas_out_deg'])) - tan(radians(r['gas_in_deg'])))
    c1 = cx*tan(radians(v['gas_out_deg']))
    turb.append(dict(cx=cx,
      vane=dict(x=sc(v['x_mid']), hub=sc(v['hub_dia']), tip=sc(v['tip_dia']), chord=sc(v['chord']), count=v['count'], swirl_in=cx*tan(radians(v['gas_in_deg'])), swirl_out=c1),
      blade=dict(x=sc(r['x_mid']), hub=sc(r['hub_dia']), tip=sc(r['tip_dia']), chord=sc(r['chord']), count=r['count'], swirl_in=c1, swirl_out=cx*tan(radians(r['gas_out_deg'])) + U,
                 root_area=o['blade']['root_area'], taper=1 - r['tip_to_root_area_ratio'], shroud_id=sc(r['tip_dia']) + oldgap[i-1])))
D['turbine'] = turb
a, t, b = G['alternator'], G['turbine_drum'], G['bearings']
D['drum'] = dict(profile=sc(t['profile_x_r']), rim=sc(t['rim_radius']), rim_width=sc(t['rim_width']), platform=sc(t['platform_radius']))
D['impeller'] = dict(profile=sc(G['impeller']['profile_x_r']), exit=sc(G['impeller']['exit_x']))
D['front'] = {k: sc(v) for k, v in G['shafts']['front'].items()}; D['tunnel'] = {k: sc(v) for k, v in G['shafts']['tunnel'].items()}
D['bearing'] = dict(bore=sc(b['core_front']['bore']), od=sc(b['core_front']['od']), width=sc(b['core_front']['width']))
D['contain'] = dict(id=sc(G['containment_ring']['inner_dia']), od=sc(G['containment_ring']['outer_dia']), x=sc(G['containment_ring']['x']))
so = sc(a['stator_od'])
D['pma'] = dict(poles=a['poles'], slots=a['slots'], stack=sc(a['stack']), shaft_od=sc(a['rotor_yoke_dia'][0]), shaft_id=14.4, yoke_od=sc(a['rotor_yoke_dia'][1]), magnet_od=sc(a['magnet_dia'][1]), sleeve_od=sc(a['sleeve_dia'][1]),
                stator_id=sc(a['stator_bore']), stator_od=so, slot_depth=sc(a['slot_depth']), overhang=sc(a['end_winding_overhang']), jacket_od=so + 16, bearing_od=62)
Path(sys.argv[3]).write_text(json.dumps(D, indent=1))
print(D['pma'], [round(q['cx'], 1) for q in turb])
