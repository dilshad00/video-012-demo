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
        base[:]=[169,208,238];base+= (f*59+band*5)[:,:,None]
        for j in range(8):
            v=np.sin((7+j)*q*cos(j*5)+b*(3+2*j)*sin(j*5)+f*2+j*2.4)
            base[(abs(v)<.045)&(np.sin(j+q*4+b*3)>.31)]=[152,101,90]
    elif kind=='gas':base[:]=[219,148,105];base+=(band*38)[:,:,None]
    elif kind=='ember':base[:]=[182,73,48];base[f>.13]=[232,142,72];base[a>.18]=[125,174,223]
    else:
        base[:]=[17,93,161];base[f>.015]=[37,139,112];base[f>.135]=[181,155,86]
        base[np.abs(b)>.82]=[210,242,250]
        base[(np.sin(26*b+4*np.sin(q*3+b*3)+f*14)+f*1.7+noise*3>.84)&(f<.08)]=[166,217,242]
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

def flower(p,x,y,k,t,opening=1):
    g=Rig(p,x,y,k,sin(t)*.07)
    g.leaf((0,100),(0,0),5,'#1b2439','#419382',-8)
    for d in (-1,1):
        for j in range(4):g.leaf((0,76-11*j),(d*(56-7*j),38-15*j),10,'#126070','#5acda0',d*7)
    for j in range(16):
        a=2.4*j;v=(26+j%5*3)*(.91+.09*sin(t+j*.16))
        g.leaf((0,0),(cos(a)*v*opening,sin(a)*v*opening-20*(1-opening)),3+4*opening,'#96235f' if j<8 else '#e05171','#ffc26c',3)
    for j in range(48):
        r=sqrt(j)*1.6*opening;g.dot('#ffe79b' if j%3 else '#bc4d43',r*cos(2.4*j),r*sin(2.4*j),1.6)
    glow(p,x,y,k*37*opening,'#ff632a')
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
        star(p,323,95,49);p.circle('#251239',(252+71*u if b==3 else 323+49*u,94),46)
        for j in range(3):ridge(p,163+35*j,j+9,['#653162','#381742','#151328'][j],'#b3466c')
        woods(p,225,1.4,8,'#1c1128','#602056')
        if b==4:
            for x,y,k in [(51,150,1.5),(379,192,1.3),(189,132,2.2)]:flower(p,x,y,k,t+x,.21+.79*ease((u-.04)*1.85))
            scatter(p,t,'#ffe05c')
        else:
            for j in range(12):wing(p,54+22*j+u*70,86+14*sin(j*3.7),.44,t+j,night)
        return
    skyland(p,t,u,1 if b in [6,7,8,9,10] else 2)
    if b==2:
        for j in range(3):
            X=153+52*j
            p.poly('#824574',[(X-24,198),(X+25,198),(X-65,222),(X-106,225)])
            p.poly('#53275e',[(X-24,198),(X+18,198),(X-41,239),(X-74,239)])
            spire(p,X,204,33,76-j*20,'#41234b','#af5361')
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
        if b==7:
            woods(p,215,2.6,997,'#230e30','#642145')
        r=random.Random(9)
        for j in range(3):
            x,y,k=[(131,142,.89),(179,130,1),(231,143,1.12)][j] if b==6 else [(-89,156,2),(57,166,1.84),(259,142,2.49)][j]
            g=Rig(p,x,y,k,.18*(j-1)+(.035*sin(t*12)*sin(u*pi)**2 if j==2 else 0))
            for col,a,c,w,h in [('#14213b',0,0,30,40),('#285375',1,-1,28,37),('#2e898d',5,-5,23,32),('#86e8c3',9,-8,16,26)]:g.dot(col,a,c,w,h)
            for q in range(99):
                a=r.uniform(-1,1);c=r.uniform(-1,1)
                if a*a+c*c<.9:g.dot(r.choice(['#276373','#52bba7','#9bdcb3']),a*29,c*37,1+q%2,1)
            if j==2 and b==7:
                g.line('#210c2a',(-1,-39),(-6,-26),(5,-19),(-3,-8),(7,-3),(4,8+12*ease(u*1.6)),w=1.6)
                g.line('#fff7b4',(-4,-26),(7,-19),(0,-8))
                g.line('#210c2a',(-3,-8),(-12,-5),(-11,4))
        for j in range(95):
            X=r.uniform(57,328);Y=(224 if b==7 else 183)+r.uniform(-11,11)-.0015*(X-189)**2
            Rig(p,X,Y).leaf((-24,-7),(27,r.uniform(-15,12)),r.uniform(2,5),'#52203c',r.choice(['#ba6046','#df8144','#8b3541']),4)
    if b==8:hatch(p,t,.12+.78*ease(1.24*u))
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
            r=random.Random(60)
            for j in range(425):p.rect('#76dcda',r.randrange(-20,506)+3*sin(j+t),r.randrange(167,290),4+j%16,1)
            for j in range(26):p.ellipse('#ecffdd',116+176*u+j*3,165+6*sin(j)-sin(j*.12)*j*.66,4,2)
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
    if b==10:micro(p,t,0);return
    if b==3:
        gradient(p,['#13587b','#0a2546','#050f29'])
        r=random.Random(71)
        for j in range(64):
            x=r.uniform(-12,511);y=r.uniform(-9,280)
            K=r.uniform(.08,.44)
            if j==63:x,y,K=229+16*sin(t),126,1.52
            g=Rig(p,x,y,K,j*.71+t*.16)
            for z in range(12):
                a=pi*z/6
                g.leaf((0,0),(75*cos(a),75*sin(a)),2,'#aa5035','#fabc67',3)
            for z in range(6):
                a=pi*z/3;g.dot('#d47e33',33*cos(a),33*sin(a),16)
                g.dot('#633453',33*cos(a),33*sin(a),13)
                g.dot('#ffa844',34*cos(a),34*sin(a),8)
            for z in range(5):g.dot(['#f7de79','#953851','#e58627','#903440','#ffd987'][z],0,0,26-5*z)
            glow(p,x,y,60*K,'#844616')
        scatter(p,t,'#79dfda')
        return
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
        if b==2:leviathan(p,t,u,6,(34+28*(1-u),153,3.57))
        else:
            if b==6:leviathan(p,t,u,7,(146+21*u,68,.46))
            leviathan(p,t,u,7,(66-29*u,145 if b==6 else 110,.84 if b!=4 else 1.23),b==5)
        if b==4:
            for j in range(34):shrimp(p,33+93*sin(j),120+72*cos(j*3),.23,t+j)
    if b==7:
        for j in range(4):shrimp(p,83+j*95,25+u*149+j*9,.25+j*.15,t)
    if b in [8,9,11,12,13,14]:
        if b==9:
            vent(p,117,314,2.15,t);vent(p,409,260,.78,t)
        elif b!=14:
            for j in range(4):vent(p,61+131*j,267,([.56,1.1,.67,.45][j])*(.64 if b>10 else 1),t)
        if b==13:ridge(p,231,31,'#071629','#21425a')
    if b in [11,12,13]:
        r=random.Random(b*17)
        for j in range(86):
            x=r.randrange(510);y=269-abs(x-239)*.095;h=r.randrange(22,107)+(24*sin(j*.6) if b==11 else 2)
            if b!=11 and abs(x-240)<119:continue
            X=x+6*sin(t+j);Y=y-h
            p.capsule('#bc9b95',(x,y+40),(X,Y),5,3);p.line('#fff4bb',(x,y+32),(X,Y),2)
            for z in range(4):Rig(p,X,Y).leaf((0,1),(-9+5*z,-8-9*sin(j+z)-7),4,'#d02255','#ff7a52',2)
    if b==12:shrimp(p,214+38*u,132+11*sin(t),2.6,t)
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
        g.leaf((-55,0),(56,-3),24,'#8c2a46','#ffb755',-7)
        g.leaf((-42,-1),(43,-3),18,'#db5731','#ff9947',-10)
        for j in range(32):
            g.dot('#ffba72',31*sin(j*7),-9+11*cos(j*4),1+j%2,1)
        for d in (-1,1):
            for j in range(3):g.leaf((d*(8+j*5),4),(d*(4+j*6),24+j),4,'#621d3a','#f5854f',4*d)
            g.line('#ffb357',(d*15,-5),(d*25,-37),w=5);g.dot(night,d*25,-37,7);g.dot(warm,d*24,-39,3)
    if b==14:
        vent(p,289,308,1.84,t)
        for j in range(120):
            v=(j/120+t*.17)%1
            p.ellipse('#65a7b4',289+68*v*sin(j),131-162*v,1+j%3,2)
    if b in (8,9,11,12,13,14):
        for j in range(3):ridge(p,250+j*11,73+j,'#071226','#14344b')
    if b<7:seabed(p,t)
    else:scatter(p,-t,'#b7cfdd',93)

