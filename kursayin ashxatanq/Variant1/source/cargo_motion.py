"""Cargo-handling analogy followed by the actual Variant 1 kinematics.
Run python3 source/cargo_motion.py --voice-model /path/to/hy_AM-gor-medium.onnx --cache /tmp/cargo-build
Uses Pillow, matplotlib for DejaVu, piper-tts, ffmpeg and ffprobe, as in the other lessons.
"""
import argparse
from functools import lru_cache
import json
from math import cos, sin, pi, hypot
from pathlib import Path
import subprocess
import wave

from PIL import Image, ImageDraw
import model as M
import calc as C
from video_build import synthesize, timestamp
from video_draw import font

ROOT=Path(__file__).resolve().parents[1]
DEST=ROOT/'video'
W,H,FPS=1600,900,24
SCENES=[]


def shot(key,title,kind,*lines):
    SCENES.append(dict(key=key,title=title,kind=kind,speech=' '.join(lines),lines=lines))


shot('compare','Եթե բեռը գլանակներն են տանում, սողնակն ի՞նչ է անում։','Երկու տարբեր շարժում',
     'Տես ձախ կողմում, թե ինչպես են ռոլիկները բեռը տանում դեպի աջ։',
     'Իսկ աջ կողմում քո սողնակը միայն իջնում ու բարձրանում է։',
     'Քո գծագրում սողնակից դեպի ռոլիկները կապ ցույց տրված չէ։',
     'Ուրեմն ինչո՞ւ են երկուսն էլ հիշատակվում ներածության մեջ։')

shot('drive','Ո՞վ է բեռնահարթակը առաջ տանում։','Բեռնախցիկի օրինակը   /   Ներածություն, էջ 3',
     'Ռոլիկը հենց գլանակն է։',
     'Նայիր գլանակի դեղին նշանին։ Երբ այն վերևում է, շարժվում է դեպի աջ։',
     'Շարժաբեր գլանակի մակերևույթը շփման շնորհիվ առաջ է տանում բեռնահարթակը։',
     'Տեղ հասնելուց հետո հարթակը պահելու համար արդեն սևեռիչներ են պետք։')

shot('stop','Իսկ ե՞րբ է կարճ ուղղաձիգ շարժում պետք։','Պայմանական օրինակ   /   Փոխակրիչի կանգնակ',
     'Հիմա մի պահ նայենք փոխակրիչի օրինակին։',
     'Երկու գլանակների արանքում տեսնում ես նարնջագույն կանգնակը։',
     'Բեռնահարթակը մոտենում է, հասնում կանգնակին ու կանգ է առնում։',
     'Քանի դեռ կանգնակը բարձր է, ճանապարհը փակ է։')

shot('release','Կանգնակն իջավ։ Բեռը կշարժվի՞։','Պայմանական օրինակ   /   Շարժումները դիտենք առանձին',
     'Հիմա գլանակները տեղում պահենք ու իջեցնենք միայն կանգնակը։',
     'Տես, ճանապարհը բացվեց, բայց հարթակը մնաց տեղում։',
     'Հիմա պտտենք գլանակները։ Ահա, հարթակն անցավ։',
     'Երբ այն արդեն անցել է, կանգնակը կարող է նորից բարձրանալ։')

shot('crank','Ինչպե՞ս է քո մեխանիզմը ստանում այդ շարժումը։','Քո գծագիրը   /   Թերթ 1   •   Դանդաղեցված շարժում',
     'Վերադառնանք քո առաջին թերթին։ Հետևիր աջ կողմի կարմիր շուռտվիկին։',
     'Այն պտտվում է ու երկար շարժաթևով ճոճում մանուշակագույն լծակը։',
     'Լծակի մյուս ծայրից կապույտ շարժաթևը շարժում է սողնակը։',
     'Երկու ուղղորդիչների արանքում սողնակը կարող է շարժվել միայն վեր ու վար։')

