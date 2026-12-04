"""The notebook (copybook) pages 10–26, filled in for this variant, laid out like the teacher's template."""
import model as M
import calc as C
from calc import n, r

D_ = M.DATA
P2 = M.PA_POS
vc = {i: C.vchain(i) for i in range(8)}
v2 = vc[P2]; a2 = C.achain(P2)

# ---------------- notation ----------------
def i_(s): return f'<i>{s}</i>'
def q(sym, sub='', sup='', vec=False):
    b = f'<i>{sym}</i>'
    if vec: b = f'<span class="ov">{b}</span>'
    if sub: b += f'<sub>{sub}</sub>'
    if sup: b += f'<sup>{sup}</sup>'
    return b
def fr(a, b): return f'<span class="nf"><span>{a}</span><span>{b}</span></span>'
def L(body, cls=''): return f'<div class="nl {cls}">{body}</div>'
def num(k): return f'<span class="nn">{k})</span>'
def big(t): return f'<b class="nr">{t}</b>'
def sign(cols, mag, dirs, eqno=''):
    """the 'Մեծ. / ուղղ.' table written under a vector equation"""
    head = ''.join(f'<th>{c}</th>' for c in cols)
    return (f'<table class="nsign"><thead><tr><th></th>{head}</tr></thead><tbody>'
            f'<tr><th>Մեծ.</th>{"".join(f"<td>{m}</td>" for m in mag)}</tr>'
            f'<tr><th>ուղղ.</th>{"".join(f"<td>{d}</td>" for d in dirs)}</tr></tbody></table>')

mul = q('μ', 'l'); muv = q('μ', 'v'); mua = q('μ', 'a')
lAB, lBC, lCD, lEF, lED, lDE = (q('l', s) for s in ('AB', 'BC', 'CD', 'EF', 'ED', 'DE'))
w = {k: q('ω', str(k)) for k in range(1, 5)}; e = {k: q('ε', str(k)) for k in range(1, 5)}
MUL = n(M.MU, 5); MUV = n(M.MUV, 5); MUA = n(M.MUA, 4)
s1m = lambda x: n(x, 3)
LCD = n(M.lCD, 3); LEF = n(M.lEF, 2); LBC = n(C.LBC, 4); LAB = n(C.LAB, 4)
DE_CD = f'{n(M.ED, 2)}/{n(M.CD, 2)}'
INV1 = 'վ<sup>−1</sup>'; INV2 = 'վ<sup>−2</sup>'; MS = 'մ/վ'; MS2 = 'մ/վ<sup>2</sup>'
CW = 'ժամ. սլաքի ուղղությամբ'

def page(no, body, side='l'):
    return f'<article class="npage {side}" aria-label="Տետրի էջ {no}"><span class="npno">{no}</span>{body}</article>'

# ---------------- page 10 ----------------
cols = ['H<sub>F</sub>', 'L<sub>1</sub>', 'L<sub>2</sub>', 'l<sub>EF</sub>', 'l<sub>ED</sub>', 'n<sub>1</sub>', 'G<sub>2</sub>', 'G<sub>5</sub>', 'F<sub>re</sub><sup>max</sup>', 'I<sub>S2</sub>']
vals = [D_['HF'], D_['L1'], D_['L2'], D_['lEF'], D_['lED'], D_['n1'], D_['G2'], D_['G5'], int(D_['Fmax']*100), D_['IS2']]
p10 = page(10, f'''
<div class="nbox">Առաջադրանք N 2 <span class="nvar">(տարբերակ {M.VARIANT})</span></div>
<table class="ndata"><thead><tr>{"".join(f"<th><i>{c}</i></th>" for c in cols)}</tr></thead>
<tbody><tr><td colspan="5">·10<sup>−3</sup> մ</td><td>պտ/ր</td><td>Ն</td><td>Ն</td><td>Ն</td><td>·10<sup>−3</sup> կգ·մ²</td></tr>
<tr class="v">{"".join(f"<td>{x}</td>" for x in vals)}</tr></tbody></table>
<ol class="ncond">
<li>{lCD} = 0,9·{lED} = 0,9·{s1m(M.lED)} = {LCD} մ</li>
<li>{q('l','BS<sub>2</sub>')} = 0,5·{lBC}</li>
<li>{q('M','m')} = const</li>
<li>{q('δ')} = {n(C.DELTA,2)}</li>
<li>{q('β')} = 3°÷5°, ընդ. {q('β')} = {n(M.BETA,0)}°</li>
<li>{q('α')} = {n(M.ALPHA,0)}°</li>
</ol>
<hr class="nrule">
<h4 class="nsec">§1. Մեխանիզմի սինթեզ և դիրքերի պլանի կառուցում</h4>
<p>AB կռունկի հավասարաչափ պտույտը BC շարժաթևի, CDE ճոճաթևի և EF շարժաթևի միջոցով վերածվում է F սողնակի վերուվար շարժման։ Իջնելիս սողնակը հաղթահարում է աշխատանքային դիմադրությունը, ապա վերադառնում է վերին դիրքին։</p>
{L(f"{num(1)} {mul} = {fr(q('L','1'), q('L','1')+'*')} = {fr(n(M.L1,2), n(M.L1S,0))} = {big(MUL)} մ/մմ")}
{L(f"{q('H','F')}* = {fr(q('H','F'), mul)} = {fr(n(M.HF,2), MUL)} = {big(n(M.H, 2))} մմ", 'ind')}
{L(f"{q('L','2')}* = {fr(q('L','2'), mul)} = {fr(n(M.L2,2), MUL)} = {big(n(M.L2S,2))} մմ", 'ind')}
''')

