"""Animated side and end views of the two-stage coaxial drive in assignment 2, row 1."""
import math

from PIL import Image, ImageDraw

import video_draw as paint

# A shaft keeps its colour in every side view, end view and readout.
INPUT, MIDDLE, OUTPUT = '#23669c', '#11756b', '#a65313'
INK, MUTED, PALE, PAPER = '#163642', '#4d666a', '#d6dfda', '#fffef9'
TINT = {INPUT: '#e0edf8', MIDDLE: '#dcefe8', OUTPUT: '#faebd6'}
RATIO1, RATIO2 = 156 / 37, 127 / 33
LEFT, RIGHT = 145, 266
UPPER, LOWER = 221, 344

# A persistent assembly at left gives each magnified explanation a location.
TITLES = {
    'overview': 'Շարժաբերի ամբողջ սխեման', 'input': 'Շարժիչն ու արագընթաց լիսեռը',
    'coaxial': 'Երկու լիսեռ՝ նույն առանցքագծի վրա', 'supports': 'Իրանը, հենարանները և լիսեռը',
    'first_mesh': 'Ստորին շեղատամ զույգը', 'intermediate': 'Միջանկյալ լիսեռի երկու անիվները',
    'second_mesh': 'Վերին ուղղատամ զույգը', 'output': 'Ելքային լիսեռից դեպի թիակ',
    'directions': 'Պտտման ուղղությունները', 'turn_count': 'Թիակի մեկ պտույտը',
    'balance': 'Թիակի բեռնվածքը', 'recap': 'Շարժիչից մինչև աշխատանքային մարմին',
}
CAPTIONS = {
    'overview': 'Կետը հետևում է փոխանցման ուղուն՝ շարժիչից դեպի թիակ։',
    'input': 'Խաչը նշում է անվակի ամրացումը լիսեռին։',
    'coaxial': 'Աջ կողմի լիսեռների ծայրերի միջև բացվածք կա։',
    'supports': 'Արտաքին օղակը հենվում է իրանին, ներքին օղակը պտտվում է լիսեռի հետ։',
    'first_mesh': 'Ստորին զույգում շարժումը աջից անցնում է ձախ։',
    'intermediate': 'Գունավոր նշանների պտտման անկյունը երկու անիվների համար նույնն է։',
    'second_mesh': 'Վերին զույգում շարժումը ձախից վերադառնում է աջ։',
    'output': 'Կցորդիչը ելքային և թիակի լիսեռները պտտում է միասին։',
    'directions': 'Երեք լիսեռներին էլ նայում ենք նույն ծայրից։',
    'turn_count': '«+» և «−» նշանները ցույց են տալիս ընտրված դիտակետից պտտման ուղղությունը։',
    'balance': 'Հաստատուն պտուտաթվի դեպքում բեռի դիմադրությունը հավասարակշռվում է։',
    'recap': 'Յուրաքանչյուր աստիճանում փոքր անվակն է պտտում մեծ անիվը։',
}
ROUTE = [
    ('motor', 'Շարժիչ', 'I լիսեռ'),
    ('first_mesh', 'Ստորին զույգ', '37 → 156 ատամ'),
    ('intermediate', 'Միջանկյալ լիսեռ', 'երկու անիվ միասին'),
    ('second_mesh', 'Վերին զույգ', '33 → 127 ատամ'),
    ('output', 'Կցորդիչ և թիակ', 'մոտ 490 պտ/ր'),
]
# Each leg of the power route begins and ends on a shaft or at a mesh.
PATH = [
    [(RIGHT, 448), (RIGHT, LOWER)],
    [(RIGHT, LOWER), (LEFT, LOWER)],
    [(LEFT, LOWER), (LEFT, UPPER)],
    [(LEFT, UPPER), (RIGHT, UPPER)],
    [(RIGHT, UPPER), (RIGHT, 94)],
]
FOCUSED = {
    'input': {'motor', 'input', 'input_pinion'}, 'coaxial': {'input', 'output_shaft'},
    'supports': {'housing', 'bearings', 'middle'},
    'first_mesh': {'lower', 'input', 'middle'}, 'intermediate': {'middle', 'middle_gears'},
    'second_mesh': {'upper', 'middle', 'output_shaft'},
    'output': {'output_shaft', 'coupling', 'blade'},
    'balance': {'output_shaft', 'coupling', 'blade'},
}


