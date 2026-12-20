"""Animated mechanisms and charts from the original Variant 1 model."""
from functools import lru_cache
from pathlib import Path
import math
from PIL import Image, ImageDraw
import calc as C
import model as M
import flywheel as FW
from video_draw import font, wrap
from calc import n

W, H = 1600, 900
NAVY, INK, TEAL, BLUE = '#102f34', '#17363c', '#087766', '#2563a7'
RED, GOLD, PLUM, DIM = '#c34638', '#e5a639', '#805697', '#597176'
PALE, PAPER, GRID = '#e7f1ed', '#fffef9', '#dce7e3'
FPS = 12


def clamp(x):
    return min(1., max(0., x))


def label(d, x, y, text, size=28, color=INK, bold=False, width=None, anchor='mm'):
    text = str(text)
    while width and font(size,bold).getlength(text) > width:
        size -= 1
    d.text((x,y), text, fill=color, font=font(size,bold), anchor=anchor)


def stroke(d, pts, color=INK, w=3):
    d.line(pts, fill=color, width=w, joint='curve')


def dot(d, p, r=8, color=INK, fill=PAPER, w=3):
    x,y=p
    d.ellipse((x-r,y-r,x+r,y+r), fill, color, w)


def arrow(d, a, b, color=TEAL, w=6):
    length=math.dist(a,b)
    if length < 2:return
    u,v=(b[0]-a[0])/length,(b[1]-a[1])/length
    r=min(12+w,length*.5)
    x,y=b[0]-r*u,b[1]-r*v
    stroke(d,[a,(x+u*2,y+v*2)],color,w)
    d.polygon([b,(x-v*r*.48,y+u*r*.48),(x+v*r*.48,y-u*r*.48)],color)


def guide(d, a, b, color=DIM, w=2):
    length=math.dist(a,b)
    if not length:return
    def p(k):return (a[0]+(b[0]-a[0])*k/length,a[1]+(b[1]-a[1])*k/length)
    for k in range(0,int(length),14):stroke(d,[p(k),p(min(k+8,length))],color,w)


def ribbon(d,text):
    d.rounded_rectangle((30,495,840,552),14,PALE)
    label(d,435,523,text,26,TEAL,True,780)


def pose(j):
    return M.position(M.TH0-45*j, M.POS[round(j)%8]['C'])


