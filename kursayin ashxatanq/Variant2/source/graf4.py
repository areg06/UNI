"""1.10–1.12: sheet 4 (A3, horizontal), same style as the other sheets (sheet.py): grid 380 × 270, origin O at the
bottom-left corner of the grid, x right, y up.
Right: I_P(φ) turned by 90° (methodology fig. 14): φ axis vertical (0 at the top, 20 mm per position, downwards),
I_P axis horizontal (to the right, I_P max = 80 mm). Left: ΔT(φ) (= ΔE of sheet 3, μ_ΔT = μ_A), on the level of the
energy–mass diagram ΔT(I_P), computed from the same two original PCHIPs by their common j parameter.
Global prescribed-slope supports, their contacts, distinct intercepts a/b and flywheel inertia follow pp.45–47.
Used by build.py / explain.py (inline) and export.py (chertej_A3_4.svg/.png/.pdf)."""
import model as M
import calc as C
import math
from calc import n
from sheet import SVG, draw_grid, fx, GH
from graf import A4_CSS, SUB

GW = M.GRID_W
VIEWBOX = '-14 -6 404 290'
XT0 = 30.0                   # ΔT(φ): ΔT axis (x of point 0)
YT = 75.0                    # ΔT(φ): φ axis
XI = 250.0                   # I_P(φ): φ axis (vertical)
YI0 = 255.0                  # I_P(φ): position 0 (I_P axis), position j at YI0 − 20·j
A3_4_CSS = A4_CSS + """
.sheet .emproj{stroke:#677887;stroke-width:.14;stroke-dasharray:1.3 1;fill:none;opacity:.6}
.sheet .emcurve{stroke:#1D2326;stroke-width:.5;fill:none}
.sheet .emmax{stroke:#9B352D;stroke-width:.33;fill:none}
.sheet .emmin{stroke:#235D85;stroke-width:.33;fill:none}
.sheet .emcontact{fill:#fff;stroke:#8C342D;stroke-width:.32}
.sheet .emangle{stroke:#59646C;stroke-width:.18;stroke-dasharray:1 .7;fill:none}
.sheet .lbl.emmaxtext{fill:#8A2D26;font-size:2.3px}
.sheet .lbl.emmintext{fill:#235D85;font-size:2.3px}
"""


def energy_mass_point(j):
    """Sheet position of a numbered energy–mass point, in signed drawing mm."""
    row = C.EM_ROWS[j]
    return XI+row['Imm'], YT+row['DEmm']


