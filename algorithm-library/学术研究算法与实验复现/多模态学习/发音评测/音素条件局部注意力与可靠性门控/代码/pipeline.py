from pathlib import Path
import argparse, asyncio, hashlib, json, math, re, subprocess, wave
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image
import imageio_ffmpeg
from visuals_v2 import frame
from demo import self_check

ROOT=Path(__file__).resolve().parent
FF=imageio_ffmpeg.get_ffmpeg_exe()
WORK=ROOT/'work/v2-production'; AUDIO=WORK/'audio'; OUT=ROOT/'outputs'
for p in [WORK,AUDIO,OUT]:p.mkdir(exist_ok=True,parents=True)

def read_config(path):
    cfg=json.loads(Path(path).read_text(encoding='utf8'))
    assert len(cfg['chapters'])==13
    assert sum(any(v.get('type') in ('image','sample','matrix','bars') for v in c.get('visuals',[])) for c in cfg['chapters'])>=6
    for c in cfg['chapters']:
        assert c['theme'] in ('light','dark') and len(c['keywords'])==len(c['steps'])==len(c['code'])==3
        assert all(len(s)<=2 for s in c['code']) and len(c['narration'])>=4
        assert len(c['narration'])==len(c['stage_for_sentence'])
        assert c['stage_for_sentence']==sorted(c['stage_for_sentence'])
        assert len(c['visuals'])==3 and all(len(s)<=10 for s in c['keywords'])
        for v in c['visuals']:
            assert v['caption'] and v['takeaway'] and v['source']
            if v['type']=='image':assert (ROOT/v['path']).is_file()
    return cfg

