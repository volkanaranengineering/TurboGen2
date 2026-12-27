import sys
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
f=lambda w,s:ImageFont.truetype(F%w,s)
BG=(238,241,243);INK=(28,38,48);MUT=(90,102,114)
def frame(src,dst,title,sub,parts=None,foot=''):
    im=Image.open(src).convert('RGB');W,H=im.size;top=190;rows=0
    if parts:cols=3 if max(len(q[0]) for q in parts)>27 else 4;rows=-(-len(parts)//cols)
    fl=[''];ff=f('Regular',28)
    for w in foot.split():
        if ff.getlength(fl[-1]+' '+w)>W-140:fl.append(w)
        else:fl[-1]=(fl[-1]+' '+w).strip()
    bot=(rows*58+130 if parts else 90)+36*(len(fl)-1)
    c=Image.new('RGB',(W,H+top+bot),BG);c.paste(im,(0,top));d=ImageDraw.Draw(c)
    d.text((70,50),title,font=f('SemiBold',58),fill=INK);d.text((70,126),sub,font=f('Regular',34),fill=MUT)
    if parts:
        for i,(t,x,y,bx,by) in enumerate(parts,1):
            x,y,bx,by=[v*1.3 for v in(x,y,bx,by)];y+=top;by+=top
            d.line((x,y,bx,by),fill=(255,255,255),width=8);d.line((x,y,bx,by),fill=INK,width=3)
            d.ellipse((x-8,y-8,x+8,y+8),fill=INK,outline=(255,255,255),width=2)
            d.ellipse((bx-27,by-27,bx+27,by+27),fill=(255,255,255),outline=INK,width=3)
            d.text((bx,by),str(i),font=f('SemiBold',30),fill=INK,anchor='mm')
            k=i-1;cx=70+(k//rows)*((W-100)//cols);cy=top+H+40+(k%rows)*58
            d.text((cx+40,cy),str(i),font=f('SemiBold',31),fill=INK,anchor='ra');d.text((cx+58,cy),t,font=f('Regular',31),fill=INK)
    d.multiline_text((70,c.height-24-36*len(fl)),'\n'.join(fl),font=f('Regular',28),fill=MUT,spacing=8)
    c.save(dst)
import json
V='Design Revision 3, first-pass concept, not for manufacture'
R='Red faces are cut metal.'
o='out3/'
def pins(name,dst=None):
    """label list for frame(): point from the renderer, bubble at a set offset; both in display pixels (1/1.3 of the picture)"""
    P=json.load(open(o+(dst or name)+'.pts.json'));return[(t,x/1.3,y/1.3,x/1.3+a,y/1.3+b) for (t,(a,b)),(x,y) in zip(json.load(open(f'labels_{name}.json')),P)]
F1='Blade shapes, blade roots, auxiliary boxes and pipe routing are placeholders drawn for this picture.'
F1='Blade shapes, brackets, connectors and the insides of the units are simplified. Radiator module not shown.'
F2='Positions and sizes follow the Design Revision 3 data. Brackets, connectors and the insides of the units are simplified. The aircraft design sets the radiator position.'
F3=F2+' The engine is shown faded.'
if __name__=='__main__':
    J=[('hero','01-TG200-cutaway-labelled','TG200 turbogenerator, cutaway',R,F1,'hero'),('ext_right','02-TG200-complete-right-side','TG200 complete machine, right side','',F2,'ext_right'),('ext_left','03-TG200-complete-left-side','TG200 complete machine, left side','',F2,'ext_left'),
     ('fuel','04-TG200-fuel-and-fire-protection','TG200 fuel and fire protection','',F3,'fuel'),('oil','05-TG200-oil-and-vent','TG200 oil, vent and buffer air','',F3,'oil'),('cooling','06-TG200-cooling','TG200 cooling','',F3,'cooling'),('control','07-TG200-control-and-sensors','TG200 control, ignition and sensors','',F3,'control'),
     ('rear','18-TG200-rear-speed-probes','TG200 rear speed probes at the slotted lock nut','','Other parts hidden. Each probe runs inside an exhaust strut. The clearances here are tight and need detail design.','rear'),('rotor','08-TG200-rotor-and-speed-sensing','TG200 rotating parts and speed sensing','','Sensors are drawn in blue. The rear speed probes are in a separate picture.','rotor'),('exploded','09-TG200-exploded','TG200 core and alternator, exploded view',R,'Top row: parts that stand still. Bottom row: rotating parts and the fire shroud. Systems and small fasteners left out.','exploded'),
     ('tg400_hero','14-TG400-cutaway-labelled','TG400 turbogenerator, cutaway',R,F1,'hero'),('tg400_ext_right','15-TG400-complete-right-side','TG400 complete machine, right side','',F2,'ext_right'),('tg400_ext_left','16-TG400-complete-left-side','TG400 complete machine, left side','',F2,'ext_left')]
    for src,dst,t,r,foot,lab in J: frame(o+src+'.png',o+dst+'.png','TurboGen2 '+t,V+'.'+(' '+r if r else ''),pins(lab,src),foot)
    for n,s,t in (('10','side','side view of the cutaway'),('11','compressor','inlet, front bearing and compressor'),('12','hot','combustor and turbine'),('13','alternator','alternator, carbon sleeve removed')): frame(o+s+'.png',o+f'{n}-TG200-{s}.png','TurboGen2 TG200, '+t,V+'. '+R)
    a=Image.open(o+'side.png').convert('RGB');b=Image.open(o+'tg400_side.png').convert('RGB')
    a=a.resize((int(a.width/1.41421356),int(a.height/1.41421356)),Image.LANCZOS);W=a.width+b.width;c=Image.new('RGB',(W,b.height+120),b.getpixel((3,3)))
    c.paste(a,(0,(b.height-a.height)//2));c.paste(b,(a.width,0));d=ImageDraw.Draw(c)
    M=[json.load(open(f'{__import__("pathlib").Path(__file__).resolve().parents[2]}/turbogen2-design-r3-systems/{t}-systems-r3.json'))['mass'] for t in ('TG200','TG400')]
    for x,t,m in ((a.width//2,'TG200, 200 kW',M[0]),(a.width+b.width//2,'TG400, 400 kW',M[1])): d.text((x,b.height+20),f"{t}, dry engine {m['dry_engine_kg']:.0f} kg, with radiator {m['dry_with_radiator_kg']:.0f} kg",font=f('SemiBold',44),fill=INK,anchor='ma')
    c.save(o+'cmp.png');frame(o+'cmp.png',o+'17-TG200-TG400-same-scale.png','TG200 and TG400 at the same scale',V+'. '+R,foot='Power is the design target. Mass is the Design Revision 3 estimate without fluids.')
