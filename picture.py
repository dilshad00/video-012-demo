"""Time the reviewed layout against Higgs takes. One reel is one independent render job."""
import sys, json, re, difflib, os, math, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from worlds import setup,pg
import imageio_ffmpeg
base=int(sys.argv[1])
path=Path('delivery')/f'reel{base:02}'
path.mkdir(parents=True,exist_ok=True)
timings=json.loads(Path('frames.json').read_text())
caps=[(.27,1.62,'Somewhere in the universe,'),(1.62,3.25,'a creature may be opening its eyes'),(3.25,4.84,'for the very first time.'),(5.2,7.17,'Above it, two suns are rising.'),(7.65,10.42,'Across an ocean thousands of kilometres away,'),(10.5,12.1,'something bigger than a blue whale'),(12.1,13.35,'is waking up.'),(13.85,15.54,'And on another planet,'),(15.65,17.44,'beneath a sky that never gets dark,'),(17.6,19.1,'an intelligent species may have'),(19.1,20.95,'just discovered fire.'),(21.3,23.79,'But what if, at this very moment,'),(23.9,25.86,'somewhere among the stars…'),(26.85,28.65,'something is looking for us?')]
script=Path("narration.txt").read_text().splitlines()
spans=[]; voice=[];audit=[]; shots=[]
def norm(s):return re.sub('[^a-z0-9]','',s.lower())
def subtitles(text,ws,duration):
    words=text.split();n=len(words)
    ticks={0:0,n:duration}
    for a,b,k in difflib.SequenceMatcher(None,list(map(norm,words)),[norm(w.word) for w in ws],autojunk=False).get_matching_blocks():
        for i in range(k):
            if a+i:ticks[a+i]=min(duration,ws[b+i].start)
    keys=sorted(ticks)
    ts=np.interp(range(n+1),keys,[ticks[j] for j in keys])
    # Choose caption breaks favouring complete phrases and readable timing.
    cost=[1e8]*n+[0];end={}
    for i in reversed(range(n)):
        for j in range(i+1,n+1):
            part=' '.join(words[i:j]);d=ts[j]-ts[i]
            if len(part)>47:break
            penalty=cost[j]+1.25+((len(part)-32)/23)**2+5*max(0,1.28-d)+.7*max(0,d-3.3)
            if part[-1] in '.,?!':penalty-=.88
            if words[j-1].lower() in ('a','the','an','of','and','this','to','is','its'):penalty+=1.4
            if any(w[-1] in '.?!' for w in words[i:j-1]):penalty+=1.1
            if penalty<cost[i]:end[i]=j;cost[i]=penalty
    i=0
    while i<n:
        j=end[i]
        yield float(ts[i]),float(ts[j]),' '.join(words[i:j])
        i=j
if not base:
    shots=[(i,timings[i+1]-timings[i]) for i in range(14)]
    voice=list(enumerate([.27,5.2,7.65,13.85,21.3,26.85]))
    spans=caps
else:
    from faster_whisper import WhisperModel
    model=WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=4)
    start=0
    for i in range(base,base+4):
        text=script[i-14]
        dur=sf.info(f'take{i}.wav').duration
        samples=np.frombuffer(subprocess.check_output([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-i',f'take{i}.wav','-ar','16000','-ac','1','-f','f32le','-']),dtype='<f4').copy()
        segments,_=model.transcribe(samples,word_timestamps=True,language='en',beam_size=3,condition_on_previous_text=False)
        ws=[w for s in segments for w in s.words]
        got=' '.join(w.word.strip() for w in ws)
        score=difflib.SequenceMatcher(None,norm(text),norm(got),autojunk=False).ratio()
        audit.append([i,round(dur,3),round(score,3),text,got])
        print('VOICE',i,round(score,3),round(dur,2),got,flush=True)
        offset=.19
        pad=.72 if (i-14)%8==7 else .29
        if i in (21,26,32,35,53,62,66,72,79,84):pad=.56
        if i==85:pad=4.3
        frames=math.ceil((offset+dur+pad)*30)
        shots.append((i,frames));voice.append((i,start/30+offset))
        for a,b,line in subtitles(text,ws,dur):
            if b>a:spans.append((start/30+offset+a,start/30+offset+b,line))
        start+=frames
    del model
info=dict(voice=voice,captions=spans,shots=shots,audit=audit)
(path/'edit.json').write_text(json.dumps(info,indent=2))
for i,_ in voice:Path(f'take{i}.wav').replace(path/f'take{i}.wav')
def font(n):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
def label(text,n,color):
    f=font(n);canvas=Image.new('RGBA',(1890,130));d=ImageDraw.Draw(canvas)
    if d.textlength(text,font=f)>1770:f=font(int(n*1770/d.textlength(text,font=f)))
    d.text((945,67),text,font=f,fill=color,stroke_width=5,stroke_fill='#0d0a1b',anchor='mm')
    img=canvas.crop(canvas.getbbox())
    return pg.image.frombytes(img.tobytes(),img.size,'RGBA')
labels=[(round(a*30),round(b*30),label(c,47,'#fff8e9')) for a,b,c in spans]
title=label('LIFE ON OTHER PLANETS',64,'#ffedc6')
credits=[label('FIRST LIGHT',46,'#ffedc6'),label('Music by Kevin MacLeod  ·  CC BY 4.0',31,'#c6dfef')]
fade=pg.Surface((1920,1080));fade.fill((1,3,12))
ff=imageio_ffmpeg.get_ffmpeg_exe()
process=subprocess.Popen([ff,'-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','30','-i','-','-an','-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-g','90','-video_track_timescale','90000',str(path/'picture.mp4')],stdin=subprocess.PIPE)
frame=0
sheet=pg.Surface((4*480,270*math.ceil(len(shots)/4)))
# Keep the four-times pixel scale. Remove only random film grain for longer playback.
for row,(i,n) in enumerate(shots):
    print('SHOT',i,n,flush=True)
    scene,renderer=setup(i,n,grain=0)
    for j,f in enumerate(scene.frames()):
        if j>=n:break
        im=renderer.render()
        for a,b,sub in labels:
            if a<=frame<b:
                im.blit(sub,sub.get_rect(center=(960,987)));break
        if i==13 and frame>=860:
            title.set_alpha(min(255,(frame-859)*30))
            im.blit(title,title.get_rect(center=(960,879)))
        if i==85 and n-j<116:
            fade.set_alpha(min(255,(116-(n-j))*5));im.blit(fade,(0,0))
            for idx,sub in enumerate(credits):
                sub.set_alpha(min(255,(116-(n-j))*6,(n-j-1)*13))
                im.blit(sub,sub.get_rect(center=(960,503+idx*87)))
        if j==n//2:sheet.blit(pg.transform.scale(im,(480,270)),((row%4)*480,(row//4)*270))
        process.stdin.write(pg.image.tobytes(im,'RGB'))
        frame+=1
    if j+1==n-1:
        process.stdin.write(pg.image.tobytes(im,'RGB'));frame+=1
    assert frame==sum(v for _,v in shots[:row+1]),(i,j+1,n)
process.stdin.close()
assert process.wait()==0
pg.image.save(sheet,path/'check.jpg')
print('Complete',frame,'frames',flush=True)
