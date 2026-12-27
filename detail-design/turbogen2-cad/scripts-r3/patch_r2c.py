from pathlib import Path
f=Path('/home/user/gen/generate.py');t=f.read_text()
def R(a,b,c=1):
    global t
    assert t.count(a)==c,(t.count(a),a);t=t.replace(a,b)
R("(136, 89, -256)","(150, 90.1, -256)");R("(136, 126, -256)","(150, 126, -256)");R("(150, 89, -240)","(150, 90.1, -240)")
i=t.index("rear_scavenge = tube");j=t.index("if False else f'rear_scavenge",i); t=t[:i]+t[j+len("if False else f'"):]
R("-161.6))}","-162.2))}",2)
R("for x in (62, 194):","for x in (62, 182):")
R("[(560, 60, 12), (700, 30, 12), (560, 270, 10)]","[(597, 60, 12), (672, 30, 12), (597, 270, 10)]")
R("ring(646, 649.6, v1['tip']/2+1.25, v1['tip']/2+3.6)","[(649.6, v1['tip']/2+1.3), (649.1, v1['tip']/2+1.3), (646.5, v1['tip']/2+6), (646.5, v1['tip']/2+8), (649.6, v1['tip']/2+8)]")
R("rc0+.3], 42, 0, 0)","rc0-.3], 42, 0, 0)")
R("foil(sec, [hb-.8,","foil(sec, [hb-.3,")
R("poly(tree(rr+.1, hb-2.2, 0))","poly(tree(rr+.1, pf-2.5, 0))")
i=t.index("p.raw(f'sketch root_plan");k=t.rfind("p.raw(f'platform = extrude",0,i)
R("strut = extrude(strut_plan, {n(77)})","strut = extrude(strut_plan, {n(76.3)})")
R("(825.8, t3+4), (817, t3+3)","(825.8, t3+3), (817, t3+3)")
R("(321, 61.5), (333, 60.5)","(321, 61), (333, 61)");R("22.5*i, 60.9, 1.6, 6","22.5*i, 61.02, 1.6, 6")
R("f, lo-5, rso+.5-lo+5, 5)","f, lo-1, rso+.5-lo+1, 5)")
R("192.8, 30, 5, 4.5, 1)","192.8, 30, 5, 3.8, 1)")
R("lholes(p, 'primary', 516, 9,","lholes(p, 'primary', BU['igniter_x'], 9,")
R("p.bolts(894, 146, 24, 4, 4, 1)","p.bolts(894, 146.3, 24, 3.7, 4, 1)")
R("(x, sg*(y0+50), 220))","(x, sg*(y0+50), 219))")
f.write_text(t)