def shelf(p,x,y,w,h,seed,shade=0):
    # Tabular ice with a cornice, sediment lines and fracture faces.
    r=random.Random(289+seed)
    deep,mid,pale,snow=[('#182147','#25528b','#56abc8','#befafd'),('#07142f','#113562','#246d9c','#80d4e6'),('#20558b','#458fbc','#8ad8eb','#e3ffff')][shade]
    top=[(x+w*j/12,y+h*(.075*sin(j*.62+seed)+r.uniform(-.044,.044)-.055*j/12)) for j in range(13)]
    p.poly(deep,top+[(x+w,y+h),(x,y+h)])
    for j in range(12):
        a,b=top[j];c,d=top[j+1]
        Y=b+h*r.uniform(.47,.96)
        p.poly(mid,[(a,b),(c,d),(c-6,Y),(a-2,Y-17)])
        p.poly(pale,[(a,b),(c,d),(a+(c-a)*.46,b+abs(h)*.38),(a,b+h*.81)])
        for q in range(5):
            X=r.uniform(a,c)
            p.line(r.choice([deep,pale,mid]),(X,b+3),(X-3,b+r.uniform(.09,.69)*h))
    for j in range(6):
        dy=r.uniform(.12,.89)*h
        p.lines(mid,[(a,b+dy+3*sin(a*.03)) for a,b in top])
    p.poly(pale,top+[(x+w-17,y-h*.12),(x+13,y-h*.08)])
    p.lines(snow,top,3)
    for j in range(40):
        X,Y=r.choice(top);p.line(snow,(X,Y),(X-1,Y+r.uniform(.01,.12)*h))
def icefloor(p,y,seed):
    r=random.Random(seed)
    p.rect('#6495c7',-20,y,530,300-y)
    for j in range(600):
        x=r.uniform(-30,510);Y=r.uniform(y,285)
        p.rect(r.choice(['#96dbef','#c8ecfb','#5992be','#42679c']),x,Y,r.uniform(4,56),1+int(Y>219))
    for j in range(14):
        x=r.randrange(-65,555);X=x*.44+103;Y=r.randrange(y+5,280)
        pts=[(x+(X-x)*a/12+r.uniform(-13,13),Y+(y-Y)*a/12) for a in range(13)]
        p.lines('#cff7ff',[(a,b-1) for a,b in pts],2);p.lines('#293f73',pts)
def lander(p,x,y,k):
    g=Rig(p,x,y,k);metal='#253051';white='#e0f3fa'
    for d in [1,-1]:
        g.line(metal,(d*13,0),(d*40,11),(d*51,37),w=6)
        g.line(white,(d*24,1),(d*50,35),w=2)
        g.line(metal,(d*58,38),(d*43,38),w=4)
        g.line(metal,(d*18,-12),(d*89,-19),w=4)
        g.poly('#1d3978',(d*32,-17),(d*96,-26),(d*110,-14),(d*38,-6))
        for j in range(8):g.line('#8acff2',(d*(32+j*9),-17-j*1.3),(d*(38+j*10),-6-j*1.1))
    g.poly(metal,(-32,-19),(30,-19),(29,4),(18,15),(-23,15))
    g.poly('#e97b28',(-28,-16),(6,-16),(12,9),(-21,9))
    g.poly('#ffe59a',(-32,-19),(-16,-26),(18,-26),(30,-19))
    for j in range(6):g.line('#723848',(-20+4*j,-13),(-16+4*j,6))
    g.line(metal,(0,16),(0,41),w=10)
    for j in range(5):g.line(white,(-5,16+j*5),(5,12+j*5))
    g.line(white,(8,-25),(8,-58),w=3)
    g.line(white,(-9,-54),(23,-54),w=9)
    g.dot(metal,16,-54,5);g.dot('#63dbff',16,-54,2)
    g.leaf((-39,-60),(-5,-32),9,'#5883a9',white,8)
    g.line(white,(-23,-37),(-13,-55))
    g.dot('#ffa34f',-13,-55,2)
    g.poly('#151730',(8,-18),(30,-18),(30,1),(11,5))
    for j in range(4):g.line('#616a83',(12,-12+j*4),(25,-14+j*4))
    g.line('#d0d8ee',(-31,3),(-25,8),(28,8),w=2)
    for X in [-22,-15,23]:
        g.dot('#36bdec',X,-20,2)
    g.dot('#ff5c17',21,-24,2);glow(p,*g.at(21,-24),9,'#ff8734')
