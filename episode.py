"""First Light. Episode sets, with native 480 x 270 coordinates."""
from worlds import *
import colorsys

night='#0b1026'; warm='#fff2ac'
def star(p,x,y,s):
    glow(p,x,y,s*4,'#ba4b1b');p.circle('#ffb43e',(x,y),s)
    p.circle('#fff7c6',(x,y),s*.94)
    for j in range(int(s*3)):
        a=j*2.4;v=s*(.3+.62*abs(sin(j*3)))
        p.rect('#ffdfa0',x+v*cos(a),y+v*sin(a),1+j%4,1)

@lru_cache(32)
def sphere(R,kind):
    a,b=np.mgrid[-R:R+1,-R:R+1]/R
    z=np.sqrt(np.clip(1-a*a-b*b,0,1))
    q=a+z*.5
    noise=np.random.default_rng(16).normal(0,.042,a.shape)
    f=sum(np.sin(q*j+np.sin(b*j*1.2))*np.sin(b*j*.91-q*2)/j for j in [4,8,13,22,38,57,98])
    band=np.sin(b*33+f*4)+.5*np.sin(b*76+q)+noise*3
    base=np.zeros((*a.shape,3))
    if kind=='ice':
        base[:]=[169,208,238];base[np.abs(np.sin(18*q+11*b+3*np.sin(b*6)+f*3))<.09]=[126,80,93]
    elif kind=='gas':base[:]=[219,148,105];base+=(band*38)[:,:,None]
    elif kind=='ember':base[:]=[182,73,48];base[f>.13]=[232,142,72];base[a>.18]=[125,174,223]
    else:
        base[:]=[17,93,161];base[f>.015]=[37,139,112];base[f>.135]=[181,155,86]
        base[np.abs(b)>.82]=[210,242,250]
        base[(band>1.02)&(f<.08)]=[166,217,242]
    l=np.maximum(0,-a*.83-b*.39+z*(.09 if kind=='ember' else .39))
    out=base*(.075+l**.68+noise+f*.34)[:,:,None]+[6,9,26]
    out+=((1-z)**4*(.23+l))[:,:,None]*[122,207,251]
    surf=pg.Surface(a.shape,pg.SRCALPHA)
    pg.surfarray.pixels3d(surf)[:]=np.clip(out,0,255)
    pg.surfarray.pixels_alpha(surf)[:]=(a*a+b*b<=1)*255
    return surf

def globe(p,x,y,r,kind='blue'):
    p.surf.blit(sphere(r,kind),p.P(x-r,y-r))
def orbit(p,x,y,w,h):
    p.lines('#586084',[(x+w*cos(i*.03142),y+h*sin(i*.03142)) for i in range(201)])

def flower(p,x,y,k,t):
    g=Rig(p,x,y,k,sin(t)*.07)
    g.leaf((0,100),(0,0),5,'#1b2439','#419382',-8)
    for d in (-1,1):
        for j in range(4):g.leaf((0,76-11*j),(d*(56-7*j),38-15*j),10,'#126070','#5acda0',d*7)
    for j in range(16):
        a=2.4*j;v=(26+j%5*3)*(.91+.09*sin(t+j*.16))
        g.leaf((0,0),(cos(a)*v,sin(a)*v),7,'#96235f' if j<8 else '#e05171','#ffc26c',3)
    for j in range(48):
        r=sqrt(j)*1.6;g.dot('#ffe79b' if j%3 else '#bc4d43',r*cos(2.4*j),r*sin(2.4*j),1.6)
    glow(p,x,y,k*37,'#ff632a')
def bough(p,t):
    g=Rig(p,0,0)
    for j in range(3):g.leaf((-140,243+j*7),(352-j*53,159+j*18),32-j*6,['#1b102a','#4f1e38','#893447'][j],'#c65b4b',-7)
    for j in range(36):
        x=8*j;y=181-29*sin(j*.051)
        g.leaf((x,y+18),(x-20,y+9*sin(j)),5,'#301533','#d85b3f',4)
    for j in range(9):
        x=24*j;p.lines('#662546',[(x+7*sin(q*.14+t),207-x*.14+q) for q in range(81)],2)