shot('match','Որտե՞ղ կարող էր պետք գալ F-ի շարժումը։','Մտովի համեմատություն   /   Սարքերի միացումը տրված չէ',
     'Հիմա կողք կողքի նայիր քո սողնակին ու օրինակին։',
     'Պատկերացրու, որ սողնակն իջնելիս իր հետ իջեցնում է կանգնակը։',
     'Այդ դեպքում կարճ ուղղաձիգ շարժումը ճանապարհ կբացեր շատ ավելի երկար հորիզոնական շարժման համար։',
     'Յոթանասուն միլիմետրը սողնակի ընթացքն է։ Հարթակի անցած ճանապարհը մեր խնդրում տրված չէ։')

shot('load','Եթե միացված սարքը չգիտեմ, ի՞նչն եմ հաշվում։','Քո առաջադրանքը   /   Դիրք 2   •   Թերթ 1',
     'Քո առաջադրանքում սողնակին միացված սարքի փոխարեն տրված է դրա դիմադրության կորը։',
     'Երկրորդ դիրքում սողնակն արդեն իջել է մոտ քառասունվեց ամբողջ չորս միլիմետր։',
     'Այդ տեղաշարժի դիմաց գրաֆիկից ստանում ես վեց հազար ութ հարյուր վաթսուն նյուտոն։',
     'Սա սողնակին հակազդող ուժն է։ Դրանով ու սողնակի արագությամբ գտնում ես լիսեռի բեռնվածությունը։')

shot('answer','Ինչպե՞ս ասեմ պաշտպանությանը։','Պատասխան առաջին դեմքով   /   Ներածություն, էջ 3',
     'Բեռնախցիկի օրինակում շարժաբեր գլանակները տեղափոխում են բեռնահարթակը, իսկ սևեռիչները պահում են այն իր տեղում։',
     'Իմ վեցօղակ մեխանիզմը լիսեռի պտույտը փոխակերպում է սողնակի ուղղաձիգ շարժման։',
     'Փոխակրիչի կանգնակը նման շարժման կիրառության օրինակ է։',
     'Թե կոնկրետ ինչ սարք է միացված իմ սողնակին, առաջադրանքում նշված չէ։')


def narration(cache,voice_model):
    entries=synthesize(SCENES,voice_model,cache,1.01)
    for e in entries:
        cues=e['captions']
        e['phrases']=[]
        index=0
        for phrase in e['lines']:
            e['phrases'].append(cues[index]['start'])
            words=[]
            while len(words)<len(phrase.split()):
                words.extend(cues[index]['text'].split())
                index+=1
            assert words==phrase.split(),e['key']
        assert index==len(cues)
        e['phrases'].append(cues[-1]['end'])
        print(e['key'], [round(t,2) for t in e['phrases']],flush=True)
    (cache/'speech.json').write_text(json.dumps(entries,ensure_ascii=False))
    return entries

INK='#123738'
BODY='#29494d'
DIM='#4e706f'
WHITE='#ffffff'
PAPER='#f7f8f2'
GREEN='#087760'
MINT='#def0e9'
BLUE='#1c5d9c'
TEAL='#0b676b'
PALE='#ecf2f0'
RED='#bc4227'
ORANGE='#ed793c'
YELLOW='#ffd064'
PLUM='#764d8f'
BORDER='#c9dbd5'
S=2


def clamp(t):
    return max(0.,min(t,1.))


def move(t,a,b):
    u=clamp((t-a)/(b-a))
    return u*u*(3-2*u)


def phase(e,t):
    times=e['phrases']
    k=min(3,sum(t>=v for v in times[1:-1]))
    return k+clamp((t-times[k])/(times[k+1]-times[k]))


