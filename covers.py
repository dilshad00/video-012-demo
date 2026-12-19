"""Draw custom title cards from the episode's pixel models in the channel renderer."""
from worlds import *
from episode import star,acacia,grass,sailback
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
out=Path('covers');out.mkdir(exist_ok=True)
def planet(x,y,r):
    data=dict(id='cover',fps=30,prewarm=0,duration=2,seed=87,
      layers=[dict(type='otherworld',id='space',parallax=1,shot=12,z=0),
              dict(type='earth',id='home',parallax=1,radius=[[0,r],[2,r]],x=x,y=y,spin=.055,lights=1,clouds=.75,sun=[-.8,-.38,.48])],
      camera=dict(zoom=[[0,1],[2,1]],x=[[0,0],[2,0]],y=[[0,0],[2,0]]),
      post=dict(bloom=dict(threshold=218,intensity=.37,radius=3),vignette=.18,grain=0))
    Path('globe.json').write_text(json.dumps(data))
    st=RenderSettings.from_quality('final',preset='veryfast')
    sc=load_scene('globe.json',st);fr=FrameRenderer(sc,st)
    sc.step(.48,1/30)
    return pg.transform.scale(fr.render(),(480,270))
def draw(kind):
    s=pg.Surface((480,270))
    if kind in 'AD':
        s=planet(361,101,82) if kind=='A' else planet(366,132,99)
    p=Pen(s,1,0,0)
    if kind in 'AD':
        glow(p,94,120,230,'#962154');glow(p,242,114,160,'#522ca1')
        glow(p,305,39 if kind=='A' else 57,40,'#46bcff')
        x,y,k=(144,114,3.27) if kind=='A' else (133,150,3.91)
        sage(p,1,.8,8,6.5,(k,x-186*k,y-88*k),tools=False)
    elif kind=='B':
        seascape(p,1,.6,7)
        leviathan(p,.8,.98,6,(154,171,4.64))
        fish(p,125,189,1.54,2)
        for j in range(14):
            a=99+9*sin(j*6);b=167-j*4
            p.ellipse('#9cfaff',a,b,1+j%2,1+j%2)
        glow(p,104,183,48,'#bf711b')
        glow(p,334,119,41,'#7a3b0d')
    elif kind=='C':
        gradient(p,['#291846','#b24272','#ff9067','#ffe4a0','#a93849'])
        star(p,302,192,44);star(p,394,170,21)
        for j in range(3):ridge(p,211+24*j,71+j,['#a84354','#6d2951','#2a1539'][j],'#f48952')
        q=pg.Surface((480,270),pg.SRCALPHA)
        hatch(Pen(q,1,0,0),1,.89)
        s.blit(pg.transform.scale(q,(960,540)),(-378,-71))
        for j in range(5):wing(p,302+j*25,144+10*sin(j*2),.31,j,'#54223b')
        scatter(p,2,'#fff2bb',54)
    elif kind=='H':
        gradient(p,['#1b234e','#ad4054','#ffb261','#f6ae44','#6a2233'])
        star(p,301,96,73)
        ridge(p,156,2,'#853046','#d75739')
        for j in range(7):acacia(p,33+j*72,171,.71,j)
        p.rect('#8f3631',-5,179,495,100)
        sailback(p,252,237,1.87,.13,False)
        for j in range(80):grass(p,6*j,260+6*sin(j),1.6,j)
    return s
def panels():
    a,b,c=draw('C'),draw('H'),draw('B')
    s=pg.Surface((480,270))
    for y in range(270):
        x=179-y//6;z=x+162
        s.blit(a,(0,y),(47,y,x,1))
        s.blit(b,(x,y),(x+18,y,162,1))
        s.blit(c,(z,y),(z-74,y,480-z,1))
        for X in (x,z):
            s.fill('#0c0d23',(X-4,y,7,1));s.fill('#fff8cd',(X-2,y,3,1))
    return s
def letters(canvas,words,box,colors):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',244)
    x,y,w,h=box
    layer=Image.new('RGBA',(3300,410));d=ImageDraw.Draw(layer)
    pos=25
    for txt,c in zip(words,colors):
        d.text((pos,285),txt,font=font,anchor='ls',fill=c,stroke_width=18,stroke_fill='#080718')
        pos+=font.getlength(txt)+48
    tile=layer.crop(layer.getbbox()).resize((w,h),Image.Resampling.LANCZOS)
    shadow=Image.new('RGB',(w,h),'#0a0719')
    canvas.paste(shadow,(x+3,y+8),tile);canvas.paste(tile,(x,y),tile)
layouts=[('A','Can-they-see-us'),('B','Ocean-giant'),('C','Alien-life'),('D','The-observer'),('E','Three-worlds')]
gold='#ffdd25';white='#fffdf5'
for k,name in layouts:
    s=draw(k) if k!='E' else panels()
    im=Image.frombytes('RGB',s.get_size(),pg.image.tobytes(s,'RGB')).resize((1280,720),Image.Resampling.NEAREST)
    if k=='A':letters(im,['CAN THEY','SEE US?'],(45,505,1174,166),[white,gold])
    if k=='B':
        letters(im,["THAT'S"],(42,64,500,142),[white])
        letters(im,["ALIVE?"],(30,209,539,180),[gold])
    if k=='C':
        letters(im,['ALIEN'],(687,44,535,137),[white])
        letters(im,['LIFE?'],(670,179,576,170),[gold])
    f=out/f'{k}-{name}.jpg';im.save(f,quality=96,subsampling=0)
    assert f.stat().st_size<2000000 and Image.open(f).size==(1280,720)
board=Image.new('RGB',(1000,3*313+16),'#0e1120')
for j,(k,name) in enumerate(layouts):
    x=12+j%2*496;y=12+j//2*313
    a=Image.open(out/f'{k}-{name}.jpg')
    board.paste(a.resize((480,270),Image.Resampling.LANCZOS),(x,y))
    ImageDraw.Draw(board).text((x+1,y+274),k+'    '+name.replace('-',' '),font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18),fill=white)
    if j<4:board.paste(a.resize((230,129),Image.Resampling.LANCZOS),(508+j%2*242,638+j//2*140))
board.save(out/'Preview.jpg',quality=94,subsampling=0)