# ---------------- page 11 ----------------
p11 = page(11, f'''
{L(f"EF = {fr(lEF, mul)} = {fr(n(M.lEF,2), MUL)} = {big(n(M.EF,2))} մմ", 'ind')}
{L(f"ED = {fr(lED, mul)} = {fr(n(M.lED,2), MUL)} = {big(n(M.ED, 2))} մմ", 'ind')}
{L(f"CD = {fr(lCD, mul)} = {fr(LCD, MUL)} = {big(n(M.CD, 2))} մմ", 'ind')}
{L(f'''{num(2)} <span class="nsys">± <span class="nbr"><span>AB<sub>0</sub> + B<sub>0</sub>C<sub>0</sub> = AC<sub>0</sub></span><span>B<sub>0</sub>′C<sub>0</sub>′ − AB<sub>0</sub>′ = AC<sub>0</sub>′</span></span></span>
   <span class="nsys"><span class="nbr p"><span>AB<sub>0</sub> = AB<sub>0</sub>′</span><span>B<sub>0</sub>C<sub>0</sub> = B<sub>0</sub>′C<sub>0</sub>′</span></span></span>''')}
{L(f'''<span class="nsys">± <span class="nbr"><span>AB + BC = {n(C.AC0)}</span><span>BC − AB = {n(C.AC0P)}</span></span></span>
   <span class="nside">2·BC = {n(C.AC0+C.AC0P)}; BC = {big(n(C.BC,2))} մմ<br>AB = {n(C.AC0)} − {n(C.BC,2)} = {big(n(C.AB,2))} մմ</span>''', 'ind')}
{L(f"{lAB} = AB·{mul} = {n(C.AB,2)}·{MUL} = {big(LAB)} մ", 'ind')}
{L(f"{lBC} = BC·{mul} = {n(C.BC,2)}·{MUL} = {big(LBC)} մ", 'ind')}
<hr class="nrule">
<h4 class="nsec">§2. Արագությունների պլանների կառուցում</h4>
{L(f"{num(1)} {q('V','B')} = {w[1]}·{lAB} = {fr('π·'+q('n','1'), '30')}·{lAB} = {fr('π·'+str(D_['n1']), '30')}·{LAB} = {n(C.W1,2)}·{LAB} = {big(n(C.VB,3))} {MS}")}
{L(f"{q('V','B',vec=True)} ⊥ AB ({w[1]}-ի ուղղությամբ, {CW})", 'ind')}
{L(f"{num(2)} {q('V','C',vec=True)} = {q('V','B',vec=True)} + {q('V','CB',vec=True)} &nbsp;(1)"
   f"<span class='nside'>{q('V','CB',vec=True)} ⊥ BC<br>{q('V','C',vec=True)} ⊥ CD</span>")}
{sign([q('V','C',vec=True), q('V','B',vec=True), q('V','CB',vec=True)], ['−', '+', '−'], ['+ (⊥CD)', '+ (⊥AB)', '+ (⊥BC)'])}
''', 'r')

# ---------------- page 12 ----------------
p12 = page(12, f'''
{L(f"{num(3)} {fr(q('V','C'), lCD)} = {fr(q('V','E'), lDE)}; &nbsp; {fr('(pc)·'+muv, 'CD·'+mul)} = {fr('(pe)·'+muv, 'DE·'+mul)}")}
{L(f"pe = (pc)·{fr('DE','CD')} &nbsp;(3) &nbsp;[մմ], &nbsp; {fr('DE','CD')} = {fr(n(M.ED, 2), n(M.CD, 2))} = 1,111", 'ind')}
{L(f"∠cpe = {q('α')} = {n(M.ALPHA,0)}°, &nbsp; c → p → e ({CW}, ինչպես C → D → E)", 'ind sm')}
{L(f"{num(4)} {q('V','F',vec=True)} = {q('V','E',vec=True)} + {q('V','FE',vec=True)} &nbsp;(4)"
   f"<span class='nside'>{q('V','FE',vec=True)} ⊥ EF<br>{q('V','F',vec=True)} ∥ yy</span>")}
{sign([q('V','F',vec=True), q('V','E',vec=True), q('V','FE',vec=True)], ['−', '+', '−'], ['+ (∥yy)', '+', '+ (⊥EF)'])}
{L(f"{num(5)} bs<sub>2</sub> = cs<sub>2</sub>")}
{L(f"{num(6)} {muv} = {fr(q('V','B'), 'pb')} = {fr(w[1]+'·'+lAB, 'pb')} = {fr(n(C.VB,3), '50')} = {big(MUV)} [{fr('մ·վ<sup>−1</sup>', 'մմ')}]; &nbsp; ընդ. <u>pb = 50 մմ</u>")}
{L(f"{num(7)} Դիրք {P2}")}
{L(f"{q('V','C')} = (pc)·{muv} = {n(v2['pc'])}·{MUV} = {big(n(v2['VC'],3))} [{MS}]", 'ind')}
{L(f"pe = {n(v2['pc'])}·1,111 = {n(v2['pe'])} մմ; &nbsp; {q('V','E')} = (pe)·{muv} = {n(v2['pe'])}·{MUV} = {big(n(v2['VE'],3))} {MS}", 'ind')}
{L(f"{q('V','F')} = (pf)·{muv} = {n(v2['pf'])}·{MUV} = {big(n(v2['VF'],3))} {MS}", 'ind')}
{L(f"{q('V','S<sub>2</sub>')} = (ps<sub>2</sub>)·{muv} = {n(v2['ps2'])}·{MUV} = {big(n(v2['VS2'],3))} {MS}", 'ind')}
{L(f"{q('V','CB')} = (bc)·{muv} = {n(v2['bc'])}·{MUV} = {big(n(v2['VCB'],3))} {MS}", 'ind')}
{L(f"{q('V','FE')} = (ef)·{muv} = {n(v2['ef'])}·{MUV} = {big(n(v2['VFE'],3))} {MS}", 'ind')}
{L(f"{w[2]} = {q('V','CB')}/{lBC} = {n(v2['VCB'],3)}/{LBC} = {big(n(v2['w2'],2))} [{INV1}] {v2['w2s']}", 'ind')}
''')

# ---------------- page 13 ----------------
rows = ''
for i in list(range(8)):
    c = vc[i]
    lab = '0 (8)' if i == 0 else str(i)
    rows += (f'<tr{" class=wk" if i == P2 else ""}><th>{lab}</th>'
             + ''.join(f'<td>{n(c[k],3)}</td>' for k in ('VC', 'VE', 'VF', 'VCB', 'VFE', 'VS2'))
             + ''.join(f'<td>{n(c[k],2)} {c[k+"s"] if c[k+"s"] != "—" else ""}</td>' for k in ('w2', 'w3', 'w4')) + '</tr>')
p13 = page(13, f'''
{L(f"{w[3]} = {fr(q('V','C'), lCD)} = {fr(n(v2['VC'],3), LCD)} = {big(n(v2['w3'],2))} {INV1} {v2['w3s']}", 'ind')}
{L(f"{w[4]} = {fr(q('V','FE'), lEF)} = {fr(n(v2['VFE'],3), LEF)} = {big(n(v2['w4'],2))} {INV1} {v2['w4s']}", 'ind')}
<table class="ntbl"><thead>
<tr><th rowspan="2"><i>i</i></th><th>{q('V','C')}</th><th>{q('V','E')}</th><th>{q('V','F')}</th><th>{q('V','CB')}</th><th>{q('V','FE')}</th><th>{q('V','S<sub>2</sub>')}</th><th>{w[2]}</th><th>{w[3]}</th><th>{w[4]}</th></tr>
<tr><th colspan="6">մ/վ</th><th colspan="3">{INV1}</th></tr></thead><tbody>{rows}</tbody></table>
''', 'r')