class Pen:
    def __init__(self,im,cx=0,cy=0,scale=1):
        self.im=im
        self.d=ImageDraw.Draw(im)
        self.x,self.y,self.s=cx,cy,scale

    def pt(self,x,y):
        return round((self.x+x*self.s)*S),round((self.y+y*self.s)*S)

    def size(self,a):
        return max(1,round(a*self.s*S))

    def rect(self,x1,y1,x2,y2,c,r=0,outline=None,w=1):
        self.d.rounded_rectangle([self.pt(x1,y1),self.pt(x2,y2)],radius=round(r*self.s*S),
                                 fill=c,outline=outline,width=self.size(w))

    def dot(self,x,y,r,c,outline=None,w=1):
        self.d.ellipse([self.pt(x-r,y-r),self.pt(x+r,y+r)],fill=c,outline=outline,width=self.size(w))

    def poly(self,pts,c):
        self.d.polygon([self.pt(*v) for v in pts],fill=c)

    def line(self,a,b,c,w=3):
        self.d.line([self.pt(*a),self.pt(*b)],fill=c,width=self.size(w))

    def rod(self,a,b,c,w=12):
        self.line(a,b,c,w)
        for x,y in [a,b]:self.dot(x,y,w*.5,c)

    def guide(self,a,b,c=DIM,w=2):
        n=max(1,int(hypot(b[0]-a[0],b[1]-a[1])/14))
        def pos(k):return tuple(x+(y-x)*k/n for x,y in zip(a,b))
        for k in range(n):self.line(pos(k),pos(k+.54),c,w)

    def arrow(self,a,b,c,w=6,tip=19):
        dx,dy=b[0]-a[0],b[1]-a[1]
        n=hypot(dx,dy)
        if n<3:return
        h=min(tip,n*.45)
        dx,dy=dx*h/n,dy*h/n
        x,y=b[0]-dx,b[1]-dy
        self.line(a,(x+.14*dx,y+.14*dy),c,w)
        self.poly([b,(x+.55*dy,y-.55*dx),(x-.55*dy,y+.55*dx)],c)

    def label(self,x,y,s,size=29,c=INK,bold=True,space=0,anchor='mm',halo=0):
        f=font(self.size(size),bold)
        if space:
            width=f.getlength(s)/S/self.s
            if width>space:f=font(self.size(size*space/width),bold)
        self.d.text(self.pt(x,y),s,font=f,fill=c,anchor=anchor,
                    stroke_width=round(halo*self.s*S),stroke_fill=WHITE)

    def pill(self,x,y,w,s,fg=INK,bg=PALE,size=26):
        self.rect(x-w/2,y-27,x+w/2,y+27,bg,13)
        self.label(x,y,s,size,fg,True,w-25)


@lru_cache(2)
def base(split):
    im=Image.new('RGB',(W*S,H*S),PAPER)
    p=Pen(im)
    for left,right in ([(44,784),(816,1556)] if split else [(44,1556)]):
        p.rect(left,144,right,722,WHITE,22,BORDER,2)
        for x in range(left+25,right-13,30):p.line((x,158),(x,704),'#f4f7f5',1)
        for y in range(168,710,30):p.line((left+13,y),(right-13,y),'#f4f7f5',1)
    p.rect(0,746,W,H,'#103537')
    return im


RADIUS=48
WHEELS=tuple(sorted(k*(84+112*i) for k in (-1,1) for i in range(6)))


def pallet(p,x):
    # All longitudinal coordinates refer to the leading edge of the pallet.
    a=x-420
    p.rect(a,-34,x,-1,'#195b61',5,INK,2.5)
    p.rect(a+3,-33,x-3,-24,'#3f8486',3)
    for i in range(4):p.rect(a+16+i*102,-21,a+96+i*102,-7,'#113c47',3)
    p.rect(a+17,-202,x-17,-35,'#e0af6c',8,'#855531',3)
    p.rect(a+21,-199,x-21,-186,'#f7d499',3)
    p.rect(a+22,-51,x-22,-36,'#b68048',2)
    p.line((a+210,-200),(a+210,-45),'#ba874e',2)
    p.rect(a+193,-200,a+227,-166,'#edca91')
    for k in (a+61,x-77):
        p.rect(k,-202,k+16,-35,INK,2)
        p.rect(k+3,-201,k+7,-37,'#376665')
        p.rect(k-3,-88,k+19,-70,'#d7ddcf',3,INK,2)
    p.rect(a+129,-150,x-129,-87,'#fff6e5',6)
    p.label(a+210,-118,'ԲԵՌ',31,'#76502e')


