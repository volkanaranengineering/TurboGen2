"""dims.json for generate.py from the Design Revision 2 file. Lengths are divided by the scale, so TG200 and TG400 share one model.
   python3 dims_r2.py repo_dims.json TGxxx-design-r2.json out.json"""
import json, sys
from math import tan, radians, pi
from pathlib import Path
B = json.loads(Path(sys.argv[1]).read_text()); G = json.loads(Path(sys.argv[2]).read_text())
s = G['scale_from_TG200']
def sc(o): return {k: sc(v) for k, v in o.items()} if isinstance(o, dict) else [sc(v) for v in o] if isinstance(o, list) else round(o/s, 4)
D = dict(B); rows = {r['row']: r for r in G['turbine_rows']}
D.update(source=f"{G['machine']} {G['revision']}", version=G['revision'], scale=s, rpm=G['speed_rpm']*s)
cl = G['cold_radial_clearance']; D['clear'] = {k: sc(v) for k, v in cl.items() if k != 'note'}
D['turbine'] = []
for i in (1, 2, 3):
    v, r = rows[f'V{i}'], rows[f'R{i}']; o = B['turbine'][i-1]
    U = D['rpm']*pi/30*sc(r['hub_dia'] + r['tip_dia'])/4000
    cx = U/(tan(radians(v['gas_out_deg'])) - tan(radians(r['gas_in_deg']))); c1 = cx*tan(radians(v['gas_out_deg']))
    D['turbine'].append(dict(cx=cx,
      vane=dict(x=sc(v['x_mid']), hub=sc(v['hub_dia']), tip=sc(v['tip_dia']), chord=sc(v['chord']), count=v['count'], swirl_in=cx*tan(radians(v['gas_in_deg'])), swirl_out=c1),
      blade=dict(x=sc(r['x_mid']), hub=sc(r['hub_dia']), tip=sc(r['tip_dia']), chord=sc(r['chord']), count=r['count'], swirl_in=c1, swirl_out=cx*tan(radians(r['gas_out_deg'])) + U,
                 root_area=o['blade']['root_area'], taper=1 - r['tip_to_root_area_ratio'], shroud_id=sc(r['tip_dia'] + 2*cl['turbine_tips'][i-1]))))
a, t, b = G['alternator'], G['turbine_drum'], G['bearings']; im, dt, br, dv = G['impeller'], G['diffuser_turn'], G['impeller_blade_ring'], G['diffuser_vanes']
D['bearing'] = dict(bore=sc(b['core_front']['bore']), od=sc(b['core_front']['od']), width=sc(b['core_front']['width']))
rb = D['bearing']['bore']/2          # the shaft seats follow the bearing bore
D['drum'] = dict(profile=[[x, rb if abs(r-17.5) < .06 else r] for x, r in sc(t['profile_x_r'])], rim=sc(t['rim_radius']), rim_width=sc(t['rim_width']), platform=sc(t['platform_radius']), land=sc(t['front_seal_land_radius']))
D['impeller'] = dict(profile=sc(im['profile_x_r']), exit=sc(im['exit_x']), eye_x=sc(im['eye_x']), length=sc(im['axial_length_hub']), land=sc(im['backface_seal_radius']))
D['front'] = {k: sc(v) for k, v in G['shafts']['front'].items()}; D['front']['od'] = 2*rb; D['tunnel'] = {k: sc(v) for k, v in G['shafts']['tunnel'].items()}
cr = G['containment_ring']; D['contain'] = dict(id=sc(cr['inner_dia']), steps=[[*sc(q['x']), sc(q['thickness'])] for q in cr['steps']], x=[sc(cr['steps'][0]['x'][0]), sc(cr['steps'][-1]['x'][1])])
D['turn'] = dict(case_id=sc(dt['case_id']), case_od=sc(dt['case_od']), case_x=sc(dt['case_x']), vane_x=sc(dt['deswirl_vanes']['x']))
D['blade_ring'] = dict(id=sc(br['inner_dia']), od=sc(br['outer_dia']), x=sc(br['x'])); D['flange_pcd'] = sc(t['front_flange']['pcd'])
D['diffuser_vanes'] = dict(count=dv['count'], r=[sc(dv['inner_radius']), sc(dv['outer_radius'])], a=[dv['flow_angle_in_deg_from_radial'], dv['flow_angle_out_deg_from_radial']])
c, f, m = G['combustor'], G['fire_zone'], G['mounts']
D['burner'] = {**B['burner'], 'injectors': c['injectors'], 'igniter_x': sc(c['igniter_x']), 'igniter_clock': c['igniter_clock_deg'], 'tunnel_r': sc(c['inner_case_bore_radius'])}
D['fire'] = dict(x0=sc(f['bulkhead_x']), id=sc(f['inner_dia']), od=sc(f['outer_dia']), x1=sc(f['aft_bulkhead_x']), shroud=sc(f['shroud_dia']), t=max(.4, sc(f['thickness'])))
D['cone'] = sc({k: G['structural_joint'][k] for k in ('x', 'radius', 'thickness')}); D['rear_travel'] = sc(m['rear_axial_travel'])
so = sc(a['stator_od'])
D['pma'] = dict(poles=a['poles'], slots=a['slots'], stack=sc(a['stack']), shaft_od=sc(b['pma']['bore']), shaft_id=14.4, yoke_od=sc(a['rotor_yoke_dia'][1]), magnet_od=sc(a['magnet_dia'][1]), sleeve_od=sc(a['sleeve_dia'][1]),
                stator_id=sc(a['stator_bore']), stator_od=so, slot_depth=sc(a['slot_depth']), overhang=sc(a['end_winding_overhang']), jacket_od=so + 16, bearing_od=62)
Path(sys.argv[3]).write_text(json.dumps(D, indent=1)); print({k: D[k] for k in ('fire', 'cone', 'bearing', 'contain', 'rear_travel')})
