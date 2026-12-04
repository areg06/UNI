"""Render the figures for the Armenian variant 1 reducer lesson (Pillow, PyMuPDF)."""
from functools import lru_cache
import math
from pathlib import Path
import xml.etree.ElementTree as ET

from video_lesson import CHAPTERS

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1600, 900
NAVY = '#142e3c'
INK = '#173744'
MUTED = '#4d6871'
TEAL = '#137c72'
TEAL_PALE = '#d6efe5'
BLUE = '#225e93'
BLUE_PALE = '#e0ebfa'
GOLD = '#ac5b17'
GOLD_PALE = '#faecd8'
PAPER = '#fffef9'
RULE = '#cedbd5'
BG = '#f0f3ec'
@lru_cache(None)
def font(size, bold=False):
    name = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        pass
    try:
        import matplotlib
        path = Path(matplotlib.get_data_path()) / 'fonts/ttf' / name
        return ImageFont.truetype(str(path), size)
    except (ImportError, OSError):
        return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', size)


def label(d, xy, value, size=26, color=INK, bold=False, anchor='lm', width=None):
    value = str(value)
    while width and size > 14 and font(size, bold).getlength(value) > width:
        size -= 1
    d.text(xy, value, font=font(size, bold), fill=color, anchor=anchor)


def lines(value, width, size, bold=False):
    result = []
    for paragraph in str(value).splitlines():
        row = ''
        for word in paragraph.split():
            test = row + ' ' + word if row else word
            if row and font(size, bold).getlength(test) > width:
                result.append(row)
                row = word
            else:
                row = test
        if row:
            result.append(row)
    return result


def text_box(d, value, rect, size, color, bold=False):
    x, y, right, bottom = rect
    while size >= 16:
        wrapped = lines(value, right-x, size, bold)
        step = round(size * 1.42)
        if len(wrapped)*step <= bottom-y and all(font(size, bold).getlength(s) <= right-x for s in wrapped):
            break
        size -= 1
    for row in wrapped:
        label(d, (x, y), row, size, color, bold, anchor='lt')
        y += step


def arrow(d, start, end, color=TEAL, width=5, head=14):
    d.line((start, end), fill=color, width=width)
    theta = math.atan2(end[1]-start[1], end[0]-start[0])
    d.polygon([end] + [(end[0]-head*math.cos(theta+a), end[1]-head*math.sin(theta+a))
                        for a in (-.48,.48)], fill=color)


def dimension(d, x1, x2, y, text, color=INK):
    for x in (x1, x2):
        d.line((x, y-9, x, y+9), fill=color, width=2)
    arrow(d, (x1+14,y), (x1,y), color, 2, 10)
    arrow(d, (x1,y), (x2,y), color, 2, 10)
    label(d, ((x1+x2)/2,y-23), text, 23, color, True, 'mm', width=max(240, x2-x1-12))


def progress(t, start=0, finish=1):
    return min(1, max(0, (t-start)/(finish-start)))


def strip(d, text, color=TEAL):
    d.line((35,506,873,506), fill=RULE, width=2)
    label(d, (36,535), text, 23, color, True, width=838)


def heading(d, title):
    label(d, (35,42), title, 30, INK, True, width=840)


def gear(d, cx, cy, r, teeth, angle, color, fill):
    # Four flanks per tooth; the dashed-looking inner line is the pitch circle.
    # The circles meet at the pitch point, independently of the schematic flank shape.
    addendum = 2*r/teeth
    points = []
    for i in range(teeth):
        for offset, radius in ((-.5, r-1.18*addendum),(-.24,r+addendum),
                               (.17,r+addendum),(.44,r-1.18*addendum)):
            theta = angle+(i+offset)*math.tau/teeth
            points.append((cx+radius*math.cos(theta),cy+radius*math.sin(theta)))
    d.polygon(points, fill=fill)
    d.line(points+[points[0]], fill=color, width=2, joint='curve')
    inner = .72*r
    d.ellipse((cx-inner,cy-inner,cx+inner,cy+inner),outline=color,width=2)
    for i in range(3):
        theta = angle+math.tau*i/3
        d.line((cx,cy,cx+.61*r*math.cos(theta),cy+.61*r*math.sin(theta)), fill=color, width=3)
    for a in range(0,360,12):
        d.arc((cx-r,cy-r,cx+r,cy+r),a,a+6,fill=color,width=2)
    hole = max(6,r*.12)
    d.ellipse((cx-hole,cy-hole,cx+hole,cy+hole),fill=PAPER,outline=color,width=3)