def _energy_mass(svg):
    svg.layer('em_proj')
    for row in C.EM_ROWS:
        j = row['j']; p = energy_mass_point(j)
        svg.line((XI+row['Imm'], YI0-20*j), p, 'emproj')
        svg.line((XT0+20*j, YT+row['DEmm']), p, 'emproj')

    svg.layer('em')
    svg.line((XI-3, YT), (XI+108, YT), 'thick', marker='k')
    svg.line((XI, YT-36), (XI, YT+11), 'thick', marker='k')
    svg.text((XI+107, YT-3.2), f'I{SUB("P")}</tspan>', 'lbl')
    svg.text((XI+1.5, YT+11.6), 'ΔT', 'lbl', anchor='start')
    p0 = energy_mass_point(0)
    d = f'M{fx(p0[0])} {fx(GH-p0[1])}'
    for segment in C.FLYWHEEL['segments']:
        d += ' C'+' '.join(f'{fx(XI+x)} {fx(GH-(YT+y))}' for x, y in segment['bezier'][1:])
    svg.add(f'<path d="{d} Z" class="emcurve"/>')
    offsets = {0:(-1.3,-3.2), 1:(4.0,3.0), 2:(2.3,-1.6), 3:(3.0,-3.2),
               4:(-1.8,-3.2), 5:(-2.7,.5), 6:(3.0,-1.5), 7:(3.5,2.6)}
    for row in C.EM_ROWS:
        j = row['j']; p = energy_mass_point(j)
        svg.point(p, f'em{j}', f'Էներգազանգվածների կետ {j}: I = {n(row["I"],5)} կգ·մ², ΔT = {n(row["DEjoule"],2)} Ջ', r=.48)
        if j != 8:
            dx, dy = offsets[j]
            svg.text((p[0]+dx, p[1]+dy), '0 ≡ 8' if j == 0 else str(j), 'lbl sm', anchor='end' if dx < 0 else 'start')

    svg.layer('em_tangent')
    for tangent, suffix, cls in [(C.TANGENT_MAX, 'Max', 'emmax'), (C.TANGENT_MIN, 'Min', 'emmin')]:
        b, slope = tangent['intercept_mm'], tangent['slope']
        line = lambda x: (x, YT+b+slope*(x-XI))
        svg.line(line(XI-4), line(XI+108), cls)
        contact = (XI+tangent['contact_x_mm'], YT+tangent['contact_y_mm'])
        svg.point(contact, f'contact{suffix}',
                  f'Շոշափման կետ: j = {n(tangent["contact_j"],5)}, I = {n(tangent["contact_I"],6)} կգ·մ², ΔT = {n(tangent["contact_DEjoule"],3)} Ջ',
                  r=.88, cls='emcontact')
        centre = line(XI+91); radius = 12; angle = math.atan(slope)
        svg.line(centre, (centre[0]+15, centre[1]), 'emangle')
        start = (centre[0]+radius, centre[1])
        end = (centre[0]+radius*math.cos(angle), centre[1]+radius*math.sin(angle))
        svg.add(f'<path d="M{fx(start[0])} {fx(GH-start[1])} A{radius} {radius} 0 0 0 {fx(end[0])} {fx(GH-end[1])}" class="{cls}"/>')

    a = (XI, YT+C.TANGENT_MAX['intercept_mm'])
    b = (XI, YT+C.TANGENT_MIN['intercept_mm'])
    svg.point(a, 'a', f'a՝ վերին շոշափողի հատումը ΔT առանցքի հետ: {n(C.TANGENT_MAX["intercept_mm"],3)} մմ', r=.65)
    svg.point(b, 'b', f'b՝ ստորին շոշափողի հատումը ΔT առանցքի հետ: {n(C.TANGENT_MIN["intercept_mm"],3)} մմ', r=.65)
    svg.text((XI-2.8, a[1]+1.3), 'a', 'lbl', anchor='end')
    svg.text((XI-2.8, b[1]-.7), 'b', 'lbl', anchor='end')
    xd = XI-20
    for p in (a, b):
        svg.line((xd-2, p[1]), (XI-1, p[1]), 'emangle')
        svg.line((xd-1.7, p[1]), (xd+1.7, p[1]), 'dim')
    svg.line((xd, b[1]), (xd, a[1]), 'dim')
    svg.text((xd-2.7, (a[1]+b[1])/2), f'ab = {n(C.AB_MM,2)} մմ', 'lbl xs', rotate=-90)
    svg.text((XI+107, 90.5), f'ψmax = {n(C.PSI_MAX,2)}°', 'lbl emmaxtext', anchor='end')
    svg.text((XI+107, 42.0), f'ψmin = {n(C.PSI_MIN,2)}°', 'lbl emmintext', anchor='end')
    svg.text((XI+3, 36.0), f'Էներգազանգվածների գրաֆիկը՝ ΔT(I{SUB("P")})</tspan>', 'lbl ttl', anchor='start')
    svg.text((XI, 31.4), f'[δ] = {n(C.DELTA,2)},   ab = {n(C.AB_MM,2)} մմ', 'lbl sm', anchor='start')
    svg.text((XI, 26.8), f'Iթ = ab·μΔT/([δ]·ω₁²) ≈ {n(C.I_FLYWHEEL,2)} կգ·մ²', 'lbl sm', anchor='start')


def _smooth_param(svg, ts, vs, to_xy, cls):
    """PCHIP curve through (t, v) points, drawn through the mapping to_xy(t, v) -> sheet (x, y)."""
    ms = M._pchip_slopes(ts, vs)
    P = lambda t, v: (lambda p: f'{fx(p[0])} {fx(GH - p[1])}')(to_xy(t, v))
    d = 'M' + P(ts[0], vs[0])
    for k in range(len(ts)-1):
        h = (ts[k+1]-ts[k])/3
        d += f' C{P(ts[k]+h, vs[k]+ms[k]*h)} {P(ts[k+1]-h, vs[k+1]-ms[k+1]*h)} {P(ts[k+1], vs[k+1])}'
    svg.add(f'<path d="{d}" class="{cls}"/>')


