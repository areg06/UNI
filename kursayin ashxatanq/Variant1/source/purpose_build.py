"""Render the standalone videos, timed Armenian captions and player timeline.

Uses the same Piper model and environment as video_build.py. Run from source/
with python3 purpose_build.py --voice-model /path/to/hy_AM-gor-medium.onnx
and optionally --cache /tmp/... or --only defense. Existing lessons remain intact.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import subprocess
import wave

import calc as C
import model as M
from extended_lessons import LESSONS
from purpose_draw import W,H,FPS,FOCUS,plate,frame
from video_build import timestamp,synthesize,probe

DEST=Path(__file__).resolve().parents[1]/'video'/'why'


def timeline(lesson, entries):
    cursor=0
    steps=[]
    captions=[]
    for e in entries:
        step={key:e[key] for key in ('view','title','speech','value','idea','rows','page','original') if key in e}
        steps.append(dict(step,start=cursor))
        for c in e['captions']:
            captions.append(dict(start=c['start']+cursor,end=c['end']+cursor,text=c['text']))
        cursor+=e['duration']
    info=dict(lesson,scenes=steps,duration=cursor)
    if lesson['slug']=='mechanism':
        # The explorer reads the same rounded rows as notebook.py, for all eight positions.
        info['positions']=[
            dict(j=j, travel=C.r(M.POS[j%8]['sF']*M.MU*1000),velocity=C.vchain(j%8),
                 moment=C.MP[j], inertia=C.IP[j],load=C.AR[j],drive=C.AM[j],
                 delta=C.DE[j],joules=C.EM_ROWS[j]['DEjoule'],
                 mid=C.YMID[j-1] if j else None)
            for j in range(9)]
    if lesson['slug']=='energy':
        # Use the actual third sheet values, including the notebook's rounded scales.
        info['sheetData']=dict(torque=[row['M'] for row in C.MP],load=C.AR,motor=C.AM,
                               workScale=C.MU_A,cycle=C.A_CYCLE,graphTorque=C.M_M,
                               pole=C.OP,ordinate=C.YMM,momentScale=C.MU_M)
    return info,captions


def encode(task):
    number,lesson,entries,cache=task
    name=lesson['slug']
    clip=cache/(name+'.mp4')
    wav=cache/(name+'.wav')
    meta=cache/(name+'.ffmetadata')
    info,captions=timeline(lesson,entries)
    timing=';FFMETADATA1\ntitle='+lesson['title']+'\n'
    with wave.open(str(wav),'wb') as output:
        for s,e in zip(info['scenes'],entries):
            start,end=s['start'],s['start']+e['duration']
            timing+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(start*1000)}\nEND={round(end*1000)}\ntitle={s["title"]}\n'
            with wave.open(e['audio']) as source:
                rate=source.getframerate()
                if start==0:output.setparams((1,2,rate,0,'NONE',''))
                raw=source.readframes(source.getnframes())
                buf=bytes(2*round(rate*.28))+raw
                gap=round(rate*end)-output.getnframes()-len(buf)//2
                assert gap>=0
                output.writeframes(buf+bytes(2*gap))
    meta.write_text(timing)
    command=['ffmpeg','-nostdin','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
        '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(wav),'-i',str(meta),
        '-map','0:v','-map','1:a','-map_metadata','2','-map_chapters','2',
        '-c:v','libx264','-preset','veryfast','-threads','3','-crf','24','-g',str(FPS*3),
        '-pix_fmt','yuv420p','-af','volume=-1dB','-c:a','aac','-b:a','72k','-ar','44100',
        '-metadata:s:a:0','language=hye','-movflags','+faststart',str(clip)]
    print('Սկիզբ',name,flush=True)
    with subprocess.Popen(command,stdin=subprocess.PIPE) as ff:
        count=0
        for idx,e in enumerate(entries):
            bg=plate(lesson,number,idx)
            if number==8 and e['view'] in FOCUS:e['sheet']=FOCUS[e['view']]
            if idx==0:
                poster=frame(bg,e,1.0 if e['view']=='two_moments' else .30,'',0)
                poster.save(DEST/(name+'.jpg'),quality=93)
            frames=round(e['duration']*FPS)
            for k in range(frames):
                caption=next((c['text'] for c in e['captions'] if c['start']<=k/FPS<c['end']),'')
                im=frame(bg,e,k/(frames-1),caption,count/(info['duration']*FPS))
                ff.stdin.write(im.tobytes())
                count+=1
        ff.stdin.close()
        if ff.wait():raise RuntimeError(name)
    wav.unlink()
    stats=probe(clip)
    assert abs(float(stats['format']['duration'])-info['duration'])<.1
    assert {s['codec_name'] for s in stats['streams']} >= {'h264','aac'}
    assert clip.stat().st_size<99_000_000
    clip.replace(DEST/clip.name)
    text='WEBVTT\n\n'+''.join(f'{timestamp(c["start"])} --> {timestamp(c["end"])}\n{c["text"]}\n\n' for c in captions)
    (DEST/(name+'.hy.vtt')).write_text(text.rstrip()+'\n')
    print('Պատրաստ է',name,round(info['duration'],2),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--voice-model',type=Path,required=True)
    parser.add_argument('--cache',type=Path,default=Path('/tmp/uni-why-video'))
    parser.add_argument('--only',nargs='*',choices=[l['slug'] for l in LESSONS])
    parser.add_argument('--workers',type=int,default=2)
    args=parser.parse_args()
    cache=args.cache.resolve()
    cache.mkdir(exist_ok=True,parents=True)
    DEST.mkdir(exist_ok=True,parents=True)
    audio=iter(synthesize([e for l in LESSONS for e in l['scenes']],args.voice_model.resolve(),cache,1.0))
    manifest=[]
    jobs=[]
    for number,lesson in enumerate(LESSONS,1):
        entries=[next(audio) for s in lesson['scenes']]
        manifest.append(timeline(lesson,entries)[0])
        if not args.only or lesson['slug'] in args.only:
            jobs.append((number,lesson,entries,cache))
    if args.only:
        stored=json.loads((DEST/'lessons.js').read_text().split(' = ',1)[1].rstrip(';\n'))
        manifest=[m if m['slug'] in args.only else stored[i] for i,m in enumerate(manifest)]
    # Start the longer defense while rendering the short lessons.
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        list(pool.map(encode,jobs[::-1]))
    (DEST/'lessons.js').write_text('const lessons = '+json.dumps(manifest,ensure_ascii=False,indent=2)+';\n')


if __name__=='__main__':main()
