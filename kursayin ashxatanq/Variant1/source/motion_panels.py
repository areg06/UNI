"""Moving views of the same Variant 1 linkage, its diagrams and the flywheel."""
from functools import lru_cache
import math
from PIL import Image, ImageDraw
import model as M
import calc as C
import video_draw as V
from video_build import KINEMATIC,DYNAMIC,FLYWHEEL
from purpose_draw import (grid, label, guide, arrow, dot, stroke, ribbon, pose, clamp, diagram,
                          NAVY, INK, TEAL, BLUE, RED, GOLD, PLUM, DIM, PALE, PAPER, GRID)
from calc import n

DRAW={s['id'].split('_')[0]:s for s in KINEMATIC+DYNAMIC+FLYWHEEL}
END=M.PHI_W/45


def path(d,pts,fraction,color,w=5):
    k=round(len(pts)*clamp(fraction))
    stroke(d,pts,GRID,3)
    if k>1:stroke(d,pts[:k],color,w)


def assembly(d,j,x0,y0,scale,focus='all',show_names=True):
    q={**pose(j),'A':M.A,'D':M.D}
    xy=lambda q:(x0+q[0]*scale,y0-q[1]*scale)
    p={k:xy(q[k]) for k in ['A','B','C','D','E','F','S2']}
    colors={'AB':RED,'BC':TEAL,'CD':PLUM,'DE':PLUM,'EC':PLUM,'EF':BLUE}
    active={'all':colors,'crank':['AB','BC'],'slider':['EF'],'ground':[],
            'rocker':['CD','DE','EC'],'mass':['BC','EF'],'spin':['BC'],'tip':['AB']}[focus]
    for k in ('A','D'):
        x,y=p[k]
        d.polygon([(x,y),(x-17,y+21),(x+17,y+21)],'#9cbbb3')
        stroke(d,[(x-19,y+21),(x+19,y+21)],INK,3)
        if focus=='ground':dot(d,p[k],24,GOLD,None,5)
    dot(d,p['A'],M.ABS*scale,'#dae4df',None,2)
    x,y=p['F']
    for dx in (-22,22):
        stroke(d,[(x+dx,xy(M.F0)[1]-24),(x+dx,xy(M.F0p)[1]+22)],GOLD if focus=='ground' else DIM,4)
    d.rounded_rectangle((x-17,y-14,x+17,y+14),4,'#f3cc82',NAVY,3)
    d.polygon([p[k] for k in 'CDE'],'#f4edf7' if 'CD' in active else '#f5f6f3')
    for edge,col in colors.items():
        stroke(d,[p[k] for k in edge],col if edge in active else '#b8c8c3',8 if edge in active else 5)
    for k in 'ABCDEF':
        x,y=p[k]
        dot(d,(x,y),7,INK,PAPER,3)
        if show_names:
            off={'A':(0,44),'B':(0,-26 if y<p['A'][1] else 28),'C':(0,-26),
                 'D':(0,-25),'E':(-26,0),'F':(-42,0)}[k]
            if k=='B' and y>=p['A'][1]:off=(25 if x>p['A'][0] else -25,10)
            label(d,x+off[0],y+off[1],k,21,INK,True)
    if focus in ('mass','spin'):
        dot(d,p['S2'],9,TEAL,GOLD)
        label(d,p['S2'][0],p['S2'][1]-27,'S₂',23,TEAL,True)
    return p