def label(draw, xy, text, size=23, color=INK, *, bold=False, anchor='lm', width=None):
    paint.label(draw, xy, text, size, color, bold, anchor, width)


def component_colour(colour, active):
    return (colour, TINT.get(colour, '#e3ebe6')) if active else ('#91a39f', '#f2f4ee')


def bearing(draw, x, y, active):
    dark = '#536b68' if active else '#92a19c'
    # The original assignment denotes a support with two short parallel
    # strokes. The cross is reserved for gears fixed to a shaft.
    for side in (-1, 1):
        px=x+side*9
        draw.line((px,y-7,px,y+7),fill=dark,width=3)


def rolling_face(draw, x, y, radius, height, angle, slope, colour, active):
    """A projected rotating cylinder. Its marker belongs to that shaft angle."""
    line, face = component_colour(colour, active)
    top, bottom = y-height/2, y+height/2
    draw.rectangle((x-radius, top, x+radius, bottom), fill=face, outline=line, width=2)
    # Representative tooth traces, visible only on the near half of the cylinder.
    # The opposite helix slopes are those of two parallel-axis mating wheels.
    count = 24 if radius > 40 else 12
    twist = slope / radius
    for tooth in range(count):
        theta = angle + math.tau*tooth/count
        if min(math.cos(theta-twist/2), math.cos(theta+twist/2)) <= 0:
            continue
        x1 = x + (radius-2)*math.sin(theta-twist/2)
        x2 = x + (radius-2)*math.sin(theta+twist/2)
        draw.line((x1, top+2, x2, bottom-2), fill=line, width=1)
    if math.cos(angle) > 0:
        px = x + (radius-3) * math.sin(angle)
        draw.ellipse((px-3, y-3, px+3, y+3), fill=line)
    draw.line((x-3, y-3, x+3, y+3), fill=INK, width=1)
    draw.line((x-3, y+3, x+3, y-3), fill=INK, width=1)


def propeller(draw, x, y, angle, active):
    line, face = component_colour(OUTPUT, active)
    # The Z-shaped working blade from the sheet, projected as it turns about its shaft.
    extent = 55 * math.cos(angle)
    depth = 8 * math.sin(angle)
    for side in (-1, 1):
        end = x+side*extent
        rise = side*depth
        draw.polygon([(x, y-3), (end, y-12*side+rise), (end, y+12*side+rise), (x, y+3)],
                     fill=face, outline=line, width=2)
    draw.ellipse((x-4, y-4, x+4, y+4), fill=line)