@lru_cache(None)
def sketch_crop():
    with Image.open(ROOT/'eskiz_review.png') as source:
        w,h=source.size
        result=source.crop((int(.024*w),int(.108*h),int(.69*w),int(.799*h))).convert('RGB')
    result.thumbnail((514,390),Image.Resampling.LANCZOS)
    return result


def drive(im, d, focus, t):
    if focus == 'task':
        heading(d, 'Երկաստիճան համառանցք ռեդուկտոր')
        sketch=sketch_crop()
        im.paste(sketch, (28,90))
        for i,(name,value) in enumerate([('Մուտքի պտուտաթիվ','7950 պտ/ր'),
                                         ('Ելքի պտուտաթիվ','490 պտ/ր'),('Ելքի հզորություն','12 կՎտ')]):
            y=112+124*i
            label(d,(562,y),name,22,MUTED)
            label(d,(562,y+43),value,38,TEAL if i else BLUE,True,width=304)
            d.line((562,y+78,864,y+78),fill=RULE,width=2)
        strip(d,'Տարբերակ 1-ի էսքիզը')
    elif focus == 'route':
        heading(d, 'Պտույտի անցումը լիսեռներով')
        # Same orientation as the A3: input/output on right, intermediate on left.
        for x,yt,yb in [(325,120,397),(580,86,200),(580,313,434)]:
            d.line((x,yt,x,yb),fill=INK,width=10)
        label(d,(608,91),'III · ելք',24,TEAL,True)
        label(d,(608,436),'I · մուտք',24,BLUE,True)
        label(d,(175,264),'II · միջանկյալ',23,MUTED,True,anchor='mm')
        for x,y,w,h,col,fill in [(580,347,101,49,BLUE,BLUE_PALE),(325,347,409,48,TEAL,TEAL_PALE),
                                  (325,160,105,36,TEAL,TEAL_PALE),(580,160,405,34,GOLD,GOLD_PALE)]:
            d.rectangle((x-w/2,y-h/2,x+w/2,y+h/2),fill=fill,outline=col,width=3)
        points=[(580,430),(580,347),(325,347),(325,160),(580,160),(580,86)]
        for i,(a,b) in enumerate(zip(points,points[1:])):
            portion = progress(t, i/6, (i+1)/6)
            if portion > 0:
                end=(a[0]+(b[0]-a[0])*portion,a[1]+(b[1]-a[1])*portion)
                arrow(d,a,end,TEAL,5,13)
        label(d,(780,203),'II աստիճան',21,GOLD,True,anchor='mm')
        label(d,(727,349),'I աստիճան',21,BLUE,True)
        strip(d,'Մուտքը և ելքը նույն երկրաչափական առանցքի վրա են։')
    elif focus == 'efficiency':
        heading(d,'Հզորության կորուստների շղթան')
        items=[('Առանցքակալ', '0,99'),('Ատամնազույգ','0,98'),('Առանցքակալ','0,99'),
               ('Ատամնազույգ','0,98'),('Առանցքակալ','0,99')]
        for i,(name,value) in enumerate(items):
            x=35+i*172;active=t >= i*.15
            col=(BLUE if i%2 else TEAL) if active else MUTED
            d.rounded_rectangle((x,137,x+142,258),radius=12,fill=(BLUE_PALE if i%2 else TEAL_PALE) if active else BG)
            label(d,(x+71,169),name,19,col,anchor='mm',width=132)
            label(d,(x+71,217),value,33,col,True,'mm')
            if i<4:label(d,(x+157,195),'×',25,MUTED,anchor='mm')
        label(d,(42,347),'Ընդհանուր ՕԳԳ',26,MUTED)
        label(d,(42,412),'93,19 %',55,TEAL,True)
        d.rounded_rectangle((396,371,845,411),radius=10,fill=GOLD_PALE)
        d.rounded_rectangle((396,371,396+max(13,449*.9319*t),411),radius=10,fill=TEAL)
        strip(d,'Կորուստները հաշվի առնելու համար ելքի հզորությունը բաժանում ենք η-ի։')
    else:
        heading(d,'Երկու աստիճանների իրական փոխանցման թվերը')
        for i,(title,z1,z2,value) in enumerate([('I · շեղատամ',37,156,'4,2162'),('II · ուղղատամ',33,127,'3,8485')]):
            x=42+440*i
            label(d,(x,103),title,25,TEAL if not i else BLUE,True)
            gear(d,x+60,250,32,z1,t*.7,TEAL,TEAL_PALE)
            gear(d,x+60+32+32*z2/z1,250,32*z2/z1,z2,-t*.7*z1/z2+math.pi/z2,BLUE,BLUE_PALE)
            label(d,(x,425),f'{z2} / {z1} = {value}',31,INK,True)
        strip(d,'u = u₁ × u₂ ≈ 16,2260')