def conveyor(p,front,drop=None,turn=0,focus=False,locks=False):
    # System seen from the side. At the upper tangent v = R*omega.
    # The two orange vertical end stops belong to different examples.
    for a,b in [(-702,-38),(38,702)]:
        p.rect(a,29,b,111,'#c2d3d4',10,'#77999d',2)
        p.rect(a+3,88,b-3,107,'#9eb9bd',5)
        for x in (a+20,b-20):p.dot(x,99,4,'#46777a')
    for x in WHEELS:
        y=RADIUS
        p.dot(x,y,RADIUS,'#2f5667','#173f4f',2)
        p.dot(x,y,43,'#9ec8d3')
        p.dot(x,y,39,'#5791ab')
        p.dot(x,y,32,'#407996')
        for i in range(3):
            a=turn+i*2*pi/3
            p.rod((x+9*sin(a),y-9*cos(a)),(x+31*sin(a),y-31*cos(a)),'#74a9bc',8)
        p.dot(x,y,13,'#194854')
        p.dot(x,y,7,'#d5e7e5')
        p.dot(x+33*sin(turn),y-33*cos(turn),7.5,YELLOW,'#66491e',1.5)
    if focus:p.dot(308,48,52,None,GREEN,4)
    if drop is not None:
        h=-57+94*drop
        for x in (-36,25):
            p.rect(x,48,x+11,161,'#466363',4)
            p.rect(x+1,55,x+8,151,'#91b0ac',3)
        p.rect(-25,h,25,h+155,ORANGE,5,'#983d20',3)
        p.rect(-19,h+4,19,h+13,'#ffbd84',2)
        p.rect(-14,h+33,14,h+95,'#d6562e',5)
        p.dot(0,h+127,9,'#f7c990','#7e3724',3)
    if locks:
        for x in (front+10,front-430):p.rect(x-10,-21,x+10,13,RED,3)
    pallet(p,front)


def transport(p,e,q):
    k=e['key']
    cx=800
    cy=466
    bed=Pen(p.im,cx,cy)
    if k=='drive':
        u=move(q,.12,2.98)
        front=-235+865*u
        # At the beginning of the close explanation the dot is near the top.
        conveyor(bed,front,turn=(front+235)/RADIUS-2.1,focus=q<2.28,locks=q>3.40)
        p.label(800,192,'Բեռնահարթակի շարժումը',32,GREEN)
        p.arrow((560,226),(1040,226),GREEN,8,26)
        if q<3:
            p.line((1108,572),(1108,609),BLUE,3)
            p.pill(1108,638,402,'Շարժաբեր գլանակ','#124e71','#deedf4')
            p.label(436,636,'Պտույտ → ուղիղ շարժում',29,INK)
        else:
            p.pill(1086,644,539,'Հասավ տեղին → ամրացում',RED,'#fcece2')
            p.label(395,620,'Տեղափոխել և պահել',29,INK)
            p.label(395,663,'Երկու տարբեր գործառույթ',24,DIM,False)
        return
    if k=='stop':
        front=-245+220*move(q,1.96,2.88)
        drop=0
        heading='Բարձր կանգնակ    •    Փակ ճանապարհ'
        bottom='Կանգնակ'
        state='Տեղում է' if q<1.96 else 'Մոտենում է' if q<2.86 else 'Կանգ առավ'
    else:
        front=-25+640*move(q,2.04,2.99)
        drop=move(q,.24,.95)-move(q,3.16,3.91)
        if q<1:heading='Իջնում է միայն կանգնակը'
        elif q<2:heading='Ճանապարհն ազատ է    •    Հարթակը դեռ տեղում է'
        elif q<3:heading='Պտտվում են գլանակները    •    Հարթակն անցնում է'
        else:heading='Հարթակն անցավ    •    Կանգնակը վերադառնում է'
        bottom='Կանգնակ'
        state='Տեղում է' if q<2 else 'Անցնում է' if q<3 else 'Անցավ'
    conveyor(bed,front,drop=drop,turn=(front+245)/RADIUS)
    p.label(800,194,heading,34,INK,True,1370)
    p.pill(800,689,251,bottom,RED,'#fce9dc')
    p.label(344,648,'Բեռնահարթակ',25,DIM,False)
    p.label(344,687,state,29,GREEN)
    if k=='release' and 2<=q<3:
        p.arrow((530,240),(1080,240),GREEN,7,22)
    if k=='stop' or q<2:
        p.guide((870,466),(1250,466),DIM)
        p.label(1180,356,'Գլանային ուղի',26,DIM,False)
        p.line((1180,381),(1180,448),DIM,2)
    if k=='release' and not (1<=q<=3):
        a,b=(608,690) if q<1 else (690,608)
        p.arrow((965,a),(965,b),RED,7,18)
    if k=='stop' and q>=2.88:p.dot(775,445,30,None,RED,4)