# ---------------- insert: step 7 for every position ----------------
def pos_block(i):
    c = vc[i]
    if i == 0:
        return (f'<div class="npos"><h5>Դիրք 0 (8)</h5>'
                f'<p>A, B, C մեկ ուղղի վրա են ⇒ c ≡ p, e ≡ p, f ≡ p</p>'
                f'<p>{q("V","C")} = {q("V","E")} = {q("V","F")} = {q("V","FE")} = 0</p>'
                f'<p>bc = pb = 50 մմ; {q("V","CB")} = 50·{MUV} = {big(n(c["VCB"],3))}</p>'
                f'<p>ps<sub>2</sub> = {n(c["ps2"])}; {q("V","S<sub>2</sub>")} = {big(n(c["VS2"],3))}</p>'
                f'<p>{w[2]} = {n(c["VCB"],3)}/{LBC} = {big(n(c["w2"],2))} {c["w2s"]}; {w[3]} = {w[4]} = 0</p></div>')
    return (f'<div class="npos{" wk" if i == P2 else ""}"><h5>Դիրք {i}</h5>'
            f'<p>pc = {n(c["pc"])} → {q("V","C")} = {big(n(c["VC"],3))}</p>'
            f'<p>pe = {n(c["pc"])}·1,111 = {n(c["pe"])} → {q("V","E")} = {big(n(c["VE"],3))}</p>'
            f'<p>pf = {n(c["pf"])} → {q("V","F")} = {big(n(c["VF"],3))} {c["VFs"]}</p>'
            f'<p>ps<sub>2</sub> = {n(c["ps2"])} → {q("V","S<sub>2</sub>")} = {big(n(c["VS2"],3))}</p>'
            f'<p>bc = {n(c["bc"])} → {q("V","CB")} = {big(n(c["VCB"],3))}</p>'
            f'<p>ef = {n(c["ef"])} → {q("V","FE")} = {big(n(c["VFE"],3))}</p>'
            f'<p>{w[2]} = {n(c["VCB"],3)}/{LBC} = {big(n(c["w2"],2))} {c["w2s"]}</p>'
            f'<p>{w[3]} = {n(c["VC"],3)}/{LCD} = {big(n(c["w3"],2))} {c["w3s"]}</p>'
            f'<p>{w[4]} = {n(c["VFE"],3)}/{LEF} = {big(n(c["w4"],2))} {c["w4s"]}</p></div>')
insert = page('13ա', f'''
{L(f"{num(7)} Բոլոր դիրքերի համար ({muv} = {MUV})")}
<div class="nposg">{"".join(pos_block(i) for i in range(8))}</div>
''', 'l wide')

# ---------------- page 14 ----------------
p14 = page(14, f'''
<h4 class="nsec">§3. Արագացումների պլանի կառուցում</h4>
{L(f"Դիրք {P2}-ի համար")}
{L(f"{num(1)} {q('a','B',vec=True)} = {q('a','B','n',True)} + {q('a','B','t',True)}")}
{L(f"{q('a','B','n')} = {w[1]}<sup>2</sup>·{lAB} = {n(C.W1,2)}<sup>2</sup>·{LAB} = {big(n(C.AB_ACC,2))} {MS2}; &nbsp; {q('a','B','n',True)} (B → A)", 'ind')}
{L(f"{q('a','B','t')} = {e[1]}·{lAB} = {fr('d'+w[1], 'dt')}·{lAB} = 0 &nbsp; (քանի որ {w[1]} = const)", 'ind')}
{L(f"{q('a','B',vec=True)} = {q('a','B','n',True)}", 'ind')}
{L(f"{num(2)} {q('a','C',vec=True)} = {q('a','B',vec=True)} + {q('a','CB','n',True)} + {q('a','CB','t',True)} &nbsp;(1)")}
{sign([q('a','C',vec=True), q('a','B',vec=True), q('a','CB','n',True), q('a','CB','t',True)], ['−', '+', '+', '−'], ['−', 'B→A', 'C→B', '⊥BC'])}
{L(f"{q('a','CB','n')} = {w[2]}<sup>2</sup>·{lBC} = {n(v2['w2'],2)}<sup>2</sup>·{LBC} = {big(n(a2['aCBn'],2))} {MS2}", 'ind')}
{L(f"{q('a','C',vec=True)} = {q('a','D',vec=True)} + {q('a','CD','n',True)} + {q('a','CD','t',True)} &nbsp;(2)")}
{sign([q('a','C',vec=True), q('a','D',vec=True), q('a','CD','n',True), q('a','CD','t',True)], ['−', '0', '+', '−'], ['−', '(−)', 'C→D', '⊥CD'])}
{L(f"{q('a','CD','n')} = {w[3]}<sup>2</sup>·{lCD} = {n(v2['w3'],2)}<sup>2</sup>·{LCD} = {big(n(a2['aCDn'],2))} {MS2}", 'ind')}
''')

# ---------------- page 15 ----------------
p15 = page(15, f'''
{L(f"{q('a','B',vec=True)} + {q('a','CB','n',True)} + {q('a','CB','t',True)} = {q('a','CD','n',True)} + {q('a','CD','t',True)} &nbsp;(3)")}
{L(f"{num(3)} {mua} = {fr(q('a','B'), 'πb')} = {fr(q('a','B','n'), 'πb')} = {fr(n(C.AB_ACC,2), '70')} = {big(MUA)} [{fr('մ·վ<sup>−2</sup>', 'մմ')}]; &nbsp; ընդ. <u>πb = 70 մմ</u>")}
{L(f"bn<sub>2</sub> = {fr(q('a','CB','n'), mua)} = {fr(n(a2['aCBn'],2), MUA)} = {big(n(a2['bn2']))} [մմ]", 'ind')}
{L(f"πn<sub>3</sub> = {fr(q('a','CD','n'), mua)} = {fr(n(a2['aCDn'],2), MUA)} = {big(n(a2['pin3']))} [մմ]", 'ind')}
{L(f"{num(4)} {fr(q('a','C'), lCD)} = {fr(q('a','E'), lDE)}; &nbsp; {fr('πc', 'CD')} = {fr('πe', 'DE')} ⇒")}
{L(f"πe = (πc)·{fr('DE','CD')} = {n(a2['pic'])}·1,111 = {big(n(a2['pie']))} մմ &nbsp;(4)", 'ind')}
{L(f"{num(5)} ∠cπe = {q('α')} = {n(M.ALPHA,0)}° &nbsp; (c → π → e, {CW})")}
{L(f"{num(6)} {q('a','F',vec=True)} = {q('a','E',vec=True)} + {q('a','FE','n',True)} + {q('a','FE','t',True)}")}
{sign([q('a','F',vec=True), q('a','E',vec=True), q('a','FE','n',True), q('a','FE','t',True)], ['−', '+', '+', '−'], ['∥yy', '+', 'F→E', '⊥EF'])}
{L(f"{q('a','FE','n')} = {w[4]}<sup>2</sup>·{lEF} = {n(v2['w4'],2)}<sup>2</sup>·{LEF} = {big(n(a2['aFEn'],2))} {MS2}", 'ind')}
{L(f"en<sub>4</sub> = {fr(q('a','FE','n'), mua)} = {fr(n(a2['aFEn'],2), MUA)} = {big(n(a2['en4']))} [մմ]", 'ind')}
''', 'r')

