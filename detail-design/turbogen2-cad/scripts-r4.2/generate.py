"""Generate the TurboGen2 3D model (Partdown) from dims.json.
   python3 generate.py dims.json OUT_DIR [--scale 1.41421356] [--name TG400] [--closed]
Lengths in dims.json and below are TG200 mm; every length is multiplied by --scale."""
import argparse, json
from math import pi, sin, cos, tan, atan, radians as rad, degrees as deg, sqrt
from pathlib import Path
A = argparse.ArgumentParser(); A.add_argument('dims'); A.add_argument('out'); A.add_argument('--scale', type=float, default=1); A.add_argument('--name', default='TG200'); A.add_argument('--closed', action='store_true'); A.add_argument('--systems')
a = A.parse_args(); D = json.loads(Path(a.dims).read_text()); S = a.scale; R4 = bool(a.systems) and 'externals' in json.loads(Path(a.systems).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
ST, PM, CO, BU, SH, EX, TU = (D[k] for k in ('stations', 'pma', 'compressor', 'burner', 'shaft', 'exhaust', 'turbine'))
PROBES = (0, 240, 300)                 # clock of the shaft speed probes, between the cone windows
C0, C1 = 90, 200                       # open sector, degrees from +Y toward +Z
SPAN = 360 - (C1 - C0)
RED = '#c4472b'
MAT = dict(al26=('2618-T61', 2760, '#b9c2c8'), mar=('MAR-M 247', 8540, '#cfa877'), ti64=('Ti-6242', 4540, '#bdb8aa'), cf=('Carbon fibre composite', 1600, '#2e3338'), rub=('Silicone rubber', 1200, '#3a3d42'), sm=('Sm2Co17', 8400, '#7a8490'), al=('6061-T6', 2700, '#c3c8cc'), ti=('Ti-6Al-4V', 4430, '#a9a59b'), ni=('Inconel 718', 8220, '#b08d6a'), hot=('Inconel 718', 8220, '#9a6b4f'), st=('AISI 4340', 7850, '#8d949b'), ss=('Stainless steel 321', 7900, '#b9bcbd'),
           cu=('Copper', 8960, '#c9753d'), mag=('NdFeB', 7500, '#5b6470'), fe=('Electrical steel', 7650, '#6f7f8c'), cer=('Silicon nitride', 3200, '#ece9df'), brg=('Bearing steel M50', 7850, '#cfd4d8'), box=('6061-T6', 2700, '#5d7f95'), dark=('6061-T6', 2700, '#49525a'), pcb=('FR4', 1900, '#2f7d4f'), peek=('PEEK', 1320, '#d9a441'), cage=('PEEK', 1320, '#b98f52'), film=('Film capacitor', 1300, '#d8d2bd'), fib=('Ceramic fibre', 400, '#efe9dc'))
n = lambda v: v if isinstance(v, str) else (f'{v*S:.3f} mm' if v else '0')
pt = lambda p: '[' + ', '.join(n(v) for v in p) + ']'
poly = lambda ps: 'polygon([' + ', '.join(pt(p) for p in ps) + '])'
parts = {}; asm = []

class Part:
    def __init__(s, file, title, mat, made='machine', color=None, bought=False):
        m, rho, col = MAT[mat]
        s.file, s.k = file, 0
        s.L = [f'  material "{m}" (density: {rho} kg/m3)' if m not in ('6061-T6',) else f'  material "{m}"', f'  color "{color or col}"', '  bought' if bought else f'  made by {made}']
        s.title = title; parts[file] = s
    def param(s, name, v, label): s.L.append(f'  param {name} = {v*S:.3f} mm "{label}"'); return name
    def note(s, t): s.L.append(f'  // {t}')
    def raw(s, t): s.L.append('  ' + t)
    def rev(s, name, outline, cut=False, note=None):
        if note: s.note(note)
        o = outline if isinstance(outline, str) else poly(outline)
        s.raw(f'sketch {name}_plan on xz {{ {o if "=" in o else "outline = " + o} }}')
        s.raw(f'{name} = {"cut" if cut else "revolve"}({name}_plan, axis: x)')
    def ext(s, name, plane, shape, h, extra='', cut=False, note=None):
        if note: s.note(note)
        s.raw(f'sketch {name}_plan on {plane} {{ {shape if "=" in shape else "outline = " + shape} }}')
        if cut: s.raw(f'{name} = cut({name}_plan' + (f', depth: {n(h)}' if h else '') + extra + ')')
        else: s.raw(f'{name} = extrude({name}_plan, {n(h)}{extra})')
    def sector(s, paint=True):
        if a.closed: return
        R = 420
        s.note('why: opens the cutaway window; painted red to show cut metal')
        s.raw(f'sketch window_plan on yz {{ wedge = {poly([(0,0),(0,R),(-R,R),(-R,-R*tan(rad(C1-180)))])} }}')
        s.raw('window = cut(window_plan)')
        if paint: s.raw(f'color window.walls "{RED}"')
    def bolts(s, x, r, count, d, h, direction=1, only=None):
        """hex heads with washers on a flange at x, as one bolt set"""
        ps = []
        for i in range(count):
            f = 360*(i+.5)/count
            if not a.closed and C0-2 < f < C1+2: continue
            ps.append(f'[{n(r*cos(rad(f)))}, {n(r*sin(rad(f)))}]')
        L = ', '.join(ps); dn = '' if direction > 0 else ', down: true'
        s.raw(f'sketch washers_plan on yz({n(x)}) {{ outline = repeat(circle(d: {n(d*2.0)}), at: [{L}]) }}')
        s.raw(f'washers = extrude(washers_plan, {n(d*.2)}{dn})')
        s.raw(f'sketch heads_plan on yz({n(x)}) {{ outline = repeat(ngon(6, across: {n(d*1.6)}), at: [{L}]) }}')
        s.raw(f'heads = extrude(heads_plan, {n(h)}{dn})')
    def write(s):
        s.raw('frame o = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])')
        (out/f'{s.file}.part.txt').write_text(f'partdown 3\npart "{s.title}" {{\n' + '\n'.join(s.L) + '\n}\n')

def radial(p, name, x, f, r0, h, d, cut=False, hexa=False, wall=0, shape=None):
    """round boss, pin or hole along the radius at clock f (degrees from +Y toward +Z), from r0 outward by h"""
    c, s_ = cos(rad(f)), sin(rad(f)); p.raw(f'frame {name}_fr = place(origin: [{n(x)}, {n(c*r0)}, {n(s_*r0)}], z: [0, {c:.6f}, {s_:.6f}], x: [1, 0, 0])')
    shape = shape or (f'ngon(6, across: {n(d)})' if hexa else f'circle(d: {n(d)})')
    if wall: shape += f' - circle(d: {n(d-2*wall)})'
    p.raw(f'sketch {name}_plan on {name}_fr {{ outline = {shape} }}')
    p.raw(f'{name} = cut({name}_plan, depth: {n(h)}, from: {n(-h)})' if cut else f'{name} = extrude({name}_plan, {n(h)})')
# raised name on the fire shroud: letters built from strokes, unit = cap-less letter height (x height 1), stroke width WS
def lettering(p, tag, text, xc, f, r0, r1, h, along=1, ws=.2, gap=.24):
    """raised letters at radius r0 to r1, centred at x xc and clock f, reading toward +x (along 1) or -x (along -1); h = height of the small letters"""
    def bar(a_, b_): return ('s', a_, b_)
    lo, hi = ws/2, 1-ws/2; R = (hi-lo)/2
    bowl = [('o', (R+ws/2, .5))]; w0 = 2*R+ws
    G = dict(o=(bowl, w0), v=([bar((ws/2, hi), (.46, lo)), bar((.46, lo), (.92-ws/2, hi))], .92), l=([bar((ws/2, lo), (ws/2, 1.45))], ws),
             k=([bar((ws/2, lo), (ws/2, 1.45)), bar((ws/2, .42), (.72, hi)), bar((.32, .6), (.76, lo))], .76+ws/2), a=(bowl+[bar((w0-ws/2, lo), (w0-ws/2, hi))], w0),
             n=([('arch', (R+ws/2, hi-R)), bar((ws/2, lo), (ws/2, hi)), bar((w0-ws/2, lo), (w0-ws/2, hi-R))], w0), r=([bar((ws/2, lo), (ws/2, hi)), ('hook', (R*.95+ws/2, hi-R*.95), R*.95)], .62))
    W = sum(G[c][1] for c in text) + gap*(len(text)-1); u = -W/2; shapes = []; poly_ = []
    def seg(a_, b_): shapes.append(f'slot(from: {pt((a_[0]*h, a_[1]*h))}, to: {pt((b_[0]*h, b_[1]*h))}, width: {n(ws*h)})')
    for c in text:
        g, w = G[c]; o = lambda q: (q[0]+u, q[1]-.6)
        for e in g:
            if e[0] == 's': seg(o(e[1]), o(e[2]))
            else:
                q = o(e[1]); r_ = e[2] if e[0] == 'hook' else R; t0, t1 = dict(o=(0, 360), arch=(0, 180), hook=(38, 180))[e[0]]; k = 28 if e[0] == 'o' else 12
                P = [(q[0]+r_*cos(rad(t0+(t1-t0)*i/k)), q[1]+r_*sin(rad(t0+(t1-t0)*i/k))) for i in range(k+1)]
                if e[0] == 'o': shapes.append(f'(circle(d: {n((2*R+ws)*h)}, center: {pt((q[0]*h, q[1]*h))}) - circle(d: {n((2*R-ws)*h)}, center: {pt((q[0]*h, q[1]*h))}))')
                else:
                    ro, ri = r_+ws/2, r_-ws/2; A_ = [rad(t0+(t1-t0)*i/k) for i in range(k+1)]
                    shapes.append(poly([((q[0]+ro*cos(t))*h, (q[1]+ro*sin(t))*h) for t in A_] + [((q[0]+ri*cos(t))*h, (q[1]+ri*sin(t))*h) for t in reversed(A_)]))
        u += w+gap
    c, s_ = cos(rad(f)), sin(rad(f))
    p.raw(f'frame {tag}_fr = place(origin: [{n(xc)}, {n(c*(r0-8))}, {n(s_*(r0-8))}], z: [0, {c:.6f}, {s_:.6f}], x: [{along}, 0, 0])')
    return W*h, shapes
def shown(f, m=3): return a.closed or not C0-m < f % 360 < C1+m
def split(p, x0, x1): p.ext('split_line', f'xy({n(-.15)})', f'rect({n(x1-x0)}, {n(320)}, center: {pt(((x0+x1)/2, 0))})', .3, f', from: {n(-.3)}', cut=True, note='Split into two halves at the horizontal line')
def use(name, file=None, on='static'):
    asm.append((name, file or name, on))
def ring(x0, x1, r0, r1): return [(x0, r0), (x1, r0), (x1, r1), (x0, r1)]

# ---------------------------------------------------------------- aerofoils
def foil(section, rs, area, taper, tipfit):
    """section(r)->(ain, aout, chord) deg; returns 3D closed curves. +tangential = rotation (+Y to +Z). Local: z radial, y = -tangential"""
    curves = []
    for r in rs:
        ain, aout, cx = section(r)
        N = 11; xs = [(1 - cos(pi*i/(N-1)))/2 for i in range(N)]
        cam = []; y = 0; prev = None; fine = 200
        yy = [0]
        for i in range(fine):
            t = (i+.5)/fine; ang = ain + (aout-ain)*(1-(1-t)**1.7)
            yy.append(yy[-1] + tan(rad(ang))*cx/fine)
        Y = lambda t: yy[min(fine, round(t*fine))]; mid = Y(.45)
        f = (r-rs[0])/(rs[-1]-rs[0]) if rs[-1] > rs[0] else 0
        true = sqrt(cx**2 + Y(1)**2); tm = area*(1-taper*f)/(.68*true)
        up, lo = [], []
        for t in xs:
            ang = rad(ain + (aout-ain)*(1-(1-t)**1.7))
            h = tm*(1.4845*sqrt(t) - .63*t - 1.758*t*t + 1.4215*t**3 - .5075*t**4) + .28*t   # half thickness, blunt trailing edge
            X = (t-.5)*cx; T = Y(t) - mid
            up.append((X - h*sin(ang), T + h*cos(ang))); lo.append((X + h*sin(ang), T - h*cos(ang)))
        loop = up + lo[::-1][:-1]                      # LE .. TE .. back toward LE
        P = [loop[0]] + loop[1:N] + loop[N:] + [loop[0]]
        c3 = []
        ym = max(abs(T) for X, T in P); z = sqrt(r*r-ym*ym) if r == rs[-1] and tipfit else r
        for X, T in P: c3.append((X, -T, z))      # flat sections, stacked along the radius
        curves.append(c3)
    return curves
def sew(p, name, curves, note=None):
    if note: p.note(note)
    p.raw(f'{name} = sew([[' + ',\n    '.join('[' + ', '.join(pt(q) for q in c) + ']' for c in curves) + ']])')

def sew6(p, name, patches, note):
    p.note(note); p.raw(f'{name} = sew([' + ',\n    '.join('[' + ', '.join('[' + ', '.join(pt(q) for q in c) + ']' for c in patch) + ']' for patch in patches) + '])')

w = D['rpm']*pi/30
AX = 'place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])'

def frames_line(name, x, count, static, clocked=False):
    pitch = 360/count
    if static and not a.closed:
        k = int((SPAN - pitch*.7)//pitch) + 1; f0 = C1 + (SPAN - (k-1)*pitch)/2
        if clocked: f0 = pitch*(int((C1+7)//pitch)+1); k = int((C0+360-7-f0)//pitch)+1
    else: k, f0 = count, 88 if name.startswith('deswirl') else 90   # 88 puts the bleed port between two deswirl vanes
    return k, f'frame {name} = spin(place(origin: [{n(x)}, 0, 0], z: [0, {cos(rad(f0)):.6f}, {sin(rad(f0)):.6f}], x: [1, 0, 0]), count: {k}, step: {pitch:.6f} deg, about: x)'
sets = []   # (instance, file, host, framename, count)

# ================================================================ ALTERNATOR
s0, s1 = PM['stack']; xm, Ls = (s0+s1)/2, s1-s0; ov = PM['overhang']
rj0, rj1 = PM['stator_od']/2, PM['jacket_od']/2
p = Part('pma_shaft', 'Alternator shaft and yoke', 'st')
od, bore = p.param('shaft_d', PM['shaft_od'], 'Shaft diameter'), p.param('bore_d', PM['shaft_id'], 'Shaft bore'); y = p.param('yoke_d', PM['yoke_od'], 'Rotor yoke diameter')
sd_ = 'seat_d / 2'; R4 and p.param('seat_d', 35, 'Bearing seat diameter')
p.rev('shaft', [(0, 'bore_d / 2'), (290, 'bore_d / 2'), (290, 'shaft_d / 2')] + ([(253, 'shaft_d / 2'), (253, sd_), (229, sd_), (229, 20.5), (226, 20.5), (226, sd_), (s1, sd_)] if R4 else [(s1, 'shaft_d / 2')]) + [(s1, 'yoke_d / 2'), (s0, 'yoke_d / 2')] + ([(s0, sd_), (42, sd_), (42, 20.5), (39, 20.5), (39, sd_), (15, sd_), (15, 'shaft_d / 2')] if R4 else [(s0, 'shaft_d / 2')]) + [(0, 'shaft_d / 2')], note='Hollow shaft with the magnet yoke')
for i, (x0, x1) in enumerate([(17, 22), (246, 251)]): p.rev(f'locknut{i}', ring(x0, x1, 15, 23.5 if R4 else 20.5), note='Bearing lock nut')
use('pma_shaft', on='pma')
p = Part('magnets', f'Magnet segments, {PM["poles"]} pole', 'sm', 'cast then grind')
p.rev('segments', ring(s0, s1, PM['yoke_od']/2, PM['magnet_od']/2), note='Surface magnets, 90 % arc, split into axial and tangential segments')
P = PM['poles']; g = 180*(1-.9)/P*2/2
tri = lambda c, h: f'polygon([[0, 0], {pt((60*cos(rad(c-h)), 60*sin(rad(c-h))))}, {pt((60*cos(rad(c+h)), 60*sin(rad(c+h))))}])'
p.ext('pole_gaps', 'yz', 'gap = ' + tri(0, .1*180/P) + f'\n    outline = spin(gap, count: {P})', None, cut=True, note='Gaps between the poles')
p.ext('axial_splits', 'xy', 'outline = repeat(' + f'rect({n(.5)}, {n(100)}), at: [' + ', '.join(f'[{n(s0+Ls*i/7)}, 0]' for i in range(1, 7)) + '])', None, cut=True, note='Axial splits that limit eddy current loss')
use('magnets', on='pma')
p = Part('sleeve', 'Carbon fibre magnet sleeve', 'cf', 'layup')
p.rev('sleeve', ring(s0-2, s1+2, PM['magnet_od']/2, PM['sleeve_od']/2)); 
# show the magnets under it
if not a.closed: p.ext('peek', 'yz('+n(s0+45)+')', poly([(0,0),(60,0),(60,60),(-60,60),(-60,-60),(0,-60)]), -1, cut=True) if False else None
use('sleeve', on='pma')

p = Part('stator_core', f'Stator core, {PM["slots"]} slots', 'fe', 'stamp then glue')
sod, sid = p.param('core_od', PM['stator_od'], 'Core outside diameter'), p.param('core_id', PM['stator_id'], 'Core bore')
Z = PM['slots']; ri = PM['stator_id']/2; r0, r1 = ri+2, ri+PM['slot_depth']; ww = 2*pi*r0/Z*.52
p.note('rough: slot shape; the slot count and depth come from the revision 2 geometry')
p.ext('core', f'yz({n(s0)})', f'''disc = circle(d: core_od) - circle(d: core_id)
    slots = spin(rect({n(r1-r0)}, {n(ww)}, center: [{n((r0+r1)/2)}, 0], corner: {n(1)}), count: {Z})
    mouths = spin(rect({n(6)}, {n(1.5)}, center: [{n(ri+.5)}, 0]), count: {Z})
    outline = disc - slots - mouths''', Ls)
p.sector(False); use('stator_core')
p = Part('winding', 'Stator winding', 'cu', '"coil winding" then "varnish dipping"')
p.ext('bars', f'yz({n(s0-1)})', f'outline = spin(rect({n(r1-r0-1)}, {n(ww-.8)}, center: [{n((r0+r1)/2)}, 0], corner: {n(.8)}), count: {Z})', Ls+2, note='Copper in the slots')
e0, e1 = r0+.5, r1; wl = Ls/2+ov 
for i, (x0, x1) in enumerate([(xm-wl, s0-.5), (s1+.5, xm+wl)]):
    c = 5; pts = [(x0+c, e0), (x1-1, e0), (x1-1, e1), (x0+c, e1), (x0, e1-c), (x0, e0+c)] if i == 0 else [(x0+1, e0), (x1-c, e0), (x1, e0+c), (x1, e1-c), (x1-c, e1), (x0+1, e1)]
    p.rev(f'end_turns{i}', pts, note='End turns')
    q = x0-1 if i == 0 else x1+1
    p.raw(f'sketch lacing{i}_plan on yz({n(q)}) {{ outline = spin(rect({n(26)}, {n(1.1)}, center: [{n((e0+e1)/2)}, 0], turn: 24 deg), count: {2*Z}) }}')
    p.raw(f'lacing{i} = cut(lacing{i}_plan, depth: {n(4)}{", down: true" if False else ""})' if i else f'lacing{i} = cut(lacing{i}_plan, depth: {n(4)}, from: {n(-4)})')
p.sector(False); use('winding')

p = Part('pma_housing', 'Alternator housing with cooling jacket', 'al', color='#aab4ba')
jo, ji = p.param('jacket_od', PM['jacket_od'], 'Jacket outside diameter'), p.param('jacket_id', PM['stator_od'], 'Stator seat')
chan = ' - '.join(f'rect({n(7)}, {n(4)}, center: {pt((s0+8+i*(Ls-16)/12, (rj0+rj1)/2))}, corner: {n(1)})' for i in range(13))
p.rev('jacket', f'wall = polygon([[{n(2.5)}, jacket_id / 2], [{n(265.5)}, jacket_id / 2], [{n(265.5)}, {n(97)}], [{n(259)}, {n(97)}], [{n(259)}, jacket_od / 2], [{n(9)}, jacket_od / 2], [{n(9)}, {n(95)}], [{n(2.5)}, {n(95)}]])\n    outline = wall - ' + chan, note='Jacket with coolant channels around the stator')
for i, x in enumerate((52, 66, 222, ST['PMA_A'])): p.ext(f'oil_port{i}', f'xy({n(-89.95)})', f'circle(d: {n(13)}, center: {pt((x, 0))})', 14, note='Oil ports, all under the bottom inlet plate; drillings to the end bell galleries are not drawn' if not i else None)
for i, (x, f) in enumerate(((62, 126), (225, 342))): radial(p, f'coolant_port{i}', x, f, 78, 11.95, None, shape=f'slot(from: {pt((-8, 0))}, to: {pt((8, 0))}, width: {n(20)})')
p.rev('bore_trim', ring(9.1, 258.9, 0, rj0+.0), cut=True)
p.sector(); use('pma_housing')
p = Part('pma_end_bells', 'Alternator end bells', 'al', color='#b7bec2')
# Revision 4.2: soft squirrel cage with squeeze-film damper at each alternator bearing (bearings.pma_support); u = mm from the bearing centre, away from the stator
rb, rbw = 69.6/2, 75.6/2; ENDS = (('f', 'Front', ST['PMA_F'], -1), ('a', 'Rear', ST['PMA_A'], 1)); PLT = (10.5, 250.5)
for i, (_, _, xb, d) in enumerate(ENDS):
    q = lambda u: xb + d*u; x0, x1 = PLT[i], PLT[i]+5; xi, xo = (x1, x0) if d < 0 else (x0, x1)      # inner and outer plate face
    p.rev(f'bell{i}', [(q(-11), rb), (xo, rb), (xo, rj0), (xi, rj0), (xi, rbw+2), (xi-d*2, rbw), (q(-11), rbw)], note='Damper support and end plate, clear of the end windings')
p.rev('rear_seat', ring(255.4, 257.5, rb, 47.3), note='Seat for the rear cage flange')
p.ext('vents', 'yz', f'outline = spin(circle(d: {n(15)}, center: [{n(55)}, 0]), count: 12)', None, cut=True, note='Lightening holes')
p.ext('cage_screw_holes', 'yz', f'outline = spin(circle(d: {n(4)}, center: [{n(41)}, 0]), count: 8)', None, cut=True)
for i, (_, _, xb, d) in enumerate(ENDS): radial(p, f'damper_feed{i}', xb-d*7.75, 270, 30, 12, 3, cut=True)
p.note('Damper oil feed holes; the drillings from the galleries to them are not drawn')
p.rev('cover', [(2.5, 24), (6, 24), (6, 32), (4.5, 32), (4.5, 48), (6, 48), (6, rj0), (2.5, rj0)], note='Front cover, recessed inside to clear the cage flange')
p.sector(); use('pma_end_bells')
p = Part('oil_galleries', 'End bell oil galleries', 'al', color='#8fa04a')
for i, (x0, w, L) in enumerate(((6.05, 4.4, (12, -12)), (255.55, 5, (12, -12)))):
    for j, (y, b) in enumerate(zip(L, (10, 16))): p.ext(f'gallery{i}{j}', f'yz({n(x0)})', f'rect({n(b)}, {n(23)}, center: {pt((y, -59.5))}, corner: {n(2)})', w, note='Flat oil passage from the housing to radius 48; it continues as a drilling in the end bell, not drawn')
use('oil_galleries')
p = Part('pma_damper_sleeves', 'Alternator damper sleeves', 'st', 'machine then grind', color='#a8b0b6')
for i, (_, nm, xb, d) in enumerate(ENDS):
    p.rev(f'sleeve{i}', ring(*sorted((xb-d*11, xb+d*7)), 66.52/2, rb), note=f'{nm} sleeve, shrink fit in the end bell; 0.06 mm oil film to the cage')
for i, (_, _, xb, d) in enumerate(ENDS): radial(p, f'feed{i}', xb-d*7.75, 270, 30, 12, 1.5, cut=True)
p.sector(); use('pma_damper_sleeves')
def screwcut(p, tag, x, d, us, cut=False):
    """countersunk M4 at radius 41: half profile turned about its own axis, then eight copies"""
    q = lambda u: x + d*u; P = [(q(us), 41), (q(25), 41), (q(25), 45), (q(23), 43), (q(us), 43)]
    p.raw(f'sketch {tag}_plan on xy {{ outline = {poly(P)} }}'); p.raw(f'{tag} = {"cut" if cut else "revolve"}({tag}_plan, axis: x, at: {n(41)})'); p.raw(f'{tag}s = spin({tag}, count: 8, about: x)')
for tag, nm, xb, d in ENDS:
    q = lambda u: xb + d*u; p = Part(f'pma_cage_{tag}', f'{nm} alternator squirrel cage', 'st', color='#c9a94a')
    p.rev('cage', [(q(-14), 32), (q(-9.5), 32), (q(-9.5), 31), (q(7), 31), (q(7), 28.5), (q(8.5), 28.5), (q(8.5), 31), (q(25), 31), (q(25), 47), (q(21.5), 47), (q(21.5), 32.6), (q(7), 32.6), (q(7), 33.2), (q(-7), 33.2), (q(-7), 32.2), (q(-8.5), 32.2), (q(-8.5), 33.2), (q(-11), 33.2), (q(-11), 32.9), (q(-14), 32.9)], note='Bearing seat with race shoulder, damper land with feed groove, spring bars and flange')
    p.raw(f'sketch slot_plan on xy({n(28)}) {{ outline = rect({n(13)}, {n(2*pi*31.8/16-2.3)}, center: [{n(q(15))}, 0], corner: {n(1)}) }}'); p.raw(f'slot_cut = cut(slot_plan, depth: {n(9)}, from: {n(-9)})')
    p.raw('slots_all = spin(slot_cut, count: 16, about: x)'); p.note('16 spring bars, 2.3 wide and 1.6 thick'); screwcut(p, 'seat', xb, d, 20, True)
    p.sector(); use(f'pma_cage_{tag}')
p = Part('pma_cage_bolts', 'Alternator cage screws, M4 countersunk', 'ss', bought=True)
for i, (_, _, xb, d) in enumerate(ENDS): screwcut(p, f'screw{i}', xb, d, 16.6 if i == 0 else 15)
p.sector(False); use('pma_cage_bolts')
p = Part('pma_ring_nuts', 'Alternator bearing ring nuts, M64 x 0.75', 'st', color='#5d666d')
for i, (_, _, xb, d) in enumerate(ENDS):
    a0, a1 = sorted((xb-d*13.5, xb-d*9.5)); p.rev(f'nut{i}', ring(a0, a1, 26, 32)); s_a = min(xb-d*13.5, xb-d*12)
    p.ext(f'spanner{i}', f'yz({n(s_a)})', f'outline = spin(rect({n(5)}, {n(5)}, center: [{n(27)}, 0]), count: 4)', 1.5, f', from: {n(-1.5)}', cut=True)
p.sector(); use('pma_ring_nuts')
p = Part('pma_wave_spring', 'Alternator front bearing wave spring', 'ss', bought=True, color='#c98f5a'); p.note('rough: crest to crest wave spring drawn as two rings with crests between them; 150 N on the outer race')
p.rev('ring0', ring(39, 39.6, 28, 30.9)); p.rev('ring1', ring(40.9, 41.5, 28, 30.9))
p.ext('crests', f'yz({n(39.5)})', f'outline = spin(rect({n(2.4)}, {n(4)}, center: [{n(29.4)}, 0]), count: 9)', 1.5); p.sector(); use('pma_wave_spring')
p = Part('pma_spacer', 'Alternator rear bearing spacer', 'st'); p.rev('ring_', ring(ST['PMA_A']-9.5, ST['PMA_A']-7, 28, 30.95)); p.sector(); use('pma_spacer')
p = Part('pma_bolts', 'Alternator cover bolts', 'ss', bought=True); p.bolts(2.5, 88.5, 16, 5, 4.5, -1); use('pma_bolts')

# ================================================================ BEARINGS, SEALS
def bearing(tag, x, d, D_, wd, nb, rot):
    pr = (d+D_)/4; bd = (D_-d)/2*.56
    p = Part(f'{tag}_inner', 'Bearing inner race', 'brg', 'turn then heat_treat then grind', bought=True)
    p.rev('race', f'ring_shape = {poly(ring(x-wd/2, x+wd/2, d/2, pr-bd*.18))}\n    outline = ring_shape - circle(d: {n(bd*1.04)}, center: {pt((x, pr))})'); use(f'{tag}_inner', on=rot)
    p = Part(f'{tag}_balls', 'Ceramic ball set', 'cer', bought=True)
    p.raw(f'sketch ball_plan on xy {{ half = path({pt((x-bd/2, pr))}, arc({pt((x+bd/2, pr))}, through: {pt((x, pr+bd/2))})) }}')
    p.raw(f'ball_axis = revolve(ball_plan, axis: x, at: {n(pr)})')
    p.raw(f'balls = spin(ball_axis, count: {nb}, about: x)'); use(f'{tag}_balls', on=rot)
    p = Part(f'{tag}_cage', 'Bearing ball cage', 'cage', 'turn then drill', bought=True)
    p.rev('ring', ring(x-wd*.4, x+wd*.4, pr-bd*.12, pr+bd*.12), note='One pocket per ball')
    p.raw(f'sketch pocket_plan on xz {{ outline = circle(d: {n(bd*1.06)}, center: {pt((x, 0))}) }}'); p.raw(f'pocket = cut(pocket_plan, depth: {n(D_)})'); p.raw(f'pockets = spin(pocket, count: {nb}, about: x)')
    use(f'{tag}_cage', on=rot)
    p = Part(f'{tag}_outer', 'Bearing outer race', 'brg', 'turn then heat_treat then grind', bought=True)
    p.rev('race', f'ring_shape = {poly(ring(x-wd/2, x+wd/2, pr+bd*.18, D_/2))}\n    outline = ring_shape - circle(d: {n(bd*1.04)}, center: {pt((x, pr))})'); p.sector(); use(f'{tag}_outer')
PB = 35 if R4 else PM['shaft_od']     # Revision 4.1: standard 35 x 62 x 14 bearings
bearing('pma_brg_f', ST['PMA_F'], PB, PM['bearing_od'], 14, 11, 'pma'); bearing('pma_brg_a', ST['PMA_A'], PB, PM['bearing_od'], 14, 11, 'pma')
BR = D['bearing']; bearing('core_brg_f', ST['core_F'], BR['bore'], BR['od'], BR['width'], 11, 'core'); bearing('core_brg_a', ST['core_A'], BR['bore'], BR['od'], BR['width'], 11, 'core')
CL = D['clear']; rsb, rbo, hb_ = BR['bore']/2+CL['bearing_seals'], BR['od']/2, BR['width']/2
# inlet walls into the impeller eye (inlet_duct_TG200_mm: hub_curve and contraction_ring)
def bez(P, m=40):
    o = []
    for i in range(m+1): t = i/m; w = ((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3); o.append((sum(a*q[0] for a, q in zip(w, P)), sum(a*q[1] for a, q in zip(w, P))))
    return o
WALLC = bez([(273, 165), (363, 165), (354, 67), (394, 67)]); HUBB = bez([(340, 57.8), (355, 57.8), (364, 22), (394, 22)])
HUBL = [(273.5+66.5*i/24, 57.8+22.1*(1+cos(pi*i/24))) for i in range(25)]
def at(C, x):
    for (xa, ra), (xb_, rb_) in zip(C, C[1:]):
        if xa <= x <= xb_: return ra+(rb_-ra)*(x-xa)/(xb_-xa)
cut_ = lambda C, xa, xb_, o=0: [(xa, at(C, xa)+o)]+[(x, r+o) for x, r in C if xa+.3 < x < xb_-.3]+[(xb_, at(C, xb_)+o)]
p = Part('seals', 'Bearing compartment seals', 'st', 'turn', color='#7b6f62')
xF, xA = ST['core_F'], ST['core_A']
for i, (x0, x1, gr) in enumerate([(327, xF-hb_-6, (-3.6, -1.2, 1.2, 3.6)), (xF+hb_+3.5, 369.4, (-2.4, 0, 2.4)), (xA-26, xA-14, (-4, -1.3, 1.3, 4))]):
    xb = (x0+x1)/2
    p.rev(f'seal{i}', f'body = {poly(ring(x0, x1, rsb, rbo-1.5))}\n    grooves = repeat(rect({n(1.4)}, {n(4)}), at: [' + ', '.join(pt((xb+q, rsb)) for q in gr) + '])\n    outline = body - grooves')
p.sector(); use('seals')
p = Part('rear_cover', 'Closed rear bearing cover', 'st', 'turn', color='#8a8f86')
p.rev('cover', [(886, 0), (890.05, 0), (890.05, 0.01), (892, 0.01), (892, 37.5), (890.05, 37.5), (890.05, rbo-.05), (886, rbo-.05)], note='Bolted cover in place of the aft labyrinth; leaves room for rotor movement behind the wide lock nut')
p.sector(); use('rear_cover')
p = Part('bearing_nuts', 'Bearing lock nuts and key washers', 'st', bought=True, color='#5d666d')
rs2 = BR['bore']/2
for tag, x0, x1, x2 in (('front', xF-hb_, xF-hb_-1.2, xF-hb_-5.2), ('aft', xA+hb_, xA+hb_+1.2, xA+hb_+9.2)):
    lo_, hi_x = min(x0, x1), max(x0, x1); p.rev(f'{tag}_washer', ring(lo_, hi_x, rs2, rs2+5.2), note='Key washer')
    lo_, hi_x = min(x1, x2), max(x1, x2); p.rev(f'{tag}_nut', ring(lo_, hi_x, rs2, rs2+6)); p.ext(f'{tag}_slots', f'yz({n(lo_-.5)})', f'outline = spin(rect({n(4)}, {n(4)}, center: [{n(rs2+6.5)}, 0]), count: {6 if tag == "aft" else 4})', hi_x-lo_+1, f', from: {n(-(hi_x-lo_+1))}', cut=True, note='Spanner slots; the six on the aft nut are read by three speed probes')
use('bearing_nuts', on='core')
def cage(tag, title, x, d):
    """squirrel cage: bearing land, 16 (front) or 15 (aft) spring bars and a bolted flange on side d"""
    p = Part(tag, title, 'st', color='#c9a94a'); q = lambda u: x + d*u
    p.rev('cage', [(q(-8), rbo), (q(28), rbo), (q(28), 47), (q(24), 47), (q(24), rbo+2.2), (q(7.5), rbo+2.2), (q(7), rbo+3.5), (q(-8), rbo+3.5)], note='Bearing land, spring section and flange')
    nb_, bw = (15, 3.5) if d > 0 else (16, 3.4); sw = 2*pi*(rbo+1.1)/nb_ - bw; sh_ = f'rect({n(16.5)}, {n(sw)}, corner: {n(3)})'
    radial(p, 'slot_cut', q(15.75), 6 if d > 0 else 0, rbo-3, 9, None, cut=True, shape=sh_)   # aft: 15 slots from clock 6, so three centre on the rear speed probes
    p.raw(f'slots_all = spin(slot_cut, count: {15 if d > 0 else 16}, about: x)')
    p.ext('flange_holes', 'yz', f'outline = spin(circle(d: {n(4.5)}, center: [{n(42)}, 0]), count: 10)', None, cut=True)
    p.sector(); use(tag)
cage('cage_f', 'Front squirrel cage', ST['core_F'], -1); cage('cage_a', 'Aft squirrel cage', ST['core_A'], 1)
def ringheads(p, tag, x, r, count, across, h, d, skip):
    at = ', '.join(pt((r*cos(2*pi*i/count), r*sin(2*pi*i/count))) for i in range(count) if a.closed or not skip or not C0-4 < 360*i/count < C1+4)
    p.raw(f'sketch {tag}_plan on yz({n(x)}) {{ outline = repeat(ngon(6, across: {n(across)}), at: [{at}]) }}'); p.raw(f'{tag} = extrude({tag}_plan, {n(h)}{"" if d > 0 else ", down: true"})')
p = Part('cage_bolts', 'Squirrel cage bolts', 'ss', bought=True)
ringheads(p, 'front_heads', ST['core_F']-28, 42, 10, 6.6, 1.8, -1, True); ringheads(p, 'aft_heads', ST['core_A']+28, 42, 10, 6.6, 2.6, 1, True); use('cage_bolts')
p = Part('core_carrier_f', 'Front damper housing', 'st', color='#9aa3aa')
def carrier(p, x, o, d, nose=27, front=False):
    q = lambda u: x + d*u; L = [(q(24), 37), (q(9.5), 37), (q(9), rbo+3.65), (q(2.5), rbo+3.65), (q(2.5), rbo+5.6), (q(-2.5), rbo+5.6), (q(-2.5), rbo+3.65), (q(-9), rbo+3.65), (q(-13.5), rbo-1.2), (q(-nose), rbo-1.2), (q(-nose), rbo+3), (q(-18), o), (q(18), o), (q(24), o-3)]
    if front: XE = 348.4; L = L[:9]+[(367, rbo-1.2)]+cut_(HUBB, XE, 367)[::-1]+[(XE, o)]+L[12:]
    p.rev('carrier', L, note='Squeeze film land with a central oil groove, and seal seat')
carrier(p, ST['core_F'], 53, -1, 18.6, True); p.sector(); use('core_carrier_f')

# ================================================================ DRIVE
p = Part('coupling', 'Flexible coupling', 'st', 'turn', color='#6f8fa6')
p.rev('hub_front', [(263, PM['shaft_od']/2), (292, PM['shaft_od']/2), (292, 24), (284, 24), (281, 42), (276, 42), (276, 27), (263, 27)], note='Hub on the alternator shaft')
if R4: p.rev('magnet_seat', ring(262.9, 269, 21, 28), cut=True, note='Seat for the rotor angle magnet ring')
p.rev('disc_pack', [(281, 30), (285, 30), (285, 38), (309, 38), (309, 30), (313, 30), (313, 42), (281, 42)], note='rough: thin flexing discs and spacer drawn as one body')
p.rev('hub_core', [(302, D['front']['od']/2+.05), (324, D['front']['od']/2+.05), (324, 27), (318, 27), (318, 42), (313, 42), (310, 24), (300, 24)], note='Hub on the core shaft')
p.ext('coupling_windows', 'yz', f'outline = spin(circle(d: {n(4.3)}, center: [{n(34)}, 0]), count: 8)', None, cut=True, note='Bolt holes')
p.ext('speed_teeth', f'yz({n(313.4)})', f'outline = spin(rect({n(4)}, {n(12)}, center: [{n(42.4)}, 0]), count: 6)', 5, f', from: {n(-5)}', cut=True, note='Six teeth for the front speed probes, on the core half')
use('coupling', on='pma')
if R4:
    p = Part('angle_ring_rim', 'Rotor angle magnet ring, rim', 'ni', color='#c2a06e'); p.note('Concept only: non-magnetic rim, 1 mm outside the magnets and 1 mm on each side')
    p.rev('rim', [(263, 21), (269, 21), (269, 27), (263, 27)]); p.rev('magnet_room', ring(264, 268, 22, 26), cut=True); use('angle_ring_rim', on='pma')
    p = Part('angle_magnets', 'Rotor angle magnets, four poles', 'sm', bought=True, color='#3f4a57'); p.note('Concept only: in line with the poles of the alternator rotor')
    p.rev('ring_', ring(264, 268, 22, 26)); p.ext('pole_gaps', f'yz({n(263.5)})', f'outline = rect({n(60)}, {n(.6)}) + rect({n(.6)}, {n(60)})', 5, f', from: {n(-5)}', cut=True); use('angle_magnets', on='pma')
p = Part('coupling_bolts', 'Coupling bolts', 'ss', bought=True)
at_ = ', '.join(pt((34*cos(pi*i/4), 34*sin(pi*i/4))) for i in range(8))
p.raw(f'sketch shank_plan on yz({n(275.5)}) {{ outline = repeat(circle(d: {n(4)}), at: [{at_}]) }}'); p.raw(f'shanks = extrude(shank_plan, {n(43)})')
ringheads(p, 'heads', 276, 34, 8, 6.4, 3, -1, False); ringheads(p, 'nuts', 318, 34, 8, 6.4, 2, 1, False); use('coupling_bolts', on='pma')

F_, TN = D['front'], D['tunnel']
p = Part('core_shaft', 'Front shaft', 'st', 'turn then grind')
p.param('shaft_d', F_['od'], 'Shaft diameter'); p.param('bore_d', F_['id'], 'Shaft bore')
p.rev('shaft', [(F_['x'][0], 'bore_d / 2'), (F_['x'][1], 'bore_d / 2'), (F_['x'][1], 'shaft_d / 2'), (xF+hb_+3, 'shaft_d / 2'), (xF+hb_+3, F_['od']/2+3), (xF+hb_, F_['od']/2+3), (xF+hb_, 'shaft_d / 2'), (F_['x'][0], 'shaft_d / 2')], note='Hollow shaft with the shoulder that locates the front bearing')
use('core_shaft', on='core')
p = Part('tunnel_shaft', 'Tunnel shaft', 'st', 'turn then grind', color='#8296a8')
p.param('tunnel_od', TN['od'], 'Tunnel outside diameter'); p.param('tunnel_id', TN['id'], 'Tunnel bore')
t0, t1 = TN['x']; f0 = TN['flange_x'][0]; fr = TN['flange_od']/2
p.rev('tunnel', [(t0, 'tunnel_id / 2'), (t1, 'tunnel_id / 2'), (t1, fr), (f0, fr), (f0, TN['od']/2+1.5), (f0-1.5, 'tunnel_od / 2'), (t0, 'tunnel_od / 2')], note='Stiff hollow shaft from impeller to turbine')
wb = TN['bolt_web']; p.rev('bolt_web', [(wb['x'][0], wb['hole_dia']/2), (wb['x'][1], wb['hole_dia']/2), (wb['x'][1], TN['id']/2+.5), (wb['x'][0], TN['id']/2+.5)], note='Seat for the aft stretch bolt')
rpc = D['flange_pcd']/2
p.ext('flange_holes', f'yz({n(f0-1)})', f'outline = spin(circle(d: {n(5.2)}, center: [{n(rpc)}, 0]), count: 12)', 8, f', from: {n(-8)}', cut=True, note='Holes for the drum bolts')
use('tunnel_shaft', on='core')
p = Part('flange_bolts', 'Drum flange bolts', 'ss', bought=True)
L_ = ', '.join(pt((rpc*cos(rad(30*i)), rpc*sin(rad(30*i)))) for i in range(12))
p.raw(f'sketch heads_plan on yz({n(f0)}) {{ outline = repeat(ngon(6, across: {n(8)}), at: [{L_}]) }}'); p.raw(f'heads = extrude(heads_plan, {n(4)}, down: true)')
p.raw(f'sketch shanks_plan on yz({n(f0-1)}) {{ outline = repeat(circle(d: {n(5)}), at: [{L_}]) }}'); p.raw(f'shanks = extrude(shanks_plan, {n(t1+10-f0+1)})')
p.raw(f'sketch nuts_plan on yz({n(t1+6)}) {{ outline = repeat(ngon(6, across: {n(8)}), at: [{L_}]) }}'); p.raw(f'nuts = extrude(nuts_plan, {n(3.5)})'); use('flange_bolts', on='core')
p = Part('stretch_bolts', 'Rotor stretch bolts', 'st', bought=True, color='#5d666d')
xf_, IPr = F_['x'][0], D['impeller']['profile']; rh_ = IPr[1][1]-.05
p.rev('front_bolt', [(xf_-8, 0), (xf_-8, 13), (xf_, 13), (xf_, rh_), (IPr[0][0]-.5, rh_), (IPr[0][0]-.5, 0)], note='Clamps the front shaft to the impeller, nut on the shaft front face')
xi, xw_ = IPr[-1][0]+.5, wb['x'][1]
p.rev('rear_bolt', [(xi, 0), (xi, rh_), (xw_, rh_), (xw_, 13), (xw_+10, 13), (xw_+10, 0)], note='Clamps the tunnel shaft to the impeller, head on the web')
use('stretch_bolts', on='core')

# ================================================================ COMPRESSOR
ro, re, rh = CO['od']/2, CO['eye']/2, CO['hub']/2; b = CO['exit_width']
IP = D['impeller']; xe, xb = IP['exit']; xh = IP['eye_x']; XS = xh; LH, LS = xb-xh, xe-xh
HUB = lambda t: (xh+LH*sin(t*pi/2), ro-(ro-rh)*cos(t*pi/2)); SHR = lambda t: (XS+LS*sin(t*pi/2), ro-(ro-re)*cos(t*pi/2))
p = Part('impeller', 'Compressor impeller', 'ti64')
p.rev('hub', IP['profile'], note='Solid web body from the revision 2 half section')
rl = IP['land']; p.rev('seal_land', ring(459.5, 465.2, rl-2.5, rl), note='rough: seal land on the back face; revision 2 gives its radius only')
p.ext('teeth_f', f'yz({n(IP["profile"][3][0])})', f'outline = spin(rect({n(14)}, {n(1.5)}, center: [{n(14.5)}, 0]), count: 24)', 1.2, cut=True, note='Face teeth, drawn as grooves') if False else None
def impeller_blade(m0, off):
    M, SP = 25, 5; sections = []
    lines = []
    for j in range(SP):
        h = j/(SP-1); hh = -.03 + 1.03*h
        path = [tuple(HUB(t)[q]*(1-hh)+SHR(t)[q]*hh for q in (0, 1)) for t in [i/120 for i in range(121)]]
        Lm = [0]
        for i in range(120): Lm.append(Lm[-1] + sqrt((path[i+1][0]-path[i][0])**2+(path[i+1][1]-path[i][1])**2))
        b1 = deg(atan(w*path[0][1]/(CO['eye_cm']*1000)))
        be = lambda m: b1 + (CO['backsweep_deg']-b1)*(1-(1-m)**1.25)
        phi = [0]
        for i in range(120):
            m = (Lm[i]+Lm[i+1])/2/Lm[-1]; phi.append(phi[-1] - tan(rad(be(m)))*(Lm[i+1]-Lm[i])/((path[i][1]+path[i+1][1])/2))
        phi = [q-phi[-1] for q in phi]
        up, lo = [], []
        for i in range(M):
            u = i/(M-1); m = m0 + (.993-m0)*u; k = min(range(121), key=lambda q: abs(Lm[q]/Lm[-1]-m)); x, r = path[k]
            t = (2.6-1.5*h)*(min(1, .35+3*u)) ; ht = t/2/cos(rad(be(m)))/r
            for lst, sg in ((up, 1), (lo, -1)):
                f = phi[k]+off+sg*ht+pi/2; lst.append((x, r*cos(f), r*sin(f)))
        sections.append((up, lo))
    U = [q[0] for q in sections]; V = [q[1] for q in sections]
    return [U, V, [[c[0] for c in U], [c[0] for c in V]], [[c[-1] for c in U], [c[-1] for c in V]], [U[0], V[0]], [U[-1], V[-1]]]
sew6(p, 'main_blade', impeller_blade(.025, 0), f'{CO["mains"]} full blades, {CO["backsweep_deg"]} degrees backsweep')
p.raw(f'main_blades = spin(main_blade, count: {CO["mains"]}, about: x)')
sew6(p, 'splitter_blade', impeller_blade(.38, pi/CO['mains']), f'{CO["splitters"]} splitter blades')
p.raw(f'splitter_blades = spin(splitter_blade, count: {CO["splitters"]}, about: x)')
use('impeller', on='core')

rd = CO['diffuser_od']/2; dw = b*CO['diffuser_width_ratio']; ri_b = rd-12.1; xf = xb+.6-dw
p = Part('inlet_case', 'Inlet case with bearing struts', 'al26', 'forge then machine')
p.note('Machined from a 2618-T61 aluminium forging')
p.rev('barrel', [(311, 159.8), (372, 159.8), (372, 181), (366, 181), (366, 162), (311, 162)], note='Inlet barrel; the titanium inlet shell passes outside it and bolts through its flange')
_J = json.loads(Path(a.systems).read_text()); CSC = (_J.get('structural_cone_joint') or next(v['structural_cone_joint'] for v in _J.values() if isinstance(v, dict) and 'structural_cone_joint' in v))['clock']; BIG = a.scale > 1.2
CSX, CSD, CSW, CSH = (317.2, 5.66, (11.3, 1.1), (9.2, 2.9)) if BIG else (319.5, 5, (10, .5), (8.5, 2.4))   # M8 on TG400, M5 on TG200, drawn in TG200 scale
p.rev('hub_ring', [(310.5, 53), (348.35, 53)]+cut_(HUBB, 340, 348.35)[::-1]+[(339.95, 57), (310.5, 57)], note='Seat for the front bearing carrier, with a spigot for the structural cone; its rear part is the inner air wall')
h_ = [(311, 9), (318, 9), (330, 7.35), (345, 3.4), (354.6, .7)]   # half profile: tail of the service plate
radial(p, 'strut', 351.5, 270, 55, 106, None, shape=poly([(x-351.5, y) for x, y in h_]+[(x-351.5, -y) for x, y in h_[::-1]]))
p.raw('struts = spin(strut, count: 5, about: x)')
p.note('Five identical struts, x 311 to 355 and 18 thick at the front. Bottom strut: oil drain, oil feed and seal air drilled one behind the other, slanting aft to the bearing at the hub end (slant not drawn). Strut at 342 degrees: oval bearing vent')
p.ext('oil_manifold', f'xy({n(-168)})', f'rect({n(34)}, {n(58)}, center: {pt((333.5, -8))}, corner: {n(4)})', 7.5, note='Manifold block for the three pipes')
for i, (x, d) in enumerate(((325.5, 6.2), (333, 8.2), (342, 4.6))): radial(p, f'service_hole{i}', x, 270, 58, 102, d, cut=True)
for i, f in enumerate((105, 310)): radial(p, f't1_hole{i}', 330, f, 155, 12, 6.2, cut=True)
for i, f in enumerate(PROBES): radial(p, f'probe_hole{i}', 315.5, f, 45, 15, 8.6, cut=True)
for i, f in enumerate(CSC): radial(p, f'screw_hole{i}', CSX, f, 45, 15, CSD+.06, cut=True)
[radial(p, f'p2_hole{i}', 322, f, 155, 12, 4.2, cut=True) for i, f in enumerate((160, 255))]; radial(p, 'vent_boss', 330, 342, 158, 5, 20); radial(p, 'vent_hole', 330, 342, 58, 110, None, cut=True, shape=f'slot(from: {pt((-3.25, 0))}, to: {pt((3.25, 0))}, width: {n(7.5)})')
p.sector(); use('inlet_case')
p = Part('structural_cone', 'Structural cone, alternator to core', 'al', 'cast then machine', color='#a9b9c6')
rk = D['cone']['radius'][0]; tk = D['cone']['thickness']
p.rev('cone', [(265.5, 82.5), (265.5, rk), (270.5, rk), (270.5, 88.5), (321, 60), (328, 60), (328, 57.02), (307.5, 57.02), (307.5, 62.8), (270.5, 82.5)], note='Bolted joint that carries the alternator from the core')
for i, f in enumerate((54, 126, 198, 270, 342)): radial(p, f'root_slot{i}', 325, f, 45, 45, None, cut=True, shape=f'rect({n(30)}, {n(20)})')
for i, f in enumerate(CSC): radial(p, f'spot{i}', CSX, f, 59.9, 15, CSW[0]+.6, cut=True); radial(p, f'screw_hole{i}', CSX, f, 50, 15, CSD+.06, cut=True)
for i in range(6): radial(p, f'window{i}', 294, 30+60*i, 60, 40, 22, cut=True)
for i, f in enumerate(PROBES): radial(p, f'probe_hole{i}', 315.5, f, 50, 50, 8.6, cut=True)
p.sector(); use('structural_cone')
p = Part('cone_bolts', 'Structural cone bolts', 'ss', bought=True)
at_ = ', '.join(pt((93*cos(rad(22.5*i+11.25)), 93*sin(rad(22.5*i+11.25)))) for i in range(16) if shown(22.5*i+11.25))
p.raw(f'sketch flange_heads_plan on yz({n(270.5)}) {{ outline = repeat(ngon(6, across: {n(7)}), at: [{at_}]) }}'); p.raw(f'flange_heads = extrude(flange_heads_plan, {n(3)})')
for i, f in enumerate(CSC):
    if shown(f): radial(p, f'hub_screw{i}', CSX, f, 47.6, 12.35, CSD); radial(p, f'hub_washer{i}', CSX, f, 59.92, CSW[1], CSW[0]); radial(p, f'hub_head{i}', CSX, f, 59.92+CSW[1]-.01, CSH[1], CSH[0])
use('cone_bolts')
p = Part('cone_nut_plates', 'Nut plates for the cone screws', 'st', 'machine', color='#6d767d'); p.note('Steel, inside the hub ring, between the toothed wheel and the damper housing')
for i, f in enumerate(CSC):
    if shown(f): radial(p, f'plate{i}', 319.5, f, 47.6, 7, None, shape=f'rect({n(13)}, {n(12)}, corner: {n(1)})')
p.rev('outer_trim', [(305, 52.97), (335, 52.97), (335, 70), (305, 70)], cut=True)
for i, f in enumerate(CSC):
    if shown(f): radial(p, f'hole{i}', CSX, f, 40, 20, CSD+.06, cut=True)
for i, f in enumerate(PROBES): radial(p, f'probe_gap{i}', 315.5, f, 40, 20, 8.8, cut=True)
use('cone_nut_plates')
p = Part('centrebody', 'Centrebody fairing', 'al', 'spin', color='#d3d6d8')
p.rev('rear_cone', cut_(HUBB, 367.05, 392.6)+[(392.6, 20.9)]+[(x, r-1.3) for x, r in HUBB if 371 < x < 392][::-1]+[(370, 29.6), (367.05, 29.6)], note='Leads the flow into the impeller eye')
p.sector(); use('centrebody')
p = Part('shroud', 'Impeller shroud and bellmouth', 'ti')
gap = CL['impeller_shroud']; NS = 48; inner = [(SHR(i/NS)[0]-gap*sin(i/NS*pi/2), SHR(i/NS)[1]+gap*cos(i/NS*pi/2)) for i in range(NS+1)]
x0s = inner[0][0]
lip = [(376, 159.7), (372, 159.7)]+[q for q in cut_(WALLC, 372, 394) if q[0] < inner[0][0]-.8]
BL = D['blade_ring']; TRN = D['turn']; rc0, rc1 = TRN['case_id']/2, TRN['case_od']/2
C_ = lip[2:] + inner[::4]; off = []
for i in range(1, len(C_)-1):   # outer face, 3.5 mm behind the gas face, 4.0 along the lining
    (ax, ar), (bx, br_) = C_[i-1], C_[i+1]; L__ = sqrt((bx-ax)**2+(br_-ar)**2)
    if min(abs(C_[i][0]-x0s), 9) < 2.5: continue
    tk_ = 4 if C_[i] in inner or C_[i][0] > 386 else 3.5; off.append((C_[i][0]-(br_-ar)/L__*tk_, C_[i][1]+(bx-ax)/L__*tk_))
off = [q for q in off if q[1] < 112 and q[0] < xf-4.5]
back = off + [(xf-4, 113), (xf-4, rd-1), (xf-2.5, rd+6), (xf+2, rc0)]
xv0 = TRN['vane_x'][0]
diff = [(xf, ro+1.2), (xf, rd-3), (xf+1.2, rd+3.5), (xf+4.5, rd+8.5), (xf+9.5, rc0-1.2), (xv0-1.5, rc0-.5), (xv0-1.5, rc0)]
LIN = inner[1:-1]; REC = []   # recess floor, 1.0 mm behind the gas face
for i, (ax, ar) in enumerate(LIN):
    (b0, b1), (c0_, c1_) = inner[i], inner[i+2]; L__ = sqrt((c0_-b0)**2+(c1_-b1)**2); REC.append((ax-(c1_-b1)/L__, ar+(c0_-b0)/L__))
LIN = LIN + [(xf, ro), (xf, ro+1.2)]; REC = REC + [(xf-1, ro), (xf-1, ro+1.2)]   # to just outside the impeller, so no titanium faces the blades
p.rev('shell', lip + inner[:1] + LIN[:1] + REC + diff + back[::-1] + [(376, 104)], note='Bellmouth, shroud line at the cold build clearance, front diffuser wall and turn')
p.sector(); use('shroud')
p = Part('shroud_lining', 'Impeller shroud abradable lining', 'peek', '"thermal spraying" then turn', color='#d8d3b8')
p.rev('lining', LIN + REC[::-1], note='1.0 mm sprayed lining along the blade path; the gas face and the 0.47 mm clearance are unchanged'); p.sector(); use('shroud_lining')
p = Part('diffuser', 'Diffuser back wall', 'ti', color='#b3ae9f')
xw = xb+.6; zr = rd-12.1
rg = rl+CL['impeller_backface_seal']
p.rev('wall', [(xw, ro+1.2), (xw, rd-5), (xw+1.4, rd-1.4), (xw+5, rd), (482, rd), (482, rd-2.5), (xw+8, rd-2.5), (xw+4.6, rd-5), (xw+3.5, rd-10), (xw+3.5, ro+9), (457.5, 104), (467, 104), (467, 88), (461.5, 86), (463.5, 72), (467, 72), (467, rg), (461, rg), (461, 62.5), (458.4, 77.3), (455.7, 100.5), (455.2, ro+1.2)], note='Back wall that ends at the impeller seal, so the shaft and flange pass through')
p.rev('seal_grooves', 'outline = ' + ' + '.join(f'rect({n(1)}, {n(2.4)}, center: {pt((q, rg))})' for q in (462.4, 464.2)), cut=True, note='Labyrinth grooves')
p.ext('screw_seats', f'yz({n(464)})', f'outline = spin(circle(d: {n(7.4)}, center: [{n(67.5)}, 0]), count: 12)', 9, cut=True, note='Counterbores for the inner case screws, fitted from the front')
p.sector(); use('diffuser')
p = Part('inner_case_screws', 'Inner case screws', 'ss', bought=True)
at_ = ', '.join(pt((67.5*cos(rad(30*i)), 67.5*sin(rad(30*i)))) for i in range(12) if shown(30*i))
p.raw(f'sketch heads_plan on yz({n(461.9)}) {{ outline = repeat(circle(d: {n(7)}), at: [{at_}]) }}'); p.raw(f'heads = extrude(heads_plan, {n(2.1)})'); use('inner_case_screws')
p = Part('diffuser_vanes', 'Low solidity diffuser vanes', 'ti', 'machine', color='#cbbf9c')
DV = D['diffuser_vanes']; (rv0, rv1), (av0, av1) = DV['r'], DV['a']; Nv = 9; th = 0; up, dn = [], []
for i in range(Nv):
    u = i/(Nv-1); r = rv0+(rv1-rv0)*u; al = rad(av0+(av1-av0)*u)
    if i: ra = r-(rv1-rv0)/(Nv-1)/2; th += tan(rad(av0+(av1-av0)*(u-.5/(Nv-1))))*(rv1-rv0)/(Nv-1)/ra
    h_ = .35+1.25*(1-(2*u-.8)**2/1.44 if u < .4 else 1-((u-.4)/.6)**2)
    for lst, sg in ((up, 1), (dn, -1)):
        er, et = -sin(al)*h_*sg, cos(al)*h_*sg; lst.append(((r+er)*cos(th)-et*sin(th), (r+er)*sin(th)+et*cos(th)))
p.raw(f'sketch vane_plan on yz({n(xf)}) {{ outline = spin({poly(up+dn[::-1])}, count: {DV["count"]}) }}'); p.raw(f'vanes = extrude(vane_plan, {n(xw-xf)})')
p.note('rough: vane camber and thickness; the count, radii and angles come from revision 2')
p.sector(); use('diffuser_vanes')
p = Part('deswirl_vane', 'Deswirl vane', 'ti', 'cast')
sew(p, 'vane', foil(lambda r: (45, 0, 25.4), [rd-.2, (rd+rc0)/2, rc0-.3], 42, 0, 0), 'rough: count and angles are placeholders; revision 2 sets the station and height')
p.write_frame = True
p = Part('cold_case', 'Compressor case', 'ti', 'cast then machine', color='#8f9aa0')
p.rev('case', [(372, 159.8), (376, 159.8), (376, rc0), (486, rc0), (486, 198), (482, 198), (482, rc1), (BL['x'][1], rc1), (BL['x'][1], BL['od']/2), (BL['x'][0], BL['od']/2), (BL['x'][0], rc1), (372, rc1)], note='rough: case over the shroud and diffuser; the thick band is an allowance for impeller blade fragments, not a hub burst, and is not analysed')
p.raw(f'sketch rib_plan on xy({n(rc1-.8)}) {{ outline = rect({n(BL['x'][0]-377)}, {n(3)}, center: [{n((BL['x'][0]+379)/2)}, 0]) }}'); p.raw(f'rib = extrude(rib_plan, {n(5)})'); p.raw('ribs = spin(rib, count: 24, about: x)')
radial(p, 'bleed_boss', 469, 180, 185.8, 8.2, 33); radial(p, 'bleed_hole', 469, 180, 180, 20, 18, cut=True); p.note('Welded boss so the bleed hole does not weaken the thick band')
p.sector(); use('cold_case')
p = Part('inlet_bolts', 'Inlet flange bolts', 'ss', bought=True); p.bolts(360, 174, 24, 5, 4.5, -1); use('inlet_bolts')

# ================================================================ BURNER
rso, rsi = BU['shell_od']/2, BU['shell_id']/2; lo, li = BU['liner_outer']/2, BU['liner_inner']/2; ni = BU['injectors']; xr = 482
p = Part('burner_case', 'Burner pressure case', 'ni', 'spin then weld then machine')
p.param('shell_od', BU['shell_od'], 'Shell outside diameter')
p.rev('shell', [(486, rsi), (633, rsi), (640, 126.5), (644, 126.5), (644, 141), (640.9, 141), (635.5, 'shell_od / 2'), (490, 'shell_od / 2'), (490, 198), (486, 198)], note='Pressure shell and rear cone')
def boss(p, name, x, d, z0, h, count, f0=0):
    p.raw(f'sketch {name}_plan on xy({n(z0)}) {{ outline = circle(d: {n(d)}, center: [{n(x)}, 0]) }}'); p.raw(f'{name} = extrude({name}_plan, {n(h)})')
    p.raw(f'{name}_set = spin({name}, count: {count}, about: x)')
boss(p, 'injector_boss', xr+19, 12.8, rsi+.4, 4.5, ni)
p.raw(f'sketch injector_hole_plan on xy({n(197)}) {{ outline = circle(d: {n(9)}, center: [{n(xr+19)}, 0]) }}'); p.raw(f'injector_hole = cut(injector_hole_plan, depth: {n(22)})'); p.raw(f'injector_holes = spin(injector_hole, count: {ni}, about: x)')
xig, PINS = BU['igniter_x'], [93.75+60*i for i in range(6)]
for i, f in enumerate(BU['igniter_clock']):
    if shown(f): radial(p, f'igniter_boss{i}', xig, f, rsi+.4, 6, 14); radial(p, f'igniter_hole{i}', xig, f, rsi-4, 14, 8.2, cut=True)
for i, f in enumerate(PINS):
    if shown(f): radial(p, f'pin_hole{i}', 500, f, rsi-4, 8, 5.2, cut=True)
p.sector(); use('burner_case')
p = Part('barrel_bolts', 'Burner flange bolts', 'ss', bought=True); p.bolts(490+D['fire']['t'], 192.8, 30, 5, 3.8, 1); use('barrel_bolts')
v1 = TU[0]['vane']; x1 = v1['x']-14
p = Part('liner_outer', 'Outer burner liner', 'hot', 'spin then weld then drill')
SLOTX, RT = (509, 536, 562, 592), v1['tip']/2; sl = lambda x: lo if x <= 608.5 else lo+(RT+1.2-lo)*(x-608.5)/(x1-608.5)
ribs = ' + '.join(f'rect({n(.4)}, {n(.9)}, center: {pt((498+4*i, sl(498+4*i)-.05))})' for i in range(29))
p.rev('liner', f'wall = {poly([(492, lo-1), (608, lo-1), (x1, RT), (x1, RT+1.2), (608.5, lo), (492, lo)])}\n    outline = wall + {ribs}', note='Outer liner and transition; ribs 0.4 high, pitch 4, on the cold side')
for i, x in enumerate(SLOTX): p.rev(f'skirt{i}', [(x-6, lo-.5), (x-6, lo-3.3), (x, lo-3.3), (x, lo-2.5), (x-5.2, lo-2.5), (x-5.2, lo-.5)], note='Film slots 1.5 high, skirts 6 long and 0.8 thick' if not i else None)
def lholes(p, tag, x, d, count, r, t):
    p.raw(f'sketch {tag}_plan on xy({n(r-t)}) {{ outline = circle(d: {n(d)}, center: [{n(x)}, 0]) }}'); p.raw(f'{tag} = cut({tag}_plan, depth: {n(2*t)}, from: {n(-2*t)})'); p.raw(f'{tag}_row = spin({tag}, count: {count}, about: x)')
def many(tag, z0, holes, count): p.raw(f'sketch {tag}_plan on xy({n(z0)}) {{ outline = ' + ' + '.join(f'circle(d: {n(d)}, center: {pt((x, y))})' for x, y, d in holes) + ' }'); p.raw(f'{tag} = cut({tag}_plan, depth: {n(5)}, from: {n(-5)})'); p.raw(f'{tag}_rows = spin({tag}, count: {count}, about: x)')
radial(p, 'primary', 518, 11.25, lo-3, 5, 11, cut=True); p.raw('primary_row = spin(primary, count: 16, about: x)'); p.note('Primary holes midway between the injectors, dilution holes in line with them')
many('dilution', lo-3, [(572, 0, 12.9)], 16)
for i, f in enumerate(BU['igniter_clock']): radial(p, f'igniter_gap{i}', xig, f, lo-3, 5, 9, cut=True)
p.note('480 metering holes of 1.6 mm, 120 for each slot, cut in groups of three')
many('meter', lo-1.7, [(x-3.5, (lo-.5)*sin(rad(3*k)), 1.6) for x in SLOTX for k in (-1, 0, 1)], 40)
for i, f in enumerate(PINS):
    if shown(f): radial(p, f'pin_hole{i}', 500, f, lo-4, 8, 5.2, cut=True)
p.sector(); use('liner_outer')
p = Part('liner_pins', 'Liner support pins', 'ss', 'machine', color='#e0e3e5')
for i, f in enumerate(PINS):
    if shown(f, -1): radial(p, f'pin{i}', 500, f, lo-1, rso+.5-lo+1, 5); radial(p, f'head{i}', 500, f, rso+.05, 2, 8, hexa=True)
use('liner_pins')
p = Part('igniters', 'Igniters', 'ss', bought=True, color='#d6d9db')
for i, f in enumerate(BU['igniter_clock']):
    if shown(f): radial(p, f'body{i}', xig, f, lo-2, 199.6-lo+2, 7.8); radial(p, f'hex{i}', xig, f, rsi+6.4, 5, 11, hexa=True)
use('igniters')
p = Part('liner_inner', 'Inner burner liner', 'hot', 'spin then weld then drill')
p.rev('liner', [(492, li), (608.5, li), (x1, v1['hub']/2-1.2), (x1, v1['hub']/2), (608, li+1), (492, li+1)], note='Inner liner and transition')
radial(p, 'primary', 524, 11.25, li-4, 8, 8.6, cut=True); p.raw('primary_row = spin(primary, count: 16, about: x)'); lholes(p, 'dilution', 578, 12.2, 16, li, 4)
p.sector(); use('liner_inner')
p = Part('burner_dome', 'Burner dome with swirlers', 'hot', 'cast then machine', color='#a87350')
rm = (lo+li)/2
p.rev('dome', [(489, li+1.05), (498, li+1.05), (498, li+3), (491, li+3), (491, lo-3), (498, lo-3), (498, lo-1.05), (489, lo-1.05)], note='Annular dome plate')
p.raw(f'sketch swirler_plan on yz({n(486)}) {{')
p.raw(f'  one = circle(d: {n(30)}, center: [{n(rm)}, 0]) - circle(d: {n(22)}, center: [{n(rm)}, 0])'); p.raw(f'  outline = spin(one, count: {ni}, step: {360/ni} deg)'.replace('step', 'step')); p.raw('}')
p.raw(f'swirler_rings = extrude(swirler_plan, {n(11)})')
p.raw(f'sketch swirler_bore_plan on yz {{ outline = spin(circle(d: {n(22)}, center: [{n(rm)}, 0]), count: {ni}) }}'); p.raw('swirler_bores = cut(swirler_bore_plan)')
p.raw(f'sketch swirl_vane_plan on yz({n(487)}) {{')
p.raw(f'  star = spin(rect({n(4.4)}, {n(1.1)}, center: [{n(8.9)}, 0], turn: 0 deg), count: 10) + (circle(d: {n(14)}) - circle(d: {n(11)}))'); p.raw(f'  outline = spin(move(star, by: [{n(rm)}, 0]), count: {ni})'); p.raw('}')
p.raw(f'swirl_vanes = extrude(swirl_vane_plan, {n(9)})')
p.sector(); use('burner_dome')
p = Part('injector', 'Fuel injector', 'ss', 'machine then braze')
p.raw(f'arm = tube(along: [[{n(10)}, 0, {n(200)}], [{n(10)}, 0, {n(rm+14)}], [{n(-2)}, 0, {n(rm+2)}], [{n(-2)}, 0, {n(rm)}], [{n(14)}, 0, {n(rm)}]], d: {n(7)}, bend: {n(1.5)})' if False else f'arm = tube(along: [[{n(-2)}, 0, {n(rm)}], [{n(-1)}, 0, {n(164)}], [{n(19)}, 0, {n(178.8)}], [{n(19)}, 0, {n(184)}]], d: {n(6)}, bend: {n(4)})')
p.raw(f'sketch nozzle_plan on yz({n(-6)}) {{ outline = circle(d: {n(10)}, center: [0, {n(rm)}]) }}'); p.raw(f'nozzle = extrude(nozzle_plan, {n(20)})')
p.injector = True
p.raw(f'sketch pilot_tip_plan on yz({n(13.9)}) {{ outline = circle(d: {n(3.6)}, center: [0, {n(rm)}]) }}'); p.raw(f'pilot_tip = extrude(pilot_tip_plan, {n(1.6)})')
p.raw(f'sketch pilot_bore_plan on yz({n(14.7)}) {{ outline = circle(d: {n(.2)}, center: [0, {n(rm)}]) }}'); p.raw(f'pilot_bore = cut(pilot_bore_plan, depth: {n(2)}, from: {n(-2)})'); p.note('Pilot orifice 0.20 mm in every injector; main orifices and inner passages are not drawn')
p.raw(f'sketch foot_plan on xy({n(rsi-4.1)}) {{ outline = rect({n(14)}, {n(10)}, center: [{n(19)}, 0], corner: {n(3)}) }}'); p.raw(f'foot = extrude(foot_plan, {n(4)})')
p.raw(f'sketch neck_plan on xy({n(rsi-6)}) {{ outline = circle(d: {n(7)}, center: [{n(19)}, 0]) }}'); p.raw(f'neck = extrude(neck_plan, {n(12.9)})')
p = Part('fuel_rail', 'Fuel rail', 'ss', 'bend then braze', color='#c9b458')
rr = 195.7
p.rev('rail', f'tube_section = circle(d: {n(6.6)}, center: {pt((xr+19, rr))})\n    outline = tube_section', note='Ring manifold feeding the injectors')
p.sector(); use('fuel_rail')
r_ic = 84
p = Part('inner_case', 'Inner burner case', 'ni', 'spin then weld')
hv = v1['hub']/2
p.rev('case', [(467, 104.5), (470, 104.5), (482, r_ic+1), (600, r_ic), (x1-4, hv-2.6), (651.3, hv-2.6), (651.3, hv-4.6), (x1-5, hv-4.6), (599, r_ic-2), (481, r_ic-1), (469.5, 101.5), (467, 101.5)], note='Outer wall; the aft end slides inside the first nozzle ring')
rt = BU['tunnel_r']; p.rev('front_plate', ring(467, 470, rt, 104), note='Bolts to the back of the diffuser wall')
p.rev('shaft_tunnel', ring(467, 620, rt, rt+1.8), note='Heat shield around the shaft; its bore lets the shaft flange through'); p.rev('tunnel_web', [(617, rt+.5), (620, rt+.5), (620, 78.5), (617, 79)], note='Stops at x 620 so the flange bolts can be reached')
p.sector(); use('inner_case')
p = Part('liner_seals', 'Liner piston ring seals', 'ni', 'turn', color='#d0b070')
p.rev('outer_ring', [(649.6, v1['tip']/2+1.3), (649.1, v1['tip']/2+1.3), (646.5, v1['tip']/2+6), (646.5, v1['tip']/2+8), (649.6, v1['tip']/2+8)], note='Lets the liner grow aft against the first nozzle'); p.rev('inner_ring', ring(646.6, 650.6, hv-2.5, hv-1.25))
p.sector(); use('liner_seals')

# ================================================================ TURBINE
rci, rco = D['turbine_case_id']/2, D['turbine_case_od']/2
p = Part('turbine_case', 'Turbine case', 'ni', 'forge then machine')
p.rev('case', [(644, rci), (829, rci), (829, 140), (825, 140), (825, rco), (648, rco), (648, 141), (644, 141)], note='Case over the three stages')
for i in range(5): p.rev(f'rail{i}', ring(677+28*i-2, 677+28*i+2, rco-.5, rco+2.5), note='Stiffening rail')
CT = D['contain']; c0, c1 = CT['x']; rk0 = CT['id']/2; thick = lambda x: [q[2] for q in CT['steps'] if x >= q[0]-.01][-1]
for i, q in enumerate((c0+6, 741, c1-10)): p.rev(f'ring_seat{i}', ring(q-1.5, q+1.5, rk0+thick(q)+.05, rci+.5), note='Seat for the containment ring')
p.ext('split_flange', f'xy({n(-8)})', f'outline = rect({n(166)}, {n(15)}, center: {pt((739, 137))}) + rect({n(166)}, {n(15)}, center: {pt((739, -137))})', 16, note='Flanges at the horizontal split line')
split(p, 640, 832); p.sector(); use('turbine_case')
p = Part('split_bolts', 'Turbine case split line bolts', 'ss', bought=True)
at_ = ', '.join(pt((672+i*22, sg*139.8)) for i in range(7) for sg in ((1, -1) if a.closed else (1,)))
for nm, z_, d_ in (('heads', 8, ''), ('nuts', -8, ', down: true')): p.raw(f'sketch {nm}_plan on xy({n(z_)}) {{ outline = repeat(ngon(6, across: {n(7)}), at: [{at_}]) }}'); p.raw(f'{nm} = extrude({nm}_plan, {n(3)}{d_})')
use('split_bolts')
p = Part('turbine_bolts', 'Turbine flange bolts', 'ss', bought=True); p.bolts(648, 136, 24, 4, 4, 1); use('turbine_bolts')
flow_t = []; 
for i, t in enumerate(TU): flow_t += [(t['vane']['x'], t['vane']['tip']/2, t['vane']['hub']/2), (t['blade']['x'], t['blade']['tip']/2, t['blade']['hub']/2)]
def line(x, q):
    f = flow_t
    for u, v in zip(f, f[1:]):
        if u[0] <= x <= v[0]: return u[q] + (v[q]-u[q])*(x-u[0])/(v[0]-u[0])
    return f[0][q] if x < f[0][0] else f[-1][q]
p = Part('containment_ring', 'Turbine blade ring', 'st', 'forge then turn', color='#4d5a66')
p.rev('band', [(c0, rk0), (c1, rk0)] + [q for x0, x1, h in CT['steps'][::-1] for q in ((x1, rk0+h), (x0, rk0+h))], note='rough: sized by an energy estimate for one blade, not a disc burst; needs impact analysis'); p.sector(); use('containment_ring')
prof = D['drum']['profile']
p = Part('turbine_drum', 'Welded turbine drum', 'ni', 'forge then "inertia welding" then machine', color='#9b9288')
p.rev('drum', prof, note='Three solid discs with two sealed cavities, from the revision 2 half section')
RL = D['drum']['land']; p.rev('seal_land', ring(668, 684, RL-3, RL), note='rough: seal land on the first disc; revision 2 gives its radius only')
p.rev('bearing_shoulder', ring(xA-hb_-4, xA-hb_, BR['bore']/2-.5, BR['bore']/2+3), note='Shoulder for the aft bearing')
def tree(r0, r1, gap):
    q = [(1.6, 0), (3.3, .12), (3.3, .34), (2.0, .5), (3.9, .66), (3.9, .84), (2.4, 1.02)]
    R_ = [(sg*(h+gap), r0+(r1-r0)*f) for sg in (1,) for h, f in q]; return R_ + [(-h, r) for h, r in R_[::-1]]
for i, t in enumerate(TU):
    X, rr, pf = t['blade']['x'], D['drum']['rim'][i], D['drum']['platform'][i]; wd = D['drum']['rim_width'][i]/2; N = t['blade']['count']
    p.ext(f'posts{i+1}', f'yz({n(X-wd)})', f'band = circle(r: {n(pf-2.6)}) - circle(r: {n(rr-.6)})\n    slot_shape = {poly(tree(rr+.05, pf-2.55, .06))}\n    outline = band - spin(turn(slot_shape, 0 deg), count: {N})', 2*wd, note='Fir tree slots for the blade roots')
p.ext('flange_holes', f'yz({n(t1-1)})', f'outline = spin(circle(d: {n(5.2)}, center: [{n(rpc)}, 0]), count: 12)', 7.6, f', from: {n(-7.6)}', cut=True, note='Holes for the flange bolts')
use('turbine_drum', on='core')
for i, t in enumerate(TU, 1):
    v, bld = t['vane'], t['blade']; x = v['x']; e = 13.4; Cx = t['cx']*1000
    p = Part(f'nozzle_ring{i}', f'Stage {i} nozzle ring', 'ni', 'cast then machine', color='#a98260')
    hook = lambda xq: rk0-.05 if c0-3 < xq < c1+3 else rci
    ho = [line(x-e, 1), v['tip']/2, line(x+e, 1)]
    p.rev('outer_band', [(x-e, ho[0]), (x, ho[1]), (x+e, ho[2]), (x+e, ho[2]+2.5), (x+8, ho[2]+2.5), (x+8, hook(x+8)), (x+5, hook(x+8)), (x+5, ho[1]+3), (x-5, ho[1]+3), (x-5, hook(x-8)), (x-8, hook(x-8)), (x-8, ho[0]+2.8), (x-e, ho[0]+2.5)], note='Outer band with hooks')
    hi = [line(x-e, 2), v['hub']/2, line(x+e, 2)]; xc = {1: 672, 2: 718.5, 3: 774}[i]; h2 = {1: 3.5, 2: 3.2, 3: 2}[i]; rs_ = RL+CL['drum_front_seal'] if i == 1 else 33+CL['interstage_seals']
    xl = x-e+1 if i == 1 else x-e
    p.rev('inner_band', [(xl, hi[0]), (x, hi[1]), (x+e, hi[2]), (x+e, hi[2]-2.5), (xc+1.7, hi[1]-3.4), (xc+1.7, rs_+4), (xc+h2, rs_+4), (xc+h2, rs_), (xc-h2, rs_), (xc-h2, rs_+4), (xc-1.7, rs_+4), (xc-1.7, hi[1]-3.4), (xl, hi[0]-2.5)], note='Inner band and interstage seal over the drum')
    p.rev('seal_grooves', 'outline = ' + ' + '.join(f'rect({n(1.1)}, {n(2.6)}, center: {pt((xc+q, rs_))})' for q in {1: (-2.4, 0, 2.4), 2: (-2.1, 0, 2.1), 3: (-.9, .9)}[i]), cut=True, note='Labyrinth grooves')
    split(p, x-20, x+20); p.sector(); use(f'nozzle_ring{i}')
    p = Part(f'vane{i}', f'Stage {i} nozzle vane', 'mar', 'cast', color='#c09a70')
    rm_ = (v['hub']+v['tip'])/4
    sew(p, 'vane', foil(lambda r: (deg(atan(v['swirl_in']*1000*rm_/r/Cx)), deg(atan(v['swirl_out']*1000*rm_/r/Cx)), v['chord']), [v['hub']/2-.6, rm_, v['tip']/2+.6], 62, 0, 0), 'Free vortex vane from the stage swirl figures')
    p = Part(f'blade{i}', f'Stage {i} turbine blade', 'mar', 'cast then grind', color='#d8b27e')
    rb_ = (bld['hub']+bld['tip'])/4; hb, tb = bld['hub']/2, bld['tip']/2
    sec = lambda r: (deg(atan((bld['swirl_in']*1000*rb_/r - w*r)/Cx)), deg(atan((bld['swirl_out']*1000*rb_/r - w*r)/Cx)), bld['chord'])
    sew(p, 'blade', foil(sec, [hb-.3, hb+(tb-hb)*.33, hb+(tb-hb)*.67, tb], bld['root_area'], bld['taper'], 1), 'Free vortex blade: root area and taper from the structural tables')
    half = 180/bld['count']-.12
    p.raw(f'sketch platform_plan on yz({n(-11)}) {{ outline = path({pt((-hb*sin(rad(half)), hb*cos(rad(half))))}, arc({pt((hb*sin(rad(half)), hb*cos(rad(half))))}, through: {pt((0, hb))}), line({pt(((hb-2.5)*sin(rad(half)), (hb-2.5)*cos(rad(half))))}), arc({pt((-(hb-2.5)*sin(rad(half)), (hb-2.5)*cos(rad(half))))}, through: {pt((0, hb-2.5))})) }}')
    p.raw(f'platform = extrude(platform_plan, {n(22)})')
    rr, pf = D['drum']['rim'][i-1], D['drum']['platform'][i-1]; X = bld['x']
    p.note('rough: two lobe fir tree outline; only its height is set in revision 2')
    p.raw(f'sketch root_plan on yz({n(-D['drum']['rim_width'][i-1]/2)}) {{ outline = {poly(tree(rr+.1, pf-2.5, 0))} }}'); p.raw(f'root = extrude(root_plan, {n(D['drum']['rim_width'][i-1])})')
    p = Part(f'tip_shroud{i}', f'Stage {i} tip shroud', 'ni', 'turn then grind', color='#95806a')
    rs = bld['shroud_id']/2; p.param('tip_shroud_id', bld['shroud_id'], 'Shroud inside diameter')
    p.rev('shroud', [(X-13.4, 'tip_shroud_id / 2'), (X+13.4, 'tip_shroud_id / 2'), (X+13.4, rs+3), (X+9, rs+3), (X+9, rk0-.05), (X+6, rk0-.05), (X+6, rs+3), (X-6, rs+3), (X-6, rk0-.05), (X-9, rk0-.05), (X-9, rs+3), (X-13.4, rs+3)], note='Shroud ring at the cold build clearance')
    p.sector(); use(f'tip_shroud{i}')
    sets.append((f'vane{i}', f'vane{i}', 'inlet_case', x, v['count'], True)); sets.append((f'blade{i}', f'blade{i}', 'turbine_drum', X, bld['count'], False))
sets.append(('deswirl_vane', 'deswirl_vane', 'inlet_case', sum(D['turn']['vane_x'])/2, 45, True)); sets.append(('injector', 'injector', 'inlet_case', xr, ni, True))

# ================================================================ REAR FRAME, EXHAUST
eo, ei = EX['outer_od']/2, EX['outer_id']/2; hi_, hii = EX['inner_od']/2, EX['inner_id']/2; ca = ST['core_A']; r3 = TU[2]['blade']
p = Part('rear_frame', 'Turbine rear frame', 'ni', 'cast then machine')
r3h = r3['hub']/2; t3 = r3['shroud_id']/2+.4
p.rev('outer_cone', [(817, t3), (829, t3+1), (890, ei), (890, 150), (886, 150), (886, eo+1), (850, 131), (836, 131), (833, 127), (833, 140), (829, 140), (829, 127), (829, 121.5), (825.8, 121), (825.8, t3+3), (817, t3+3)], note='Diverging outer wall and mount land')
p.rev('inner_hub', [(817, r3h-.4), (890, hi_), (890, hii), (886, hii), (817, r3h-2.6)], note='Inner gas path wall')
for i, f in enumerate((54, 126, 198)): radial(p, f'strut{i}', 874, f, 54.4, 76.3, None, shape=f'ellipse({n(30)}, {n(9)})')
p.note('Strut at 342 degrees carries the buffer air and vent pipes; the bottom strut carries oil feed and scavenge in line. The vent pipe is flattened and insulated; the others have an air gap')
radial(p, 'air_strut', 869.5, 342, 54.4, 78, None, shape=f'rect({n(39)}, {n(17)}, corner: {n(8)})'); radial(p, 'oil_strut', 869.5, 270, 54.4, 78, None, shape=f'rect({n(39)}, {n(17)}, corner: {n(8)})')
for i, (x, f, d) in enumerate(((862, 270, 10.4), (877, 270, 14), (878, 342, 8.4))): radial(p, f'service_hole{i}', x, f, 58, 110, d, cut=True)
radial(p, 'vent_slot', 862, 342, 58, 81, None, cut=True, shape=f'slot(from: {pt((-2.5, 0))}, to: {pt((2.5, 0))}, width: {n(14)})')
p.rev('trim', [(845, 131.2), (890, 142.5), (890, 160), (845, 160)], cut=True) if False else None
carrier(p, ca, 54.6, 1)
for i, f in enumerate((54, 126, 198)): radial(p, f'speed_hole{i}', ca+12.2, f, 34, 130, 4.4, cut=True)   # speed probes at the rear lock nut run inside two struts
p.sector(); use('rear_frame')
p = Part('exhaust_duct', 'Exhaust duct', 'hot', 'spin then weld', color='#8c5f49')
p.rev('outer', [(890, ei), (1095, ei), (1095, eo+2), (1092, eo+2), (1092, eo), (894, eo), (894, 150), (890, 150)], note='Outer duct')
p.rev('inner', [(890, hii), (1095, hii), (1095, hi_), (890, hi_)], note='Inner duct'); p.rev('cap', ring(1090, 1091.5, 0, hii+.3), note='End cap')
for i in range(6): radial(p, f'probe_hole{i}', 940, 20+60*i, 130, 30, 4.2, cut=True)
p.raw(f'sketch strut_plan on xy({n(hi_-.6)}) {{ outline = ellipse({n(34)}, {n(5)}, center: [{n(1030)}, 0]) }}'); p.raw(f'strut = extrude(strut_plan, {n(ei-hi_+1)})'); p.raw('struts = spin(strut, count: 3, about: x)')
p.sector(); use('exhaust_duct')
p = Part('exhaust_bolts', 'Exhaust flange bolts', 'ss', bought=True); p.bolts(894, 146.3, 24, 3.7, 4, 1); use('exhaust_bolts')
FZ = D['fire']; rsh, xb0, xb1, tb = FZ['shroud']/2, FZ['x0'], FZ['x1'], FZ['t']; FY = 220   # FY: height of the fuel feed
ang = deg(atan(199/190)); STUBS = [(597, 270, 10)]     # the drain; the extinguisher line enters behind the forward bulkhead
p = Part('heat_shield', 'Fire shroud', 'ss', 'form then weld', color='#d0d3d4')
for i in range(4): p.rev(f'bead{i}', [(560+i*75-4, rsh-.3), (560+i*75-2, rsh+1.6), (560+i*75+2, rsh+1.6), (560+i*75+4, rsh-.3)], note='Rolled stiffening bead')
NAMES = [('left', 0, -1), ('right', 180, 1), ('top', 76, 1)]     # left and right side, and above the cutaway window
NAMES = [q for q in NAMES if shown(q[1], 6)]
for tag, f, al in NAMES:
    W_, SH_ = lettering(p, 'name_'+tag, 'volkanaran', 710, f, rsh, rsh+1.6, 9.5, al, .27, .2); s_ = f'name_{tag}'
    p.note('One bead stops short of the name'); p.raw(f'sketch {s_}_gap_plan on {s_}_fr {{ outline = rect({n(W_+12)}, {n(20)}, center: [0, 0], corner: {n(4)}) }}'); p.raw(f'{s_}_gap = cut({s_}_gap_plan, depth: {n(30)}, from: {n(-30)})')
p.rev('shield', ring(xb0+tb, xb1, rsh-.65, rsh), note='Fireproof shroud between the two bulkheads')
for i, sg in enumerate((1, -1)):
    p.raw(f'frame arm{i} = place(origin: [{n(843)}, {n(sg*160*cos(rad(ang)))}, {n(-160*sin(rad(ang)))}], z: [0, {sg*cos(rad(ang)):.5f}, {-sin(rad(ang)):.5f}], x: [1, 0, 0])')
    p.raw(f'sketch arm_slot{i}_plan on arm{i} {{ outline = rect({n(22)}, {n(42)}, corner: {n(4)}) }}'); p.raw(f'arm_slot{i} = cut(arm_slot{i}_plan, depth: {n(70)}, from: {n(-70)})')
p.ext('pipe_slot', f'xy({n(-150)})', f'rect({n(36)}, {n(20)}, center: [{n(870.5)}, 0], corner: {n(8)})', 80, cut=True, note='Oil line passage')
radial(p, 'feed_hole', 500.1, 0, 190, 25, 14, cut=True); radial(p, 'air_hole', 870, 342, 190, 25, None, cut=True, shape=f'slot(from: {pt((-8, 0))}, to: {pt((8, 0))}, width: {n(19.8)})'); radial(p, 'agent_hole', 516, 212.06, 190, 25, 12, cut=True); p.ext('pilot_hole', f'yz({n(503.5)})', f'rect({n(20)}, {n(9)}, center: {pt((200, 20))})', 9, cut=True, note='Pilot fuel passage') if False else None
p.raw(f'sketch pilot_hole_plan on xz({n(-180)}) {{ outline = circle(d: {n(12)}, center: {pt((506.6, -32))}) }}'); p.raw(f'pilot_hole = cut(pilot_hole_plan, depth: {n(40)})')
for i, f in enumerate((45, 225)): radial(p, f'igniter_hole{i}', 518, f, 190, 25, 14, cut=True)
for i, (x, f, d) in enumerate(STUBS): radial(p, f'stub_hole{i}', x, f, 190, 25, d, cut=True)
p.sector(); use('heat_shield')
p = Part('shroud_name', 'Raised name on the shroud', 'ss', 'laser then form then weld', color='#1b3a5f')
for tag, f, al in NAMES:
    W_, SH_ = lettering(p, 'letters_'+tag, 'volkanaran', 710, f, rsh, rsh+1.6, 9.5, al, .27, .2); s_ = f'letters_{tag}'
    p.note('Raised name, about 100 mm long, 1.6 mm proud'); p.raw(f'sketch {s_}_plan on {s_}_fr {{ outline = ' + ' + '.join(SH_) + ' }'); p.raw(f'{s_} = extrude({s_}_plan, {n(12)})')
p.rev('name_inside', ring(530, 870, rsh-30, rsh), cut=True, note='Letters sit on the shroud'); p.rev('name_top', ring(530, 870, rsh+1.6, rsh+30), cut=True, note='Same height all along')
use('shroud_name')
p = Part('fire_bulkheads', 'Fire bulkheads', 'ss', 'form', color='#d98f3c')
p.rev('forward', ring(xb0, xb0+tb, FZ['id']/2+.1, FZ['od']/2), note='Separates the hot section from fuel, oil and electronics'); p.rev('aft', ring(xb1, xb1+tb, eo+2.6, rsh), note='Closes the fire zone at the exhaust')
PASS = ((FY, 0, 12), (217.7, -32, 10), (157, 157, 7), (-157, -157, 7), (205, 90, 12), (-182, -114, 8)) + (((-205, 90, 12), (-207, -85, 6)) if R4 and a.closed else ())   # main fuel and pilot fuel (3 mm clear all round),  igniter leads, harness, extinguisher
p.ext('service_holes', f'yz({n(xb0-2)})', ' + '.join(f'circle(d: {n(d+2)}, center: {pt((y, z))})' for y, z, d in PASS), 6, f', from: {n(-6)}', cut=True, note='Sealed passage for the fuel feed')
p.sector(); use('fire_bulkheads')
p = Part('fire_fittings', 'Extinguishant nozzles and drain', 'ss', bought=True, color='#b5483a')
for i, (x, f, d) in enumerate(STUBS): radial(p, f'stub{i}', x, f, rsh-6, 22, d-.2, wall=1.2); radial(p, f'collar{i}', x, f, rsh+.05, 3, d+8, wall=4.05)
use('fire_fittings')

# ================================================================ MOUNTS
def yoke(tag, title, x, r0, r1):
    p = Part(tag, title, 'ti' if tag == 'front_mount' else 'st', 'machine', color='#44688a')
    c, s_ = cos(rad(ang)), sin(rad(ang)); shapes = [f'ring_o = circle(r: {n(r1)})']
    for i, sg in enumerate((1, -1)): 
        # tapered arm to the lug
        u = lambda d, o: (sg*(c*d + s_*o), -s_*d + c*o)
        shapes.append(f'arm{i} = {poly([u(r0+4, 19), u(r0+4, -19), u(275, -13), u(275, 13)])}')
        shapes.append(f'eye{i} = circle(r: {n(17)}, center: {pt((sg*190, -199))})')
        shapes.append(f'pocket{i} = {poly([u(r1+16, 10), u(r1+16, -10), u(247, -6.5), u(247, 6.5)])[:-1]}, corner: {n(3)})')
    p.raw(f'sketch yoke_plan on yz({n(x-6)}) {{'); [p.raw('  '+q) for q in shapes]
    p.raw(f'  outline = ring_o + arm0 + arm1 + eye0 + eye1 - pocket0 - pocket1 - circle(r: {n(r0)}) - circle(d: {n(10)}, center: {pt((190, -199))}) - circle(d: {n(10)}, center: {pt((-190, -199))})'); p.raw('}')
    p.raw(f'yoke = extrude(yoke_plan, {n(12)})')
    if tag == 'front_mount': p.rev('wide_ring', ring(244, 260, r0, r1), note='Ring in two halves, each welded to its half of the inlet shell; joint bolts at the top and bottom not drawn')
    p.raw(f'sketch fork_plan on yz({n(x-3)}) {{ outline = circle(r: {n(18)}, center: {pt((190, -199))}) + circle(r: {n(18)}, center: {pt((-190, -199))}) }}'); p.raw(f'lug_relief = cut(fork_plan, depth: {n(20)})')
    p.raw(f'sketch relief2_plan on yz({n(x+3)}) {{ outline = circle(r: {n(18)}, center: {pt((190, -199))}) + circle(r: {n(18)}, center: {pt((-190, -199))}) }}'); p.raw(f'lug_relief_b = cut(relief2_plan, depth: {n(-20) if False else n(20)}, from: {n(-20)})')
    p.sector(); use(tag)
yoke('front_mount', 'Front mount yoke', 252, 166.25, 179); yoke('rear_mount', 'Rear mount yoke', 843, 131.05, 141)

for tag, title, x, gp in (('front_pins', 'Fixed front mount pins', 252, .1), ('rear_pins', 'Sliding rear mount pins', 843, D['rear_travel'])):
    p = Part(tag, title, 'ss', bought=True, color='#c7ccd0'); w0 = 3+gp
    for i, sg in enumerate((1, -1)):
        at_ = pt((sg*190, -199))
        p.raw(f'sketch pin{i}_plan on yz({n(x-w0-7)}) {{ outline = circle(d: {n(9.8)}, center: {at_}) }}'); p.raw(f'pin{i} = extrude(pin{i}_plan, {n(2*w0+14)})')
        for k_, x_ in ((0, x-w0-4), (1, x+w0)): p.raw(f'sketch cheek{i}{k_}_plan on yz({n(x_)}) {{ outline = circle(d: {n(24)}, center: {at_}) }}'); p.raw(f'cheek{i}{k_} = extrude(cheek{i}{k_}_plan, {n(4)})')
    p.note('Cheeks stand for the airframe fitting; the gap beside the lug is the axial travel' if gp > 1 else 'Cheeks stand for the airframe fitting and hold the lug axially'); use(tag)

# ================================================================ FIRE SEALS
p = Part('fire_seal_frames', 'Fire seal frames and oil line fittings', 'ss', 'machine then weld', color='#a9b4bb')
BEAD = 855.4                           # aft shroud bead under the frames
def seat(p, tag): p.rev(tag, [(800, 0), (900.3, 0), (900.3, rsh+.05), (BEAD+9.2, rsh+.05), (BEAD+9.2, rsh+1.7), (BEAD, rsh+1.7), (BEAD, rsh+.05), (800, rsh+.05)], cut=True, note='Follow the shroud and its bead')
for i, sg in enumerate((1, -1)):
    c, s_ = cos(rad(ang)), sin(rad(ang))
    for tag, r in (('base', rsh-6), ('rail', rsh+5), ('lip', rsh+6.3)): p.raw(f'frame {tag}_fr{i} = place(origin: [{n(843)}, {n(sg*r*c)}, {n(-r*s_)}], z: [0, {sg*c:.6f}, {-s_:.6f}], x: [1, 0, 0])')
    p.note('Frame around the mount arm slot')
    p.raw(f'sketch base{i}_plan on base_fr{i} {{ outline = rect({n(50)}, {n(74)}, corner: {n(4)}) - rect({n(22)}, {n(42)}, corner: {n(4)}) }}'); p.raw(f'base{i} = extrude(base{i}_plan, {n(11)})')
    rails = lambda w: ' + '.join(f'rect({n(50)}, {n(w)}, center: {pt((0, q*(37-w/2)))})' for q in (1, -1))
    p.raw(f'sketch rail{i}_plan on rail_fr{i} {{ outline = {rails(4)} }}'); p.raw(f'rail{i} = extrude(rail{i}_plan, {n(1.3)})')
    p.raw(f'sketch lip{i}_plan on lip_fr{i} {{ outline = {rails(8)} }}'); p.raw(f'lip{i} = extrude(lip{i}_plan, {n(1.2)})')
p.note('Closing plate for the oil line slot, with one steel fitting round the shared sleeve')
bores = f'slot(from: {pt((864, 0))}, to: {pt((877, 0))}, width: {n(16.7)})'   # both pipes in one sleeve
p.ext('oil_plate', f'xy({n(-rsh-5)})', f'rect({n(46)}, {n(40)}, center: {pt((870.5, 0))}, corner: {n(4)}) - ' + bores, 11)
seat(p, 'seat')
p.ext('unions', f'xy({n(-rsh-13)})', f'slot(from: {pt((864, 0))}, to: {pt((877, 0))}, width: {n(22.6)}) - ' + bores, 8.5)
two_ = f' - circle(d: {n(16.7)}, center: {pt((-8, 0))}) - circle(d: {n(10.7)}, center: {pt((8, 0))})'
for tag, r0_, h_, w_ in (('air_collar', rsh-4, 9, 19.6), ('air_flange', rsh+.1, 1.6, 23.6)): radial(p, tag, 870, 342, r0_, h_, None, shape=f'slot(from: {pt((-8, 0))}, to: {pt((8, 0))}, width: {n(w_)})' + two_)
p.note('Cup that holds the exhaust seal on the aft bulkhead'); xs = xb1+tb+.05
p.rev('cup', [(xs, eo+3.6), (xs+9.1, eo+3.6), (xs+9.1, eo+1.2), (xs+10.1, eo+1.2), (xs+10.1, eo+4.6), (xs+.9, eo+4.6), (xs+.9, eo+13), (xs, eo+13)])
p.sector(); use('fire_seal_frames')
p = Part('fire_seal_plates', 'Sliding fire seal plates', 'ss', 'cut', color='#d98f3c')
for i, sg in enumerate((1, -1)):
    r = rsh+5.1; p.raw(f'frame plate_fr{i} = place(origin: [{n(843)}, {n(sg*r*c)}, {n(-r*s_)}], z: [0, {sg*c:.6f}, {-s_:.6f}], x: [1, 0, 0])')
    p.raw(f'sketch plate{i}_plan on plate_fr{i} {{ outline = rect({n(42)}, {n(65.6)}, corner: {n(2)}) - rect({n(12.2)}, {n(32.2)}) + rect({n(12.6)}, {n(15.6)}) }}'); p.raw(f'plate{i} = extrude(plate{i}_plan, {n(1)})')
p.note('Fits closely round the mount arm and slides 4 mm with it. In two halves for fitting'); p.sector(); use('fire_seal_plates')
p = Part('exhaust_seal', 'Exhaust fire seal, ceramic fibre in steel mesh', 'fib', 'mold')
p.rev('fibre', ring(xs, xs+9, eo+.05, eo+3.55)); p.sector(); use('exhaust_seal')

# ================================================================ ACCESSORIES
MX = (lambda x: 410-x) if R4 else (lambda x: x); DZ = -18 if R4 else 0      # Revision 4: rectifier turned end for end, 18 lower
def boxpart(file, title, x0, x1, y0, y1, z0, z1, wall, color, fins=None, openw=None, note=None, corner=9):
    p = Part(file, title, 'box', 'machine', color=color)
    p.ext('body', f'xy({n(z0)})', f'rect({n(x1-x0)}, {n(y1-y0)}, center: {pt(((x0+x1)/2, (y0+y1)/2))}, corner: {n(corner)})', z1-z0, note=note)
    if wall: p.raw(f'hollow_{file} = shell(wall: {n(wall)})')
    return p
p = Part('rectifier_box', 'Active rectifier housing', 'box', 'cast then machine', color='#64879c')
p.ext('floor_plate', f'xy({n(222+DZ)})', f'rect({n(280)}, {n(320)}, center: {pt((MX(290), 0))}, corner: {n(10)})', 12, note='Liquid cooled base plate')
p.ext('wall_ring', f'xy({n(234+DZ)})', f'outer = rect({n(280)}, {n(320)}, center: {pt((MX(290), 0))}, corner: {n(10)})\n    outline = outer - offset(outer, {n(-4)})', 84, note='Side walls')
p.ext('lid', f'xy({n(318+DZ)})', f'rect({n(280)}, {n(320)}, center: {pt((MX(290), 0))}, corner: {n(10)})', 4, note='Lid')
p.ext('lid_ribs', f'xy({n(319+DZ)})', 'outline = repeat(' + f'rect({n(3)}, {n(290)}), at: [' + ', '.join(f'[{n(MX(170+i*20))}, 0]' for i in range(13)) + '])', 3+3, note='Lid ribs')
if not a.closed:
    p.ext('peek', f'xy({n(236+DZ)})', poly([(282, -200), (460, -200), (460, 40), (282, 40)]), 120, cut=False) if False else None
    p.raw(f'sketch opening_plan on xy({n(340+DZ)}) {{ outline = {poly([(MX(200), -200), (MX(460), -200), (MX(460), -20), (MX(200), -20)])} }}'); p.raw(f'opening = cut(opening_plan, depth: {n(104)})'); p.raw(f'color opening.walls "{RED}"')
if not R4: p.ext('hv_connector', f'yz({n(429)})', 'outline = repeat(' + f'circle(d: {n(36)}), at: [' + ', '.join(pt((y, 266)) for y in (60, 112)) + '])', 24, note='rough: interlocked DC connectors')
use('rectifier_box')
p = Part('power_modules', 'SiC power modules', 'dark', bought=True, color='#3d444b')
p.ext('modules', f'xy({n(234+DZ)})', 'outline = repeat(' + f'rect({n(56)}, {n(92)}, corner: {n(3)}), at: [' + ', '.join(pt((MX(x), y)) for x in (190, 256, 322) for y in (-96, 96)) + '])', 17, note='rough: six half bridge modules, a placeholder layout'); use('power_modules')
p = Part('gate_board', 'Gate drive board', 'pcb', bought=True)
p.ext('board', f'xy({n(256+DZ)})', f'rect({n(204)}, {n(290)}, center: {pt((MX(258), 0))}, corner: {n(4)})', 2)
p.ext('chips', f'xy({n(258+DZ)})', 'outline = repeat(' + f'rect({n(12)}, {n(16)}), at: [' + ', '.join(pt((MX(x), y)) for x in (175, 205, 240, 270, 305, 335) for y in (-125, -62, 62, 125)) + '])', 4); p.ext('posts', f'xy({n(234+DZ)})', 'outline = repeat(' + f'circle(d: {n(7)}), at: [' + ', '.join(pt((MX(x), 0)) for x in (170, 256, 345)) + '])', 22.5, note='Standoffs'); use('gate_board')
p = Part('dc_capacitors', 'DC link capacitors', 'film', bought=True)
p.ext('cans', f'xy({n(234+DZ)})', 'outline = repeat(' + f'circle(d: {n(44)}), at: [' + ', '.join(pt((MX(394), y)) for y in (-120, -72, -24, 24, 72, 120)) + '])', 68, note='rough: placeholder size'); use('dc_capacitors')
BX = (184, 208, 232)
def bent(p, tag, x, w, t, r0, z1, cut=False):
    """flat strip along clock 54 from radius r0, then straight up at y 98.1; width along x"""
    c, s_ = cos(rad(54)), sin(rad(54)); h = t/2; m = lambda o: (98.1+o, (98.1+o)*s_/c - o/c)   # corner of the two lines offset by o
    q = lambda o: (r0*c+o*s_, r0*s_-o*c)
    P = [q(-h), q(h), m(h), (98.1+h, z1), (98.1-h, z1), m(-h)]
    p.ext(tag, f'yz({n(x-w/2)})', poly(P), w, f', from: {n(-w)}' if cut else '', cut=cut)
p = Part('busbars', 'Phase busbars', 'cu', 'bend'); p.note('Three bars, one behind another, inside the inlet plate at clock 54')
for i, x in enumerate(BX): bent(p, f'phase{i}', x, 16, 4, 90.3, 221.95+DZ)
use('busbars')
p = Part('bar_sleeves', 'Busbar insulation', 'peek', 'mold'); p.note('1 mm sleeve, no bare metal')
for i, x in enumerate(BX): bent(p, f'sleeve{i}', x, 18.2, 6.2, 90.7, 221.9+DZ)
for i, x in enumerate(BX): bent(p, f'bore{i}', x, 16.1, 4.1, 80, 230, cut=True)
use('bar_sleeves')
p = Part('bar_cover', 'Earthed busbar cover', 'box', 'fold then rivet', color='#7f95a3'); p.note('Earthed metal sleeve round all three bars')
bent(p, 'cover', 208, 70, 13, 103, 221.97+DZ); bent(p, 'inside', 208, 68, 11, 95, 230, cut=True)
use('bar_cover')
p = Part('box_struts', 'Accessory brackets', 'st', 'cut then weld', color='#55606a')
def strut(p, i, P0, P1, d=9): p.raw(f'strut{i} = tube(along: [{pt(P0)}, {pt(P1)}], d: {n(d)})')
def pads(p, tag, z, h, pts, d=17): p.ext(tag, f'xy({n(z)})', 'outline = repeat(' + f'circle(d: {n(d)}), at: [' + ', '.join(pt(q) for q in pts) + '])', h)
use('box_struts'); k = 0; top = []; bot = []
exec(compile(Path(__file__).with_name('systems_r4.py' if R4 else 'systems_r3.py').read_text(), 'systems', 'exec'))
exec(compile(Path(__file__).with_name('inlet_r3.py').read_text(), 'inlet_r3.py', 'exec'))
# ================================================================ assembly
from collections import OrderedDict
hosted = {}
for inst, file, host, x, count, static in sets:
    k, L = frames_line(f'{inst}_seats', x, count, static, inst == 'injector'); parts[host].raw(L); hosted[inst] = (file, host, k)
    parts[file].raw('frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])')
if R4:                                         # Revision 4.2 materials and names
    CH = json.loads(Path(__file__).with_name('changes-r4.2.json').read_text())
    for k_, v_ in {**CH['materials'], **CH['label_corrections']}.items():
        parts[k_].L[0] = f'  material "{v_["material"]}" (density: {v_["density_kg_m3"]} kg/m3)'; parts[k_].title = v_.get('title', parts[k_].title)
    for i in (1, 2, 3): parts[f'vane{i}'].title = f'Stage {i} nozzle vanes, cast in one piece with the half-ring'
    parts['exhaust_bolts'].title = 'Exhaust flange bolts, M4 with small flange head'
for p in parts.values(): p.write()
L = ['partdown 3', f'assembly "TurboGen2 {a.name} Design Revision {4.2 if R4 else 3}, first-pass concept, not for manufacture" {{']
asm.sort(key=lambda t: t[0] != 'inlet_case')  # first part is the body that viewers treat as the design's frame
for name, file, on in asm: L.append(f'  use {name} = part("{file}.part")')
for inst, (file, host, k) in hosted.items(): L.append(f'  use {inst} = part("{file}.part", copies: {k})')
L += ['  // The inlet case holds the front bearing and stands at the origin of all stations', '  joint base = fixed(world, inlet_case.o, same_way: true)' if False else '',
      '  // Both rotors turn together through the flexible coupling', '  joint core_spin = revolute(inlet_case.o, core_shaft.o, same_way: true, at: 0 deg)', '  joint alternator_spin = revolute(inlet_case.o, pma_shaft.o, same_way: true, follows: core_spin, ratio: 1)']
for name, file, on in asm:
    host = dict(static='inlet_case', core='core_shaft', pma='pma_shaft')[on]
    if name != host: L.append(f'  joint {name}_j = fixed({host}.o, {name}.o, same_way: true)')
for inst, (file, host, k) in hosted.items(): L.append(f'  joint {inst}_j = fixed({host}.{inst}_seats, {inst}.seat, same_way: true)')
order = [x for x in L]
(out/'main.asm.txt').write_text('\n'.join(x for x in order if x) + '\n}\n')
print(len(parts), 'parts;', len(asm)+sum(h[2] for h in hosted.values()), 'instances')