def preview(cfg):
    dest=WORK/'keyframes';dest.mkdir(exist_ok=True)
    for i in range(13):
        sheet=Image.new('RGB',(1280,720*3))
        for k in range(3):
            im=frame(cfg,i,k,1);im.save(dest/f'{i+1:02}_{k}.png');sheet.paste(im,(0,k*720))
            for t in [0,.25,.5,.75]:frame(cfg,i,k,t)
        sheet.resize((960,1620)).save(dest/f'chapter_{i+1:02}.jpg',quality=94)
    for block in range(3):
        indices=range(block*5,min(13,(block+1)*5));sheet=Image.new('RGB',(1536,len(indices)*288),'white')
        for r,i in enumerate(indices):
            for k in range(3):sheet.paste(frame(cfg,i,k,1).resize((512,288)),(k*512,r*288))
        sheet.save(dest/f'contact_{block+1}.jpg',quality=96)
    print('PREVIEW: 39 keyframes + intermediate progress frames validated',flush=True)

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(args,**kwargs):
    return subprocess.run([FF,'-hide_banner','-loglevel','error',*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kwargs).stdout
def stamp(t):
    ms=round(t*1000);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def chunks(text):
    parts=re.findall(r'[^，。；！？]+[，。；！？]?',text);out=[];acc=''
    for p in parts:
        if len(acc+p)>30:
            if acc:out.append(acc);acc=''
            while len(p)>30:out.append(p[:28]);p=p[28:]
        acc+=p
    if acc:out.append(acc)
    return out

async def synthesize(cfg,rows):
    import edge_tts
    sem=asyncio.Semaphore(4)
    async def one(row):
        p=AUDIO/row['id'];meta=p.with_suffix('.json');mp3=p.with_suffix('.mp3')
        if meta.exists() and mp3.exists() and mp3.stat().st_size>750:return
        async with sem:
            for attempt in range(4):
                try:
                    audio=bytearray();bounds=[]
                    async for m in edge_tts.Communicate(row['text'],cfg['voice'],rate=cfg['rate'],pitch=cfg['pitch'],boundary='WordBoundary').stream():
                        if m['type']=='audio':audio.extend(m['data'])
                        elif m['type']=='WordBoundary':bounds.append(m)
                    if len(audio)<750 or not bounds:raise RuntimeError('No timed speech returned')
                    mp3.write_bytes(audio);meta.write_text(json.dumps(bounds,ensure_ascii=False,indent=2),encoding='utf8')
                    print('VOICE',row['id'],flush=True);return
                except Exception as exc:
                    if attempt==3:raise RuntimeError(f'Speech failed for {row["id"]}: {exc}') from exc
                    await asyncio.sleep(1+attempt*2)
    await asyncio.gather(*(one(row) for row in rows))

def audio(cfg):
    audio_key={key:cfg[key] for key in ['voice','rate','pitch']}
    audio_key['chapters']=[{'narration':c['narration'],'stage_for_sentence':c['stage_for_sentence']} for c in cfg['chapters']]
    serialized=json.dumps(audio_key,ensure_ascii=False,sort_keys=True);frozen=AUDIO/'frozen.json'
    if frozen.exists():
        info=json.loads(frozen.read_text(encoding='utf8'))
        if info['audio_key']!=serialized:raise RuntimeError('Frozen audio differs; archive audio folder before generating new narration.')
        for name,value in info['sha256'].items():assert sha(AUDIO/name)==value, f'Frozen asset changed: {name}'
        print('AUDIO: verified frozen audio, no network request',flush=True);return info
    gate=WORK/'review_pass.json';assert gate.exists(),'Review script and keyframes before synthesizing audio'
    review=json.loads(gate.read_text(encoding='utf8'));assert review['config_sha256']==sha(ROOT/'algorithm.json'),'Configuration changed after review'
    rows=[]
    for i,c in enumerate(cfg['chapters']):
        count=0
        for j,text in enumerate(c['narration']):
            parts=chunks(text)
            for a,part in enumerate(parts):
                rows.append(dict(id=f'{i+1:02}-{count:02}',chapter=i,stage=c['stage_for_sentence'][j],sentence=j,text=part,end_sentence=a==len(parts)-1));count+=1
    asyncio.run(synthesize(cfg,rows));SR=24000
    def decode(row):return run(['-i',str((AUDIO/row['id']).with_suffix('.mp3')),'-ac','1','-ar',str(SR),'-f','s16le','-'])
    with ThreadPoolExecutor(6) as pool:pcm=list(pool.map(decode,rows))
    count=0;timed=[];stage_starts={};chapter_starts={}
    with wave.open(str(AUDIO/'speech.wav'),'wb') as w:
        w.setparams((1,2,SR,0,'NONE','not compressed'))
        def append(buf):
            nonlocal count
            w.writeframesraw(buf);count+=len(buf)//2
        append(b'\0'*(round(SR*.15)*2))
        for idx,(row,buf) in enumerate(zip(rows,pcm)):
            start=count/SR;duration=len(buf)/(2*SR)
            bounds=json.loads((AUDIO/row['id']).with_suffix('.json').read_text(encoding='utf8'))
            a=start+max(0,bounds[0]['offset']/1e7-.035)
            b=start+min(duration,max((m['offset']+m['duration'])/1e7 for m in bounds)+.075)
            assert b>a
            chapter_starts.setdefault(row['chapter'],start);stage_starts.setdefault((row['chapter'],row['stage']),a)
            timed.append({**row,'start':a,'end':b,'audio_start':start,'audio_end':start+duration});append(buf)
            gap=.26 if idx==len(rows)-1 or row['chapter']!=rows[idx+1]['chapter'] else .13 if row['end_sentence'] else .06
            append(b'\0'*(round(SR*gap)*2))
    duration=count/SR
    srt='\n\n'.join(f'{j}\n{stamp(r["start"])} --> {stamp(r["end"])}\n{r["text"]}' for j,r in enumerate(timed,1))+'\n'
    (AUDIO/'captions.srt').write_text(srt,encoding='utf-8-sig')
    info=dict(audio_key=serialized,voice=cfg['voice'],rate=cfg['rate'],pitch=cfg['pitch'],sample_rate=SR,duration=duration,
              chapters=[dict(start=chapter_starts[i],end=chapter_starts.get(i+1,duration),stages=[stage_starts[i,k] for k in range(3)]) for i in range(13)],segments=timed,
              sha256={name:sha(AUDIO/name) for name in ['speech.wav','captions.srt']})
    frozen.write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf8');print(f'AUDIO: {duration:.3f}s frozen; {len(timed)} timed cues',flush=True)
    return info

def render(cfg):
    info=audio(cfg);outfile=OUT/(cfg['name']+'_V2图解版.mp4');duration=info['duration']
    metadata=OUT/'chapters.ffmeta';meta=';FFMETADATA1\n'
    for c,ch in zip(cfg['chapters'],info['chapters']):meta+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(ch["start"]*1000)}\nEND={round(ch["end"]*1000)}\ntitle={c["title"]}\n'
    metadata.write_text(meta,encoding='utf8')
    vf="fps=24,subtitles=work/v2-production/audio/captions.srt:force_style='FontName=Microsoft YaHei,Fontsize=12,Outline=2,Shadow=0,BorderStyle=3,OutlineColour=&H180C1929,MarginV=10,PrimaryColour=&H00FFFFFF'"
    cmd=[FF,'-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','12','-i','-',
         '-i',str(AUDIO/'speech.wav'),'-i',str(metadata),'-map','0:v','-map','1:a','-map_metadata','2','-vf',vf,'-t',f'{duration:.6f}',
         '-c:v','libx264','-threads','6','-preset','fast','-crf','21','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(outfile)]
    @lru_cache(160)
    def pixels(i,k,tick):return frame(cfg,i,k,tick/24).tobytes()
    dynamic=set()
    log=WORK/'encode.log'
    with log.open('w',encoding='utf8') as fh:
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stderr=fh,cwd=ROOT);i=0
        try:
            for n in range(math.ceil(duration*12)):
                now=n/12
                while i<12 and now>=info['chapters'][i]['end']:i+=1
                ss=info['chapters'][i]['stages'];k=2 if now>=ss[2] else 1 if now>=ss[1] else 0
                tick=min(24,max(0,round((now-ss[k])*12))) if (i,k) in dynamic else 24
                proc.stdin.write(pixels(i,k,tick))
                if n%720==0:print(f'RENDER {now:.0f}/{duration:.0f}s',flush=True)
        finally:proc.stdin.close()
        if proc.wait():raise RuntimeError(log.read_text(encoding='utf8'))
    (OUT/(cfg['name']+'_V2字幕.srt')).write_bytes((AUDIO/'captions.srt').read_bytes());print('RENDERED',outfile,flush=True)