# ---------------- page 16 ----------------
p16 = page(16, f'''
{L(f"{q('a','C')} = (πc)·{mua} = {n(a2['pic'])}·{MUA} = {big(n(a2['aC'],2))} {MS2}")}
{L(f"{q('a','E')} = (πe)·{mua} = {n(a2['pie'])}·{MUA} = {big(n(a2['aE'],2))} {MS2}")}
{L(f"{q('a','F')} = (πf)·{mua} = {n(a2['pif'])}·{MUA} = {big(n(a2['aF'],2))} {MS2} {a2['aFs']}")}
{L(f"{q('a','CB','t')} = (n<sub>2</sub>c)·{mua} = {n(a2['n2c'])}·{MUA} = {big(n(a2['aCBt'],2))} {MS2}")}
{L(f"{q('a','CD','t')} = (n<sub>3</sub>c)·{mua} = {n(a2['n3c'])}·{MUA} = {big(n(a2['aCDt'],2))} {MS2}")}
{L(f"{q('a','FE','t')} = (n<sub>4</sub>f)·{mua} = {n(a2['n4f'])}·{MUA} = {big(n(a2['aFEt'],2))} {MS2}")}
{L(f"{q('a','S<sub>2</sub>')} = (πs<sub>2</sub>)·{mua} = {n(a2['pis2'])}·{MUA} = {big(n(a2['aS2'],2))} {MS2}", 'opt')}
{L(f"{e[2]} = {fr(q('a','CB','t'), lBC)} = {fr(n(a2['aCBt'],2), LBC)} = {big(n(a2['e2'],1))} {INV2} {a2['e2s']}; &nbsp; {e[3]} = {fr(q('a','CD','t'), lCD)} = {fr(n(a2['aCDt'],2), LCD)} = {big(n(a2['e3'],1))} {INV2}")}
{L(f"{e[4]} = {fr(q('a','FE','t'), lEF)} = {fr(n(a2['aFEt'],2), LEF)} = {big(n(a2['e4'],1))} {INV2} {a2['e4s']}")}
''')

# ---------------- §4: reduced moment (pages 17–18) ----------------
# Pages 17–22 hold only what is written in the copybook; explanations and checks live in the tips of tetr.py.
# Every § starts with its heading and numbers its items 1), 2), … across its pages.
KMT = n(C.KM, 7); W1T = n(C.W1, 2)
def sgn(x, nd=1): return ('+' if x > 0 else '') + n(x, nd)
p17 = page(17, f"""
<h4 class="nsec">§4. Բերված մոմենտի որոշումը և գրաֆիկի կառուցումը</h4>
<p>Բերված մոմենտը մուտքային օղակի վրա գործող պայմանական մոմենտ է։ Դրա ակնթարթային հզորությունը հավասար է արտաքին ուժերի հզորությունների գումարին։</p>
{L(f"{num(1)} {q('M','P')}·{w[1]} = Σ {q('F','i')}·{q('V','i')}·cos {q('α','i')}")}
{L(f"{q('M','P')}<sub>j</sub> = {q('G','2')}·{fr(q('V','S<sub>2</sub>')+'·cos '+q('α','2'), w[1])} + {q('G','5')}·{fr(q('V','F')+'·cos '+q('α','5'), w[1])} − {q('F','r')}·{fr(q('V','F'), w[1])}", 'ind')}
{L(f"{q('G','2')} = {C.G2} Ն; &nbsp;{q('G','5')} = {C.G5} Ն; &nbsp;{w[1]} = {W1T} {INV1}", 'ind')}
{L(f"{q('α','5')} = 0° (j = 1…4); &nbsp;{q('α','5')} = 180° (j = 5…7)", 'ind')}
{L(f"{num(2)} {q('μ','F')} = {fr(q('F','re')+'<sup>max</sup>', q('y','max'))} = {fr(str(int(M.FMAX)), n(C.FRE_MAX_MM,0))} = {big(n(M.MUF,0))} Ն/մմ; &nbsp;{q('F','r')} = {q('y','j')}·{q('μ','F')}")}
{L(f"{num(3)} {q('V','S<sub>2</sub>')}·cos {q('α','2')} = (ps<sub>2</sub>·cos {q('α','2')})·{muv}; &nbsp;{q('V','F')} = (pf)·{muv}")}
{L(f"{fr(muv, w[1])} = {fr(MUV, W1T)} = {big(KMT)} մ/մմ", 'ind')}
{L(f"{q('M','P')}<sub>j</sub> = {KMT}·[{C.G2}·(ps<sub>2</sub>cos {q('α','2')}) ± {C.G5}·(pf) − {q('F','r')}·(pf)]", 'ind')}
""", 'r')

m2 = C.MP[2]
mrows = ''.join(
    f'<tr{" class=wk" if j == 2 else ""}><th>{j}</th><td>{sgn(x["ys2"])}</td><td>{n(x["pf"])}</td><td>{x["a5"]}°</td>'
    f'<td>{n(x["yF"])}</td><td>{n(x["Fr"],0)}</td><td>{n(x["M"])}</td><td>{n(x["Mmm"])}</td></tr>' for j, x in enumerate(C.MP))
p18 = page(18, f"""
{L(f"{num(4)} {q('M','P')}<sub>2</sub> = {KMT}·[{C.G2}·({n(m2['ys2'])}) + {C.G5}·{n(m2['pf'])} − {n(m2['Fr'],0)}·{n(m2['pf'])}] = {big(n(m2['M']))} Ն·մ")}
<table class="ntbl"><thead>
<tr><th><i>j</i></th><th>ps<sub>2</sub>cos {q('α','2')}</th><th>pf</th><th>{q('α','5')}</th><th>{q('y','j')}</th><th>{q('F','r')}</th><th>{q('M','P')}<sub>j</sub></th><th>({q('M','P')})<sub>j</sub><sup>գծ</sup></th></tr>
<tr><th></th><th>մմ</th><th>մմ</th><th></th><th>մմ</th><th>Ն</th><th>Ն·մ</th><th>մմ</th></tr></thead><tbody>{mrows}</tbody></table>
{L(f"{num(5)} {q('μ','M')} = {fr('|'+q('M','P')+'|<sub>max</sub>', '80 մմ')} = {fr(n(C.MP_MAX), '80')} = {big(n(C.MU_M,2))} Ն·մ/մմ")}
{L(f"{q('μ','φ')} = {fr('2π', '160 մմ')} = {fr('2·3,14', '160')} = {big(n(C.MU_PHI,3))} ռադ/մմ", 'ind')}
{L(f"{num(6)} ({q('M','P')})<sub>j</sub><sup>գծ</sup> = {fr(q('M','P')+'<sub>j</sub>', q('μ','M'))}")}
""")