def geometry(j):
    return M.position(M.TH0-45*j,M.POS[round(j)%8]['C'])


def linkage(p,j,x,y,z,focus='',force=False):
    model=geometry(j)
    def xy(v):return x+z*v[0],y-z*v[1]
    points={k:xy(v) for k,v in dict(model,A=M.A,D=M.D).items() if k in ['A','B','C','D','E','F']}
    a=points['A']
    p.dot(*a,z*M.ABS,None,'#95b7ad',2)
    for k in ('A','D'):
        sx,sy=points[k]
        p.poly([(sx-18,sy+22),(sx,sy-7),(sx+18,sy+22)],'#aac5be')
        p.line((sx-22,sy+22),(sx+22,sy+22),INK,3)
        for i in range(-2,3):p.line((sx+i*8,sy+23),(sx+i*8-5,sy+30),INK,2)
    fx,fy=points['F']
    upper=xy(M.F0)[1]
    lower=xy(M.F0p)[1]
    for dx in (-28,28):p.rect(fx+dx-3,upper-26,fx+dx+3,lower+25,'#527c7a',2)
    p.rect(fx-22,fy-18,fx+22,fy+18,ORANGE,6,'#993720',3)
    p.poly([points[k] for k in 'CDE'],'#efe8f7')
    for edge,color in [('AB',RED),('BC',GREEN),('CD',PLUM),('DE',PLUM),('CE',PLUM),('EF',BLUE)]:
        u,v=[points[k] for k in edge]
        if edge in focus:p.rod(u,v,'#ffe3a3',25)
        p.rod(u,v,color,6 if edge=='CE' else 11)
    for key,(xx,yy) in points.items():
        p.dot(xx,yy,8,WHITE,INK,3)
        dx,dy=dict(A=(0,50),D=(-29,-5),B=(23 if xx>a[0] else -22,-25 if yy<a[1]+10 else 22),
                   C=(8,-29),E=(-31,-4),F=(-52,3))[key]
        p.label(xx+dx,yy+dy,key,25,INK,True,halo=2)
    if not force:
        sx=fx+139
        p.guide((fx+36,upper),(sx+15,upper))
        p.guide((fx+36,lower),(sx+15,lower))
        p.arrow((sx,upper),(sx,lower),RED,4,14)
        p.arrow((sx,lower),(sx,upper),RED,4,14)
        p.label(sx+25,(upper+lower)/2,'70 մմ',27,RED,True,0,'lm',2)
    else:
        v=clamp(j/2)
        p.arrow((fx+66,fy-52),(fx+66,fy+51),BLUE,7)
        p.label(fx+102,fy,'vF',25,BLUE)
        p.arrow((fx+186,fy+50),(fx+186,fy+50-116*v),RED,7)
        p.label(fx+219,fy,'Fᵣ',27,RED)
    return (M.F0[1]-model['F'][1])*M.MU*1000


def split_scene(p,e,q):
    k=e['key']
    if k=='match':
        # This is a comparison of end positions. The stop stays retracted
        # until the entire pallet has cleared it. No drive connection is drawn.
        j=(M.PHI_W/45)*move(q,1.04,1.97)
        h=(M.F0[1]-geometry(j)['F'][1])/M.H
        front=-25+646*move(q,2.13,2.94)
        conveyor(Pen(p.im,414,460,.486),front,drop=h,turn=(front+25)/RADIUS)
        p.pill(414,198,442,'Փոխակրիչի օրինակ',RED,'#fce9dc')
        p.pill(1186,198,431,'Քո մեխանիզմը',GREEN,MINT)
        linkage(p,j,1043,255,1.58)
        p.arrow((485,535),(485,608),RED,7,21)
        p.label(414,654,'Կանգնակը ճանապարհ է բացում',26,RED,True,695)
        if q>2:p.arrow((196,302),(618,302),GREEN,7,21)
        p.label(1193,674,'F-ը իջնում է 70 մմ',26,RED)
        return
    right=k=='answer'
    u=move(q,.01,1.02) if not right else move(q,.03,.81)
    angle=8*move(q,.88,2.20) if not right else 8*move(q,.98,2.32)
    front=-236+840*u
    if right and q>2.13:
        # Switch views only after the pallet has passed the centre.
        conveyor(Pen(p.im,414,475,.486),front,drop=move(q,2.45,2.91),
                 turn=(front+236)/RADIUS)
    else:
        conveyor(Pen(p.im,414,475,.486),front,turn=(front+236)/RADIUS,locks=right and .84<q<2.13)
    p.pill(414,199,523,'Բեռնախցիկի օրինակը' if not right or q<=2.13 else 'Փոխակրիչի օրինակը',BLUE,'#e2eff5')
    p.pill(1186,199,435,'Քո գծագիրը',GREEN,MINT)
    p.arrow((192,298),(631,298),GREEN,9,27)
    linkage(p,angle,1043,255,1.58)
    if right and q>2.13:
        p.label(414,648,'Կանգնակ՝ որպես օրինակ',29,RED)
    else:
        p.label(414,616,'Գլանակները տեղափոխում են',29,BLUE,True,690)
        p.label(414,667,'Բեռնահարթակը շարժվում է դեպի աջ',24,DIM,False,675)
    p.label(1185,675,'F սողնակն ուղղաձիգ է շարժվում',26,RED,True,685)


