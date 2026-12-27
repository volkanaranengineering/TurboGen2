# TG200 walkthrough data, Design Revision 4: old timeline plus a new part (name on the casing, externals structure)
import json
s=open('/home/user/video4/data.js').read();D=json.loads(s[s.index('return ')+7:s.rindex('}')])
OFF=10.
J=json.load(open('/home/user/gen/s200r4.json'))
G={'oil':'oil','fuel':'fuel','cooling':'cool','air':'air'}
D['pipes']=[[G[l['system']],l['od'],l['points']] for l in J['lines'] if l['system'] in G and l['od']>4]
D['end']+=OFF
for k in('open','inside','flame','cold','hot','inflow'):D[k]=[v+OFF for v in D[k]]
D['shift'][1]+=OFF;D['xray']=[9.4,D['xray'][1]+OFF];D['stats']['t']=[v+OFF for v in D['stats']['t']]
D["keys"]=[[0,[-420,-1650,430],[430,0,-130],42],[3.4,[180,-1420,330],[520,0,-90],41],[5.7,[690,-620,130],[700,0,0],34],[8.4,[640,-590,150],[690,0,5],34],[11,[-250,-1420,560],[270,0,-40],42],[14,[-820,-1180,520],[270,0,-40],42]]+[[k[0]+OFF,*k[1:]] for k in D['keys'] if k[0]>=6.2]
for k in('focus','fade'):
    for f in D[k]:f[0]+=OFF;f[1]+=OFF
D['focus'].insert(0,[9.4,17.4,'^(upper_deck|deck_posts|longerons|front_ring|box_struts|line_clamps|pipe_clamps|exciter_2_bracket|controller_mounts|converter_spacers|front_mount|rear_mount)',''])
def rep(a,b):
    for f in D['focus']:
        if a in f[2]:f[2]=f[2].replace(a,b)
rep('converter|brake_unit|','converter|contactor_box|brake_unit|');rep('leads|speed_leads','leads|battery_plug|controller_mounts|exciter_2_bracket|speed_leads')
C=[]
for c in D['caps']:
    c=[c[0]+OFF,c[1]+OFF,*c[2:]] if c[0]>5 else [.8,4.6,*c[2:]]
    c[2]=c[2].replace('Revision 3','Revision 4.1');c[3]=c[3].replace('Revision 3','Revision 4.1');C.append(c)
C+=[[5.1,8.8,'Outer casing','The name is raised on the hot shroud, on both sides and on top'],
    [9.6,16.8,'New layout of the external parts','Power electronics sit on one upper deck, fluid parts on a frame below.\nBoth are carried by the strong rings of the engine, not by thin sheet']]
D['caps']=C
L=[[l[0]+OFF,l[1]+OFF,*l[2:]] for l in D['labels']]
P={'Fuel filter':[400,213,-258],'Shut-off and staging valves':[372,215,-330],'Forward outlet':[400,130,-204],'Oil cooler':[330,113,-285],'Rectifier':[120,0,307],'Coolant pump':[330,-212,-215],'Controller':[121,173,115],'Overspeed unit':[110,-242,-30],'Pressure taps':[477,101,176],'Inlet pressure tubes':[322,-107,154],'Insulated sleeves':[700,130,-250],'Ice sensor':[0,-176,64]}
for l in L:
    if l[2] in P:l[3]=P[l[2]]
L+=[[10.4,16.4,'Upper deck',[250,-157,182],150,-110],[11.0,16.4,'Lower frame',[380,-85,-221],150,110],[11.6,16.4,'Side rails',[110,-172,41],-150,-60],[12.2,16.4,'Front ring',[-12,-122,-122],-110,110]]
D['labels']=L
D['stats']['v'][2]=['177 kg','dry engine, estimated']
json.dump(D,open('/dev/stdout','w')) if 0 else open('/home/user/video5/data.js','w').write('function DATA(){return '+json.dumps(D)+'}')