def joint(d,focus,t):
    j=8*t
    q=pose(j)
    p=assembly(d,j,270,66,1.6,focus)
    if focus=='spin':
        # Translate the whole rigid rod to the centre of a second, co-moving frame.
        d.rounded_rectangle((446,316,842,478),12,PALE)
        mid=(643,396)
        for pt in ('B','C'):
            rel=M.sub(q[pt],q['S2'])
            loc=(mid[0]+rel[0]*2.12,mid[1]-rel[1]*2.12)
            stroke(d,[mid,loc],TEAL,8)
            dot(d,loc,8,INK,PAPER)
            label(d,loc[0],loc[1]+(-24 if loc[1]>=396 else 24),pt,20,INK,True)
        dot(d,mid,10,INK,GOLD)
        label(d,643,448,'S₂',20,INK,True)
        ribbon(d,'Ներքևի պատկերը հետևում է շարժաթևի կենտրոնին։')
        return
    if focus=='tip':
        bx,by=p['B'];ax,ay=p['A']
        arrow(d,(bx,by),(bx-(by-ay)*2.65,by+(bx-ax)*2.65),BLUE,7)
    if focus=='rocker':
        for key,col in [('C',TEAL),('E',BLUE)]:
            pts=[(270+1.6*z[0],66-1.6*z[1]) for z in [pose(END*k/40)[key] for k in range(41)]]
            stroke(d,pts,col,4)
            dot(d,p[key],10,col,GOLD)
    if focus=='crank':
        dot(d,p['B'],11,RED,GOLD);dot(d,p['C'],11,TEAL,GOLD)
    if focus=='slider':
        d.arc((p['E'][0]-M.EF*1.6,p['E'][1]-M.EF*1.6,p['E'][0]+M.EF*1.6,p['E'][1]+M.EF*1.6),48,106,BLUE,4)
        guide(d,(270,302),(270,480),TEAL)
    if focus=='mass':
        for k in ('S2','F'):
            x,y=p[k];arrow(d,(x,y),(x,y+67),RED)
    a,b,foot={
     'ground':('A, D և ուղղորդ','Անշարժ են','Շարժումը չափում ենք կանգնակի նկատմամբ։'),
     'crank':('AB՝ պտույտ','BC՝ հարթ շարժում','Հոդը թողնում է, որ օղակները միմյանց նկատմամբ շրջվեն։'),
     'slider':('EF՝ շարժաթև','F՝ սողնակ','Ձողի երկարությունը և ուղղորդը որոշում են F-ի դիրքը։'),
     'rocker':('∠CDE = 50°','CD / DE = 0,9','Երկու ծայրերի հետագծերն ունեն նույն D կենտրոնը։'),
     'tip':('vB ⊥ AB','Պտույտը՝ ↻','Շոշափողը ուղղահայաց է պտտման շառավղին։'),
     'mass':('G₂ = 38 Ն','G₅ = 175 Ն','Կշիռները գործում են ուղղաձիգ դեպի ներքև։')
    }[focus]
    label(d,633,360,a,30,INK,True,390)
    label(d,633,420,b,29,TEAL,True,390)
    ribbon(d,foot)


def sample(tag,u):
    q=pose(u)
    k=M.kinematics(q)
    if tag=='travel':return (M.F0[1]-q['F'][1])*M.MU*1000
    if tag in ('speed','turn'):return -k['VF'][1]
    if tag=='center':return k['VS2'][1]
    if tag=='omega':return k['w2']
    if tag=='load':
        if u>END:return 0
        return M.FMAX*M.fre_shape((M.F0[1]-q['F'][1])/M.H)
    ys=C.DE if tag=='energy' else [a['I'] for a in C.IP]
    i=min(7,int(u));r=u-i;ms=M._pchip_slopes(range(9),ys)
    return ((2*r**3-3*r**2+1)*ys[i]+(r**3-2*r**2+r)*ms[i]+
            (3*r**2-2*r**3)*ys[i+1]+(r**3-r**2)*ms[i+1])*(C.MU_A if tag=='energy' else 1)


@lru_cache(None)
def samples(tag):
    return [sample(tag,i/24) for i in range(193)]


def playback(t,stops):
    if not stops:return 8*t
    interval=min(len(stops)-1,int(t*len(stops)))
    pos=[0]+[END if j=='end' else j for j in stops]
    u=clamp((t*len(stops)-interval)/.42)
    return pos[interval]+(pos[interval+1]-pos[interval])*u