def fledgling(p,x,y,k,t,pose=0):
    g=Rig(p,x,y,k,[-.06,-.14,.24,.02][pose])
    ink='#35122f';red='#aa3435';sun='#ffb148'
    def fan(d):
        a=sin(t*4.4-.28*d);v=cos(t*4.4-.28*d)
        if pose==2:a=-.29;v=.52
        if pose==3:a=.46;v=-.19
        # Bend the wrist on recovery and allow the primaries to follow.
        elbow=(-18,-5-24*a)
        wrist=(-39+21*d,-8-46*a+8*v)
        g.leaf((7,1),elbow,11,ink,red,-4)
        g.leaf(elbow,wrist,9,red,sun,4)
        for j in range(11):
            q=j/10;w=1-q
            base=(w*wrist[0]+q*6,w*wrist[1]+q*3)
            tip=(base[0]-42+12*q,base[1]-a*(29-9*q)+v*11*w+7*q)
            g.leaf(base,tip,5,ink if d else red,'#e47338' if d else sun,3)
        g.leaf((10,-2),wrist,7,'#e55a2e','#ffdd73',5)
    if pose:fan(1)
    for j in range(4):g.leaf((-20,4),(-92-5*j,8+j*3+5*sin(t-j*.34)),4,ink,'#f57133',-4)
    g.leaf((-54,2),(32,-4),18,ink,red,-3)
    g.leaf((-27,10),(35,-7),9,'#f2803d','#ffdf8c',7)
    if not pose:
        for j in range(2):
            X=-22+j*28
            g.line(ink,(X,7),(X+7,17),(X,28),(X+12,29),w=4)
            g.line(sun,(X,26),(X+9,27),(X+13,30),w=2)
        for j in range(6):g.leaf((10,-9+j*2),(-62+j*4,-4+j*4),5,red,sun,3)
    else:fan(0)
    n=-7-15*(pose==0)+1.6*sin(t*3)
    g.leaf((5,12),(32,n-9),13,red,sun,4)
    for j in range(6):g.leaf((30,n),(2-j,n-23+j*5+2*cos(t*4-j)),4,ink,'#ff7540',4)
    g.dot(ink,32,n,19,15);g.dot('#e76637',33,n-1,17,13)
    g.leaf((26,n+6),(60,n+2),7,'#ffdc99',sun,1)
    g.line(ink,(40,n+5),(56,n+4),(59,n+6),w=2)
    g.dot(ink,36,n-1,7,6);g.dot('#41cabb',37,n-1,4);g.dot(night,38,n-1,2,4);g.dot('#ffffff',39,n-3,1)