moment_steps = []
for j, row in enumerate(C.MP[:8]):
    weight_sign = '−' if row['a5'] == 180 else '+'
    operands = (f"{C.G2}·({n(row['ys2'])}) {weight_sign} {C.G5}·{n(row['pf'])}"
                f" − {n(row['Fr'],0)}·{n(row['pf'])}")
    moment_steps.append(f"<tr><th>{j}</th><td>{KMT}·[{operands}]</td><td>{n(row['M'])}</td></tr>")
p18a = page('18ա', f"""
<h4 class="nsec">§4. Բերված մոմենտի թվային հաշվարկն ամեն դիրքում</h4>
<p>Յուրաքանչյուր տողում գումարում ենք BC շարժաթևի և F սողնակի կշիռների անդամներն ու հանում դիմադրության ուժի անդամը։ Սողնակի կշռի նշանը կախված է շարժման ուղղությունից։</p>
<table class="ntbl"><thead><tr><th>Դիրք</th><th>Հատվածների (մմ) և ուժերի (Ն) տեղադրում</th><th>M<sub>P</sub>, Ն·մ</th></tr></thead><tbody>{''.join(moment_steps)}</tbody></table>
{L(f"8-րդ դիրքում մեխանիզմը վերադարձել է սկզբնական դիրքին․ M<sub>P8</sub> = M<sub>P0</sub> = {n(C.MP[8]['M'])} Ն·մ։")}
""")

# ---------------- §5 (methodology 1.8–1.9): work graphs and kinetic-energy increment (pages 19–20) ----------------
OPT = str(C.OP); KOP = n(20/C.OP, 2)
ar_lines = ''.join(
    L(f"{q('y', str(k+1)+'′')} = {n(C.AR[k])} + ({n(C.YMID[k])})·{KOP} = {big(n(C.AR[k+1]))} մմ", 'ind')
    for k in range(8))
ymid_line = '; &nbsp;'.join(f"{q('y', str(k+1), 'մ')} = {n(C.YMID[k])}" for k in range(8))
p19 = page(19, f"""
<h4 class="nsec">§5. Աշխատանքների և կինետիկ էներգիայի աճի գրաֆիկները</h4>
{L(f"{num(1)} OP = {C.OP} մմ; &nbsp;{q('μ','A')} = {q('μ','M')}·{q('μ','φ')}·OP = {n(C.MU_M,2)}·{n(C.MU_PHI,3)}·{C.OP} = {big(n(C.MU_A,2))} Ջ/մմ")}
{L(f"{num(2)} {ymid_line} &nbsp;մմ")}
{L(f"{num(3)} {q('y','j′')} = {q('y','(j−1)′')} + {q('y','j','մ')}·{fr('20', 'OP')} = {q('y','(j−1)′')} + {q('y','j','մ')}·{KOP}")}
{ar_lines}
""", 'r')

drows = ''.join(
    f'<tr{" class=wk" if j in (C.J_MAX, C.J_MIN) else ""}><th>{j}</th><td>{n(C.AM[j])}</td><td>{n(C.AR[j])}</td><td>{n(C.AM[j])} + ({n(C.AR[j])}) = {n(C.DE[j])}</td><td>{n(C.DE[j])}·{n(C.MU_A,2)} ≈ {n(C.DE[j]*C.MU_A)}</td></tr>' for j in range(9))
p20 = page(20, f"""
{L(f"{num(4)} {q('y','j','Am')} = |{q('y','8′')}|·{fr('j', '8')}; &nbsp;|{q('y','8′')}| = {big(n(-C.AR[8]))} մմ")}
{L(f"{num(5)} {q('y','j','ΔE')} = {q('y','j','Am')} + {q('y','j′')}; &nbsp;ΔE<sub>j</sub> = {q('y','j','ΔE')}·{q('μ','A')}")}
<table class="ntbl"><thead>
<tr><th><i>j</i></th><th>{q('y','j','Am')}</th><th>{q('y','j′')}</th><th>{q('y','j','ΔE')}</th><th>ΔE<sub>j</sub></th></tr>
<tr><th></th><th>մմ</th><th>մմ</th><th>մմ</th><th>Ջ</th></tr></thead><tbody>{drows}</tbody></table>
{L(f"{num(6)} A = |{q('y','8′')}|·{q('μ','A')} = {n(-C.AR[8])}·{n(C.MU_A,2)} = {big(n(C.A_CYCLE,0))} Ջ")}
{L(f"{num(7)} {q('M','m')} = {q('y','Mm')}·{q('μ','M')} = {n(C.YMM)}·{n(C.MU_M,2)} = {big(n(C.M_M))} Ն·մ")}
{L(f"{num(8)} ΔE<sub>max</sub> − ΔE<sub>min</sub> = {n(C.DE_MAX*C.MU_A)} − ({n(C.DE_MIN*C.MU_A)}) = {big(n(C.DE_RANGE))} Ջ")}
""")

