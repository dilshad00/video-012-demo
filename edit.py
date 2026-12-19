import subprocess as sp, json, pathlib
from pathlib import Path
def run(*args):
    sp.run(['ffmpeg','-y','-v','error',*args],check=True)
def stamp(s):
    a=round(s*1000)
    return f'00:00:{a//1000:02},{a%1000:03}'
caps=[(.27,1.62,'Somewhere in the universe,'),(1.62,3.25,'a creature may be opening its eyes'),(3.25,4.84,'for the very first time.'),(5.2,7.17,'Above it, two suns are rising.'),(7.65,10.42,'Across an ocean thousands of kilometres away,'),(10.5,12.1,'something bigger than a blue whale'),(12.1,13.35,'is waking up.'),(13.85,15.54,'And on another planet,'),(15.65,17.44,'beneath a sky that never gets dark,'),(17.6,19.1,'an intelligent species may have'),(19.1,20.95,'just discovered fire.'),(21.3,23.79,'But what if, at this very moment,'),(23.9,25.86,'somewhere among the stars…'),(26.85,28.65,'something is looking for us?')]
Path('First-Light.srt').write_text(''.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{line}\n\n' for j,(a,b,line) in enumerate(caps)))
Path('order.txt').write_text(''.join(f"file 'cut{i:02}.mp4'\n" for i in range(14)))
run('-f','concat','-safe','0','-i','order.txt','-c','copy','film.mp4')
import numpy as np
bus=np.zeros((30*48000,2),dtype='<f4')
def add(name,start,duration,target,offset=0,fade=.18,tempo=1,boost=''):
    print(name,start,flush=True)
    fx=f'atempo={tempo},aresample=48000,aformat=channel_layouts=stereo,apad=pad_dur=0.4,loudnorm=I={target}:TP=-2:LRA=8,aresample=48000,afade=t=in:d={min(fade,.05)},afade=t=out:st={max(.01,duration/tempo-fade)}:d={fade}{boost}'
    buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-ss',str(offset),'-t',str(duration),'-i',name,'-af',fx,'-ac','2','-f','f32le','-'],timeout=18)
    data=np.frombuffer(buf,dtype='<f4').reshape(-1,2)
    pos=round(start*48000)
    clip=data[:len(bus)-pos]
    print('peak',float(np.max(np.abs(clip))))
    bus[pos:pos+len(clip)]+=clip
for i,t in enumerate([.27,5.2,7.65,13.85,21.3,26.85]):
    add(f'take{i}.wav',t,9,-16,fade=.009,tempo=1.03)
add('Dreams_Become_Real.mp3',0,30,-28,18,1.25,boost=",volume='if(between(t,25.7,26.85),0.09,if(gt(t,28.4),1.6,1))':eval=frame")
for cue in [
 ('heartbeat',0,2.72,-32),('amb_jungle',2.82,4.8,-35),('cloth_rustle',3.18,1,-31),
 ('amb_meadow',5.18,3.4,-35),('bird_flutter',6.48,.96,-30),
 ('splash',8.44,1.28,-29),('amb_underwater',8.8,5.3,-31),('bubbling',9.21,1.9,-32),
 ('whale_song',10.78,3.17,-27),('amb_meadow',13.87,7.21,-36),('stone_scrape',16.1,1.56,-34),
 ('stone_tap',17.61,.55,-28),('stone_tap',18.54,.48,-28),('fire_whoosh',19.33,.95,-28),
 ('amb_campfire',19.45,2.21,-30),('shimmer',21.38,2.34,-35),('whoosh_soft',24.49,1.18,-34)]:
    add(cue[0]+'.mp3',*cue[1:])
bus.tofile('bus.raw')
run('-f','f32le','-ar','48000','-ac','2','-i','bus.raw','-af','loudnorm=I=-14:TP=-1.7:LRA=8,aresample=48000','mix.wav')
print('Encoding video')
vf="subtitles=First-Light.srt:force_style='FontName=DejaVu Sans,FontSize=14,Bold=1,PrimaryColour=&H00F0F9FF,OutlineColour=&H001F0B10,BorderStyle=1,Outline=1.2,Shadow=0.6,MarginV=14',drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='LIFE ON OTHER PLANETS':fontsize=61:fontcolor=0xffedc6:borderw=4:bordercolor=0x0b1020:x=(w-tw)/2:y=852:alpha='clip((t-28.65)*4,0,1)',fade=t=out:st=29.69:d=0.31"
run('-i','film.mp4','-i','mix.wav','-vf',vf,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','224k','-t','30','-movflags','+faststart','First-Light.mp4')