def linkage(d,view,t):
    end=M.PHI_W/45
    j=8*t
    if view=='return':j=end+(8-end)*t
    if view=='positions':j=min(8,math.floor(9*t)+clamp((9*t%1)*2-.5))
    if view in ('scale','ends'):j=end*clamp((t-.22)*2)
    if view in ('brake','inertial','power'):j=2
    P=pose(j)
    # Drawing coordinates, millimetres; one scale preserves every link length.
    def pt(p):return (279+1.62*p[0],72-1.62*p[1])
    def points(q):return {k:pt(p) for k,p in {**q,'A':M.A,'D':M.D}.items() if k in 'ABCDEF'}
    Q=points(P)
    edges=[('AB',RED),('BC',TEAL),('CD',PLUM),('CE',PLUM),('DE',PLUM),('EF',BLUE)]
    for name in ['A','D']:
        x,y=Q[name]
        d.polygon([(x,y-5),(x-23,y+28),(x+23,y+28)],'#a6b9b5')
        stroke(d,[(x-28,y+28),(x+28,y+28)],INK)
    dot(d,Q['A'],M.ABS*1.62,GRID,None,2)
    for x in (249,309):stroke(d,[(x,350),(x,483)],DIM,5)
    if view in ('scale','ends'):
        other=points(pose(end if j<end*.5 else 0))
        for edge,_ in edges:
            guide(d,other[edge[0]],other[edge[1]],'#96a9a5',4)
    x,y=Q['F']
    d.rounded_rectangle((x-24,y-18,x+24,y+18),5,'#f5ca7d',INK,3)
    d.polygon([Q[k] for k in 'CDE'],'#f0e8f4')
    for edge,color in edges:
        s=1+int(t*5)
        hot=view=='links' and (edge in ('AB','BC','EF') and s=={'AB':1,'BC':2,'EF':4}[edge] or edge in ('CD','CE','DE') and s==3)
        stroke(d,[Q[k] for k in edge],color,15 if hot else 8)
    for name,(x,y) in Q.items():
        dot(d,(x,y),10,INK,PAPER,4)
        dx,dy={'A':(0,57),'D':(0,-34),'B':(0,-28 if y<Q['A'][1] else 31),'C':(0,-30),'E':(-27,0),'F':(-56,0)}[name]
        if name=='B':dx,dy=(0, -31 if y<=Q['A'][1] else 38)
        label(d,x+dx,y+dy,name,24,INK,True)
    y=Q['F'][1]
    if view in ('scale','ends'):
        for x1,y1 in (pt(M.F0),pt(M.F0p)):guide(d,(86,y1),(240,y1))
        a,b=pt(M.F0)[1],pt(M.F0p)[1]
        arrow(d,(107,a),(107,b),RED,4);arrow(d,(107,b),(107,a),RED,4)
        label(d,103,a-29,'70 մմ',25,RED,True)
        label(d,618,350,'AB ≈ 42,1 մմ',28,RED,True)
        label(d,618,406,'BC ≈ 254,9 մմ',28,TEAL,True)
        ribbon(d,'Գծագրի վրա՝ 40 մմ     •     Իրականում՝ 70 մմ' if view=='scale' else 'AC₀ = BC + AB       AC₀′ = BC − AB')
    elif view=='normal':
        x,y=Q['B'];ax,ay=Q['A']
        arrow(d,(x,y),(x-(y-ay)*3,y+(x-ax)*3),BLUE)
        arrow(d,(x,y),(ax,ay),RED,7)
        ribbon(d,'Կապույտ՝ արագություն     •     Կարմիր՝ արագացում')
    elif view in ('brake','power','inertial'):
        arrow(d,(360,y-60),(360,y-60+98*clamp(t*4)),BLUE,8)
        arrow(d,(440,y+38),(440,y+38-98*clamp((t-.18)*4)),RED,8)
        label(d,357,340,'vF',25,BLUE,True)
        label(d,442,340,{'brake':'aF','power':'Fդ','inertial':'ΣF'}[view],25,RED,True)
        label(d,648,371,'Շարժումը՝ ներքև',23,BLUE,True)
        label(d,648,426,{'brake':'Դանդաղում է','power':'Ուժը՝ վեր','inertial':'Համազորը՝ վեր'}[view],24,RED,True)
        ribbon(d,{'brake':'2-րդ դիրք     •     vF ↓  0,732 մ/վ      aF ↑  10,82 մ/վ²','power':'Շարժմանն ընդդեմ գործող ուժի հզորությունը բացասական է։','inertial':'ΣF = m₅ · aF'}[view])
    else:
        vel=M.kinematics(P)['VF'][1]
        arrow(d,(356,y),(356,y-95*vel),BLUE)
        label(d,632,337,'Վերադարձ' if j>end else 'Աշխատանքային ընթացք',24,TEAL,True,395)
        label(d,632,404,f'φ = {n(j*45,0)}°',38,INK,True)
        foot={'run':'Կռունկ → շարժաթև → ճոճաթև → շարժաթև → սողնակ',
              'links':['1   Կռունկ AB','2   Շարժաթև BC','3   Ճոճաթև CDE','4   Շարժաթև EF','5   Սողնակ F'][min(4,int(5*t))],
              'positions':f'Դիրք {round(j)}    •    Sꜰ ≈ {n((M.F0[1]-P["F"][1])*M.MU*1000)} մմ',
              'speed':f'Սողնակի արագությունը՝ {n(abs(vel),2)} մ/վ',
              'mass':f'Սողնակի էներգիան՝ {n(.5*C.M5*vel**2,2)} Ջ',
              'return':'Կշիռը գործում է նաև վերադարձին։'}
        ribbon(d,foot[view])