# ---------------- §6 (methodology 1.10): reduced moment of inertia (pages 21–22) ----------------
j2 = C.IP[2]
ip_line = lambda x: f"{n(C.M2,2)}·{n(x['a'],5)} + {n(C.IS2,2)}·{n(x['b'],5)} + {n(C.M5,2)}·{n(x['f'],5)}"
p21 = page(21, f"""
<h4 class="nsec">§6. Բերված իներցիայի մոմենտի որոշումը և գրաֆիկի կառուցումը</h4>
<p>Բերված իներցիայի մոմենտը որոշում ենք կինետիկ էներգիաների հավասարությունից։ BC շարժաթևի համար հաշվի ենք առնում S₂-ի համընթաց շարժումն ու պտույտը S₂-ի շուրջ, իսկ F սողնակի համար՝ նրա համընթաց շարժումը։</p>
{L(f"{num(1)} {q('I','P')}·{fr(w[1]+'<sup>2</sup>', '2')} = {q('m','2')}·{fr(q('V','S<sub>2</sub>')+'<sup>2</sup>', '2')} + {q('I','S<sub>2</sub>')}·{fr(w[2]+'<sup>2</sup>', '2')} + {q('m','5')}·{fr(q('V','F')+'<sup>2</sup>', '2')}")}
{L(f"{q('I','P')} = {q('m','2')}·({fr(q('V','S<sub>2</sub>'), w[1])})<sup>2</sup> + {q('I','S<sub>2</sub>')}·({fr(w[2], w[1])})<sup>2</sup> + {q('m','5')}·({fr(q('V','F'), w[1])})<sup>2</sup>", 'ind')}
{L(f"{num(2)} {q('m','2')} = {fr(q('G','2'), 'g')} = {fr(str(C.G2), str(C.G_ACC))} = {big(n(C.M2,2))} կգ; &nbsp;{q('m','5')} = {fr(q('G','5'), 'g')} = {fr(str(C.G5), str(C.G_ACC))} = {big(n(C.M5,2))} կգ")}
{L(f"{q('I','S<sub>2</sub>')} = {D_['IS2']}·10<sup>−3</sup> = {big(n(C.IS2,2))} կգ·մ<sup>2</sup>; &nbsp;{w[1]} = {W1T} {INV1}", 'ind')}
{L(f"{num(3)} Դիրք 2. {q('V','S<sub>2</sub>')} = {n(j2['VS2'],3)} {MS}; &nbsp;{w[2]} = {n(j2['w2'],2)} {INV1}; &nbsp;{q('V','F')} = {n(j2['VF'],3)} {MS}")}
{L(f"({fr(q('V','S<sub>2</sub>'), w[1])})<sup>2</sup> = ({fr(n(j2['VS2'],3), W1T)})<sup>2</sup> = {n(j2['a'],5)}; &nbsp;({fr(w[2], w[1])})<sup>2</sup> = ({fr(n(j2['w2'],2), W1T)})<sup>2</sup> = {n(j2['b'],5)}; &nbsp;({fr(q('V','F'), w[1])})<sup>2</sup> = ({fr(n(j2['VF'],3), W1T)})<sup>2</sup> = {n(j2['f'],5)}", 'ind')}
{L(f"{q('I','P')}<sub>2</sub> = {ip_line(j2)} = {n(j2['t2'],6)} + {n(j2['tw'],6)} + {n(j2['t5'],6)} = {big(n(j2['I'],5))} կգ·մ<sup>2</sup>", 'ind')}
""", 'r')

irows = ''.join(
    f'<tr{" class=wk" if j == C.J_IMAX else ""}><th>{j}</th><td>{n(x["a"],5)}</td><td>{n(x["b"],5)}</td><td>{n(x["f"],5)}</td><td>{n(x["I"],5)}</td><td>{n(x["Imm"])}</td></tr>' for j, x in enumerate(C.IP))
p22 = page(22, f"""
<table class="ntbl"><thead>
<tr><th><i>j</i></th><th>({fr(q('V','S<sub>2</sub>'), w[1])})<sup>2</sup></th><th>({fr(w[2], w[1])})<sup>2</sup></th><th>({fr(q('V','F'), w[1])})<sup>2</sup></th><th>({q('I','P')})<sub>j</sub></th><th>({q('I','P')})<sub>j</sub><sup>գծ</sup></th></tr>
<tr><th></th><th>մ<sup>2</sup></th><th>—</th><th>մ<sup>2</sup></th><th>կգ·մ<sup>2</sup></th><th>մմ</th></tr></thead><tbody>{irows}</tbody></table>
{L(f"{num(4)} {q('μ','I')} = {fr(q('I','P')+'<sub>max</sub>', '80 մմ')} = {fr(n(C.IP_MAX,5), '80')} = {big(n(C.MU_I*1e4,3))}·10<sup>−4</sup> կգ·մ<sup>2</sup>/մմ")}
{L(f"{q('μ','φ')} = {fr('2π', '160 մմ')} = {big(n(C.MU_PHI,3))} ռադ/մմ", 'ind')}
{L(f"{num(5)} ({q('I','P')})<sub>j</sub><sup>գծ</sup> = {fr(q('I','P')+'<sub>j</sub>', q('μ','I'))}")}
""")

inertia_steps = []
for j, row in enumerate(C.IP[:8]):
    values = (f"{n(C.M2,2)}·({n(row['VS2'],3)}/{W1T})² + "
              f"{n(C.IS2,2)}·({n(row['w2'],2)}/{W1T})² + "
              f"{n(C.M5,2)}·({n(row['VF'],3)}/{W1T})²")
    inertia_steps.append(
        f"<tr><th>{j}</th><td>{values}<br>{ip_line(row)}</td><td>{n(row['I'],5)}</td></tr>"
    )
p22a = page('22ա', f"""
<h4 class="nsec">§6. Բերված իներցիայի մոմենտի թվային հաշվարկն ամեն դիրքում</h4>
<p>Առաջին տողում տեղադրում ենք արագությունները։ Երկրորդում հարաբերությունների քառակուսիները կլորացված են մինչև հինգ տասնորդական նիշ՝ էջ 22-ի աղյուսակի համաձայն։</p>
<table class="ntbl"><thead><tr><th>Դիրք</th><th>Երեք անդամների գումար</th><th>I<sub>P</sub>, կգ·մ²</th></tr></thead><tbody>{''.join(inertia_steps)}</tbody></table>
{L(f"I<sub>P8</sub> = I<sub>P0</sub> = {n(C.IP[8]['I'],5)} կգ·մ²։")}
""")

# ---------------- §§7–8 (methodology 1.11–1.12), pages 23–26 ----------------
em_rows = ''.join(
    f'<tr><th>{x["j"]}</th><td>{n(x["I"],5)}</td><td>{n(x["DEjoule"],2)}</td>'
    f'<td>{n(x["Imm"])}</td><td>{n(x["DEmm"])}</td></tr>' for x in C.EM_ROWS)
p23 = page(23, f"""
<h4 class="nsec">§7. Էներգիա–զանգված դիագրամի կառուցումը</h4>
{L(f"{num(1)} {q('ΔT')} = {q('ΔE')}; &nbsp;{q('μ','ΔT')} = {q('μ','A')} = {big(n(C.MU_A,2))} Ջ/մմ")}
{L(f"{q('μ','I')} = {big(n(C.MU_I,7))} կգ·մ<sup>2</sup>/մմ", 'ind')}
{L(f"{num(2)} ({q('I','P')}({q('φ')}), {q('ΔT')}({q('φ')})) → {q('ΔT')}({q('I','P')})")}
<table class="ntbl"><thead><tr><th>j</th><th>I<sub>P</sub>, կգ·մ²</th><th>ΔT, Ջ</th><th>x = I<sub>P</sub>/μ<sub>I</sub>, մմ</th><th>y = ΔT/μ<sub>ΔT</sub>, մմ</th></tr></thead><tbody>{em_rows}</tbody></table>
{L('Յուրաքանչյուր տողը նույն դիրքի մեկ զույգ է. x-ը՝ իներցիայից, y-ը՝ էներգիայից։')}
{L('Կետերի միացման կարգը՝ 0 → 1 → 2 → 3 → 4 → 5 → 6 → 7 → 8 ≡ 0։')}
""", 'r')