def verify(cfg):
    report={'mechanism':self_check(),'chapters':13,'keyframes':39,'theme_and_fonts':'fixed reference palette; Microsoft YaHei',
            'pseudo_code_max_lines':max(len(lines) for c in cfg['chapters'] for lines in c['code']),
            'source_results':{'scope':'standalone course narration with specified operator inputs; validation configuration without article benchmark claims; provenance retained in project records','image_provenance':'assets/course_images/provenance.json'},'reference_images_used_in_new_video':False,
            'course_structure':cfg['course_structure'],'course_case_check':json.loads((ROOT/'work/course-case-check.json').read_text('utf8'))}
    info=audio(cfg);segments=info['segments']
    for a,b in zip(segments,segments[1:]):assert a['end']<=b['start']+.001
    assert max(len(x['text']) for x in segments)<=30
    for i,ch in enumerate(info['chapters']):
        for k in range(3):assert abs(ch['stages'][k]-next(x['start'] for x in segments if x['chapter']==i and x['stage']==k))<1e-6
    report['audio_duration']=info['duration'];report['subtitle_cues']=len(segments);report['max_highlight_frame_quantization_ms']=1000/12
    report['caption_boundary_source']='Synthesizer WordBoundary offsets + decoded utterance lengths'
    outfile=next(OUT.glob('*_V2图解版.mp4'));run(['-i',str(outfile),'-map','0:v','-map','0:a','-f','null','-']);report['full_decode']='PASS'
    dest=WORK/'final-check';dest.mkdir(exist_ok=True)
    import io
    for i,ch in enumerate(info['chapters']):
        sheet=Image.new('RGB',(1536,288))
        for k,t in enumerate(ch['stages']):
            target=t+min(3,max(.3,(ch['stages'][k+1] if k<2 else ch['end'])-t-.2))
            data=run(['-ss',str(target),'-i',str(outfile),'-frames:v','1','-f','image2pipe','-vcodec','png','-'])
            im=Image.open(io.BytesIO(data));im.save(dest/f'{i+1:02}_{k}.png');sheet.paste(im.resize((512,288)),(k*512,0))
        sheet.save(dest/f'chapter_{i+1:02}.jpg',quality=96)
    for block in range(3):
        ids=range(block*5,min(13,(block+1)*5));sheet=Image.new('RGB',(1536,len(ids)*288))
        for row,i in enumerate(ids):sheet.paste(Image.open(dest/f'chapter_{i+1:02}.jpg'),(0,row*288))
        sheet.save(dest/f'contact_{block+1}.jpg',quality=96)
    wav=np.frombuffer(run(['-i',str(AUDIO/'speech.wav'),'-f','s16le','-']),dtype=np.int16)
    report['speech_peak_dbfs']=round(20*math.log10(max(abs(wav.astype(float)))/32768),2)
    report['speech_clipped_samples']=int(np.sum(abs(wav.astype(float))>=32767));report['frozen_audio_sha256']=info['sha256']
    (WORK/'qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('config',nargs='?',default=str(ROOT/'algorithm.json'))
    parser.add_argument('--preview',action='store_true');parser.add_argument('--audio',action='store_true');parser.add_argument('--verify',action='store_true')
    args=parser.parse_args();cfg=read_config(args.config)
    if args.preview:preview(cfg)
    elif args.audio:audio(cfg)
    elif args.verify:verify(cfg)
    else:render(cfg)
