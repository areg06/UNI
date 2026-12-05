"""Build five real Armenian narrated MP4 lessons and their study page.

Requires Pillow, PyMuPDF, matplotlib, piper-tts and FFmpeg with libass.
All intermediate audio/frames/clips stay in /tmp, not in the university repo.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import wave
import tempfile
from video_draw import frame, poster_caption, wrap, W, H

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
FPS=16

def stamp(t,ass=False):
    if ass:
        n=round(t*100);return f'{n//360000}:{n//6000%60:02}:{n//100%60:02}.{n%100:02}'
    n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02}.{n%1000:03}'

def load_labs(numbers):
    labs=[]
    for n in numbers:
        data=json.loads((HERE/f'lab{n}.json').read_text())
        assert data['number']==n
        steps=json.loads((ROOT/'film'/f'lab{n}.json').read_text())
        for index, step in enumerate(steps, 1):
            step['id'] = f'lab{n}-{index:02d}'
            if not step['speech'].strip() or not step['title'].strip():
                raise ValueError(step['id'])
            crop = step['crop']
            if not (0 <= crop[0] < crop[2] <= 1 and 0 <= crop[1] < crop[3] <= 1):
                raise ValueError(f'Invalid source crop in {step["id"]}')
            for mark in step['marks']:
                x1,y1,x2,y2 = mark['box']
                if not (crop[0] <= x1 < x2 <= crop[2] and crop[1] <= y1 < y2 <= crop[3]):
                    raise ValueError(f'Mark outside the source crop in {step["id"]}')
        data['scenes'] = steps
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
        lines=wrap(group,36,1450)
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
            if 'audio' in s:
                continue
            digest=hashlib.sha256((model_hash+str(length_scale)+'walk2'+s['speech']).encode()).hexdigest()[:22]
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
PlayResX: 1600
PlayResY: 900
WrapStyle: 2
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,36,&H00FFFFFF,&H00FFFFFF,&H003F2717,&H003F2717,0,0,0,0,100,100,0,0,1,0,0,2,54,54,28,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    for c in captions:
        value=c['text'].replace('{','(').replace('}',')').replace('\n',r'\N')
        content+=f'Dialogue: 0,{stamp(c["start"],True)},{stamp(c["end"],True)},Main,,0,0,0,,{value}\n'
    path.write_text(content)


def question_track(number, expected):
    """The original spoken answers are preserved as individually chaptered audio."""
    name = f'lab{number}-questions.m4a'
    path = ROOT / 'video' / name
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_chapters', '-show_format', '-of', 'json', str(path)
    ]))
    chapters = info['chapters']
    if [c['tags']['title'] for c in chapters] != [q['q'] for q in expected]:
        raise ValueError(f'{name} does not match the question list')
    return {'file': name, 'starts': [float(c['start_time']) for c in chapters],
            'duration': float(info['format']['duration'])}


def normalize_recording(scene, cache):
    """Use an externally narrated version of this exact scene."""
    recording = scene['recording']
    path = ROOT/'film'/recording['file']
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:20]
    wav = cache / f'recording-{digest}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(path), '-vn', '-ac', '1',
                    '-ar', '22050', '-c:a', 'pcm_s16le', str(wav)], check=True)
    with wave.open(str(wav), 'rb') as reader:
        seconds = reader.getnframes()/reader.getframerate()
    sentences = re.split(r'(?<=[։.!?])\s+',scene['speech'].strip())
    captions = []
    for sentence, (start, end) in zip(sentences, recording['sentences'], strict=True):
        if not 0 <= start < end <= seconds+.03:
            raise ValueError(f'Invalid timing in {path.name}')
        captions.extend(caption_parts(sentence, end-start, .28+start))
    scene.update(audio=str(wav), duration=math.ceil((seconds+.98)*FPS)/FPS,
                 captions=captions, voice=recording['voice'])


def write_timeline(scenes, directory):
    """Pad each scene to its exact frame boundary before concatenation."""
    cursor = 0
    captions = []
    with wave.open(str(directory/'narration.wav'), 'wb') as target:
        for scene in scenes:
            with wave.open(scene['audio'],'rb') as part:
                rate = part.getframerate()
                samples = part.readframes(part.getnframes())
            if cursor == 0:
                target.setparams((1,2,rate,0,'NONE','not compressed'))
            if target.getframerate() != rate:
                raise ValueError('Recordings and synthetic speech must use the same rate')
            scene['start'] = cursor
            end = cursor + scene['duration']
            count = round(end*rate)-round(cursor*rate)
            lead = round(.28*rate)
            tail = count-lead-len(samples)//2
            if tail < 0:
                raise ValueError(f'Audio exceeds the scene duration: {scene["id"]}')
            target.writeframes(bytes(2*lead) + samples + bytes(2*tail))
            for cue in scene['captions']:
                # Reflow cached voice timings at the actual subtitle font size.
                lines = wrap(' '.join(cue['text'].split()),36,1450)
                if len(lines) > 2:
                    raise ValueError(f'Three-line caption in {scene["id"]}')
                captions.append({'start':cue['start']+cursor,'end':cue['end']+cursor,
                                 'text':'\n'.join(lines)})
            cursor = end
    return cursor, captions


def frame_schedule(scene):
    count = max(1,len(scene.get('calc') or scene['marks']))
    seconds = scene['duration']
    # Let the last item remain visible while the speaker interprets the result.
    stops = [0] + [round(seconds*.85*i/count*FPS)/FPS for i in range(1,count)] + [seconds]
    if 'recording' in scene:
        cue_times = scene['recording']['reveals']
        if len(cue_times) != count:
            raise ValueError(f'Expected {count} visual cues for {scene["id"]}')
        stops = [round((.28+t)*FPS)/FPS for t in cue_times] + [seconds]
        yield -1, 1, stops[0]
    for index in range(count):
        span = stops[index+1]-stops[index]
        if scene.get('calc') or not scene['marks']:
            yield index, 1, span
            continue
        ramp = min(.625, math.floor(span*FPS/2)/FPS)
        for step in range(1,6):
            yield index, step/5, ramp/5
        yield index, 1, span-ramp


def build_lab(lab, cache, crf):
    number = lab['number']
    scenes = lab['scenes']
    output = ROOT/'video'
    question_audio = question_track(number, lab['questions'])
    with tempfile.TemporaryDirectory(prefix=f'lab{number}-', dir=cache) as tmp:
        work = Path(tmp)
        duration, captions = write_timeline(scenes, work)
        ass_file(captions,work/'captions.ass')
        timings = []
        voices = sorted({s.get('voice','Gor / Piper') for s in scenes})
        media_title = lab['title'] + (' · elevenlabs.io' if any('voice' in s for s in scenes) else '')
        meta = [';FFMETADATA1', 'title='+media_title, 'artist='+' · '.join(voices)]
        for index, scene in enumerate(scenes):
            meta.extend(['[CHAPTER]','TIMEBASE=1/1000',f'START={round(scene["start"]*1000)}',
                         f'END={round((scene["start"]+scene["duration"])*1000)}','title='+scene['title']])
            for k, (active, fraction, hold) in enumerate(frame_schedule(scene)):
                frame_name = f's{index:02d}-{k:03d}.png'
                draw = frame(lab,scene,index,len(scenes),active,fraction)
                draw.save(work/frame_name,compress_level=1)
                timings.extend([f"file '{frame_name}'",'option framerate 80',f'duration {hold:.6f}'])
            if index == 0:
                poster_caption(draw, scene['speech'].split('։',1)[0]+'։')
                draw.save(work/'poster.jpg',quality=92,optimize=True)
        timings.extend([f"file '{frame_name}'",'option framerate 80'])
        (work/'frames.txt').write_text('\n'.join(timings)+'\n')
        (work/'chapters.txt').write_text('\n'.join(meta)+'\n')
        import matplotlib
        fonts = Path(matplotlib.get_data_path())/'fonts/ttf'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y',
                        '-f','concat','-safe','0','-i','frames.txt','-i','narration.wav',
                        '-i','chapters.txt','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2',
                        '-vf',f'fps={FPS},ass=captions.ass:fontsdir={fonts}',
                        '-t',str(duration),'-c:v','libx264','-preset','veryfast','-crf',str(crf),
                        '-pix_fmt','yuv420p','-g',str(2*FPS),'-threads','2','-c:a','aac',
                        '-b:a','80k','-movflags','+faststart','lesson.mp4'],cwd=work,check=True)
        if (work/'lesson.mp4').stat().st_size >= 99_000_000:
            raise ValueError(f'Lab {number} exceeds the repository file size limit')
        public_scenes = [{k:v for k,v in s.items() if k in ('id','title','why','formula','hint',
                          'speech','source','start','duration','voice')} | {'pdf_page':s['page']} for s in scenes]
        voice = {'type':'Հայերեն սինթեզված ձայն','model':'Gor / Piper',
                 'url':'https://huggingface.co/davit312/piper-TTS-Armenian'}
        if any('voice' in s for s in scenes):
            voice = {'type':'Հայերեն սինթեզված ձայն','model':' · '.join(voices),
                     'url':'https://elevenlabs.io'}
        manifest = {**lab,'media_title':media_title,'scenes':public_scenes,'duration':duration,'width':W,'height':H,
                    'voice':voice,'question_audio':question_audio,
                    'chapters':[{'title':s['title'],'start':s['start'],'end':s['start']+s['duration']} for s in scenes]}
        (work/'lesson.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
        subs = '\n\n'.join(f'{stamp(c["start"])} --> {stamp(c["end"])}\n{c["text"]}' for c in captions)
        (work/'lesson.vtt').write_text('WEBVTT\n\n'+subs+'\n')
        for built, dest in [('lesson.mp4',f'lab{number}.mp4'),('poster.jpg',f'lab{number}-poster.jpg'),
                            ('lesson.vtt',f'lab{number}.hy.vtt'),('lesson.json',f'lab{number}.json')]:
            (work/built).replace(output/dest)
        print(f'Լաբորատոր {number} · {len(scenes)} քայլ · {duration:.1f} վ',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--voice-model',type=Path,default=Path('/tmp/uni-piper-armenian/hy_AM-gor-medium.onnx'))
    parser.add_argument('--cache',type=Path,default=Path('/tmp/uni-hydraulic-walkthroughs'))
    parser.add_argument('--labs',type=int,nargs='+',choices=range(6,11),default=list(range(6,11)))
    parser.add_argument('--workers',type=int,default=2)
    parser.add_argument('--crf',type=int,default=23)
    parser.add_argument('--length-scale',type=float,default=1.01)
    parser.add_argument('--preview',type=Path)
    parser.add_argument('--audio-only',action='store_true')
    args = parser.parse_args()
    labs = load_labs(args.labs)
    cache = args.cache.resolve()
    cache.mkdir(parents=True,exist_ok=True)
    if args.preview:
        args.preview.mkdir(parents=True,exist_ok=True)
        for lab in labs:
            for i,s in enumerate(lab['scenes']):
                active = max(0,len(s.get('calc') or s['marks'])-1)
                frame(lab,s,i,len(lab['scenes']),active).save(args.preview/f'{s["id"]}.jpg',quality=90)
        return
    for lab in labs:
        for scene in lab['scenes']:
            if 'recording' in scene:
                normalize_recording(scene,cache)
    synthesize(labs,args.voice_model,cache,args.length_scale)
    if args.audio_only:
        return
    with ThreadPoolExecutor(max_workers=max(1,args.workers)) as pool:
        list(pool.map(lambda lab:build_lab(lab,cache,args.crf), labs))
    if all('question_audio' in json.loads((ROOT/'video'/f'lab{n}.json').read_bytes()) for n in range(6,11)):
        subprocess.run([os.sys.executable,str(HERE/'video_page.py')],check=True)


if __name__ == '__main__':
    main()
