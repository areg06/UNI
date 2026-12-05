"""Generate the Armenian, source-linked video study platform from lesson manifests."""
from __future__ import annotations
from html import escape as e
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent

def timecode(t):
    n=int(t);return f'{n//3600}:{n//60%60:02}:{n%60:02}' if n>=3600 else f'{n//60}:{n%60:02}'

def page_ranges(numbers):
    runs=[]
    for n in sorted(set(numbers)):
        if runs and n==runs[-1][-1]+1:runs[-1].append(n)
        else:runs.append([n])
    return ', '.join(str(r[0]) if len(r)==1 else f'{r[0]}–{r[-1]}' for r in runs)

def main():
    labs=[json.loads((ROOT/'video'/f'lab{n}.json').read_text()) for n in range(6,11)]
    sections=[];nav=[]
    for lab in labs:
        n=lab['number'];duration=lab['duration'];questions=lab['questions'];scenes=lab['scenes']
        movie=ROOT/'video'/f'lab{n}.mp4';size=movie.stat().st_size/1e6 if movie.exists() else 0
        nav.append(f'<a class="lab-choice" href="#lab{n}" data-lab="{n}"><span class="lab-number">{n:02}</span><span><b>{e(lab["short_title"])}</b><small>{timecode(duration)} · {len(questions)} հարց</small></span><span class="choice-arrow" aria-hidden="true">↗</span></a>')
        formulas=''.join(f'<div class="formula-row"><code>{e(f["expression"])}</code><p>{e(f["meaning"])}</p></div>' for f in lab['formulas'])
        measurements=''.join(f'<li>{e(x)}</li>' for x in lab['measurements'])
        procedure=''.join(f'<li>{e(x)}</li>' for x in lab['procedure'])
        example=''.join(f'<p><b>{title}</b> {e(lab["example"][key])}</p>' for key,title in [('given','Տրված է․'),('calculation','Հաշվարկ․'),('result','Արդյունք․'),('caution','Ուշադրություն․')])
        question_audio = lab['question_audio']
        audio_path = 'video/' + e(question_audio['file'], quote=True)
        qhtml = []
        for i, (q, start) in enumerate(zip(questions, question_audio['starts'], strict=True), 1):
            qhtml.append(f'<details class="question" id="lab{n}-q{i}"><summary><span class="question-number">{i:02}</span><span>{e(q["q"])}</span><span class="question-plus" aria-hidden="true">+</span></summary><div class="answer"><p>{e(q["a"])}</p><button type="button" class="seek-link" data-seek="{start:.3f}" data-player="{n}" data-audio aria-controls="audio-{n}">Լսել այս հարցից <span aria-hidden="true">↗</span></button></div></details>')
        chapters = ''.join(
            f'<li><button type="button" data-seek="{s["start"]:.3f}" data-player="{n}">'
            f'<time>{timecode(s["start"])}</time><span>{e(s["title"])}</span></button>'
            f'<a href="daser/laborator_ydhanur.pdf#page={s["pdf_page"]}" target="_blank" rel="noopener">'
            f'{e(s["source"])} <span aria-hidden="true">↗</span></a></li>'
            for s in scenes
        )
        transcript=''.join(f'<section><h4><button type="button" data-seek="{s["start"]:.3f}" data-player="{n}"><time>{timecode(s["start"])}</time> {e(s["title"])}</button></h4><p>{e(s["speech"])}</p></section>' for s in scenes)
        notes=''.join(f'<li>{e(note)}</li>' for note in lab.get('source_notes',[]))
        refs=''.join(f'<li><a href="{e(r["url"],quote=True)}" target="_blank" rel="noreferrer">{e(r["title"])}</a></li>' for r in lab.get('references',[]))
        figures=''.join(f'<a href="daser/laborator_ydhanur.pdf#page={fig["pdf_page"]}">{e(fig["description"])} <span aria-hidden="true">↗</span></a>' for fig in lab.get('source_figures',[]))
        source=f'<p>Հիմք՝ 2007 թ. լաբորատոր աշխատանքների ձեռնարկ, տպագիր էջեր {page_ranges(lab["printed_pages"])}։ PDF-ում՝ էջեր {page_ranges(lab["pdf_pages"])}։</p>'
        if notes:source+='<ul>'+notes+'</ul>'
        if refs:source+='<h4>Բանաձևերի լրացուցիչ ստուգման աղբյուրներ</h4><ul>'+refs+'</ul>'
        reference_table=''
        if lab.get('reference_values'):
            rows=''.join('<tr><th scope="row">'+e(r['type'])+'<small>'+e(r['condition'])+'</small></th>'+''.join('<td>'+str(r[key]).replace('.',',')+'</td>' for key in ['xi','phi','epsilon','mu'])+'</tr>' for r in lab['reference_values'])
            reference_table='<section class="reference-table"><h4>Հավելված 6․ համեմատության բնորոշ թվերը</h4><p>Ձեռնարկի տպագիր էջ 52։ Արժեքները կիրառելի են նշված ձևի և աշխատանքի պայմանի համար։</p><div tabindex="0" role="region" aria-label="Կցափողերի գործակիցների համեմատական աղյուսակ"><table><thead><tr><th scope="col">Տեսակը և պայմանը</th><th scope="col">ξ</th><th scope="col">φ</th><th scope="col">ε</th><th scope="col">μ</th></tr></thead><tbody>'+rows+'</tbody></table></div></section>'
        voice = lab['voice']
        voice_credit = e(voice['model'])
        if voice.get('url'):
            voice_credit = f'<a href="{e(voice["url"], quote=True)}" target="_blank" rel="noreferrer">{voice_credit}</a>'
        sections.append(f'''<article class="lab-panel" id="lab{n}" data-panel="{n}" aria-labelledby="lab{n}-title">
          <header class="lesson-heading"><p class="eyebrow">ԼԱԲՈՐԱՏՈՐ ԱՇԽԱՏԱՆՔ {n}</p><h2 id="lab{n}-title">{e(lab.get('media_title', lab['title']))}</h2><p>{e(lab['summary'])}</p></header>
          <div class="video-shell"><video id="video-{n}" controls playsinline preload="none" poster="video/lab{n}-poster.jpg" aria-label="Լաբորատոր {n}․ հայերեն տեսադաս"><source src="video/lab{n}.mp4" type="video/mp4"><track kind="captions" src="video/lab{n}.hy.vtt" srclang="hy" label="Հայերեն"><p>Տեսանյութը բացելու համար <a href="video/lab{n}.mp4">ներբեռնիր ֆայլը</a>։</p></video></div>
          <div class="player-tools"><a class="book-link" href="daser/laborator_ydhanur.pdf#page={lab['pdf_pages'][0]}" target="_blank" rel="noopener">Փորձը ձեռնարկում · էջ {page_ranges(lab['printed_pages'])} <span aria-hidden="true">↗</span></a><label>Արագություն <select class="playback-rate" data-player="{n}" aria-label="Լաբորատոր {n}․ նվագարկման արագություն"><option value="0.75">0,75×</option><option value="1" selected>1×</option><option value="1.25">1,25×</option><option value="1.5">1,5×</option><option value="2">2×</option></select></label></div>
          <p class="player-message" id="message-{n}" role="status"></p>
          <div class="download-row"><span>{timecode(duration)} · հայերեն ձայն և ենթագրեր</span><a href="video/lab{n}.mp4" download>Ներբեռնել տեսանյութը · {size:.1f} ՄԲ <span aria-hidden="true">↓</span></a><a href="video/lab{n}.hy.vtt" download>Ենթագրեր</a></div>
          <details class="contents" open><summary>Փորձի քայլերը <span>{len(scenes)} հատված</span></summary><ol>{chapters}</ol></details>
          <nav class="lesson-nav" aria-label="Լաբորատոր {n}․ նյութի բաժիններ"><a href="#lab{n}-notes">Կոնսպեկտ</a><a href="#lab{n}-questions">Պաշտպանության հարցեր <span>{len(questions)}</span></a><a href="#lab{n}-sources">Ձեռնարկը և նշումները</a></nav>
          <section class="notes-section" id="lab{n}-notes"><div class="section-heading"><p class="eyebrow">ՆԱԽՔԱՆ ՓՈՐՁԸ</p><h3>Չափումից մինչև եզրակացություն</h3></div><div class="notes-grid"><section class="note-card"><h4>Ի՞նչն ենք չափում</h4><ul>{measurements}</ul></section><section class="note-card"><h4>Ի՞նչ հերթականությամբ ենք անում</h4><ol>{procedure}</ol></section></div><section class="formula-card"><h4>Բանաձևերն ու դրանց իմաստը</h4>{formulas}</section>{reference_table}<section class="example-card"><p class="eyebrow">ՄԻԱՅՆ ՈՒՍՈՒՑՈՂԱԿԱՆ ԹՎԵՐ</p><h4>Հաշվարկի օրինակ</h4>{example}</section></section>
          <section class="questions-section" id="lab{n}-questions" data-questions="{n}">
            <div class="section-heading"><h3>Պաշտպանության հարցեր</h3><p>Կարդա հարցը, փորձիր պատասխանել, ապա բացիր պատասխանը։ Հարցերը կազմված են ձեռնարկի հիման վրա։</p></div>
            <div class="question-recording"><h4 id="recording-{n}">Հարցերի և պատասխանների ձայնագրություն</h4>
              <audio id="audio-{n}" controls preload="none" aria-labelledby="recording-{n}" src="{audio_path}"></audio>
              <a href="{audio_path}" download>Ներբեռնել ձայնագրությունը · {timecode(question_audio['duration'])}</a>
              <p class="player-message" id="audio-message-{n}" role="status"></p>
            </div>
            <div class="question-toolbar"><label class="question-search"><span class="sr-only">Փնտրել լաբորատոր {n}-ի հարցերի և պատասխանների մեջ</span><input type="search" placeholder="Որոնել հարցերի մեջ…" data-search="{n}"></label><button class="random-question" type="button" data-random="{n}">Պատահական հարց <span aria-hidden="true">↗</span></button></div><p class="question-status" role="status" aria-live="polite" data-status="{n}">{len(questions)} հարց</p><div class="question-list">{''.join(qhtml)}</div><p class="no-questions" data-empty="{n}" hidden>Համընկնող հարց չկա։ Փորձիր այլ բառ կամ մաքրիր որոնումը։</p>
          </section>
          <details class="transcript"><summary>Տեսադասի ամբողջ խոսքը <span aria-hidden="true">+</span></summary><div>{transcript}</div></details>
          <section class="source-section" id="lab{n}-sources"><h3>Աղբյուրն ու ճշգրտումները</h3>{source}<div class="source-links"><a href="daser/laborator_ydhanur.pdf#page={lab['pdf_pages'][0]}">Բացել աշխատանքի էջերը ձեռնարկում <span aria-hidden="true">↗</span></a>{figures}</div><p>Տեսադասի ձայնը՝ {voice_credit}։ Հարցուպատասխանի ձայնը՝ <a href="https://huggingface.co/davit312/piper-TTS-Armenian" target="_blank" rel="noreferrer">Gor / Piper</a>։</p></section>
        </article>''')
        txt=f'Լաբորատոր {n}․ {lab["title"]}\n\n'+'\n\n'.join(f'{timecode(s["start"])} — {s["title"]}\n{s["speech"]}' for s in scenes)
        (ROOT/'video'/f'lab{n}-transcript.txt').write_text(txt)
    count=sum(len(l['questions']) for l in labs);total=sum(l['duration'] for l in labs)
    html=f'''<!doctype html>
<html lang="hy"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="#f7f7ef"><meta name="description" content="Հիդրավլիկայի լաբորատորներ 6–10․ հինգ հայերեն տեսադաս, փորձերի բացատրություն, հաշվարկներ և {count} պաշտպանության հարց ու պատասխան։"><title>Լաբորատորներ 6–10 · Հիդրավլիկա</title><link rel="icon" href="../assets/home/favicon.svg" type="image/svg+xml"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Armenian:wght@400;500;600;700&display=swap" rel="stylesheet"><link rel="stylesheet" href="../assets/home/subjects.css"><link rel="stylesheet" href="video-labs.css"><script src="video-labs.js" defer></script></head>
<body class="subject-page videos-page"><a class="skip-link" href="#lessons">Անցնել տեսադասերին</a><div class="site-wrap"><header class="site-header"><a class="brand" href="../" aria-label="Համալսարան․ գլխավոր էջ"><svg class="brand-mark" viewBox="0 0 40 44" aria-hidden="true"><path d="m3 29 17-9 17 9-17 10Z"/><path d="m3 21 17-9 17 9-17 10Z"/><path d="m3 13 17-9 17 9-17 10Z"/></svg><span>համալսարան<span class="brand-dot">․</span></span></a><nav aria-label="Հիմնական ցանկ"><a href="./">← Հիդրավլիկա</a><a href="../">Առարկաներ <span aria-hidden="true">↗</span></a></nav></header><nav class="breadcrumbs" aria-label="Էջի տեղը"><a href="../">Առարկաներ</a><span aria-hidden="true">/</span><a href="./">Հիդրավլիկա</a><span aria-hidden="true">/</span><span aria-current="page">Լաբորատորներ 6–10</span></nav><main><header class="video-intro"><h1>Հիդրավլիկայի լաբորատորներ 6–10</h1><p>Ընտրիր փորձը՝ տեսնելու ձեռնարկի գծագիրը, չափումների հերթականությունն ու հաշվարկը։ Յուրաքանչյուր քայլի կողքին ձեռնարկի համապատասխան էջն է։</p><div class="lesson-stats"><span><b>05</b> տեսադաս</span><span><b>{count}</b> հարց ու պատասխան</span><span><b>{round(total/60)}</b> րոպե տեսանյութ</span><a href="daser/laborator_ydhanur.pdf">Բացել ձեռնարկը <span aria-hidden="true">↗</span></a></div></header><section id="lessons" tabindex="-1" aria-label="Հինգ լաբորատոր աշխատանքները"><nav class="lab-choices" aria-label="Ընտրել լաբորատոր աշխատանքը">{''.join(nav)}</nav><p class="video-tip">Թվային օրինակները ցուցադրական են։ Քո փորձի աղյուսակում լրացրու լաբորատորիայում ստացած չափումները։</p>{''.join(sections)}</section></main><footer class="site-footer"><a class="footer-brand" href="./">Հիդրավլիկա<span>․</span></a><a href="../">Բոլոր առարկաները <span aria-hidden="true">↗</span></a></footer></div></body></html>'''
    (ROOT/'laborator_6_10.html').write_text(html)
    print(f'Տեսադասերի էջը՝ {len(labs)} տեսանյութ, {count} հարց։')

if __name__=='__main__':main()