def bars(d, title, rows, maximum, unit, t, colors=None):
    heading(d,title)
    max_text=f'{maximum:g}'.replace('.',',')
    label(d,(862,87),f'{max_text} {unit}',20,MUTED,anchor='rm')
    for i,(name,value,shown) in enumerate(rows):
        y=121+i*116
        color = (colors or [BLUE,TEAL,GOLD])[i]
        label(d,(39,y),name,24,INK,True)
        label(d,(862,y),f'{shown} {unit}',25,color,True,'rm')
        d.rounded_rectangle((40,y+25,862,y+49),radius=8,fill=BG)
        width=822*value/maximum*progress(t, .15*i, min(1,.7+.15*i))
        if width>2:d.rounded_rectangle((40,y+25,40+width,y+49),radius=8,fill=color)


def shafts(d, focus, t):
    names=['I · մուտք','II · միջանկյալ','III · ելք']
    charts={
        'speeds':('Պտուտաթիվը լիսեռից լիսեռ',[7950,1885.58,489.95],['7950','1885,58','489,95'],8000,'պտ/ր','Յուրաքանչյուր աստիճանում արագությունը բաժանվում է փոխանցման թվին։'),
        'powers':('Փոխանցվող հզորությունը',[12.7512,12.3712,12.0026],['12,7512','12,3712','12,0026'],13,'կՎտ','Վերջնական հզորությունը բավարարում է 12 կՎտ պահանջը։'),
        'torques':('Ոլորող մոմենտները՝ ըստ տետրի',[15313,64620.86,248144.1],['15 313','64 620,86','248 144,1'],250000,'Ն·մմ','Դանդաղընթաց լիսեռը փոխանցում է ամենամեծ ոլորող մոմենտը։')}
    if focus in charts:
        title,values,shown,maximum,unit,foot=charts[focus]
        bars(d,title,list(zip(names,values,shown)),maximum,unit,t)
        strip(d,foot)
    elif focus=='shaft_diameter':
        heading(d,'Նվազագույնից մինչև ընտրված տրամագիծ')
        for i,(minimum,actual) in enumerate([('19,83',25),('25,44',30),('34,80',35)]):
            y=152+111*i
            label(d,(38,y),names[i],22,MUTED,True,width=190)
            for x1,x2,r in [(240,301,actual*.58),(301,389,actual*.77),(389,468,actual*.96),(468,533,actual*.77)]:
                d.rectangle((x1,y-r,x2,y+r),fill=BLUE_PALE,outline=BLUE,width=2)
            d.line((224,y,548,y),fill=TEAL,width=2)
            label(d,(571,y),f'{minimum}  →  {actual} մմ',28,TEAL,True,width=285)
        strip(d,'Առանցքակալի նստեցումը՝ d + 5 մմ, անիվինը՝ d + 10 մմ։')
    else:
        heading(d,'Առանցքակալների նստեցման չափերը')
        for i,(code,inner,outer,breadth) in enumerate([('36306',30,72,19),('36307',35,80,21),('308',40,90,23)]):
            x=160+289*i; y=240; r=outer*1.08
            label(d,(x,103),f'{names[i]}',22,MUTED,True,'mm')
            for radius,col,fill in [(r,TEAL,TEAL_PALE),(.81*r,TEAL,PAPER),(.58*r,TEAL,TEAL_PALE),(inner*1.08,TEAL,PAPER)]:
                d.ellipse((x-radius,y-radius,x+radius,y+radius),fill=fill,outline=col,width=2)
            for j in range(10):
                theta=j*math.tau/10+t*.15
                px=x+.7*r*math.cos(theta);py=y+.7*r*math.sin(theta)
                d.ellipse((px-r*.097,py-r*.097,px+r*.097,py+r*.097),fill=BLUE_PALE,outline=BLUE,width=2)
            label(d,(x,376),code,37,TEAL,True,'mm')
            label(d,(x,424),f'{inner} × {outer} × {breadth}',28,INK,anchor='mm')
        strip(d,'Չափերը՝ ներքին տրամագիծ × արտաքին տրամագիծ × լայնություն, մմ։')