def side_view(draw, focus, angles, phase):
    full = focus in ('overview', 'recap', 'directions', 'turn_count')
    highlighted = FOCUSED.get(focus, set())

    def on(part):
        return full or part in highlighted

    # The assignment's lower stage, tall intermediate shaft and upper stage keep
    # their actual orientation. Pitch radii add to the shaft separation in each pair.
    shell = '#707f78' if on('housing') else '#a3b0a7'
    draw.rounded_rectangle((35, 160, 398, 405), 6, fill='#f7f8f1', outline=shell, width=2)
    for x in (51, 365):
        draw.rectangle((x, 405, x+19, 411), fill=shell)
    for x, top, bottom, colour, part in [
        (LEFT, 157, 409, MIDDLE, 'middle'), (RIGHT, 88, 271, OUTPUT, 'output_shaft'),
        (RIGHT, 296, 454, INPUT, 'input'),
    ]:
        stroke = component_colour(colour, on(part))[0]
        draw.line((x, top, x, bottom), fill=stroke, width=7)
    if focus == 'coaxial':
        for y in range(273, 295, 7):
            draw.line((RIGHT, y, RIGHT, y+3), fill=INK, width=2)
    for x, y in ((LEFT,160), (LEFT,405), (RIGHT,160), (RIGHT,263), (RIGHT,303), (RIGHT,405)):
        bearing(draw, x, y, on('bearings'))

    distance = RIGHT - LEFT
    low_pin = distance / (1 + RATIO1)
    up_pin = distance / (1 + RATIO2)
    a1, a2, a3 = angles
    rolling_face(draw, LEFT, LOWER, distance-low_pin, 29, a2, -8, MIDDLE, on('lower') or on('middle_gears'))
    rolling_face(draw, RIGHT, LOWER, low_pin, 33, a1, 8, INPUT, on('lower') or on('input_pinion'))
    rolling_face(draw, LEFT, UPPER, up_pin, 26, a2, 0, MIDDLE, on('upper') or on('middle_gears'))
    rolling_face(draw, RIGHT, UPPER, distance-up_pin, 24, a3, 0, OUTPUT, on('upper'))

    # Two coupling halves transmit 1:1 and carry the same witness line.
    line, face = component_colour(OUTPUT, on('coupling'))
    # Keep the characteristic tapered outline directly above the housing.
    draw.line([(RIGHT-21,157), (RIGHT-12,127), (RIGHT-5,127)],fill=line,width=2)
    draw.line([(RIGHT+21,157), (RIGHT+12,127), (RIGHT+5,127)],fill=line,width=2)
    for y in (130, 139):
        draw.rounded_rectangle((RIGHT-10,y,RIGHT+10,y+7),2,fill=face,outline=line,width=2)
        mark = RIGHT+7*math.sin(a3)
        if math.cos(a3) >= 0:
            draw.line((mark,y+2,mark,y+5),fill=line,width=2)
    propeller(draw, RIGHT, 95, a3, on('blade'))
    line, face = component_colour(INPUT, on('motor'))
    draw.rounded_rectangle((RIGHT-33, 437, RIGHT+33, 478), 6, fill=face, outline=line, width=3)
    draw.rectangle((RIGHT-18, 430, RIGHT+18, 437), fill=face, outline=line, width=2)
    for x in range(RIGHT-20, RIGHT+21, 8):
        draw.line((x,443,x,470), fill=line, width=2)
    draw.line((RIGHT-40,479,RIGHT+40,479), fill=line, width=3)

    for name, y, target in [('Թիակ',95,RIGHT-62),('Կցորդիչ',138,RIGHT-22),('Շարժիչ',458,RIGHT-38)]:
        label(draw,(39,y),name,18,MUTED,width=126)
        draw.line((155,y,target,y),fill=PALE,width=2)

    for x,y,symbol,col in [(RIGHT+23,181,'III',OUTPUT),(LEFT-38,280,'II',MIDDLE),(RIGHT+22,382,'I',INPUT)]:
        label(draw,(x,y),symbol,22,col,bold=True,anchor='mm')

    if focus in ('overview', 'recap'):
        progress = min(phase * len(PATH), len(PATH) - 1e-9)
        leg = int(progress)
        for i in range(leg + 1):
            (x1,y1), (x2,y2) = PATH[i]
            fraction = progress-i if i == leg else 1
            px,py = x1+(x2-x1)*fraction,y1+(y2-y1)*fraction
            draw.line((x1,y1,px,py), fill='#754c7e', width=3)
        draw.ellipse((px-7,py-7,px+7,py+7),fill='#754c7e',outline=PAPER,width=2)


def dial(draw, x, y, radius, theta, colour, direction=None):
    draw.ellipse((x-radius,y-radius,x+radius,y+radius), fill=TINT[colour], outline=colour, width=3)
    lx = x + .78*radius*math.sin(theta)
    ly = y - .78*radius*math.cos(theta)
    draw.line((x,y,lx,ly),fill=colour,width=4)
    draw.ellipse((lx-4,ly-4,lx+4,ly+4),fill=colour)
    draw.ellipse((x-4,y-4,x+4,y+4),fill=colour)
    # Zero index is on the stationary reference frame above the shaft.
    draw.line((x,y-radius-8,x,y-radius-2),fill=INK,width=2)
    if direction:
        r = radius+8
        start, end = (-.86, .45) if direction > 0 else (-2.3, -3.6)
        points = [(x+r*math.cos(start+(end-start)*k/18),
                   y+r*math.sin(start+(end-start)*k/18)) for k in range(19)]
        draw.line(points,fill=colour,width=2)
        paint.arrow(draw,points[-4],points[-1],colour,2,8)


def detail_title(draw, title):
    label(draw,(456,99),title,25,INK,bold=True,width=423)