em2 = C.EM_ROWS[2]
p24 = page(24, f"""
<h4 class="nsec">§7-ի շարունակություն. φ-ի գրաֆիկական արտաքսումը</h4>
{L(f"{num(3)} Դիագրամի {q('I','P')} առանցքը շարունակում է ΔT(φ)-ի φ առանցքը, իսկ ΔT առանցքը՝ I<sub>P</sub>(φ)-ի φ առանցքը։")}
{L('Նույն j-ի I<sub>P</sub>(φ) կետից տանում ենք ուղղաձիգ, իսկ ΔT(φ) կետից՝ հորիզոնական։ Դրանց հատումը էներգիա–զանգված դիագրամի j կետն է։')}
{L(f"{num(4)} Դիրք 2-ի համար՝ {q('I','P2')} = {n(em2['I'],5)} կգ·մ², {q('ΔT','2')} = {n(em2['DEjoule'],2)} Ջ։")}
{L(f"x<sub>2</sub> = {fr(n(em2['I'],5),n(C.MU_I,7))} ≈ {big(n(em2['Imm']))} մմ", 'ind')}
{L(f"y<sub>2</sub> = {fr(n(em2['DEjoule'],2),n(C.MU_A,2))} = {big(n(em2['DEmm']))} մմ", 'ind')}
{L(f"Ուստի 2 կետը դնում ենք դիագրամի սկզբից աջ՝ {n(em2['Imm'])} մմ, ներքև՝ {n(abs(em2['DEmm']))} մմ։ Նույնը կատարում ենք մյուս դիրքերում։")}
{L(f"{num(5)} Կետերը միացնում ենք հարթ <b>փակ կորով</b>՝ պահելով դիրքերի հերթականությունը։")}
{L('Ստուգում՝ I<sub>P0</sub> = I<sub>P8</sub>, ΔT<sub>0</sub> = ΔT<sub>8</sub> = 0, հետևաբար 0 և 8 կետերը համընկնում են։')}
{L('Կետերը ըստ I<sub>P</sub>-ի աճի չենք դասավորում. կորը կարող է նույն իներցիայի համար ունենալ էներգիայի տարբեր արժեքներ։')}
""")

p25 = page(25, f"""
<h4 class="nsec">§8. Թափանիվի իներցիայի մոմենտի որոշումը</h4>
{L(f"{num(1)} Տրված է՝ {q('δ')} = {n(C.DELTA,2)}, &nbsp;{w[1]} = {W1T} {INV1}։")}
{L(f"{num(2)} Մեթոդականի 1.12 գրառմամբ՝")}
{L(f"tan {q('ψ','max')} = {fr(q('μ','I'),q('μ','ΔT'))}·{w[1]}<sup>2</sup>·(1+{q('δ')})", 'ind')}
{L(f"= {fr(n(C.MU_I,7),n(C.MU_A,2))}·{W1T}<sup>2</sup>·(1+{n(C.DELTA,2)}) ≈ {big(n(C.TAN_PSI_MAX,6))}", 'ind')}
{L(f"{q('ψ','max')} = arctan({n(C.TAN_PSI_MAX,6)}) ≈ {big(n(C.PSI_MAX,3))}°", 'ind')}
{L(f"tan {q('ψ','min')} = {fr(q('μ','I'),q('μ','ΔT'))}·{w[1]}<sup>2</sup>·(1−{q('δ')})", 'ind')}
{L(f"= {fr(n(C.MU_I,7),n(C.MU_A,2))}·{W1T}<sup>2</sup>·(1−{n(C.DELTA,2)}) ≈ {big(n(C.TAN_PSI_MIN,6))}", 'ind')}
{L(f"{q('ψ','min')} = arctan({n(C.TAN_PSI_MIN,6)}) ≈ {big(n(C.PSI_MIN,3))}°", 'ind')}
{L('Մեծ թեքությամբ ուղիղը կորին շոշափում է վերևից, փոքր թեքությամբը՝ ներքևից։ Երկուսն էլ չափվում են I<sub>P</sub> հորիզոնական առանցքից։')}
{L(f"Օժանդակ 100 մմ հորիզոնականի համար բարձրացումները՝ {n(100*C.TAN_PSI_MAX,2)} մմ և {n(100*C.TAN_PSI_MIN,2)} մմ։ Ստացված ուղղություններին զուգահեռները երկու քանոնով տեղափոխում ենք մինչև առաջին հպումը։")}
""", 'r')

ta, tb = C.TANGENT_MAX, C.TANGENT_MIN
p26 = page(26, f"""
<h4 class="nsec">§8-ի շարունակություն. շոշափողներից մինչև արդյունք</h4>
{L(f"{num(3)} Տանում ենք ψ<sub>max</sub> թեքությամբ վերին և ψ<sub>min</sub> թեքությամբ ստորին շոշափողները։ ΔT ուղղաձիգ առանցքի հետ հատումները՝ a և b։")}
{L(f"y_a ≈ {n(ta['intercept_mm'],3)} մմ, &nbsp;y_b ≈ {n(tb['intercept_mm'],3)} մմ։")}
{L(f"{num(4)} ab = y_a-y_b = {n(ta['intercept_mm'],3)}−({n(tb['intercept_mm'],3)}) ≈ {big(n(C.AB_MM,3))} մմ։")}
{L(f"{num(5)} {q('I','թ')} = {fr('ab·'+q('μ','ΔT'),q('δ')+'·'+w[1]+'<sup>2</sup>')}")}
{L(f"= {fr(n(C.AB_MM,3)+'·'+n(C.MU_A,2),n(C.DELTA,2)+'·'+W1T+'<sup>2</sup>')} ≈ {big(n(C.I_FLYWHEEL,2))} կգ·մ<sup>2</sup>", 'ind')}
{L('ab-ն ուղղաձիգ հեռավորությունն է շոշափողների առանցքային հատումների միջև. այն կորի առավելագույն և նվազագույն օրդինատների պարզ տարբերությունը չէ։')}
{L('Կառուցման ստուգում՝ ամբողջ փակ կորը գտնվում է երկու շոշափողների միջև, ψ<sub>max</sub> &gt; ψ<sub>min</sub>, ab &gt; 0։')}
{L(f"<b>Արդյունք.</b> թափանիվի անհրաժեշտ իներցիայի մոմենտը՝ {big(n(C.I_FLYWHEEL,2))} կգ·մ<sup>2</sup>։")}
{L('Թափանիվը տեղադրվում է մուտքային լիսեռի վրա։ Արագանալիս կուտակում է կինետիկ էներգիա, դանդաղելիս վերադարձնում այն՝ սահմանափակելով արագության տատանումները։ Այս իներցիայի որոշմամբ ավարտվում է կրճատված հաշվարկը։')}
""")