def sky(p,t,u,b):
    if b<2:
        cosmos(p,t,u,11)
        if b==0:
            star(p,126,116,43);star(p,210,94,17);globe(p,441-u*24,224,168)
        else:
            orbit(p,237,130,61,24);orbit(p,237,130,208,85)
            star(p,237-61*cos(t*.45),130-24*sin(t*.45),24);star(p,237+61*cos(t*.45),130+24*sin(t*.45),12)
            globe(p,237+208*cos(1+u*.9),130+85*sin(1+u*.9),27)
        return
    if b in [3,4]:
        gradient(p,['#0a0c28','#44225a','#ef6571','#321044'])
        star(p,323,95,49);p.circle('#251239',(300+46*u,94),46)
        for j in range(3):ridge(p,163+35*j,j+9,['#653162','#381742','#151328'][j],'#b3466c')
        woods(p,225,1.4,8,'#1c1128','#602056')
        if b==4:
            for x,y,k in [(51,150,1.5),(379,192,1.3),(189,132,2.2)]:flower(p,x,y,k,t+x)
            scatter(p,t,'#ffe05c')
        else:
            for j in range(12):wing(p,54+22*j+u*70,86+14*sin(j*3.7),.44,t+j,night)
        return
    skyland(p,t,u,1 if b in [6,7,8,9,10] else 2)
    if b==2:
        for j in range(3):spire(p,153+52*j,204,33,76-j*20,'#41234b','#af5361')
        for j in range(6):flower(p,46+74*j,213+15*cos(j),.42,t)
    if b==5:
        for j in range(6):fledgling(p,40+j*62+60*u,94+30*sin(j),.38+j*.041,t+j,1)
    if b==11:
        gradient(p,['#43296a','#ce506c','#ffc18e','#664778'])
        for j in range(15):cloud(p,(j*115-t*9)%610-50,41+19*(j%10),43+j*4,'#bc507b','#ffad83')
        for j in range(3):ridge(p,205+23*j,8+j,'#4a2859','#995271')
    if b==13:
        gradient(p,['#241939','#563862','#d27469','#ffc999'])
        for j in range(6):
            spire(p,9+j*93,293,38,115+92*cos(j*1.21),'#2d173e','#9c4f70')
        p.rect('#296884',-50,223,560,90)
        for j in range(170):p.rect('#ffa989',234+252*sin(j*5),225+48*cos(j),3+j%12,1)
    if b in [6,7]:
        bough(p,t)
        for j in range(3):
            x=137+j*54;y=143-12*sin(j*2)
            p.ellipse('#14213b',x,y,30,40);p.ellipse('#2e898d',x+2,y-3,27,36)
            p.ellipse('#86e8c3',x+9,y-8,17,29)
            for q in range(20):p.ellipse('#287580',x+18*cos(q),y+24*sin(q*8),2,1)
        if b==7:
            p.lines('#210c2a',[(245,89),(239,115),(251,119),(241,128),(256,130),(248,145+13*u)],3)
            fledgling(p,139,69,.85,t,3)
    if b==8:hatch(p,t,.8)
    if b in (9,10):
        bough(p,t);fledgling(p,194 if b==9 else 196+95*ease(u),120 if b==9 else 142-31*ease(u),1.3 if b==9 else 1.04,t,0 if b==9 else 1)
        if b==9:flower(p,87,110,.7,t)
    if b>=11:
        if b==12 or b==13:
            for j in range(3):wing(p,132+u*139+j*72,67+20*sin(j),1.4-.3*j,t*.7+j,night)
        if b==14:
            for j in range(4):spire(p,88*j,202,29,87+44*sin(j),'#402043','#ce5458')
        if b==15:
            p.rect('#177590',-30,166,550,130)
            for j in range(220):p.rect('#76dcda',240+256*sin(j*4),167+j*.55,4+j%16,1)
            for j in range(26):p.ellipse('#ecffdd',201+j*3,165+6*sin(j)-sin(j*.12)*j*.66,4,2)
        fledgling(p,148+176*u,[138,136,83+90*u,132,142][b-11],[1.42,.78,1.12,.88,1.23][b-11],t,2 if b==13 else 3 if b in (11,15) else 1)
    if b not in (11,13,15):garden(p,t)
    scatter(p,t,'#ffdda8',45)
def shrimp(p,x,y,k,t):
    g=Rig(p,x,y,k,.14*sin(t*4))
    for j in range(8):
        X=8*j-29;Y=.012*X*X+2*sin(t*4-j*.46)
        g.leaf((X,Y),(X-8+4*sin(t*6-j),Y+18),1.8,'#ff6b6a','#ffd086',3)
        g.dot('#84365e',X,Y,8,10);g.dot('#fc7452',X,Y-3,7,7);g.dot('#ffcf94',X+2,Y-7,5,2)
    g.dot('#150e28',29,0,4);g.dot('white',30,-1,1)
    for d in [-1,1]:
        g.leaf((26,2),(71,-15+12*d+5*cos(t)),1,'#ffb178','#ffefcf',-8)
        g.leaf((-31,10),(-48,12+9*d),5,'#bf3666','#ffbc77',3)
def vent(p,x,y,k,t):
    g=Rig(p,x,y,k)
    r=random.Random(int(x))
    for j in range(80):
        v=(j/80+t*.16)%1
        g.dot('#0b1930' if j%4 else '#132842',r.uniform(-9,9)+20*sin(v*5)*v,-96-150*v,5+14*v,8+20*v)
    for j in range(24):
        X=r.uniform(-41,41);Y=-100+abs(X)*1.92+r.uniform(-12,7)
        g.poly('#10182d',(X-10,0),(X-5,Y),(X+6,Y-2),(X+11,0))
        g.leaf((X+5,Y),(X+6,0),4,'#315168','#629281',1)
        g.dot('#cf7732',X,Y,6,3);g.dot('#ffe585',X,Y-1,4,1)
    glow(p,x,y-96*k,38*k,'#b14314')