def a3_sheet4(prefix='sh4'):
    svg = SVG(prefix)
    svg.layer('grid'); draw_grid(svg)
    T = [20.0*j for j in range(9)]

    # ---------------- I_P(φ), turned by 90° ----------------
    svg.layer('ip')
    svg.text((XI+45, 266), 'Բերված իներցիայի մոմենտի գրաֆիկը', 'lbl ttl')
    svg.text((XI+45, 261.5), f'μ{SUB("I")} = {n(C.MU_I*1e4, 3)}·10⁻⁴ (կգ·մ²)/մմ,   μ</tspan>{SUB("φ")} = {n(C.MU_PHI, 3)} ռադ/մմ</tspan>', 'lbl sm')
    svg.line((XI-4, YI0), (XI+96, YI0), 'thick', marker='k')                 # I_P axis (to the right)
    svg.line((XI, YI0+4), (XI, YI0-164), 'thick', marker='k')                # φ axis (downwards)
    svg.text((XI+95, YI0+3.0), f'I{SUB("P")}</tspan>', 'lbl')
    svg.text((XI-3.2, YI0-164.5), 'φ', 'lbl')
    pts = [(XI + C.IP[j]['Imm'], YI0 - T[j]) for j in range(9)]
    for j, p in enumerate(pts):
        svg.line((XI-.8, p[1]), (XI+.8, p[1]), 'ln3')
        svg.text((XI-2.6, p[1]), str(j), 'lbl num', anchor='end')
        svg.line((XI, p[1]), p, 'ln3')                                        # ordinate (I_P)^գծ
    _smooth_param(svg, T, [C.IP[j]['Imm'] for j in range(9)], lambda t, v: (XI+v, YI0-t), 'curve')
    for j, p in enumerate(pts): svg.point(p, f'i{j}', f'I_P, դիրք {j}  ({n(C.IP[j]["Imm"])} մմ)')
    jm = C.J_IMAX
    svg.text((pts[jm][0]+2, pts[jm][1]+2.6), f'I{SUB("P")}(φ)</tspan>', 'lbl', anchor='start')
    svg.text((pts[jm][0]+2, pts[jm][1]-1.8), f'{C.IP_YMAX} մմ', 'lbl xs', anchor='start')
    svg.line((XI-10, YI0), (XI-10, YI0-T[8]), 'dim')
    for y in (YI0, YI0-T[8]): svg.line((XI-8, y), (XI-12, y), 'dim')
    svg.text((XI-11.6, YI0-T[8]/2), '8 × 20 = 160 մմ', 'lbl xs', rotate=-90)

    # ---------------- ΔT(φ) ----------------
    svg.layer('dt')
    xs = [XT0 + T[j] for j in range(9)]
    svg.text((XT0+80, YT+40), 'Կինետիկ էներգիայի աճի գրաֆիկը', 'lbl ttl')
    svg.text((XT0+80, YT+35.5), f'ΔT = ΔE (թերթ 3),   μ{SUB("ΔT")} = μ</tspan>{SUB("A")} = {n(C.MU_A, 2)} Ջ/մմ</tspan>', 'lbl sm')
    svg.line((XT0-3, YT), (XT0+168, YT), 'thick', marker='k')
    svg.line((XT0, YT-34), (XT0, YT+26), 'thick', marker='k')
    svg.text((XT0+1.6, YT+25), 'ΔT', 'lbl', anchor='start')
    svg.text((XT0+167, YT-3.2), 'φ', 'lbl')
    pe = [(xs[j], YT + C.DE[j]) for j in range(9)]
    for j, p in enumerate(pe):
        if j and abs(p[1]-YT) > .8: svg.line((p[0], YT), p, 'ln3')
        svg.text((p[0]+(-1.6 if j in (0, 8) else 1.3), YT+(2.2 if C.DE[j] < 1 else -2.4)), str(j), 'lbl num')
    _smooth_param(svg, T, [C.DE[j] for j in range(9)], lambda t, v: (XT0+t, YT+v), 'curve')
    for j, p in enumerate(pe): svg.point(p, f't{j}', f'ΔT, դիրք {j}  ({n(C.DE[j])} մմ)')
    svg.text((xs[C.J_MIN]+3, pe[C.J_MIN][1]-3), 'ΔT(φ)', 'lbl', anchor='start')

    _energy_mass(svg)

    # ---------------- title block ----------------
    svg.layer('title')
    svg.add(f'<rect x="277" y="{GH-19}" width="100" height="16" class="tbox"/>')
    svg.add(f'<line x1="337" y1="{GH-19}" x2="337" y2="{GH-3}" class="tbl"/><line x1="277" y1="{GH-11}" x2="377" y2="{GH-11}" class="tbl"/>')
    svg.text((307, 14.8), 'Առաջադրանք N2. Դինամիկա', 'lbl xs')
    svg.text((307, 6.8), f'I{SUB("P")}(φ), ΔT, էներգազանգվածներ</tspan>', 'lbl xs')
    svg.text((357, 14.8), f'Տարբերակ {M.VARIANT}', 'lbl sm'); svg.text((357, 6.8), 'Թերթ 4 (A3)', 'lbl sm')

    order = ['grid', 'em_proj', 'dt', 'ip', 'em', 'em_tangent', 'title']
    body = ''.join(f'<g data-layer="{k}">' + ''.join(svg.layers.get(k, [])) + '</g>' for k in order)
    defs = (f'<defs><marker id="{prefix}-ar-k" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="2.6" markerHeight="2.6" '
            f'markerUnits="userSpaceOnUse" orient="auto"><path d="M0 1.2L10 5L0 8.8z" class="mk-k"/></marker></defs>')
    return (f'<svg class="sheet a3s4" id="{prefix}" viewBox="{VIEWBOX}" data-gw="{GW}" data-gh="{GH}" xmlns="http://www.w3.org/2000/svg" '
            f'role="img" aria-label="Թերթ 4. իներցիայի, էներգիայի և էներգազանգվածների գրաֆիկները, թափանիվի իներցիայի որոշումը">'
            f'<rect x="-14" y="-6" width="404" height="290" class="paper"/>' + defs + body + '</svg>')


if __name__ == '__main__':
    import os
    import sheet as SH
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'graf4_preview.html')
    fonts = "@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400..600&family=Noto+Sans+Armenian:wdth,wght@62.5..100,400..700&family=STIX+Two+Text:ital,wght@0,400..700;1,400..700&display=swap');"
    open(out, 'w').write(f'<!doctype html><meta charset="utf-8"><style>{fonts}{SH.SHEET_CSS}{A3_4_CSS}body{{margin:0}}.sheet{{width:404mm}}</style>{a3_sheet4()}')
    print('wrote', out)
