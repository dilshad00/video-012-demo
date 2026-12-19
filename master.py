"""Assemble timed reels in order. Keep voice, beds and scene accents on separate busses."""
import sys,json,subprocess as sp,math,re
import numpy as np
import soundfile as sf
from pathlib import Path
from functools import lru_cache
from PIL import Image
from concurrent.futures import ThreadPoolExecutor

def ff(*args):
    sp.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)
def meta(f):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(f)]))['streams']
def stamp(t):
    a=round(t*1000)
    return f'{a//3600000:02}:{(a//60000)%60:02}:{(a//1000)%60:02},{a%1000:03}'
R=48000
reels=[0,*range(14,86,4)]
lookup={};frames=[0];dialogue=[];clips=[];audit=[];caps=[]
out=Path('release');out.mkdir(exist_ok=True)
qc=Path('qc');qc.mkdir(exist_ok=True)
for idx,run in enumerate(sys.argv[1:]):
    assert run.isdecimal()
    directory=Path('files')/run
    if not directory.exists():
        sp.run(['gh','run','download',run,'-p','picture-*','-D',str(directory)],check=True)
    for ed in directory.rglob('edit.json'):
        key=int(ed.parent.name[4:])
        if key not in reels:raise ValueError(ed)
        if idx==0 and key!=0:raise ValueError(ed)
        lookup[key]=ed
for b in reels:
    ed=lookup[b];info=json.loads(ed.read_text());root=ed.parent
    f=root/'picture.mp4'
    clip=meta(f)[0]
    assert clip['width']==1920 and clip['height']==1080 and clip['r_frame_rate']=='30/1'
    assert int(clip['nb_frames'])==sum(n for i,n in info['shots'])
    clips.append(f"file '{f.absolute()}'")
    now=frames[-1]/30
    for i,n in info['shots']:
        assert len(frames)==i+1 and n>0
        frames.append(frames[-1]+n)
    for i,sec in info['voice']:
        dialogue.append((root/f'take{i}.wav',sec+now,1.03 if b==0 else 1))
    for a,c,line in info['captions']:
        caps.append([now+a,now+c,line])
    audit+=info['audit']
    (qc/f'check{b:02}.jpg').write_bytes((root/'check.jpg').read_bytes())
assert len(frames)==87 and len(dialogue)==78 and len(audit)==72
S=[n/30 for n in frames]
total=S[-1]
print('DURATION',total,frames[-1],flush=True)
(qc/'voice.json').write_text(json.dumps(audit,indent=2))
(qc/'frames.json').write_text(json.dumps(frames))
for row in sorted(audit,key=lambda r:r[2])[:12]:print('MATCH',*row)
(out/'First-Light.srt').write_text(''.join(f'{i+1}\n{stamp(a)} --> {stamp(c)}\n{line}\n\n' for i,(a,c,line) in enumerate(caps)))
names=[l[2:] for l in Path('beats.txt').read_text().splitlines() if l.startswith('# ')]
indices=[0,*range(14,86,8)]
chapter=';FFMETADATA1\n'
lines=[]
for name,i,j in zip(names,indices,indices[1:]+[86]):
    chapter+=f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(S[i]*1000)}\nEND={round(S[j]*1000)}\ntitle={name}\n'
    lines.append(f'{int(S[i])//60:02}:{int(S[i])%60:02} {name}')
Path('chapter.txt').write_text(chapter)
(out/'Chapters.txt').write_text('\n'.join(lines))
(out/'Narration.txt').write_text(Path('lines.txt').read_text()+'\n'+Path('narration.txt').read_text())
(out/'Credits.md').write_bytes(Path('CREDITS.md').read_bytes())
Path('order.txt').write_text('\n'.join(clips))
L=frames[-1]*1600
bus=np.zeros((L,2),np.float32)
def sound(name,dur,target,offset=0,tempo=1,loop=False):
    source=str(name)
    if not Path(source).is_file():raise FileNotFoundError(source)
    cmd=['ffmpeg','-nostdin','-v','error']
    if loop:cmd+=['-stream_loop','-1']
    cmd+=['-ss',str(offset),'-t',str(dur),'-i',source,'-vn','-af',f'aresample=48000,aformat=channel_layouts=stereo,atempo={tempo},apad=pad_dur=0.45,loudnorm=I={target}:TP=-2:LRA=9,aresample=48000','-f','f32le','-ac','2','-']
    data=np.frombuffer(sp.check_output(cmd,timeout=100),dtype='<f4').reshape(-1,2)
    cap=round(dur/tempo*R)
    if not len(data) or not np.isfinite(data).all() or np.max(np.abs(data[:cap]))<.0001:
        # Some source effects have a long silent lead or are too brief for gated LUFS.
        print('TRIM LEAD',source,flush=True)
        raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',source,'-t',str(dur+5),'-af',f'aresample=48000,atempo={tempo}','-ac','2','-f','f32le','-'],timeout=70)
        signal=np.frombuffer(raw,dtype='<f4').reshape(-1,2)
        idx=np.flatnonzero(np.max(abs(signal),axis=1)>.002)
        assert len(idx),source
        data=signal[max(0,idx[0]-500):][:cap]
        data=data*min(.56/(np.max(abs(data))+.00001),10**((target-2)/20)/(np.sqrt(np.mean(data**2))+.00001))
    return data[:cap].copy()
