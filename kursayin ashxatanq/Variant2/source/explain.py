"""bacatrutyun.html: a from-zero explanation of task 2 (variant 2), in the same style as the other subject's explanation page.
Run:  python3 explain.py   → ../bacatrutyun.html"""
import math, os
import model as M
import calc as C
from model import S, sub, add, scl, mag, ang

P2 = M.PA_POS
v2 = C.vchain(P2); a2 = C.achain(P2)

def t(x, nd=1):
    """number for KaTeX: decimal comma, unicode minus"""
    s = f"{C.r(x, nd):.{nd}f}".replace('.', '{,}')
    return s
def h(x, nd=1):
    """number for plain text"""
    return f"{C.r(x, nd):.{nd}f}".replace('.', ',').replace('-', '−')

COL = dict(s1='#d9480f', s2='#2b8a3e', s3='#7048e8', s4='#1971c2', s5='#c2255c', muted='#555', line='#000', soft='#eef3ff')

def markers(pid):
    out = '<defs>'
    for k, c in COL.items():
        out += (f'<marker id="{pid}-{k}" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="7" markerHeight="7" '
                f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0.8 L10,5 L0,9.2 z" fill="{c}"/></marker>')
    return out + '</defs>'

def f2(v): return f'{v:.1f}'

# ---------------- figure 1: the mechanism in the thick position ----------------
def mech_svg():
    Y = lambda p: (p[0], 270 - p[1])
    P = M.POS[P2]
    A, D = S(M.A), S(M.D); B, Cc, E, F, S2 = (S(P[k]) for k in ('B', 'C', 'E', 'F', 'S2'))
    def L(a, b, col, w=1.6, dash='', mk=None):
        a, b = Y(a), Y(b)
        d = f' stroke-dasharray="{dash}"' if dash else ''
        m = f' marker-end="url(#m1-{mk})"' if mk else ''
        return f'<line x1="{f2(a[0])}" y1="{f2(a[1])}" x2="{f2(b[0])}" y2="{f2(b[1])}" stroke="{col}" stroke-width="{w}"{d}{m} stroke-linecap="round"/>'
    def arc(c, r, a0, a1, col, w=0.6, dash='3 2', n=40):
        pts = [Y((c[0]+r*math.cos(math.radians(a0+(a1-a0)*k/n)), c[1]+r*math.sin(math.radians(a0+(a1-a0)*k/n)))) for k in range(n+1)]
        return f'<polyline points="{" ".join(f"{f2(p[0])},{f2(p[1])}" for p in pts)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>'
    def T(p, s, size=7, col='#000', anchor='middle', weight='400', italic=False):
        p = Y(p); st = ' font-style="italic"' if italic else ''
        return f'<text x="{f2(p[0])}" y="{f2(p[1])}" font-size="{size}" fill="{col}" text-anchor="{anchor}" dominant-baseline="central" font-weight="{weight}"{st}>{s}</text>'
    def J(p, r=2.2):
        p = Y(p); return f'<circle cx="{f2(p[0])}" cy="{f2(p[1])}" r="{r}" fill="#fff" stroke="#000" stroke-width="1"/>'
    def num(p, k, col):
        q = Y(p); return (f'<circle cx="{f2(q[0])}" cy="{f2(q[1])}" r="5" fill="{col}"/>'
                          f'<text x="{f2(q[0])}" y="{f2(q[1])}" font-size="6.5" fill="#fff" text-anchor="middle" dominant-baseline="central" font-weight="700">{k}</text>')
    def ground(c, up):
        s = 1 if up else -1; q = Y(c)
        out = f'<path d="M{f2(q[0])} {f2(q[1])} L{f2(q[0]-4)} {f2(q[1]-s*7)} L{f2(q[0]+4)} {f2(q[1]-s*7)} Z" fill="#fff" stroke="#000" stroke-width="0.9"/>'
        out += f'<line x1="{f2(q[0]-7)}" y1="{f2(q[1]-s*7)}" x2="{f2(q[0]+7)}" y2="{f2(q[1]-s*7)}" stroke="#000" stroke-width="1.1"/>'
        for k in range(8):
            x = q[0]-6.5+k*1.8
            out += f'<line x1="{f2(x)}" y1="{f2(q[1]-s*7)}" x2="{f2(x-2)}" y2="{f2(q[1]-s*10)}" stroke="#000" stroke-width="0.6"/>'
        return out
    o = [f'<svg viewBox="0 6 340 262" role="img" aria-label="Մեխանիզմը 2-րդ դիրքում՝ օղակների համարներով">', markers('m1')]
    o.append(L((90, 262), (90, 14), '#888', 0.7, '6 2 1 2'))                      # slider guide
    o.append(T((95, 18), 'yy', 6.5, '#555', 'start', italic=True))
    o.append(arc(D, M.ED, ang(sub(M.E0, M.D))-6, ang(sub(M.E0p, M.D))+6, '#999'))
    o.append(arc(D, M.CD, ang(sub(M.C0, M.D))-6, ang(sub(M.C0p, M.D))+6, '#999'))
    o.append(arc(A, M.ABS, 0, 360, '#999', n=72))
    q = [Y(D), Y(Cc), Y(E)]
    o.append(f'<polygon points="{" ".join(f"{f2(p[0])},{f2(p[1])}" for p in q)}" fill="{COL["s3"]}" fill-opacity=".09" stroke="none"/>')
    o.append(L(D, Cc, COL['s3'], 2.6)); o.append(L(D, E, COL['s3'], 2.6)); o.append(L(Cc, E, COL['s3'], 0.7, '3 2'))
    o.append(L(A, B, COL['s1'], 2.8)); o.append(L(B, Cc, COL['s2'], 2.6)); o.append(L(E, F, COL['s4'], 2.6))
    rail = [(86.5, 70), (86.5, 14)]; o.append(L(rail[0], rail[1], '#000', 1.0))
    for k in range(18):
        y = 68-k*3.1; o.append(L((86.5, y), (83.5, y-2.2), '#000', 0.5))
    fq = Y(F); o.append(f'<rect x="{f2(fq[0]-4)}" y="{f2(fq[1]-6.5)}" width="8" height="13" fill="#fff" stroke="{COL["s5"]}" stroke-width="2"/>')
    o.append(ground(A, False)); o.append(ground(D, True))
    for p in (A, D, B, Cc, E, F): o.append(J(p))
    q = Y(S2); o.append(f'<circle cx="{f2(q[0])}" cy="{f2(q[1])}" r="1.8" fill="#000"/>')
    # angle α at D
    a0, a1 = ang(sub(E, D)), ang(sub(Cc, D)); o.append(arc(D, 26, a0, a1, '#000', 0.7, ''))
    o.append(T(add(D, (2, -32)), 'α = 50°', 6.5))
    # ω1 arrow (clockwise) around A
    pts = [(A[0]+11*math.cos(math.radians(a)), A[1]+11*math.sin(math.radians(a))) for a in range(250, 130, -10)]
    o.append(f'<polyline points="{" ".join(f"{f2(Y(p)[0])},{f2(Y(p)[1])}" for p in pts)}" fill="none" stroke="{COL["s1"]}" stroke-width="1.2" marker-end="url(#m1-s1)"/>')
    o.append(T(add(A, (-19, 2)), 'ω<tspan font-size="4.5" dy="1.5">1</tspan>', 7.5, COL['s1'], italic=True))
    # labels
    for p, s, d in ((A, 'A', (8, -4)), (D, 'D', (-7, 4)), (B, 'B', (4, 7)), (Cc, 'C', (-6, -5)), (E, 'E', (-7, 0)), (F, 'F', (9, 0)), (S2, 'S₂', (0, 6))):
        o.append(T(add(p, d), s, 8, '#000', italic=True))
    for p, k, col in ((add(scl(add(A, B), 0.5), (9, 0)), 1, COL['s1']), (add(scl(add(B, Cc), 0.5), (0, -7)), 2, COL['s2']), (add(scl(add(D, Cc), 0.5), (8, 2)), 3, COL['s3']),
                      (add(scl(add(D, E), 0.5), (-8, 0)), 3, COL['s3']), (add(scl(add(E, F), 0.5), (-8, 0)), 4, COL['s4']), (add(F, (-12, 0)), 5, COL['s5'])):
        o.append(num(p, k, col))
    o.append(T((200, 30), 'մեխանիզմը 2-րդ (հաստ) դիրքում', 7, '#555'))
    o.append('</svg>')
    return ''.join(o)

# ---------------- figure 2: extreme positions ----------------
def extreme_svg():
    Y = lambda p: (p[0], 270 - p[1])
    A, D = S(M.A), S(M.D); C0, C0p, B0, B0p, E0, E0p = (S(getattr(M, k)) for k in ('C0', 'C0p', 'B0', 'B0p', 'E0', 'E0p'))
    def L(a, b, col, w=1.6, dash=''):
        a, b = Y(a), Y(b); d = f' stroke-dasharray="{dash}"' if dash else ''
        return f'<line x1="{f2(a[0])}" y1="{f2(a[1])}" x2="{f2(b[0])}" y2="{f2(b[1])}" stroke="{col}" stroke-width="{w}"{d} stroke-linecap="round"/>'
    def T(p, s, size=7, col='#000', anchor='middle', italic=False):
        p = Y(p); st = ' font-style="italic"' if italic else ''
        return f'<text x="{f2(p[0])}" y="{f2(p[1])}" font-size="{size}" fill="{col}" text-anchor="{anchor}" dominant-baseline="central"{st}>{s}</text>'
    def J(p, r=2):
        p = Y(p); return f'<circle cx="{f2(p[0])}" cy="{f2(p[1])}" r="{r}" fill="#fff" stroke="#000" stroke-width="1"/>'
    o = ['<svg viewBox="70 4 270 146" role="img" aria-label="Եզրային դիրքերը. ձգված և ծալված">']
    o.append(L(D, C0, '#999', 0.8, '3 2')); o.append(L(D, C0p, '#999', 0.8, '3 2'))
    # stretched: A-B0-C0
    o.append(L(A, B0, COL['s1'], 2.6)); o.append(L(B0, C0, COL['s2'], 2.2))
    # folded: C0'-A-B0'
    o.append(L(C0p, A, COL['s2'], 2.2, '5 2')); o.append(L(A, B0p, COL['s1'], 2.6))
    for p in (A, D, C0, C0p, B0, B0p): o.append(J(p))
    for p, s, d in ((A, 'A', (2, -7)), (D, 'D', (-7, 3)), (C0, 'C₀', (-7, -4)), (C0p, 'C₀′', (-8, 5)), (B0, 'B₀', (0, -7)), (B0p, 'B₀′', (6, -6))):
        o.append(T(add(p, d), s, 8, '#000', italic=True))
    o.append(T((200, 150), f'AC₀ = AB + BC = {h(C.AC0)}', 7, COL['s2']))
    o.append(T((235, 186), f'AC₀′ = BC − AB = {h(C.AC0P)}', 7, COL['s2']))
    o.append('</svg>')
    return ''.join(o)

# ---------------- figure 3 / 4: plans of the thick position ----------------
def plan_svg(kind):
    if kind == 'v':
        pts = M.vplan(P2); k = 4.2; pid = 'mv'
        segs = [('p', 'b', 's1', 2.2, '', '⊥AB'), ('p', 'c', 's3', 2.2, '', '⊥CD'), ('b', 'c', 's2', 1.5, '', ''),
                ('p', 'e', 's3', 2.2, '', '⊥DE'), ('e', 'f', 's4', 1.5, '', '⊥EF'), ('p', 'f', 's5', 2.2, '', '∥ yy'), ('p', 's2', 's2', 1.1, '4 2', '')]
        names = dict(p='p (a, d)', b='b', c='c', e='e', f='f', s2='s₂')
        offs = dict(p=(-16, 0), b=(7, 1), c=(-6, -5), e=(7, 0), f=(-6, 2), s2=(-8, -4))
        tri = [('c', 'e')]
    else:
        pts = M.aplan(P2); k = 2.5; pid = 'ma'
        segs = [('pi', 'b', 's1', 2.2, '', ''), ('b', 'n2', 's2', 1.4, '', ''), ('n2', 'c', 's2', 1.4, '', ''),
                ('pi', 'n3', 's3', 1.4, '', ''), ('pi', 'c', 's3', 2.2, '', ''), ('pi', 'e', 's3', 2.2, '', ''),
                ('e', 'n4', 's4', 1.4, '', ''), ('n4', 'f', 's4', 1.4, '', ''), ('pi', 'f', 's5', 2.2, '', ''), ('pi', 's2', 's2', 1.1, '4 2', '')]
        names = dict(pi='π (a, d)', b='b', n2='n₂', c='c', n3='n₃', e='e', n4='n₄', f='f', s2='s₂')
        offs = dict(pi=(17, 2), b=(-6, 2), n2=(8, 1), c=(-7, -5), n3=(-9, 5), e=(7, 0), n4=(-8, -2), f=(6, -3), s2=(-8, 0))
        tri = [('c', 'e'), ('b', 'c')]
    P = {n_: (p[0]*k, -p[1]*k) for n_, p in pts.items()}
    xs = [p[0] for p in P.values()]; ys = [p[1] for p in P.values()]
    x0, x1, y0, y1 = min(xs)-34, max(xs)+34, min(ys)-22, max(ys)+22
    o = [f'<svg viewBox="{f2(x0)} {f2(y0)} {f2(x1-x0)} {f2(y1-y0)}" style="max-width:{int((x1-x0)*1.9)}px" role="img">', markers(pid)]
    for a, b in tri:
        o.append(f'<line x1="{f2(P[a][0])}" y1="{f2(P[a][1])}" x2="{f2(P[b][0])}" y2="{f2(P[b][1])}" stroke="#999" stroke-width="0.8" stroke-dasharray="3 2"/>')
    for a, b, col, w, dash, lab in segs:
        A_, B_ = P[a], P[b]
        if math.dist(A_, B_) < 3: continue
        d = f' stroke-dasharray="{dash}"' if dash else ''
        o.append(f'<line x1="{f2(A_[0])}" y1="{f2(A_[1])}" x2="{f2(B_[0])}" y2="{f2(B_[1])}" stroke="{COL[col]}" stroke-width="{w}"{d} marker-end="url(#{pid}-{col})"/>')
        if lab:
            mx, my = (A_[0]+B_[0])/2, (A_[1]+B_[1])/2; ux, uy = (B_[0]-A_[0]), (B_[1]-A_[1]); L_ = math.hypot(ux, uy)
            nx, ny = -uy/L_, ux/L_; rot = math.degrees(math.atan2(uy, ux))
            if rot > 90: rot -= 180
            if rot < -90: rot += 180
            o.append(f'<text x="{f2(mx+nx*6)}" y="{f2(my+ny*6)}" font-size="7" fill="#555" text-anchor="middle" dominant-baseline="central" transform="rotate({rot:.0f} {f2(mx+nx*6)} {f2(my+ny*6)})">{lab}</text>')
    for n_, p in P.items():
        o.append(f'<circle cx="{f2(p[0])}" cy="{f2(p[1])}" r="1.8" fill="#000"/>')
        dx, dy = offs[n_]
        o.append(f'<text x="{f2(p[0]+dx)}" y="{f2(p[1]+dy)}" font-size="9" text-anchor="middle" dominant-baseline="central" font-style="italic">{names[n_]}</text>')
    o.append('</svg>')
    return ''.join(o)

# ---------------- interactive rotator (end of the page) ----------------
def rotator_html():
    import json
    q = M.circ_int(M.B0, M.BCS, M.D, M.CD)
    br = 0 if math.dist(q[0], M.C0) < math.dist(q[1], M.C0) else 1
    K = dict(A=list(M.A), AB=M.ABS, BC=M.BCS, CD=M.CD, ED=M.ED, EF=M.EF, AL=M.ALPHA, MU=M.MU, W1=M.W1,
             MUV=M.MUV, TH0=M.TH0, br=br, H=M.H, F0=list(M.F0), col=COL)
    return ROT_HTML.replace('ROT_CONST', json.dumps(K))

ROT_HTML = r'''
  <div class="card" id="rotor">
    <h2>Պտտիր մեխանիզմը ինքդ</h2>
    <p>Բռնիր <b>B</b> կետը և պտտիր AB մղիչը: Մղիչը փոքր է, ուստի կարող ես քաշել սխեմայի ցանկացած տեղից. մղիչը կնայի դեպի մատդ (մկնիկը), A-ի շուրջը: Կարող ես նաև սեղմել «▶ Պտտել» կամ ընտրել 0–7 դիրքերից մեկը: Աջ կողմում արագությունների պլանն է նույն պահի համար, նույն μ<sub>v</sub> = @@hMUV@@ (մ/վ)/մմ մասշտաբով: Մանուշակագույն եռանկյունը (p, c, e) միշտ նման է CDE լծակին. ստուգիր, որ pe/pc = 1,111 և ∠cpe = 50° ցանկացած դիրքում:</p>
    <div class="rot">
      <div><svg id="rotMech" class="grab" role="img" aria-label="Մեխանիզմ"></svg><p class="cap">Մեխանիզմը (ω<sub>1</sub>-ը ժամացույցի սլաքով)</p></div>
      <div><svg id="rotPlan" role="img" aria-label="Արագությունների պլան"></svg><p class="cap">Արագությունների պլանը (p-ն՝ բևեռը)</p></div>
    </div>
    <div class="rotctl">
      <button type="button" id="rotPlay">▶ Պտտել</button>
      <label><span>φ<sub>1</sub> = <b id="rotPhiTxt">0°</b></span><input type="range" id="rotPhi" min="0" max="360" step="0.5" value="0"></label>
    </div>
    <div class="rotctl" id="rotPos"><span>Դիրք՝</span></div>
    <div class="tbl"><table id="rotTab"></table></div>
  </div>
<script>
(function(){
const K = ROT_CONST, C = K.col, A = K.A, D = [0,0], R = Math.PI/180;
const ex = id => document.getElementById(id);
const mech = ex('rotMech'), plan = ex('rotPlan');
const nf = (x, d) => x.toFixed(d).replace('.', ',').replace('-', '−');
function cint(c1, r1, c2, r2){
  const dx = c2[0]-c1[0], dy = c2[1]-c1[1], d = Math.hypot(dx, dy);
  const a = (r1*r1-r2*r2+d*d)/(2*d), h = Math.sqrt(Math.max(r1*r1-a*a, 0));
  const ux = dx/d, uy = dy/d, px = c1[0]+a*ux, py = c1[1]+a*uy;
  return [[px-h*uy, py+h*ux], [px+h*uy, py-h*ux]];
}
function rot(p, deg, s){ const c = Math.cos(deg*R), n = Math.sin(deg*R); return [(p[0]*c-p[1]*n)*s, (p[0]*n+p[1]*c)*s]; }
function pos(phi){
  const t = (K.TH0-phi)*R, B = [A[0]+K.AB*Math.cos(t), A[1]+K.AB*Math.sin(t)];
  const Cp = cint(B, K.BC, D, K.CD)[K.br], E = rot(Cp, -K.AL, K.ED/K.CD);
  const F = [0, E[1]-Math.sqrt(Math.max(K.EF*K.EF-E[0]*E[0], 0))];
  return {B, C:Cp, E, F};
}
function kin(P){
  const r = (p, q) => [(p[0]-q[0])*K.MU, (p[1]-q[1])*K.MU], ck = (w, v) => [-w*v[1], w*v[0]];
  const rAB = r(P.B, A), rCB = r(P.C, P.B), rCD = r(P.C, D), rED = r(P.E, D), rFE = r(P.F, P.E);
  const VB = ck(-K.W1, rAB);
  const a11 = -rCB[1], a12 = rCD[1], a21 = rCB[0], a22 = -rCD[0], b1 = -VB[0], b2 = -VB[1], det = a11*a22-a12*a21;
  const w2 = (b1*a22-a12*b2)/det, w3 = (a11*b2-b1*a21)/det;
  const VC = ck(w3, rCD), VE = ck(w3, rED), w4 = VE[0]/rFE[1], VFE = ck(w4, rFE);
  return {VB, VC, VE, VF:[VE[0]+VFE[0], VE[1]+VFE[1]], w2, w3, w4};
}
// fixed view boxes over a full turn
let mb = [A[0], A[0], A[1], A[1]], pm = 0;
const grow = p => { mb[0] = Math.min(mb[0], p[0]); mb[1] = Math.max(mb[1], p[0]); mb[2] = Math.min(mb[2], p[1]); mb[3] = Math.max(mb[3], p[1]); };
for (let f = 0; f < 360; f += 2){
  const P = pos(f); [D, P.B, P.C, P.E, P.F].forEach(grow);
  const V = kin(P); [V.VB, V.VC, V.VE, V.VF].forEach(v => pm = Math.max(pm, Math.hypot(v[0], v[1])/K.MUV));
}
const pad = 22;
mech.setAttribute('viewBox', `${mb[0]-pad} ${-mb[3]-pad} ${mb[1]-mb[0]+2*pad} ${mb[3]-mb[2]+2*pad}`);
const pr = pm+14; plan.setAttribute('viewBox', `${-pr} ${-pr} ${2*pr} ${2*pr}`);
const defs = '<defs>' + Object.keys(C).map(k => `<marker id="rm-${k}" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="7" markerHeight="7" markerUnits="userSpaceOnUse" orient="auto"><path d="M0,0.8 L10,5 L0,9.2 z" fill="${C[k]}"/></marker>`).join('') + '</defs>';
const Y = p => [p[0], -p[1]];
const ln = (a, b, col, w, dash, arrow) => { a = Y(a); b = Y(b);
  return `<line x1="${a[0].toFixed(2)}" y1="${a[1].toFixed(2)}" x2="${b[0].toFixed(2)}" y2="${b[1].toFixed(2)}" stroke="${col}" stroke-width="${w}" stroke-linecap="round"${dash ? ` stroke-dasharray="${dash}"` : ''}${arrow ? ` marker-end="url(#rm-${arrow})"` : ''}/>`; };
const tx = (p, s, dx, dy, sz, col) => { p = Y(p); return `<text x="${(p[0]+dx).toFixed(1)}" y="${(p[1]+dy).toFixed(1)}" font-size="${sz||9}" fill="${col||'#000'}" text-anchor="middle" dominant-baseline="central" font-style="italic">${s}</text>`; };
const dot = (p, r, fill, stroke) => { p = Y(p); return `<circle cx="${p[0].toFixed(2)}" cy="${p[1].toFixed(2)}" r="${r}" fill="${fill}" stroke="${stroke||'#000'}" stroke-width="1"/>`; };
function ground(p){ const q = Y(p); let s = `<path d="M${q[0]},${q[1]} l-7,11 h14 z" fill="#fff" stroke="#000" stroke-width="1"/>`;
  for (let i = -8; i < 8; i += 3.5) s += `<line x1="${q[0]+i}" y1="${q[1]+11}" x2="${q[0]+i-3}" y2="${q[1]+15}" stroke="#000" stroke-width=".7"/>`; return s; }
// static background of the mechanism: B circle, 8 positions, slider guide
let bg = defs;
{ const a = Y(A); bg += `<circle cx="${a[0]}" cy="${a[1]}" r="${K.AB}" fill="none" stroke="#999" stroke-width=".7" stroke-dasharray="3 2"/>`; }
for (let i = 0; i < 8; i++){ const P = pos(45*i), u = [P.B[0]-A[0], P.B[1]-A[1]], L = Math.hypot(u[0], u[1]);
  bg += dot(P.B, 1.3, '#999', '#999') + tx([A[0]+u[0]/L*(K.AB+9), A[1]+u[1]/L*(K.AB+9)], i, 0, 0, 7, '#777'); }
bg += `<line x1="-6" y1="${-mb[3]-6}" x2="-6" y2="${-mb[2]+6}" stroke="#000" stroke-width=".8"/><line x1="6" y1="${-mb[3]-6}" x2="6" y2="${-mb[2]+6}" stroke="#000" stroke-width=".8"/>`;
bg += ground(A) + ground(D);
let phi = 0, playing = false, last = 0;
const posBox = ex('rotPos');
for (let i = 0; i < 8; i++){ const b = document.createElement('button'); b.type = 'button'; b.textContent = i; b.onclick = () => { stop(); set(45*i); }; posBox.appendChild(b); }
function draw(){
  const P = pos(phi), V = kin(P);
  let s = bg;
  s += `<polygon points="${[D, P.C, P.E].map(p => Y(p).map(v => v.toFixed(2)).join(',')).join(' ')}" fill="${C.s3}" fill-opacity=".12" stroke="none"/>`;
  s += ln(D, P.C, C.s3, 3) + ln(D, P.E, C.s3, 3) + ln(P.C, P.E, C.s3, .8, '3 2');
  s += ln(P.B, P.C, C.s2, 3) + ln(P.E, P.F, C.s4, 3) + ln(A, P.B, C.s1, 3.4);
  { const f = Y(P.F); s += `<rect x="${(f[0]-5).toFixed(2)}" y="${(f[1]-8).toFixed(2)}" width="10" height="16" fill="#fff" stroke="${C.s5}" stroke-width="2"/>`; }
  s += dot(A, 2.2, '#fff') + dot(D, 2.2, '#fff') + dot(P.C, 2.2, '#fff') + dot(P.E, 2.2, '#fff') + dot(P.F, 2.2, '#fff');
  s += dot(P.B, 6, C.s1, '#fff');
  s += tx(A, 'A', 0, -10) + tx(D, 'D', -11, -4) + tx(P.B, 'B', 11, -9, 10, C.s1) + tx(P.C, 'C', 10, -6) + tx(P.E, 'E', -10, 0) + tx(P.F, 'F', 13, 0);
  mech.innerHTML = s;
  // velocity plan, plan-mm = V / mu_v
  const m = v => [v[0]/K.MUV, v[1]/K.MUV], p = [0, 0], b = m(V.VB), c = m(V.VC), e = m(V.VE), f = m(V.VF);
  let q = defs + `<polygon points="${[p, c, e].map(t => Y(t).map(v => v.toFixed(2)).join(',')).join(' ')}" fill="${C.s3}" fill-opacity=".15" stroke="#999" stroke-width=".7" stroke-dasharray="3 2"/>`;
  const vec = (a, z, col, w, dash) => Math.hypot(z[0]-a[0], z[1]-a[1]) > 2.5 ? ln(a, z, C[col], w, dash, col) : '';
  q += vec(b, c, 's2', 1.6) + vec(e, f, 's4', 1.6) + vec(p, b, 's1', 2.4) + vec(p, c, 's3', 2.4) + vec(p, e, 's3', 2.4) + vec(p, f, 's5', 2.4);
  q += dot(p, 2, '#000') + tx(p, 'p', -8, 6);
  [[b, 'b'], [c, 'c'], [e, 'e'], [f, 'f']].forEach(([z, n]) => { const L = Math.hypot(z[0], z[1]) || 1; q += tx(z, n, z[0]/L*8, -z[1]/L*8, 10); });
  plan.innerHTML = q;
  // numbers
  const vl = v => Math.hypot(v[0], v[1]), pc = vl(c), pe = vl(e);
  let ang = '—', rat = '—';
  if (pc > 0.5){ rat = nf(pe/pc, 3); let a = Math.abs((Math.atan2(e[1], e[0])-Math.atan2(c[1], c[0]))/R); if (a > 180) a = 360-a; ang = nf(a, 1)+'°'; }
  const row = (k, mm, v) => `<tr><th scope="row">${k}</th><td>${mm}</td><td>${v}</td></tr>`;
  ex('rotTab').innerHTML = '<tr><th></th><th>պլանում, մմ</th><th>իրական</th></tr>'
    + row('V<sub>B</sub>', nf(vl(b), 1), nf(vl(V.VB), 3)+' մ/վ') + row('V<sub>C</sub>', nf(pc, 1), nf(vl(V.VC), 3)+' մ/վ')
    + row('V<sub>E</sub>', nf(pe, 1), nf(vl(V.VE), 3)+' մ/վ') + row('V<sub>F</sub>', nf(vl(f), 1), nf(vl(V.VF), 3)+' մ/վ '+(V.VF[1] < -1e-6 ? '↓' : V.VF[1] > 1e-6 ? '↑' : ''))
    + row('ω<sub>3</sub>', '', nf(Math.abs(V.w3), 2)+' վ⁻¹') + row('pe / pc', rat, 'պետք է լինի 1,111')
    + row('∠cpe', ang, 'պետք է լինի 50°');
  ex('rotPhiTxt').textContent = nf(phi, 1).replace(',0', '')+'°';
  ex('rotPhi').value = phi;
  posBox.querySelectorAll('button').forEach((bt, i) => bt.classList.toggle('on', Math.abs(phi-45*i) < 0.6));
}
function set(f){ phi = ((f % 360)+360) % 360; draw(); }
function stop(){ playing = false; ex('rotPlay').textContent = '▶ Պտտել'; }
function tick(t){ if (!playing) return; if (last) set(phi + (t-last)*0.045); last = t; requestAnimationFrame(tick); }
ex('rotPlay').onclick = () => { if (playing) stop(); else { playing = true; last = 0; ex('rotPlay').textContent = '⏸ Կանգնեցնել'; requestAnimationFrame(tick); } };
ex('rotPhi').oninput = ev => { stop(); set(+ev.target.value); };
let drag = false;
function pt(ev){ const s = mech.createSVGPoint(); s.x = ev.clientX; s.y = ev.clientY; const p = s.matrixTransform(mech.getScreenCTM().inverse()); return [p.x, -p.y]; }
function toPhi(ev){ const p = pt(ev); set(K.TH0 - Math.atan2(p[1]-A[1], p[0]-A[0])/R); }
mech.addEventListener('pointerdown', ev => { drag = true; stop(); mech.setPointerCapture(ev.pointerId); mech.classList.add('hold'); toPhi(ev); ev.preventDefault(); });
mech.addEventListener('pointermove', ev => { if (drag) toPhi(ev); });
const up = () => { drag = false; mech.classList.remove('hold'); };
mech.addEventListener('pointerup', up); mech.addEventListener('pointercancel', up);
set(45*2);
})();
</script>
'''

# ---------------- page ----------------
R = dict(
    MUL=t(M.MU, 5), L1S=t(M.L1S, 0), H=t(M.H, 2), L2S=t(M.L2S, 2), EF=t(M.EF, 2), ED=t(M.ED, 2), CD=t(M.CD, 2), CE=t(C.CE_S, 2),
    AC0=t(C.AC0), AC0P=t(C.AC0P), SUM=t(C.AC0+C.AC0P), BC=t(C.BC, 2), AB=t(C.AB, 2), LAB=t(C.LAB, 4), LBC=t(C.LBC, 4),
    PSI=t(M.PSI), PHIW=t(M.PHI_W), PHII=t(M.PHI_I), K=t(M.PHI_W/M.PHI_I, 2), GMIN=t(M.GAMMA_MIN),
    W1=t(C.W1, 2), VB=t(C.VB, 3), MUV=t(M.MUV, 5), MUACC=t(M.MUA, 4), AB_ACC=t(C.AB_ACC, 2), W1SQ=t(C.W1**2, 1),
    pc=t(v2['pc']), bc=t(v2['bc']), pe=t(v2['pe']), ef=t(v2['ef']), pf=t(v2['pf']), ps2=t(v2['ps2']),
    VC=t(v2['VC'], 3), VCB=t(v2['VCB'], 3), VE=t(v2['VE'], 3), VFE=t(v2['VFE'], 3), VF=t(v2['VF'], 3), VS2=t(v2['VS2'], 3),
    w2=t(v2['w2'], 2), w3=t(v2['w3'], 2), w4=t(v2['w4'], 2),
    aCBn=t(a2['aCBn'], 2), aCDn=t(a2['aCDn'], 2), aFEn=t(a2['aFEn'], 2), bn2=t(a2['bn2']), pin3=t(a2['pin3']), en4=t(a2['en4']),
    n2c=t(a2['n2c']), n3c=t(a2['n3c']), n4f=t(a2['n4f']), pic=t(a2['pic']), pie=t(a2['pie']), pif=t(a2['pif']), pis2=t(a2['pis2']),
    aCBt=t(a2['aCBt'], 2), aCDt=t(a2['aCDt'], 2), aFEt=t(a2['aFEt'], 2), aC=t(a2['aC'], 2), aE=t(a2['aE'], 2), aF=t(a2['aF'], 2), aS2=t(a2['aS2'], 2),
    e2=t(a2['e2'], 1), e3=t(a2['e3'], 1), e4=t(a2['e4'], 1),
    VB0=t(C.vchain(0)['VCB'], 3), W20=t(C.vchain(0)['w2'], 2),
)
def g(x, nd=3): return f"{C.r(x, nd):.{nd}f}".rstrip('0').rstrip('.').replace('.', ',')
_lk = [C.LAB, C.LBC, M.lCD, M.AD]
TXT0 = dict(V='2', ROW='2', n1=str(M.n1), HFmm=str(M.DATA['HF']), HFm=g(M.HF), L1mm=str(M.DATA['L1']), L2mm=str(M.DATA['L2']),
            lEFmm=str(M.DATA['lEF']), lEDmm=str(M.DATA['lED']), G2=str(M.DATA['G2']), G5=str(M.DATA['G5']), IS2=str(M.DATA['IS2']), IS2KG=g(M.DATA['IS2']*1e-3),
            FMAX=f"{M.FMAX:.0f}", YMAX=h(C.FRE_MAX_MM, 0), lCDm=g(M.lCD), hED=h(M.ED, 2), hCD=h(M.CD, 2), hEF=h(M.EF, 2), hH=h(M.H, 2),
            hABr=h(C.AB, 1), hBCr=h(C.BC, 1), hSUMr=h(C.AB+C.BC, 1), hSUMr1=h(C.r(C.AB, 1)+C.r(C.BC, 1), 1), hSUM=h(C.AB+C.BC, 1),
            GLAB=g(C.LAB, 4), GLBC=g(C.LBC, 4), GAD=g(M.AD, 4), GS1=g(C.LAB+M.AD, 4), GS2=g(C.LBC+M.lCD, 4),
            tL1=t(M.L1, 2), tHF=g(M.HF).replace(',', '{,}'), tL2=g(M.L2).replace(',', '{,}'), tlEF=g(M.lEF).replace(',', '{,}'),
            tlED=g(M.lED).replace(',', '{,}'), tlCD=g(M.lCD).replace(',', '{,}'), tED=t(M.ED, 2), tCD=t(M.CD, 2))
TXT0['hMUWORK'] = h(C.MU_A, 2)
TXT = dict(hpc=h(v2['pc']), hVC=h(v2['VC'], 3), hpf=h(v2['pf']), hVF=h(v2['VF'], 3), hVB=h(C.VB, 3), hAB=h(C.AB, 2), hBC=h(C.BC, 2),
           hPSI=h(M.PSI), hGMIN=h(M.GAMMA_MIN), hW1=h(C.W1, 2), hMUV=h(M.MUV, 5), hMUA=h(M.MUA, 4), haF=h(a2['aF'], 2), hw3=h(v2['w3'], 2),
           hw31=h(C.vchain(1)['w3'], 2), hw33=h(C.vchain(3)['w3'], 2), hn4f=h(a2['n4f']), hn2c=h(a2['n2c']), hn3c=h(a2['n3c']), hpe=h(v2['pe']))

from mpgraph import mp_graph, PROJ_SVG
_m2, _m4 = C.MP[2], C.MP[4]
def _sg(x): return ('+' if x > 0 else '') + h(x)
R.update(KM=t(C.KM, 7), ys2=t(_m2['ys2']), pf2=t(_m2['pf']), Fr2=t(_m2['Fr'], 0), t2=t(_m2['t2'], 2), t5=t(_m2['t5'], 2), tr=t(_m2['tr'], 2),
         M2=t(_m2['M']), MMAX=t(C.MP_MAX), MUM=t(C.MU_M, 2), MUPHI=t(C.MU_PHI, 3))
TXT.update(hsF1=h(M.POS[1]['sF']/M.H, 2), hys2=h(_m2['ys2']), hpf2=h(_m2['pf']), hFr2=h(_m2['Fr'], 0), hM2=h(_m2['M']), hM4=h(_m4['M']), hpf4=h(_m4['pf']))
from graf import a4_sheet, A4_CSS
import sheet as SH
R.update(A4CSS=SH.SHEET_CSS + A4_CSS, K20=t(20/C.OP, 2), OP=str(C.OP), MUWORK=t(C.MU_A, 2), AR8=t(C.AR[8]), AR8P=t(-C.AR[8]), ACYC=t(C.A_CYCLE, 0), AOV=t(C.A_CYCLE/(2*3.14)),
         YMM=t(C.YMM), MM=t(C.M_M), DEMAX=t(C.DE_MAX*C.MU_A), DEMIN=t(C.DE_MIN*C.MU_A), DERANGE=t(C.DE_RANGE))
TXT.update(YMIDTXT=', '.join(f'{k}–{k+1}: {h(C.YMID[k])}' for k in range(8)), AM3=h(C.AM[3]), DE3=h(C.DE[3]), JMAX=str(C.J_MAX), JMIN=str(C.J_MIN),
           hMM=h(C.M_M), AR3S=('+ ' if C.AR[3] > 0 else '− ') + h(abs(C.AR[3])))
AROWS = ''.join(f'<tr{" class=hl" if j in (C.J_MAX, C.J_MIN) else ""}><td>{j}</td><td>{h(C.YMID[j-1]) if j else ""}</td><td>{h(C.AR[j])}</td><td>{h(C.AM[j])}</td><td>{h(C.DE[j])}</td><td>{h(C.DE[j]*C.MU_A)}</td></tr>' for j in range(9))
MPROWS = ''.join(f'<tr{" class=hl" if j == 2 else ""}><td>{j}</td><td>{_sg(x["ys2"])}</td><td>{h(x["pf"])}</td><td>{x["a5"]}°</td><td>{h(x["Fr"],0)}</td><td>{h(x["M"])}</td><td>{h(x["Mmm"])}</td></tr>' for j, x in enumerate(C.MP))

from graf4 import a3_sheet4, A3_4_CSS
if A3_4_CSS != A4_CSS:
    R['A4CSS'] += A3_4_CSS
_ip = C.IP; _i2 = _ip[2]
R.update(IM2=t(C.M2, 2), IM5=t(C.M5, 2), IIS2=t(C.IS2, 2), GACC=str(C.G_ACC), IVS2=t(_i2['VS2'], 3), IW2=t(_i2['w2'], 2), IVF=t(_i2['VF'], 3),
         IA=t(_i2['a'], 5), IB=t(_i2['b'], 5), IFF=t(_i2['f'], 5), IT2=t(_i2['t2'], 6), ITW=t(_i2['tw'], 6), IT5=t(_i2['t5'], 6), II2=t(_i2['I'], 5),
         IMAX=t(C.IP_MAX, 5), IMUI=t(C.MU_I*1e4, 3), IYMAX=str(C.IP_YMAX))
TXT.update(hJIMAX=str(C.J_IMAX), hIS2=h(C.IS2, 2))
IPROWS = ''.join(f'<tr{" class=hl" if j == C.J_IMAX else ""}><td>{j}</td><td>{h(x["a"],5)}</td><td>{h(x["b"],5)}</td><td>{h(x["f"],5)}</td><td>{h(x["I"],5)}</td><td>{h(x["Imm"])}</td></tr>' for j, x in enumerate(_ip))

R.update(FWDELTA=t(C.DELTA,2), FWMUI=t(C.MU_I,7), FWTMAX=t(C.TAN_PSI_MAX,6), FWTMIN=t(C.TAN_PSI_MIN,6),
         FWPMAX=t(C.PSI_MAX,3), FWPMIN=t(C.PSI_MIN,3), FWA=t(C.TANGENT_MAX['intercept_mm'],3),
         FWB=t(C.TANGENT_MIN['intercept_mm'],3), FWAB=t(C.AB_MM,3), FWI=t(C.I_FLYWHEEL,2),
         FWX2=t(C.EM_ROWS[2]['Imm']), FWY2=t(C.EM_ROWS[2]['DEmm']), FWE2=t(C.EM_ROWS[2]['DEjoule'],2),
         FW100MAX=t(100*C.TAN_PSI_MAX,2), FW100MIN=t(100*C.TAN_PSI_MIN,2))
TXT.update(FWX2H=h(C.EM_ROWS[2]['Imm']), FWY2ABSH=h(abs(C.EM_ROWS[2]['DEmm'])), FWJMAXH=h(C.TANGENT_MAX['contact_j'],3), FWJMINH=h(C.TANGENT_MIN['contact_j'],3), FWDELTAH=h(C.DELTA,2), FWIH=h(C.I_FLYWHEEL,2), FW100MAXH=h(100*C.TAN_PSI_MAX,2), FW100MINH=h(100*C.TAN_PSI_MIN,2))
EMROWS = ''.join(f'<tr><td>{x["j"]}</td><td>{h(x["I"],5)}</td><td>{h(x["DEjoule"],2)}</td><td>{h(x["Imm"])}</td><td>{h(x["DEmm"])}</td></tr>' for x in C.EM_ROWS)

def energy_mass_detail():
    """A second, uniquely prefixed view of the actual sheet's final construction."""
    import xml.etree.ElementTree as ET
    ET.register_namespace('', 'http://www.w3.org/2000/svg')
    root = ET.fromstring(a3_sheet4('explain-em-detail'))
    for child in list(root):
        layer = child.get('data-layer')
        if child.tag.rsplit('}',1)[-1] not in ('defs','style') and layer not in ('em', 'em_tangent'):
            root.remove(child)
    root.set('viewBox', '225 172 150 82')
    root.set('aria-label', 'Էներգիա–զանգված դիագրամի և շոշափողների խոշորացված պատկերը')
    return ET.tostring(root, encoding='unicode')

vel_rows = ''
for i in range(8):
    c = C.vchain(i)
    vel_rows += (f'<tr{" class=hl" if i == P2 else ""}><td>{i}</td><td>{h(c["VC"],3)}</td><td>{h(c["VE"],3)}</td><td>{h(c["VF"],3)} {c["VFs"]}</td>'
                 f'<td>{h(c["w2"],2)} {c["w2s"]}</td><td>{h(c["w3"],2)} {c["w3s"]}</td><td>{h(c["w4"],2)} {c["w4s"]}</td></tr>')

# Complete numerical chains for every position, including the repeated endpoint.
def inline(tex):
    return r'\(' + tex + r'\)'

def calculation_table(headers, rows, name):
    head = ''.join('<th>' + text + '</th>' for text in headers)
    body = ''.join('<tr data-position="' + str(j) + '"><td>' + ('8 ≡ 0' if j == 8 else str(j)) + '</td>' +
                   ''.join('<td>' + cell + '</td>' for cell in cells) + '</tr>' for j, cells in rows)
    return '<div class="tbl numeric-chain" id="' + name + '"><table><thead><tr>' + head + '</tr></thead><tbody>' + body + '</tbody></table></div>'

mp_steps = []
for j, x in enumerate(C.MP):
    sign5 = '+' if x['a5'] == 0 else '-'
    first = (rf'M_{{P{j}}}={t(C.KM,7)}\,[{C.G2}\cdot({t(x["ys2"])})'
             rf'{sign5}{C.G5}\cdot{t(x["pf"])}-{t(x["Fr"],0)}\cdot{t(x["pf"])}]')
    second = (rf'\approx({t(x["t2"],2)})+({t(x["t5"],2)})-({t(x["tr"],2)})'
              rf'\approx {t(x["M"])}\ \text{{Ն}}\cdot\text{{մ}}')
    mp_steps.append((j, [inline(first) + '<br>' + inline(second)]))
MP_STEPS = calculation_table(['j', 'Թվային տեղադրում և արդյունք'], mp_steps, 'moment-substitutions')

integration_steps = [(0, ['Սկզբնական օրդինատ՝ ' + inline(r'y_{0\prime}=0\ \text{մմ}')])]
energy_steps = []
for j in range(9):
    if j:
        integration_steps.append((j, [inline(rf'y_{{{j}\prime}}=({t(C.AR[j-1])})+({t(C.YMID[j-1])})\frac{{20}}{{{C.OP}}}\approx {t(C.AR[j])}\ \text{{մմ}}')]))
    motor = inline(rf'y_{{A_m,{j}}}={t(-C.AR[8])}\cdot\frac{{{j}}}{{8}}\approx {t(C.AM[j])}')
    ordinate = inline(rf'y_{{\Delta T,{j}}}={t(C.AM[j])}+({t(C.AR[j])})={t(C.DE[j])}')
    energy = inline(rf'\Delta T_{{{j}}}=({t(C.DE[j])})\cdot {t(C.MU_A,2)}\approx {t(C.DE[j]*C.MU_A,2)}\ \text{{Ջ}}')
    energy_steps.append((j,[motor,ordinate+'<br>'+energy]))
AR_STEPS = calculation_table(['j', 'Ինտեգրման շղթայի բաց տեղադրումը'], integration_steps, 'integration-substitutions')
DE_STEPS = calculation_table(['j', 'A<sub>m</sub>-ի օրդինատը, մմ', 'Գումարը՝ մմ, և էներգիան՝ Ջ'], energy_steps, 'energy-substitutions')

inertia_steps = []
for j, x in enumerate(C.IP):
    first = (rf'I_{{P{j}}}={t(C.M2,2)}\left(\frac{{{t(x["VS2"],3)}}}{{{t(C.W1,2)}}}\right)^2'
             rf'+{t(C.IS2,2)}\left(\frac{{{t(x["w2"],2)}}}{{{t(C.W1,2)}}}\right)^2'
             rf'+{t(C.M5,2)}\left(\frac{{{t(x["VF"],3)}}}{{{t(C.W1,2)}}}\right)^2')
    second = (rf'\approx {t(C.M2,2)}\cdot {t(x["a"],5)}+{t(C.IS2,2)}\cdot {t(x["b"],5)}'
              rf'+{t(C.M5,2)}\cdot {t(x["f"],5)}')
    third = (rf'\approx {t(x["t2"],6)}+{t(x["tw"],6)}+{t(x["t5"],6)}'
             rf'\approx {t(x["I"],5)}\ \text{{կգ}}\cdot\text{{մ}}^2')
    inertia_steps.append((j,[inline(first)+'<br>'+inline(second)+'<br>'+inline(third)]))
IP_STEPS = calculation_table(['j', 'Երեք անդամները՝ թվային հարաբերություններից մինչև գումարը'], inertia_steps, 'inertia-substitutions')

velocity_steps = []
for j in range(8):
    x = C.vchain(j)
    parts = [inline(rf'{name}={t(x[seg])}\cdot {t(M.MUV,5)}\approx {t(x[val],3)}')
             for name,seg,val in [('V_C','pc','VC'),('V_E','pe','VE'),('V_F','pf','VF'),('V_{S_2}','ps2','VS2'),('V_{CB}','bc','VCB'),('V_{FE}','ef','VFE')]]
    spin = [inline(rf'\omega_{{{k}}}={t(x[val],3)}/{t(length,4)}\approx {t(x[omega],2)}')
            for k,val,length,omega in [(2,'VCB',C.LBC,'w2'),(3,'VC',C.LCD,'w3'),(4,'VFE',C.LEF,'w4')]]
    velocity_steps.append((j,['<br>'.join('․ '.join(parts[k:k+2]) for k in range(0,6,2)), '<br>'.join(spin)]))
V_STEPS = calculation_table(['j', 'Հատված × μ<sub>v</sub>, արդյունքը՝ մ/վ', 'Անկյունային արագություն, վ⁻¹'], velocity_steps, 'velocity-substitutions')


HTML = r'''<!doctype html>
<html lang="hy">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ՄՄՏ — առաջադրանք 2, տարբերակ 2․ բացատրություն</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/contrib/auto-render.min.js"
  onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'\\(',right:'\\)',display:false}],strict:false});"></script>
<style>
  :root{
    color-scheme: light;
    --bg:#ffffff; --card:#ffffff; --ink:#000000; --muted:#444444; --border:#cfd6e3;
    --pen:#1d3a8a; --accent:#b4232c; --soft:#eef3ff; --warn-bg:#fff6e5; --warn:#9a5b00;
    --ok-bg:#eaf7ee; --ok:#1e7a3c;
    --s1:#d9480f; --s2:#2b8a3e; --s3:#7048e8; --s4:#1971c2; --s5:#c2255c; --line:#000000;
  }
  *{box-sizing:border-box}
  body{margin:0; background:var(--bg); color:var(--ink); font:17px/1.65 "Noto Sans Armenian","Segoe UI",system-ui,sans-serif}
  .page{max-width:900px; margin:0 auto; padding:32px 16px 72px}
  h1{font-size:2rem; margin:0 0 6px; color:var(--pen)}
  .lead{color:var(--muted); margin:0 0 26px}
  h2{font-size:1.35rem; margin:0 0 12px; color:var(--pen)}
  h3{font-size:1.08rem; margin:18px 0 6px}
  .card{background:var(--card); border:1px solid var(--border); border-radius:12px; padding:20px 22px; margin:0 0 22px}
  .toc a{color:var(--pen)}
  .toc ol{margin:6px 0 0; padding-left:22px}
  .tip,.warn,.write{border-radius:8px; padding:10px 14px; margin:12px 0}
  .tip{background:var(--soft); border-left:4px solid var(--pen)}
  .warn{background:var(--warn-bg); border-left:4px solid var(--warn)}
  .write{background:var(--ok-bg); border-left:4px solid var(--ok)}
  .write::before{content:"✍ Տետրում գրիր. "; font-weight:700; color:var(--ok)}
  table{border-collapse:collapse; width:100%; font-size:.95rem}
  th,td{border:1px solid var(--border); padding:6px 9px; text-align:left; vertical-align:top}
  th{background:var(--soft)}
  tr.hl td{background:#fff3bf; font-weight:600}
  .tbl{overflow-x:auto}
  .numeric-chain{margin:14px 0}
  .numeric-chain table{font-size:.88rem;line-height:1.8}
  .numeric-chain td:first-child{width:42px;white-space:nowrap;font-weight:700}
  .numeric-chain td br{display:block;content:"";margin-bottom:3px}
  .mpbox{max-width:640px;margin:10px 0}.mpbox svg{display:block;width:100%;height:auto;font-family:"STIX Two Text",serif}
  .mpg .ax,.projg .ax{stroke:#444;stroke-width:.35;fill:none}.mpg .ar{fill:#444}.mpg .gr{stroke:#cfd6e3;stroke-width:.3;stroke-dasharray:1.2 1}
  .mpg .cv{fill:none;stroke:var(--pen);stroke-width:.8}.mpg .dt,.projg .dt{fill:var(--pen)}.mpg .tk{font-size:4px;text-anchor:middle;fill:#444}
  .mpg .lb,.projg .lb{font-size:5px;font-style:italic}.mpg .sb{font-size:3.4px}.mpg .dm{stroke:var(--accent);stroke-width:.3}.mpg .dmt{font-size:3.8px;fill:var(--accent)}.mpg .dmt.c{text-anchor:middle}
  .a4box{max-width:560px;margin:10px auto}.a4box svg{margin:0}
  .a3box{margin:10px 0}.a3box svg{display:block;width:100%;height:auto;margin:0}
  @@A4CSS@@
  .emdetail{max-width:760px;margin:14px auto}.emdetail svg{width:100%;height:auto}
  .projbox{max-width:460px;margin:10px 0}.projbox svg{display:block;width:100%;height:auto}
  .projg .cap{font-size:5px;fill:#444}.projg .vc{stroke:var(--pen);stroke-width:1}.projg .pj{stroke:#777;stroke-width:.4;stroke-dasharray:1.5 1}
  .projg .hl{stroke:var(--accent);stroke-width:1.6}.projg .hlt{font-size:4.2px;fill:var(--accent)}.projg .g2{stroke:var(--ok);stroke-width:.9}.projg .ar2{fill:var(--ok)}
  .katex-display{overflow-x:auto; overflow-y:hidden; padding:2px 0}
  svg{max-width:100%; height:auto; display:block; margin:8px auto}
  svg text{font-family:inherit}
  .chip{display:inline-block; padding:0 8px; border-radius:10px; color:#fff; font-weight:600; font-size:.9rem}
  .c1{background:var(--s1)} .c2{background:var(--s2)} .c3{background:var(--s3)} .c4{background:var(--s4)} .c5{background:var(--s5)}
  .flow{display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:10px 0}
  .flow span.box{border:1px solid var(--border); background:var(--soft); border-radius:8px; padding:4px 10px; font-size:.93rem}
  .flow span.arr{color:var(--muted)}
  .cap{font-size:.88rem; color:var(--muted); text-align:center; margin:2px 0 10px}
  .two{display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; align-items:start}
  ol li, ul li{margin:4px 0}
  .rot{display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; align-items:start}
  .rot svg{width:100%; max-height:440px; touch-action:none; user-select:none; -webkit-user-select:none}
  .rot svg.grab{cursor:grab} .rot svg.grab.hold{cursor:grabbing}
  .rotctl{display:flex; flex-wrap:wrap; gap:8px; align-items:center; margin:8px 0}
  .rotctl label{display:flex; gap:8px; align-items:center; flex:1 1 220px}
  .rotctl input[type=range]{flex:1; min-width:120px}
  .rotctl button{font:inherit; font-size:.95rem; padding:4px 12px; border:1px solid var(--border); border-radius:8px; background:var(--soft); color:var(--pen); cursor:pointer}
  .rotctl button.on{background:var(--pen); color:#fff}
  .actions{display:flex;flex-wrap:wrap;gap:10px;margin:16px 0 20px}
  .actions a,.actions button{font:inherit;font-size:.92rem;color:var(--pen);background:var(--soft);border:1px solid var(--border);border-radius:8px;padding:8px 12px;text-decoration:none;cursor:pointer}
  .actions a:hover,.actions button:hover{border-color:var(--pen)}
  .actions a:focus-visible,.actions button:focus-visible{outline:3px solid var(--pen);outline-offset:3px}
  @page{size:A4;margin:16mm 14mm 17mm;
    @bottom-left{content:"ՄՄՏ · Առաջադրանք 2 · Տարբերակ 2";font:8pt "Noto Sans Armenian",sans-serif;color:#555}
    @bottom-right{content:counter(page);font:9pt "Noto Sans Armenian",sans-serif;color:#555}
  }
  @media print{
    html{font-size:10.5pt}
    body{font-size:10.5pt;line-height:1.48;background:#fff;color:#111;print-color-adjust:exact;-webkit-print-color-adjust:exact}
    .page{max-width:none;margin:0;padding:0}
    h1{font-size:20pt;line-height:1.3;margin-bottom:8pt}
    h2{font-size:15pt;line-height:1.35;margin:0 0 8pt}
    h3{font-size:11.5pt;line-height:1.4;margin:12pt 0 5pt}
    h4{font-size:10.5pt;margin:9pt 0 4pt}
    h1,h2,h3,h4{break-after:avoid}
    p,li{orphans:3;widows:3}
    p{margin:6pt 0}
    a{color:inherit;text-decoration:none}
    .lead{font-size:10pt;margin-bottom:12pt}
    .actions,.screen-only,#rotor{display:none!important}
    .card{border:0;border-radius:0;padding:0;margin:0 0 17pt;box-shadow:none}
    .card + .card{border-top:1px solid #cbd0da;padding-top:13pt}
    .tip,.warn,.write{border-radius:0;padding:7pt 9pt;margin:8pt 0;break-inside:avoid;font-size:10pt}
    .write::before{content:"Տետրում գրիր. "}
    .tbl{overflow:visible;margin:7pt 0}
    .numeric-chain table{font-size:8pt;line-height:1.6;break-inside:auto}
    .numeric-chain .math-inline{white-space:normal}
    .numeric-chain td{padding:5pt}
    .numeric-chain thead{display:table-header-group}
    table{font-size:8.5pt;line-height:1.4;width:100%;break-inside:avoid}
    thead{display:table-header-group}
    tr{break-inside:avoid}
    th,td{padding:4pt 5pt}
    .katex-display{font-size:.9em;overflow:visible;margin:8pt 0;break-inside:avoid}
    .two{display:block}
    svg{break-inside:avoid;max-height:90mm;margin:7pt auto}
    .a3box svg,.a4box svg{max-height:85mm;width:100%;object-fit:contain}
    .emdetail{max-width:142mm;margin:4pt auto}
    .mpbox{max-width:145mm;margin:8pt auto}
    .projbox{max-width:110mm;margin:8pt auto}
    .cap{font-size:9pt;line-height:1.4;break-before:avoid}
    .flow{gap:4pt;margin:7pt 0}
    .flow span.box{font-size:9pt;padding:3pt 5pt;border-radius:0}
    .toc{break-inside:avoid}
    #task,#check{break-before:page}
    #check{font-size:9pt;line-height:1.35}
    #check li{margin:2.5pt 0}
    #check h3{font-size:10.5pt;margin:8pt 0 4pt}
    #s1,#fre,.keep,#s10 ul,#print-guide{break-inside:avoid}
    h2 + p{break-after:avoid}
    .write{break-before:avoid}
    .toc ol{columns:2;column-gap:8mm;font-size:9pt}
    .toc li{break-inside:avoid}
    code{font-size:.9em;overflow-wrap:anywhere}
  }
</style>
</head>
<body>
<div class="page">
  <h1>Առաջադրանք №2 — բացատրություն զրոյից</h1>
  <p class="lead">Մեխանիզմների և մեքենաների տեսություն, տարբերակ 2: Այստեղ հավաքված են հաշվարկի բացատրությունն ու ամբողջական թվային տեղադրումները: Տետրի էջերն ու գծագրերի կոորդինատները նաև առանձին են (<a href="TMM_Variant2.html">Աշխատանքը</a> և <a href="tetr.html">Տետրում գրելու</a>՝ էջ 10–26): Կանաչ «✍» դաշտերը ցույց են տալիս, թե բացատրության որ մասը տետրի որ տողին է վերաբերում:</p>

  <div class="actions" aria-label="Էջի գործողություններ">
    <a href="index.html">← Կուրսային աշխատանք</a>
    <a href="bacatrutyun.pdf" download>Ներբեռնել A4 PDF-ը</a>
    <button type="button" onclick="window.print()">Տպել էջը</button>
  </div>
  <div class="tip rounding"><b>Ինչպես կարդալ թվերը.</b> Տետրի հաշվարկում չափված հատվածներն ու միջանկյալ արժեքները կլորացված են: Թվային հավասարությունների արդյունքները ներկայացված են այդ ճշտությամբ, իսկ սխեմայի վերլուծական մոդելը պահում է լրիվ ճշտությունը: Մոտավոր և ճշգրիտ արժեքները նույն շղթայում մի խառնիր: Արագացման մասշտաբը μ<sub>a</sub> = @@hMUA@@ (մ/վ²)/մմ է, աշխատանքի մասշտաբը՝ μ<sub>A</sub> = @@hMUWORK@@ Ջ/մմ. դրանք տարբեր մեծություններ են:</div>

  <div class="card toc">
    <h2>Բովանդակություն</h2>
    <ol>
      <li><a href="#task">Ինչի՞ մասին է խնդիրը</a></li>
      <li><a href="#scheme">Ինչպես կարդալ սխեման</a></li>
      <li><a href="#data">Տրված տվյալները և բոլոր նշանակումները</a></li>
      <li><a href="#ideas">Չորս գաղափար, որոնց վրա կանգնած է ամեն ինչ</a></li>
      <li><a href="#s1">Քայլ 1 — մասշտաբը և գծագրային երկարությունները</a></li>
      <li><a href="#s2">Քայլ 2 — եզրային դիրքերը, AB-ն և BC-ն</a></li>
      <li><a href="#s3">Քայլ 3 — 8 դիրքերի պլանը</a></li>
      <li><a href="#s4">Քայլ 4 — B կետի արագությունը և μ<sub>v</sub>-ն</a></li>
      <li><a href="#s5">Քայլ 5 — արագությունների պլանի կառուցումը</a></li>
      <li><a href="#s6">Քայլ 6 — թվերը, ω-ները և դրանց ուղղությունը</a></li>
      <li><a href="#s7">Քայլ 7 — արագացումների պլանը (դիրք 2)</a></li>
      <li><a href="#s8">Քայլ 8 — բերված մոմենտը և նրա գրաֆիկը</a></li>
      <li><a href="#s9">Քայլ 9 — աշխատանքների և կինետիկ էներգիայի աճի գրաֆիկները</a></li>
      <li><a href="#s10">Քայլ 10 — բերված իներցիայի մոմենտը</a></li>
      <li><a href="#s11">Քայլ 11 — էներգիա–զանգված դիագրամը</a></li>
      <li><a href="#s12">Քայլ 12 — շոշափողները և թափանիվի իներցիան</a></li>
      <li><a href="#fre">F<sub>re</sub> գրաֆիկը և չորս գծագրական թերթերը</a></li>
      <li><a href="#assume">Ընդունված պայմաններն ու ճշտությունը</a></li>
      <li><a href="#check">Ստուգաթերթ և տարածված սխալներ</a></li>
      <li><a href="#print-guide">Տպում և գծագրերի PDF-ներ</a></li>
      <li class="screen-only"><a href="#rotor">Պտտիր մեխանիզմը ինքդ</a></li>
    </ol>
  </div>

  <!-- ============ TASK ============ -->
  <div class="card" id="task">
    <h2>1. Ինչի՞ մասին է խնդիրը</h2>
    <p>Պատկերացրու մամլիչ կամ դրոշմող մեքենա: Էլեկտրաշարժիչը հավասարաչափ պտտում է <b>կռունկը</b> (կարճ լծակ)՝ րոպեում @@n1@@ պտույտ: Մեզ պետք է, որ <b>սողնակը</b> (դանակ, դրոշմ) շարժվի <b>վեր ու վար</b> ուղղաձիգ ուղղորդով՝ @@HFmm@@ մմ ընթացքով: Պտույտը ետ ու առաջ շարժման վերածելու համար օգտագործում են <b>լծակավոր մեխանիզմ</b>. քո մեխանիզմն ունի 5 շարժական օղակ (գումարած անշարժ «հիմքը»):</p>
    <p>Այս բացատրությունը տանում է առաջադրանքի ութ բաժիններով.</p>
    <ol>
      <li><b>Սինթեզ</b> (§1). գտնել կռունկի և շարժաթևի <b>երկարությունները</b>, որոնք տրված չեն, և գծել մեխանիզմը 8 դիրքում:</li>
      <li><b>Արագություններ</b> (§2). յուրաքանչյուր դիրքում գտնել կետերի արագությունները և օղակների անկյունային արագությունները՝ <b>արագությունների պլանի</b> օգնությամբ:</li>
      <li><b>Արագացումներ</b> (§3). 2-րդ դիրքի համար գտնել կետերի և օղակների արագացումները:</li>
      <li><b>Բերված մոմենտ</b> (§4). արտաքին ուժերի ազդեցությունը ներկայացնել կռունկին բերված մեկ մոմենտով:</li>
      <li><b>Աշխատանք և էներգիա</b> (§5). մոմենտի գրաֆիկից ստանալ աշխատանքները և կինետիկ էներգիայի փոփոխությունը:</li>
      <li><b>Բերված իներցիայի մոմենտ</b> (§6). հաշվել մեխանիզմի շարժվող զանգվածների համարժեք իներցիան և կառուցել դրա գրաֆիկը:</li>
      <li><b>Էներգիա–զանգված դիագրամ</b> (§7). նույն դիրքերի էներգիան ու իներցիան միավորել մեկ փակ կորում:</li>
      <li><b>Թափանիվի իներցիա</b> (§8). թույլատրելի անհավասարաչափությամբ գտնել շոշափողներն ու անհրաժեշտ իներցիայի մոմենտը:</li>
    </ol>
    <p>Երկարություններից ստանում ենք դիրքերը, դիրքերից՝ արագություններն ու արագացումները, իսկ արագություններից՝ բերված մոմենտը և իներցիայի մոմենտը: Աշխատանքների ու էներգիայի գրաֆիկներից անցնում ենք էներգիա–զանգված դիագրամին և թափանիվի իներցիայի հաշվարկին:</p>
    <div class="tip">«Պլանը» ուղղակի <b>վեկտորային գծագիր</b> է. արագությունները (կամ արագացումները) գծում ենք սլաքներով մասշտաբով, և հավասարումը լուծում ենք <b>երկրաչափորեն</b>՝ քանոնով և անկյունաչափով, առանց եռանկյունաչափության:</div>
  </div>

  <!-- ============ SCHEME ============ -->
  <div class="card" id="scheme">
    <h2>2. Ինչպես կարդալ սխեման</h2>
    <p>Ահա քո մեխանիզմը 2-րդ (հաստ) դիրքում, իսկական համամասնություններով (A3 թերթի կոորդինատներից): Յուրաքանչյուր օղակ ունի իր գույնը. նույն գույները կտեսնես պլաններում:</p>
    @@MECH@@
    <div class="tbl">
    <table>
      <tr><th>Օղակ</th><th>Անվանում</th><th>Ինչպես է շարժվում</th></tr>
      <tr><td><span class="chip c1">1</span> AB</td><td><b>կռունկ</b></td><td>լրիվ պտտվում է A-ի շուրջը, հավասարաչափ (ω<sub>1</sub> = const), ժամացույցի սլաքի ուղղությամբ</td></tr>
      <tr><td><span class="chip c2">2</span> BC</td><td><b>շարժաթև</b></td><td>բարդ (հարթ-զուգահեռ) շարժում. B-ն գնում է շրջանով, C-ն՝ աղեղով: S<sub>2</sub>-ը նրա մեջտեղն է (զանգվածի կենտրոն)</td></tr>
      <tr><td><span class="chip c3">3</span> CDE</td><td><b>լծակ (ճոճաթև)</b></td><td>կոշտ «անկյուն»՝ երկու թևով (DC և DE), ∠CDE = α = 50°: <b>Ճոճվում</b> է D-ի շուրջը՝ լրիվ չպտտվելով</td></tr>
      <tr><td><span class="chip c4">4</span> EF</td><td><b>շարժաթև</b></td><td>բարդ շարժում. E-ն գնում է աղեղով, F-ը՝ ուղիղ գծով</td></tr>
      <tr><td><span class="chip c5">5</span> F</td><td><b>սողնակ</b></td><td>համընթաց շարժում ուղղաձիգ <i>yy</i> ուղղորդով (D-ով անցնող ուղղաձիգ)</td></tr>
      <tr><td>0</td><td>հենարան (դարակ)</td><td>անշարժ. A և D հոդերը, ուղղորդը: Գծագրում նշվում են շտրիխավորված եռանկյունիներով</td></tr>
    </table>
    </div>
    <h3>Շարժման ճանապարհը</h3>
    <div class="flow">
      <span class="box">Շարժիչ</span><span class="arr">→</span>
      <span class="box"><span class="chip c1">1</span> կռունկը պտտվում է</span><span class="arr">→</span>
      <span class="box"><span class="chip c2">2</span> BC-ն հրում/քաշում է C-ն</span><span class="arr">→</span>
      <span class="box"><span class="chip c3">3</span> լծակը ճոճվում է D-ի շուրջը</span><span class="arr">→</span>
      <span class="box"><span class="chip c4">4</span> EF-ը հրում է F-ը</span><span class="arr">→</span>
      <span class="box"><span class="chip c5">5</span> սողնակը վեր-վար</span>
    </div>
    <p>Մեխանիզմը կազմված է երկու մասից. <b>ABCD քառօղակ</b> (կռունկ-ճոճաթևային), որը պտույտը դարձնում է ճոճում, և <b>DEF խումբ</b>, որը ճոճումը դարձնում է ուղղագիծ շարժում: Դրա համար էլ հաշվարկը միշտ գնում է նույն հերթականությամբ՝ <b>B → C → E → F</b>:</p>
  </div>

  <!-- ============ DATA ============ -->
  <div class="card" id="data">
    <h2>3. Տրված տվյալները</h2>
    <p>Դու առաջադրանքի աղյուսակի №@@ROW@@ տողն ես.</p>
    <div class="tbl">
    <table>
      <tr><th>Նշանակում</th><th>Արժեք</th><th>Ինչ է նշանակում</th></tr>
      <tr><td>\(H_F\)</td><td>@@HFmm@@ մմ = @@HFm@@ մ</td><td>սողնակի <b>ընթացքը</b>՝ ամենավերին և ամենաներքին դիրքերի տարբերությունը</td></tr>
      <tr><td>\(L_1\)</td><td>@@L1mm@@ մմ</td><td>A և D հոդերի <b>հորիզոնական</b> հեռավորությունը</td></tr>
      <tr><td>\(L_2\)</td><td>@@L2mm@@ մմ</td><td>A և D հոդերի <b>ուղղաձիգ</b> հեռավորությունը</td></tr>
      <tr><td>\(l_{EF}\)</td><td>@@lEFmm@@ մմ</td><td>4 շարժաթևի երկարությունը</td></tr>
      <tr><td>\(l_{ED}\)</td><td>@@lEDmm@@ մմ</td><td>լծակի DE թևի երկարությունը</td></tr>
      <tr><td>\(n_1\)</td><td>@@n1@@ պտ/ր</td><td>կռունկի պտուտաթիվը</td></tr>
      <tr><td>\(\delta\)</td><td>@@FWDELTAH@@</td><td>շարժման անհավասարաչափության թույլատրելի գործակիցը. օգտագործվում է Քայլ 12-ում</td></tr>
      <tr><td>\(G_2,\ G_5\)</td><td>@@G2@@ Ն, @@G5@@ Ն</td><td>շարժաթև 2-ի և սողնակ 5-ի կշիռները. պետք են Քայլ 8-ում և զանգվածները որոշելիս</td></tr>
      <tr><td>\(I_{S_2}\)</td><td>@@IS2@@·10⁻³ = @@IS2KG@@ կգ·մ²</td><td>BC շարժաթևի իներցիայի մոմենտը զանգվածի կենտրոնի նկատմամբ. առաջադրանքի սյունակի միավորը 10⁻³ կգ·մ² է</td></tr>
      <tr><td>\(F_{re}^{max}\)</td><td>90·10² = @@FMAX@@ Ն</td><td>օգտակար դիմադրության առավելագույն ուժը. առաջադրանքի սյունակի միավորը 10² Ն է</td></tr>
    </table>
    </div>
    <p>Լրացուցիչ պայմաններ. \(l_{CD} = 0{,}9\,l_{ED} = @@tlCD@@\) մ, \(l_{BS_2} = 0{,}5\,l_{BC}\), \(\beta = 3°\div5°\) (ընդունում ենք 3°), \(\alpha = 50°\):</p>
    <h3>Մյուս տառերը, որոնց կհանդիպես</h3>
    <div class="tbl">
    <table>
      <tr><th>Նշանակում</th><th>Իմաստը</th></tr>
      <tr><td>\(\mu_l\) («մյու»)</td><td><b>երկարությունների մասշտաբ</b>, մ/մմ. գծագրի 1 մմ-ը քանի մետր է իրականում</td></tr>
      <tr><td>\(\mu_v,\ \mu_a\)</td><td>արագությունների ((մ/վ)/մմ) և արագացումների ((մ/վ²)/մմ) մասշտաբները</td></tr>
      <tr><td>աստղանիշ՝ \(AB^*\), \(H_F^*\)</td><td>նույն երկարությունը <b>գծագրի վրա</b>, մմ-ով</td></tr>
      <tr><td>\(p\), \(\pi\)</td><td>արագությունների և արագացումների պլանի <b>բևեռը</b>՝ «զրոյական» կետը. անշարժ կետերը (A, D) պլանում ընկնում են այստեղ</td></tr>
      <tr><td>փոքրատառ \(b, c, e, f, s_2\)</td><td>մեխանիզմի B, C, E, F, S₂ կետերի «պատկերները» պլանում. \(pc\) հատվածը = \(V_C\)-ն մասշտաբով</td></tr>
      <tr><td>\(V_{CB}\)</td><td>C-ի <b>հարաբերական</b> արագությունը B-ի նկատմամբ (կարդա՝ «C-ն B-ի նկատմամբ»)</td></tr>
      <tr><td>\(\omega_2, \omega_3, \omega_4\)</td><td>օղակների անկյունային արագությունները, վ⁻¹ (= ռադ/վ)</td></tr>
      <tr><td>\(a^n,\ a^t\)</td><td>արագացման <b>նորմալ</b> (կենտրոնաձիգ) և <b>շոշափող</b> բաղադրիչներ</td></tr>
      <tr><td>\(n_2, n_3, n_4\)</td><td>արագացումների պլանի օժանդակ կետեր՝ նորմալ բաղադրիչի ծայրը</td></tr>
      <tr><td>\(\varepsilon_2, \varepsilon_3, \varepsilon_4\)</td><td>անկյունային արագացումները, վ⁻²</td></tr>
    </table>
    </div>
  </div>

  <!-- ============ IDEAS ============ -->
  <div class="card" id="ideas">
    <h2>4. Չորս գաղափար, որոնց վրա կանգնած է ամեն ինչ</h2>
    <h3>Գաղափար 1. մասշտաբ</h3>
    <p>Ցանկացած ֆիզիկական մեծություն թղթի վրա դառնում է հատված. <b>իրական = գծագրային × μ</b>, և հակառակը՝ <b>գծագրային = իրական / μ</b>: Սա միակ բանաձևն է, որ պետք է անգիր հիշել. մնացածը դրա կիրառություններն են:</p>
    <h3>Գաղափար 2. պտտվող կետի արագությունը</h3>
    <p>Եթե կետը պտտվում է կենտրոնի շուրջը \(l\) շառավղով, նրա արագությունը</p>
    $$V = \omega\cdot l,\qquad \vec V \perp \text{շառավղին}$$
    <p>Ինչպես անվի եզրը. արագությունը միշտ շոշափող է շրջանին, այսինքն ուղղահայաց շառավղին: Այս պատճառով տետրում ամենուր գրված է «⊥AB», «⊥CD», «⊥EF»:</p>
    <h3>Գաղափար 3. երկու կետ մեկ օղակի վրա</h3>
    <p>Եթե B-ն և C-ն մեկ կոշտ ձողի ծայրերն են, C-ի արագությունը = B-ի արագություն + C-ի պտույտը B-ի շուրջը.</p>
    $$\vec V_C = \vec V_B + \vec V_{CB},\qquad \vec V_{CB}\perp BC$$
    <p>Վեկտորային հավասարումը հարթության վրա = <b>երկու</b> թվային հավասարում, ուստի կարող ենք գտնել <b>երկու</b> անհայտ: Դրա համար տետրում հավասարման տակ գծում ենք «Մեծ. / ուղղ.» աղյուսակը. «+» = հայտնի է, «−» = անհայտ: Երկու անկախ սկալյար հավասարումներով կարող ենք գտնել երկու անհայտ բաղադրիչ: Գծագրում նաև ստուգում ենք, որ կառուցվող ուղիղներն ունենան միարժեք հատում:</p>
    <h3>Գաղափար 4. նմանության թեորեմ</h3>
    <p>Կոշտ օղակի կետերի պատկերը <b>արագությունների պլանում</b> նման է օղակին և պտտված է 90°-ով՝ անկյունային արագության ուղղությամբ: Նմանությունը պահպանում է կողմերի հարաբերությունն ու կետերի շրջանցման կարգը: Ուստի, երբ գիտես c-ն, նույն CDE լծակի E կետի պատկերը գտնում ես համամասնությամբ.</p>
    $$\frac{pe}{pc} = \frac{DE}{DC} = \frac{@@tED@@}{@@tCD@@} \approx 1{,}111,\qquad \angle cpe = \angle CDE = 50°$$
    <p>Արագացումների պլանում էլ նույն օղակի պատկերը նման է օղակին, բայց ընդհանուր պտտման անկյունը պարտադիր 90° չէ. այնտեղ միաժամանակ կան նորմալ և շոշափող բաղադրիչներ:</p>
  </div>

  <!-- ============ STEP 1 ============ -->
  <div class="card" id="s1">
    <h2>Քայլ 1 — Մասշտաբը և գծագրային երկարությունները</h2>
    <h3>Գաղափարը</h3>
    <p>Իրական մեխանիզմը մոտ կես մետր է, իսկ թերթը՝ 42 սմ: Պետք է փոքրացնել: \(L_1 = @@tL1@@\) մ հեռավորությունը որոշում ենք գծել <b>200 մմ</b> (կլոր թիվ, որ մեխանիզմը լավ տեղավորվի). մնացած բոլոր երկարությունները հետևում են դրանից:</p>
    $$\mu_l = \frac{L_1}{L_1^*} = \frac{@@tL1@@}{200} = @@MUL@@\ \text{մ/մմ}$$
    <p>Հիմա յուրաքանչյուր իրական երկարություն բաժանում ենք \(\mu_l\)-ի.</p>
    $$H_F^* = \frac{@@tHF@@}{@@MUL@@} = @@H@@\ \text{մմ},\quad L_2^* = \frac{@@tL2@@}{@@MUL@@} = @@L2S@@\ \text{մմ},\quad EF^* = \frac{@@tlEF@@}{@@MUL@@} = @@EF@@\ \text{մմ}$$
    $$ED^* = \frac{@@tlED@@}{@@MUL@@} = @@ED@@\ \text{մմ},\qquad CD^* = \frac{@@tlCD@@}{@@MUL@@} = @@CD@@\ \text{մմ}$$
    <div class="tip"><b>Ինքնաստուգում.</b> \(CD^*\)-ը պետք է լինի \(ED^*\)-ի 0,9 մասը՝ 0,9·@@hED@@ ≈ @@hCD@@ ✔:</div>
    <div class="write">էջ 10–11. \(\mu_l\), \(H_F^*\), \(L_2^*\), \(EF\), \(ED\) (և \(CD\)) տողերը:</div>
  </div>

  <!-- ============ STEP 2 ============ -->
  <div class="card" id="s2">
    <h2>Քայլ 2 — Եզրային դիրքերը, AB-ն և BC-ն</h2>
    <h3>Գաղափարը</h3>
    <p>\(l_{AB}\)-ն և \(l_{BC}\)-ն տրված չեն: Դրանք պետք է ընտրել այնպես, որ սողնակը վեր-վար շարժվի <b>ճիշտ @@HFmm@@ մմ</b>: Գաղտնիքը <b>եզրային դիրքերն</b> են. սողնակը կանգ է առնում ու ետ դառնում այն պահին, երբ կռունկը և շարժաթևը <b>մեկ ուղղի վրա</b> են:</p>
    <h3>ա) Սողնակի և լծակի եզրային դիրքերը</h3>
    <ol>
      <li><b>Ստորին դիրք.</b> DE թևը ուղղաձիգից շեղում ենք β = 3° → E₀′: E₀′-ից EF* = @@hEF@@ մմ շառավղով աղեղը հատում է ուղղորդը → F₀′ (ամենացածր կետը):</li>
      <li><b>Վերին դիրք.</b> F₀′-ից բարձրանում ենք \(H_F^*\) = @@hH@@ մմ → F₀: F₀-ից @@hEF@@ մմ աղեղը հատում է E-ի հետագիծը → E₀:</li>
      <li>Լծակը կոշտ է, ուստի C-ն միշտ E-ից 50° «աջ» է. E₀-ից և E₀′-ից ստանում ենք C₀ և C₀′ (կարկինով՝ \(CE^* = @@CE@@\) մմ աղեղով):</li>
    </ol>
    <p>Լծակի ճոճման անկյունը՝ \(\psi = \angle E_0DE_0' = @@PSI@@°\):</p>
    <h3>բ) Ինչու՞ են կռունկը և շարժաթևը մեկ ուղղի վրա</h3>
    @@EXTREME@@
    <p class="cap">Եզրային դիրքերում A, B, C կետերը մեկ ուղղի վրա են. ձախում՝ «ձգված», աջում՝ «ծալված»:</p>
    <p>Երբ C-ն հասնում է իր ամենահեռու կետին (C₀), A-ից C հեռավորությունը <b>ամենամեծն</b> է, և դա հնարավոր է միայն, երբ AB-ն և BC-ն մեկ գծով «ձգված» են. \(AC_0 = AB + BC\): Երբ C-ն ամենամոտ կետում է (C₀′), A-ն ընկնում է B-ի և C-ի միջև, «ծալված»՝ \(AC_0' = BC - AB\): Գծագրից չափում ենք \(AC_0\) և \(AC_0'\) ու լուծում ենք համակարգը.</p>
    $$\begin{cases} AB + BC = @@AC0@@ \\ BC - AB = @@AC0P@@ \end{cases}\quad\Rightarrow\quad 2\cdot BC = @@SUM@@$$
    $$BC = @@BC@@\ \text{մմ},\qquad AB = @@AC0@@ - @@BC@@ = @@AB@@\ \text{մմ}$$
    <p>Հավասարումները <b>գումարում</b> ենք (AB-ն կրճատվում է), դրա համար տետրում համակարգի կողքին գրված է «±»:</p>
    $$l_{AB} = AB\cdot\mu_l = @@AB@@\cdot@@MUL@@ = @@LAB@@\ \text{մ},\qquad l_{BC} = @@BC@@\cdot@@MUL@@ = @@LBC@@\ \text{մ}$$
    <div class="warn">AB-ն և BC-ն թողել եմ 2 նիշով (@@hAB@@ և @@hBC@@), որ ստուգումը ճիշտ ստացվի. @@hAB@@ + @@hBC@@ = @@hSUM@@ ✔: Եթե կլորացնես @@hABr@@ և @@hBCr@@, գումարը @@hSUMr1@@ կլինի: Քո չափած \(AC_0\)-ն կարող է 0,5 մմ-ով տարբերվել, դա նորմալ է. պարզապես նույն երկու տողը հաշվիր քո թվերով:</div>
    <div class="tip"><b>Ստուգում, որ կռունկը լրիվ կպտտվի</b> (Գրասհոֆի պայման). ամենակարճ + ամենաերկար &lt; մյուս երկուսի գումարը. @@GLAB@@ + @@GAD@@ = @@GS1@@ &lt; @@GLBC@@ + @@lCDm@@ = @@GS2@@ ✔: Փոխանցման ամենափոքր անկյունը՝ \(\gamma_{min} \approx @@GMIN@@°\): Այն 40°-ից փոքր է, ուստի եթե առաջադրանքը պահանջում է առնվազն 40°, սինթեզը պետք է վերանայել: Գրասհոֆի պայմանն ինքնին փոխանցման անկյան բավարար լինելու ստուգում չէ:</div>
    <div class="write">էջ 11. «±» համակարգը ընդհանուր տեսքով (AB₀ + B₀C₀ = AC₀…), հետո թվերով, 2·BC, BC, AB, \(l_{AB}\), \(l_{BC}\):</div>
  </div>

  <!-- ============ STEP 3 ============ -->
  <div class="card" id="s3">
    <h2>Քայլ 3 — 8 դիրքերի պլանը</h2>
    <p>Մեխանիզմը շարժման մեջ ուսումնասիրելու համար «լուսանկարում» ենք 8 պահ: Կռունկի շրջանագիծը (\(R = AB^* = @@AB@@\) մմ) B₀-ից սկսած բաժանում ենք <b>8 հավասար մասի</b> (45°-ական)՝ ժամացույցի սլաքի ուղղությամբ: Ամեն Bᵢ-ի համար կարկինով.</p>
    <div class="flow">
      <span class="box">Bᵢ</span><span class="arr">→ R = BC* →</span>
      <span class="box">Cᵢ (C-ի աղեղի վրա)</span><span class="arr">→ R = CE* →</span>
      <span class="box">Eᵢ (E-ի աղեղի վրա)</span><span class="arr">→ R = EF* →</span>
      <span class="box">Fᵢ (ուղղորդի վրա)</span>
    </div>
    <p>Բոլոր դիրքերը գծում ենք բարակ, իսկ <b>2-րդը՝ հաստ</b>. դա «աշխատանքային» դիրքն է, որի համար անում ենք արագացումների պլանը: 0-րդ դիրքը (B₀) մեռյալ դիրքն է, սողնակը ամենավերևում է:</p>
    <div class="tip">Կռունկը B₀-ից B₀′ պտտվում է \(@@PHIW@@°\) (սողնակը իջնում է՝ <b>աշխատանքային ընթացք</b>), վերադարձին՝ \(@@PHII@@°\) (<b>պարապ ընթացք</b>): \(K = @@PHIW@@/@@PHII@@ = @@K@@ &gt; 1\). պարապ ընթացքն ավելի արագ է: 1, 2, 3, 4 դիրքերը աշխատանքային են, 5, 6, 7-ը՝ պարապ:</div>
    <div class="write">տետրում այս քայլի համար հաշվարկ չկա, միայն թերթ 1-ի գծագիրն է: Գծելու բոլոր քայլերը նշվող վանդակներով՝ <code>TMM_Variant2.html</code>-ում:</div>
  </div>

  <!-- ============ STEP 4 ============ -->
  <div class="card" id="s4">
    <h2>Քայլ 4 — B կետի արագությունը և \(\mu_v\)-ն</h2>
    <h3>Գաղափարը</h3>
    <p>B-ն միակ կետն է, որի արագությունն <b>անմիջապես</b> հայտնի է. նա պտտվում է A-ի շուրջը հայտնի ω<sub>1</sub>-ով (Գաղափար 2): Նախ պտ/ր-ը դարձնում ենք ռադ/վ (1 պտույտ = 2π, 1 րոպե = 60 վ).</p>
    $$\omega_1 = \frac{2\pi n_1}{60} = \frac{\pi n_1}{30} = \frac{\pi\cdot@@n1@@}{30} = @@W1@@\ \text{վ}^{-1}$$
    $$V_B = \omega_1\cdot l_{AB} = @@W1@@\cdot@@LAB@@ = @@VB@@\ \text{մ/վ},\qquad \vec V_B\perp AB$$
    <p>Կռունկը պտտվում է հավասարաչափ, ուստի \(V_B\)-ն <b>բոլոր 8 դիրքերում նույնն է</b>. փոխվում է միայն ուղղությունը:</p>
    <h3>Մասշտաբը</h3>
    <p>Տետրում գրված է «ընդ. pb = 50 մմ»՝ \(V_B\)-ն պլանում կլինի 50 մմ սլաք: Այստեղից.</p>
    $$\mu_v = \frac{V_B}{pb} = \frac{@@VB@@}{50} = @@MUV@@\ \frac{\text{մ/վ}}{\text{մմ}}$$
    <p>Այսինքն պլանի 1 մմ-ը = @@hMUV@@ մ/վ: Ցանկացած հատված պլանում բազմապատկում ես այս թվով ու ստանում արագություն:</p>
    <div class="write">էջ 11. \(V_B\)-ի տողը և «\(\vec V_B\perp AB\) (\(\omega_1\)-ի ուղղությամբ)»: Էջ 12, կետ 6. \(\mu_v\)-ն և «ընդ. pb = 50 մմ»:</div>
  </div>

  <!-- ============ STEP 5 ============ -->
  <div class="card" id="s5">
    <h2>Քայլ 5 — Արագությունների պլանի կառուցումը (դիրք 2-ի օրինակով)</h2>
    @@VPLAN@@
    <p class="cap">Դիրք 2-ի արագությունների պլանը. գույները նույնն են, ինչ սխեմայում: Մոխրագույն կետագիծը՝ նմանության եռանկյան կողմը:</p>
    <h3>ա) b կետը</h3>
    <p>Թղթի վրա ընտրում ենք p բևեռը: Նրանից տանում ենք <b>pb = 50 մմ ⊥ AB</b>, ω<sub>1</sub>-ի պտույտի կողմը: A-ն և D-ն անշարժ են, ուստի նրանց պատկերները (a, d) ընկնում են p-ում:</p>
    <h3>բ) c կետը — հավասարում (1)</h3>
    $$\vec V_C = \vec V_B + \vec V_{CB}$$
    <div class="tbl">
    <table>
      <tr><th></th><th>\(\vec V_C\)</th><th>\(\vec V_B\)</th><th>\(\vec V_{CB}\)</th></tr>
      <tr><td>Մեծ.</td><td>− (անհայտ)</td><td>+ (@@hVB@@ մ/վ)</td><td>− (անհայտ)</td></tr>
      <tr><td>ուղղ.</td><td>+ (⊥CD, C-ն պտտվում է D-ի շուրջը)</td><td>+ (⊥AB)</td><td>+ (⊥BC)</td></tr>
    </table>
    </div>
    <p>Երկու անհայտ (երկու «−») → լուծվում է: Երկրաչափորեն. <b>b-ով</b> տանում ենք ուղիղ ⊥BC (\(V_{CB}\)-ի ուղղությունը), <b>p-ով</b>՝ ուղիղ ⊥CD (\(V_C\)-ի ուղղությունը, քանի որ D-ն p-ում է): Դրանց <b>հատումը c կետն է</b>: Վերջ. չափում ենք pc-ն և bc-ն:</p>
    <h3>գ) e կետը — նմանությամբ (3)</h3>
    <p>E-ն նույն լծակի վրա է, ինչ C-ն (Գաղափար 4). պետք չէ նոր հավասարում.</p>
    $$pe = pc\cdot\frac{DE}{CD} = @@pc@@\cdot1{,}111 = @@pe@@\ \text{մմ},\qquad \angle cpe = 50°$$
    <p>pe-ն տանում ենք ⊥DE, և c-ից e պտույտը նույն կողմն է, ինչ մեխանիզմում C-ից E (ժամացույցի սլաքով): <b>pe-ն չենք չափում, հաշվում ենք</b>:</p>
    <h4>Որտեղի՞ց է 1,111-ը</h4>
    <p>3-րդ լծակը (CDE եռանկյունաձև լծակը) պտտվում է անշարժ D հենարանի շուրջը, ուստի պլանում d-ն համընկնում է p-ի հետ: Լծակի բոլոր կետերը D-ի շուրջը պտտվում են <b>նույն</b> \(\omega_3\)-ով.</p>
    $$V_C = \omega_3\, l_{CD},\qquad V_E = \omega_3\, l_{DE}\quad\Rightarrow\quad \frac{V_E}{V_C} = \frac{pe}{pc} = \frac{l_{DE}}{l_{CD}} = \frac{@@tlED@@}{@@tlCD@@} = \frac{@@tED@@}{@@tCD@@} = 1{,}111$$
    <p>\(\omega_3\)-ը կրճատվում է: E-ն D-ից 1,111 անգամ ավելի հեռու է, քան C-ն, ուստի 1,111 անգամ ավելի արագ է շարժվում:</p>
    <h4>Որտեղի՞ց է 50°-ը</h4>
    <p>Պտտվող կետի արագությունը ուղղահայաց է շառավղին. \(pc \perp DC\), \(pe \perp DE\): Եթե երկու ուղիղն էլ պտտենք 90°-ով, նրանց միջև եղած անկյունը չի փոխվում: Ուրեմն pc-ի և pe-ի միջև անկյունը հավասար է լծակի անկյանը. \(\angle cpe = \angle CDE = 50°\): Պլանում pce եռանկյունը <b>նման</b> է մեխանիզմի DCE եռանկյանը և պտտված է 90°-ով:</p>
    <h4>Ինչպես գծել</h4>
    <p>1) p-ից տանում ենք @@hpe@@ մմ հատված՝ ⊥DE: 2) Ստուգում ենք, որ այն pc-ից 50°-ով է շեղված, և որ c-ից e անցումը նույն ուղղությամբ է, ինչ մեխանիզմում C-ից E-ն: Այլապես e-ն կստացվի հայելային, սխալ կողմում:</p>
    <div class="tip"><b>Ինքնաստուգում.</b> \(V_C = @@pc@@\cdot@@MUV@@ = @@VC@@\) մ/վ, \(\omega_3 = @@VC@@/@@tlCD@@ = @@w3@@\) վ<sup>−1</sup>, \(V_E = \omega_3\, l_{DE} = @@w3@@\cdot@@tlED@@ \approx @@VE@@\) մ/վ, իսկ պլանից \(V_E = @@pe@@\cdot@@MUV@@ = @@VE@@\) մ/վ ✔: Երկու ճանապարհն էլ նույնն են տալիս:</div>
    <div class="tip"><b>Ինչու այստեղ հավասարում պետք չէ.</b> C-ի համար գրեցինք \(\vec V_C = \vec V_B + \vec V_{CB}\), որովհետև C-ն միացնում է երկու տարբեր օղակներ (2 և 3): E-ն նոր օղակ չի ավելացնում. նա նույն 3-րդ լծակի վրա է, որի շարժումը c կետից արդեն լրիվ հայտնի է: Իսկ F-ի համար նորից հավասարում է պետք, քանի որ F-ն ուրիշ օղակների՝ EF շարժաթևի և սողնակի վրա է:</div>
    <h3>դ) f կետը — հավասարում (4)</h3>
    $$\vec V_F = \vec V_E + \vec V_{FE}$$
    <p>\(V_F\)-ի ուղղությունը հայտնի է (սողնակը կարող է շարժվել միայն ուղղորդով՝ ∥yy), \(V_{FE}\)՝ ⊥EF: Դարձյալ երկու անհայտ մեծություն: <b>e-ով</b> տանում ենք ուղիղ ⊥EF, <b>p-ով</b>՝ ուղղաձիգ: Հատումը f-ն է:</p>
    <h3>ե) s₂ կետը</h3>
    <p>S₂-ը BC-ի մեջտեղում է, ուստի s₂-ը <b>bc հատվածի մեջտեղում է</b> (նմանություն, կետ 5՝ \(bs_2 = cs_2\)): ps₂-ը չափում ենք:</p>
    <div class="warn"><b>Մեռյալ դիրքը (0).</b> A, B, C մեկ ուղղի վրա են, ուստի ⊥AB և ⊥BC ուղիղները համընկնում են, և c-ն ընկնում է p-ի վրա. \(V_C = V_E = V_F = 0\), \(bc = pb = 50\) մմ, s₂-ը pb-ի մեջտեղում: Պլանը պարզապես մեկ սլաք է: Սա սխալ չէ. սողնակն այդ պահին կանգնած է ու շրջվում է:</div>
    <div class="write">էջ 11–12. հավասարումներ (1), (3), (4)՝ իրենց «Մեծ./ուղղ.» աղյուսակներով, կետ 5-ը (\(bs_2 = cs_2\)) և \(\angle cpe = \alpha\) տողը:</div>
  </div>

  <!-- ============ STEP 6 ============ -->
  <div class="card" id="s6">
    <h2>Քայլ 6 — Թվերը, ω-ները և դրանց ուղղությունը</h2>
    <p>Պլանից չափում ենք հատվածները (մմ) և բազմապատկում \(\mu_v\)-ով (դիրք 2).</p>
    $$V_C = pc\cdot\mu_v = @@pc@@\cdot@@MUV@@ = @@VC@@\ \text{մ/վ}\qquad V_E = pe\cdot\mu_v = @@pe@@\cdot@@MUV@@ = @@VE@@\ \text{մ/վ}$$
    $$V_F = pf\cdot\mu_v = @@pf@@\cdot@@MUV@@ = @@VF@@\ \text{մ/վ}\qquad V_{S_2} = ps_2\cdot\mu_v = @@ps2@@\cdot@@MUV@@ = @@VS2@@\ \text{մ/վ}$$
    $$V_{CB} = bc\cdot\mu_v = @@bc@@\cdot@@MUV@@ = @@VCB@@\ \text{մ/վ}\qquad V_{FE} = ef\cdot\mu_v = @@ef@@\cdot@@MUV@@ = @@VFE@@\ \text{մ/վ}$$
    <h3>Անկյունային արագությունները</h3>
    <p>Գաղափար 2-ը «հակառակ»՝ \(\omega = V/l\): Օղակի պտույտը տալիս է <b>հարաբերական</b> արագությունը (կամ անշարժ կետի նկատմամբ արագությունը).</p>
    $$\omega_2 = \frac{V_{CB}}{l_{BC}} = \frac{@@VCB@@}{@@LBC@@} = @@w2@@\ \text{վ}^{-1}$$
    $$\omega_3 = \frac{V_C}{l_{CD}} = \frac{@@VC@@}{@@tlCD@@} = @@w3@@,\quad \omega_4 = \frac{V_{FE}}{l_{EF}} = \frac{@@VFE@@}{@@tlEF@@} = @@w4@@\ \text{վ}^{-1}$$
    <h3>Ինչպես գտնել պտույտի ուղղությունը (↻ թե ↺)</h3>
    <ol>
      <li>Պլանից վերցրու հարաբերական արագության սլաքը, օրինակ՝ \(\vec V_{CB}\) (b-ից c):</li>
      <li>Մտովի տեղափոխիր այն մեխանիզմի <b>C</b> կետ:</li>
      <li>Նայիր, թե ինչ կողմ է այն «պտտում» C-ն B-ի շուրջը. դա \(\omega_2\)-ի ուղղությունն է:</li>
    </ol>
    <p>\(\omega_3\)-ի համար՝ \(\vec V_C\)-ն (p-ից c) դնում ես C-ում ու նայում D-ի շուրջը, \(\omega_4\)-ի համար՝ \(\vec V_{FE}\)-ն (e-ից f) դնում ես F-ում ու նայում E-ի շուրջը:</p>
    <h3>Բոլոր 8 դիրքերը՝ բաց թվային տեղադրումներով</h3>
    <p>Սկզբում պլանից չափված հատվածը բազմապատկում ենք μ<sub>v</sub>-ով, ապա հարաբերական արագությունը բաժանում համապատասխան իրական երկարության վրա: Արագությունների մեծությունները տրված են մ/վ-ով, անկյունայինները՝ վ⁻¹-ով: Նշանների և ուղղությունների ամփոփումը հաջորդ աղյուսակում է: Ցիկլը փակող 8-րդ դիրքը կրկնում է 0-րդը:</p>
    @@VSTEPS@@
    <h3>Արագությունների ամփոփ աղյուսակը</h3>
    <div class="tbl">
    <table>
      <tr><th>i</th><th>\(V_C\), մ/վ</th><th>\(V_E\)</th><th>\(V_F\)</th><th>\(\omega_2\), վ⁻¹</th><th>\(\omega_3\)</th><th>\(\omega_4\)</th></tr>
      @@VROWS@@
    </table>
    </div>
    <div class="tip"><b>Ինչ է ցույց տալիս աղյուսակը.</b> 1–4 դիրքերում \(V_F\)-ն ↓ է (սողնակը իջնում է՝ աշխատանքային ընթացք), 5–7-ում՝ ↑: 0-ում արագությունը զրո է: Ստորին եզրային դիրքը համապատասխանում է \(\varphi = @@PHIW@@°\)-ին՝ 4-րդ (180°) և 5-րդ (225°) դիրքերի միջև: Ուստի 4-րդ դիրքում արագությունը փոքր է, բայց <b>զրո չէ</b>: Այդ միջակայքում \(\omega_3\)-ը փոխում է ուղղությունը: Սա պլանների ուղղությունները ստուգելու միջոց է:</div>
    <div class="write">էջ 12–13. կետ 7-ի տողերը դիրք 2-ի համար, \(\omega_2, \omega_3, \omega_4\), իսկ էջ 13-ի աղյուսակում՝ բոլոր 8 տողերը (մյուս դիրքերի հաշվարկը՝ «13ա» ներդիրում):</div>
  </div>

  <!-- ============ STEP 7 ============ -->
  <div class="card" id="s7">
    <h2>Քայլ 7 — Արագացումների պլանը (դիրք 2)</h2>
    <h3>Գաղափարը</h3>
    <p>Պտտվող կետի արագացումն ունի երկու մաս.</p>
    <ul>
      <li><b>նորմալ</b> \(a^n = \omega^2\cdot l\)՝ ուղղված դեպի պտտման <b>կենտրոնը</b> (այն «թեքում» է արագությունը): Հաշվվում է, քանի որ ω-ն արդեն գիտենք արագությունների հաշվարկից:</li>
      <li><b>շոշափող</b> \(a^t = \varepsilon\cdot l\)՝ ⊥ շառավղին (այն փոխում է արագության <b>մեծությունը</b>): Անհայտ է, որովհետև ε-ն չգիտենք:</li>
    </ul>
    <p>Ուստի յուրաքանչյուր հավասարումում հարաբերական արագացումը բաժանվում է երկու սլաքի՝ հայտնի \(a^n\) և անհայտ մեծությամբ \(a^t\):</p>
    @@APLAN@@
    <p class="cap">Դիրք 2-ի արագացումների պլանը (πb = 70 մմ): n₂, n₃, n₄՝ նորմալ բաղադրիչների ծայրերը:</p>
    <div class="keep">
    <h3>ա) B կետը</h3>
    $$a_B^t = \varepsilon_1\cdot l_{AB} = \frac{d\omega_1}{dt}\cdot l_{AB} = 0\ \ (\omega_1 = \text{const})$$
    $$a_B = a_B^n = \omega_1^2\cdot l_{AB} = @@W1@@^2\cdot@@LAB@@ = @@AB_ACC@@\ \text{մ/վ}^2,\ \ B\to A$$
    $$\mu_a = \frac{a_B}{\pi b} = \frac{@@AB_ACC@@}{70} = @@MUACC@@\ \frac{\text{մ/վ}^2}{\text{մմ}}\qquad (\text{ընդ. } \pi b = 70\ \text{մմ})$$
    </div>
    <h3>բ) c կետը — հավասարումներ (1), (2), (3)</h3>
    <p>C-ն գրում ենք <b>երկու</b> կողմից. որպես BC-ի կետ և որպես CD-ի կետ, ու հավասարեցնում.</p>
    $$\vec a_B + \vec a_{CB}^n + \vec a_{CB}^t = \vec a_{CD}^n + \vec a_{CD}^t$$
    $$a_{CB}^n = \omega_2^2\, l_{BC} = @@w2@@^2\cdot@@LBC@@ = @@aCBn@@\ \text{մ/վ}^2 \Rightarrow bn_2 = \frac{@@aCBn@@}{@@MUACC@@} = @@bn2@@\ \text{մմ}\ \ (C\to B)$$
    $$a_{CD}^n = \omega_3^2\, l_{CD} = @@w3@@^2\cdot@@tlCD@@ = @@aCDn@@\ \text{մ/վ}^2 \Rightarrow \pi n_3 = \frac{@@aCDn@@}{@@MUACC@@} = @@pin3@@\ \text{մմ}\ \ (C\to D)$$
    <p><b>Կառուցում.</b> b-ից bn₂ ∥ BC (C-ից B կողմ), n₂-ով՝ ուղիղ ⊥BC: π-ից πn₃ ∥ CD (C-ից D կողմ), n₃-ով՝ ուղիղ ⊥CD: <b>Հատումը c-ն է</b>: Նույն տրամաբանությունը, ինչ արագություններում, միայն յուրաքանչյուր կողմում մի սլաք ավել:</p>
    <h3>գ) e, f, s₂</h3>
    <p>e-ն՝ նմանությամբ. \(\pi e = \pi c\cdot1{,}111 = @@pic@@\cdot1{,}111 = @@pie@@\) մմ, \(\angle c\pi e = 50°\): f-ը՝ \(\vec a_F = \vec a_E + \vec a_{FE}^n + \vec a_{FE}^t\), որտեղ \(a_{FE}^n = \omega_4^2 l_{EF} = @@w4@@^2\cdot@@tlEF@@ = @@aFEn@@\), \(en_4 = @@en4@@\) մմ (F→E), n₄-ով ⊥EF, π-ով ուղղաձիգ: s₂-ը՝ bc-ի մեջտեղում:</p>
    <h3>դ) Թվերը</h3>
    $$a_C = \pi c\cdot\mu_a = @@pic@@\cdot@@MUACC@@ = @@aC@@,\qquad a_E = \pi e\cdot\mu_a = @@pie@@\cdot@@MUACC@@ = @@aE@@\ \text{մ/վ}^2$$
    $$a_F = \pi f\cdot\mu_a = @@pif@@\cdot@@MUACC@@ = @@aF@@,\qquad a_{S_2} = \pi s_2\cdot\mu_a = @@pis2@@\cdot@@MUACC@@ = @@aS2@@\ \text{մ/վ}^2$$
    $$a_{CB}^t = n_2c\cdot\mu_a = @@n2c@@\cdot@@MUACC@@ = @@aCBt@@\ \text{մ/վ}^2$$
    $$a_{CD}^t = n_3c\cdot\mu_a = @@n3c@@\cdot@@MUACC@@ = @@aCDt@@,\qquad a_{FE}^t = n_4f\cdot\mu_a = @@n4f@@\cdot@@MUACC@@ = @@aFEt@@\ \text{մ/վ}^2$$
    $$\varepsilon_2 = \frac{a_{CB}^t}{l_{BC}} = @@e2@@,\qquad \varepsilon_3 = \frac{a_{CD}^t}{l_{CD}} = @@e3@@,\qquad \varepsilon_4 = \frac{a_{FE}^t}{l_{EF}} = @@e4@@\ \text{վ}^{-2}$$
    <p>Դիրք 2-ում ε₂-ն և ε₄-ը ժամացույցի սլաքի ուղղությամբ են, ε₃-ը՝ հակառակ: Ուղղությունը որոշում ենք շոշափող արագացման սլաքից՝ նույն ձևով, ինչ Քայլ 6-ում:</p>
    <div class="tip"><b>Շոշափող բաղադրիչները զրո չեն.</b> 2-րդ դիրքում n₃c = @@hn3c@@ մմ, իսկ n₄f = @@hn4f@@ մմ: Դրանք տալիս են \(\varepsilon_3 = @@e3@@\) վ⁻² և \(\varepsilon_4 = @@e4@@\) վ⁻²: Փոքր հատվածները գծիր հստակ և պահպանիր դրանց սլաքների ուղղությունը:</div>
    <div class="tip"><b>Ֆիզիկական ստուգում.</b> 2-րդ դիրքում սողնակը իջնում է (\(V_F\) ↓), իսկ \(a_F\)-ն = @@haF@@ մ/վ² ուղղված է <b>վեր</b>. սողնակը արգելակվում է, քանի որ մոտենում է ներքևի եզրին: Տրամաբանական է ✔:</div>
    <div class="write">էջ 14–16. \(a_B\)-ն (\(a_B^t = 0\)-ի բացատրությամբ), (1), (2), (3) հավասարումները աղյուսակներով, \(\mu_a\)-ն «ընդ. πb = 70 մմ»-ով, \(bn_2, \pi n_3\), \(\pi e\), \(\angle c\pi e = \alpha\), (6)-ը, \(en_4\), հետո բոլոր \(a\)-երն ու \(\varepsilon\)-երը:</div>
  </div>

  <!-- ============ STEP 8: REDUCED MOMENT ============ -->
  <div class="card" id="s8">
    <h2>Քայլ 8 — Բերված մոմենտը և նրա գրաֆիկը</h2>
    <h3>Ինչու է սա պետք</h3>
    <p>Մեխանիզմի վրա ազդում են երեք արտաքին ուժ՝ \(G_2\) (շարժաթևի կշիռը), \(G_5\) (սողնակի կշիռը) և \(F_r\) (օգտակար դիմադրությունը): Դրանք կիրառված են տարբեր օղակների և շարժվում են տարբեր արագություններով: Հաջորդ բաժիններում (թափանիվ) հարմար է այս ամենը փոխարինել <b>մեկ մոմենտով</b>, որը կիրառված է կռունկի վրա: Այդ պայմանական մոմենտը կոչվում է <b>բերված մոմենտ</b> \(M_P\):</p>
    <div class="tip"><b>Սահմանումը (դասախոսի ձևակերպմամբ).</b> Բերված մոմենտը բերման օղակի (1 կռունկի) վրա կիրառված պայմանական մոմենտ է, որի հզորությունը ժամանակի ցանկացած պահի հավասար է մեխանիզմի օղակների վրա ազդող արտաքին ուժերի հզորությունների հանրահաշվական գումարին:</div>
    <h3>Ինչու հզորություն, ոչ թե աշխատանք</h3>
    <p>Աշխատանքը ուժ × տեղափոխություն է, բայց յուրաքանչյուր օղակի տեղափոխությունը դժվար է իմանալ: Հզորությունը <b>ուժ × արագություն</b> է, իսկ արագություններն արդեն ունենք 8 պլաններից: \(M_P\)-ն ուղղում ենք \(\omega_1\)-ի կողմը, ուստի նրա հզորությունը պարզապես \(M_P\cdot\omega_1\) է.</p>
    $$M_P\cdot\omega_1 = G_2 V_{S_2}\cos\alpha_2 + G_5 V_F\cos\alpha_5 + F_r V_F\cos 180°$$
    $$M_P = G_2\frac{V_{S_2}\cos\alpha_2}{\omega_1} + G_5\frac{V_F\cos\alpha_5}{\omega_1} - F_r\frac{V_F}{\omega_1}$$
    <p>Ուժի հզորությունը <b>դրական</b> է, եթե ուժը օգնում է շարժմանը (անկյունը սուր է), և <b>բացասական</b>, եթե խանգարում է (անկյունը բութ է):</p>
    <h3>ա) G<sub>5</sub>. սողնակի կշիռը</h3>
    <p>Սողնակը շարժվում է ուղղաձիգ, իսկ կշիռը միշտ ներքև է: Երբ սողնակն <b>իջնում է</b> (1–4 դիրքեր), \(\alpha_5 = 0°\), կշիռը «օգնում» է (+): Երբ <b>բարձրանում է</b> (5–7), \(\alpha_5 = 180°\), կշիռը խանգարում է (−): Մեթոդականի օրինակում այս անդամը չկա, որովհետև այնտեղ սողնակը հորիզոնական է շարժվում (\(\cos 90° = 0\)): <b>Մեզ մոտ այն կա</b>:</p>
    <h3>բ) F<sub>r</sub>. օգտակար դիմադրությունը</h3>
    <p>Սա այն ուժն է, որը մեխանիզմը պետք է հաղթահարի (դասախոսի օրինակով՝ բեռնախցիկի դուռը բացելու ուժը): Այն ազդում է միայն աշխատանքային ընթացքում և միշտ ուղղված է շարժմանը հակառակ՝ վեր, մինչդեռ \(V_F\)-ը ներքև է: Դրա համար \(\cos 180° = -1\), և բանաձևում վերջին անդամը մինուսով է:</p>
    <p>Ամեն դիրքի \(F_r\)-ը կարդում ենք թերթ 1-ի F<sub>re</sub> գրաֆիկից. չափում ենք օրդինատը \(y_j\) (մմ) և բազմապատկում մասշտաբով \(\mu_F = F_{re}^{max}/y_{max} = @@FMAX@@/@@YMAX@@ = 200\) Ն/մմ:</p>
    <div class="warn"><b>1-ին դիրքում \(F_r = 0\).</b> 1-ը աշխատանքային ընթացքի մաս է, բայց սողնակը դեռ քիչ է իջել (@@hsF1@@·H<sub>F</sub>), իսկ ուժը սկսվում է մոտ 0,39·H<sub>F</sub>-ից (առաջադրանքի գրաֆիկում՝ 4-րդ վանդակի վերջում): Ուստի \(F_r \ne 0\) միայն <b>2, 3, 4</b> դիրքերում:</div>
    <h3>գ) G<sub>2</sub>. ps₂·cos α₂-ը՝ առանց անկյունը չափելու</h3>
    <p>\(\alpha_2\)-ը \(G_2\)-ի (ներքև) և \(V_{S_2}\)-ի (պլանում ps₂ սլաքի) միջև անկյունն է: Այն կարելի է չափել անկյունաչափով, բայց դասախոսը խորհուրդ է տալիս ավելի պարզ ձև.</p>
    <ol>
      <li>Պլանում p-ով տար ուղղաձիգ գիծ:</li>
      <li>s₂ կետից իջեցրու ուղղահայաց այդ գծին. ստացվում է ուղղանկյուն եռանկյուն:</li>
      <li>Ուղղաձիգի վրայի էջը հենց \(ps_2\cdot\cos\alpha_2\)-ն է: Չափիր այն քանոնով (մմ):</li>
      <li>Նշանը. եթե այդ էջը p-ից <b>ներքև</b> է (անկյունը սուր է), գրիր «+», եթե <b>վերև</b> է (անկյունը բութ է)՝ «−»:</li>
    </ol>
    @@PROJ@@
    <h3>դ) Ամեն ինչ միլիմետրերով</h3>
    <p>Ամեն արագություն հավասար է պլանի հատվածի և \(\mu_v\)-ի արտադրյալին: Տեղադրելով՝ բոլոր անդամներում հայտնվում է նույն \(\mu_v/\omega_1\) արտադրիչը.</p>
    $$\frac{\mu_v}{\omega_1} = \frac{@@MUV@@}{@@W1@@} = @@KM@@\ \frac{\text{մ}}{\text{մմ}}$$
    $$M_P = @@KM@@\cdot\big[\,@@G2@@\cdot(ps_2\cos\alpha_2) \pm @@G5@@\cdot pf - F_r\cdot pf\,\big]$$
    <p><b>Օրինակ՝ դիրք 2</b> (ps₂·cos α₂ = @@hys2@@ մմ, pf = @@hpf2@@ մմ, F<sub>r</sub> = @@hFr2@@ Ն).</p>
    $$\begin{aligned}M_{P2} &= @@KM@@\cdot\big[@@G2@@\cdot(@@ys2@@) + @@G5@@\cdot @@pf2@@ - @@Fr2@@\cdot @@pf2@@\big] \\ &= @@t2@@ + @@t5@@ - @@tr@@ = @@M2@@\ \text{Ն}\cdot\text{մ}\end{aligned}$$
    <p>Տես՝ կշիռների անդամները մի քանի Ն·մ են, իսկ \(F_r\)-ինը՝ հարյուրավոր: Դրա համար աշխատանքային ընթացքում մոմենտը մեծ է և բացասական:</p>
    <div class="tbl"><table>
      <tr><th>j</th><th>ps₂·cos α₂, մմ</th><th>pf, մմ</th><th>α₅</th><th>F<sub>r</sub>, Ն</th><th>M<sub>P</sub>, Ն·մ</th><th>գծագրում, մմ</th></tr>
      @@MPROWS@@
    </table></div>
    <div class="tip"><b>Ինքնաստուգում (դասախոսից).</b> 2, 3, 4 դիրքերում \(M_P\)-ն բացասական է, մոդուլով մեծագույնը՝ 2-րդ կամ 3-րդ դիրքում, մնացածում՝ փոքր (դրական կամ բացասական): Մեզ մոտ՝ @@hM2@@ Ն·մ 2-րդ դիրքում ✔: 4-րդում մոմենտը փոքր է (@@hM4@@), որովհետև սողնակը գրեթե կանգնած է (pf = @@hpf4@@ մմ):</div>
    <h3>Բոլոր դիրքերի մոմենտները՝ բաց տեղադրումներով</h3>
    <p>Փակագծում պահվում են պլանի միլիմետրերը, իսկ μ<sub>v</sub>/ω₁ արտադրիչը արդյունքը դարձնում է Ն·մ: G₂-ի անդամի նշանն արդեն y<sub>S₂</sub> պրոյեկցիայի մեջ է: G₅-ի նշանը՝ + իջնելիս, − բարձրանալիս: Դիմադրության անդամը բացասական է: Միջանկյալ անդամները կլորացվում են 0,01 Ն·մ, վերջնականը՝ 0,1 Ն·մ ճշտությամբ:</p>
    @@MPSTEPS@@
    <p>Փակման ստուգում՝ M<sub>P8</sub> = M<sub>P0</sub>: Սա նույն մեխանիկական դիրքն է՝ կռունկի մեկ լրիվ պտույտից հետո:</p>
    <h3>ե) Գրաֆիկը</h3>
    <p>\(|M_P|_{max}\)-ը ներկայացնում ենք 70–80 մմ-ով (վերցնում ենք 80), իսկ կռունկի լրիվ պտույտը՝ 160 մմ-ով (8 դիրք × 20 մմ).</p>
    $$\mu_M = \frac{|M_P|_{max}}{80} = \frac{@@MMAX@@}{80} = @@MUM@@\ \frac{\text{Ն}\cdot\text{մ}}{\text{մմ}},\qquad \mu_\varphi = \frac{2\pi}{160} = \frac{2\cdot3{,}14}{160} = @@MUPHI@@\ \frac{\text{ռադ}}{\text{մմ}}$$
    $$(M_P)_j^{\text{գծ}} = \frac{M_{Pj}}{\mu_M}\quad(\text{իր նշանով})$$
    <div class="mpbox">@@MPG@@</div>
    <p class="cap">Գրաֆիկը քո թվերով: Թղթի վրա այն կառուցվում է A4 միլիմետրական թերթի վրա. տես <a href="#s9">Քայլ 9-ը</a>:</p>
    <div class="warn"><b>Զգույշ.</b> F<sub>re</sub> կորը վերցված է առաջադրանքի թերթի վանդակներից (≈ ±2%): Եթե քո գծած գրաֆիկից չափված \(y_j\)-ն տարբերվի, վերահաշվիր 2–4 տողերը: Մեթոդականի 37-րդ էջի աղյուսակը մի արտագրիր. այնտեղ F<sub>r</sub>·V<sub>F</sub>/ω₁ սյունակը մեկ տողով շեղված է:</div>
    <div class="write">էջ 17–18. §4 վերնագիրը, հզորությունների հավասարությունը, \(M_P\)-ի բանաձևը, \(\alpha_5\)-ի և \(F_r\)-ի բացատրությունը, \(\mu_F\), \(\mu_v/\omega_1\), դիրք 2-ի հաշվարկը, աղյուսակը, \(\mu_M\), \(\mu_\varphi\) և գծագրական չափերը:</div>
  </div>

  <!-- ============ STEP 9: WORKS AND KINETIC ENERGY INCREMENT ============ -->
  <div class="card" id="s9">
    <h2>Քայլ 9 — Աշխատանքների և կինետիկ էներգիայի աճի գրաֆիկները</h2>
    <h3>Ինչու է սա պետք</h3>
    <p>Թափանիվը հաշվելու համար պետք է իմանալ, թե կռունկի մեկ պտույտի ընթացքում մեքենայի կինետիկ էներգիան որքանով է տատանվում: Բերված մոմենտը ուժ չէ, մոմենտ է. նրա աշխատանքը ստանալու համար պետք է այն <b>ինտեգրել</b> ըստ պտտման անկյան: Սա անում ենք գրաֆիկորեն (դասախոսի եղանակով):</p>
    <h3>Ինչու է գրաֆիկական ինտեգրումն աշխատում</h3>
    <p>Աշխատանքը մոմենտի գրաֆիկի տակ մնացած մակերեսն է. \(A=\int M_P\,d\varphi\): Մեկ միջակայքում (20 մմ) կորը փոխարինում ենք նրա <b>միջնակետի</b> օրդինատով \(y_m\): Բևեռից P մինչև \((0,\,y_m)\) կետը տարված ճառագայթի թեքությունը \(y_m/OP\) է. եթե նրան զուգահեռ անցնենք 20 մմ դեպի աջ, կբարձրանանք \(y_m\cdot 20/OP\)-ով: Հենց դա էլ \(y_m\)-ին համապատասխանող մակերեսն է՝ արտահայտված նոր մասշտաբով: Քանի որ ինտեգրալը <b>գումարում</b> է մակերեսները, յուրաքանչյուր հաջորդ զուգահեռը սկսվում է նախորդի վերջից.</p>
    $$y_{j'} = y_{(j-1)'} + y_{m}\cdot\frac{20}{OP} = y_{(j-1)'} + y_m\cdot @@K20@@$$
    <p>Մասշտաբը ստանում ենք «միավորների հաշվարկով». մեկ մմ օրդինատը A գրաֆիկում հավասար է \(\mu_M\)-ին (մոմենտ) × \(\mu_\varphi\)-ին (անկյուն) × \(OP\)-ին (բևեռային հեռավորություն).</p>
    $$\mu_A = \mu_M\cdot\mu_\varphi\cdot OP = @@MUM@@\cdot@@MUPHI@@\cdot@@OP@@ = @@MUWORK@@\ \frac{\text{Ջ}}{\text{մմ}}$$
    <h3>Մեր թվերը</h3>
    <p>Միջնակետերի օրդինատները (մմ, վեր՝ +) 0–1, … 7–8 միջակայքերի համար. @@YMIDTXT@@: Շղթան \(0 \to 1' \to \dots \to 8'\) տալիս է \(y_{8'} = @@AR8@@\) մմ (սա ցիկլի վերջի հանրահաշվական աշխատանքն է. առաջին միջակայքում կշիռների դրական աշխատանքը դեռ կարող է գերակշռել): Աշխատանքը ցիկլում՝</p>
    $$A_r(2\pi) = y_{8'}\cdot\mu_A \approx -@@ACYC@@\ \text{Ջ},\qquad A_m(2\pi) = |A_r(2\pi)| \approx @@ACYC@@\ \text{Ջ}$$
    <h3>Ինտեգրման բոլոր ութ միջակայքերը</h3>
    <p>Յուրաքանչյուր նոր օրդինատը ստացվում է նախորդից: y<sub>m</sub>-ն չափված է M<sub>P</sub>-ի հարթ կորի միջնակետում. այն հարևան երկու վերջնական մոմենտների պարզ միջինը չէ:</p>
    @@ARSTEPS@@
    <h3>Ինչու է A<sub>m</sub> ուղիղ և վերջանում 8″-ում</h3>
    <p>Շարժիչի մոմենտը \(M_m\) հաստատուն է, ուստի \(A_m = M_m\cdot\varphi\) աճում է <b>գծայնորեն</b>: Մեքենան աշխատում է կայուն՝ մեկ ցիկլից հետո նրա արագությունը կրկնվում է, ուստի կինետիկ էներգիան չի փոխվում, այսինքն՝ ցիկլում \(A_m + A_r = 0\): Դրա համար 8-ից <b>վեր</b> դնում ենք \(|y_{8'}|\)՝ ստանում ենք 8″, իսկ 0-ն 8″-ի հետ միացնող ուղիղը A<sub>m</sub>-ն է:</p>
    <h3>Ինչ է ΔE-ն</h3>
    <p>\(\Delta E(\varphi) = A_m(\varphi) + A_r(\varphi) = E(\varphi)-E(0)\) կինետիկ էներգիայի <b>փոփոխությունն է սկզբնական դիրքի նկատմամբ</b> (մեթոդականում՝ ΔT): Դրական արժեքը նշանակում է՝ էներգիան սկզբնականից մեծ է, բացասականը՝ փոքր:</p>
    <p>Իսկ էներգիան տվյալ միջակայքում աճո՞ւմ է, թե նվազում, որոշում ենք գրաֆիկի <b>բարձրանալուց կամ իջնելուց</b>, այսինքն՝ \(dE/d\varphi=M_m+M_P\)-ի նշանից: ΔE-ի միայն նշանով արագացում կամ դանդաղում որոշել չենք կարող. \(E=I_P\omega_1^2/2\)-ում փոփոխվում է նաև \(I_P\)-ն:</p>
    <p>Գրաֆիկում գումարում ենք օրդինատները՝ \(y_{\Delta E}=y_{A_m}+y_{A_r}\): Օրինակ՝ \(j=3\)-ում՝ @@AM3@@ @@AR3S@@ = @@DE3@@ մմ: Ջոուլներով արժեքը ստանում ենք \(y_{\Delta E}\cdot\mu_A\)-ով:</p>
    <div class="tbl"><table>
      <tr><th>j</th><th>y<sub>մ</sub></th><th>y<sub>Ar</sub></th><th>y<sub>Am</sub></th><th>y<sub>ΔE</sub>, մմ</th><th>ΔE, Ջ</th></tr>
      @@AROWS@@
    </table></div>
    <h3>ΔT-ի բոլոր դիրքերը՝ բաց թվային տեղադրումներով</h3>
    <p>Օրդինատները գումարվում են իրենց հանրահաշվական նշաններով: Աշխատանքի մասշտաբը միայն վերջին քայլում է միլիմետրերը դարձնում ջոուլ: Այստեղ ΔT = ΔE նույն էներգիայի փոփոխությունն է:</p>
    @@DESTEPS@@
    <div class="tip"><b>Ցիկլի փակումը.</b> 8-րդ դիրքում A<sub>m</sub> + A<sub>r</sub> = 0, հետևաբար ΔT₈ = ΔT₀ = 0: Առաջին դիրքում A<sub>r</sub> = +0,5 մմ է, քանի որ այդ փոքր միջակայքում կշիռների դրական աշխատանքը գերակշռում է. A<sub>r</sub>-ի ամբողջ կորը բացասական անվանել ճիշտ չէ:</div>
    <h3>M<sub>m</sub>-ը գրաֆիկից</h3>
    <p>A<sub>m</sub>-ի ուղիղը բարձրանում է \(|y_{8'}|\) մմ-ով 160 մմ-ի վրա, ուստի նրա թեքությունը \(|y_{8'}|/160\) է: Ճառագայթի կանոնով՝ թեքություն = \(y/OP\). P-ից A<sub>m</sub>-ին զուգահեռ ճառագայթը M առանցքի վրա կտրում է \(y_{M_m}=|y_{8'}|\cdot OP/160\) հատվածը, իսկ հորիզոնական գիծը այդ բարձրության վրա \(M_m\)-ն է (սա ինտեգրման հակադարձ քայլն է): Մեզ մոտ՝</p>
    $$M_m = y_{M_m}\cdot\mu_M = @@YMM@@\cdot@@MUM@@ = @@MM@@\ \text{Ն}\cdot\text{մ}$$
    <div class="tip"><b>Ինքնաստուգում.</b> Միջին մոմենտը՝ \(A_m(2\pi)/(2\pi) \approx @@ACYC@@/6{,}28 \approx @@AOV@@\) Ն·մ, մոտ է գրաֆիկից ստացված @@hMM@@ Ն·մ-ին: Փոքր տարբերությունը օրդինատների և մասշտաբների կլորացումից է: Մասնավորապես, \(2\pi/160\approx0{,}03927\) ռադ/մմ, իսկ գծագրում ընդունված է 0,039 ռադ/մմ:</div>
    <p><b>Հետագայում.</b> \(\Delta E_{max}-\Delta E_{min} \approx @@DEMAX@@-(@@DEMIN@@) = @@DERANGE@@\) Ջ (աղյուսակի j = @@JMAX@@ և j = @@JMIN@@ դիրքերում): Սա 8 դիրքով ստացված գնահատականն է. հարթ կորի իրական ծայրագույնները կարող են ընկնել դրանց միջև: Թափանիվի համար Քայլ 12-ում կօգտագործենք շոշափողների ab չափը, որը հաշվի է առնում նաև փոփոխվող իներցիան:</p>
    <div class="a4box">@@A4G@@</div>
    <p class="cap">A4 թերթի փոքրացված նախադիտում: Ճիշտ չափերով գծելու կամ տպելու համար բացիր առանձին PDF-ը և ընտրիր 100% («իրական չափ»): Ֆայլերը՝ <a href="chertej_A4_graf.pdf">PDF</a>, <a href="chertej_A4_graf.png">PNG</a>:</p>
    <div class="warn"><b>Զգույշ.</b> Միջնակետերի օրդինատները կարդում ես քո գծած կորից, ուստի ±1 մմ տարբերությունը նորմալ է. այդ դեպքում շղթան, A<sub>m</sub>-ը, ΔE-ն և M<sub>m</sub>-ը վերահաշվիր նույն բանաձևերով:</div>
    <div class="write">էջ 19–20. §5 վերնագիրը, OP, \(\mu_A\), միջնակետերի օրդինատները, \(y_{j'}\) շղթան, A<sub>m</sub>-ի ուղիղը, ΔE աղյուսակը, A, \(M_m\), \(\Delta E_{max}-\Delta E_{min}\):</div>
  </div>

  <!-- ============ STEP 10: REDUCED MOMENT OF INERTIA ============ -->
  <div class="card" id="s10">
    <h2>Քայլ 10 — Բերված իներցիայի մոմենտը</h2>
    <h3>Ինչու է սա պետք</h3>
    <p>Թափանիվը հաշվելու համար պետք է իմանալ ոչ միայն, թե ինչպես է փոխվում էներգիան (Քայլ 9), այլ նաև, թե <b>որքան «իներտ» է ամբողջ մեքենան</b>: Բայց մեխանիզմի օղակները շարժվում են տարբեր արագություններով՝ կռունկը պտտվում է, շարժաթևը կատարում է հարթ շարժում, սողնակը միայն շարժվում է վեր ու վար: Ամեն օղակի իներցիան առանձին հաշվելու փոխարեն ամբողջ մեխանիզմը փոխարինում ենք <b>մեկ պայմանական օղակով</b>՝ կռունկով:</p>
    <div class="tip"><b>Սահմանումը (դասախոսի ձևով).</b> Բերված իներցիայի մոմենտ \(I_P\)-ն բերման օղակի (կռունկի) պայմանական իներցիայի մոմենտ է, որի կինետիկ էներգիան \(I_P\omega_1^2/2\) ամեն պահի հավասար է ամբողջ մեխանիզմի կինետիկ էներգիային:</div>
    <h3>Օղակների կինետիկ էներգիաները</h3>
    <ul>
      <li><b>Օղակներ 1, 3, 4.</b> դրանց զանգվածներն ու իներցիայի մոմենտները տրված չեն: Այս հաշվարկում հաշվի ենք առնում միայն 2 և 5 օղակների տրված զանգվածային տվյալները: Ուստի ստացվող I<sub>P</sub>-ն այս ընդունված մոդելի համարժեք իներցիան է:</li>
      <li><b>Շարժաթև 2 (BC).</b> հարթ շարժում. պտույտ ծանրության կենտրոնի շուրջը՝ \(I_{S_2}\omega_2^2/2\), գումարած համընթաց շարժում S<sub>2</sub> կետի արագությամբ՝ \(m_2V_{S_2}^2/2\):</li>
      <li><b>Սողնակ 5.</b> միայն համընթաց. \(m_5V_F^2/2\) (մեր տարբերակում սողնակի կետը F-ն է):</li>
    </ul>
    <h3>Արտածումը</h3>
    $$I_P\frac{\omega_1^2}{2} = m_2\frac{V_{S_2}^2}{2} + I_{S_2}\frac{\omega_2^2}{2} + m_5\frac{V_F^2}{2}$$
    <p>Բազմապատկում ենք 2-ով և բաժանում \(\omega_1^2\)-ի վրա (\(\omega = \omega_1 = \pi n_1/30\)).</p>
    $$I_P = m_2\left(\frac{V_{S_2}}{\omega_1}\right)^2 + I_{S_2}\left(\frac{\omega_2}{\omega_1}\right)^2 + m_5\left(\frac{V_F}{\omega_1}\right)^2$$
    <p>Նոր չափում պետք չէ. \(V_{S_2} = ps_2\cdot\mu_v\), \(\omega_2 = V_{CB}/l_{BC}\), \(V_F = pf\cdot\mu_v\) արդեն կան Քայլ 5–6-ի աղյուսակներում: Միակ անհայտը \(I_P\)-ն է:</p>
    <h3>Մեր թվերը</h3>
    <p>Զանգվածները՝ \(m = G/g\), դասախոսն ասաց վերցնել \(g = @@GACC@@\) մ/վ²; \(I_{S_2}\)՝ աղյուսակի արժեքը ×10⁻³.</p>
    $$m_2 = \frac{@@G2@@}{@@GACC@@} = @@IM2@@\ \text{կգ},\quad m_5 = \frac{@@G5@@}{@@GACC@@} = @@IM5@@\ \text{կգ}$$
    $$I_{S_2} = @@IS2@@\cdot10^{-3} = @@IIS2@@\ \text{կգ}\cdot\text{մ}^2,\quad \omega_1 = @@W1@@\ \text{վ}^{-1}$$
    <p><b>Օրինակ՝ դիրք 2</b> (\(V_{S_2} = @@IVS2@@\) մ/վ, \(\omega_2 = @@IW2@@\) վ⁻¹, \(V_F = @@IVF@@\) մ/վ).</p>
    $$\begin{aligned}I_{P2} &= @@IM2@@\cdot@@IA@@ + @@IIS2@@\cdot@@IB@@ + @@IM5@@\cdot@@IFF@@ \\ &= @@IT2@@ + @@ITW@@ + @@IT5@@ \approx @@II2@@\ \text{կգ}\cdot\text{մ}^2\end{aligned}$$
    <div class="tbl"><table>
      <tr><th>j</th><th>(V<sub>S₂</sub>/ω₁)²</th><th>(ω₂/ω₁)²</th><th>(V<sub>F</sub>/ω₁)²</th><th>I<sub>P</sub>, կգ·մ²</th><th>գծագրում, մմ</th></tr>
      @@IPROWS@@
    </table></div>
    <h3>Բոլոր դիրքերի իներցիաները՝ երեք բաց անդամներով</h3>
    <p>Յուրաքանչյուր տողում երևում են սկզբնական արագությունները, դրանց քառակուսի հարաբերությունները և երեք գումարելիները: Քառակուսի հարաբերությունները պահվում են հինգ, անդամները՝ վեց, իսկ I<sub>P</sub>-ն՝ հինգ տասնորդականով: Այս պատճառով հավասարությունների փոխարեն կլորացման քայլերում դրված է «մոտավորապես» նշանը:</p>
    @@IPSTEPS@@
    <p>Փակման ստուգում՝ I<sub>P8</sub> = I<sub>P0</sub>: Բոլոր երեք անդամները ոչ բացասական են, ուստի I<sub>P</sub>-ն նույնպես չի կարող բացասական լինել:</p>
    <h3>Մեր աղյուսակի առավելագույնը</h3>
    <p>\(I_P\) մեծ է այնտեղ, որտեղ օղակները արագ են շարժվում (անդամները արագությունների քառակուսիներ են): Պարապ ընթացքը տևում է ավելի քիչ, և այնտեղ արագությունները կարող են մեծ լինել: Սակայն առավելագույնի դիրքը որոշում ենք <b>հաշվարկից</b>՝ բոլոր երեք անդամների գումարով: Մեր 8 դիրքերի աղյուսակում՝ <b>j = @@hJIMAX@@</b>-ում, \(I_{P\,max} = @@IMAX@@\) կգ·մ²: Այլ արդյունք ստանալիս համեմատիր արագությունների պլանների չափումներն ու հաշվարկի երեք անդամները:</p>
    <div class="tip"><b>Միավորների ստուգում.</b> Ընդունված է \(g=10\) մ/վ²: Առաջադրանքի աղյուսակում \(I_{S_2}\)-ի սյունակի միավորը 10⁻³ կգ·մ² է, ուստի @@IS2@@-ը դառնում է @@hIS2@@ կգ·մ²: Արագությունների և անկյունային արագությունների նշաններն այստեղ արդյունքը չեն փոխում, քանի որ հարաբերությունները քառակուսի են բարձրացվում:</div>
    <h3>Գրաֆիկը և ինչու է այն շրջված</h3>
    <p>\(I_{P\,max}\)-ը ներկայացնում ենք @@IYMAX@@ մմ-ով, φ-ն՝ 160 մմ-ով (ինչպես նախորդ գրաֆիկներում).</p>
    $$\mu_I = \frac{I_{P\,max}}{@@IYMAX@@} = \frac{@@IMAX@@}{@@IYMAX@@} = @@IMUI@@\cdot10^{-4}\ \frac{\text{կգ}\cdot\text{մ}^2}{\text{մմ}},\qquad (I_P)_j^{\text{գծ}} = \frac{I_{Pj}}{\mu_I}$$
    <p>Գրաֆիկը գծում ենք <b>90°-ով շրջված</b> (մեթոդականի նկ. 14). \(I_P\)-ի առանցքը հորիզոնական է, φ-ինը՝ ուղղաձիգ՝ ներքև, 20 մմ-ը մեկ դիրքի համար: Շրջում ենք, որովհետև հաջորդ քայլում φ-ն «արտաքսվելու» է. \(\Delta T(\varphi)\)-ից և \(I_P(\varphi)\)-ից կստացվի մեկ գրաֆիկ \(\Delta T(I_P)\) (էներգիա–զանգված դիագրամ), որից էլ որոշվում է թափանիվը: Նույն դիրքերի պրոյեկցիաներով փակ դիագրամը կկառուցենք Քայլ 11-ում, իսկ թափանիվի անհրաժեշտ իներցիան կհաշվենք Քայլ 12-ում:</p>
    <div class="a3box">@@A3G@@</div>
    <p class="cap">A3 թերթ 4-ի փոքրացված նախադիտում: Առանձին PDF-ը տպիր A3-ի վրա՝ 100% («իրական չափ»): Աջ վերևում՝ \(I_P(\varphi)\), ձախում՝ \(\Delta T(\varphi)\) (= ΔE), աջ ներքևում՝ փակ էներգիա–զանգված դիագրամն ու շոշափողները: Ֆայլերը՝ <a href="chertej_A3_4.pdf">PDF</a>, <a href="chertej_A3_4.png">PNG</a>:</p>
    <div class="write">էջ 21–22. §6 վերնագիրը, էներգիաների հավասարությունը և \(I_P\)-ի բանաձևը, \(m_2, m_5, I_{S_2}, \omega_1\), դիրք 2-ի հաշվարկը, աղյուսակ 4, \(\mu_I\), \(\mu_\varphi\) և գծագրական չափերը:</div>
  </div>

  <!-- ============ STEP 11: ENERGY–MASS DIAGRAM ============ -->
  <div class="card" id="s11">
    <h2>Քայլ 11 — Երկու գրաֆիկից մեկ փակ դիագրամ</h2>
    <h3>Ի՞նչ ենք իրականում միավորում</h3>
    <p>Օրինակ՝ դիրք 2-ում մեխանիզմն ունի միաժամանակ որոշակի իներցիա և որոշակի էներգիա: Նախորդ երկու գրաֆիկները այդ նույն պահը ներկայացնում էին առանձին: Հիմա նույն դիրքի <b>իներցիան դարձնում ենք x կոորդինատ</b>, <b>էներգիայի փոփոխությունը՝ y կոորդինատ</b>: Անկյունն առանձին առանցքից վերանում է, բայց դիրքերի հերթականությունը պահպանվում է:</p>
    $$x_j=\frac{I_{Pj}}{\mu_I},\qquad y_j=\frac{\Delta T_j}{\mu_{\Delta T}},\qquad \mu_{\Delta T}=\mu_A=@@MUWORK@@\ \text{Ջ/մմ}$$
    <h3>Ինչո՞ւ է կառուցման գիծը հենց այդտեղից գնում</h3>
    <ol>
      <li><b>I<sub>P</sub>(φ)-ի j կետից՝ ուղղաձիգ:</b> Ուղղաձիգ գծի վրա x-ը չի փոխվում. պահպանվում է իներցիայի արդեն հաշվված հորիզոնական չափը:</li>
      <li><b>ΔT(φ)-ի նույն j կետից՝ հորիզոնական:</b> Այս անգամ y-ը չի փոխվում. պահպանվում է էներգիայի փոփոխության արդեն հաշվված բարձրությունը:</li>
      <li><b>Հատումը՝ նոր j կետ:</b> Այն միաժամանակ ունի ճիշտ իներցիան ու ճիշտ էներգիան: Նույն համարն է կապում երկու աղբյուրները. 2-ի ուղղաձիգը 3-ի հորիզոնականի հետ մի խառնիր:</li>
    </ol>
    <p>Նոր առանցքները նախորդ առանցքների շարունակություններն են: Թերթ 4-ի վրա նոր սկզբնակետը գտնվում է (250; 75) մմ կետում: Դիագրամի բոլոր x և y հատվածները չափում ենք այդ կետից, ոչ թերթի ներքևի ձախ անկյունից:</p>
    <h3>Մի կետը՝ ամբողջ ճանապարհով</h3>
    $$x_2=\frac{@@II2@@}{@@FWMUI@@}\approx@@FWX2@@\ \text{մմ},\qquad y_2=\frac{@@FWE2@@}{@@MUWORK@@}=@@FWY2@@\ \text{մմ}$$
    <p>Այսինքն՝ սկզբից գնում ենք @@FWX2H@@ մմ աջ և @@FWY2ABSH@@ մմ ներքև: Սա նույն կետն է, որը ստացվում է գրաֆիկների 2-րդ դիրքերի պրոյեկցիաները հատելիս:</p>
    <div class="tbl"><table><tr><th>j</th><th>I<sub>P</sub>, կգ·մ²</th><th>ΔT, Ջ</th><th>x, մմ</th><th>y, մմ</th></tr>@@EMROWS@@</table></div>
    <h3>Ինչպե՞ս միացնել կետերը</h3>
    <p><b>0 → 1 → 2 → … → 8 ≡ 0</b> հերթականությամբ՝ հարթ փակ կորով: Չենք դասավորում ըստ x-ի աճի: Մեխանիզմը ցիկլի ընթացքում կարող է նույն իներցիային հասնել տարբեր էներգիաներով, հետևաբար պատկերը պարտադիր չէ մեկարժեք y(x) ֆունկցիա լինի:</p>
    <div class="tip"><b>Փակման ստուգում.</b> 8-րդ դիրքը կրկնում է 0-րդը՝ նույն I<sub>P</sub>-ով և ΔT = 0-ով: Դիագրամի 0 և 8 կետերը պիտի համընկնեն: «Զրո էներգիայի փոփոխությունը» չի նշանակում, թե ամբողջ կինետիկ էներգիան զրո է:</div>
    <div class="write">էջ 23–24. §7, նույն դիրքերի զույգերի աղյուսակը, դիրք 2-ի օրինակը, պրոյեկցիաների իմաստը, կետերի հերթականությունն ու փակման ստուգումը:</div>
  </div>

  <!-- ============ STEP 12: FLYWHEEL INERTIA ============ -->
  <div class="card" id="s12">
    <h2>Քայլ 12 — Շոշափողներից՝ թափանիվի իներցիային</h2>
    <h3>Ինչ են նշանակում երկու թեքությունները</h3>
    <p>Առաջադրանքով թույլատրվում է շարժման անհավասարաչափություն՝ \(\delta=@@FWDELTA@@\): Մեթոդականի 1.12 կետի գրառմամբ հաշվվում են երկու սահմանային ուղղություններ: Օգտագործում ենք <b>մեր</b> մասշտաբներն ու անկյունային արագությունը, ոչ մեթոդականի օրինակի թվերը:</p>
    $$\tan\psi_{max}=\frac{\mu_I}{\mu_{\Delta T}}\omega_1^2(1+\delta)$$
    $$=\frac{@@FWMUI@@}{@@MUWORK@@}\cdot@@W1@@^2\cdot(1+@@FWDELTA@@)\approx@@FWTMAX@@$$
    $$\psi_{max}=\arctan(@@FWTMAX@@)\approx@@FWPMAX@@°$$
    $$\tan\psi_{min}=\frac{\mu_I}{\mu_{\Delta T}}\omega_1^2(1-\delta)$$
    $$=\frac{@@FWMUI@@}{@@MUWORK@@}\cdot@@W1@@^2\cdot(1-@@FWDELTA@@)\approx@@FWTMIN@@$$
    $$\psi_{min}=\arctan(@@FWTMIN@@)\approx@@FWPMIN@@°$$
    <h3>Փոքր անկյունը հեշտ է կառուցել թեքության եռանկյունով</h3>
    <p>Անկյունները չափում ենք I<sub>P</sub> հորիզոնական առանցքից: Դրանք մոտ են իրար, ուստի միայն անկյունաչափով տարբերելը դժվար է: Ազատ տեղում գծիր <b>100 մմ հորիզոնական</b>, դրա աջ ծայրից վեր բարձրացիր <b>@@FW100MAXH@@ մմ</b>՝ վերին, կամ <b>@@FW100MINH@@ մմ</b>՝ ստորին ուղղության համար: Սկիզբը միացրու բարձրացման ծայրին. այդ գծի թեքությունը հենց Δy/100-ն է:</p>
    <ol>
      <li><b>Վերին շոշափող.</b> ψ<sub>max</sub>-ի ուղղությամբ գիծը երկու քանոնով տեղափոխիր զուգահեռ՝ վերևից մոտեցնելով փակ կորին, մինչև առաջին հպումը: Կորը չպետք է անցնի գծից վեր:</li>
      <li><b>Ստորին շոշափող.</b> Նույնը կատարիր ψ<sub>min</sub>-ի ուղղությամբ՝ ներքևից մոտեցնելով կորին: Կորը չպետք է անցնի գծից վար:</li>
      <li><b>a և b.</b> Գծերը շարունակիր մինչև դիագրամի ΔT ուղղաձիգ առանցքը: Վերինի հատումը a-ն է, ստորինինը՝ b-ն: Սրանք առանցքի վրա են, ոչ կորի հպման կետերում:</li>
    </ol>
    <div class="emdetail">@@EMDETAIL@@</div>
    <p class="cap">Թերթ 4-ի իրական կառուցման խոշորացում: a և b-ն շոշափողների առանցքային հատումներն են. հպման կետերը կորի վրա են:</p>
    <p>Մեր վերին հպումը համապատասխանում է j ≈ @@FWJMAXH@@ դիրքին, ստորինը՝ j ≈ @@FWJMINH@@ դիրքին: Ուստի շոշափողը միայն ամբողջ համարներով կետերից ընտրել պետք չէ. այն պիտի դիպչի <b>ամբողջ հարթ կորին</b>:</p>
    <h3>Ինչու ենք չափում հենց ab-ն</h3>
    <p>Յուրաքանչյուր գծի հավասարումն ունի \(y=kx+c\) տեսքը: ΔT ուղղաձիգ առանցքի վրա x = 0 է, հետևաբար այնտեղ մնում է միայն c-ն՝ հատման բարձրությունը: Թափանիվի բանաձևին պետք է <b>երկու շոշափողների այդ բարձրությունների տարբերությունը</b>:</p>
    $$y_a\approx@@FWA@@\ \text{մմ},\qquad y_b\approx@@FWB@@\ \text{մմ}$$
    $$ab=y_a-y_b=@@FWA@@-(@@FWB@@)\approx@@FWAB@@\ \text{մմ}$$
    <div class="warn"><b>Այս երկուսը մի խառնիր.</b> ab-ն շոշափողների հատումների տարբերությունն է: ΔT կորի առավելագույն և նվազագույն օրդինատների տարբերությունը ուրիշ չափ է: Երբ I<sub>P</sub>-ն փոփոխական է, թափանիվի այս հաշվարկում օգտագործում ենք շոշափողներից ստացված ab-ն:</div>
    <h3>Վերջնական թվային տեղադրումը</h3>
    $$I_{\text{թ}}=\frac{ab\cdot\mu_{\Delta T}}{\delta\cdot\omega_1^2}=\frac{@@FWAB@@\cdot@@MUWORK@@}{@@FWDELTA@@\cdot@@W1@@^2}\approx@@FWI@@\ \text{կգ}\cdot\text{մ}^2$$
    <div class="tip"><b>Թափանիվի պահանջվող իներցիայի մոմենտը՝ @@FWIH@@ կգ·մ²:</b> Թափանիվը տեղադրվում է մուտքային լիսեռի վրա: Արագանալիս այն կուտակում է կինետիկ էներգիա, իսկ դանդաղելիս վերադարձնում է այն մեխանիզմին: Այդպես սահմանափակվում է լիսեռի արագության տատանումը:</div>
    <div class="write">էջ 25–26. §8, δ, երկու թեքությունների հաշվարկն ու անկյունները, a և b հատումները, ab-ն, թափանիվի բանաձևն ու վերջնական արդյունքը՝ կգ·մ² միավորով:</div>
  </div>

  <!-- ============ FRE + SHEETS ============ -->
  <div class="card" id="fre">
    <h2>F<sub>re</sub> գրաֆիկը և չորս թերթերը</h2>
    <h3>F<sub>re</sub> գրաֆիկը</h3>
    <p>Սա <b>օգտակար դիմադրության ուժն</b> է՝ այն, ինչ սողնակը «հաղթահարում է» (օրինակ՝ մետաղը դրոշմելիս): Այն գործում է <b>միայն աշխատանքային ընթացքում</b> (սողնակը իջնում է) և ուղղված է շարժմանը հակառակ: Գրաֆիկի ձևը արտագծում ես առաջադրանքի թերթից՝ S<sub>F</sub> առանցքը դնելով ուղղորդին զուգահեռ, որ յուրաքանչյուր Fᵢ-ից հորիզոնական գծով անմիջապես կարդաս F<sub>re</sub>-ն: Մասշտաբը՝ \(\mu_F = @@FMAX@@/@@YMAX@@ = 200\) Ն/մմ: Կինեմատիկային պետք չէ, բայց ամեն դիրքի F<sub>r</sub>-ը պետք է <a href="#s8">բերված մոմենտի</a> համար:</p>
    <h3>Ինչ կա ամեն թերթում</h3>
    <div class="two">
      <div class="tip"><b>Թերթ 1.</b> դիրքերի պլանը (8 դիրք, 2-րդը՝ հաստ), եզրային դիրքերի կառուցումը, L₁*, L₂*, H<sub>F</sub>* չափերը, F<sub>re</sub> գրաֆիկը և դիրք 2-ի <b>արագացումների պլանը</b>:</div>
      <div class="tip"><b>Թերթ 2, A3.</b> <b>8 արագությունների պլան</b>, 4 × 2 վանդակներում (վերևում՝ 0–3, ներքևում՝ 4–7), բոլորը նույն μ<sub>v</sub>-ով և pb = 50 մմ:</div>
      <div class="tip"><b>Թերթ 3, A4.</b> M<sub>P</sub>(φ), գրաֆիկական ինտեգրումը, A<sub>r</sub>, A<sub>m</sub> և ΔE գրաֆիկները:</div>
      <div class="tip"><b>Թերթ 4, A3.</b> Շրջված I<sub>P</sub>(φ), ΔT(φ), փակ ΔT(I<sub>P</sub>) դիագրամը և երկու շոշափողները:</div>
    </div>
  </div>

  <div class="card" id="print-guide">
    <h2>Ինչպես տպել</h2>
    <p>Ամբողջ բացատրությունը տպելու համար ներբեռնիր <a href="bacatrutyun.pdf">պատրաստի A4 PDF-ը</a> կամ վերևում սեղմիր «Տպել էջը»: Բացատրության նկարները փոքրացված են:</p>
    <p>Գծագրերը ճշգրիտ չափերով տպելու համար բացիր համապատասխան առանձին PDF-ը, ընտրիր նշված թղթի չափը և <b>100% / իրական չափ</b>՝ անջատելով «տեղավորել էջում» տարբերակը: Տպելուց հետո քանոնով ստուգիր հայտնի չափը, օրինակ՝ թերթ 1-ի L₁* = 200 մմ-ը:</p>
    <ul>
      <li><a href="chertej_A3_1.pdf">Թերթ 1 — A3, դիրքեր և արագացումներ</a></li>
      <li><a href="chertej_A3_2.pdf">Թերթ 2 — A3, արագությունների պլաններ</a></li>
      <li><a href="chertej_A4_graf.pdf">Թերթ 3 — A4, մոմենտ և աշխատանքներ</a></li>
      <li><a href="chertej_A3_4.pdf">Թերթ 4 — A3, էներգազանգվածների գրաֆիկը և շոշափողները</a></li>
    </ul>
  </div>

  <!-- ============ ASSUMPTIONS ============ -->
  <div class="card" id="assume">
    <h2>Ընդունված պայմաններն ու ճշտության սահմանները</h2>
    <div class="tbl">
    <table>
      <tr><th>Ինչ</th><th>Ընդունված</th><th>Կփոխի՞ արդյունքը</th></tr>
      <tr><td>β անկյունը</td><td>3° (թույլատրված 3°÷5°)</td><td>Այո, մի փոքր. կփոխվեն եզրային դիրքերը, AB-ն, BC-ն և բոլոր թվերը: Եթե դասախոսն այլ β ասի, ամեն ինչ պետք է վերահաշվել:</td></tr>
      <tr><td>Կռունկի պտույտի ուղղությունը</td><td>ժամացույցի սլաքով (↻)</td><td>Նույն դիրքում պտույտը հակադարձելիս արագության բոլոր վեկտորները հակադարձվում են, իսկ հավասարաչափ մուտքի արագացումները չեն փոխվում: Կփոխվեն դիրքերի անցման կարգն ու աշխատանքային ընթացքի տևողությունը:</td></tr>
      <tr><td>pb և πb</td><td>50 և 70 մմ (տետրից)</td><td>Ոչ. փոխվում է միայն պլանի չափը, արագություններն ու արագացումները նույնն են:</td></tr>
      <tr><td>Աշխատանքային դիրքը</td><td>2-րդ (տետր, էջ 14)</td><td>Եթե այլ դիրք պահանջվի, բոլոր դիրքերի արագացումները արդեն կան <code>TMM_Variant2.html</code>-ի աղյուսակներում:</td></tr>
      <tr><td>\(I_{S_2}\)-ի միավորը</td><td>@@IS2@@·10⁻³ = @@IS2KG@@ կգ·մ² (առաջադրանքի աղյուսակի սյունակի միավորով)</td><td>Կինեմատիկայի համար ոչ, Քայլ 10-ի համար՝ այո:</td></tr>
      <tr><td>F<sub>re</sub> կորի ձևը</td><td>վերցված է առաջադրանքի թերթի 10 × 10 վանդակներից (սկիզբը՝ 0,39·H<sub>F</sub>, առավելագույնը՝ 0,84·H<sub>F</sub>)</td><td>Կինեմատիկայի համար ոչ. կորի արտագծման անճշտությունն ազդում է 2–4 դիրքերի մոմենտների և աշխատանքների վրա: ±2%-ը մոտավոր գնահատական է, երաշխավորված սահման չէ:</td></tr>
      <tr><td>§4-ի տետրի էջերը</td><td>17–18 (16-ի շարունակությունը)</td><td>Ոչ, միայն համարակալումը:</td></tr>
    </table>
    </div>
  </div>

  <!-- ============ CHECK ============ -->
  <div class="card" id="check">
    <h2>Ստուգաթերթ և տարածված սխալներ</h2>
    <h3>Տետրի հերթականությունը (ինչպես նմուշում)</h3>
    <ol>
      <li>էջ 10. տվյալների աղյուսակ, պայմաններ 1–6, §1-ի վերնագիր, \(\mu_l\), \(H_F^*\), \(L_2^*\)</li>
      <li>էջ 11. \(EF, ED, CD\), «±» համակարգը, AB, BC, \(l_{AB}, l_{BC}\), §2. \(V_B\), հավասարում (1)</li>
      <li>էջ 12. (3) նմանություն, (4), \(bs_2 = cs_2\), \(\mu_v\), կետ 7 (դիրք 2)</li>
      <li>էջ 13. \(\omega_3, \omega_4\) և 8 դիրքերի աղյուսակը (+ «13ա» ներդիր)</li>
      <li>էջ 14–16. §3. արագացումներ դիրք 2-ի համար</li>
      <li>էջ 17–18. §4. բերված մոմենտ, աղյուսակ, \(\mu_M\), \(\mu_\varphi\), գծագրական չափեր</li>
      <li>էջ 19–20. §5. աշխատանքների և ΔE-ի գրաֆիկները</li>
      <li>էջ 21–22. §6. բերված իներցիայի մոմենտ, աղյուսակ 4, \(\mu_I\)</li>
      <li>էջ 23–24. §7. նույն դիրքերի զույգերը և փակ էներգիա–զանգված դիագրամը</li>
      <li>էջ 25–26. §8. շոշափողների թեքությունները, a, b, ab և թափանիվի իներցիայի մոմենտը</li>
    </ol>
    <p>Յուրաքանչյուր տողի համար՝ <b>բանաձև → տեղադրված թվեր → արդյունք՝ միավորով</b>:</p>
    <h3>Գլխավոր ինքնաստուգումները</h3>
    <ul>
      <li>\(AB + BC = AC_0\) և \(BC - AB = AC_0'\) (@@hAB@@ + @@hBC@@ = @@hSUM@@)</li>
      <li>Գծագրում սողնակի ընթացքը ճիշտ @@hH@@ մմ է (= \(H_F^*\))</li>
      <li>Բոլոր 8 պլաններում pb = 50 մմ, և pb ⊥ համապատասխան AB-ին</li>
      <li>\(pe = 1{,}111\cdot pc\) բոլոր դիրքերում</li>
      <li>0-րդ դիրքում c, e, f ≡ p</li>
      <li>\(V_F\)-ն ↓ 1–4 դիրքերում, ↑ 5–7-ում</li>
      <li>\(a_F\)-ն 2-րդ դիրքում ուղղված է վեր (արգելակում)</li>
      <li>\(M_P < 0\) 2, 3, 4 դիրքերում, \(|M_P|_{max}\)-ը՝ 2-րդ կամ 3-րդ դիրքում, մյուսներում՝ փոքր</li>
      <li>Էներգիա–զանգված դիագրամում 0 և 8 կետերը համընկնում են, կետերը միացված են դիրքերի հերթականությամբ</li>
      <li>Ամբողջ փակ կորը երկու շոշափողների միջև է, a-ն ու b-ն ΔT ուղղաձիգ առանցքի վրա են</li>
      <li>ab &gt; 0, \(\delta=@@FWDELTA@@\), վերջնական \(I_{\text{թ}}\approx@@FWI@@\) կգ·մ²</li>
    </ul>
    <h3>Տարածված սխալներ</h3>
    <ul>
      <li>\(V_C\)-ն տանել ⊥BC՝ ⊥CD-ի փոխարեն: C-ն պտտվում է <b>D</b>-ի շուրջը, ուստի \(\vec V_C\perp CD\), իսկ ⊥BC-ն հարաբերական \(\vec V_{CB}\)-ի ուղղությունն է:</li>
      <li>pe-ն չափել քանոնով՝ հաշվելու փոխարեն, կամ e-ն դնել c-ի մյուս կողմում (∠cpe-ն պետք է նույն կողմ լինի, ինչ ∠CDE-ն մեխանիզմում):</li>
      <li>Նորմալ արագացումը տանել սխալ կողմ. \(a^n\)-ը միշտ դեպի <b>կենտրոն</b> է՝ C→B, C→D, F→E:</li>
      <li>Մոռանալ, որ \(a_B^t = 0\) (ω<sub>1</sub> = const), և փնտրել ε<sub>1</sub>:</li>
      <li>Տարբեր դիրքերի պլանները գծել տարբեր μ<sub>v</sub>-ով. բոլորը նույն @@hMUV@@-ով են:</li>
      <li>Միավորներ. ω-ն վ⁻¹ (ռադ/վ), ε-ն՝ վ⁻², արագացումները՝ մ/վ²:</li>
      <li>§4-ում մոռանալ G<sub>5</sub>-ի անդամը (մեթոդականի օրինակում այն չկա, մեզ մոտ՝ կա) կամ նրա նշանը պարապ ընթացքում (−):</li>
      <li>F<sub>r</sub> դնել 1-ին կամ 5–7 դիրքերում. այն ≠ 0 միայն 2, 3, 4-ում:</li>
      <li>ps₂·cos α₂-ի նշանը. p-ից վերև եղած պրոյեկցիան գրվում է մինուսով:</li>
      <li>Էներգիա–զանգվածի կետերը ըստ I<sub>P</sub>-ի աճի վերադասավորել կամ տարբեր դիրքերի պրոյեկցիաներ միացնել:</li>
      <li>a-ն և b-ն շփոթել կորի հպման կետերի հետ կամ ab-ն փոխարինել ΔT-ի ծայրագույն օրդինատների տարբերությամբ:</li>
    </ul>
  </div>
@@ROTATOR@@
</div>
</body>
</html>
'''

out = HTML
for key, value in dict(VSTEPS=V_STEPS, MPSTEPS=MP_STEPS, ARSTEPS=AR_STEPS, DESTEPS=DE_STEPS, IPSTEPS=IP_STEPS).items():
    out = out.replace('@@' + key + '@@', value)
for k, v_ in R.items(): out = out.replace(f'@@{k}@@', v_)
for k, v_ in {**TXT, **TXT0}.items(): out = out.replace(f'@@{k}@@', v_)
out = (out.replace('@@MECH@@', mech_svg()).replace('@@EXTREME@@', extreme_svg())
          .replace('@@VPLAN@@', plan_svg('v')).replace('@@APLAN@@', plan_svg('a')).replace('@@VROWS@@', vel_rows).replace('@@ROTATOR@@', rotator_html())
          .replace('@@AROWS@@', AROWS).replace('@@A4G@@', a4_sheet()).replace('@@A3G@@', a3_sheet4()).replace('@@IPROWS@@', IPROWS).replace('@@EMROWS@@', EMROWS).replace('@@EMDETAIL@@', energy_mass_detail()).replace('@@MPROWS@@', MPROWS).replace('@@MPG@@', mp_graph()).replace('@@PROJ@@', '<div class="projbox">' + PROJ_SVG + '</div>'))
for k, v_ in {**R, **TXT, **TXT0}.items(): out = out.replace(f'@@{k}@@', v_)
assert '@@' not in out, out[out.index('@@')-40:out.index('@@')+40]
HERE = os.path.dirname(os.path.abspath(__file__))
open(os.path.join(HERE, '..', 'bacatrutyun.html'), 'w').write(out)
print('written', len(out))
