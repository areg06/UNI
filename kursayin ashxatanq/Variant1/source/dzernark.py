"""Build the study and oral-defense tab from the same model as the four drawings.
Run python3 source/dzernark.py. No network access or third-party packages needed.
"""
from pathlib import Path
import json

import calc as C
import model as M
from dzernark_text import chapters
from dzernark_speech import brief,full

HERE = Path(__file__).resolve().parent
# Report pages, notebook pages, sheet number, film, matching manual references.
sources = [
    ('3–4','10',1,'mechanism',''),
    ('4–5','10–11',1,'mechanism',''),
    ('5','11',1,'mechanism',''),
    ('6–10','11–13ա',2,'velocity',''),
    ('11–12','14–16',1,'acceleration',''),
    ('13','17',1,'moment',''),
    ('13–16','17–18',3,'moment','1.7 · էջ 35–38'),
    ('17','19',3,'energy','1.8'),
    ('18','20',3,'energy','1.9'),
    ('19–21','21–22',4,'inertia','1.10 · աղյուսակ 4, նկ. 14'),
    ('22','23–24',4,'flywheel','1.11 · էջ 45, նկ. 15'),
    ('22','25–26',4,'flywheel','1.12 · էջ 46–47, նկ. 16')
]


def points(q):
    return {k:[round(t,4) for t in v] for k,v in q.items() if isinstance(v,tuple)}


def data():
    assert len(sources)==len(chapters)
    for ch,(report,page,sheet,film,ref) in zip(chapters,sources):
        ch.update(report=report,page=page,sheet=sheet,film=film,ref=ref)
    pos=[]
    for j in range(9):
        i=j%8
        m=C.MP[j]
        pos.append(dict(pos=points(M.POS[i]),s=C.r(M.POS[i]['sF']*M.MU*1000,2),
                        v=C.vchain(i),f=m['Fr'],moment=m['M'],load=m['tr'],
                        ip=C.IP[j]['I'],x=C.IP[j]['Imm'],y=C.DE[j],
                        work=C.AR[j],drive=C.AM[j],de=C.EM_ROWS[j]['DEjoule']))
    # Interpolate the diagram in crank-angle order, as on the actual sheets.
    curves={}
    for key in ['moment','work','ip','de']:
        values=[p[key] for p in pos]
        derivatives=M._pchip_slopes(range(9),values)
        curves[key]=[[round(j+1/3,4),round(values[j]+derivatives[j]/3,6),
                      round(j+2/3,4),round(values[j+1]-derivatives[j+1]/3,6),
                      j+1,values[j+1]] for j in range(8)]
    rollers=json.loads((HERE.parent/'video'/'cargo-rollers.json').read_text())
    # The small-screen reader uses the final film's exact cue times, also offline.
    vtt=(HERE.parent/'video'/'cargo-rollers.hy.vtt').read_text()
    rollers['cues']=[]
    for cue in vtt.strip().split('\n\n')[1:]:
        stamp,*lines=cue.splitlines()
        h,m,sec=stamp.split(' --> ')[0].split(':')
        rollers['cues'].append([int(h)*3600+int(m)*60+float(sec),' '.join(lines)])
    return dict(rollers=rollers,chapters=chapters,brief=brief,speech=full,pos=pos,curves=curves,acc=points(M.aplan(2)),vel=points(M.vplan(2)),
                D=M.D,A=M.A,bottom=points(M.position(M.TH0P,M.POS[4]['C'])),
                force=[[i/2,round(M.FMAX*M.fre_shape(i/140),2)] for i in range(141)],
                loop=[s['bezier'] for s in C.FLYWHEEL['segments']],
                supports=[C.TANGENT_MAX,C.TANGENT_MIN])


if __name__=='__main__':
    layout=(HERE/'dzernark_layout.html').read_text()
    payload=json.dumps(data(),ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    assert layout.count('@@GUIDE@@')==1
    (HERE.parent/'dzernark.html').write_text(layout.replace('@@GUIDE@@',payload))
    print(len(chapters),sum(len(ch['terms']) for ch in chapters))