def moving(d,tag,t,stops):
    names={
      'travel':('F-ի տեղաշարժը','մմ',0,74,1,TEAL),
      'turn':('F-ի արագությունը','մ/վ',-1.12,1.12,3,BLUE),
      'speed':('F-ի արագությունը','մ/վ',-1.12,1.12,3,BLUE),
      'center':('S₂-ի ուղղաձիգ արագությունը','մ/վ',-1.09,1.09,3,PLUM),
      'omega':('Շարժաթևի ω₂-ը','ռադ/վ',-5,5,2,PLUM),
      'load':('Օգտակար դիմադրությունը','Ն',0,8200,0,RED),
      'energy':('Էներգիայի փոփոխությունը','Ջ',-130,45,1,BLUE),
      'inertia':('Բերված իներցիան','կգ·մ²',0,.045,5,PLUM)}
    title,unit,mn,mx,dec,col=names[tag]
    u=playback(t,stops)
    p=assembly(d,u,155,107,1.09,'mass' if tag in ('center','omega','inertia') else 'all')
    val=sample(tag,u)
    if u==round(u):
        # The published workbook uses rounded graphical measurements.
        j=int(u)
        if tag in ('speed','turn'):
            row=C.vchain(j%8)
            val=row['VF']*(-1 if row['VFs']=='↑' else 1)
        if tag=='load':val=C.MP[j]['Fr']
    if abs(val)<1e-7:val=0
    v=-M.kinematics(pose(u))['VF'][1]
    if tag in ('speed','turn','travel','load'):
        x,y=p['F']
        arrow(d,(x+43,y),(x+43,y+v*90),BLUE,7)
        if tag=='load' and val>0:arrow(d,(x-71,y),(x-71,y-val*.012),RED,7)
    if tag=='center':
        x,y=p['S2'];arrow(d,(x,y),(x,y-95*val),PLUM,6)
    label(d,196,44,('Դիրք '+str(int(u))+'    •    ' if u==round(u) else '')+
          'φ = '+n(u*45,2 if abs(u-END)<1e-8 else 0)+'°',27,INK,True,390)
    label(d,637,44,title,26,INK,True,400)
    x=lambda z:451+48*z
    y=lambda z:358-246*(z-mn)/(mx-mn)
    for j in range(9):
        guide(d,(x(j),104),(x(j),363),GRID,2)
        label(d,x(j),385,j,20,DIM,True)
    stroke(d,[(451,107),(451,358)],DIM,2)
    stroke(d,[(451,y(0)),(836,y(0))],DIM,3)
    label(d,431,y(0),'0',18,DIM)
    pts=[(x(i/24),y(z)) for i,z in enumerate(samples(tag))]
    path(d,pts,u/8,col,5)
    for k in range(9):dot(d,pts[k*24],5,col,PAPER,2)
    guide(d,(x(u),89),(x(u),364),GOLD,3)
    dot(d,(x(u),y(val)),10,col,GOLD)
    label(d,642,443,n(val,dec)+' '+unit,32,col,True,392)
    label(d,217,441,'Աշխատանքային ընթացք' if u<=END else 'Հետադարձ ընթացք',22,TEAL,True,376)
    note={'travel':'Սկզբնակետը վերին եզրն է։','turn':'Դրական՝ իջնում է   •   Բացասական՝ բարձրանում է',
          'speed':'Դրական՝ իջնում է   •   Բացասական՝ բարձրանում է',
          'center':'Դրական՝ վերև   •   Բացասական՝ ներքև',
          'load':'Ուժի կորը գործում է միայն աշխատանքային ընթացքի ժամանակ։',
          'inertia':'Հորիզոնական առանցքի թվերը դիրքերի համարներն են։',
          'energy':'Զրոն պտույտի սկզբի էներգիայի մակարդակն է։',
          'omega':'Դրական՝ ↺   •   Բացասական՝ ↻'}[tag]
    ribbon(d,note)


def wheels(d,t,ring,distribution):
    for i,(x,col) in enumerate(((224,BLUE),(646,TEAL))):
        y=238
        r=(135,67.5)[i] if ring else (62,124)[i] if distribution else 124
        if distribution or ring:
            angle=math.tau*t
            title=('R = 0,50 մ','R = 0,25 մ')[i] if ring else ('r = R','r = 2R')[i]
            foot=('m = 24,4 կգ','m = 97,6 կգ')[i] if ring else ('I','4I')[i]
        else:
            # Equal work removed linearly in time, at identical initial speed.
            c=.84/(1+3*i)
            u=clamp((t-.28)/.72)
            angle=math.tau*2*(min(t,.28)+.72*2*(1-(1-c*u)**1.5)/(3*c))
            title=('I','4I')[i]
            foot='ω / ω₀ = '+n(math.sqrt(1-c*u),2)
        label(d,x,49,title,29,col,True)
        if distribution:
            dot(d,(x,y),141,GRID,None,4)
            d.arc((x-r,y-r,x+r,y+r),-90,math.degrees(angle)-90,col,6)
        else:dot(d,(x,y),r,col,None,6 if i==0 else 16)
        for j in range(4):
            a=angle+j*math.pi/2
            end=(x+r*math.sin(a),y-r*math.cos(a))
            stroke(d,[(x,y),end],col,4)
            dot(d,end,16 if distribution or not j else 7,INK,GOLD if not j else PAPER,3)
        dot(d,(x,y),13,INK,PAPER)
        label(d,x,435,foot,33,col,True)
    ribbon(d,'Նույն իներցիան՝ 6,10 կգ·մ²    •    I = mR²' if ring else
           'Նույն ծանրոցները    •    Նույն անկյունային արագությունը' if distribution else
           'Պայմանական օրինակ    •    Երկու անիվից հանում ենք նույն էներգիան։')