SECTION = f'''
<section class="wide-sec sec" id="copybook">
  <div class="wrap">
    <h2>Տետրը (էջ 10–26)</h2>
    <div class="prose">
      <p>Ձեր տետրի էջերը՝ լրացված այս տարբերակի թվերով։ Կառուցվածքը, համարակալումը և նշանակումները նույնն են, ինչ լուսանկարներում. «…»-ի տեղում թվերն են։ Թավով գրվածը վերջնական արդյունքն է։ <b>13ա</b> ներդիրը ցույց է տալիս 7-րդ կետը բոլոր 8 դիրքերի համար. էջ 13-ի աղյուսակը լրացվում է դրանից։</p>
      <p class="note">Հատվածները (pc, bc, pf, …) չափված են A3 թերթի պլաններից. ձեր չափումները կարող են տարբերվել ±0,5 մմ-ով, դա նորմալ է. այդ դեպքում արագությունը վերահաշվեք նույն բանաձևով։ pe-ն և πe-ն չեն չափվում, հաշվվում են (3) և (4) բանաձևերով։</p>
    </div>
  </div>
  <div class="nbook">{p10}{p11}{p12}{p13}{insert}{p14}{p15}{p16}{p17}{p18}{p18a}{p19}{p20}{p21}{p22}{p22a}{p23}{p24}{p25}{p26}</div>
</section>'''

SECTION = SECTION.replace('↻', '<span class="rot">↻</span>').replace('↺', '<span class="rot">↺</span>')

CSS = r'''
.nbook{max-width:1240px;margin:22px auto 0;padding-inline:20px;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,540px),1fr));gap:22px;align-items:start}
.npage{position:relative;background-color:#FBFAF3;background-image:linear-gradient(#C9CCE6 1px,transparent 1px),linear-gradient(90deg,#C9CCE6 1px,transparent 1px);background-size:20px 20px;background-position:-1px -1px;
  color:#22388A;font-family:var(--f-math);font-size:17px;line-height:1.5;padding:46px 30px 34px 62px;box-shadow:0 1px 2px rgba(0,0,0,.12),0 6px 18px rgba(0,0,0,.08);border-radius:2px 6px 6px 2px;min-height:560px;overflow-x:auto}
.npage::before{content:"";position:absolute;top:0;bottom:0;left:46px;width:1.5px;background:#E07B7B}
.npage.r{padding:46px 62px 34px 30px;border-radius:6px 2px 2px 6px}
.npage.r::before{left:auto;right:46px}
.npage.wide{grid-column:1/-1}
.npno{position:absolute;top:12px;left:12px;width:30px;height:30px;border:1.5px solid currentColor;border-radius:50%;display:grid;place-items:center;font-size:13px;font-weight:600}
.npage.r .npno{left:auto;right:12px}
.npage sub,.npage sup{font-size:.68em}
.nbox{border:1.5px solid currentColor;padding:4px 14px;text-align:center;font-family:var(--f-sans);font-size:1.15rem;margin:0 auto 12px;width:max-content;max-width:100%}
.nvar{font-size:.8rem;opacity:.75}
.ndata{border-collapse:collapse;margin:0 0 12px;font-size:.92rem;background:rgba(251,250,243,.7)}
.ndata th,.ndata td{border:1.3px solid currentColor;padding:2px 7px;text-align:center;font-weight:400;white-space:nowrap}
.ndata tr.v td{font-weight:600}
.ncond{margin:0 0 6px;padding-left:1.6em;display:grid;gap:1px}
.nrule{border:0;border-top:1.3px solid currentColor;margin:12px -10px}
.nsec{font-family:var(--f-sans);font-size:1.02rem;font-weight:600;text-align:center;margin:4px 0 10px;color:#22388A}
.nl{padding:4px 0;min-height:40px;line-height:2.05}.nl::after{content:"";display:block;clear:both}
.nl.ind{padding-left:1.6em}
.nl.sm{font-size:.9rem;min-height:30px}
.nl.opt{opacity:.8}
.nn{display:inline-block;min-width:1.6em;font-weight:600}
.nr{font-weight:700;color:#14246B;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}
.nf{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;line-height:1.2;margin:0 .1em}
.nf>span{padding:0 .2em}.nf>span:last-child{border-top:1.2px solid currentColor}
.ov{text-decoration:overline;text-decoration-thickness:1.2px}
.nsys{display:inline-flex;align-items:center;gap:4px;vertical-align:middle;margin-right:10px}
.nbr{display:inline-flex;flex-direction:column;border-left:1.5px solid currentColor;border-radius:8px 0 0 8px;padding-left:.45em;line-height:1.4}
.nbr.p{border-right:1.5px solid currentColor;border-radius:8px;padding-right:.45em}
.nside{float:right;margin-left:14px;font-size:.95rem;line-height:1.45;text-align:left}
.nsign{border-collapse:collapse;margin:2px 0 8px 1.6em;font-size:.92rem}
.nsign th,.nsign td{border:1.3px solid currentColor;padding:1px 12px;text-align:center;font-weight:400;white-space:nowrap}
.nsign thead th:first-child{border-top-color:transparent;border-left-color:transparent}
.nsign tbody th{font-family:var(--f-sans);font-size:.8rem}
.ncap{font-family:var(--f-sans);font-size:.85rem;margin:8px 0 2px}
.ntext{font-family:var(--f-sans);font-size:.95rem;margin:0 0 6px}
.rot{font-family:system-ui,-apple-system,"Segoe UI Symbol",sans-serif;font-size:.95em}
.nnote{font-family:var(--f-sans);font-size:.8rem;margin:10px 0 0;opacity:.85}
.ntbl{border-collapse:collapse;margin:14px 0 0;font-size:.9rem;background:rgba(251,250,243,.7)}
.ntbl th,.ntbl td{border:1.3px solid currentColor;padding:3px 8px;text-align:center;white-space:nowrap;font-weight:400}
.ntbl tbody th{font-weight:600}
.ntbl tr.wk td,.ntbl tr.wk th{background:rgba(243,222,91,.35);font-weight:700}
.nposg{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:4px 22px}
.npos{padding:4px 0 8px}
.npos h5{font-family:var(--f-sans);font-size:.92rem;margin:0 0 2px;font-weight:650}
.npos p{margin:0;font-size:.95rem;line-height:1.55}
.npos.wk h5{background:rgba(243,222,91,.45);display:inline-block;padding:0 6px}
@media (max-width:600px){.npage,.npage.r{padding:44px 14px 24px 40px;font-size:15px}.npage::before{left:30px}.npage.r::before{left:30px;right:auto}.npage.r .npno{left:6px;right:auto}.npno{left:6px}.nside{float:none;display:block;margin:2px 0 0 1.6em}}
'''
