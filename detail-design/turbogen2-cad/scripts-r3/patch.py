s=open('generate_repo.py').read()
def R(a,b,all=False):
    global s
    assert s.count(a)>=1,a[:80]; s=s.replace(a,b)
def cut(a,b,new):
    global s
    i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
R("dict(al=(","dict(mar=('MAR-M 247', 8540, '#cfa877'), ti64=('Ti-6242', 4540, '#bdb8aa'), cf=('Carbon fibre composite', 1600, '#2e3338'), sm=('Sm2Co17', 8400, '#7a8490'), al=(")
R("m, rho, col = MAT[mat]","m, rho, col = MAT[mat]")
# ---------------- alternator
cut("xm, Ls = ST['PMA_mid']","p = Part('pma_shaft'","""s0, s1 = PM['stack']; xm, Ls = (s0+s1)/2, s1-s0; ov = PM['overhang']
rj0, rj1 = PM['stator_od']/2, PM['jacket_od']/2
""")
R("ring(x0, x1, 15, 21)","ring(x0, x1, 15, 20.5)")
R("""enumerate([(16, 21), (245.5, 250.5)])""","enumerate([(17, 22), (246, 251)])")
R("f'Magnet segments, {PM[\"poles\"]} pole', 'mag'","f'Magnet segments, {PM[\"poles\"]} pole', 'sm'")
R("Part('sleeve', 'Magnet retaining sleeve', 'ni', 'turn', color='#7d8790')","Part('sleeve', 'Carbon fibre magnet sleeve', 'cf', 'layup')")
R("r0, r1 = ri+3, PM['end_turn_od']/2 - 1;","r0, r1 = ri+2, ri+PM['slot_depth'];")
R("p.note('rough: slot count and slot shape are placeholders, the repository only fixes the core diameters and the copper fill')","p.note('rough: slot shape; the slot count and depth come from the version 1 geometry')")
R("rect({n(6)}, {n(1.8)}, center: [{n(ri+1)}, 0])","rect({n(6)}, {n(1.5)}, center: [{n(ri+.5)}, 0])")
R("e0, e1 = PM['end_turn_id']/2, PM['end_turn_od']/2;","e0, e1 = r0+.5, r1; wl = Ls/2+ov")
R("rect({n(30)}, {n(1.3)}, center: [{n((e0+e1)/2)}, 0], turn: 24 deg)","rect({n(26)}, {n(1.1)}, center: [{n((e0+e1)/2)}, 0], turn: 24 deg)")
R("""    p.ext(f'port{i}', f'xy({n(-74)})', f'circle(d: {n(16)}, center: {pt((xb, 45))})', 29,""","""    p.ext(f'port{i}', f'xy({n(-sqrt((rj0+1.5)**2-37**2))})', f'circle(d: {n(16)}, center: {pt((xb, 45))})', 103-sqrt((rj0+1.5)**2-37**2),""")
R("(jacket_id","(jacket_id")if"(jacket_id"in s else None
cut("rb = PM['bearing_od']/2\n","p.rev('cover'","""rb = PM['bearing_od']/2
for i, (xb, d) in enumerate([(ST['PMA_F'], -1), (ST['PMA_A'], 1)]):
    xo = s0-ov-6 if d < 0 else s1+ov+4; q = lambda u: xb + d*u
    p.rev(f'bell{i}', [(q(-8), rb), (q(8), rb), (q(8), rb+3), (xo+d*1.5, rb+3), (xo+d*2.5, rj0), (xo-d*2.5, rj0), (xo-d*2.5, rb+6), (q(-8), rb+6)] if d > 0 else [(q(-8), rb), (q(8), rb), (q(8), rb+3), (xo-2.5, rb+3), (xo-2.5, rj0), (xo+2.5, rj0), (xo+2.5, rb+6), (q(-8), rb+6)], note='Bearing support, dished clear of the end windings')
p.ext('vents', 'yz', f'outline = spin(circle(d: {n(15)}, center: [{n(55)}, 0]), count: 12)', None, cut=True, note='Lightening holes')
""")
R("p.bolts(2.5, 88.5, 16, 5, 4.5, -1); use('pma_bolts')","p.bolts(2.5, 88.5, 16, 5, 4.5, -1); use('pma_bolts')")
# ---------------- bearings
R("PM['bearing_od'], 16, 11, 'pma'); bearing('pma_brg_a', ST['PMA_A'], 32, PM['bearing_od'], 16,","PM['bearing_od'], 14, 11, 'pma'); bearing('pma_brg_a', ST['PMA_A'], 32, PM['bearing_od'], 14,")
R("bearing('core_brg_f', ST['core_F'], SH['od'], SH['bearing_od'], 22, 11, 'core'); bearing('core_brg_a', ST['core_A'], SH['od'], SH['bearing_od'], 22, 11, 'core')","BR = D['bearing']; bearing('core_brg_f', ST['core_F'], BR['bore'], BR['od'], BR['width'], 11, 'core'); bearing('core_brg_a', ST['core_A'], BR['bore'], BR['od'], BR['width'], 11, 'core')")
cut("p = Part('seals'","# ================================================================ DRIVE","""rsb, rbo = BR['bore']/2+.25, BR['od']/2
p = Part('seals', 'Bearing compartment seals', 'st', 'turn', color='#7b6f62')
for i, xb in enumerate([ST['core_F']-18, ST['core_F']+20, ST['core_A']-20, ST['core_A']+18]):
    p.rev(f'seal{i}', f'body = {poly(ring(xb-6, xb+6, rsb, 29.5))}\\n    grooves = repeat(rect({n(1.6)}, {n(4)}), at: [' + ', '.join(pt((xb+q, rsb)) for q in (-4, -1.3, 1.3, 4)) + '])\\n    outline = body - grooves')
p.sector(); use('seals')
def cage(tag, title, x, d):
    \"\"\"squirrel cage: bearing land, 16 spring bars and a bolted flange on side d\"\"\"
    p = Part(tag, title, 'st', color='#c9a94a'); q = lambda u: x + d*u
    p.rev('cage', [(q(-8), rbo), (q(28), rbo), (q(28), 47), (q(24), 47), (q(24), rbo+2.2), (q(9), rbo+2.2), (q(8.5), rbo+3.5), (q(-8), rbo+3.5)], note='Bearing land, spring section and flange')
    p.raw(f'sketch slot_plan on xy({n(rbo-3)}) {{ outline = slot(from: {pt((min(q(11), q(22)), 0))}, to: {pt((max(q(11), q(22)), 0))}, width: {n(7)}) }}')
    p.raw(f'slot_cut = cut(slot_plan, depth: {n(9)}, from: {n(-9)})'); p.raw('slots_all = spin(slot_cut, count: 16, about: x)')
    p.ext('flange_holes', 'yz', f'outline = spin(circle(d: {n(4.5)}, center: [{n(42)}, 0]), count: 10)', None, cut=True)
    p.sector(); use(tag)
cage('cage_f', 'Front squirrel cage', ST['core_F'], -1); cage('cage_a', 'Aft squirrel cage', ST['core_A'], 1)
p = Part('core_carrier_f', 'Front damper housing', 'st', color='#9aa3aa')
def carrier(p, x, o, d):
    q = lambda u: x + d*u; L = [(q(23.8), 37), (q(9.5), 37), (q(9), rbo+3.65), (q(2.5), rbo+3.65), (q(2.5), rbo+5.6), (q(-2.5), rbo+5.6), (q(-2.5), rbo+3.65), (q(-9), rbo+3.65), (q(-13.5), rbo-1.2), (q(-27), rbo-1.2), (q(-27), rbo+3), (q(-18), o), (q(18), o), (q(23.8), o-3)]
    p.rev('carrier', L, note='Squeeze film land with a central oil groove, and seal seat')
carrier(p, ST['core_F'], 53, -1); p.sector(); use('core_carrier_f')

""")
R("carrier(p, ca, 54.6)","carrier(p, ca, 54.6, 1)")
# ---------------- shafts
R("(300, 19), (324, 19)","(302, 17.55), (324, 17.55)")
cut("p = Part('core_shaft'","# ================================================================ COMPRESSOR","""F_, TN = D['front'], D['tunnel']
p = Part('core_shaft', 'Front shaft', 'st', 'turn then grind')
p.param('shaft_d', F_['od'], 'Shaft diameter'); p.param('bore_d', F_['id'], 'Shaft bore')
p.rev('shaft', [(F_['x'][0], 'bore_d / 2'), (F_['x'][1], 'bore_d / 2'), (F_['x'][1], 'shaft_d / 2'), (F_['x'][0], 'shaft_d / 2')], note='Hollow shaft through the front core bearing')
use('core_shaft', on='core')
p = Part('tunnel_shaft', 'Tunnel shaft', 'st', 'turn then grind', color='#8296a8')
p.param('tunnel_od', TN['od'], 'Tunnel outside diameter'); p.param('tunnel_id', TN['id'], 'Tunnel bore')
t0, t1 = TN['x']; f0 = TN['flange_x'][0]; fr = TN['flange_od']/2
p.rev('tunnel', [(t0, 'tunnel_id / 2'), (t1, 'tunnel_id / 2'), (t1, fr), (f0, fr), (f0, TN['od']/2+1.5), (f0-1.5, 'tunnel_od / 2'), (t0, 'tunnel_od / 2')], note='Stiff hollow shaft from impeller to turbine')
p.rev('bolt_seat', [(t0+12, 9.2), (t0+17, 9.2), (t0+17, TN['id']/2+.5), (t0+12, TN['id']/2+.5)], note='rough: reaction web for the stretch bolt, not defined yet')
use('tunnel_shaft', on='core')
p = Part('flange_bolts', 'Drum flange bolts', 'ss', bought=True)
L_ = ', '.join(pt((36*cos(rad(30*i)), 36*sin(rad(30*i)))) for i in range(12))
p.raw(f'sketch heads_plan on yz({n(f0)}) {{ outline = repeat(ngon(6, across: {n(8)}), at: [{L_}]) }}'); p.raw(f'heads = extrude(heads_plan, {n(4)}, down: true)'); use('flange_bolts', on='core')
p = Part('stretch_bolts', 'Rotor stretch bolts', 'st', bought=True, color='#5d666d')
p.rev('front_bolt', [(295, 0), (295, 13), (302, 13), (302, 7), (388, 7), (390, 8), (407.5, 8), (407.5, 0)], note='Holds the front shaft to the impeller')
xi = D['impeller']['profile'][-3][0]
p.rev('rear_bolt', [(xi+.5, 0), (xi+.5, 8), (xi+18, 8), (xi+20, 7), (t0+17, 7), (t0+17, 13), (t0+25, 13), (t0+25, 0)], note='Holds the tunnel shaft to the impeller')
use('stretch_bolts', on='core')

""")
# ---------------- compressor
cut("xb = ximp-5; xe = xb-b","def impeller_blade","""IP = D['impeller']; xe, xb = IP['exit']; xh = xb-34; XS = xe-23
HUB = lambda t: (xh+34*sin(t*pi/2), ro-(ro-rh)*cos(t*pi/2)); SHR = lambda t: (XS+23*sin(t*pi/2), ro-(ro-re)*cos(t*pi/2))
p = Part('impeller', 'Compressor impeller', 'ti64')
p.rev('hub', IP['profile'], note='Solid web body from the version 1 half section')
p.ext('teeth_f', f'yz({n(IP["profile"][3][0])})', f'outline = spin(rect({n(14)}, {n(1.5)}, center: [{n(14.5)}, 0]), count: 24)', 1.2, cut=True, note='Face teeth, drawn as grooves') if False else None
""")
R("hh = -.04 + 1.04*h if True else h","hh = -.03 + 1.03*h")
R("rd = CO['diffuser_od']/2; dw = b*CO['diffuser_width_ratio']; ri_b = rd-12.1; xf = xb+.6-dw","rd = CO['diffuser_od']/2; dw = b*CO['diffuser_width_ratio']; ri_b = rd-12.1; xf = xb+.6-dw")
cut("p.rev('rear_cone'","p.sector(); use('centrebody')","p.rev('rear_cone', [(369, 57), (380, 51.5), (392, 39), (402, 29), (412.5, 23.4), (412.5, 21.6), (401.4, 27.2), (391, 37.4), (379, 49.8), (369, 55)], note='Leads the flow into the impeller eye')\n")
cut("lip = [(376, 159.7)","diff = [","""lip = [(376, 159.7), (372, 159.7), (372, 100)] + [(372+(x0s-372)*(1-cos(q*pi/10)), 100-(100-inner[0][1])*sin(q*pi/10)) for q in range(1, 5)]
back = [(384, 86.5), (394, 78.8), (405, 73.8), (x0s+2, 71.6), (x0s+8, 75), (x0s+13.5, 83), (x0s+17, 96), (xf-4, 112), (xf-4, rd-12), (xf-1, rd-4.5), (xf+5, rd)]
""")
R("[(378, 90), (376, 94)]","[(376, 104)]")
cut("p.rev('wall', [(xw, ro+1.2)","p.sector(); use('diffuser')","""p.rev('wall', [(xw, ro+1.2), (xw, zr-10), (xw+3, zr-3), (xw+7.4, zr), (468, zr), (468, zr-3), (xw+8.8, zr-3), (xw+5.8, zr-5.5), (xw+3.5, zr-11), (xw+3.5, ro+9), (459.5, ro-2), (461.5, 77), (464.6, 60), (468.7, 42.5), (471.5, 38), (478, 36.5), (478, 30.6), (474.6, 30.6), (471.5, 32.4), (469, 34.3), (466.9, 37.2), (465.5, 42.3), (461.7, 60), (458.4, 77.3), (455.7, 100.5), (455.2, ro+1.2)], note='Diffuser wall and seal plate behind the impeller')
""")
R("foil(lambda r: (55, 0, 18), [zr-.2, zr+6, rd-.4], 22, 0, 0)","foil(lambda r: (45, 0, 9.4), [zr-.2, zr+6, rd-.4], 7, 0, 0)"); R("'inlet_case', 456.5, 30, True)","'inlet_case', 462.9, 45, True)")
# ---------------- inner case
cut("p.rev('case', [(xw+15.5","p.sector(); use('inner_case')","""hv = v1['hub']/2
p.rev('case', [(462, ro+1), (470, 106), (482, r_ic+1), (600, r_ic), (x1-4, hv-3.5), (x1+3, hv-3.5), (x1+3, hv-5.5), (x1-5, hv-5.5), (599, r_ic-2), (481, r_ic-1), (468, 104.5), (462, ro-1.5)], note='rough: closes the inner air passage; not drawn in the repository')
p.rev('shaft_tunnel', [(479, 36), (641, 36), (641, 37.8), (479, 37.8)], note='rough: shields the shaft from burner heat')
p.rev('tunnel_web', [(638, 37), (641, 37), (641, hv-4), (638, hv-3)]); p.rev('tunnel_front', [(479, 37), (482, 37), (473, 104), (470, 105)])
""")
# ---------------- turbine
R("w = D['rpm']*pi/30; Cx = D['axial_velocity']*1000","w = D['rpm']*pi/30")
R("for i in range(5): p.rev(f'rail{i}', ring(677+28*i-2, 677+28*i+2, rco-.5, rco+2.5), note='Stiffening rail')","""for i in range(5): p.rev(f'rail{i}', ring(677+28*i-2, 677+28*i+2, rco-.5, rco+2.5), note='Stiffening rail')
CT = D['contain']; c0, c1 = CT['x']; rk0, rk1 = CT['id']/2, CT['od']/2
for i, q in enumerate((c0+6, (c0+c1)/2, c1-10)): p.rev(f'ring_seat{i}', ring(q-1.5, q+1.5, rk1+.05, rci+.5), note='Seat for the containment ring')""")
cut("for i, t in enumerate(TU, 1):\n    v, bld","    p.sector(); use(f'nozzle_ring{i}')","""p = Part('containment_ring', 'Blade containment ring', 'st', 'forge then turn', color='#4d5a66')
p.rev('band', ring(c0, c1, rk0, rk1), note='rough: an allowance, not analysed yet'); p.sector(); use('containment_ring')
prof = D['drum']['profile']
p = Part('turbine_drum', 'Welded turbine drum', 'ni', 'forge then "inertia welding" then machine', color='#9b9288')
p.rev('drum', prof, note='Three solid discs with two sealed cavities, from the version 1 half section')
def tree(r0, r1, gap):
    q = [(1.6, 0), (3.3, .12), (3.3, .34), (2.0, .5), (3.9, .66), (3.9, .84), (2.4, 1.02)]
    R_ = [(sg*(h+gap), r0+(r1-r0)*f) for sg in (1,) for h, f in q]; return R_ + [(-h, r) for h, r in R_[::-1]]
for i, t in enumerate(TU):
    X, rr, pf = t['blade']['x'], D['drum']['rim'][i], D['drum']['platform'][i]; wd = D['drum']['rim_width']/2; N = t['blade']['count']
    p.ext(f'posts{i+1}', f'yz({n(X-wd)})', f'band = circle(r: {n(pf-2.6)}) - circle(r: {n(rr-.6)})\\n    slot_shape = {poly(tree(rr+.05, pf-2.55, .06))}\\n    outline = band - spin(turn(slot_shape, 0 deg), count: {N})', 2*wd, note='Fir tree slots for the blade roots')
use('turbine_drum', on='core')
for i, t in enumerate(TU, 1):
    v, bld = t['vane'], t['blade']; x = v['x']; e = 13.4; Cx = t['cx']*1000
    p = Part(f'nozzle_ring{i}', f'Stage {i} nozzle ring', 'ni', 'cast then machine', color='#a98260')
    hook = lambda xq: rk0-.05 if c0-3 < xq < c1+3 else rci
    ho = [line(x-e, 1), v['tip']/2, line(x+e, 1)]
    p.rev('outer_band', [(x-e, ho[0]), (x, ho[1]), (x+e, ho[2]), (x+e, ho[2]+2.5), (x+8, ho[2]+2.5), (x+8, hook(x+8)), (x+5, hook(x+8)), (x+5, ho[1]+3), (x-5, ho[1]+3), (x-5, hook(x-8)), (x-8, hook(x-8)), (x-8, ho[0]+2.8), (x-e, ho[0]+2.5)], note='Outer band with hooks')
    hi = [line(x-e, 2), v['hub']/2, line(x+e, 2)]; xc = {1: 663.3, 2: 719, 3: 774.4}[i]; h2 = {1: 3.6, 2: 6, 3: 5}[i]; rs_ = 33.6 if i == 1 else 34
    xl = x-e+1 if i == 1 else x-e
    p.rev('inner_band', [(xl, hi[0]), (x, hi[1]), (x+e, hi[2]), (x+e, hi[2]-2.5), (xc+1.7, hi[1]-3.4), (xc+1.7, rs_+4), (xc+h2, rs_+4), (xc+h2, rs_), (xc-h2, rs_), (xc-h2, rs_+4), (xc-1.7, rs_+4), (xc-1.7, hi[1]-3.4), (xl, hi[0]-2.5)], note='Inner band and interstage seal over the drum')
    p.rev('seal_grooves', 'outline = ' + ' + '.join(f'rect({n(1.1)}, {n(2.6)}, center: {pt((xc+q, rs_))})' for q in ((-1.8, 0, 1.8) if i == 1 else (-3.6, -1.2, 1.2, 3.6))), cut=True, note='Labyrinth grooves')
""")
R("Part(f'vane{i}', f'Stage {i} nozzle vane', 'ni'","Part(f'vane{i}', f'Stage {i} nozzle vane', 'mar'"); R("Part(f'blade{i}', f'Stage {i} turbine blade', 'ni', 'cast then grind', color='#d0a878')","Part(f'blade{i}', f'Stage {i} turbine blade', 'mar', 'cast then grind', color='#d8b27e')")
cut("    p.note('rough: platform only;","    p = Part(f'tip_shroud{i}'","""    p.raw(f'platform = extrude(platform_plan, {n(22)})')
    rr, pf = D['drum']['rim'][i-1], D['drum']['platform'][i-1]; X = bld['x']
    p.note('rough: two lobe fir tree outline; only its height is set in version 1')
    p.raw(f'sketch root_plan on yz({n(-9)}) {{ outline = {poly(tree(rr+.1, hb-2.2, 0))} }}'); p.raw(f'root = extrude(root_plan, {n(18)})')
""")
R("(X+13.4, rs+3), (X+9, rs+3), (X+9, rci), (X+6, rci), (X+6, rs+3), (X-6, rs+3), (X-6, rci), (X-9, rci), (X-9, rs+3), (X-13.4, rs+3)","(X+13.4, rs+3), (X+9, rs+3), (X+9, rk0-.05), (X+6, rk0-.05), (X+6, rs+3), (X-6, rs+3), (X-6, rk0-.05), (X-9, rk0-.05), (X-9, rs+3), (X-13.4, rs+3)")
R("'core_shaft', X, bld['count'], False)","'turbine_drum', X, bld['count'], False)")
R("rear_frame', 'Turbine rear frame'","rear_frame', 'Turbine rear frame'")
R("zt = sqrt(rj1**2-(yb-2)**2)+.4","zt = sqrt(rj1**2-(yb-2)**2)+.4")
R("sqrt(89.76**2-34**2)-5","sqrt(rj1**2-34**2)-5")
R("""assembly "{D.get("title", "TurboGen2")} {a.name}" {{""","""assembly "TurboGen2 {a.name} version 1, first-pass concept, not for manufacture" {{""")
open('generate.py','w').write(s)