def put(a,t,fi=.02,fo=.06):
    start=round(t*R)
    a=a[:L-start]
    nf=min(round(fi*R),len(a)//2);ne=min(round(fo*R),len(a)//2)
    if nf:a[:nf]*=np.linspace(0,1,nf,dtype='f4')[:,None]
    if ne:a[-ne:]*=np.linspace(1,0,ne,dtype='f4')[:,None]
    bus[start:start+len(a)]+=a
def take(row):
    f,t,speed=row
    d=sf.info(f).duration
    a=sound(f,d,-16,tempo=speed)
    assert np.max(abs(a))>.05 and len(a)>R*.4
    return a,t
print('Preparing 78 takes',flush=True)
with ThreadPoolExecutor(3) as pool:
    for a,t in pool.map(take,dialogue):put(a,t,.006,.012)
# Ease the score up in the pauses. Use a short overlap at act boundaries.
envelope=np.ones(math.ceil(total*100)+5,dtype='f4')
for start,end,_ in caps:envelope[round(start*100):round(end*100)]=.69
envelope=np.convolve(np.pad(envelope,46,mode='edge'),np.hanning(93)/46,mode='valid')
music=['Dreams_Become_Real','Floating_Cities','Teller_of_the_Tales','Water_Prelude','Lightless_Dawn','Ether_Vox','Achaidh_Cheide','Comfortable_Mystery_4','Dreamer','Dreams_Become_Real']
for j,(track,i,k) in enumerate(zip(music,indices,indices[1:]+[86])):
    t=max(0,S[i]-1.24);d=min(total,S[k]+1.24)-t
    print('SCORE',track,round(t,2),round(d,2),flush=True)
    a=sound(track+'.mp3',d,-25.9 if j not in (2,6) else -27.5,offset=18 if not j else 0,loop=True)
    a*=np.repeat(envelope[round(t*100):round(t*100)+math.ceil(d*100)+2],480)[:len(a),None]
    if j==0:
        a[int(25.75*R):int(26.85*R)]*=.14
    put(a,t,.45 if not j else 2.48,2 if j==9 else 2.48)
def effect(name,start,duration,level,fade=.14,tempo=1):
    a=sound(name+'.mp3',duration*tempo,level,tempo=tempo,loop=duration>6)
    assert np.max(abs(a))>.0001,name
    put(a,start,min(.045,fade),fade)
for cue in [
 ('heartbeat',0,2.72,-32),('amb_jungle',2.82,4.8,-35),('cloth_rustle',3.18,1,-31),
 ('amb_meadow',5.18,3.4,-35),('bird_flutter',6.48,.96,-30),
 ('splash',8.44,1.28,-29),('amb_underwater',8.8,5.3,-31),('bubbling',9.21,1.9,-32),
 ('whale_song',10.78,3.17,-27),('amb_meadow',13.87,7.21,-36),('stone_scrape',16.1,1.56,-34),
 ('stone_tap',17.61,.55,-28),('stone_tap',18.54,.48,-28),('fire_whoosh',19.33,.95,-28),
 ('amb_campfire',19.45,2.21,-30),('shimmer',21.38,2.34,-35),('whoosh_soft',24.49,1.18,-34)]:effect(*cue)
def hit(i,v,name,dur,db,tempo=1):
    effect(name,S[i-1]+v*(S[i]-S[i-1]),dur,db,tempo=tempo)
def bed(i,k,name,db):
    effect(name,S[i-1],S[k]-S[i-1],db,1.04)
bed(17,25,'amb_jungle',-35)
bed(26,30,'amb_meadow',-36)
bed(31,38,'amb_underwater',-33)
bed(39,45,'amb_underwater',-35)
bed(48,49,'amb_wind_cold',-34)
bed(50,54,'amb_underwater',-33)
bed(57,58,'amb_wind_cold',-35)
bed(59,60,'amb_meadow',-36)
bed(62,63,'amb_fire_large',-32)
bed(68,69,'amb_campfire',-32)
bed(70,72,'amb_city_night',-36)
bed(81,81,'amb_industrial',-36)
bed(82,82,'amb_city_night',-36)
for row in [
(15,.03,'shimmer',2,-33),(18,.44,'whoosh_soft',1,-32),(20,.14,'bird_flutter',1.42,-28),(20,.68,'bird_flutter',1.1,-31,.84),
(21,.71,'stone_scrape',.86,-35),(22,.24,'bone_crack',.58,-28,1.3),(22,.61,'bone_crack',.58,-31,1.1),(23,.26,'cloth_rustle',1,-30),
(24,.57,'heartbeat',2,-31),(25,.25,'bird_flutter',1.33,-25),(26,.1,'whoosh_soft',1,-29),(27,.23,'bird_flutter',1.2,-30,.77),
(28,.46,'whoosh_rise',1.23,-28),(29,.35,'whoosh_soft',.89,-29),(30,.49,'splash',1.39,-27),
(31,.08,'bubbling',1.88,-32),(32,.59,'bubbling',1.4,-33),(33,.28,'whale_song',4,-27),
(35,.43,'bubbling',2,-33),(36,.39,'shimmer',1.9,-33),(37,.12,'whale_song',3.7,-28,1.14),
(39,.38,'bubbling',2,-31),(40,.3,'steam_hiss',1.56,-34,.8),(43,.39,'bubbling',1.5,-34),(44,.46,'click',.33,-30),
(45,.49,'bubbling',2.33,-30),(47,.14,'whoosh_soft',1,-33),(48,.54,'amb_hum',3.7,-33),(49,.26,'steam_hiss',1.9,-30),
(50,.46,'bubbling',1.63,-33),(51,.14,'amb_hum',3,-34),(52,.07,'click',.34,-27),(53,.32,'shimmer',2,-33),
(54,.25,'glass_crack',.66,-27),(54,.46,'glass_crack',.7,-31,.74),(55,.08,'whoosh_soft',.98,-30),
(60,.09,'hooves',3.2,-33,.86),(60,.57,'bison_huff',1.45,-30),(61,.50,'thunder',5,-25),(61,.64,'fire_whoosh',1.36,-31),
(63,.12,'hooves',4.1,-27,1.16),(64,.26,'amb_campfire',4.6,-31),(65,.37,'stone_scrape',1.62,-31),
(66,.72,'cloth_rustle',.76,-32),(67,.08,'stone_tap',.52,-25),(68,.095,'stone_tap',.52,-26),(68,.27,'fire_whoosh',1.24,-27),
(69,.94,'stone_tap',.54,-30),(70,.41,'shimmer',1.9,-35),(72,.24,'click',.41,-31),(74,.38,'whoosh_soft',.82,-32),
(75,.42,'shimmer',2,-32),(76,.21,'thunder',4,-33,.81),(77,.17,'amb_jungle',4.8,-33),
(78,.38,'amb_hum',4,-34),(79,.34,'amb_wind_cold',4.4,-37),(80,.46,'whoosh_soft',1.2,-34),
(83,.61,'click',.46,-29),(84,.14,'shimmer',1.9,-31),(86,.58,'shimmer',2.3,-35)]:hit(*row)
print('Mastering stereo',flush=True)
bus.tofile('bus.raw')
ff('-f','f32le','-ar',R,'-ac',2,'-i','bus.raw','-af','loudnorm=I=-14:TP=-2:LRA=9,aresample=48000,apad,atrim=end_sample='+str(L),'-c:a','aac','-b:a','224k','master.m4a')
film=out/'First-Light-Full.mp4'
ff('-f','concat','-safe',0,'-i','order.txt','-i','master.m4a','-i','chapter.txt','-map','0:v:0','-map','1:a:0','-map_chapters','2','-metadata','title=First Light | What If Life Exists on Other Planets?','-c','copy','-movflags','+faststart',film)
tracks=meta(film)
(qc/'streams.json').write_text(json.dumps(tracks,indent=2))
assert int(tracks[0]['nb_frames'])==frames[-1] and tracks[0]['r_frame_rate']=='30/1'
assert all(abs(float(track['duration'])-total)<.06 for track in tracks[:2])
assert tracks[1]['channels']==2 and tracks[1]['sample_rate']=='48000'
print('FINAL',frames[-1],total,film.stat().st_size,flush=True)