def micro(p,t,b):
    gradient(p,['#061128','#11435a','#182444','#071024'])
    r=random.Random(123+b)
    for j in range(55):
        x=r.uniform(-15,497);y=r.uniform(-10,276)
        k=r.uniform(.08,.56)
        if j==54:x,y,k=224+15*sin(t),126,1.75
        g=Rig(p,x,y,k,j*.53+sin(t*.55+j)*.27)
        c='#ef9857' if b==1 else '#55e5ae'
        for d in range(6):
            g.line(c,*[(-34-i*4,d*5-13+6*sin(.43*i-t*5+d*.4)) for i in range(18)])
        g.leaf((-58,0),(58,0),26,c,warm,2)
        g.leaf((-55,0),(55,0),23,'#195065','#247e88',2)
        for z in range(33):
            g.dot(c,36*sin(z*7),14*cos(z*3),1+z%3,1.2)
        g.line(warm,*[(i*2-34,8*sin(i*.56+t)) for i in range(35)])
    scatter(p,t,'#a8ffe9')
def ocean(p,t,u,b):
    if b in (3,10):micro(p,t,int(b==3));return
    if b==15:
        cosmos(p,t,u,11);globe(p,155,132,100,'ice');star(p,390,78,17);return
    if b<7:seascape(p,t,u,5 if b<=1 else 7)
    else:
        gradient(p,['#0f5270' if b==7 else '#0b132c','#09223b','#04112b','#04091b'])
        for j in range(3):ridge(p,183+j*31,b+j,'#081025','#174259')
        scatter(p,-t,'#85b6c8',215)
    if b==0:
        for j in range(56):
            a=j*2.4+t*.24;v=sqrt(j)*13
            fish(p,232+v*cos(a)*1.6,126+v*sin(a)*.77,.24+.025*(j%9),j+t)
    if b==1:
        fish(p,148+186*u,120,3.96,t);shrimp(p,362,111,.54,t)
    if b in [2,4,5,6]:
        if b==2:leviathan(p,t,.84,6)
        else:
            if b==6:leviathan(p,t,u,7,(146+21*u,68,.46))
            leviathan(p,t,u,7,(66-29*u,139 if b==6 else 110,.85 if b!=4 else 1.23))
        if b==4:
            for j in range(28):shrimp(p,40+130*sin(j),120+72*cos(j*3),.23,t+j)
        if b==5:
            for j in range(55):
                x=37+j*7;y=143+20*sin(j*.12-t);glow(p,x,y,10,'#04a7b6');p.px('#bbfffb',x,y,2)
    if b==7:
        for j in range(4):shrimp(p,83+j*95,25+u*149+j*9,.25+j*.15,t)
    if b in [8,9,11,12,13,14]:
        for j in range(4):vent(p,61+131*j,239,([.56,1.1,.67,.45][j])*(1.42 if b==9 else .64 if b>10 else 1),t)
    if b in [11,12,13]:
        for j in range(52):
            x=9*j+3;y=246-abs(x-239)*.16;h=34+24*sin(j*7)+22*cos(j)
            if b!=11 and abs(x-240)<119:continue
            X=x+6*sin(t+j);Y=y-h
            p.capsule('#bc9b95',(x,y+40),(X,Y),5,3);p.line('#fff4bb',(x,y+32),(X,Y),2)
            for z in range(4):Rig(p,X,Y).leaf((0,1),(-9+5*z,-8-9*sin(j+z)-7),4,'#d02255','#ff7a52',2)
    if b==12:shrimp(p,229,132,2.6,t)
    if b==13:
        g=Rig(p,241,151,1.15)
        for d in (-1,1):
            for j in range(4):
                v=75+j*9+6*sin(t+j)
                g.line('#c26459',(d*24,7),(d*v,-21+j*9),(d*(v+16),46+j*3),w=6)
                g.line('#ffcb80',(d*24,4),(d*v,-24+j*9),(d*(v+16),46+j*3))
            g.leaf((d*28,16),(d*77,-49),13,'#bb3553','#ffb065',-8*d)
            for z in (-1,1):g.leaf((d*77,-45),(d*(58+z*11),-86+8*sin(t*2)),9,'#e34c39','#ffbc79',z*7)
        for j in range(7):g.leaf((-52,j*5-10),(52,j*5-10),16,'#9a2b43','#fb8d51',-14+j*3)
        for d in (-1,1):
            g.line('#ffb357',(d*15,-5),(d*25,-37),w=5);g.dot(night,d*25,-37,7);g.dot(warm,d*24,-39,3)
    if b==14:
        vent(p,289,308,1.84,t)
        for j in range(120):
            v=(j/120+t*.17)%1
            p.ellipse('#65a7b4',289+68*v*sin(j),131-162*v,1+j%3,2)
    if b<7:seabed(p,t)
    else:scatter(p,-t,'#b7cfdd',93)