def mechanism(p,q,t):
    j=8*((t/9.45)%1)
    foc=['AB','BC CD DE CE','EF',''][min(3,int(q))]
    linkage(p,j,338,212,1.93,foc)
    notes=[
        ('AB','Շուռտվիկ','Լրիվ պտույտ',RED),
        ('BC → CDE','Շարժաթև և ճոճալծակ','Լծակը ճոճվում է D-ի շուրջ',PLUM),
        ('EF','Շարժաթև','Շարժումը փոխանցվում է F-ին',BLUE),
        ('F','Սողնակ','Ուղղորդիչը պահում է ուղղությունը',RED)]
    for m,(key,title,note,col) in enumerate(notes):
        active=m==min(3,int(q))
        y=212+m*128
        p.rect(886,y-45,1512,y+61,MINT if active else PALE,18)
        p.rect(886,y-38,893,y+54,col if active else BORDER,3)
        p.label(913,y-12,key,24,col,True,133,'lm')
        p.label(1064,y-12,title,27,INK,True,421,'lm')
        p.label(1064,y+27,note,22,BODY,False,421,'lm')


def force(p,q):
    j=2*move(q,.78,1.83)
    s=linkage(p,j,313,197,1.68,force=q>=2.04)
    p.pill(450,665,480,'Տեղաշարժը՝ '+C.n(s,1)+' մմ',GREEN,MINT,27)
    p.label(1181,192,'Դիմադրության ուժը, Ն',29,INK)
    def xy(x,f):return 902+x*8,555-f*.038
    for z in range(0,71,10):
        p.guide(xy(z,0),xy(z,8100),BORDER)
        p.label(*xy(z,-655),z.__str__(),21,DIM,False)
    p.line(xy(0,0),xy(0,8280),INK,3)
    p.line(xy(0,0),xy(72,0),INK,3)
    p.label(884,555,'0',22,DIM,False,0,'rm')
    p.label(1186,614,'Սողնակի տեղաշարժը, մմ',23,DIM,False)
    pts=[xy(i*.5,M.FMAX*M.fre_shape(i/140)) for i in range(141)]
    for u,v in zip(pts,pts[1:]):p.line(u,v,TEAL,5)
    p.guide(xy(0,7800),xy(58.8,7800))
    p.label(886,259,'7800',22,DIM,False,0,'rm')
    if j>0:
        value=M.FMAX*M.fre_shape(s/70) if j<2 else C.MP[2]['Fr']
        x,y=xy(s,value)
        p.guide((x,555),(x,y),RED,3)
        p.guide((902,y),(x,y),RED,3)
        p.dot(x,y,10,YELLOW,RED,3)
        if q>=1.80:
            p.label(885,y,'6860',25,RED,True,0,'rm')
            p.pill(x,506,148,'46,4 մմ',RED,'#ffe8d9',23)
    if q>=2:p.pill(1186,667,603,'Fᵣ = 6860 Ն   ↑     vF ≈ 0,732 մ/վ   ↓',RED,'#fce9dc')
    else:p.pill(1186,667,562,'Աշխատանքային ընթացք',GREEN,MINT)


