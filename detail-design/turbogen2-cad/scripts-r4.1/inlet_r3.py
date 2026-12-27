# Air inlet: straight ring-shaped duct round the alternator. Runs inside generate.py after systems_r3.py.
# Sizes: inlet_duct_TG200_mm in the systems file. Duct shape closed by the reviewer for this design stage.
RI, RO, RL = 165, 166.2, 102; CLK = (54, 126, 198, 270, 342); XJ = 243.5; NOTE = 'First-pass size, not for manufacture'
slot_ = lambda p, tag, x0, x1, w, r0, h: [radial(p, f'{tag}{i}', (x0+x1)/2, f, r0, h, None, cut=True, shape=f'rect({n(x1-x0)}, {n(w)})') for i, f in enumerate(CLK)]
def services(p, r0, h, o=0):
    for i, (x, d) in enumerate(((52, 8.5), (66, 10.5), (222, 10.5), (238, 8.5))): radial(p, f'oil_hole{i}', x, 270, r0, h, d+o, cut=True)
    for x, f in ((62, 126), (225, 342)): radial(p, f'coolant_hole{f}', x, f, r0, h, None, cut=True, shape=f'slot(from: {pt((-8, 0))}, to: {pt((8, 0))}, width: {n(14.6)})')
    radial(p, 'bar_hole', 208, 54, r0, h, None, cut=True, shape=f'rect({n(70.6)}, {n(13.6)})')
def lead_holes(p, r0, h):
    for i, (x, f) in enumerate(((300, 342), (292, 342), (300, 198))): radial(p, f'lead_hole{i}', x, f, r0, h, 2.6, cut=True)
# shell
p = Part('inlet_shell', 'Air inlet shell', 'ti', 'roll then weld then machine', color='#a9b9c6'); p.note(NOTE); p.note('Made in two halves that join on the vertical plane; the joint is not drawn')
p.rev('shell', [(-40, RI), (365.95, RI), (365.95, 181), (360, 181), (360, RO), (-35, RO), (-35, 177), (-40, 177)], note='Straight duct wall outside the inlet case barrel, bolted through its flange to the compressor case; carries the front mount and the accessories')
for i, x in enumerate((20, 292)): radial(p, f'drain{i}', x, 260, 165.6, 8 if R4 else 13, 6); radial(p, f'drain_bore{i}', x, 260, 160, 25, 4, cut=True)
slot_(p, 'plate_slot', 19.8, XJ+.05, 18.5, 158, 14); lead_holes(p, 160, 12); radial(p, 'ice_hole', 0, 160, 160, 12, 12.2, cut=True)
p.ext('manifold_gap', f'xy({n(-175)})', f'rect({n(36)}, {n(60)}, center: {pt((333.5, -8))}, corner: {n(5)})', 15, f', from: {n(-15)}', cut=True, note='Openings where the pipe blocks and probes of the inlet case pass through')
radial(p, 'vent_gap', 330, 342, 160, 12, 21, cut=True); radial(p, 'temp_gap', 330, 198, 160, 12, 8, cut=True)
for i, f in enumerate((160, 255)): radial(p, f'p2_gap{i}', 322, f, 160, 12, 9, cut=True)
for i, f in enumerate((105, 310)): radial(p, f't1_gap{i}', 330, f, 160, 12, 13.5, cut=True)
p.sector(); use('inlet_shell')
# nose and liner over the alternator
el = lambda A_, B_, m=14: [(-A_*cos(pi/2*i/m), B_*sin(pi/2*i/m)) for i in range(m+1)]
cutx = lambda P, x: [q for q in P if q[0] < x-1]+[(x, P[0][1]+(P[-1][1])*sqrt(max(0, 1-(x/P[0][0])**2)))]
p = Part('inlet_nose', 'Heated inlet nose', 'ti', 'spin', color='#c9d2d8'); p.note(NOTE)
oN, iN = cutx(el(60, RL), -2), cutx(el(58.8, RL-1.2), -2)
p.rev('dome', oN+iN[::-1], note='Hollow dome in front of the alternator; heating air leaves through the 2 mm gap behind it')
p.rev('spigot', [(-4, 93.7), (2.45, 93.7), (2.45, 94.8), (-3, 94.8), (-3, RL-1), (-4, RL-1)], note='Seat on the alternator front flange')
p.sector(); use('inlet_nose')
p = Part('inlet_liner', 'Inner inlet liner and hub fairing', 'al', 'roll then spin', color='#bcc7cf'); p.note(NOTE); p.note('Liner and hub fairing are separate pieces, each in two halves; the joints are not drawn')
HS = [(273.5, RL)]+HUBL[1:-1]+[(339.9, 57.85)]
p.rev('liner', [(0, RL)]+HS+[(339.9, 57.05)]+[(x, r-.8) for x, r in HS[:-1][::-1]]+[(0, RL-.8)], note='Smooth inner wall over the alternator and the structural cone')
for i, x in enumerate((92, 140, 178)): p.rev(f'stiffener{i}', ring(x, x+1.5, 98.5, RL-.4), note='Ring stiffeners, 60 apart or less' if not i else None)
services(p, 95, 12); lead_holes(p, 66, 45); slot_(p, 'strut_slot', 310.9, 345, 18.4, 50, 60)
p.sector(); use('inlet_liner')
p = Part('contraction_ring', 'Inlet contraction ring', 'al', 'spin', color='#c3ccd2'); p.note(NOTE)
wi = lambda a_, b_: [(x, min(r, 163.7)) for x, r in cut_(WALLC, a_, b_)]
for tag, a_, b_ in (('front', 273.2, 310.9), ('rear', 311.05, 371.95)):
    q = wi(a_, b_); p.rev(tag, q+[(x, r+1.2) for x, r in q[::-1]], note={'front': 'Outer wall that narrows smoothly to the impeller eye; this part comes with the shell', 'rear': 'Five segments between the bearing struts, screwed inside the barrel'}[tag])
