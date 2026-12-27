# Revision 3 systems: components, lines, sensors and brackets. Runs inside generate.py and shares its names.
from math import acos
clk = lambda x, f, r: [x, r*cos(rad(f)), r*sin(rad(f))]
SY = json.loads(Path(a.systems).read_text()); CP = {c['tag']: c for c in SY['components']}; LN = {l['tag']: l for l in SY['lines']}
OMIT = set() if a.closed else {'coolant_brake_to_alternator', 'exciter_1', 'exciter_2', 'bleed_valve', 'anti_ice_valve', 'contactor_box', 'bleed_neck', 'bleed_discharge', 'anti_ice_supply', 'anti_ice_feed', 'ignition_lead_1', 'ignition_lead_2', 'p3_tube_b', 'p2_tube_a', 'p2_tube_b'}   # these stand in the cutaway window
def env(t):
    c = CP[t]; ce, sz = c['centre'], c['size']
    if c['shape'] != 'box': d, L = sz; sz = [L if q == c['axis'] else d for q in 'xyz']
    return [v for q in range(3) for v in (ce[q]-sz[q]/2, ce[q]+sz[q]/2)]
def box(p, name, x0, x1, y0, y1, z0, z1, r=0, cut=False): p.ext(name, f'xy({n(z0)})', f'rect({n(x1-x0)}, {n(y1-y0)}, center: {pt(((x0+x1)/2, (y0+y1)/2))}' + (f', corner: {n(r)})' if r else ')'), z1-z0, cut=cut) if not cut else p.ext(name, f'xy({n(z0)})', f'rect({n(x1-x0)}, {n(y1-y0)}, center: {pt(((x0+x1)/2, (y0+y1)/2))})', z1-z0, f', from: {n(-(z1-z0))}', cut=True)
def cx(p, name, x0, x1, y, z, d, hexa=False, wall=0):
    s_ = f'ngon(6, across: {n(d)}, center: {pt((y, z))})' if hexa else f'circle(d: {n(d)}, center: {pt((y, z))})'
    if wall: s_ += f' - circle(d: {n(d-2*wall)}, center: {pt((y, z))})'
    p.ext(name, f'yz({n(x0)})', s_, x1-x0)
def cz(p, name, x, y, z0, z1, d, hexa=False): p.ext(name, f'xy({n(z0)})', (f'ngon(6, across: {n(d)}' if hexa else f'circle(d: {n(d)}') + f', center: {pt((x, y))})', z1-z0)
def vec(A_, B_): d = [q-w for q, w in zip(B_, A_)]; L = sqrt(sum(q*q for q in d)); return [q/L for q in d], L
def along(p, name, P, u, h, d, hexa=False, wall=0):
    """cylinder of diameter d from P along the unit vector u"""
    t = [0, 0, 1] if abs(u[2]) < .9 else [1, 0, 0]; k = sum(q*w for q, w in zip(t, u)); v = [q-k*w for q, w in zip(t, u)]; L = sqrt(sum(q*q for q in v)); v = [q/L for q in v]
    p.raw(f'frame {name}_fr = place(origin: [{", ".join(n(q) if abs(q) > 1e-6 else "0" for q in P)}], z: [{", ".join(f"{q:.6f}" for q in u)}], x: [{", ".join(f"{q:.6f}" for q in v)}])')
    s_ = f'ngon(6, across: {n(d)})' if hexa else f'circle(d: {n(d)})'
    if wall: s_ += f' - circle(d: {n(d-2*wall)})'
    p.raw(f'sketch {name}_plan on {name}_fr {{ outline = {s_} }}'); p.raw(f'{name} = extrude({name}_plan, {n(h)})')
def sdf(t, P):
    e = env(t); c = CP[t]
    if c['shape'] == 'box': d = [max(e[2*i]-P[i], P[i]-e[2*i+1]) for i in range(3)]
    else: i = 'xyz'.index(c['axis']); r = sqrt(sum((P[j]-c['centre'][j])**2 for j in range(3) if j != i)); d = [r-c['size'][0]/2, abs(P[i]-c['centre'][i])-c['size'][1]/2]
    o = sqrt(sum(max(q, 0)**2 for q in d)); return o if o > 0 else max(d)
def trimmed(P, Q, od):
    """step a slanted pipe end back so that its rim clears the face it ends on"""
    t = min(CP, key=lambda q: abs(sdf(q, P)))
    if abs(sdf(t, P)) > 3: return P
    g = [(sdf(t, [P[j]+(.5 if j == i else 0) for j in range(3)])-sdf(t, [P[j]-(.5 if j == i else 0) for j in range(3)])) for i in range(3)]; L = sqrt(sum(q*q for q in g)) or 1
    u, _ = vec(P, Q); c = min(1, abs(sum(q*w for q, w in zip(u, g)))/L)
    if c > .995 or c < .3: return P
    s_ = 1.45*od/2*sqrt(1-c*c)/c*.75+max(0, -sdf(t, P))/c; return [q+s_*w for q, w in zip(P, u)]
def ports(p, t):
    """a boss on the component for every pipe that ends on it"""
    k_ = 0
    for l in SY['lines']:
        if l['system'] in ('ignition', 'control'): continue
        for P, Q in ((l['points'][0], l['points'][1]), (l['points'][-1], l['points'][-2])):
            if abs(sdf(t, P)) < 3 and t == min(CP, key=lambda q: abs(sdf(q, P))): P = trimmed(P, Q, l['od']); u, _ = vec(Q, P); along(p, f'port{k_}', [q+.05*w for q, w in zip(P, u)], u, 9+max(0, sdf(t, P)), l['od']*1.45); k_ += 1
