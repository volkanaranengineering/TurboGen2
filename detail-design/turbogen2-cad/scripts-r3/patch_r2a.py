from pathlib import Path
f=Path('generate.py'); t=f.read_text()
def R(a,b,c=1):
    global t
    assert t.count(a)==c,(t.count(a),a[:80]); t=t.replace(a,b)
R("inner = [(SHR(i/12)[0]-gap*sin(i/12*pi/2), SHR(i/12)[1]+gap*cos(i/12*pi/2)) for i in range(13)]","NS = 48; inner = [(SHR(i/NS)[0]-gap*sin(i/NS*pi/2), SHR(i/NS)[1]+gap*cos(i/NS*pi/2)) for i in range(NS+1)]")
R("C_ = lip[2:] + inner; off","C_ = lip[2:] + inner[::4]; off")
# bearing cages
R("    p = Part(f'{tag}_outer', 'Bearing outer race'","""    p = Part(f'{tag}_cage', 'Bearing ball cage', 'cage', 'turn then drill', bought=True)
    p.rev('ring', ring(x-wd*.4, x+wd*.4, pr-bd*.12, pr+bd*.12), note='One pocket per ball')
    p.raw(f'sketch pocket_plan on xz {{ outline = circle(d: {n(bd*1.06)}, center: {pt((x, 0))}) }}'); p.raw(f'pocket = cut(pocket_plan, depth: {n(D_)}, from: {n(-D_)})'); p.raw(f'pockets = spin(pocket, count: {nb}, about: x)')
    use(f'{tag}_cage', on=rot)
    p = Part(f'{tag}_outer', 'Bearing outer race'""")