def route_detail(draw, phase):
    detail_title(draw,'Հզորության փոխանցման ուղին')
    selected = min(len(ROUTE)-1, int(phase*len(ROUTE)))
    for i, (_, title, value) in enumerate(ROUTE):
        y = 150+i*72
        if i < len(ROUTE)-1:
            draw.line((468,y+7,468,y+64), fill=PALE,width=2)
        current = i == selected
        dot = '#754c7e' if current else (MIDDLE if i < selected else '#98aaa3')
        draw.ellipse((461,y-7,475,y+7), fill=dot)
        label(draw,(490,y-3),title,22,INK if current else MUTED,bold=current,width=360)
        label(draw,(490,y+23),value,18,MUTED,width=358)


def input_detail(image, draw, angles):
    detail_title(draw,'Ինչպե՞ս կարդալ ստորին զույգը')
    a1, a2, _ = angles
    pinion_x, wheel_x, center_y = 691, 507, 252
    pinion_r = (pinion_x-wheel_x) / (1+RATIO1)
    # The left edge is a crop through the larger gear. Keeping the contact
    # beside the fixing cross makes the two kinds of connection visible.
    left_edge = 458
    cropped_width = math.ceil(pinion_x-pinion_r-left_edge)+1
    crop = Image.new('RGB',(cropped_width,49),PAPER)
    rolling_face(ImageDraw.Draw(crop),wheel_x-left_edge,24,pinion_x-wheel_x-pinion_r,48,a2,-13,MIDDLE,True)
    image.paste(crop,(left_edge,center_y-24))
    draw.line((pinion_x,165,pinion_x,395), fill=INPUT,width=9)
    rolling_face(draw,pinion_x,center_y,pinion_r,58,a1,15,INPUT,True)
    draw.ellipse((pinion_x-12,center_y-12,pinion_x+12,center_y+12),fill=PAPER)
    draw.line((pinion_x-7,center_y-7,pinion_x+7,center_y+7),fill=INK,width=3)
    draw.line((pinion_x-7,center_y+7,pinion_x+7,center_y-7),fill=INK,width=3)
    # The larger wheel extends out of the detail to the left.
    label(draw,(460,180),'Մեծ անիվ',19,MIDDLE,bold=True)
    label(draw,(744,192),'Անվակ',21,INPUT,bold=True,width=134)
    draw.line((pinion_x+pinion_r-5,center_y-28,740,197),fill=INPUT,width=2)
    label(draw,(746,318),'Ամրացում',19,INK,bold=True,width=140)
    draw.line((pinion_x+9,center_y+9,739,310),fill=INK,width=2)
    label(draw,(738,377),'I լիսեռ',21,INPUT,bold=True,width=142)
    draw.line((pinion_x+5,376,730,376),fill=INPUT,width=2)
    label(draw,(472,438),'Շարժիչ → I լիսեռ → անվակ',23,INPUT,bold=True,width=399)


def coaxial_detail(draw, a1, a3):
    detail_title(draw,'Ընդհանուր առանցքագիծ')
    x = 533
    for y in range(136,447,12):
        draw.line((x,y,x,y+6),fill=MUTED,width=2)
    for top,bottom,angle,colour,name,speed in [
        (151,247,a3,OUTPUT,'III · ելք','489,95 պտ/ր'),
        (296,426,a1,INPUT,'I · մուտք','7950 պտ/ր'),
    ]:
        draw.rounded_rectangle((x-17,top,x+17,bottom),radius=4,fill=TINT[colour],outline=colour,width=3)
        stripe=x+13*math.sin(angle)
        if math.cos(angle)>0:
            draw.line((stripe,top+4,stripe,bottom-4),fill=colour,width=3)
        cy=(top+bottom)/2
        label(draw,(595,cy-13),name,24,colour,bold=True)
        label(draw,(595,cy+17),speed,22,colour)
    draw.line((550,271,586,271),fill=MUTED,width=2)
    label(draw,(596,271),'Բացվածք',20,MUTED)