def probe(p,x,y,k,t):
    g=Rig(p,x,y,k,.07*sin(t))
    g.leaf((-45,0),(47,0),19,'#bd5726','#ffdf87',-3)
    g.dot('#221834',21,-1,18,16);g.dot('#209bb1',24,-3,12,11);g.dot('#cff9ff',30,-7,5,3)
    for j in range(4):
        g.line('#322843',(-29+j*9,-14),(-29+j*9,9),w=3)
    for d in [-1,1]:
        g.leaf((-24,0),(-51,24*d),6,'#a44029','#ffc451',3)
        g.line('#d2dbec',(0,10),(14,29),(42,25+d*3),(49,20+d*9),w=2)
    for j in range(4):g.line('#95c4d9',(34,0),(235,-67+j*52))
    glow(p,x+35*k,y,46*k,'#8ef7ff')
def ice(p,t,u,b):
    cosmos(p,t,u,11)
    if b in (0,1,2):
        globe(p,117,78,116,'gas')
        if b==0:globe(p,311+23*u,148,78,'ice');return
        for j in range(4):ridge(p,146+38*j,2+j,'#294476' if j<2 else '#142954','#9fdbec')
        for j in range(68):
            x=240+249*sin(j*7);y=242+34*cos(j*8)
            g=Rig(p,x,y,1)
            g.poly('#385782',(-18,28),(0,-34-j%19),(12,16))
            g.poly('#87d8f3',(-18,28),(0,-34-j%19),(-6,4))
        if b==2:
            for j in range(440):
                v=(j/440+t*.23)%1;X=291+95*v*cos(j*3);Y=230-205*v
                p.line('#c4f3ff',(X,Y),(X+cos(j)*3,Y-6))
            glow(p,291,214,109,'#a3ffff')
        else:probe(p,316,104+6*sin(t),1,t)
        return
    gradient(p,['#85f1ff','#1768a1','#0b2648','#070a21'])
    for d in [-1,1]:
        r=random.Random(164+d+b*8)
        for j in range(34):
            x=240+d*(120+36*sin(j*.36+b)+13*sin(j*1.5))+22*sin(b);y=j*9-21
            p.poly('#13244b',[(x,y),(240+d*310,y-12),(240+d*310,y+40),(x+26*d,y+42)])
            p.poly('#54b7c9' if j%2 else '#2486b2',[(x,y),(x+d*51,y-4),(x+d*15,y+33)])
            for q in range(7):
                X=x+d*r.randrange(85)
                p.line(r.choice(['#365e9b','#173559','#4b96be']),(X,y),(X+d*14,y+24))
                p.rect('#a5ebff',X,y,r.randrange(1,7),1)
    if b==5:
        for j in range(115):
            x=305+137*sin(j*3);y=131+71*cos(j*11)
            p.ellipse('#80b6c8',x,y,2+j%3,1+j%3)
    if b==6:
        for j in range(7):
            X=318+17*j;Y=149+27*cos(j)
            p.poly('#216d99',[(X-18,290),(X,Y),(X+26,290)])
            p.line('#8ee8f2',(X-18,290),(X,Y),2)
    if b==3:
        for j in range(91):
            x=j*6;h=53+19*sin(j*2)
            p.poly('#bbeeff',[(x-7,-5),(x,h),(x+11,-5)])
        vent(p,231,294,.82,t);probe(p,230,89+45*u,.4,t)
    if b in (4,5,6,7):
        if b==6:
            for j in range(15):
                g=Rig(p,301+31*cos(j),150+58*sin(j),.6,j+t)
                g.leaf((-24,0),(23,0),7,'#57cca7','#fff686',3)
            glow(p,301,150,54,'#208b64')
        if b==7:
            for j in range(27):
                x=191+109*sin(j);y=80+48*cos(j)+23*u
                p.poly('#9edfec',[(x,y),(x+17,y-5),(x+9,y+23)])
        x=196+19*u;y=127+17*sin(u*3)
        p.lines('#e4f8ff',[(x+7*sin(j*.13+t),y-j*2) for j in range(102)])
        probe(p,x,y,[.76,1.82,.84,.52][b-4],t)
    scatter(p,t,'#bae2fe',124)
