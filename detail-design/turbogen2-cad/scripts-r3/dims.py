"""Read TurboGen2 geometry (TG200 base, mm) from the repository into dims.json."""
import csv, json, sys
from pathlib import Path
repo = Path(sys.argv[1]); out = Path(sys.argv[2])
def rows(p):
    with open(repo / p, encoding='utf-8-sig') as f: return list(csv.DictReader(f))
st = {r['item']: float(r['x_mm']) for r in rows('structural/stations.csv') if r['kW'] == '200'}
mass = {r['part']: r for r in rows('structural/mass.csv') if r['kW'] == '200'}
cl = {r['row']: float(r['insert_ID']) for r in rows('structural/clearance.csv') if r['kW'] == '200'}
bl = {r['row']: r for r in rows('structural/blades.csv') if r['kW'] == '200'}
c = rows('refined/TG200/compressor.csv')[0]
g = lambda p, k: float(mass[p][k])
turb = []
fl = {r['row']: r for r in rows('refined/TG200/rows.csv')}
for i in (1, 2, 3):
    v, r = fl[f'V{i}'], fl[f'R{i}']
    turb.append(dict(
        vane=dict(x=st[f'V{i}'], hub=float(v['hub_mm']), tip=float(v['tip_mm']), chord=float(v['axial_chord_mm']), count=int(v['count']), swirl_in=float(v['Ctheta_in']), swirl_out=float(v['Ctheta_out'])),
        blade=dict(x=st[f'R{i}'], hub=float(r['hub_mm']), tip=float(r['tip_mm']), chord=float(r['axial_chord_mm']), count=int(r['count']), swirl_in=float(r['Ctheta_in']), swirl_out=float(r['Ctheta_out']), root_area=float(bl[f'R{i}']['Aroot_mm2']), taper=float(bl[f'R{i}']['taper']), shroud_id=cl[f'R{i}'])))
d = dict(
    source='TurboGen2 structural Volume II Rev D + refined TG200', rpm=45000, axial_velocity=float(fl['R1']['Cax']),
    stations={k.replace(' ', '_'): v for k, v in st.items()},
    pma=dict(poles=2, slots=24, shaft_od=32, shaft_id=14.4, yoke_od=g('Rotor yoke', 'outer_mm'), magnet_od=g('Magnet segments', 'outer_mm'), sleeve_od=g('Retaining sleeve', 'outer_mm'), stator_id=g('Stator steel', 'inner_mm'), stator_od=g('Stator steel', 'outer_mm'), stack=g('Rotor yoke', 'length_mm'), winding_length=g('Cu winding', 'length_mm'), end_turn_id=120, end_turn_od=154, jacket_od=g('Jacket and covers', 'outer_mm'), bearing_od=64),
    compressor=dict(od=float(c['D_mm']), eye=float(c['eye_mm']), hub=float(c['hub_mm']), exit_width=float(c['b_mm']), mains=15, splitters=15, backsweep_deg=18, diffuser_od=g('Diffuser', 'outer_mm'), diffuser_width_ratio=1.10, eye_cm=130),
    burner=dict(shell_od=374, shell_id=370.8, liner_outer=332, liner_inner=196, injectors=12),
    shaft=dict(od=38, id=20, bearing_od=76, carrier_od=106),
    exhaust=dict(outer_id=float(g('Outer exhaust', 'inner_mm')), outer_od=g('Outer exhaust', 'outer_mm'), inner_od=110, inner_id=107.5),
    shield_od=404, turbine=turb, turbine_case_id=255, turbine_case_od=262)
out.write_text(json.dumps(d, indent=1)); print(json.dumps(d)[:3000])