def support_detail(draw, theta):
    detail_title(draw,'Առանցքակալի լայնական կտրվածք')
    x,y=621,265
    draw.rounded_rectangle((x-99,y-99,x+99,y+99),radius=14, fill='#e4e9df',outline=MUTED,width=2)
    for r,fill,col in [(88,'#c3d0c9',MUTED),(73,PAPER,MUTED),(48,TINT[MIDDLE],MIDDLE)]:
        draw.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=col,width=2)
    # The inner race rotates with the shaft, and the rolling elements orbit
    # between it and the stationary outer ring. Speed here is illustrative.
    for i in range(10):
        ang = theta*.38 + math.tau*i/10
        px,py=x+60*math.cos(ang),y+60*math.sin(ang)
        draw.ellipse((px-11,py-11,px+11,py+11),fill='#d7e5ef',outline=INPUT,width=2)
    dial(draw,x,y,32,theta,MIDDLE)
    draw.line((720,185,750,168),fill=MUTED,width=2)
    label(draw,(753,166),'Իրան',18,MUTED)
    draw.line((696,242,748,227),fill=MUTED,width=2)
    label(draw,(752,225),'Արտաքին',17,MUTED)
    label(draw,(752,246),'օղակ',17,MUTED)
    draw.line((659,285,747,311),fill=MIDDLE,width=2)
    label(draw,(752,310),'Ներքին',17,MIDDLE)
    label(draw,(752,331),'օղակ',17,MIDDLE)
    label(draw,(499,407),'Անշարժ հենարան',23,MUTED,width=360)
    label(draw,(499,444),'Պտտվող լիսեռ',23,MIDDLE,bold=True,width=360)


def meshing_detail(draw, first, angles):
    detail_title(draw,'Ատամնազույգը՝ լիսեռների ծայրից')
    # Pitch circles touch. At the point of contact their tangential velocities
    # match because both angular positions come from a single driving angle.
    a1,a2,a3=angles
    if first:
        left,right = (156, MIDDLE, a2, 'II'), (37, INPUT, a1, 'I')
    else:
        left,right = (33, MIDDLE, a2, 'II'), (127, OUTPUT, a3, 'III')
    scale=173/(left[0]+right[0])
    r1,r2=left[0]*scale,right[0]*scale
    x1=668-(r1+r2)+r1
    x2=x1+r1+r2
    # Centre the complete outline, including both outer radii.
    shift=669-((x1-r1+x2+r2)/2)
    x1+=shift; x2+=shift; y=279
    for x,r,(teeth,col,angle,shaft) in [(x1,r1,left),(x2,r2,right)]:
        paint.gear(draw,x,y,r,teeth,angle,col,TINT[col])
        # A single bold witness spoke makes reversal visible even among many teeth.
        px,py=x+.68*r*math.sin(angle),y-.68*r*math.cos(angle)
        draw.line((x,y,px,py),fill=col,width=5)
        draw.ellipse((px-4,py-4,px+4,py+4),fill=col)
        label(draw,(x,446),f'{shaft} · {teeth} ատամ',22,col,bold=True,anchor='mm',width=155)
    touch=x1+r1
    draw.ellipse((touch-4,y-4,touch+4,y+4),fill='#754c7e',outline=PAPER,width=1)


def shared_rotation(draw, theta, coupled):
    detail_title(draw,'Կցորդիչի երկու կողմերը' if coupled else 'Երկու նշան՝ նույն լիսեռի վրա')
    colour = OUTPUT if coupled else MIDDLE
    x1,x2,y=555,770,276
    for x,r,name in [(x1,65,'III լիսեռ' if coupled else 'Ստորին անիվ'),
                     (x2,65 if coupled else 43,'Թիակ' if coupled else 'Վերին անվակ')]:
        if coupled and x==x2:
            # Blade seen end on, driven by exactly the same signed angle as III.
            draw.ellipse((x-r,y-r,x+r,y+r),outline=PALE,width=2)
            for a in (theta,theta+math.pi):
                tip=(x+r*math.sin(a),y-r*math.cos(a))
                draw.polygon([(x+9*math.cos(a),y+9*math.sin(a)),tip,
                              (x+.78*r*math.sin(a)-13*math.cos(a),y-.78*r*math.cos(a)-13*math.sin(a)),
                              (x-5*math.cos(a),y-5*math.sin(a))],fill=TINT[colour],outline=colour,width=3)
            dial(draw,x,y,14,theta,colour)
            tip=(x+.86*r*math.sin(theta),y-.86*r*math.cos(theta))
            draw.ellipse((tip[0]-4,tip[1]-4,tip[0]+4,tip[1]+4),fill=colour)
        else:
            dial(draw,x,y,r,theta,colour)
        label(draw,(x,385),name,22,colour,bold=True,anchor='mm',width=183)
    label(draw,(666,438),'489,95 պտ/ր' if coupled else '1885,58 պտ/ր',29,colour,bold=True,anchor='mm')