COL = dict(oil='#8fa04a', fuel='#c9b458', air='#b9a3c9', cooling='#4f8fb5', control='#6b7f73', ignition='#a8604a', electrical='#64879c')
def comp(t, mat='box', color=None): c = CP[t]; return Part(t, c['name'], mat, 'cast then machine', color=color or COL[c['system']]), env(t)
def done(p, t): ports(p, t); use(t)
def motor(p, x0, x1, y, z, d, tag='motor'):
    cx(p, tag, x0, x1, y, z, d*.9); m = int((x1-x0)//8)
    for i in range(1, m): cx(p, f'{tag}_fin{i}', x0+i*(x1-x0)/m-1, x0+i*(x1-x0)/m+1, y, z, d)
# ---------------- oil
p, e = comp('oil_tank', 'ss', '#8b9a68'); box(p, 'tank', *e, 16); p.ext('cavity', f'xy({n(e[4]+1.5)})', f'rect({n(e[1]-e[0]-3)}, {n(e[3]-e[2]-3)}, center: {pt((CP["oil_tank"]["centre"][0], 0))}, corner: {n(14.5)})', e[5]-e[4]-3, f', from: {n(-(e[5]-e[4]-3))}', cut=True, note='Hollow tank')
cz(p, 'filler', e[0]+75, e[2]+26, e[5]-1, e[5]+7, 26); cz(p, 'filler_cap', e[0]+75, e[2]+26, e[5]+6, e[5]+11, 32, True); cz(p, 'drain_plug', e[0]+60, 0, e[4]-6, e[4]+1, 14, True)
for i, f in enumerate((.3, .76)): x = e[0]+f*(e[1]-e[0]); p.ext(f'strap{i}', f'yz({n(x-6)})', f'outer = rect({n(e[3]-e[2]+2.4)}, {n(e[5]-e[4]+2.4)}, center: {pt((0, (e[4]+e[5])/2))}, corner: {n(17)})\n    outline = outer - offset(outer, {n(-1.6)})', 12, note='Tank strap')
done(p, 'oil_tank')
p, e = comp('oil_pump', 'box', '#7d8f5e'); y, z = CP['oil_pump']['centre'][1:]; cx(p, 'stack', e[0], e[0]+138, y, z, 74)
for i in range(6): cx(p, f'section{i}', e[0]+i*26, e[0]+i*26+8, y, z, 80)
motor(p, e[0]+137, e[1]-6, y, z, 76); cx(p, 'cap', e[1]-7, e[1], y, z, 60); done(p, 'oil_pump')
def canister(t, colour):
    p, e = comp(t, 'box', colour); c = CP[t]; y, z = c['centre'][1:]; d = c['size'][0]; L = e[1]-e[0]
    cx(p, 'bowl', e[0]+4, e[1]-L*.28, y, z, d*.9); cx(p, 'head', e[1]-L*.3, e[1], y, z, d); cx(p, 'nut', e[0], e[0]+5, y, z, d*.45, True)
    cz(p, 'blockage_switch', e[1]-L*.15, y, z+d/2-3, z+d/2+9, 11); done(p, t)
canister('oil_filter', '#a8b47c')
def plates(t, colour, m):
    p, e = comp(t, 'box', colour); h = (e[5]-e[4])/m
    box(p, 'core', e[0]+3, e[1]-3, e[2]+3, e[3]-3, e[4], e[5], 8)
    for i in range(m+1): zz = e[4]+i*(e[5]-e[4]-2)/m; box(p, f'plate{i}', e[0], e[1], e[2], e[3], zz, zz+2, 10)
    done(p, t)
plates('oil_cooler', '#8aa3a0', 10); plates('fuel_heater', '#b3a878', 7)
# ---------------- fuel
canister('fuel_filter', '#d6c77c')
p, e = comp('fuel_pump', 'box'); y, z = CP['fuel_pump']['centre'][1:]; motor(p, e[0], e[0]+58, y, z, 58); cx(p, 'gear_head', e[0]+57, e[1], y, z, 62); cx(p, 'plug', e[0]-6, e[0]+1, y-14, z, 14); done(p, 'fuel_pump')
p, e = comp('flow_meter', 'ss', '#d9d3b0'); y, z = CP['flow_meter']['centre'][1:]; L = e[1]-e[0]; d = CP['flow_meter']['size'][0]; cx(p, 'tube', e[0], e[1], y, z, d*.72)
for i, x in enumerate((e[0], e[1]-L*.2)): cx(p, f'hex{i}', x, x+L*.2, y, z, d*.86, True)
cx(p, 'body', e[0]+L*.32, e[1]-L*.32, y, z, d); cz(p, 'pickup', (e[0]+e[1])/2-7, y, z+d/2-2, z+d/2+14, d*.36); done(p, 'flow_meter')
p, e = comp('fuel_valves', 'box'); c = CP['fuel_valves']['centre']; box(p, 'body', e[0], e[1], e[2], e[3], e[4], e[4]+42, 4)
for i in range(3): x = e[0]+15+27*i; cz(p, f'solenoid{i}', x, c[1], e[4]+41, e[5]-3, 23); cz(p, f'nut{i}', x, c[1], e[5]-4, e[5], 10, True)
done(p, 'fuel_valves')
p, e = comp('fuel_inlet_valve', 'ss', '#d9c98a'); y, z = CP['fuel_inlet_valve']['centre'][1:]; d = CP['fuel_inlet_valve']['size'][0]; cx(p, 'body', e[0], e[1], y, z, d*.7); cx(p, 'solenoid', e[0]+14, e[1]-22, y, z, d)
for i, x in enumerate((e[0], e[1]-10)): cx(p, f'hex{i}', x, x+10, y, z, d*.8, True)
done(p, 'fuel_inlet_valve')
# ---------------- vent separator and fire bottle
p, e = comp('vent_separator', 'box', '#98a872'); y, z = CP['vent_separator']['centre'][1:]; d = CP['vent_separator']['size'][0]; cx(p, 'body', e[0]+6, e[1]-6, y, z, d)
for i, x in enumerate((e[0], e[1]-8)): cx(p, f'cap{i}', x, x+8, y, z, d*.86)
done(p, 'vent_separator')
COL['fire'] = '#c23b2e'; p, e = comp('fire_bottle', 'ss'); y, z = CP['fire_bottle']['centre'][1:]; d = CP['fire_bottle']['size'][0]; cx(p, 'body', e[0]+12, e[1]-20, y, z, d)
for i, (x0, x1, q) in enumerate(((e[0], e[0]+6, .55), (e[0]+5, e[0]+13, .84), (e[1]-21, e[1]-13, .84), (e[1]-14, e[1]-8, .55), (e[1]-9, e[1], .3))): cx(p, f'dome{i}', x0, x1, y, z, d*q)
done(p, 'fire_bottle')
# ---------------- air valves
for t in ('bleed_valve', 'anti_ice_valve'):
    if t in OMIT: continue
    p, e = comp(t, 'box'); y, z = CP[t]['centre'][1:]; d = CP[t]['size'][0]; L = e[1]-e[0]; cx(p, 'body', e[0]+L*.3, e[1], y, z, d*.86); cx(p, 'flange', e[1]-5, e[1], y, z, d); cx(p, 'flange_b', e[0]+L*.3, e[0]+L*.3+4, y, z, d); cx(p, 'actuator', e[0], e[0]+L*.31, y, z, d*.7)
    done(p, t)
# ---------------- cooling
p, e = comp('coolant_pump', 'box', '#5f8ea8'); y, z = CP['coolant_pump']['centre'][1:]; motor(p, e[0]+38, e[1], y, z, 70); cx(p, 'volute', e[0], e[0]+39, y, z, 74); cx(p, 'inlet', e[0]-9, e[0]+1, y, z, 32); done(p, 'coolant_pump')
p, e = comp('coolant_tank', 'peek', '#9fc3d4'); box(p, 'tank', *e, 12); cz(p, 'cap', (e[0]+e[1])/2+18, (e[2]+e[3])/2, e[5]-1, e[5]+7, 30); done(p, 'coolant_tank')
p, e = comp('radiator', 'box', '#9fb0b8'); cy = (e[3]-e[2])/2
for i, sg in enumerate((1, -1)): lo_, hi_x = sorted((sg*cy, sg*(cy-25))); box(p, f'tank{i}', e[0], e[1], lo_, hi_x, e[4], e[5], 5)
m = 26
for i in range(m+1): x = e[0]+2+i*(e[1]-e[0]-6)/m; box(p, f'tube{i}', x, x+2.4, -(cy-24), cy-24, e[4]+3, e[5]-3)
for i in range(2): xf = CP[f'fan_{i+1}']['centre'][0]; rf = CP[f'fan_{i+1}']['size'][0]/2; p.ext(f'fan_ring{i}', f'xy({n(e[4]-.05-60)})', f'circle(r: {n(rf+3)}, center: {pt((xf, 0))}) - circle(r: {n(rf-1)}, center: {pt((xf, 0))})', 61, note='Fan shroud')
p.ext('duct_plate', f'xy({n(e[4]-2)})', f'rect({n(e[1]-e[0]-1)}, {n(2*cy-1)}, corner: {n(4)}, center: {pt(((e[0]+e[1])/2, 0))}) - circle(r: {n(rf-1)}, center: {pt((CP["fan_1"]["centre"][0], 0))}) - circle(r: {n(rf-1)}, center: {pt((CP["fan_2"]["centre"][0], 0))})', 5.2)
for i in range(2):
    xf = CP[f'fan_{i+1}']['centre'][0]
    for j in range(3): p.raw(f'sketch arm{i}{j}_plan on xy({n(e[4]-60)}) {{ outline = rect({n(2*rf+1)}, {n(7)}, center: {pt((xf, 0))}, turn: {60*j} deg) }}'); p.raw(f'arm{i}{j} = extrude(arm{i}{j}_plan, {n(4)})')
done(p, 'radiator')
for t in ('fan_1', 'fan_2'):
    p, e = comp(t, 'peek', '#3d4a52'); x, y, z = CP[t]['centre']; R_ = CP[t]['size'][0]/2-4; z0 = env('radiator')[4]-54
    cz(p, 'hub', x, y, z0-1.95, z0+34, 84); p.note('rough: blade shape is a placeholder')
    for j in range(9):
        f = 40*j; c_, s_ = cos(rad(f)), sin(rad(f)); tl = .62; u = [c_, s_, 0]; v = [-s_*cos(tl), c_*cos(tl), sin(tl)]
        p.raw(f'frame blade{j}_fr = place(origin: [{n(x+38*c_)}, {n(38*s_) if abs(s_) > 1e-9 else 0}, {n(z0+16)}], z: [{c_:.6f}, {s_:.6f}, 0], x: [{v[0]:.6f}, {v[1]:.6f}, {v[2]:.6f}])')
        p.raw(f'sketch blade{j}_plan on blade{j}_fr {{ outline = rect({n(46)}, {n(2.6)}, corner: {n(1.2)}) }}'); p.raw(f'blade{j} = extrude(blade{j}_plan, {n(R_-38)})')
    use(t)
# ---------------- control, ignition, electrical boxes
def ebox(t, colour, side, conn=(), fins=0):
    p, e = comp(t, 'box', colour); box(p, 'body', *e, 6)
    if fins: [box(p, f'fin{i}', e[0]+6, e[1]-6, *( (e[3]-.5, e[3]+7) if side == '+y' else (e[2]-7, e[2]+.5)), e[4]+8+i*(e[5]-e[4]-18)/(fins-1), e[4]+10.5+i*(e[5]-e[4]-18)/(fins-1)) for i in range(fins)]
    p.ext('lid_line', f'xz({n(-(e[3]+.8) if side == "+y" else -e[2])})', f'rect({n(e[1]-e[0]-8)}, {n(e[5]-e[4]-8)}, center: {pt(((e[0]+e[1])/2, (e[4]+e[5])/2))}, corner: {n(5)})', .8 if side == '+y' else .8) if False else None
    for i, (x, dr, y, z, d) in enumerate(conn): cx(p, f'connector{i}', *((x-12, x+1) if dr < 0 else (x-1, x+12)), y, z, d)
    done(p, t)
e = env('controller'); ym = (e[2]+e[3])/2; h = e[5]-e[4]; ebox('controller', '#6b7f73', '+y', [(e[0], -1, ym, e[4]+h*(.14+.24*i), 22) for i in range(4)], 14)
e = env('overspeed_unit'); ebox('overspeed_unit', '#b5483a', '+y', [(e[0], -1, (e[2]+e[3])/2, e[4]+(e[5]-e[4])*(.3+.4*i), 16) for i in range(2)], 5)
if not OMIT:
    for t in ('exciter_1', 'exciter_2'): e = env(t); ebox(t, '#a8604a', '-y', [(e[0], -1, (e[2]+e[3])/2, (e[4]+e[5])/2, 18)])
for t, col in (('converter', '#64879c'), ('brake_unit', '#4f6b80')):
    p, e = comp(t, 'box', col); box(p, 'body', *e, 6)
    for i in range(9): x = e[0]+12+i*13; box(p, f'rib{i}', x, x+2.5, e[2]-3, e[2]+1, e[4]+6, e[5]-6)
    done(p, t)
if not OMIT:
    p, e = comp('contactor_box', 'box', '#64879c'); box(p, 'body', *e, 7)
    for i in range(2): cx(p, f'hv{i}', e[1]-1, e[1]+18, (e[2]+e[3])/2, e[4]+(e[5]-e[4])*(.3+.4*i), 26)
    done(p, 'contactor_box')
    p = Part('hv_links', 'High voltage links to the contactor box', 'peek', bought=True, color='#d97a2b')
    for i, x in enumerate((250, 300)): cz(p, f'link{i}', x, -146, e[5]+.05, 221.95, 24)
    use('hv_links')
# ---------------- lines
GROUP = [('oil_feed_lines', 'Oil pressure lines', '#a5b93f', lambda t: t.startswith('oil_feed') or t in ('oil_pump_to_filter', 'oil_filter_to_heater', 'oil_heater_to_cooler')), ('oil_scavenge_lines', 'Oil scavenge and suction lines', '#66752c', lambda t: t.startswith('oil_scav') or t == 'oil_tank_to_pump'),
         ('buffer_air_lines', 'Seal buffer air lines', '#b9a3c9', lambda t: t.startswith('buffer')), ('vent_lines', 'Bearing housing vent lines', '#a9ad8c', lambda t: t.startswith('vent')), ('extinguisher_line', 'Fire extinguisher line', '#c23b2e', lambda t: t.startswith('extinguisher')), ('fuel_lines', 'Fuel lines', '#d9b52e', lambda t: t.startswith('fuel')), ('air_lines', 'Bleed and anti-ice air lines', '#9c86b0', lambda t: t.startswith(('bleed', 'anti'))),
         ('coolant_lines', 'Coolant lines', '#4f8fb5', lambda t: t.startswith('coolant')), ('leads', 'Ignition leads and sensor harness', '#3a3d42', lambda t: t.startswith(('ignition', 'main_h'))), ('pressure_tubes', 'Inlet and compressor pressure tubes', '#2f78c4', lambda t: '_tube_' in t)]
def maxbend(P):
    U = [vec(q, w) for q, w in zip(P, P[1:])]; T_ = [tan(acos(max(-1, min(1, sum(q*w for q, w in zip(U[i][0], U[i+1][0])))))/2) for i in range(len(U)-1)]
    return min(U[i][1]/max(1e-9, (T_[i-1] if i else 0)+(T_[i] if i < len(T_) else 0)) for i in range(len(U)))

for g_, title, col, test in GROUP:
    L = [l for t, l in LN.items() if test(t) and t not in OMIT]
    if not L: continue
    p = Part(g_, title, {'coolant_lines': 'al', 'leads': 'rub'}.get(g_, 'ss'), 'bend then weld', color=col)
    for l in L:
        P = [list(q) for q in l['points']]
        if l['tag'] == 'vent_core_aft': P[0] = clk(862, 342, 139.2)   # flattened inside the strut
        if l['tag'] == 'coolant_brake_to_alternator': P[-1] = clk(62, 126, 171)
        if l['tag'] == 'coolant_alternator_to_cooler': P[0] = clk(225, 342, 171)
        P[0], P[-1] = (P[0], P[-1]) if g_ == 'leads' else (trimmed(P[0], P[1], l['od']), trimmed(P[-1], P[-2], l['od'])); lim = {'fuel_feed_main': 5.5, 'fuel_feed_pilot': 5.5}.get(l['tag'], 99); b = f', bend: {n(min(lim, .96*maxbend(P), 1.6*l["od"]))}' if len(P) > 2 else ''
        p.raw(f'{l["tag"]} = tube(along: [{", ".join(pt(q) for q in P)}], d: {n(l["od"])}{b})')
    if g_ == 'coolant_lines':
        p.note('Flattened to 14 wide where the pipes pass through the inlet plates')
        for x, f, t in ((62, 126, 'coolant_brake_to_alternator'), (225, 342, 'coolant_alternator_to_cooler')):
            if t not in OMIT: radial(p, f'flat{f}', x, f, 90.05, 83, None, shape=f'slot(from: {pt((-8, 0))}, to: {pt((8, 0))}, width: {n(14)})')
    if g_ == 'vent_lines': p.note('Flattened to 14 x 9 inside the strut'); radial(p, 'vent_flat', 862, 342, 58.04, 81.4, None, shape=f'slot(from: {pt((-2.5, 0))}, to: {pt((2.5, 0))}, width: {n(9)})')
    if g_ == 'extinguisher_line': along(p, 'forward_outlet', LN['extinguisher_forward']['points'][-1], (0, -1, 0), 14, 13, True)
    if g_ == 'fuel_lines': p.note('Pressurising valve in the main fuel pipe'); cx(p, 'pressurising_valve', 463, 479, 220, 0, 15); [cx(p, f'valve_nut{q}', *x, 220, 0, 13, True) for q, x in enumerate(((460, 464), (478, 482)))]
    if g_ == 'air_lines': p.note('Outlet flange: the aircraft connects its overboard duct here'); along(p, 'overboard_flange', LN['bleed_discharge']['points'][-1], (0, 1, 0), 4, 44)
    use(g_)
p = Part('oil_sleeves', 'Fireproof insulated pipe sleeves', 'ss', 'braid', color='#c8642f')
p.ext('sleeves', f'yz({n(496)})', ' + '.join(f'(circle(d: {n(d+3.4)}, center: {pt((126, z))}) - circle(d: {n(d+.1)}, center: {pt((126, z))}))' for d, z in ((8, -240), (12, -256))), 335.95, note='Over both oil lines beside the hot section')
V = LN['vent_core_aft']['points']; zv = lambda x: V[2][2]+(V[3][2]-V[2][2])*(x-V[2][0])/(V[3][0]-V[2][0])   # the vent falls steadily to the separator
B_ = LN['buffer_air_aft']['points']
for tag, od, d, P in (('vent', 16.6, 12, [clk(862, 342, 139.6), V[1], V[2], [832, V[2][1], zv(832)]]), ('buffer', 10.6, 6, [clk(878, 342, 144), B_[-2], B_[-3], [832, 126, -272]]),
                      ('feed', 12.6, 8, [[862, 0, -226.1], [862, 0, -240], [862, 126, -240], [832, 126, -240]]), ('scavenge', 16.6, 12, [[877, 0, -226.1], [877, 0, -256], [877, 126, -256], [832, 126, -256]])):
    p.raw(f'{tag}_sleeve = tube(along: [{", ".join(pt(q) for q in P)}], d: {n(od)}, wall: {n((od-d)/2-.05)}, bend: {n(1.6*d)})')
p.ext('shared_sleeve', f'xy({n(-226)})', f'slot(from: {pt((864, 0))}, to: {pt((877, 0))}, width: {n(16.6)}) - circle(d: {n(8.1)}, center: {pt((862, 0))}) - circle(d: {n(12.1)}, center: {pt((877, 0))})', 226-144, note='One sleeve round both oil pipes below the bottom strut')
radial(p, 'vent_insulation', 862, 342, 58.1, 80.8, None, shape=f'slot(from: {pt((-2.5, 0))}, to: {pt((2.5, 0))}, width: {n(13.9)}) - slot(from: {pt((-2.5, 0))}, to: {pt((2.5, 0))}, width: {n(9.1)})')
use('oil_sleeves')
p = Part('pipe_heat_shields', 'Heat shields at the exhaust flange', 'ss', 'fold', color='#d0d3d4')
for i, f in enumerate((342, 270)): radial(p, f'web{i}', 886.5, f, 149, 47, None, shape=f'rect({n(1)}, {n(44)})'); radial(p, f'foot{i}', 888, f, 149, 2.2, None, shape=f'rect({n(4)}, {n(16)})')
p.rev('trim', [(880, 0), (895, 0), (895, 150.05), (880, 150.05)], cut=True, note='Follow the flange rim')
use('pipe_heat_shields')
p = Part('pipe_clamps', 'Rear pipe clamps', 'st', 'cut then weld', color='#55606a')
for i, x in enumerate((572, 685, 800)):
    zc = zv(x+2); cap = lambda A_, B_, w: f'slot(from: {pt(A_)}, to: {pt(B_)}, width: {n(w)})'; u, _ = vec((126, -240), (0, 0))
    p.ext(f'plate{i}', f'yz({n(x)})', f'({cap((126, -240), (126, -272), 22)} + {cap((126, -268), (146, zc), 20)} + {cap((126, -240), (126+66*u[0], -240+66*u[1]), 14)}) - ' + ' - '.join(f'circle(d: {n(d)}, center: {pt(q)})' for q, d in (((126, -240), 11.5), ((126, -256), 15.5), ((126, -272), 6.1), ((146, zc), 12.4))), 4)
    radial(p, f'foot{i}', x+2, deg(atan(-240/126)), 200, 5, None, shape=f'rect({n(18)}, {n(26)}, corner: {n(3)})')
p.rev('trim', [(560, 0), (815, 0), (815, 202.05), (560, 202.05)], cut=True, note='Feet follow the shroud'); use('pipe_clamps')
p = Part('fuel_seals', 'Sliding seals and bellows at the fuel pipes', 'ss', bought=True, color='#c7a24a')
p.note('Fireproof bellows between pipe and shroud, meant to allow 3 mm movement each way')
for i, (x, z, d, hole) in enumerate(((500.1, 0, 8, 14), (506.6, -32, 6, 12))):
    dy = -2.4*i; up = lambda tag, y0, y1, od, bore: along(p, f'{tag}{i}', (x, y0+dy, z), (0, 1, 0), y1-y0, od, wall=(od-bore)/2)
    up('base', 198.5, 203.6, hole+4.4, hole+.1); [up(f'fold{j}_', 203.5+1.9*j, 203.5+1.9*j+2, hole+(3 if j % 2 else 1.4), hole-.6) for j in range(4)]; up('cap', 210.8, 212, hole+3, d+.1); up('neck', 211.9, 213.2, d+3, d+.1)
    y = (220, 217.7)[i]; ro = hole/2+4                 # sliding plate covers the bulkhead hole with 3 mm movement each way
    cx(p, f'slide{i}', xb0-1.55, xb0-.05, y, z, 2*ro, wall=ro-d/2-.05); cx(p, f'guide{i}', xb0-4, xb0-.05, y, z, 2*ro+8.8, wall=1.4); cx(p, f'lip{i}', xb0-4, xb0-3, y, z, 2*ro+8.8, wall=ro+4.4-hole/2-.5)
p.rev('trim', [(480, 0), (530, 0), (530, 202.05), (480, 202.05)], cut=True); use('fuel_seals')
p = Part('bulkhead_fittings', 'Bulkhead fittings', 'ss', bought=True, color='#c7ccd0')
for i, (y, z, d) in enumerate(PASS):
    if i < 2: continue          # the fuel pipes pass through sliding seals, see fuel_seals
    s0_ = f'circle(d: {n(d+.1)}, center: {pt((y, z))})'; w = d+5
    p.ext(f'front{i}', f'yz({n(xb0-5.05)})', f'ngon(6, across: {n(w)}, center: {pt((y, z))}) - {s0_}', 5); p.ext(f'back{i}', f'yz({n(xb0+tb+.05)})', f'ngon(6, across: {n(w)}, center: {pt((y, z))}) - {s0_}', 4)
    p.ext(f'neck{i}', f'yz({n(xb0-1)})', f'circle(d: {n(d+1.9)}, center: {pt((y, z))}) - {s0_}', 3)
use('bulkhead_fittings')
p = Part('pilot_rail', 'Pilot fuel manifold', 'ss', 'bend then braze', color='#e0c23a')
rp = 198.8; p.rev('ring_', f'outline = circle(d: {n(4.6)}, center: {pt((506.6, rp))})', note='Second ring; feeds eight pilot tips in alternate injectors')
for i in range(8):
    if shown(45+45*i, 6): f = 45+45*i; c_, s_ = cos(rad(f)), sin(rad(f)); p.raw(f'leg{i} = tube(along: [[{n(506.6)}, {n(rp*c_)}, {n(rp*s_)}], [{n(505.9)}, {n(189.95*c_)}, {n(189.95*s_)}]], d: {n(2.4)})')
p.sector(); use('pilot_rail')
p = Part('igniter_boots', 'Igniter lead boots', 'rub', 'mold', color='#5b4038')
for i, f in enumerate((45, 225)): radial(p, f'boot{i}', 515, f, 199.65, 13.35, 11)
use('igniter_boots')
# ---------------- sensors
p = Part('sensors', 'Engine sensors', 'ss', bought=True, color='#2f78c4')
for i, f in enumerate(PROBES): radial(p, f'speed{i}', 315.5, f, 43.2, 21.8, 7.8)
for i in range(6):
    if shown(20+60*i): radial(p, f'exhaust{i}', 940, 20+60*i, 100, 62, 4); radial(p, f'exhaust_head{i}', 940, 20+60*i, eo+.1, 5, 10, True)
for i, f in enumerate((315, 330)): radial(p, f't3_{i}', 477, f, rc1+.05, 14, 7)
for i, f in enumerate((60, 120)):
    if shown(f): radial(p, f'p3_tap{i}', 477, f, rc1+.05, 11.9, 9, hexa=True)
if shown(105): radial(p, 'p3_fast', 477, 105, rc1+.05, 20, 8, hexa=True)
for i, f in enumerate((160, 255)):
    if shown(f): radial(p, f'p2_{i}', 322, f, 137, 22.75, 4); radial(p, f'p2_seat{i}', 322, f, 162.05, 6, 8, wall=1.95)
if shown(160): radial(p, 'ice_probe', 0, 160, 164.8, 2.3, 12); radial(p, 'ice_flange', 0, 160, 167.05, 3, 32); radial(p, 'ice_body', 0, 160, 170, 25, 22)
radial(p, 'lip_temp', -19, 60, 167.05, 9, 5); cx(p, 'nose_temp', -51, -30, 20, 0, 5)
for i, (x, y) in enumerate(((338, 206), (400, 206))): cz(p, f'bay_temp{i}', x, y, -216.95, -207, 6)
for i, f in enumerate((105, 310)):
    if shown(f): radial(p, f't1_{i}', 330, f, 114, 58, 6); radial(p, f't1_head{i}', 330, f, 162.05, 9, 11, True)
radial(p, 'vib_front0', 296, 60, 77.15, 7, 9)
if shown(120): radial(p, 'vib_front1', 296, 120, 77.15, 7, 9)
for i, (x, f, r_) in enumerate(((857, 54, 136.35), (862, 324, 138.4))): radial(p, f'vib_aft{i}', x, f, r_, 12, 11)   # the first clears the speed probe at 54
for i, f in enumerate((54, 126, 198)):
    if shown(f): radial(p, f'rear_speed{i}', 874.2, f, 24.4, 124, 3.6); radial(p, f'rear_speed_head{i}', 874.2, f, 148, 9, 9, True)
radial(p, 'temp_aft', 862, 40, 138.4, 16, 6); 
if shown(198): radial(p, 'temp_front', 330, 198, 162.05, 14, 7)
for i, (x, f, h, d) in enumerate(((32, 60, 9, 9), (32, 45, 10, 6), (238, 74, 9, 8), (238, 35, 10, 6))): radial(p, f'alt{i}', x, f, rj1+.05, h, d)
p.raw(f'sketch rotor_angle_plan on yz({n(255.55)}) {{ outline = rect({n(12)}, {n(14)}, center: {pt((-38*cos(rad(30)), -38*sin(rad(30))))}) }}'); p.raw(f'rotor_angle = extrude(rotor_angle_plan, {n(6)})')
e = env('oil_tank'); cz(p, 'oil_level', e[1]-24, 50, e[5]+.05, e[5]+12, 16)
e = env('oil_cooler')
for i in range(2): cz(p, f'oil_pressure{i}', e[0]+30+26*i, (e[2]+e[3])/2, e[4]-18, e[4]-.05, 12)
e = env('oil_pump'); cy_, cz_ = CP['oil_pump']['centre'][1:]; cx(p, 'chip_detector', e[0]-14, e[0]-.05, cy_-20, cz_, 13)
for i, x in enumerate((342, 394)): p.ext(f'scavenge_temp{i}', f'xy({n(cz_-40-12)})', f'circle(d: {n(7)}, center: {pt((x, cy_))})', 11.95)
e = env('fuel_heater'); cz(p, 'fuel_temp', e[1]-14, (e[2]+e[3])/2-12, e[4]-12, e[4]-.05, 8)
e = env('fuel_valves'); p.ext('fuel_pressure', f'xy({n(e[4]-16)})', f'circle(d: {n(12)}, center: {pt((e[0]+20, (e[2]+e[3])/2))})', 15.95)
e = env('fuel_pump'); p.ext('fuel_inlet_pressure', f'xy({n(e[4]-14)})', f'circle(d: {n(11)}, center: {pt((e[0]+64, CP["fuel_pump"]["centre"][1]))})', 13.95)
e = env('coolant_tank'); cx(p, 'coolant_level', e[1]+.05, e[1]+12, (e[2]+e[3])/2, e[4]+22, 12)
e = env('radiator'); cx(p, 'coolant_temp', e[1]+.05, e[1]+12, e[3]-12, (e[4]+e[5])/2, 9)
e = env('vent_separator'); cx(p, 'vent_pressure', e[1]+.05, e[1]+13, CP['vent_separator']['centre'][1]-14, CP['vent_separator']['centre'][2]+14, 10)
use('sensors')
p = Part('speed_leads', 'Front speed probe leads', 'ss', bought=True, color='#2f78c4')
p.note('Each lead runs forward under the hub fairing, round to an inlet plate, and out through that plate')
for i, (f0, f1, x1) in enumerate(((0, -18, 300), (300, 342, 292), (240, 198, 300))):
    m = [f0+(f1-f0)*k_/6 for k_ in range(7)]; r1 = 79 if x1 == 300 else 84
    P = [clk(313.4, f0, 65.02), clk(313.4, f0, 69.6)]+[clk(x1, f, r1) for f in m]+[clk(x1, f1, 192)]
    p.raw(f'lead{i} = tube(along: [{", ".join(pt(q_) for q_ in P)}], d: {n(2)}, bend: {n(1.6)})')
use('speed_leads')
p = Part('fire_loops', 'Fire detection loops', 'ss', bought=True, color='#d23b2a')
for i, x in enumerate((548, 800)): p.rev(f'loop{i}', f'outline = circle(d: {n(2.6)}, center: {pt((x, 199.95))})')
p.sector()
for i, (P, posts) in enumerate((([(246, 160, -303), (450, 160, -303)], ((304, 185, -262, 30), (440, 185, -262, 28))), ([(252, -14, -306), (366, -14, -306)], ((292, -65, -275, 37), (343, -65, -275, 37))))):
    p.raw(f'forward{i} = tube(along: [{pt(P[0])}, {pt(P[1])}], d: {n(2.6)})')
    for j, (x, y, z, r) in enumerate(posts): u, L_ = vec((y, z), P[0][1:]); p.raw(f'post{i}{j} = tube(along: [{pt((x, P[0][1], P[0][2]))}, {pt((x, y+u[0]*(r+.05+(1 if (i, j) == (0, 0) else 0)), z+u[1]*(r+.05+(1 if (i, j) == (0, 0) else 0))))}], d: {n(2.4)})')
use('fire_loops')
# ---------------- brackets
p = parts['box_struts']; k = 0; top = []
for x, y0 in ((420, 60), (356, 60), (164, 40)):
    for sg in (1, -1):
        if sg < 0 and not a.closed: continue
        if sg < 0 and x == 164: x = 172
        strut(p, k, (x, sg*(y0-4), 140), (x, sg*(y0+50), 219)); top.append((x, sg*(y0+50))); k += 1
pads(p, 'top_pads', 219, 2.95, top)
e = env('oil_tank'); bot = []
for x in (e[0]+22, e[0]+120):
    for sg in (1, -1): strut(p, k, (x, sg*36, -68), (x, sg*min(70, e[3]-14), e[5]+2)); bot.append((x, sg*min(70, e[3]-14))); k += 1
pads(p, 'oil_pads', e[5]+.05, 3, bot)
p.note('Rails and hangers that carry the oil and fuel units from the cold compressor case')
for x in (283, 392, 448):
    for sg in (1, -1): strut(p, k, (x, sg*84, -160), (x, sg*84, -218)); k += 1
for sg in (1, -1): box(p, f'rail{(sg+1)//2}', 250, 470, sg*84-5, sg*84+5, -226, -216, 2)
for i, x in enumerate((292, 330, 422)): box(p, f'cross{i}', x-4, x+4, -84, 84, -226, -217)
ey = env('oil_cooler'); [box(p, f'cooler_post{i}', x-5, x+5, 79, 89, ey[5]+.05, -225) for i, x in enumerate((262, 428))]
ey = env('fuel_heater'); [box(p, f'heater_post{i}', 418, 426, y-4, y+4, ey[5]+.05, -225) for i, y in enumerate((8, 32))]
def clamp(tag, t, x0, x1, web=None):
    """split ring round a cylinder with a web toward (y, z)"""
    y, z = CP[t]['centre'][1:]; r = CP[t]['size'][0]/2; wy, wz = web; u, L = vec((y, z), (wy, wz)); v = (-u[1], u[0])
    P = [(y+u[0]*s_+v[0]*o, z+u[1]*s_+v[1]*o) for s_, o in ((0, 9), (L, 9), (L, -9), (0, -9))]
    p.ext(tag, f'yz({n(x0)})', f'(circle(r: {n(r+3)}, center: {pt((y, z))}) + {poly(P)}) - circle(r: {n(r+.05)}, center: {pt((y, z))})', x1-x0)
clamp('pump_clamp0', 'oil_pump', 280.5, 288.5, (-80, -222)); clamp('pump_clamp1', 'oil_pump', 408, 416, (-80, -222)); clamp('filter_clamp0', 'oil_filter', 288, 296, (15, -222)); clamp('filter_clamp1', 'oil_filter', 326, 334, (15, -222))
def tocase(tag, t, x0, x1, r): c = CP[t]['centre']; q = sqrt(c[1]**2+c[2]**2); clamp(tag, t, x0, x1, (c[1]*r/q, c[2]*r/q))
for i, (x0, x1, ye, post) in enumerate(((276, 284, 224, 1), (311.5, 320.5, 196, 0), (334, 342, 224, 1), (396, 404, 224, 1), (418.5, 425.5, 196, 0))):
    box(p, f'fuel_bar{i}', x0, x1, 84, ye, -226, -217)
    if post: box(p, f'fuel_post{i}', x0+.6, x1-.6, 218, 223.4, -336, -218)
clamp('fuel_pump_clamp', 'fuel_pump', 312, 320, (185, -222)); clamp('fuel_filter_clamp', 'fuel_filter', 419, 425, (185, -222)); clamp('flow_meter_clamp', 'flow_meter', 276, 284, (221, -330))
ey = env('oil_cooler'); cz(p, 'outlet_post', 400, 92, -363.95, ey[4]-.05, 6)
e = env('fuel_valves'); [box(p, f'valve_foot{i}', x+.3, x+7.7, e[3]+.05, 219, -350, -326) for i, x in enumerate((334, 396))]
clamp('inlet_valve_clamp', 'fuel_inlet_valve', 424, 432, (20, env('fuel_heater')[4]-.05))
for i, x in enumerate((82, 138)): clamp(f'separator_clamp{i}', 'vent_separator', x, x+8, (env('oil_tank')[3]+.05, -290))
for i, x in enumerate((124, 196)): tocase(f'bottle_clamp{i}', 'fire_bottle', x, x+8, 150)
if not OMIT:
    for t in ('bleed_valve', 'anti_ice_valve'): tocase(f'{t}_clamp', t, 430, 442, 186)
e = env('coolant_pump'); tocase('coolant_pump_clamp', 'coolant_pump', e[0]+61, e[0]+69, 150)
def arm(x, y1, z): global k; p.raw(f'strut{k} = tube(along: [{pt((x, 40*(1 if y1 > 0 else -1), z))}, {pt((x, y1, z))}], d: {n(10)})'); k += 1
e = env('controller'); [arm(x, e[2]-.05, z) for x in (max(20, e[0]+18), e[1]-26) for z in (-28, 34)]
e = env('coolant_tank'); [arm(x, e[3]+.05, z) for x in (e[0]+14, e[1]-14) for z in (-60, -44)]
def foot(x, y, z): global k; p.raw(f'strut{k} = tube(along: [{pt((x, y, 70))}, {pt((x, y, z))}], d: {n(10)})'); k += 1
e = env('overspeed_unit'); [foot(x, y, e[4]-.05) for x in (e[0]+14, e[1]-14) for y in (e[2]+14, 150)]
if not OMIT:
    e, e2 = env('exciter_1'), env('exciter_2'); [foot(x, y, e[4]-.05) for x in (e[0]+10, e[1]-14) for y in (-138, -160)]
    for i, x in enumerate((e[0]+10, e[1]-14)): cz(p, f'exciter_post{i}', x, -153, e[5]+.05, e2[4]-.05, 10)
e = env('brake_unit')
for x in (22, 126):
    for sg in (1, -1):
        if sg > 0 or a.closed: strut(p, k, (x, sg*40, 50), (x, sg*62, e[4]-1)); k += 1
b2 = env('converter')
for x in (24, 126):
    for sg in (1, -1): cz(p, f'post{x}{sg+1}', x, sg*70, e[5]+.05, b2[4]-.05, 12)
box(p, 'link_brake', e[1]+.05, 149.95, -40, 40, 222.5, 229.5); 
p.note('Trim every foot to the case it sits on')
p.rev('trim_alternator', [(12, 0), (258, 0), (258, rj1+.02), (12, rj1+.02)], cut=True)
p.rev('trim_inlet', [(291, 0), (365, 0), (365, 162), (291, 162)], cut=True)
p.rev('trim_case', [(377, 0), (480, 0), (480, BL['od']/2), (BL['x'][0], BL['od']/2), (BL['x'][0], rc1), (377, rc1)], cut=True)
# adapters on the rectifier base plate for the two coolant pipes
p = Part('coolant_adapters', 'Rectifier coolant adapters', 'box', color='#64879c')
for i, y in enumerate((-137, 112)): box(p, f'block{i}', 138.05, 149.95, y-17, y+17, 213, 243, 3)
use('coolant_adapters')