def vectors(d,view,t):
    acc=view in ('parts','accplan')
    V=M.aplan(2) if acc else M.vplan(2)
    if acc:
        V['p']=V['pi']
        edges=[('p','b',RED),('b','n2',BLUE),('n2','c',TEAL),('p','c',PLUM)]
        if view=='accplan':edges.extend([('p','e',PLUM),('e','f',BLUE),('p','f',RED)])
    else:
        edges=[('p','b',RED),('b','c',TEAL),('p','c',PLUM),('p','e',PLUM),('e','f',BLUE),('p','f',RED)]
        if view=='center':edges=[*edges[:3],('p','s2',GOLD)]
        if view=='vb':edges=edges[:1]
        if view=='vc':edges=edges[:3]
    def pt(k):
        x,y=V[k]
        return (402+3.7*x,214-3.7*y) if acc else (230+5.5*x,232-5.5*y)
    tags={'p':(-36,4),'c':(-18,-28),'b':(30,12),'e':(36,3),'s2':(50,0),'f':(-32,0),'n2':(48,-15)}
    if acc:tags.update(c=(-38,-12),e=(35,0),b=(-29,3),p=(-52,0))
    label(d,37,38,'Արագացումների պլան' if acc else 'Արագությունների պլան',25,DIM,True,anchor='lm')
    label(d,827,38,'Դիրք 2',26,TEAL,True,anchor='rm')
    if view=='vb':
        dot(d,pt('b'),18,'#ebc2ae','#fcf1de')
        label(d,360,157,'pb = 50 մմ',29,RED,True)
        label(d,422,331,'μᵥ = 0,01852 (մ/վ)/մմ',30,BLUE,True)
    for i,(start,end,col) in enumerate(edges):
        a,b=pt(start),pt(end)
        u=clamp(t*len(edges)*1.45-i)
        arrow(d,a,b,col,7 if u>0 else 2)
        if 0<u<1: dot(d,(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u),9,col,col)
    for k in dict.fromkeys(q for a,b,c in edges for q in (a,b)):
        x,y=pt(k);dx,dy=tags[k]
        dot(d,(x,y),6,INK,PAPER)
        label(d,x+dx,y+dy,{'s2':'s₂','n2':'n₂','p':'π' if acc else 'p'}.get(k,k),26,INK,True)
    if view=='parts':
        label(d,630,293,'n₂c  •  շոշափող',24,TEAL,True)
        label(d,637,406,'bn₂  •  նորմալ',24,BLUE,True)
    if view=='accplan':
        label(d,622,128,'πf = 37,2 մմ',26,RED,True)
        label(d,638,345,'μₐ = 0,2909',26,BLUE,True)
    ribbon(d,{'vb':'vB = ω₁ · AB','vc':'pc ⊥ CD      •      bc ⊥ BC','vf':'pf  ∥  սողնակի ուղղորդին      •      ef ⊥ EF',
              'center':'s₂ կետը bc հատվածի միջնակետն է։','parts':'aC = aB + aⁿCB + aᵗCB','accplan':'37,2 × 0,2909 ≈ 10,82 մ/վ²'}[view])

def bars(d,view,t):
    if view=='compare':
        label(d,42,44,'Դիմադրության հզորությունը',29,INK,True,anchor='lm')
        for i in (2,3):
            y=114+(i-2)*195
            f=C.MP[i]['Fr']; v=C.vchain(i)['VF']; p=f*v/1000
            label(d,42,y,f'Դիրք {i}',26,INK,True,anchor='lm')
            label(d,200,y,f'{n(f,0)} Ն  ×  {n(v,3)} մ/վ',28,DIM,False,anchor='lm')
            stroke(d,[(54,y+73),(600,y+73)],GRID,34)
            u=clamp(t*2.5-.55*(i-2))
            stroke(d,[(54,y+73),(54+105*p*u,y+73)],RED if i==2 else TEAL,34)
            label(d,718,y+73,f'{n(p,2)} կՎտ',30,INK,True)
        ribbon(d,'Հզորության մեծությունը՝ Fդ · vF')
        return
    m=C.MP[2]; ip=C.IP[2]
    if view=='three':
        rows=[('S₂ կենտրոնի շարժում','m₂ (vS₂ / ω₁)²',ip['t2']),('Պտույտ S₂-ի շուրջ','IS₂ (ω₂ / ω₁)²',ip['tw']),('Սողնակի շարժում','m₅ (vF / ω₁)²',ip['t5'])]
        title='Իներցիայի երեք ներդրումները  •  կգ·մ²';footer='Գումարը՝ 0,02800 կգ·մ²'
    else:
        rows=[('Շարժաթևի կշիռ','S₂ ↑    G₂ ↓',m['t2']),('Սողնակի կշիռ','F ↓    G₅ ↓',m['t5']),('Դիմադրություն','F ↓    Fդ ↑',-m['tr'])]
        title='Մոմենտի երեք ներդրումները  •  Ն·մ';footer='Գումարը՝ −0,51 + 5,82 − 228,21 ≈ −222,9 Ն·մ'
    label(d,42,55,title,29,INK,True,anchor='lm')
    for i,(what,expr,num) in enumerate(rows):
        y=152+i*121
        col=TEAL if num>0 else RED
        active=i==min(2,int(3*t))
        d.rounded_rectangle((32,y-45,838,y+46),12,('#ddf2e9' if num>0 else '#fce6dc') if active else '#f2f5f4')
        label(d,50,y,what,26,INK,True,315,'lm')
        label(d,488,y,expr,26,INK,False,214)
        val=n(num,6) if view=='three' else ('+' if num>0 else '')+n(num,2)
        label(d,814,y,val,31,col,True,209,'rm')
    ribbon(d,footer)