def probe(p,x,y,k,t):
    g=Rig(p,x,y,k,.08*sin(t))
    for d in [-1,1]:
        g.line('#14223d',(-42,17*d),(23,17*d),(29,10*d),w=6)
        g.line('#a2e0ea',(-43,15*d),(26,15*d),w=2)
        g.poly('#284166',(-44,10*d),(-56,15*d),(-56,3*d),(-38,1*d))
    g.dot('#ef992d',-19,0,22,15);g.dot('#efa428',12,0,23,15)
    g.poly('#a24523',(-23,-14),(14,-14),(18,14),(-23,14))
    g.poly('#ffb137',(-22,-14),(17,-14),(17,2),(-22,2))
    g.line(warm,(-30,-12),(14,-12),w=2)
    for j in range(3):
        X=11*j-23
        g.line('#182139',(X,-14),(X,14),w=4)
        g.dot('#6fc7da',X,-8,1)
    g.dot('#23213d',23,0,16);g.dot('#5198a8',24,0,13);g.dot('#0b223d',26,0,11)
    g.dot('#1d70ad',29,0,7);g.dot('#e0ffff',31,-3,3)
    g.line('#ffdf96',(-7,-18),(-7,-26),(9,-26),w=3)
    for j in [-1,1]:
        g.dot('#deffff',26,j*13,3);glow(p,*g.at(26,j*13),18*k,'#51d9ff')
    g.line('#213355',(0,15),(13,33),(44,26),w=5)
    g.line('#ffba53',(0,14),(13,32),(44,25),w=2)
    for j in [-1,1]:g.line('#b5eeff',(42,26),(49,26+j*6),(55,26+j*4),w=2)
    for j in range(30):
        v=j/30
        g.dot('#75bed8',-53-45*v,5*sin(j*7+t*4)*v,1+v,1)
def ice(p,t,u,b):
    r=random.Random(131+b)
    if b==0:
        cosmos(p,t,u,11);globe(p,64,26,159,'gas');globe(p,316+19*u,148,83,'ice');return
    if b in (1,2):
        cosmos(p,t,u,11)
        if b==1:globe(p,362,29,99,'gas')
        else:star(p,102,72,12)
        ridge(p,134,31,'#485b95','#8dcae4')
        for j in range(7):shelf(p,-32+j*83,119+22*sin(j*3+b),94,91,j,2)
        icefloor(p,166,92+b)
        if b==1:
            p.poly('#325088',[(152,204),(268,193),(436,221),(317,220)])
            lander(p,199,153,1.32)
            shelf(p,-53,174,137,134,23,1);shelf(p,399,206,128,108,74,1)
        else:
            rift=[(97+16*j+r.uniform(-11,11),284-j*6+6*sin(j*2)) for j in range(20)]
            p.poly('#10224a',rift+[(a+54-2.7*j,c+4) for j,(a,c) in reversed(list(enumerate(rift)))])
            p.lines('#bcfafd',rift,2)
            for j in range(860):
                v=(r.random()+t*.24)%1;X=324+v*r.gauss(-36,51);Y=201-v*211
                p.line(r.choice(['#79daf1','#bde9ff','#e3fdff']),(X,Y),(X+1+v*3,Y+5-4*v),1)
            glow(p,325,184,74,'#59cedf')
            shelf(p,363,197,138,118,21,1)
        return
    gradient(p,['#55d6e5','#126698','#082c5a','#030b20'] if b!=5 else ['#102d54','#071c38','#020a1d'])
    if b==3:
        for j in range(5):
            y=21+j*10
            pts=[(x,y+6*sin(x*.02)+4*cos(x*.023+j*.36)+r.uniform(-1,1)) for x in range(-26,531,3)]
            p.poly(['#bdf9ff','#77d4f4','#529dd5','#3e7fbe','#295884'][j],[(-26,-22),(531,-22)]+pts[::-1])
            p.lines('#9adaee',pts)
        for j in range(4):shelf(p,-9+j*129,58+8*sin(j),135,43,48+j,1)
        for j in range(3):ridge(p,209+j*25,19+j,'#0c1c35','#1a4d64')
        vent(p,356,266,.65,t);x,y,k=191,98+48*u,.41
    elif b==4:
        for j in range(9):shelf(p,311+23*j,90+26*sin(j),68,217,7+j,0)
        shelf(p,-69,-19,163,350,1,1);shelf(p,36,130,99,195,8,0)
        shelf(p,248,226,90,94,20,1)
        x,y,k=212+11*sin(t*.74),85+77*u,.85
    elif b==5:
        x,y,k=151+17*u,126+5*sin(t),2.06
    elif b==6:
        x,y,k=121+23*u,136,.96
        shelf(p,343,53,167,254,25);shelf(p,289,150,125,154,7,1)
        for j in range(61):
            a=r.uniform(0,6.28);R=r.random()**.6
            X=335+62*cos(a)*R;Y=143+67*sin(a)*R
            g=Rig(p,X,Y,1,a+.24*sin(t+j))
            g.leaf((0,0),(r.randrange(8,25),0),r.uniform(2,5),'#20a699','#deff9f',3)
            if j%4==0:glow(p,X,Y,13,'#3fc263')
        glow(p,324,145,66,'#16422e')
    else:
        x,y,k=258+12*sin(t*3),175-32*u,.72
        shelf(p,-44,38,208,293,84,1);shelf(p,339,-25,192,341,4,1)
        for j in range(110):
            X=233+r.gauss(0,59);Y=(71+r.gauss(0,39)+u*79)%310
            g=Rig(p,X,Y,r.uniform(.08,.92),t*.36+j)
            g.poly('#54a6d2',(-9,-4),(0,-11),(12,-2),(5,8),(-6,7))
            g.poly('#cbfaff',(-9,-4),(0,-11),(12,-2),(-4,2))
    cable=[(x-7*k+sin(j*.127+t)*j*.42,y-20*k-j*3) for j in range(85)]
    p.lines('#082042',cable,3);p.lines('#aed1de',cable)
    # Translucent light falls off with distance inside two overlapping cones.
    for j in [-1,1]:
        X=x+28*k;Y=y+13*k*j
        q=pg.Surface(p.surf.get_size(),pg.SRCALPHA)
        z=Pen(q,1,p.ox,p.oy)
        for a in range(199):
            w=3+a*.36
            z.line((119,242,255,int(91*(1-a/200)**1.7)),(X+a,Y-w),(X+a,Y+w))
        p.surf.blit(q,(0,0))
    probe(p,x,y,k,t)
    if b==5:
        for j in range(180):
            g=Rig(p,r.uniform(241,497),r.gauss(125,44),r.uniform(.12,1),j+t*.42)
            g.leaf((-5,0),(6,0),3,'#75cddd','#cdfff8',1)
    if b in [4,6,7]:
        shelf(p,-42,204,143,131,10,1);shelf(p,371,216,158,111,7,1)
    scatter(p,t,'#a8cfe0',176)
