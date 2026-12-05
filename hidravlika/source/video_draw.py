"""Draw a step of the walkthrough over a crop from the actual lab manual."""
from functools import lru_cache
from pathlib import Path

import matplotlib
import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H = 1600, 900
NAVY, INK, MUTED = '#17273f', '#192a41', '#495e75'
BLUE, LIGHT, GRID = '#165fab', '#ebf4fc', '#e9eef4'
COLORS = ['#1266b3', '#b14c13', '#167054', '#7c499e']
MANUAL = Path(__file__).resolve().parents[1] / 'daser' / 'laborator_ydhanur.pdf'


@lru_cache(maxsize=80)
def font(size, bold=False):
    face = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / 'fonts/ttf' / face), size)


def wrap(value, size, width, bold=False):
    face = font(size, bold)
    lines = []
    for paragraph in value.splitlines():
        line = ''
        for word in paragraph.split():
            trial = f'{line} {word}'.strip()
            if line and face.getlength(trial) > width:
                lines.append(line)
                line = word
            else:
                line = trial
        if line:
            lines.append(line)
    return lines


def label(draw, xy, value, size, color=INK, bold=False, anchor='lt'):
    draw.text(xy, value, fill=color, font=font(size, bold), anchor=anchor)


def fit(draw, xy, value, size, width, height, color=INK, bold=False):
    while size >= 15:
        lines = wrap(value, size, width, bold)
        leading = round(size * 1.34)
        if leading * len(lines) <= height and all(font(size, bold).getlength(x) <= width for x in lines):
            for i, line in enumerate(lines):
                label(draw, (xy[0], xy[1] + i * leading), line, size, color, bold)
            return
        size -= 1
    raise ValueError(f'Text does not fit: {value}')


@lru_cache(maxsize=40)
def source_image(page_number, crop, rotate):
    with pymupdf.open(MANUAL) as doc:
        page = doc[page_number - 1]
        pw, ph = page.rect.width, page.rect.height
        clip = pymupdf.Rect(crop[0]*pw, crop[1]*ph, crop[2]*pw, crop[3]*ph)
        pix = page.get_pixmap(matrix=pymupdf.Matrix(4, 4), clip=clip, colorspace=pymupdf.csGRAY, alpha=False)
    image = Image.frombytes('L', (pix.width, pix.height), pix.samples)
    image = ImageOps.autocontrast(image).convert('RGB')
    return image.rotate(rotate, expand=True)


def source_panel(canvas, scene, bounds):
    crop = scene['crop']
    rotate = scene.get('rotate', 0)
    source = source_image(scene['page'], tuple(crop), rotate)
    x1, y1, x2, y2 = bounds
    scale = min((x2-x1) / source.width, (y2-y1) / source.height)
    width, height = round(source.width*scale), round(source.height*scale)
    left, top = x1+(x2-x1-width)//2, y1+(y2-y1-height)//2
    canvas.paste(source.resize((width, height), Image.Resampling.LANCZOS), (left, top))

    def point(x, y):
        u, v = (x-crop[0])/(crop[2]-crop[0]), (y-crop[1])/(crop[3]-crop[1])
        if rotate == 90:
            u, v = v, 1-u
        elif rotate == -90:
            u, v = 1-v, u
        return left + width*u, top + height*v
    return point


def trace(draw, box, amount, color):
    x1, y1, x2, y2 = box
    remaining = max(0, min(amount, 1)) * 2 * (x2-x1+y2-y1)
    corners = [(x1,y1), (x2,y1), (x2,y2), (x1,y2), (x1,y1)]
    for a, b in zip(corners, corners[1:]):
        length = abs(b[0]-a[0])+abs(b[1]-a[1])
        if length and remaining > 0:
            fraction = min(remaining/length, 1)
            end = a[0]+(b[0]-a[0])*fraction, a[1]+(b[1]-a[1])*fraction
            draw.line((a,end), fill=color, width=4)
        remaining -= length