def signed_value(value, digits):
    # Keep +0 / −0 out of the initial state.
    if abs(value)<.5*10**-digits:
        return '0'
    return f'{value:+.{digits}f}'.replace('-', '−').replace('.',',')


def compare_rotations(draw, angles, counts):
    detail_title(draw,'Պտույտների քանակը' if counts else 'Տեսք նույն ծայրից')
    rows=[('I · մուտք', INPUT, 1, '7950'),('II · միջանկյալ', MIDDLE, -1, '1885,58'),
          ('III · ելք', OUTPUT, 1, '489,95')]
    for i,((name,col,direction,speed),angle) in enumerate(zip(rows,angles)):
        y=178+i*124
        dial(draw,510,y,34,angle,col,direction)
        label(draw,(576,y-16),name,22,col,bold=True,width=280)
        if counts:
            value=signed_value(angle/math.tau,4 if i<2 else 2)
            label(draw,(576,y+17),value+' պտույտ',24,INK,width=288)
        else:
            label(draw,(576,y+17),speed+' պտ/ր',23,INK,width=288)


def torque_detail(draw, theta):
    detail_title(draw,'Մոմենտների հավասարակշռությունը')
    x,y=646,264
    dial(draw,x,y,55,theta,OUTPUT)
    for r,angles,col in [(76,(-135,42),OUTPUT),(98,(36,-126),INPUT)]:
        start,end=map(math.radians,angles)
        points=[(x+r*math.cos(start+(end-start)*i/36),y+r*math.sin(start+(end-start)*i/36)) for i in range(37)]
        draw.line(points,fill=col,width=4)
        paint.arrow(draw,points[-3],points[-1],col,4,12)
    label(draw,(502,384),'Շարժող մոմենտ',22,OUTPUT,bold=True)
    label(draw,(502,420),'Դիմադրության մոմենտ',22,INPUT,bold=True)
    label(draw,(502,461),'12 կՎտ  ·  490 պտ/ր',22,INK)


def draw_scheme(image, draw, focus, phase):
    """Draw the full drive and the current detail. Phase runs from 0 to 1 across a shot."""
    phase = min(1, max(0, phase))
    # Normal shots slow the demonstration down. Only the relative speed is physical.
    # The turn-count shot stops at exactly one output turn.
    example_input_turns = {
        'first_mesh': 1, 'intermediate': RATIO1/2, 'second_mesh': RATIO1,
        'output': RATIO1*RATIO2, 'turn_count': RATIO1*RATIO2,
    }
    motion = min(1, phase/.85) if focus=='turn_count' else phase
    turns = motion * example_input_turns.get(focus, 6)
    a1 = math.tau * turns
    a2 = -a1/RATIO1
    a3 = -a2/RATIO2
    angles = (a1,a2,a3)
    paint.heading(draw,TITLES[focus])
    draw.line((429,79,429,488),fill=PALE,width=2)
    side_view(draw,focus,angles,phase)
    if focus in ('overview','recap'):
        route_detail(draw,phase)
    elif focus=='input':
        input_detail(image,draw,angles)
    elif focus=='coaxial':
        coaxial_detail(draw,a1,a3)
    elif focus=='supports':
        support_detail(draw,a2)
    elif focus in ('first_mesh','second_mesh'):
        meshing_detail(draw,focus=='first_mesh',angles)
    elif focus=='intermediate':
        shared_rotation(draw,a2,False)
    elif focus=='output':
        shared_rotation(draw,a3,True)
    elif focus in ('directions','turn_count'):
        compare_rotations(draw,angles,focus=='turn_count')
    elif focus=='balance':
        torque_detail(draw,a3)
    paint.strip(draw,CAPTIONS[focus])