def storm(p,t):
    for j in range(3):
        pts=[(276+17*sin(k*2+j)+22*cos(k*.22+j),k*8) for k in range(24)]
        p.lines('#fa9efe',pts,3);p.lines('white',pts)
        for X,Y in pts[::4]:glow(p,X,Y,31,'#782267')
def flames(p,x,y,k,t):
    for j in range(24):
        a=x+19*k*cos(j);L=k*(31+15*sin(j*7+t*7))
        p.ribbon(['#e34425','#ff9520','#fff88e'][j%3],[(a+4*sin(t*5+z*.7+j),y-L*z/9) for z in range(10)],[7*k,.2])
    glow(p,x,y-17*k,94*k,'#ff6812')
def village(p,t):
    gradient(p,['#12102a','#77335b','#fe7252','#381737'])
    ridge(p,120,34,'#702855','#f77344')
    for j in range(38):
        x=235+247*sin(j*7);y=134+4*j;w=21+j*.66
        p.rect('#311731',x-w,y-28,w*2,63)
        p.poly('#81313a',[(x-w-6,y-24),(x,y-w-42),(x+w+6,y-24)])
        p.line('#e47a49',(x,y-w-42),(x+w+6,y-24),2)
        p.ellipse('#100e24',x,y+2,8,16)
        for d in [-1,1]:
            p.rect('#ffaf42',x+d*w*.62,y-11,4,8);glow(p,x+d*w*.62,y-7,24,'#ff5514')
        if j%7==0:flames(p,x,y,.53,t+j)
    scatter(p,t,'#ffc25b')