prof = poly([(311-333, 9.15), (318-333, 9.15), (330-333, 7.6), (345-333, 3.7), (355-333, .9), (355-333, -.9), (345-333, -3.7), (330-333, -7.6), (318-333, -9.15), (311-333, -9.15)])
for i, f in enumerate(CLK): radial(p, f'strut_slot{i}', 333, f, 90, 74, None, cut=True, shape=prof)
for i, f in enumerate((160, 255)): radial(p, f'p2_hole{i}', 322, f, 130, 30, 4.2, cut=True)
for i, f in enumerate((105, 310)): radial(p, f't1_hole{i}', 330, f, 125, 34, 6.2, cut=True)
lead_holes(p, 150, 20)
p.sector(); use('contraction_ring')
# five hollow plates: front part slides in from outside, rear part belongs to the shell
nose = [(38-18*cos(rad(t)), 9*sin(rad(t))) for t in range(0, 91, 9)]; ins = [(38-17*cos(rad(t)), 8*sin(rad(t))) for t in range(0, 91, 9)]
loop = lambda H, x0, closed=False: poly([(x-x0, y) for x, y in H]+[(x-x0, -y) for x, y in (H[:0:-1] if closed else H[::-1])])
trim = lambda p, x0, x1: p.rev('hub_trim', [(x0, 0), (x1, 0)]+([(x, r+.05) for x, r in cut_(HUBL, 273.5, x1)[::-1]] if x1 > 274 else [(x1, RL+.05)])+[(x0, RL+.05)], cut=True, note='Follow the inner wall')
p = Part('inlet_plates_front', 'Inlet service plates, front part', 'ti', 'form then weld', color='#93a7b5'); p.note(NOTE)
p.note('Clock 54: power bars. 126 and 342: coolant. 198: sensor leads. 270: oil')
hf, hi = nose+[(XJ-.05, 9)], ins+[(XJ-.05, 8)]
radial(p, 'plate', 130, 270, 60, 106.2, None, shape=f'({loop(hf, 130, True)} - {loop(hi, 130, True)}) + rect({n(1)}, {n(17)}, center: {pt((-89.5, 0))})')
p.raw('plates = spin(plate, count: 5, about: x)'); trim(p, -10, 260); p.sector(); use('inlet_plates_front')
p = Part('inlet_plate_flanges', 'Bolting flanges of the front plates', 'ti', 'form then weld', color='#8396a5'); p.note('Welded to the front plates; they close the slots in the shell. Screws not drawn')
radial(p, 'flange', 130, 270, 150, 25, None, shape=f'rect({n(2*(XJ-130)-.1)}, {n(42)}, corner: {n(6)})')
p.raw('flanges = spin(flange, count: 5, about: x)'); p.rev('inner_trim', ring(0, 260, 0, RO+.05), cut=True); p.rev('outer_trim', ring(0, 260, 168, 190), cut=True)
services(p, 160, 12, 5)
for tag, x, w in (('bar_up', 208, 70.6),): p.ext(tag, f'xy({n(120)})', f'rect({n(w)}, {n(13.6)}, center: {pt((x, 98.1))})', 60, f', from: {n(-60)}', cut=True)
p.sector(); use('inlet_plate_flanges')
p = Part('inlet_plates_rear', 'Inlet service plates, rear part', 'ti', 'form then weld', color='#93a7b5'); p.note(NOTE); p.note('Welded to the shell; the bearing struts carry on their shape')
q = [(XJ+.05, 9), (310.9, 9)]; q2 = [(XJ+.05, 8), (310.9, 8)]
radial(p, 'plate', 277, 270, 60, 104.95, None, shape=f'{loop(q, 277)} - {loop(q2, 277)}'); p.raw('plates = spin(plate, count: 5, about: x)')
trim(p, 230, 315); p.rev('wall_trim', [(273.1, 190), (273.1, 163.6)]+[(x, r-.05) for x, r in wi(273.2, 310.9)]+[(315, 150), (315, 190)], cut=True, note='Follow the outer wall')
p.sector(); use('inlet_plates_rear')
p = Part('anti_ice_ring', 'Anti-ice ring at the front lip', 'ss', 'bend then weld', color='#9c86b0')
p.rev('ring_', f'outline = circle(d: {n(9.6)}, center: {pt((-29.9, 171.95))}) - circle(d: {n(7.6)}, center: {pt((-29.9, 171.95))})', note='Carries bleed air to the plates and the nose; the passages in the plates are not drawn')
for i, f in enumerate((18, 234, 306)): radial(p, f'clip{i}', -29.9, f, 166.24, 2.2, 7)
p.sector(); use('anti_ice_ring')
q = parts['box_struts']
if not R4: q.rev('trim_shell', ring(-80, 359.5, 0, RO+.05), cut=True, note='Struts end on the inlet shell'); q.rev('trim_flange', ring(355, 372.5, 0, 181.05), cut=True); slot_(q, 'trim_plate', 14, 250, 43, 150, 18.6)