def frame(e,t,overall):
    q=phase(e,t)
    k=e['key']
    im=base(k in ('compare','match','answer')).copy()
    p=Pen(im)
    p.label(52,36,e['kind'],25,GREEN,True,1370,'lm')
    p.label(1546,36,str(e['index']).zfill(2)+' / 08',24,DIM,True,0,'rm')
    p.label(50,94,e['title'],43,INK,True,1493,'lm')
    if k in ('compare','match','answer'):split_scene(p,e,q)
    elif k=='crank':mechanism(p,q,t)
    elif k=='load':force(p,q)
    else:transport(p,e,q)
    p.rect(0,746,W,752,'#44716c')
    p.rect(0,746,overall*W,752,YELLOW)
    caption=next((c['text'] for c in e['captions'] if c['start']<=t<c['end']),'')
    lines=caption.splitlines()
    assert len(lines)<=2
    for i,line in enumerate(lines):p.label(800,825+(2*i+1-len(lines))*25,line,35,WHITE,False,1470)
    return im.resize((W,H),Image.Resampling.BILINEAR)



def render(job):
    e,path,total=job
    clip=path/(e['key']+'.mp4')
    cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24',
         '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264',
         '-threads','2','-preset','veryfast','-crf','21','-g',str(2*FPS),'-pix_fmt','yuv420p',str(clip)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for k in range(round(FPS*e['duration'])):
            t=k/FPS
            img=frame(e,t,(e['start']+t)/total)
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError(clip)
    print('Պատրաստ է',e['key'],flush=True)
    return clip


def encode(cache,entries):
    from concurrent.futures import ProcessPoolExecutor
    total=0
    meta=';FFMETADATA1\ntitle=Գլանակներն ու սողնակը\n'
    vtt='WEBVTT\n\n'
    chapters=[]
    with wave.open(str(cache/'voice.wav'),'wb') as dest:
        for i,e in enumerate(entries):
            e['index']=i+1
            e['start']=total
            chapters.append(dict(title=e['title'],start=round(total,3),speech=e['speech']))
            for c in e['captions']:
                vtt+=f'{timestamp(total+c["start"])} --> {timestamp(total+c["end"])}\n{c["text"]}\n\n'
            total+=e['duration']
            meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(1000*e["start"])}\nEND={round(1000*total)}\ntitle={e["title"]}\n'
            with wave.open(e['audio']) as src:
                rate=src.getframerate()
                if not i:dest.setparams((1,2,rate,0,'NONE','not compressed'))
                dest.writeframes(bytes(2*round(rate*.28))+src.readframes(src.getnframes()))
                gap=round(rate*total)-dest.getnframes()
                assert gap>0
                dest.writeframes(bytes(gap*2))
    (cache/'meta').write_text(meta)
    with ProcessPoolExecutor(max_workers=3) as pool:
        clips=list(pool.map(render,[(e,cache,total) for e in entries]))
    (cache/'concat').write_text(''.join("file '"+c.name+"'\n" for c in clips))
    name='cargo-rollers'
    path=DEST/(name+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','1','-i',str(cache/'concat'),
                    '-i',str(cache/'voice.wav'),'-i',str(cache/'meta'),'-map','0:v','-map','1:a',
                    '-map_metadata','2','-map_chapters','2','-c:v','copy','-af','volume=-1dB',
                    '-c:a','aac','-b:a','96k','-ar','44100','-metadata:s:a:0','language=hye',
                    '-movflags','+faststart',str(path)],check=True)
    assert path.stat().st_size<99_000_000
    (DEST/(name+'.hy.vtt')).write_text(vtt.rstrip()+'\n')
    (DEST/(name+'.json')).write_text(json.dumps(dict(duration=round(total,3),chapters=chapters),ensure_ascii=False,indent=2)+'\n')
    cover=dict(entries[0],captions=[])
    frame(cover,2.35,0).save(DEST/(name+'.jpg'),quality=92)
    print('Տևողություն',total)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--voice-model',type=Path,required=True)
    args=parser.parse_args()
    args.cache.mkdir(parents=True,exist_ok=True)
    encode(args.cache,narration(args.cache,args.voice_model))