def chart(d,view,t):
    data={
        'torque':('Բերված մոմենտը  •  Ն·մ',[(RED,[a['M'] for a in C.MP])],-245,30),
        'work':('Շարժիչի և բերված ուժերի աշխատանքները  •  Ջ',[(TEAL,C.AM),(RED,C.AR)],-68,68),
        'balance':('Կինետիկ էներգիայի փոփոխությունը  •  Ջ',[(BLUE,C.DE)],-32,12),
        'ip':('Բերված իներցիայի մոմենտը  •  կգ·մ²',[(PLUM,[a['I'] for a in C.IP])],0,.045)
    }
    title,series,lo,hi=data['torque' if view=='area' else view]
    x=lambda j:94+j*86
    y=lambda z:426-324*(z-lo)/(hi-lo)
    label(d,40,43,title,27,INK,True,790,'lm')
    i=8*clamp(t*1.08)
    for j in range(9):
        guide(d,(x(j),99),(x(j),432),'#cddad6')
        label(d,x(j),461,j,23,INK,True)
    arrow(d,(x(0),y(0)),(822,y(0)),INK,3)
    arrow(d,(x(0),433),(x(0),80),INK,3)
    label(d,65,y(0),'0',22,DIM)
    if view=='area':
        for j,h in enumerate(C.YMID):
            h*=C.MU_M
            if i>j:
                d.rectangle([x(j)+2,min(y(h),y(0)),max(x(j)+2,x(min(j+1,i))-2),max(y(0),y(h))],'#f5cebb' if h<0 else '#a9d6bf')
    for color,vals in series:
        slopes=M._pchip_slopes(list(range(9)),vals)
        def f(u):
            j=min(int(u),7); k=u-j
            return FW.polynomial(FW._hermite(vals[j],vals[j+1],slopes[j],slopes[j+1]),k)
        points=[(x(j/25),y(f(j/25))) for j in range(201)]
        stroke(d,points,'#c7d5d0',3)
        stroke(d,points[:1+round(i*25)] if view!='area' else points,color,5)
        for j,num in enumerate(vals):
            dot(d,(x(j),y(num)),6,color,PAPER,3)
        dot(d,(x(i),y(f(i))),10,INK,GOLD)
    if view=='ip':
        label(d,550,118,'Դիրք 7  •  0,04066',25,PLUM,True)
    elif view=='balance':
        label(d,365,112,'+35,7 Ջ',24,BLUE,True)
        label(d,357,422,'−118,3 Ջ',24,BLUE,True)
    elif view=='work':
        label(d,430,118,'Շարժիչ՝ +263 Ջ',25,TEAL,True)
        label(d,248,397,'Բեռ՝ −263 Ջ',25,RED,True)
    else:
        label(d,465,374,'−222,9 Ն·մ',28,RED,True)
    ribbon(d,{'torque':'Դիրքեր 0–8     •     մեկ քայլը՝ 45°','area':'Գունավոր մակերեսները մոտարկում են աշխատանքը։',
              'work':'Մեկ ամբողջ պտույտից հետո՝ +263 − 263 = 0 Ջ','balance':'5 → 6    •    −87 Ջ-ից մինչև մոտ −56 Ջ','ip':'5-րդ՝ 0,00726      •      7-րդ՝ 0,04066'}[view])