def poster_caption(canvas, sentence):
    draw = ImageDraw.Draw(canvas)
    lines = wrap(sentence,30,1460)
    for i,line in enumerate(lines):
        label(draw,(W//2,832+(i-(len(lines)-1)/2)*41),line,30,'white',anchor='mm')


def frame(lab, scene, index, count, active, fraction=1):
    canvas = Image.new('RGB', (W,H), '#f4f7fb')
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0,0,W,126), fill=NAVY)
    label(draw,(42,20),f'ՀԻԴՐԱՎԼԻԿԱ   /   ԼԱԲՈՐԱՏՈՐ {lab["number"]}',20,'#aacbf1',True)
    fit(draw,(40,61),scene['title'],42,1370,60,'white',True)
    label(draw,(1556,39),f'{index+1:02d} / {count:02d}',23,'#d4e6f8',True,'rt')
    draw.rectangle((35,152,1038,751), fill='white', outline='#d2dce7', width=2)
    for x in range(56,1035,29):
        draw.line((x,155,x,748), fill=GRID)
    for y in range(177,751,29):
        draw.line((38,y,1035,y), fill=GRID)
    draw.rectangle((38,154,1035,204),fill='white')
    fit(draw,(58,168),scene['source'],23,950,37,MUTED,True)
    calculations = scene.get('calc', [])
    marks = scene['marks']
    image_bottom = 421 if calculations else (663 if marks else 728)
    point = source_panel(canvas,scene,(62,214,1009,image_bottom))
    draw = ImageDraw.Draw(canvas)
    if calculations:
        row_h = min(75, (726-447)//len(calculations))
        for k, expression in enumerate(calculations[:active+1]):
            y = 443+k*row_h
            selected = k == active
            draw.rounded_rectangle((61,y,1010,y+row_h-5),9,fill=LIGHT if selected else '#f6f8fb')
            label(draw,(78,y+12),str(k+1),22,BLUE,True)
            fit(draw,(122,y+10),expression,31,873,row_h-15,BLUE if selected else INK,True)
    else:
        for k, mark in enumerate(marks[:active+1]):
            a, b = point(*mark['box'][:2]), point(*mark['box'][2:])
            left, top, right, bottom = min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1])
            color = COLORS[k%len(COLORS)]
            trace(draw,(left,top,right,bottom),fraction if k==active else 1,color)
            # The number sits outside the outlined instrument whenever space permits.
            bx, by = min(982,max(48,left-26)), min(637,max(213,top-20))
            draw.rounded_rectangle((bx,by,bx+26,by+26),6,fill=color)
            label(draw,(bx+13,by+13),str(k+1),17,'white',True,'mm')
        if marks:
            draw.rectangle((38,678,1035,748),fill='#f7faff')
            cell = 958/len(marks)
            for k, mark in enumerate(marks[:active+1]):
                x = 59+round(k*cell)
                color = COLORS[k%len(COLORS)]
                draw.ellipse((x,696,x+29,725),fill=color)
                label(draw,(x+14,710),str(k+1),18,'white',True,'mm')
                fit(draw,(x+38,693),mark['label'],23,cell-47,52,INK,True)

    draw.rounded_rectangle((1062,152,1565,751),15,fill='white',outline='#d2dce7',width=2)
    label(draw,(1091,185),'ԻՆՉՈ՞Ւ ԱՅՍ ՔԱՅԼԸ',21,BLUE,True)
    fit(draw,(1090,242),scene['why'],32,442,200,INK)
    draw.rounded_rectangle((1088,461,1540,580),10,fill=LIGHT)
    fit(draw,(1110,483),scene['formula'],31,411,82,BLUE,True)
    draw.line((1090,614,1538,614),fill='#d2dce7',width=2)
    fit(draw,(1090,639),scene['hint'],24,443,99,MUTED)
    draw.rectangle((0,778,W,H),fill=NAVY)
    draw.rectangle((0,775,W,779),fill='#a6b6c9')
    progress = (index + (active+fraction)/max(1,len(calculations or marks))) / count
    draw.rectangle((0,775,round(W*min(1,progress)),779),fill='#3a91dd')
    return canvas
