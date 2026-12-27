import sys
from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
f=lambda w,s:ImageFont.truetype(F%w,s)
BG=(238,241,243);INK=(28,38,48);MUT=(90,102,114)
def frame(src,dst,title,sub,parts=None,foot=''):
    im=Image.open(src).convert('RGB');W,H=im.size;top=190;rows=0
    if parts:cols=4;rows=-(-len(parts)//cols)
    bot=(rows*58+130) if parts else 90
    c=Image.new('RGB',(W,H+top+bot),BG);c.paste(im,(0,top));d=ImageDraw.Draw(c)
    d.text((70,50),title,font=f('SemiBold',58),fill=INK);d.text((70,126),sub,font=f('Regular',34),fill=MUT)
    if parts:
        for i,(t,x,y,bx,by) in enumerate(parts,1):
            x,y,bx,by=[v*1.3 for v in(x,y,bx,by)];y+=top;by+=top
            d.line((x,y,bx,by),fill=(255,255,255),width=8);d.line((x,y,bx,by),fill=INK,width=3)
            d.ellipse((x-8,y-8,x+8,y+8),fill=INK,outline=(255,255,255),width=2)
            d.ellipse((bx-27,by-27,bx+27,by+27),fill=(255,255,255),outline=INK,width=3)
            d.text((bx,by),str(i),font=f('SemiBold',30),fill=INK,anchor='mm')
            k=i-1;cx=70+(k//rows)*((W-100)//4);cy=top+H+40+(k%rows)*58
            d.text((cx+40,cy),str(i),font=f('SemiBold',31),fill=INK,anchor='ra');d.text((cx+58,cy),t,font=f('Regular',31),fill=INK)
    d.text((70,c.height-62),foot,font=f('Regular',28),fill=MUT)
    c.save(dst)
import json
V='Design Revision 2, first-pass concept, not for manufacture'
R='Red faces are cut metal.'
o='out/'
def pins(name,dst=None):
    """label list for frame(): point from the renderer, bubble at a set offset; both in display pixels (1/1.3 of the picture)"""
    P=json.load(open(o+(dst or name)+'.pts.json'));return[(t,x/1.3,y/1.3,x/1.3+a,y/1.3+b) for (t,(a,b)),(x,y) in zip(json.load(open(f'labels_{name}.json')),P)]
F1='Blade shapes, blade roots, auxiliary boxes and pipe routing are placeholders drawn for this picture.'
if __name__=='__main__':
    frame(o+'hero.png',o+'01-TG200-cutaway-labelled.png','TurboGen2 TG200 turbogenerator, cutaway',V+'. '+R,pins('hero'),F1)
    frame(o+'exploded.png',o+'03-TG200-exploded.png','TurboGen2 TG200, exploded view',V+'. '+R,pins('exploded'),'Top row: parts that stand still. Bottom row: rotating parts and the fire shroud. Small fasteners left out.')
    frame(o+'back.png',o+'11-TG200-fire-zone-and-services.png','TurboGen2 TG200, fire zone and services',V+'.',pins('back'),F1)
    for n,s,t in [('02','side','side view of the cutaway'),('04','rotor','rotating parts'),('05','hot','combustor and turbine'),('06','compressor','inlet, front bearing and compressor'),('07','alternator','alternator, carbon sleeve removed'),('08','exterior','exterior')]:
        frame(o+s+'.png',o+f'{n}-TG200-{s}.png','TurboGen2 TG200, '+t,V+'.'+(' '+R if s not in("exterior","rotor") else ''))
    frame(o+'tg400_hero.png',o+'09-TG400-cutaway-labelled.png','TurboGen2 TG400 turbogenerator, cutaway',V+'. '+R,pins('hero','tg400_hero'),F1)
    a=Image.open(o+'side.png').convert('RGB');b=Image.open(o+'tg400_side.png').convert('RGB')
    a=a.resize((int(a.width/1.41421356),int(a.height/1.41421356)),Image.LANCZOS);W=a.width+b.width;c=Image.new('RGB',(W,b.height+120),b.getpixel((3,3)))
    c.paste(a,(0,(b.height-a.height)//2));c.paste(b,(a.width,0));d=ImageDraw.Draw(c)
    d.text((a.width//2,b.height+20),'TG200, 200 kW, 45,000 rpm, 135 kg',font=f('SemiBold',44),fill=INK,anchor='ma')
    d.text((a.width+b.width//2,b.height+20),'TG400, 400 kW, 31,820 rpm, 331 kg',font=f('SemiBold',44),fill=INK,anchor='ma')
    c.save(o+'cmp.png');frame(o+'cmp.png',o+'10-TG200-TG400-same-scale.png','TG200 and TG400 at the same scale',V+'. '+R,foot='Power is the design target. Mass is the Design Revision 2 estimate for one dry machine.')
