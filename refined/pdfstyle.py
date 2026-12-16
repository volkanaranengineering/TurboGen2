"""Rebuild the report and engineering summaries from completed T-MATS exports."""
from pathlib import Path
import math,csv,json,os
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
os.chdir(Path(__file__).resolve().parent)
for name,font in [('R','calibri'),('B','calibrib'),('L','calibril'),('M','consola')]:
    fm.registerFont(TTFont(name,'C:/Windows/Fonts/'+font+'.ttf'))
def read(p):
    with open(p,encoding='utf-8-sig') as f:return [{a:float(b) for a,b in r.items()} for r in csv.DictReader(f)]
def write(p,r):
    with open(p,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
ks=[200,400]
W=595;H=842
ink='#112D42';teal='#006E6D';blue='#2065A2';orange='#AC4D22';gray='#486174';paper='#F0F5F7';white='#FFFFFF';rule='#D4E1E6'
def document(name,title,heading):
    global pdf,page,banner
    pdf=Canvas('TurboGen2_'+name+'.pdf',pagesize=(W,H))
    pdf.setTitle('TurboGen2 | '+title)
    page=0
    banner=heading
def rect(x,y,w,h,color):
    pdf.setFillColor(HexColor(color));pdf.rect(x,H-y-h,w,h,stroke=0,fill=1)
def line(x,y,u,v,c=rule,w=.6):
    pdf.setStrokeColor(HexColor(c));pdf.setLineWidth(w);pdf.line(x,H-y,u,H-v)
def text(x,y,s,size=11,font='R',color=ink,align='left'):
    s=str(s);pdf.setFont(font,size);pdf.setFillColor(HexColor(color))
    if align=='right':x-=fm.stringWidth(s,font,size)
    if align=='center':x-=fm.stringWidth(s,font,size)/2
    if x+fm.stringWidth(s,font,size)>W-18 or x<18:print('EDGE',page,s)
    pdf.drawString(x,H-y,s)
def para(y,s,x=38,w=519,sz=11.3,c=gray):
    for st in simpleSplit(s,'R',sz,w):
        text(x,y,st,sz,'R',c);y+=sz*1.32
    return y
def sub(y,s):text(38,y,s,15,'B')
page=0
def start(tag,title,lead):
    global page
    if page:pdf.showPage()
    page+=1;rect(0,0,W,6,teal)
    text(38,34,'TURBOGEN2    /    '+banner,9,'B',teal)
    text(557,34,tag.upper(),9,'M',gray,'right');line(38,45,557,45)
    text(38,84,title,26,'B');para(109,lead)
    line(38,793,557,793);text(38,811,'T-MATS   /   16 DEC 2026      •      MEANLINE     /     COMP 02',8.5,'M',gray)
    text(557,811,'%02d'%page,10,'B',teal,'right')
def table(y,headers,rows,widths,ht=22,sz=10,marks=()):
    assert sum(widths)==519,sum(widths)
    for i,row in enumerate([headers]+rows):
        mark=i-1 in marks
        rect(38,y,519,ht,ink if i==0 else '#DCF1ED' if mark else paper if i%2 else white)
        x=38
        for j,(col,w) in enumerate(zip(row,widths)):
            font='B' if i==0 or mark else 'R'
            fs=sz if i else min(sz,9.7)
            if fm.stringWidth(str(col),font,fs)>w-9:print('CELL',page,col,w)
            text(x+6 if not j else x+w-6,y+ht*.67,col,fs,font,white if i==0 else teal if mark else ink,'left' if not j else 'right');x+=w
        y+=ht
    line(38,y,557,y);return y
def note(y,title,s):
    rect(38,y,519,68,paper);rect(38,y,3,68,teal);text(50,y+18,title,11.5,'B',teal);para(y+34,s,50,493,10.3)
def graph(x,y,w,h,series,lo,hi,tmax,dec=0):
    for q in [0,.5,1]:
        yy=y+h*(1-q);line(x,yy,x+w,yy);text(x-6,yy+3,f'{lo+(hi-lo)*q:.{dec}f}',8.4,'R',gray,'right')
    for i in range(6):
        xx=x+i*w/5;text(xx,y+h+13,f'{tmax*i/5:g}',8.5,'R',gray,'center')
    for pts,col in series:
        pdf.setStrokeColor(HexColor(col));pdf.setLineWidth(1.5);p=pdf.beginPath()
        for j,(a,b) in enumerate(pts):
            xx=x+w*a/tmax;yy=y+h*(hi-b)/(hi-lo)
            if not (lo<=b<=hi):raise ValueError((page,b,lo,hi))
            (p.moveTo if not j else p.lineTo)(xx,H-yy)
        pdf.drawPath(p)
def metric(y,k,v,label):
    x=38+265*k;rect(x,y,254,73,ink);text(x+14,y+33,v,21,'B',white);text(x+14,y+55,label,10,'R','#BEE5E4')