def sailback(p,x,y,k,t,feed=False,calf=False):
    # The pairs alternate in two tripods. Hoof position is fixed for the loaded half-cycle.
    cycle=t/2.8
    step=38
    x+=step*k*cycle
    nod=(.82+.15*cos(2*t)) if feed else .14+.14*sin(t*1.8)
    bob=2*sin(cycle*pi*4)
    g=Rig(p,x,y,k)
    g.dot('#542235',0,1,78,6)
    ink='#201733';jade='#205059';lit='#61a78d';rust='#a94d37';sand='#f0ac59'
    for side in [0,1]:
        for j in range(3):
            phase=(cycle+(j+side)*.5)%1
            v=phase*2
            q=1-v*2 if v<1 else -1+2*ease(v-1)
            fx=36*j-40+9*side
            dy=4 if side==0 else 0
            foot=(fx+q*step/4,-3-dy-13*max(0,-sin(pi*v)))
            hip=(fx,-52+bob)
            knee=solve(hip,foot,29,27,1 if j==0 else -1)
            def segment(a,b,r,s,c):
                p.capsule(ink,g.at(*a),g.at(*b),r*k,s*k)
                g.leaf(a,b,r*.71,c,sand if side else rust,-.8)
            segment(hip,knee,10,5,jade if side else '#593142')
            segment(knee,foot,5,3,rust if side else '#38203a')
            X,Y=foot;g.poly(ink,(X-3,Y-3),(X+3,Y-3),(X+9,Y+3),(X-4,Y+3))
            g.line(sand,(X+3,Y-2),(X+7,Y+2))
    h=Rig(p,x,y+(-54+bob)*k,k)
    tail=[(-38-3*j,-6+sin(.24*j-t*2)*j*.58+j*.72) for j in range(19)]
    p.ribbon(ink,[h.at(*q) for q in tail],[8*k,1])
    h.line(rust,*tail,w=2)
    X,Y=tail[-1];h.leaf((X+2,Y),(X-17,Y-5),6,jade,lit,-3)
    for j in range(9):
        a=-49+10*j;H=(17+27*sin(pi*j/9))*(.56 if calf else 1)
        h.leaf((a,-4),(a-11+3*sin(j*.5+t),-H-15),8,ink,sand,-5)
        h.leaf((a,-7),(a-10,-H-10),5,rust,'#eb7443',-4)
    h.dot(ink,-1,0,54,29)
    h.leaf((-67,-1),(64,0),30,ink,rust,-5)
    h.leaf((-59,-5),(58,-5),25,jade,lit,-4)
    h.leaf((-45,8),(43,9),12,'#824033','#c87037',6)
    for j in range(9):
        h.leaf((-34+8*j,3),(-28+7*j,22-abs(j-4)),5,'#763044','#cb6540',2)
    for j in range(10):
        a=-48+j*10
        h.leaf((a,-17-9*sin(j*.33)),(a-4,4-6*cos(1.7*j)),5,'#132d42','#3b8780',4)
        h.dot('#fcd68b',a+3,3+5*sin(j*.56),1.5)
    for a in [-36,29]:
        h.leaf((a-12,-15),(a+7,25),14,'#14243b','#378078',-4)
        h.leaf((a-8,-11),(a+8,19),8,jade,lit,-2)
    # A curved neck and hinged jaw take the muzzle down into the grass.
    X=74-8*nod;Y=-23+56*nod
    h.leaf((29,0),(X+6,Y),16,ink,lit,-9)
    h.leaf((39,-6),(X,Y),11,jade,sand,-9)
    m=Rig(p,*h.at(X,Y),k,.13+.68*nod)
    for j in range(3):
        m.leaf((-11,0),(-41+j*8,-18-j*6),6,ink,lit,5)
    m.poly(ink,(-19,-7),(-6,-17),(10,-13),(18,-3),(30,2),(29,12),(11,13),(-11,10))
    m.poly(rust,(-14,-7),(-5,-14),(8,-11),(15,-1),(25,4),(18,9),(4,7))
    m.leaf((-14,-8),(16,-4),7,jade,lit,-4)
    m.leaf((-7,5),(28,9+sin(6*t)),5,'#ea9051',sand,2)
    m.dot(ink,4,-2,6,5);m.dot('#ffd474',5,-2,3);m.dot(ink,6,-2,1,3)
    m.dot(ink,24,5,2,1)
    if not calf:
        m.leaf((-2,-8),(-27,-32),5,'#bf6237','#ffe7a3',-7)
        m.leaf((9,-9),(3,-22),3,'#f29641','#ffe2a1',1)