def dusk(p,t,u,b):
    if b==0:
        cosmos(p,t,u,11);globe(p,267,139,109,'ember');star(p,43,48,26);return
    if b==15:village(p,t);return
    if b in (1,2,3,4,5,6,8):
        cold=b==2
        gradient(p,['#061533','#285084','#9de3e2','#0b2956'] if cold else ['#271236','#ac3842','#ffae56','#c75239'])
        if cold:
            for j in range(260):
                x=j*2;Y=54+28*sin(x*.018+t*.3)+12*cos(x*.04)
                p.line('#27808b',(x,Y),(x,Y-30-20*sin(j*.3)))
                p.px('#7cffe3',x,Y,2)
        else:star(p,354,92,78 if b==1 else 38)
        for j in range(4):ridge(p,125+31*j,9+b+j,['#587fb2','#32558d','#1f3560','#102344'][j] if cold else ['#ae4342','#903542','#602142','#291331'][j],'#b5f8ff' if cold else '#f97a3c')
        if b in (3,4,5,6,8):
            for j in range(12):
                X=28+38*j
                p.line('#30142d',(X,223),(X-23,134+15*sin(j)),7)
                for q in range(6):
                    Rig(p,X-23,134+15*sin(j)).leaf((-39,-q*3),(40,-q*3+5*sin(q+t)),7,'#421435','#b54448',-5)
        if b in (1,3):
            for j in range(220):
                x=(j*53+t*90)%560-30;y=120+141*sin(j*9)
                p.line('#ffcd8c',(x,y),(x+9+j%27,y-2))
        if b==4:
            for j in range(8):flower(p,j*67,195-86*sin(j),1+.6*cos(j*5),t)
        if b==5:
            p.rect('#b34f3a',-50,156,560,140)
            for q in range(400):
                p.rect('#873239',242+244*cos(q*7),160+118*sin(q),4+q%17,1)
            for j in range(3):
                k=.49+.31*j;cycle=t/2.7+j*.23
                x=54+j*106+48*k*t/2.7
                y=173+j*28
                p.ellipse('#4e1d37',x,y,72*k,6*k)
                g=Rig(p,x,y-k*(48+2*sin(cycle*pi*4)),k)
                for q in range(6):
                    X=-33+q*13;phase=(cycle+(q%2)*.5)%1
                    dx=12-48*phase if phase<.5 else -12+24*ease((phase-.5)*2)
                    foot=(X+dx,48+2*sin(cycle*pi*4)-14*max(0,-sin(phase*2*pi)))
                    knee=solve((X,0),foot,29,27,1 if q<3 else -1)
                    g.line('#271333',(X,0),knee,foot,(foot[0]+7,foot[1]),w=7)
                    g.line('#d46d40',(X,0),knee,foot,w=2)
                g.leaf((-66,-1),(61,-9),27,'#21122a','#dc5642',-6)
                for z in range(11):g.leaf((-43+8*z,-14),(-61+8*z,-43-16*sin(z*.3)),7,'#213344','#d6523c',2)
                g.leaf((32,-12),(71,18+9*sin(t)),13,'#422042','#ca6137',-4);g.dot(warm,58,3+6*sin(t),2)
        if b in (6,8):
            if b==6:storm(p,t)
            for j in range(1 if b==6 else 6):flames(p,287+36*sin(j),204-j*6,1.3,t+j)
        if cold:scatter(p,-t,'#ebffff',250)
        return
    plateau(p,t,u,9)
    if b==7:sage(p,t,u,8,1,(.73,17,55))
    if b==9:
        for j in range(9):
            g=Rig(p,200+84*cos(j),194+11*sin(j),1,-.4+j*.43)
            g.leaf((-97,0),(68,0),13,night,'#873542',2)
            g.line('#ff7c22',(-55,0),(-36,3),(-6,-1),(20,4))
        flames(p,242,154,1.1,t);scatter(p,t,'#ffaf35')
    if b in (10,11,12,13):
        tm=[2.2+.6*u,3.97+.47*u,4.46+.18*u,5.56+.6*u][b-10]
        view=[(2.54,-371,-316),(.99,53,7),(3.12,-557,-433),(1.04,7,4)][b-10]
        sage(p,t,u,9,tm,view)
    if b==14:
        sage(p,t,u,10,6.48,(.72,45,62))
        sage(p,t,u,8,.6,(.44,238,103))
    scatter(p,t,'#ffb946',33)
def array(p,x,y,k,t):
    g=Rig(p,x,y,k)
    for d in [-1,1]:
        g.line('#0a132c',(0,0),(d*30,84),(-d*30,84),(0,0),w=6)
        g.line('#8d7694',(0,0),(d*30,84))
    g=Rig(p,x,y,k,.43+.06*sin(t))
    for j in range(-78,79):
        a=-j*j/123
        g.line('#6d7189' if j%12 else '#ebdbdb',(j,a),(j,a-7))
    for j in range(-78,79,26):g.line('#c2b8ca',(j,-7-j*j/123),(0,-85))
    g.dot(night,0,-85,7);g.dot('#ff6267',2,-90,2)