def gear_pair(d, helical, focus, t):
    z1,z2 = (37,156) if helical else (33,127)
    d1,d2 = ('76,68','323,32') if helical else ('82,5','317,5')
    if focus.endswith('_forces'):
        force_figure(d,helical,t)
        return
    if focus.endswith('_size'):
        heading(d,'Բաժանարար տրամագիծ և պսակի լայնություն')
        widths = (85,80) if helical else (55,50)
        ds = (float(d1.replace(',','.')),float(d2.replace(',','.')))
        for i,(x,disp,val,b) in enumerate(zip((171,593),(d1,d2),ds,widths)):
            scale=1.42
            w=val*scale;h=b*scale;y=268
            tip_w=w+2*(2 if helical else 2.5)*scale
            d.rectangle((x-tip_w/2,y-h/2,x+tip_w/2,y+h/2),fill=TEAL_PALE if i==0 else BLUE_PALE,outline=TEAL if i==0 else BLUE,width=3)
            slant=h*math.tan(math.radians(15.20)) if helical else 0
            if helical and i==1:slant=-slant
            for tick in range(1,int((w-abs(slant))//15)):
                left=x-w/2+15*tick+max(0,-slant)
                draw_t=progress(t,0,.85)
                d.line((left,y-h/2,left+slant*draw_t,y-h/2+h*draw_t),fill=TEAL if i==0 else BLUE,width=2)
            for xx in (x-w/2,x+w/2):
                for yy in range(round(y-h/2-30),round(y+h/2+5),10):
                    d.line((xx,yy,xx,yy+5),fill=BLUE,width=1)
            label(d,(x,115),['Անվակ','Անիվ'][i],25,INK,True,'mm')
            dimension(d,x-w/2,x+w/2,y-h/2-32,f'd = {disp}')
            label(d,(x,y+h/2+43),f'b = {b} մմ',27,INK,True,'mm')
        strip(d,'Անվակը մեծ անիվից 5 մմ լայն է։')
        return
    if focus=='helix':
        heading(d,'Ինչպես է β-ն փակում 200 մմ միջառանցքը')
        x,y,w,h=77,159,257,242
        d.rectangle((x,y,x+w,y+h),fill=TEAL_PALE,outline=TEAL,width=3)
        slant=h*math.tan(math.radians(15.2))
        for i in range(7):
            xx=x+8+27*i
            d.line((xx,y,xx+slant*t,y+h*t),fill=TEAL,width=4)
        d.line((x+116,y-22,x+116,y+h+22),fill=BLUE,width=3)
        d.arc((x+116-112,y-112,x+116+112,y+112),74.8,90,fill=GOLD,width=6)
        label(d,(x+127,y+145),'β',34,GOLD,True)
        for i,(k,v) in enumerate([('Նորմալ մոդուլ','2 մմ'),('Ատամներ','37 + 156 = 193'),('Թեքության անկյուն','15,20°')]):
            py=135+i*117
            label(d,(416,py),k,21,MUTED)
            label(d,(416,py+47),v,34,TEAL if i==2 else INK,True)
        strip(d,'Շեղատամ զույգի երկու անիվների ատամների թեքություններն ունեն հակառակ ուղղություններ։')
        return
    heading(d,'Երկու բաժանարար շրջանների հպումը' if focus=='center' else 'Ատամների քանակն ու փոխանցման թիվը')
    r2=156;r1=r2*z1/z2; x1=181; x2=x1+r1+r2;y=246 if focus=='center' else 273
    gear(d,x1,y,r1,z1,t*.8,TEAL,TEAL_PALE)
    gear(d,x2,y,r2,z2,-t*.8*z1/z2+math.pi/z2,BLUE,BLUE_PALE)
    pin=x1+r1
    d.ellipse((pin-5,y-5,pin+5,y+5),fill=GOLD)
    if focus=='center':
        for x in (x1,x2):d.line((x, y+3,x,458),fill=INK,width=2)
        dimension(d,x1,x2,456,'a = 200 մմ')
        label(d,(566,165),'Հաշվարկային',23,MUTED)
        label(d,(566,214),'190,4 մմ',38,BLUE,True)
        label(d,(566,302),'Ընդունված',23,MUTED)
        label(d,(566,353),'200 մմ',42,TEAL,True)
        strip(d,'Երկու աստիճանների միջառանցքային հեռավորությունը նույնն է։')
    else:
        label(d,(559,155),'Անվակ',23,MUTED)
        label(d,(559,202),'z₁ = 33',37,TEAL,True)
        label(d,(559,292),'Անիվ',23,MUTED)
        label(d,(559,341),'z₂ = 127',37,BLUE,True)
        strip(d,'Նույն շրջագծային արագության դեպքում ավելի մեծ անիվը դանդաղ է պտտվում։')


def force_figure(d, helical,t):
    heading(d,'Կառչման ուժի բաղադրիչները')
    # Oblique view with a circular front face. At its leftmost pitch point
    # the tangent is vertical, the radius horizontal and the shaft oblique.
    cx,cy=327,282;r=108;dx,dy=69,-51
    for cx1,cy1 in [(cx+dx,cy+dy),(cx,cy)]:
        d.ellipse((cx1-r,cy1-r,cx1+r,cy1+r),fill=BLUE_PALE,outline=BLUE,width=3)
    for deg in range(-132,50,16):
        a=math.radians(deg);b=a+(.16 if helical else 0)
        d.line((cx+r*math.cos(a),cy+r*math.sin(a),cx+dx+r*math.cos(b),cy+dy+r*math.sin(b)),fill=BLUE,width=2)
    d.ellipse((cx-18,cy-18,cx+18,cy+18),fill=PAPER,outline=BLUE,width=3)
    tip=(cx-r,cy)
    vecs=[((0,149),BLUE,'Fₜ'),((151,0),TEAL,'Fᵣ')]
    if helical:vecs.append(((-98,73),GOLD,'Fₐ'))
    for i,((vx,vy),col,sym) in enumerate(vecs):
        amt=progress(t, .14*i, .55+.14*i)
        if amt>0:
            dest=(tip[0]+vx*amt,tip[1]+vy*amt)
            arrow(d,tip,dest,col,6,18)
            label(d,(tip[0]+vx+(14 if i<2 else -19),tip[1]+vy-13),sym,23,col,True)
    d.ellipse((tip[0]-5,tip[1]-5,tip[0]+5,tip[1]+5),fill=NAVY)
    values=('399,4','150,6','108,5') if helical else ('1566,6','570,2','0')
    for i,(name,v,col) in enumerate(zip(('Շրջագծային','Շառավղային','Առանցքային'),values,(BLUE,TEAL,GOLD))):
        y=132+i*110
        label(d,(548,y),name,22,MUTED)
        label(d,(548,y+44),v+' Ն',34,col,True)
    strip(d,'Սլաքները ցույց են տալիս բաղադրիչների ուղղությունները։')


def strength(d, focus, t):
    if focus=='material':
        heading(d,'Պողպատ 45 · Բրինելի կարծրություն')
        for i,(x,r,z,name,val,col,fill) in enumerate([
                (226,95,37,'Անվակ',190,TEAL,TEAL_PALE),
                (654,132,127,'Անիվ',167,BLUE,BLUE_PALE)]):
            gear(d,x,250,r,z,.18*t*(1 if i==0 else -1),col,fill)
            label(d,(x,85),name,23,MUTED,True,'mm')
            label(d,(x,427),f'{val} HB',38,col,True,'mm')
        strip(d,'Կարծրությունների տարբերությունը՝ 190 − 167 = 23 HB։')
        return
    contact = focus=='contact'
    heading(d,'Կոնտակտային լարումը ատամների մակերևույթին' if contact
            else 'Ծռման լարումը ատամի հիմքում')
    rows=[('I · շեղատամ',114.7,388.2),('II · ուղղատամ',329,367.3)] if contact else [
        ('I · անվակ',14,195.4),('I · անիվ',14.5,171.8),
        ('II · անվակ',69.8,195.4),('II · անիվ',73.4,171.8)]
    label(d,(39,91),'Լարումը և տվյալ մասի թույլատրելի սահմանը, Ն/մմ²',21,MUTED)
    for i,(name,actual,limit) in enumerate(rows):
        y=(163+150*i) if contact else (143+91*i)
        label(d,(39,y),name,23,INK,True)
        svalue=lambda n:f'{n:.1f}'.replace('.',',')
        label(d,(857,y),f'{svalue(actual)}  /  {svalue(limit)}',25,TEAL,True,'rm')
        start,end=41,850;bar_y=y+25
        d.rounded_rectangle((start,bar_y,end,bar_y+17),radius=5,fill=BG)
        length=(end-start)*actual/limit*progress(t,.07*i,.77+.07*i)
        if length>1:d.rounded_rectangle((start,bar_y,start+length,bar_y+17),radius=5,fill=TEAL)
        d.line((end,bar_y-4,end,bar_y+21),fill=GOLD,width=4)
    strip(d,'Յուրաքանչյուր սանդղակի վերջում տվյալ մասի թույլատրելի լարումն է։')


@lru_cache(None)
def drawing_geometry(stage):
    """Crop precisely the same region from the published drawing at each step."""
    import pymupdf
    ns='{http://www.w3.org/2000/svg}'
    tree=ET.parse(ROOT/'harmanadasum_A3.svg')
    outer=tree.getroot()
    groups=outer.find(ns+'g')
    visible={
        'axes':{'grid','axes'},
        'gear_boxes':{'grid','axes','gears'},
        'supports':{'grid','axes','gears','shafts','supports'},
        'housing':{'grid','axes','gears','shafts','supports','housing'},
    }[stage]
    accents={'axes':('axes',BLUE),'gear_boxes':('gears',TEAL),'supports':('supports',BLUE),
             'housing':('housing',GOLD)}
    active,col=accents[stage]
    for group in list(groups):
        layer=group.get('data-layer')
        if layer not in visible:
            groups.remove(group)
            continue
        # Small annotations in the sheet have their own larger labels in the film.
        for el in list(group):
            if el.tag==ns+'g' and el.find(ns+'text') is not None:
                group.remove(el)
            elif layer==active and el.get('stroke') and el.get('stroke')!='none':
                el.set('stroke',col)
                el.set('stroke-width',str(max(.68,float(el.get('stroke-width','.35')))))
    # Use a unitless viewBox for consistent mm-to-pixel placement with the labels.
    outer.set('width','420')
    outer.set('height','297')
    data=ET.tostring(outer,encoding='utf-8')
    with pymupdf.open(stream=data,filetype='svg') as doc:
        pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(3,3),clip=pymupdf.Rect(34,26,336,259))
        result=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    return result.resize((525,405),Image.Resampling.LANCZOS)


@lru_cache(None)
def full_crop():
    with Image.open(ROOT/'harmanadasum_A3.png') as src:
        w,h=src.size
        # Include the dimension between axes, the sheet title and shaft callouts.
        crop=src.crop((int(w*.078),int(h*.056),int(w*.797),int(h*.888))).convert('RGB')
    return crop.resize((525,428),Image.Resampling.LANCZOS)


# Paper millimetres, as specified by the preliminary A3 layout.
SUPPORT_CENTRES = [
    ('I', '₁', 210, 68.75, 133.5),
    ('II', '₂', 110, 69.25, 203.75),
    ('III', '₃', 210, 148.5, 202.75),
]

LAYOUT_DETAILS={
    'axes':('Առանցքագծերն ու մասշտաբը',
            [('Մասշտաբ','1 ։ 2'),('Իրականում','200 մմ'),('Թղթի վրա','100 մմ')],
            'Մուտքն ու ելքն աջում են, միջանկյալ լիսեռը՝ ձախում։'),
    'gear_boxes':('Ատամնանիվների արտաքին եզրագծերը',
                  [('I · շեղատամ','85 / 80 մմ'),('II · ուղղատամ','55 / 50 մմ'),('Բարձրությունը','պսակի լայնություն')],
                  'Եզրագծի լայնությունը գագաթային տրամագիծն է, բարձրությունը՝ պսակի լայնությունը։'),
    'supports':('Հենարանների կենտրոնները՝ թղթի վրա',
                [(f'{shaft} լիսեռ · A{sub} / B{sub}', f'{a:g} / {b:g} մմ'.replace('.', ','))
                 for shaft,sub,_,a,b in SUPPORT_CENTRES],
                'Ընտրված դիրքերը չափիր ցանցի ձախ ստորին անկյունից դեպի վեր։'),
    'housing':('Իրանի եզրագիծն ու պատերի հաստությունը',
               [('Իրանի պատ','8 մմ'),('Կափարիչի պատ','7 մմ'),('Շառավղային բացակ','5 մմ · ընդունված')],
               'Արտաքին և ներքին եզրագծերի միջև հեռավորությունը պատի հաստությունն է։'),
    'complete':('Տարբերակ 1-ի հարմարադասման գծագիրը',
                [('Թերթ','A3'),('Մասշտաբ','1 ։ 2'),('Միջառանցք','200 մմ')],
                'Չափանշումները ներկայացնում են իրական չափերը։'),
}


def layout(im,d,focus,t):
    title,pairs,foot=LAYOUT_DETAILS[focus]
    heading(d,title)
    final=full_crop() if focus=='complete' else drawing_geometry(focus)
    x,y=30,75
    im.paste(final,(x,y))
    # A wipe adds the next canonical layer to the previous drawing.
    prev={'gear_boxes':'axes','supports':'gear_boxes','housing':'supports'}.get(focus)
    if prev and t<1:
        cut=round(final.width*t)
        if cut<final.width:
            old=drawing_geometry(prev)
            im.paste(old.crop((cut,0,old.width,old.height)),(x+cut,y))
    if focus in ('axes','gear_boxes','supports'):
        # Convert the model's grid coordinates (origin at bottom left) to this crop.
        def point(grid_x,grid_y):
            return (x+(22+grid_x-34)*525/302, y+(279.5-grid_y-26)*405/233)
        if focus=='axes':
            for i,(gx,gy) in enumerate([(110,105),(210,105),(110,170),(210,170)]):
                if t >= i*.16:
                    px,py=point(gx,gy)
                    d.ellipse((px-7,py-7,px+7,py+7),fill=TEAL,outline=PAPER,width=2)
            for gx,text in [(110,'II'),(210,'I / III')]:
                px,py=point(gx,234)
                label(d,(px+9,py),text,18,INK,True)
            for gy,text in [(105,'y = 105'),(170,'y = 170')]:
                px,py=point(26,gy)
                label(d,(px,py-14),text,16,INK)
        elif focus=='supports':
            for _,sub,gx,a,b in SUPPORT_CENTRES:
                side=-1 if gx==110 else 1
                for name,gy in [('A'+sub,a),('B'+sub,b)]:
                    px,py=point(gx,gy)
                    if px > x+final.width*t:
                        continue
                    tip=px+side*47
                    d.line((px,py,tip,py),fill=TEAL,width=2)
                    d.ellipse((px-4,py-4,px+4,py+4),fill=TEAL,outline=PAPER,width=1)
                    label(d,(tip+side*4,py),name,18,INK,True,'rm' if side<0 else 'lm')
        elif t>.45:
            for gx,gy,text in [(110,105,'I'),(210,170,'II')]:
                px,py=point(gx,gy)
                label(d,(px+16,py),text,22,TEAL,True)
    d.line((577,93,577,461),fill=RULE,width=2)
    for i,(k,v) in enumerate(pairs):
        py=126+i*114
        label(d,(596,py),k,20,MUTED,width=280)
        label(d,(596,py+42),v,29,TEAL if i!=1 else BLUE,True,width=272)
    strip(d,foot)


def frame(scene, phase, scene_index):
    """Render a single RGB frame. phase is the local reveal fraction in [0, 1]."""
    t=progress(phase)
    im=Image.new('RGB',(W,H),BG)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,128),fill=NAVY)
    chapter=int(scene['chapter'])
    label(d,(44,36),f'ՏԱՐԲԵՐԱԿ 1   /   {CHAPTERS[chapter]}',22,'#a3d6c9',True,width=1425)
    label(d,(44,87),scene['title'],40,'#ffffff',True,width=1500)
    bx,by=33,157
    box=Image.new('RGB',(907,567),PAPER)
    fig=ImageDraw.Draw(box)
    focus=scene.get('focus',scene['id'])
    view=scene['view']
    if view=='drive':drive(box,fig,focus,t)
    elif view=='shafts':shafts(fig,focus,t)
    elif view in ('spur','helical'):gear_pair(fig,view=='helical',focus,t)
    elif view=='strength':strength(fig,focus,t)
    elif view=='layout':layout(box,fig,focus,t)
    else:raise ValueError(f'Unknown scene view: {view}')
    im.paste(box,(bx,by))
    d.rounded_rectangle((bx,by,bx+907,by+567),radius=4,outline=RULE,width=2)

    x=968; right=1567
    d.rounded_rectangle((x,by,right,by+567),radius=5,fill=PAPER,outline=RULE,width=2)
    d.rectangle((x+1,by+1,x+8,by+566),fill=TEAL)
    label(d,(x+35,207),'ԻՆՉՈ՞Ւ ԱՅՍ ՔԱՅԼԸ',22,TEAL,True)
    text_box(d,scene['note'],(x+35,253,right-27,468),34,INK,True)
    d.rounded_rectangle((x+29,489,right-25,687),radius=10,fill=TEAL_PALE)
    formula=scene['formula'].replace('    ','\n')
    text_box(d,formula,(x+50,511,right-43,673),31,INK)
    # Subtitles are mixed by the encoder in this dedicated, empty caption band.
    d.rectangle((0,770,W,H),fill=NAVY)
    return im