def force(d,t):
    label(d,36,48,'Դիմադրության ուժը և տեղաշարժը',30,INK,True,anchor='lm')
    x=lambda u:115+650*u
    y=lambda u:414-278*u
    u=clamp(t*1.6)*M.POS[2]['sF']/M.H
    arrow(d,(115,414),(812,414),INK,4);arrow(d,(115,414),(115,93),INK,4)
    for j in range(11):
        guide(d,(x(j/10),414),(x(j/10),115),GRID)
        guide(d,(115,y(j/10)),(765,y(j/10)),GRID)
    stroke(d,[(x(j/200),y(M.fre_shape(j/200))) for j in range(201)],TEAL,6)
    px,py=x(u),y(M.fre_shape(u))
    guide(d,(px,414),(px,py),RED,4);guide(d,(px,py),(115,py),RED,4)
    dot(d,(px,py),10,RED,GOLD)
    label(d,170,110,'Fդ, Ն',25,INK,True)
    label(d,48,167,'6860',23,RED,True)
    label(d,113,451,'0',24,DIM)
    label(d,770,451,'70 մմ',24,DIM)
    if t>.61:label(d,px,451,'46,4 մմ',26,RED,True)
    ribbon(d,'Սողնակի տեղաշարժը՝ մոտ 46,4 մմ     •     Դիրք 2')


def pole(d,t):
    label(d,38,40,'Բևեռը որոշում է քայլի թեքությունը',29,INK,True,anchor='lm')
    a,b,c=(82,138),(348,138),(348,397)
    arrow(d,a,(802,138),INK,3);guide(d,b,c)
    arrow(d,a,c,RED,5)
    for (x,y),s in zip((a,b,c),('P','O','−39 մմ')):
        dot(d,(x,y),7);label(d,x,y-30 if y<200 else y+37,s,25,INK,True)
    label(d,216,93,'40 մմ',25,BLUE,True)
    q,r=(544,250),(677,379.675)
    guide(d,q,(677,250));guide(d,(677,250),r)
    arrow(d,q,(544+133*clamp(2*t),250+129.675*clamp(2*t)),TEAL)
    label(d,610,215,'20 մմ',25,TEAL,True)
    label(d,748,330,'−19,5 մմ',24,TEAL,True)
    ribbon(d,'Զուգահեռ հատվածներ  •  լայնությունը կիսվել է, անկումն էլ է կիսվել։')


def loop(d,view,t):
    x=lambda z:146+7.8*z
    y=lambda z:199-7.8*z
    def point(u):
        a,b=FW.evaluate(C.FLYWHEEL,u)
        return x(a),y(b)
    arrow(d,(105,199),(823,199),INK,3)
    arrow(d,(146,466),(146,50),INK,3)
    label(d,72,70,'ΔT',28,INK,True);label(d,812,169,'Iₚ',27,INK,True)
    points=[point(i/40) for i in range(321)]
    stroke(d,points,'#bfceca',4)
    i=8*clamp(t*1.12) if view=='loop' else 8
    stroke(d,points[:1+round(i*40)],BLUE,6)
    if view=='pair':
        px,py=point(2)
        guide(d,(px,199),(px,199+(py-199)*clamp(3*t)),RED,4);guide(d,(146,py),(146+(px-146)*clamp(2*t-.6),py),RED,4)
        label(d,px,166,'55,1',24,RED,True);label(d,87,py,'−3,8',24,RED,True)
        dot(d,(px,py),13,RED,GOLD)
    if view in ('supports','intercepts'):
        for line,tag,sign,col in [(C.TANGENT_MAX,'a',1,TEAL),(C.TANGENT_MIN,'b',-1,RED)]:
            offset=sign*8*(1-clamp(t*2.1)) if view=='supports' else 0
            b=line['intercept_mm']+offset
            stroke(d,[(x(k),y(b+line['slope']*k)) for k in (0,84)],col,4)
            dot(d,(x(0),y(b)),7,col,col);label(d,119,y(b),tag,28,col,True)
            if offset==0:dot(d,point(line['contact_j']),10,col,GOLD)
        if view=='intercepts':
            a,b=y(C.FLYWHEEL['a_mm']),y(C.FLYWHEEL['b_mm'])
            yy=a+(b-a)*clamp((t-.2)*2.5)
            arrow(d,(64,a),(64,yy),RED,5);arrow(d,(64,yy),(64,a),RED,5)
            for yy in (a,b):guide(d,(59,yy),(101,yy))
            label(d,267,88,'ab ≈ 33,91 մմ',27,RED,True)
    else:
        offsets=[(-28,27),(12,-28),(27,25),(11,30),(-26,24),(-28,-16),(26,5),(22,-22)]
        for j,(a,b) in enumerate(offsets):
            px,py=point(j);label(d,px+a,py+b,j or '0/8',22,INK,True);dot(d,(px,py),6,BLUE)
        if view=='loop':dot(d,point(i),11,INK,GOLD)
    ribbon(d,{'pair':'Դիրք 2     •     Iₚ = 0,02800 կգ·մ²     •     ΔT ≈ −16,5 Ջ',
              'loop':'Շարժման հերթականությամբ՝ 0 → 1 → 2 → … → 8',
              'supports':'Վերին ու ստորին հենող ուղիղները սահմանում են թույլատրելի տատանումը։',
              'intercepts':'Չափում ենք ուղղաձիգ առանցքի վրա՝ a-ից մինչև b։'}[view])

