"""Build five real Armenian narrated MP4 lessons and their study page.

Requires Pillow, matplotlib, piper-tts, FFmpeg/libass, the external Armenian voice.
All intermediate audio/frames/clips stay in /tmp, not in the university repo.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import wave
from video_draw import frame, wrap, W, H

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FPS=8

def stamp(t,ass=False):
    if ass:
        n=round(t*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
    n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02}.{n%1000:03}'

def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]))

def load_labs(numbers):
    labs=[]
    for n in numbers:
        data=json.loads((HERE/f'lab{n}.json').read_text())
        assert data['number']==n
        assert len(data['questions'])>=18
        assert len({s['id'] for s in data['scenes']})==len(data['scenes'])
        qindices=[s['question_index'] for s in data['scenes'] if s.get('question_index') is not None]
        assert sorted(qindices)==list(range(len(data['questions']))),f'Every question must be voiced once, lab{n}'
        assert all(s['speech'].strip() and len(s.get('bullets',[]))<=3 for s in data['scenes'])
        labs.append(data)
    return labs

def caption_parts(speech,duration,start):
    groups=[];current=''
    for word in speech.split():
        if current and len(current+' '+word)>94:groups.append(current);current=word
        else:current=(current+' '+word).strip()
    if current:groups.append(current)
    while len(groups)>1:
        total=sum(map(len,groups))
        tiny=next((i for i,g in enumerate(groups) if duration*len(g)/total<1.1),None)
        if tiny is None:break
        if tiny:groups[tiny-1:tiny+1]=[groups[tiny-1]+' '+groups[tiny]]
        else:groups[:2]=[groups[0]+' '+groups[1]]
    total=sum(map(len,groups));out=[];cursor=start
    for group in groups:
        end=cursor+duration*len(group)/total
        lines=wrap(group,25,1160)
        if len(lines)>2:raise ValueError(f'Caption has >2 lines: {group}')
        out.append({'start':cursor,'end':end,'text':'\n'.join(lines)})
        cursor=end
    return out

def synthesize(labs,model,cache,length_scale):
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    voice=PiperVoice.load(str(model))
    config=SynthesisConfig(length_scale=length_scale,noise_scale=.55,noise_w_scale=.7,normalize_audio=True)
    audio_dir=cache/'audio';audio_dir.mkdir(parents=True,exist_ok=True)
    model_hash=hashlib.sha256(model.read_bytes()).hexdigest()[:16]
    total=sum(len(l['scenes']) for l in labs);counter=0
    for lab in labs:
        for s in lab['scenes']:
            digest=hashlib.sha256((model_hash+str(length_scale)+'v1'+s['speech']).encode()).hexdigest()[:22]
            target=audio_dir/f'{digest}.wav';metadata=target.with_suffix('.json')
            if not target.exists() or not metadata.exists():
                sentences=re.split(r'(?<=[։.!?])\s+',s['speech'].strip())
                buffers=[];captions=[];cursor=.28;rate=None
                for k,sentence in enumerate(sentences):
                    part=audio_dir/f'{digest}-{k}.wav'
                    with wave.open(str(part),'wb') as wav:voice.synthesize_wav(sentence,wav,syn_config=config)
                    with wave.open(str(part),'rb') as wav:
                        assert wav.getnchannels()==1 and wav.getsampwidth()==2
                        sr=wav.getframerate();raw=wav.readframes(wav.getnframes())
                    if rate is None:rate=sr
                    assert rate==sr
                    seconds=len(raw)/(sr*2)
                    captions.extend(caption_parts(sentence,seconds,cursor))
                    buffers.extend([raw,bytes(round(sr*.17)*2)]);cursor+=seconds+.17
                    part.unlink()
                with wave.open(str(target),'wb') as wav:
                    wav.setparams((1,2,rate,0,'NONE','not compressed'));wav.writeframes(b''.join(buffers))
                entry={'audio':str(target),'captions':captions,'duration':math.ceil((cursor+.7)*FPS)/FPS}
                metadata.write_text(json.dumps(entry,ensure_ascii=False,indent=2))
            entry=json.loads(metadata.read_text());s.update(entry)
            counter+=1
            if counter%5==0 or counter==total:print(f'Ձայն՝ {counter}/{total} · լաբորատոր {lab["number"]}',flush=True)
        (cache/f'lab{lab["number"]}-narrated.json').write_text(json.dumps(lab,ensure_ascii=False,indent=2))

def ass_file(captions,path):
    content='''[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,25,&H00323E26,&H00323E26,&H00E6F0EE,&H00E6F0EE,0,0,0,0,100,100,0,0,1,0,0,2,60,60,30,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    for c in captions:
        value=c['text'].replace('{','(').replace('}',')').replace('\n',r'\N')
        content+=f'Dialogue: 0,{stamp(c["start"],True)},{stamp(c["end"],True)},Main,,0,0,0,,{value}\n'
    path.write_text(content)

def encode_scene(task):
    lab,s,index,total,cache,crf,renderer_hash=task;cache=Path(cache)
    digest=hashlib.sha256((json.dumps(s,ensure_ascii=False,sort_keys=True)+str(crf)+renderer_hash).encode()).hexdigest()[:20]
    target=cache/'clips'/f'l{lab["number"]}-{index:03}-{digest}.mp4';target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():return lab['number'],index,str(target),float(probe(target)['format']['duration'])
    ass=target.with_suffix('.ass');ass_file(s['captions'],ass)
    import matplotlib
    fonts=Path(matplotlib.get_data_path())/'fonts/ttf'
    temporary=target.with_suffix('.working.mp4')
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',s['audio'],
          '-vf',f'ass={ass}:fontsdir={fonts}','-af','adelay=280,apad','-t',str(s['duration']),'-c:v','libx264','-preset','veryfast','-crf',str(crf),'-g','64','-pix_fmt','yuv420p','-c:a','aac','-b:a','64k','-ar','24000','-ac','1','-threads','2','-movflags','+faststart',str(temporary)]
    process=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    nframes=round(s['duration']*FPS);frames={}
    try:
        for i in range(nframes):
            # Subtle schematic animation. Hold a stable diagram after the first cycle.
            key=min(20,i//2)
            if key not in frames:frames[key]=frame(lab,s,key/20,(index+i/nframes)/total).tobytes()
            process.stdin.write(frames[key])
        process.stdin.close();error=process.stderr.read().decode();code=process.wait()
        if code:raise RuntimeError(error)
    except BaseException:
        process.kill();temporary.unlink(missing_ok=True);raise
    temporary.replace(target)
    return lab['number'],index,str(target),float(probe(target)['format']['duration'])

def finish_lab(lab,clips,output,cache):
    number=lab['number'];cursor=0;captions=[];scenes=[]
    for i,s in enumerate(lab['scenes']):
        _,seconds=clips[(number,i)]
        scenes.append({k:v for k,v in {**s,'start':cursor,'duration':seconds}.items() if k not in ('audio','captions')})
        captions.extend({**c,'start':c['start']+cursor,'end':c['end']+cursor} for c in s['captions'])
        cursor+=seconds
    first_question=next((s['start'] for s in scenes if s.get('question_index') is not None),cursor)
    chapters=[{'title':'Փորձի բացատրությունն ու հաշվարկը','start':0,'end':first_question},{'title':'Պաշտպանության հարցեր և պատասխաններ','start':first_question,'end':cursor}]
    concat=cache/f'lab{number}-concat.txt'
    concat.write_text(''.join(f"file '{clips[(number,i)][0]}'\n" for i in range(len(scenes))))
    metadata=';FFMETADATA1\ntitle='+lab['title']+'\nartist=Հիդրավլիկա · լաբորատոր '+str(number)+'\n'
    # MP4 chapter samples must stay below signed32-bit durations in the
    # QuickTime text track. Short named groups also make standalone files useful.
    media_chapters=[]
    for scene in scenes:
        if not media_chapters or scene['start']-media_chapters[-1]['start']>=120 or abs(scene['start']-first_question)<.001:
            media_chapters.append({'start':scene['start'],'title':scene['title']})
    for i,c in enumerate(media_chapters):
        end=media_chapters[i+1]['start'] if i+1<len(media_chapters) else cursor
        metadata+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(c["start"]*1000)}\nEND={round(end*1000)}\ntitle={c["title"]}\n'
    meta=cache/f'lab{number}.ffmetadata';meta.write_text(metadata)
    movie=output/f'lab{number}.mp4'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(meta),'-map','0','-map_metadata','1','-c','copy','-movflags','+faststart',str(movie)],check=True)
    if movie.stat().st_size>99_000_000:raise ValueError(f'lab{number} exceeds GitHub100MB limit; increase CRF')
    vtt='WEBVTT\n\n'+''.join(f'{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}\n\n' for c in captions)
    (output/f'lab{number}.hy.vtt').write_text(vtt.rstrip()+'\n')
    public={**lab,'scenes':scenes,'duration':cursor,'chapters':chapters,'width':W,'height':H,'voice':{'type':'Հայերեն սինթեզված ձայն','model':'hy_AM-gor-medium','url':'https://huggingface.co/davit312/piper-TTS-Armenian'}}
    (output/f'lab{number}.json').write_text(json.dumps(public,ensure_ascii=False,indent=2))
    frame(lab,lab['scenes'][0],1,0).save(output/f'lab{number}-poster.jpg',quality=91)
    print(f'Լաբորատոր {number}՝ {cursor/60:.1f} րոպե · {movie.stat().st_size/1e6:.1f} ՄԲ',flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--voice-model',type=Path,default=Path('/tmp/uni-piper-armenian/hy_AM-gor-medium.onnx'))
    p.add_argument('--cache',type=Path,default=Path('/tmp/hydraulics-video-cache'))
    p.add_argument('--labs',type=int,nargs='+',default=[6,7,8,9,10])
    p.add_argument('--workers',type=int,default=3)
    p.add_argument('--crf',type=int,default=29)
    p.add_argument('--length-scale',type=float,default=1.02)
    p.add_argument('--preview',type=Path)
    p.add_argument('--audio-only',action='store_true')
    args=p.parse_args();labs=load_labs(args.labs);cache=args.cache.resolve();cache.mkdir(parents=True,exist_ok=True)
    if args.preview:
        args.preview.mkdir(parents=True,exist_ok=True)
        for lab in labs:
            for i,s in enumerate(lab['scenes']):frame(lab,s,1,i/len(lab['scenes'])).save(args.preview/f'lab{lab["number"]}-{i:02}.jpg',quality=88)
        print('Բոլոր տեսարանների նախադիտումները պատրաստ են։');return
    synthesize(labs,args.voice_model,cache,args.length_scale)
    if args.audio_only:return
    output=ROOT/'video';output.mkdir(exist_ok=True)
    renderer_hash=hashlib.sha256((HERE/'video_draw.py').read_bytes()+Path(__file__).read_bytes()).hexdigest()
    tasks=[(lab,s,i,len(lab['scenes']),str(cache),args.crf,renderer_hash) for lab in labs for i,s in enumerate(lab['scenes'])]
    clips={}
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for k,future in enumerate(as_completed(pool.submit(encode_scene,t) for t in tasks)):
            n,i,path,seconds=future.result();clips[(n,i)]=(path,seconds)
            if k%5==0 or k+1==len(tasks):print(f'Տեսարան՝ {k+1}/{len(tasks)}',flush=True)
    for lab in labs:finish_lab(lab,clips,output,cache)
    if all((output/f'lab{n}.json').exists() for n in range(6,11)):
        subprocess.run([os.sys.executable,str(HERE/'video_page.py')],check=True)

if __name__=='__main__':main()