def grass(p,x,y,k,t,c='#63213b'):
    for j in range(7):
        a=j-3;X=x+k*(a*4-6+2.4*sin(t+x*.08+j*.3));Y=y-k*(11+6*cos(j*4+x))
        p.line(c,(x,y),(X,Y),max(1,k))
        if j in (2,5):p.line('#efa553',(X,Y),(X-k*2,Y-3*k),max(1,k))
def acacia(p,x,y,k,t):
    g=Rig(p,x,y,k)
    g.leaf((0,13),(-22,-73),6,'#27142e','#8e3934',3)
    for j in range(8):
        X=-20+42*sin(j*8);Y=-76+8*cos(j*7)+9*abs(X+20)/42
        g.line('#30142d',(-10,-32),(-16,-51),(X,Y),w=3)
        for z in range(10):
            a=X+14*sin(z*7)+sin(t*2);b=Y+6*cos(z*5)
            g.dot('#301635',a,b,10,4);g.dot('#893349',a,b-3,9,2)
            g.dot('#eb7943',a+1,b-5,6,1)
def savanna(p,t,u,b):
    r=random.Random(71+b)
    storm=b in (6,8)
    gradient(p,['#181530','#733058','#d05449','#431537'] if storm else ['#421c53','#e56855','#ffce7a','#c95e42','#512039'])
    if not storm:star(p,308 if b==5 else 379,97 if b==5 else 85,40)
    for j in range(10):
        cloud(p,r.randrange(510)-5*t,r.randint(26,104),r.randrange(27,105),'#471d43' if storm else '#ad4663','#ff9e63')
    for j in range(3):ridge(p,143+j*17,b+j,'#5e263e' if j==2 else '#a74049','#eb7652')
    for j in range(16):acacia(p,r.randrange(520),178+r.randrange(13),r.uniform(.26,.81),t)
    for y in range(175,300):p.rect(tint('#e67e4c','#452039',(y-175)/88),-40,y,560,1)
    for j in range(530):
        x=r.randrange(-30,514);y=r.randint(176,280)
        p.rect('#863042' if j%2 else '#e97d4a',x,y,r.randint(1,13),1)
        if j%4==0:grass(p,x,y,.28,t)
    if b==5:
        sailback(p,28,182,.48,t)
        sailback(p,101,201,.60,t+.32,calf=True)
        sailback(p,243,229,1.26,t*.17,True)
        for j in range(17):grass(p,361+23*sin(j),229+4*cos(j),.66,t)
    if b==4:
        acacia(p,158,204,2.39,t)
        for j in range(7):flower(p,26+j*77,218-30*sin(j),.54+.19*sin(j*4),t)
        scatter(p,t,'#ffd273',43)
    if b==3:
        for j in range(4):acacia(p,104+j*144,210+11*sin(j),1.1+.69*cos(j*5),t)
        for j in range(127):
            x=(r.randrange(553)-118*t)%553-20;y=r.uniform(40,257)
            p.line('#ffd495',(x,y),(x+r.uniform(3,23),y+2))
    if storm:
        acacia(p,307,194,1.58,t)
        if b==6:
            if u>=.51:flames(p,308,171,.1+.88*ease(3*(u-.51)),t)
            pts=[(225+j*3+12*sin(j*.44)+r.randrange(-8,8),j*6) for j in range(27)]
            for j in [4,10,18]:
                x,y=pts[j];fork=[(x-z*5+r.randrange(-3,4),y+z*5) for z in range(13)]
                if .49<=u<=.548:p.lines('#fd9dee',fork)
            if .49<=u<=.548:
                p.lines('#c958de',pts,4);p.lines('white',pts,2)
                for x,y in pts[::3]:glow(p,x,y,38,'#863895')
                glow(p,283,96,170,'#622871')
        else:
            for j in range(9):flames(p,31+53*j,173+sin(j)*8,.47+.48*abs(sin(j*3.6)),t+j)
            sailback(p,104,228,1.05,t*1.55)
            scatter(p,t,'#ffa931',183)
    for j in range(100):
        x=r.randrange(-20,500)
        grass(p,x,270-30*(abs(x-240)/240)**3+r.randint(-3,14),1.4,t,'#29152c')
def flames(p,x,y,k,t):
    for j in range(24):
        a=x+19*k*cos(j);L=k*(31+15*sin(j*7+t*7))
        p.ribbon(['#e34425','#ff9520','#fff88e'][j%3],[(a+4*sin(t*5+z*.7+j),y-L*z/9) for z in range(10)],[7*k,.2])
    glow(p,x,y-17*k,94*k,'#ff6812')