def wheel(d,view,t):
    label(d,435,46,{'equivalent':'Համարժեք պտտվող մարմին','wheel':'Թափանիվի աշխատանքը','result':'Պահանջվող իներցիայի հաշվարկը'}[view],30,INK,True)
    x,y,r=227,271,157
    # Positive speed. Spin up in the first half-cycle and slow down in the second.
    a=math.tau*(3*t-.16*math.sin(math.tau*t))
    dot(d,(x,y),r,NAVY,GRID,7);dot(d,(x,y),r-27,TEAL,PAPER,5)
    for k in range(6):
        b=a+k*math.pi/3
        stroke(d,[(x,y),(x+133*math.cos(b),y+133*math.sin(b))],TEAL,19)
    dot(d,(x,y),34,NAVY,TEAL,6);dot(d,(x,y),14,INK,PAPER)
    dot(d,(x+(r-15)*math.cos(a),y+(r-15)*math.sin(a)),11,GOLD,GOLD)
    def row(y,title,value):
        label(d,625,y,title,23,DIM,False,400)
        label(d,625,y+49,value,30,INK,True,395)
    if view=='result':
        row(138,'Էներգիայի առանցքի հատվածը','33,91 × 4,35 ≈ 147,5 Ջ')
        row(274,'Բաժանարարը','0,05 × 21,99² ≈ 24,18')
        ribbon(d,'Iթ = ab · μΔT / (δ · ω₁²) ≈ 6,10 կգ·մ²')
    elif view=='equivalent':
        row(137,'Իրական օղակներ','T₂ + T₅')
        row(274,'Պայմանական մարմին','Iₚ · ω₁² / 2')
        ribbon(d,'Երկու դեպքում էլ կինետիկ էներգիան նույնն է։')
    else:
        row(158,'Թափանիվը','կուտակում է' if t<.5 else 'վերադարձնում է')
        w=(1-.34*math.cos(math.tau*t))**2
        d.rounded_rectangle((430,293,820,323),15,GRID)
        d.rounded_rectangle((430,293,430+212*w,323),15,TEAL if t<.5 else RED)
        label(d,625,365,'Կինետիկ էներգիա',24,DIM)
        ribbon(d,'Պայմանական պատկեր  •  Ավելցուկը պահում է, պակասը՝ լրացնում։')


@lru_cache(1)
def grid():
    im=Image.new('RGB',(870,570),PAPER);d=ImageDraw.Draw(im)
    for x in range(28,850,30):stroke(d,[(x,15),(x,555)],'#f0f2ed',1)
    for y in range(22,556,30):stroke(d,[(14,y),(855,y)],'#f0f2ed',1)
    return im