def sight(p,t,u,b):
    cosmos(p,t,u,11 if b not in [3,8,10,13] else 12)
    if b==0:tower(p,t,u)
    if b==1:
        tower(p,t,u);sage(p,t,u,8,1.9,(1.35,32,59))
    if b in (2,3):
        star(p,225,137,96 if b==3 else 60)
        if b==2:orbit(p,225,137,187,54)
        x=88+u*275;y=122+18*u
        p.circle('#65dae8',(x,y),25 if b==2 else 48);p.circle(night,(x,y),23 if b==2 else 45)
        if b==3:
            for j in range(9):
                p.line('#b2ffff',(x+32,94+j*9),(461,63+j*17))
    if b==4:
        globe(p,74,81,55);star(p,368,65,24)
        for j in range(383):
            c=tuple(int(255*v) for v in colorsys.hsv_to_rgb(.77-j*.002,.83,1))
            if any(abs(j-z)<w for z,w in [(31,2),(76,6),(145,2),(204,5),(221,1),(288,3),(320,7),(354,1)]):c=night
            p.rect(c,j+49,142,1,42)
        p.lines('#fff2bd',[(j+49,205+sum(22*exp(-((j-z)/w)**2) for z,w in [(31,3),(76,7),(145,3),(204,7),(221,2),(288,4),(320,8),(354,1)])) for j in range(383)],2)
    if b==5:
        gradient(p,['#131027','#4a2547','#ce4143','#210e29'])
        for j in range(3):ridge(p,161+40*j,21+j,'#44203c','#f57750')
        p.poly('#25132a',[(28,285),(202,103),(270,101),(449,285)])
        for j in range(7):
            p.lines('#fa5724',[(230+8*j+q*(j-3)*2+8*sin(q*2+j),107+q*7) for q in range(25)],4)
            flames(p,213+j*8,107,1+sin(j)**2,t+j)
        scatter(p,t,'#ff6028',280)
    if b==6:
        gradient(p,['#2c517e','#93e4d4','#ffd587','#155b5c']);star(p,134,86,33)
        for j in range(4):woods(p,146+j*31,1+j*.27,24+j,'#0b3f4c','#51ada0')
        for j in range(7):flower(p,15+j*76,181+20*sin(j),.81,t)
        garden(p,t)
    if b in (7,8):
        ridge(p,207,54,night,'#594281')
        for j in range(4):array(p,64+99*j,201-j*9,.52+j*.16,t+j)
        if b==8:
            for j in range(3):orbit(p,291,68,33+j*31,10+j*11)
    if b==9:
        globe(p,63,166,78);globe(p,390,80,48,'ember')
        for j in range(53):p.px('#7ddcf1',125+j*4,143-j,2)
        glow(p,125+211*u,143-53*u,34,'#9eebff')
    if b==10:
        gradient(p,['#101833','#834b91','#ffa982','#26193b'])
        ridge(p,175,9,'#402348','#9e4b64')
        for j in range(6):woods(p,186+j*17,.7,13+j,'#151629','#3d3863')
        for j in range(4):wing(p,142+80*j,102+21*sin(j),1.5-j*.18,t+j,'#291737')
    if b==11:
        for j in range(63):
            x=8*j;y=148+57*sin(j*21)+21*cos(j)
            p.rect(night,x,y,13,201)
            for q in range(24):
                if sin(q*j)>.04:p.rect('#f8bc73',x+2+(q%2)*5,y+6+q//2*9,2,4)
        array(p,150,134,1.1,t)
    if b==12:
        plateau(p,t,u,9);sage(p,t,u,8,1.6+u*.5,(2.05,-179,-47))
    if b==13:
        globe(p,368,67,28)
        for j in range(8):orbit(p,75,200,60+j*45+18*u,36+j*24)
        ridge(p,240,13,night,'#67548a');array(p,79,167,.71,t)
    if b==14:
        tower(p,t,u);globe(p,369,74,36)
    if b==15:
        globe(p,244,142,81);glow(p,171,100,62,'#7eb3ea')

def episode(p,i,t,u):
    a,b=divmod(i-14,8)
    if a<=1:sky(p,t,u,b+8*a)
    elif a<=3:ocean(p,t,u,b+8*(a-2))
    elif a==4:ice(p,t,u,b)
    elif a<=6:dusk(p,t,u,b+8*(a-5))
    else:sight(p,t,u,b+8*(a-7))