R("film=('Film","cage=('PEEK', 1320, '#b98f52'), film=('Film")
# cage flange joint
R("[(q(23.8), 37),","[(q(24), 37),"); R("(q(23.8), o-3)]","(q(24), o-3)]")
R("p = Part('core_carrier_f', 'Front damper","""def ringheads(p, tag, x, r, count, across, h, d, skip):
    at = ', '.join(pt((r*cos(2*pi*i/count), r*sin(2*pi*i/count))) for i in range(count) if a.closed or not skip or not C0-4 < 360*i/count < C1+4)
    p.raw(f'sketch {tag}_plan on yz({n(x)}) {{ outline = repeat(ngon(6, across: {n(across)}), at: [{at}]) }}'); p.raw(f'{tag} = extrude({tag}_plan, {n(h)}{"" if d > 0 else ", down: true"})')
p = Part('cage_bolts', 'Squirrel cage bolts', 'ss', bought=True)
ringheads(p, 'front_heads', ST['core_F']-28, 42, 10, 6.6, 1.8, -1, True); ringheads(p, 'aft_heads', ST['core_A']+28, 42, 10, 6.6, 2.6, 1, True); use('cage_bolts')
p = Part('core_carrier_f', 'Front damper""")
R("circle(d: {n(5)}, center: [{n(35)}, 0]), count: 8)', None, cut=True, note='Bolt holes')\nuse('coupling', on='pma')","""circle(d: {n(4.3)}, center: [{n(34)}, 0]), count: 8)', None, cut=True, note='Bolt holes')
use('coupling', on='pma')
p = Part('coupling_bolts', 'Coupling bolts', 'ss', bought=True)
at_ = ', '.join(pt((34*cos(pi*i/4), 34*sin(pi*i/4))) for i in range(8))
p.raw(f'sketch shank_plan on yz({n(275.5)}) {{ outline = repeat(circle(d: {n(4)}), at: [{at_}]) }}'); p.raw(f'shanks = extrude(shank_plan, {n(43)})')
ringheads(p, 'heads', 276, 34, 8, 6.4, 3, -1, False); ringheads(p, 'nuts', 318, 34, 8, 6.4, 2, 1, False); use('coupling_bolts', on='pma')""")
# controller to the cold side
i=t.index("p.ext('body', f'xy({n(222)})', f'rect({n(175)}"); j=t.index("use('controller')\n",i)
t=t[:i]+"""CXc = 128
p.ext('body', f'xz({n(100)})', f'rect({n(175)}, {n(200)}, center: {pt((CXc, 5))}, corner: {n(9)})', 58, note='rough: on the cold alternator, away from the hot section')
p.ext('cavity', f'xz({n(103)})', f'rect({n(169)}, {n(194)}, center: {pt((CXc, 5))}, corner: {n(6)})', 52, f', from: {n(-52)}', cut=True, note='Hollow box')
p.ext('fins', f'xz({n(157)})', 'outline = repeat(' + f'rect({n(160)}, {n(3)}), at: [' + ', '.join(pt((CXc, -85+i*12)) for i in range(16)) + '])', 13, note='Cooling fins')
p.ext('connectors', f'yz({n(41)})', 'outline = repeat(' + f'circle(d: {n(24)}), at: [' + ', '.join(pt((129, z)) for z in (-65, -30, 5, 40, 75)) + '])', 14, ', down: true', note='Harness connectors')
"""+t[j:]
R("p.ext('pumps',","p.ext('cavity', f'xy({n(-348)})', f'rect({n(157)}, {n(172)}, center: {pt((255, 0))}, corner: {n(14)})', 132, f', from: {n(-132)}', cut=True, note='Hollow tank')\np.ext('pumps',")
# cooler
i=t.index("p.ext('tanks', f'xy({n(-352)})'"); j=t.index("use('cooler')\n",i); c=t[i:j]
c=c.replace("n(-352)","n(-362)").replace("(538.5, 0)","(481, 0)").replace("(751.5, 0)","(694, 0)").replace("{n(645)}","{n(587.5)}").replace("-349+i*10","-359+i*10").replace("553+i*8","495.5+i*8").replace("n(-284)","n(-294)"); t=t[:i]+c+t[j:]
R("527.3, 70, -262","469.8, 70, -262",2); R("527.3, 70, -300","469.8, 70, -300"); R("(445, 70, -262)","(436, 70, -262)",2);R("(445, 112, -262)","(436, 112, -262)",2);R("(460, 70, -300)","(436, 70, -300)");R("(460, 112, -300)","(436, 112, -300)")
# struts
i=t.index("p = Part('box_struts'"); j=t.index("p = Part('oil_lines'")
t=t[:i]+"""p = Part('box_struts', 'Accessory brackets', 'st', 'cut then weld', color='#55606a')
def strut(p, i, P0, P1, d=9): p.raw(f'strut{i} = tube(along: [{pt(P0)}, {pt(P1)}], d: {n(d)})')
def pads(p, tag, z, h, pts, d=17): p.ext(tag, f'xy({n(z)})', 'outline = repeat(' + f'circle(d: {n(d)}), at: [' + ', '.join(pt(q) for q in pts) + '])', h)
use('box_struts'); k = 0; top = []; bot = []
for x, y0 in ((302, 60), (356, 60)):
    for sg in (1, -1):
        if sg < 0 and not a.closed: continue
        strut(p, k, (x, sg*(y0-4), 140), (x, sg*(y0+50), 220)); top.append((x, sg*(y0+50))); k += 1
pads(p, 'top_pads', 219, 3, top)
for x in (190, 232):
    for sg in (1, -1): strut(p, k, (x, sg*36, -68), (x, sg*70, -210)); bot.append((x, sg*70)); k += 1
pads(p, 'oil_pads', -212, 3, bot)
p.note('Rails that carry the cooler from the cold compressor case')
for x in (392, 448):
    for sg in (1, -1): strut(p, k, (x, sg*84, -160), (x, sg*84, -218)); k += 1
for sg in (1, -1): p.ext(f'rail{(sg+1)//2}', f'xy({n(-226)})', f'rect({n(308)}, {n(10)}, center: {pt((538, sg*84))}, corner: {n(2)})', 10)
for x in (62, 194):
    for z in (-28, 34): p.raw(f'strut{k} = tube(along: [{pt((x, 70, z))}, {pt((x, 100, z))}], d: {n(10)})'); k += 1
p.note('Trim every foot to the case it sits on')
p.rev('trim_alternator', [(40, 0), (258, 0), (258, rj1), (40, rj1)], cut=True)
p.rev('trim_inlet', [(291, 0), (365, 0), (365, 162), (291, 162)], cut=True)
p.rev('trim_case', [(377, 0), (480, 0), (480, BL['od']/2), (BL['x'][0], BL['od']/2), (BL['x'][0], rc1), (377, rc1)], cut=True)
"""+t[j:]
f.write_text(t)