def diagram(view,t):
    im=grid().copy();d=ImageDraw.Draw(im)
    if view in ('vb','vc','vf','center','parts','accplan'):vectors(d,view,t)
    elif view in ('terms','compare','three'):bars(d,view,t)
    elif view in ('work','torque','area','balance','ip'):chart(d,view,t)
    elif view=='force':force(d,t)
    elif view=='pole':pole(d,t)
    elif view in ('pair','loop','supports','intercepts'):loop(d,view,t)
    elif view in ('wheel','equivalent','result'):wheel(d,view,t)
    else:linkage(d,view,t)
    return im


def plate(lesson,number,idx):
    scene=lesson['scenes'][idx]
    im=Image.new('RGB',(W,H),'#f2f4ec');d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,124),fill=NAVY)
    label(d,44,33,'ՄՄՏ   /   ՏԱՐԲԵՐԱԿ 1     •     '+('ՊԱՇՏՊԱՆՈՒԹՅՈՒՆ' if number==8 else f'ՏԵՍԱԴԱՍ {number:02}'),23,'#efc577',True,anchor='lm')
    label(d,1555,33,f'{idx+1:02} / {len(lesson["scenes"]):02}',23,'#cee0db',True,anchor='rm')
    label(d,43,84,scene['title'],42,PAPER,True,1510,'lm')
    d.rounded_rectangle((29,146,910,728),20,PAPER,GRID,2)
    x=961
    label(d,x,204,'ԻՄ ՀԻՄՆԱՎՈՐՈՒՄԸ' if number==8 else 'Ի՞ՆՉ Է ՑՈՒՅՑ ՏԱԼԻՍ ԳԾԱԳԻՐԸ',23,TEAL,True,anchor='lm')
    size=35
    while len(lines:=wrap(scene['idea'],size,582,True))>5:size-=1
    for i,s in enumerate(lines):label(d,x,277+i*48,s,size,INK,True,585,'lm')
    d.rounded_rectangle((949,528,1562,627),15,'#dbeae1')
    label(d,1255,576,scene['value'],35,TEAL,True,570)
    label(d,x,683,lesson['title'],24,DIM,False,580,'lm')
    d.rectangle((0,750,W,H),fill=NAVY)
    return im


def frame(base,scene,t,caption,progress):
    im=base.copy()
    if scene.get('sheet') and t<.23:
        panel=sheet_preview(*scene['sheet'])
    else:
        panel=diagram(scene['view'],(t-.23)/.77 if scene.get('sheet') else t)
    im.paste(panel,(35,152))
    d=ImageDraw.Draw(im)
    stroke(d,[(0,750),(progress*W,750)],GOLD,6)
    if caption:
        lines=caption.splitlines()
        assert len(lines)<=2
        for k,s in enumerate(lines):
            label(d,W//2,826+(2*k+1-len(lines))*24,s,34,PAPER,False,1480)
    return im


# Bounds in the original, uncropped sheet, as fractions of its width and height.
SHEETS = {1:'A3_1',2:'A3_2',3:'A4_graf',4:'A3_4'}
FOCUS = {
    'links':(1,(.07,.05,.84,.90)), 'ends':(1,(.17,.68,.31,.92)),
    'positions':(1,(.65,.23,.84,.49)), 'vc':(2,(.50,.09,.72,.47)),
    'brake':(1,(.59,.48,.80,.91)), 'terms':(1,(.30,.69,.49,.93)),
    'area':(3,(.035,.075,.975,.45)), 'work':(3,(.21,.46,.985,.91)),
    'balance':(3,(.215,.615,.986,.81)), 'three':(4,(.61,.045,.91,.637)),
    'loop':(4,(.615,.64,.934,.82)), 'intercepts':(4,(.62,.64,.719,.82))
}


@lru_cache(12)
def sheet_preview(sheet,box):
    im=Image.new('RGB',(870,570),PAPER)
    pic=Image.open(Path(__file__).resolve().parents[1]/f'thumb_{SHEETS[sheet]}.jpg')
    pic.thumbnail((842,550),Image.Resampling.LANCZOS)
    w,h=pic.size
    x,y=(870-w)//2,(570-h)//2
    im.paste(pic,(x,y))
    d=ImageDraw.Draw(im,'RGBA')
    a,b,c,e=box
    d.rounded_rectangle((x+a*w,y+b*h,x+c*w,y+e*h),9,(238,164,48,32),RED,5)
    return im
