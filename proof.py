from worlds import *
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from html import escape
out=Path('review')
out.mkdir(exist_ok=True)
times=json.load(open('frames.json'))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',21)
acts=[]
for line in Path('beats.txt').read_text().splitlines():
    if line.startswith('# '):acts.append((line[2:],[]))
    elif line:acts[-1][1].append(line.split('|'))
assert [len(rows) for title,rows in acts]==[14]+[8]*9
def still(i,u):
    n=times[i+1]-times[i] if i<14 else 195
    sc,fr=setup(i,n)
    sc.step(u*n/30,1/30)
    s=fr.render()
    assert s.get_size()==(1920,1080)
    return Image.frombytes('RGB',s.get_size(),pg.image.tobytes(s,'RGB'))
def board(name,n):
    im=Image.new('RGB',(1488,70+((n+2)//3)*307),'#0b1122')
    d=ImageDraw.Draw(im);d.text((16,17),name,font=bold,fill='#fff0cc')
    return im
def put(sheet,j,img,label):
    x=12+492*(j%3);y=58+307*(j//3)
    sheet.paste(img.resize((480,270),0),(x,y))
    ImageDraw.Draw(sheet).text((x+2,y+276),label,font=font,fill='#daf8ff')
def save(img,name):
    img.save(out/(name+'.jpg'),quality=93,subsampling=0)
page="""<!DOCTYPE html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1"><title>First Light · Storyboard</title>
<style>body{background:#0c1020;color:#f4efdf;font:17px/1.45 system-ui;margin:auto;padding:2vw;max-width:1500px}h1{font-size:clamp(32px,5vw,72px);margin-bottom:0}p{max-width:72ch}a{color:#95e4dc}nav{display:flex;flex-wrap:wrap;gap:12px}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(425px,100%),1fr));gap:24px}figure{margin:0}img{width:100%;display:block}b{display:block;color:#ffca84;margin:.4em 0}h2{padding-top:1em;border-top:1px solid #313850}summary{cursor:pointer;color:#95e4dc;padding:9px 0}small{color:#b2b7cb}button{background:#173441;color:white;border:1px solid #65beba;padding:9px;font:inherit;cursor:pointer}</style>
<h1>First Light</h1><p>What if life exists on other planets? · Visual draft 05</p>
<p>Open a frame at full size. Use the shot number to request a change. Each sequence shows three poses in time order. The words are draft story cues. All wildlife and the probe mission are imagined.</p>
<nav><a href="focus.jpg">Redrawn scenes</a><a href="herd.jpg">Herd study</a><a href="hands.jpg">Hands &amp; contact</a><a href="motion.jpg">Creature movement</a><a href="map.jpg">All 86 shots</a>"""
page+=''.join(f'<a href="#a{j}">{j:02} {escape(a)}</a>' for j,(a,_) in enumerate(acts))
page+='</nav><p><button onclick="document.querySelectorAll(\'details\').forEach(d=>d.open=!d.open)">Toggle all pose strips</button></p>'
index=Image.new('RGB',(1620,10*132),'#0b1122')
i=0
for act,(name,rows) in enumerate(acts):
    sheet=board(f'FIRST LIGHT    /    {act:02}    {name}',len(rows))
    page+=f'<h2 id="a{act}">{act:02} · {escape(name)} &nbsp; <a href="act{act}.jpg">Sheet</a> &nbsp; <a href="#">↑</a></h2><section>'
    for j,(title,cue) in enumerate(rows):
        tag=f'S{i+1:02}';print(tag,title,flush=True)
        poses=Image.new('RGB',(1440,270))
        key={0:.86,1:.88,6:.88,9:.351,10:.68,13:.91,65:.81,66:.72,67:.90}.get(i,.54)
        for col,u in enumerate([.13,key,.94]):
            image=still(i,u)
            poses.paste(image.resize((480,270),0),(480*col,0))
            if col==1:
                save(image,tag)
                put(sheet,j,image,tag+'   '+title)
                x=i%9*180;y=i//9*132
                index.paste(image.resize((176,99),0),(x,y))
                ImageDraw.Draw(index).text((x,y+101),tag,font=font,fill='#ffcca4')
        save(poses,tag+'-poses')
        page+=f'<figure><a href="{tag}.jpg"><img loading="lazy" src="{tag}.jpg" alt="{escape(title)}"></a><figcaption><b>{tag} · {escape(title)}</b>{escape(cue)}</figcaption><details><summary>Three poses</summary><a href="{tag}-poses.jpg"><img loading="lazy" src="{tag}-poses.jpg"></a></details></figure>'
        i+=1
    page+='</section>'
    save(sheet,f'act{act}')
save(index,'map')
for j in range(3):
    seq=Image.new('RGB',(1620,10*118),'#0b1122')
    for n in range(30):
        i=j*30+n+1
        if i>86:break
        x=n%3*540;y=n//3*118
        seq.paste(Image.open(out/f'S{i:02}-poses.jpg').resize((528,99)),(x,y))
        ImageDraw.Draw(seq).text((x,y+98),f'S{i:02}',font=font,fill='#ebc76d')
    save(seq,'strip'+str(j))
for title,name,rows in [('FIRST LIGHT    /    New environments and creature designs','focus',[48,51,53,59,60,61,70,71,72,81,82,83]),('THE LONG SUNSET    /    Three phases of the stride','herd',[60,60,60,63,63,63])]:
    sheet=board(title,len(rows))
    for j,n in enumerate(rows):
        u=[.18,.54,.91][j%3]
        im=still(n-1,u) if name=='herd' else Image.open(out/f'S{n:02}.jpg')
        put(sheet,j,im,f'S{n:02}    '+(f'{u:.0%}' if name=='herd' else [v[0] for _,a in acts for v in a][n-1]))
    save(sheet,name)
for name,head,seq in [('hands','FIRE-MAKER    /    Lift, strike, recoil, catch',[(9,(v-112/30)*30/73) for v in [4.13,4.38,4.47,4.52,4.585,4.68,5.27,5.45,5.52,5.7,5.92,6.1]]),('motion','MOTION    /    Shell, gliding, fins, gait and strike',[(j,u) for j in [1,24,7,59,9] for u in [.21,.49,.84]])]:
    sheet=board(head,len(seq))
    for j,(idx,u) in enumerate(seq):
        img=still(idx,u)
        if name=='hands':
            img=img.crop((535,444,1463,966))
            label=f'{j+1:02}    /    {112/30+u*73/30:.3f} s into the action'
        else:label=f'S{idx+1:02}    /    {u:.0%}'
        put(sheet,j,img,label)
    save(sheet,name)
(out/'index.html').write_text(page+'</html>',encoding='utf8')
(out/'REVIEW.md').write_bytes(Path('REVIEW.md').read_bytes())
assert len(list(out.glob('S??.jpg')))==len(list(out.glob('S??-poses.jpg')))==86
assert not list(out.glob('*.mp4'))
for f in out.glob('S??.jpg'):
    with Image.open(f) as frame:
        assert frame.size==(1920,1080)
        frame.verify()
