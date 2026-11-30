"""Code-native animated teaching diagrams for hydraulics labs 6–10."""
from __future__ import annotations
from functools import lru_cache
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

W,H=1280,720
PAPER='#f7f7ef';INK='#263e32';MUTED='#65745a';LINE='#dce2d2';GREEN='#346448';BLUE='#438b92';GOLD='#b99b54';RED='#b96745'

@lru_cache(None)
def font(size=24,bold=False):
    import matplotlib
    path=Path(matplotlib.get_data_path())/'fonts/ttf'/('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
    return ImageFont.truetype(str(path),size)

def wrap(text,size,width,bold=False):
    lines=[]
    for paragraph in str(text).split('\n'):
        current=''
        for word in paragraph.split():
            new=(current+' '+word).strip()
            if current and font(size,bold).getlength(new)>width:
                lines.append(current);current=word
            else:current=new
        lines.append(current)
    return lines

def text(d,xy,value,size=24,color=INK,bold=False):
    d.text(xy,str(value),font=font(size,bold),fill=color)

def block(d,xy,value,size,width,color=INK,bold=False,gap=7):
    x,y=xy
    for row in wrap(value,size,width,bold):
        text(d,(x,y),row,size,color,bold);y+=size+gap
    return y

def arrow(d,a,b,color=GREEN,width=3):
    d.line((*a,*b),fill=color,width=width)
    angle=math.atan2(b[1]-a[1],b[0]-a[0]);r=11
    d.polygon([b,(b[0]-r*math.cos(angle-.45),b[1]-r*math.sin(angle-.45)),(b[0]-r*math.cos(angle+.45),b[1]-r*math.sin(angle+.45))],fill=color)

def dashed(d,a,b,color=LINE,width=1):
    length=math.dist(a,b)
    for i in range(0,int(length),13):
        t=i/length;u=min(1,(i+6)/length)
        d.line((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[0]+u*(b[0]-a[0]),a[1]+u*(b[1]-a[1])),fill=color,width=width)

def pipe(d,box,phase=0,narrow=False,rough=False):
    x,y,w,h=box
    d.rectangle((x,y,x+w,y+h),fill='#e5efdf',outline=GREEN,width=3)
    if narrow:
        d.polygon([(x+w*.42,y),(x+w*.5,y+h*.25),(x+w*.65,y+h*.25),(x+w*.74,y),(x+w,y),(x+w,y+h),(x+w*.74,y+h),(x+w*.65,y+h*.75),(x+w*.5,y+h*.75),(x+w*.42,y+h)],fill='#e0ebe0',outline=GREEN)
    if rough:
        for xx in range(int(x+5),int(x+w-3),19):
            d.polygon([(xx,y),(xx+5,y+7),(xx+10,y)],fill='#8fa574')
            d.polygon([(xx,y+h),(xx+5,y+h-7),(xx+10,y+h)],fill='#8fa574')
    for j in range(5):
        xx=x+((j/5+phase*.13)%1)*w
        arrow(d,(xx,y+h/2),(min(xx+34,x+w),y+h/2),BLUE,3)

def pipe_diagram(d,box,phase,lab,stage):
    x,y,w,h=box;xx=x+40;ww=w-80;cy=y+h*.58
    pipe(d,(xx,cy,ww,55),phase,rough=lab in (6,7))
    levels=[(xx+80,y+80),(xx+ww-80,y+132)]
    for tap,level in levels:
        d.rectangle((tap-9,level,tap+9,cy),fill='#d9e9cf',outline='#719c6c',width=2)
        d.line((tap-15,level,tap+15,level),fill=GREEN,width=3)
        dashed(d,(tap-38,level),(xx+ww+12,level),'#9bab8b')
    arrow(d,(xx+ww-5,y+84),(xx+ww-5,y+131),RED,2)
    text(d,(xx+ww+4,y+95),'h',22,RED)
    text(d,(xx+67,cy+70),'1',20,MUTED);text(d,(xx+ww-88,cy+70),'2',20,MUTED)
    dashed(d,(xx+80,cy+100),(xx+ww-80,cy+100),'#91a180')
    text(d,(xx+ww/2-22,cy+66),'ℓ',26,MUTED)
    label='Խորդուբորդություն → շփում → կորուստ' if lab==6 else 'Երկայնական կորուստ՝ նույն d-ով հատվածում'
    block(d,(x+25,y+12),label,20,w-50,MUTED)
    text(d,(x+25,y+h-29),'Պարզեցված սխեմա · չափերը մասշտաբով չեն',15,MUTED)

def local_diagram(d,box,phase,stage):
    x,y,w,h=box
    block(d,(x+25,y+12),'Ձևի փոփոխություն → հորձանուտներ',20,w-50,MUTED)
    xx=x+45;cy=y+145
    # Sudden enlargement: the small-section velocity is explicitly identified.
    d.polygon([(xx,cy),(xx+205,cy),(xx+205,cy-40),(xx+535,cy-40),(xx+535,cy+100),(xx+205,cy+100),(xx+205,cy+60),(xx,cy+60)],fill='#e5efdf',outline=GREEN,width=3)
    for j in range(5):
        p=(j/5+phase*.18)%1
        arrow(d,(xx+15+p*160,cy+30),(xx+42+p*160,cy+30),BLUE,3)
    for side in [-1,1]:
        oy=cy+30+side*44
        d.arc((xx+220,oy-17,xx+285,oy+17),20+phase*180,315+phase*180,fill=RED,width=2)
    arrow(d,(xx+330,cy+30),(xx+400,cy+30),BLUE,3)
    text(d,(xx+50,cy+80),'v₁',24,BLUE);text(d,(xx+420,cy+112),'v₂',24,BLUE)
    text(d,(xx+55,cy-43),'d₁',23,MUTED);text(d,(xx+420,cy-78),'d₂',23,MUTED)
    block(d,(x+25,y+h-63),'ξ-ն համեմատելիս նույն հղման արագությունն է պետք։',18,w-50,RED)

def orifice_diagram(d,box,phase,stage):
    x,y,w,h=box;tx=x+50;ty=y+55
    block(d,(x+25,y+10),'Ճնշման էներգիայից՝ շիթի շարժում',20,w-50,MUTED)
    d.rectangle((tx,ty,tx+150,ty+210),fill='#e1eee5')
    d.line([(tx,ty-20),(tx,ty+210),(tx+150,ty+210),(tx+150,ty-20)],fill=GREEN,width=3)
    d.line((tx,ty+30,tx+150,ty+30),fill=BLUE,width=3)
    cy=ty+120;d.line((tx+150,cy-9,tx+150,cy+9),fill=PAPER,width=6)
    origin=tx+163
    if stage==8:
        # Exterior cylindrical nozzle: internal contraction and full-section exit.
        d.rectangle((tx+150,cy-16,tx+220,cy+16),fill='#e2ede2',outline=GREEN,width=2)
        d.polygon([(tx+151,cy-10),(tx+170,cy-5),(tx+218,cy-13),(tx+218,cy+13),(tx+170,cy+5),(tx+151,cy+10)],fill='#a4c8b8')
        origin=tx+220
        text(d,(tx+169,cy-49),'p < pմթ',17,RED)
    else:
        d.line((tx+151,cy,origin,cy),fill=BLUE,width=9)
        dashed(d,(origin,cy-17),(origin,cy+17),RED,1)
    text(d,(origin-3,cy+14),'O',16,MUTED)
    # Ballistic jet, in an explanatory diagram rather than a measured trajectory.
    points=[(origin+t*280,cy+100*t*t) for t in [i/60 for i in range(61)]]
    d.line(points,fill=BLUE,width=7)
    for j in range(5):
        t=(j/5+phase*.2)%1
        cx=origin+t*280;yy=cy+100*t*t
        d.ellipse((cx-4,yy-4,cx+4,yy+4),fill='#a2cebe')
    arrow(d,(tx+55,ty+33),(tx+55,cy),GOLD,2);text(d,(tx+17,ty+79),'H',25,GOLD)
    dashed(d,(origin,cy),(origin+280,cy),'#acb99e')
    arrow(d,(origin,cy-28),(origin+280,cy-28),MUTED,2);text(d,(origin+135,cy-58),'x',23,MUTED)
    arrow(d,(origin+292,cy),(origin+292,cy+100),MUTED,2);text(d,(origin+303,cy+43),'y',23,MUTED)
    text(d,(x+25,y+h-29),'Պարզեցված սխեմա · իրական չափումներ չեն',15,MUTED)

def hammer_diagram(d,box,phase,stage):
    x,y,w,h=box;xx=x+40;cy=y+132;ww=w-100
    block(d,(x+25,y+12),'Արագ փակումը ստեղծում է ճնշման ալիք',20,w-50,MUTED)
    d.rectangle((xx,cy,xx+ww,cy+54),fill='#e5eee1',outline=GREEN,width=3)
    d.line((xx+ww,cy-16,xx+ww,cy+71),fill=RED,width=7)
    text(d,(xx+ww-75,cy-47),'Փական',16,RED)
    wave=xx+ww*(1-((phase*.6)%1))
    d.rectangle((wave-6,cy+2,wave+6,cy+52),fill='#c78556')
    arrow(d,(wave-15,cy+27),(max(xx+10,wave-80),cy+27),RED,4)
    text(d,(xx+ww/2-80,cy+72),'T = 2ℓ / C',25,GREEN)
    gy=cy+155;d.line((xx,gy,xx+ww,gy),fill=LINE,width=2)
    pts=[]
    for i in range(150):
        t=i/149;pts.append((xx+ww*t,gy-29*math.sin(t*math.pi*6+phase*math.pi*2)*math.exp(-t*.7)))
    d.line(pts,fill=RED,width=3)
    text(d,(xx,gy+33),'p(t) · իդեալական լրիվ պարբերություն՝ 4ℓ/C',15,MUTED)

def frame(lab,scene,phase=1,progress=0):
    im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im)
    q=scene.get('question_index')
    text(d,(40,20),f'ՀԻԴՐԱՎԼԻԿԱ / ԼԱԲՈՐԱՏՈՐ {lab["number"]}',16,GREEN,True)
    tag=f'ՊԱՇՏՊԱՆՈՒԹՅԱՆ ՀԱՐՑ {q+1}' if q is not None else 'ԲԱՑԱՏՐՈՒԹՅՈՒՆ ԵՎ ՓՈՐՁ'
    text(d,(825,20),tag,15,MUTED)
    size=31
    while len(wrap(scene['title'],size,1200,True))>2 and size>22:size-=1
    title_end=block(d,(40,54),scene['title'],size,1200,INK,True,gap=5)
    if title_end>144:raise ValueError(f'Title overflow: {scene["id"]}')
    d.line((40,143,1240,143),fill=LINE,width=1)
    box=(40,162,710,340)
    d.rounded_rectangle((40,162,750,502),radius=15,fill='#edf0e4',outline='#dce3d1',width=1)
    diagram=scene.get('diagram','summary')
    if diagram in ('roughness','friction','meter','summary'):
        pipe_diagram(d,box,phase,lab['number'],scene.get('stage',0))
    elif diagram=='local':local_diagram(d,box,phase,scene.get('stage',0))
    elif diagram=='orifice':orifice_diagram(d,box,phase,scene.get('stage',0))
    elif diagram=='hammer':hammer_diagram(d,box,phase,scene.get('stage',0))
    else:raise ValueError(f'Unknown diagram: {diagram}')
    text(d,(790,164),'ՀԻՇԵԼՈՒ ՀԱՄԱՐ',15,GREEN,True)
    bullets=scene.get('bullets',[])[:3];size=23
    while sum(len(wrap(b,size,408))*(size+7)+20 for b in bullets)>282 and size>17:size-=1
    yy=202
    for bullet in bullets:
        d.ellipse((790,yy+9,796,yy+15),fill='#91a66f')
        yy=block(d,(811,yy),bullet,size,420,INK,gap=7)+18
    if yy>510:raise ValueError(f'Bullet overflow: {scene["id"]}')
    formula=scene.get('formula') or 'Չափել → հաշվարկել → համեմատել → բացատրել'
    fs=31
    while len(wrap(formula,fs,1140))>2 and fs>18:fs-=1
    rows=wrap(formula,fs,1140)
    if len(rows)>2:raise ValueError(f'Formula overflow: {scene["id"]}')
    d.rounded_rectangle((40,519,1240,602),radius=10,fill='#e6ecda')
    start=529 if len(rows)>1 else 540
    block(d,(64,start),formula,fs,1140,GREEN,gap=4)
    # Last 106px reserved for readable burned-in Armenian captions.
    d.rounded_rectangle((25,615,1255,704),radius=7,fill='#eef0e6')
    d.rectangle((0,H-5,int(W*max(0,min(1,progress))),H),fill='#99aa7d')
    return im