def hall(p,x,y,k,style,lights=True):
    # Terraced brick towers with ribbed copper roofs and arched lantern windows.
    g=Rig(p,x,y,k);h=30+style*7
    g.poly('#15132d',(-29,5),(-29,-h),(27,-h),(27,5))
    g.poly('#52304a',(-27,-h),(-13,-h),(-13,3),(-27,3))
    for j in range(2+style//2):
        Y=-h+8+j*15
        for a in range(-21,26,9):
            g.line('#090e21',(a,Y),(a,Y+7),w=6)
            if lights and sin(x+a+j*2)>.01:
                g.line('#f58436',(a,Y),(a,Y+6),w=3);g.dot('#ffe993',a,Y+2,1,2)
                glow(p,*g.at(a,Y+4),8*k,'#813923')
        g.line('#824055',(-31,Y+10),(29,Y+10),w=2)
    g.poly('#160e28',(-35,-h),(0,-h-23),(35,-h))
    g.dot('#1b2340',0,-h-3,29,19+style*2)
    for j in range(7):
        X=-28+j*9
        g.leaf((0,-h-23-2*style),(X,-h),4,'#443255' if j<4 else '#212541','#dd7248' if j<4 else '#376173',-X*.23)
    g.line('#ec9057',(-32,-h),(30,-h),w=2)
    g.line('#ffb263',(0,-h-18),(0,-h-33-style*3),w=2)
    g.dot(warm,0,-h-30-style*3,2)
def bridge(p,x,y,w,h):
    for j in range(6):
        X=x+j*w/6;W=w/6
        pts=[(X+W*.5+W*.49*cos(q*pi/24),y+h-h*.85*sin(q*pi/24)) for q in range(25)]
        p.poly('#130e28',[(X,y),(X+W,y)]+pts)
        p.lines('#b45d4b',pts)
        p.rect('#140f28',X-5,y,10,h+8)
        p.line('#ff9743',(X,y-9),(X,y-13),3);glow(p,X,y-11,11,'#ca5420')
    p.line('#1c1233',(x,y),(x+w,y),6);p.line('#ffab5e',(x,y-4),(x+w,y-4))
def river(p,t,y):
    r=random.Random(128)
    for j in range(y,301):p.rect(tint('#352245','#070d27',(j-y)/84),-36,j,556,1)
    for j in range(1150):
        a=r.choice([49,126,182,305,353,412]);X=a+r.gauss(0,11)+5*sin(t*2+j)
        Y=r.randrange(y,290)
        p.rect(r.choice(['#5f3154','#99505b','#db7544','#ffbe56']) if abs(a-X)<11 and r.random()<.7 else '#2a284b',X,Y,r.randrange(1,11),1)
def capital(p,t,u,b):
    r=random.Random(153)
    if b==0:
        gradient(p,['#170e31','#6f2958','#ff8052','#2c183d'])
        glow(p,143,117,186,'#ff7332')
    else:cosmos(p,t,u,11)
    for j in range(2):ridge(p,137+j*23,18+j,'#392044' if b==0 else '#181630','#934364' if b==0 else '#452f60')
    for j in range(75):
        x=r.uniform(-10,502);y=193-40*(abs(x-241)/235)**2+r.randrange(-19,17)
        hall(p,x,y,r.uniform(.19,.49),r.randrange(4))
    p.rect('#1e112c',-20,183,550,30)
    river(p,t,192)
    if b==0:
        hall(p,114,182,1.21,3);hall(p,389,184,1.49,4)
        for x in [55,166,338,456]:hall(p,x,190,.95,1)
        bridge(p,40,173,404,39)
        for j in range(16):
            X=53+(j*89+24*u)%363;Y=165
            p.ellipse(night,X,Y-3,2,3)
            p.line(night,(X,Y),(X-3,Y+2))
            if j%3==0:p.px('#ffdf74',X+2,Y,2)
        for j in range(5):
            x=139+37*j+u*34;Y=213+8*sin(j*2+t*.6)
            p.poly(night,[(x-14,Y-4),(x+16,Y-4),(x+9,Y+1),(x-8,Y+1)])
            p.line('#ffa754',(x,Y-4),(x,Y-13))
            p.ellipse('#fff1a8',x,Y-11,2,3);glow(p,x,Y-11,12,'#cc4421')
        for d in [-1,1]:hall(p,240+231*d,287,2.15,2)
        scatter(p,t,'#ff945d',31)
    else:
        bridge(p,16,179,292,27)
        for x in [19,76,395,453]:hall(p,x,194,.71+abs(x-235)*.002,2)
        p.poly(night,[(244,270),(264,180),(348,157),(449,210),(541,287)])
        hall(p,320,207,1.35,4)
        p.rect('#1b172e',298,108,45,23);p.line('#df976d',(304,111),(304,130),2)
        g=Rig(p,321,108,1,-.4-.06*u)
        g.line('#110f28',(-71,0),(85,0),w=26)
        g.line('#513354',(-63,-5),(76,-5),w=12)
        g.line('#ffb86c',(-72,-13),(84,-13),w=2)
        for X in [-72,-57,35,68,84]:g.line('#ea8443',(X,-15),(X,15),w=4)
        g.line('#97ffff',(88,-13),(88,13),w=4);glow(p,*g.at(88,0),31,'#3889d4')
        g.dot('#160f29',0,0,14);g.dot('#de8341',0,0,10);g.dot('#24102c',0,0,7)
        for j in range(4):hall(p,j*56-11,300,1.29,j%3)
def observer(p,t,u,console=False):
    cosmos(p,t,u,11)
    if console:globe(p,355,68,33)
    for j in range(25):hall(p,j*21,216+12*sin(j),.49,1)
    # The same arched windows and copper rims as the exterior.
    for x in [29,446]:
        p.rect('#110c24',x-30,-15,59,340)
        p.rect('#70405b',x-12,-15,8,340)
        p.rect('#bb6252',x+9,-15,2,340)
    pts=[(239+217*cos(j*pi/66),167-176*sin(j*pi/66)) for j in range(67)]
    p.poly('#160d23',[(14,-30),(475,-30)]+pts);p.lines('#ed9650',pts,3)
    p.rect(night,-20,205,540,86)
    sage(p,t,u,8,1.05+.18*u,(1.81,-208,-63) if not console else (1.56,-126,-51),tools=False)
    p.capsule('#211632',(89,185),(120,265),27,21)
    p.capsule('#622d37',(89,185),(120,265),18,15)
    sh=Rig(p,96,182)
    for j in range(4):
        sh.leaf((8-j*7,-26+j*3),(18-j*6,19+3*j),10,'#13213a','#34817b',-5)
    sh.line('#ef9955',(-23,18),(0,31),(24,21),w=3)
    sh.line('#cd6a39',(-21,25),(1,39),(24,28),w=2)
    if not console:
        p.rect(night,-10,216,520,90);p.rect('#af5b37',-10,216,520,3)
        g=Rig(p,238,103,1,-.36)
        g.line('#301733',(12,0),(289,0),w=53)
        g.line('#44355b',(20,-4),(287,-4),w=34)
        g.line('#f89c62',(15,-22),(283,-22),w=3)
        for X in [9,25,110,139,198]:
            g.line('#ac5641',(X,-27),(X,28),w=7);g.line('#ffce74',(X,-26),(X,11),w=2)
        g.line('#130e24',(-30,0),(11,0),w=15);g.line('#e18544',(-29,-11),(-29,11),w=4)
        g.line('#231529',(135,0),(97,206),w=27)
        g.line('#753951',(130,0),(90,193),w=6)
        for rad,c in [(34,night),(28,'#cf7741'),(23,'#4a2340'),(14,'#fcbb6d'),(10,'#361c39')]:g.dot(c,135,0,rad)
        for j in range(22):g.dot('#ffd379',135+26*cos(j*.285),26*sin(j*.285),1)
    else:
        p.poly('#161329',[(136,278),(272,150),(500,150),(510,292)])
        p.line('#ae6855',(272,150),(511,150),3)
        for j in range(6):
            for z in range(10):
                X=287+17*z-14*j;Y=162+j*15
                p.rect('#235968',X,Y,11,8)
                if sin(j+z*7+t)>.1:p.rect('#81edcd' if j%3 else '#ffa455',X,Y,9,4)
        for j in range(4):orbit(p,352,118,14+j*9,3+j*3)
        glow(p,327,128,54,'#228d83')
def skyline(p,t,modern):
    gradient(p,['#0d1433','#534d8a','#fd9266','#442442'] if not modern else ['#04112b','#16285f','#76689a','#13173b'])
    r=random.Random(723)
    if not modern:star(p,346,126,31)
    for layer in range(3):
        for j in range(36):
            x=j*15+r.randrange(8);h=r.randrange(12,50)+int((94 if modern else 39)*sin(j*.38+layer)**4)-layer*3
            y=193-h+layer*11
            c=['#5a476e','#312951','#111431'][layer]
            p.rect(c,x,y,19,235-y)
            p.rect('#a15a65' if not modern else '#304370',x,y,4,235-y)
            if not modern:p.poly(c,[(x-4,y),(x+10,y-9),(x+21,y)])
            elif j%5==0:p.line('#5285a8',(x+9,y),(x+9,y-19))
            for q in range(4):
                for z in range(max(1,h//7)):
                    if r.random()<.43:p.rect(r.choice(['#ffbc7b','#d47b4c','#5d89b3']),x+4*q+2,y+5+z*7,2,3)
    if not modern:
        for j in range(4):
            X=56+j*44
            p.rect('#281e38',X,123+j*8,12,102);p.rect('#ae6152',X-2,123+j*8,16,4)
            for z in range(40):
                v=(z+t*4+j*7)%40
                p.ellipse('#57405d' if z%2 else '#664864',X+5-2.6*v,122+j*8-1.37*v+4*sin(z),4+v*.31,4+v*.12)
        for j in range(5):wing(p,230+26*j+t*6.5,64+12*sin(j),.42,t+j,night)
    else:
        for j in [0,1]:
            X=292+49*j
            p.rect('#10122e',X,64+18*j,37,153)
            p.rect('#3782a3',X,64+18*j,5,148)
            for q in range(20):p.rect('#719ab9',X+9,70+18*j+q*7,25,1)
            p.line('#85cae0',(X+17,65+18*j),(X+17,32+18*j),2)
            p.px('#ff774a',X+17,32+18*j,2)
    river(p,t,208)
    for x in [96,386]:
        p.rect(night,x-5,126,10,112)
        p.line('#d58055',(x-4,127),(x-4,222),2)
        p.px('#ff6240',x,126,3)
    for x in range(-10,500,7):
        y=131+63*(1-((x-241)/145)**2) if 96<x<386 else 130+abs(x-(96 if x<96 else 386))*.57
        p.line('#261a31',(x,y),(x,203))
        p.px('#ffae56',x,y,2)
    p.rect(night,-20,198,540,10)
    for j in range(70):p.rect('#ffd18c' if j%2 else '#ff6040',(j*19+t*21*(1-2*(j%2)))%490,201+j%2*3,3,1)
def dusk(p,t,u,b):
    if b==0:
        cosmos(p,t,u,11);globe(p,267,139,109,'ember');star(p,43,48,26);return
    if b==15:capital(p,t,u,0);return
    if b in (3,4,5,6,8):savanna(p,t,u,b);return
    if b in (1,2):
        cold=b==2
        gradient(p,['#050d28','#203969','#5385aa','#122748'] if cold else ['#271236','#ac3842','#ffae56','#c75239'])
        if cold:
            for j in range(524):
                y=70+24*sin(j*.018+t*.3)+11*cos(j*.04)
                for z in range(36):
                    p.line(tint('#337fa0','#08122e',z/36),(j,y-z*1.8),(j,y-z*1.8-2))
                p.px('#59cea9',j,y)
            for j in range(3):ridge(p,144+36*j,14+j,['#375989','#1f3560','#102344'][j],'#b5f8ff')
            icefloor(p,204,637);scatter(p,-t,'#ebffff',152)
        else:
            star(p,334,103,67)
            for j in range(2):ridge(p,147+22*j,19+j,'#923745','#eb6851')
            for j in range(5):
                pts=[(x,169+j*24+26*sin(x*.012+j*2)) for x in range(-35,530)]
                p.poly(['#dd6638','#ba4135','#972637','#681937','#321332'][j],pts+[(530,330),(-35,330)])
                p.lines('#ffa55c',pts,2)
            for j in range(80):
                x=(j*53+t*90)%560-30;y=170+80*sin(j*9)
                p.line('#ffcd8c',(x,y),(x+9+j%27,y-2))
        return
    plateau(p,t,u,9)
    if b==7:
        sage(p,t,u,8,.5+2.65*u,(.83,-6,50),tools=False)
        for j in range(4):flames(p,320+22*j,191,.49,t+j)
        p.poly('#120e23',[(326,-25),(514,-6),(519,280),(412,285),(453,120)])
        p.poly('#140e22',[(-26,181),(157,221),(269,214),(514,248),(528,291),(-31,311)])
    if b==9:
        gradient(p,['#170e20','#712134','#0e0f21'])
        r=random.Random(145)
        for j in range(138):
            X=r.randint(-19,520);Y=r.randint(141,290)
            p.ellipse('#1a1020',X,Y,18,9)
            p.ellipse('#652030',X+2,Y-3,13,4)
        for j in range(26):
            X=r.randrange(71,383);Y=186+r.randrange(46)
            p.poly('#160f21',[(X-31,Y),(X-r.randrange(26),Y-r.randrange(26,68)),(X+19,Y-25),(X+34,Y+1)])
        g=Rig(p,216,145,1,-.28)
        g.leaf((-256,0),(213,0),46,'#1b1021','#71323a',8)
        for j in range(18):
            X=r.randint(-140,156);Y=r.randint(-25,27)
            g.line('#ad3831' if j%3 else '#ff8328',(X,Y),(X+24,Y-1),(X+33,Y+4),(X+51,Y),w=2)
        for j in range(6):glow(p,207+23*j,134-6*j,32,'#ad310b')
        flames(p,335,99,.92,t);scatter(p,t,'#ffaf35')
    if b in (10,11,12,13):
        tm=[.21+3.3*u,3.51+.87*ease(u),4.38+.85*ease(u**.54),5.23+2.37*u][b-10]
        view=[(2.54,-371,-316),(.99,53,7),(3.12,-557,-433),(1.04,7,4)][b-10]
        sage(p,t,u,9,tm,view)
    if b==14:
        sage(p,t,u,10,6.3+5*u,(.72,45,62))
        q=pg.Surface(p.surf.get_size(),pg.SRCALPHA)
        sage(Pen(q,1,p.ox,p.oy),t,u,8,1.8+2.67*ease((u-.27)*1.6),(.48,72,107))
        p.surf.blit(pg.transform.flip(q,True,False),(0,0))
    scatter(p,t,'#ffb946',33)
def array(p,x,y,k,t):
    g=Rig(p,x,y,k)
    for d in [-1,1]:
        g.line('#0a132c',(0,0),(d*30,84),(-d*30,84),(0,0),w=6)
        g.line('#8d7694',(0,0),(d*30,84))
    g=Rig(p,x,y,k,.43+.06*sin(t))
    rim=[(j,-j*j/123) for j in range(-78,79,2)]
    g.poly('#475173',*rim,*[(a,b-10) for a,b in rim[::-1]])
    g.line('#efdecf',*[(a,b-10) for a,b in rim],w=2)
    g.line('#0e1934',*rim,w=3)
    for j in range(-76,79,8):g.line('#96bacc',(j,-j*j/123),(j,-j*j/123-10),w=2)
    for j in range(-78,79,26):g.line('#c2b8ca',(j,-7-j*j/123),(0,-85))
    g.dot(night,0,-85,7);g.dot('#ff6267',2,-90,2)
def sight(p,t,u,b):
    cosmos(p,t,u,11 if b not in [3,8,10,13] else 12)
    if b==0:capital(p,t,u,1)
    if b==1:observer(p,t,u)
    if b in (2,3):
        star(p,225,137,96 if b==3 else 61)
        if b==2:orbit(p,225,137,187,11)
        x=225+187*sin((u-.5)*2.45) if b==2 else 200+50*u
        y=137+11*cos((u-.5)*2.45) if b==2 else 132
        p.circle('#65dae8',(x,y),9 if b==2 else 48);p.circle(night,(x,y),8 if b==2 else 45)
        if b==3:
            for j in range(9):
                p.line('#b2ffff',(x+sqrt(48**2-((j-4)*9)**2),y+(j-4)*9),(461,63+j*17))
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
        r=random.Random(762)
        p.poly('#25132a',[(4,285),(153,176),(207,117),(267,118),(312,177),(494,285)])
        for j in range(94):
            v=(j/94+t*.19)%1
            X=235+v*108+r.gauss(0,9+27*v);Y=115-v*136
            p.ellipse('#55203b' if j%2 else '#381734',X,Y,12+32*v,9+18*v)
        for j in range(5):
            pts=[(211+12*j,119)]
            for z in range(22):
                X,Y=pts[-1];pts.append((X+3*(j-2)+r.uniform(-6,6),Y+8))
            p.lines('#ce3425',pts,4);p.lines('#ff9946',pts,1)
        for j in range(120):
            d=(j*.23+t*.65)%1;X=234+d*154*sin(j);Y=120-211*d*(1-d)*abs(cos(j))+73*d*d
            p.rect('#ffb04e',X,Y,2,3)
        glow(p,232,116,89,'#ff5814')
        scatter(p,t,'#ff6028',280)
    if b==6:
        gradient(p,['#2c517e','#93e4d4','#ffd587','#155b5c']);star(p,134,86,33)
        for j in range(4):woods(p,146+j*31,1+j*.27,24+j,'#0b3f4c','#51ada0')
        for j in range(7):flower(p,15+j*76,218+15*sin(j),.52+.22*sin(j*4),t)
        garden(p,t)
    if b==7:
        ridge(p,175,54,'#371e40','#9b4765')
        for j in range(18):hall(p,26*j,232,.51,1)
        ridge(p,236,2,night,'#784369')
        array(p,192,136,1.19,t)
    if b==8:
        gradient(p,['#231b4a','#c45556','#f4a253','#733553'])
        for j in range(3):ridge(p,167+26*j,33+j,'#6f344d' if j==0 else '#342344','#fa9661')
        p.rect('#171533',-55,205,610,95)
        for j in range(5):
            k=.27+j*j*.061
            array(p,51+39*j+10*j*j,211-76*k,k,t)
    if b==9:
        globe(p,63,166,78);globe(p,390,80,48,'ember')
        for j in range(53):p.px('#7ddcf1',125+j*4,143-j,2)
        glow(p,125+211*u,143-53*u,34,'#9eebff')
    if b in (10,11):skyline(p,t,b==11)
    if b==12:observer(p,t,u,True)
    if b==13:
        globe(p,368,67,28)
        for j in range(8):orbit(p,75,200,60+j*45+18*u,36+j*24)
        ridge(p,240,13,night,'#67548a');array(p,79,167,.71,t)
    if b==14:
        capital(p,t,u,1)
        p.poly('#130e26',[(-20,-20),(235,-20),(158,282),(-20,282)])
        array(p,87,145,.88,t);p.line('#f39e58',(235,-20),(158,282),2)
        glow(p,409,56,20,'#e5fcff')
    if b==15:
        glow(p,168,105,64,'#7eb3ea')

def episode(p,i,t,u):
    a,b=divmod(i-14,8)
    # Keep travel and stride lengths inside the approved composition.
    if i in (59,62):t=6.5*u
    if a<=1:sky(p,t,u,b+8*a)
    elif a<=3:ocean(p,t,u,b+8*(a-2))
    elif a==4:ice(p,t,u,b)
    elif a<=6:dusk(p,t,u,b+8*(a-5))
    else:sight(p,t,u,b+8*(a-7))