def speed_band(d,t):
    label(d,435,48,'Պտտման հաճախությունը, պտ/ր',28,INK,True)
    for y,num,col in [(117,'215,25',RED),(241,'210',INK),(365,'204,75',RED)]:
        label(d,79,y,num,25,col,True)
        guide(d,(154,y),(780,y),col,3)
    pts=[(154+3.1*i,241-124*math.sin(math.tau*i/200)) for i in range(201)]
    path(d,pts,t,BLUE,6)
    dot(d,pts[round(200*t)],11,BLUE,GOLD)
    for a,b in [(117,365),(365,117)]:arrow(d,(805,a),(805,b),TEAL)
    for i in range(9):label(d,154+77.5*i,406,i,21,DIM,True)
    label(d,458,453,'Մեկ պտույտի դիրքերը',23,DIM,True)
    ribbon(d,'Պայմանական օրինակ    •    Ամբողջ տատանումը՝ 10,5 պտ/ր')


def change(d,t):
    a=math.radians(45-38*clamp((t-.38)/.59))
    p=(158,117)
    q=(558,117)
    r=(158+400*math.cos(a),117+400*math.sin(a))
    arrow(d,p,q,BLUE,7)
    arrow(d,p,r,TEAL,7)
    dot(d,p,8,NAVY,GOLD)
    label(d,319,77,'v₁',30,BLUE,True)
    label(d,(p[0]+r[0])/2-44,(p[1]+r[1])/2+37,'v₂',30,TEAL,True)
    guide(d,q,(q[0],435),DIM)
    if t>.12:
        u=clamp((t-.12)*6)
        arrow(d,q,(q[0]+(r[0]-q[0])*u,q[1]+(r[1]-q[1])*u),RED,7)
        label(d,623,(r[1]+q[1])/2,'Δv',30,RED,True)
    label(d,688,399,'Δφ = '+n(math.degrees(a),0)+'°',28,INK,True)
    ribbon(d,'Δv = v₂ − v₁    •    Առաջին սլաքի ծայրից դեպի երկրորդի ծայրը')


@lru_cache(54)
def construction(view,step):
    s=DRAW[view]
    mode=s['view']
    t=1-(1-step/96)**2
    draw={'mechanism':V.geometry,'velocity':V.vector_diagram,'acceleration':V.vector_diagram,
          'dynamics':V.dynamics,'inertia':V.inertia,'energy_mass':V.energy_mass,'flywheel':V.flywheel}[mode]
    source=draw(s,t,True) if mode=='acceleration' else draw(s,t)
    source.thumbnail((857,488),Image.Resampling.BILINEAR)
    im=Image.new('RGB',(870,570),PAPER)
    im.paste(source,((870-source.width)//2,2))
    formula=' '.join(s['formula'].split()).replace('⟂','⊥').replace('⃗','')
    ribbon(ImageDraw.Draw(im),formula)
    return im


def cuts(scene,n):
    # Prefer a natural pause when there are several diagrams in one explanation.
    offset=.23 if scene.get('sheet') else 0
    gaps=[((c['end']+b['start'])/2/scene['duration']-offset)/(1-offset)
          for c,b in zip(scene.get('captions',[]),scene.get('captions',[])[1:])
          if b['start']-c['end']>.09]
    edges=[0]
    for i in range(1,n):
        q=i/n
        boundaries=[g for g in gaps if abs(g-q)<.32/n]
        edges.append(min(boundaries,key=lambda b:abs(q-b)) if boundaries else q)
    return edges+[1]


def animated_panel(scene,t):
    views=scene['visual'].split('+')
    edges=cuts(scene,len(views))
    k=sum(t>=c for c in edges[1:-1])
    v=views[k]
    f=clamp((t-edges[k])/(edges[k+1]-edges[k]))
    if v in DRAW:return construction(v,round(96*clamp(f*1.27)))
    if v=='cycle':v='live:travel'
    if v=='vbAcc':v='normal'
    if v not in ('twins','rim','change','speedBand') and ':' not in v:return diagram(v,f)
    im=grid().copy()
    d=ImageDraw.Draw(im)
    if v in ('twins','rim'):wheels(d,f,v=='rim','Σ' in scene['value'])
    elif v=='speedBand':speed_band(d,f)
    elif v=='change':change(d,f)
    elif v.startswith('joint:'):joint(d,v[6:],f)
    elif v.startswith('live:'):moving(d,v[5:],f,scene.get('stops'))
    else:raise ValueError(v)
    return im
