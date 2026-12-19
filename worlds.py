"""First Light. New hand-authored wildlife and landscape layers for the pixel engine."""
import pygame as pg, numpy as np, random, math, json, sys, os
from math import sin,cos,pi,sqrt,exp
from functools import lru_cache
from engine.assets.layers import Layer, register
from engine.renderer.pen import Pen
from engine.renderer.render import load_scene, FrameRenderer
from engine.renderer.settings import RenderSettings
from engine.renderer.output import FFmpegWriter

def sat(x):return min(1,max(0,x))
def ease(x):
    x=sat(x);return x*x*(3-2*x)
def tint(a,b,t):
    return tuple(round(x+(y-x)*sat(t)) for x,y in zip(pg.Color(a)[:3],pg.Color(b)[:3]))
@lru_cache(128)
def flare(r,c):
    a=np.arange(-r,r,dtype=float)/r
    f=np.maximum(0,1-np.hypot(a[:,None],a[None,:]))**2
    return pg.surfarray.make_surface((f[:,:,None]*np.array(pg.Color(c)[:3])).astype('uint8'))
def glow(p,x,y,r,c):
    r=max(1,int(r));p.surf.blit(flare(r,c),p.P(x-r,y-r),special_flags=pg.BLEND_RGB_ADD)
def gradient(p,cols):
    for y in range(-20,300):
        v=sat(y/270)*(len(cols)-1);i=min(int(v),len(cols)-2)
        p.rect(tint(cols[i],cols[i+1],v-i),-60,y,600,1)
def scatter(p,t,col,N=70):
    r=random.Random(73)
    for i in range(N):
        x=(r.uniform(0,540)+t*r.uniform(-9,9))%540-30;y=(r.randrange(300)-t*r.uniform(3,13))%300-12
        p.px(col,x,y)
        if i%10==0:glow(p,x,y,6,'#625023')
def cloud(p,x,y,w,c,b):
    r=random.Random(int(w*31))
    for i in range(35):
        a=r.uniform(-1,1);h=(1-abs(a))*r.uniform(.04,.24)*w
        p.ellipse(b,x+a*w,y-h,w*.17,h*.86+1)
        p.ellipse(c,x+a*w,y-h-1,w*.165,h*.72)
    for i in range(9):p.rect(b,x+r.uniform(-1,1)*w,y+r.randrange(6),w*r.uniform(.12,.44),1)
def woods(p,y,s,k,c,l):
    r=random.Random(k)
    for x in range(-50,550,max(1,int(5*s))):
        h=s*r.uniform(8,35);a=y+sin(x*.04)*6+r.uniform(-5,5)
        p.line(c,(x,a),(x-2,a-h),2*s)
        for j in range(8):
            X=x+r.uniform(-8,8)*s;Y=a-h+r.uniform(-6,4)*s
            p.ellipse(c,X,Y,5*s,6*s);p.ellipse(l,X+1,Y-3*s,4*s,3*s)
def ridge(p,Y,seed,c,l):
    r=random.Random(seed);h=0
    for i in range(-50,550):
        h=h*.87+r.uniform(-2,2);y=Y+20*sin(i*.038+seed)+9*sin(i*.081)+4*cos(i*.23)+h
        p.rect(c,i,y,1,300);p.rect(l,i,y,1,1+r.random()*5+max(0,cos(i*.038+seed)*11))
def spire(p,x,y,w,h,shade,lit):
    r=random.Random(int(100+x))
    for j in range(34):
        a=x+w*r.uniform(-1,1);u=(a-x)/w;b=y-h*(1-u*u)*r.uniform(.7,1.05)
        p.poly(shade,[(a-6,y),(a-3,b),(a+6,b-4),(a+12,y)])
        p.poly(lit,[(a+4,b-3),(a+6,b-4),(a+8,b+h*r.random())])
        p.ellipse('#612e60',a,b,6,4);p.ellipse('#ed7965',a+2,b-3,4,1)
def fern(p,x,y,s,t,side=1,sea=False):
    for j in range(7):
        a=(j-3)*.38+.18*sin(t+j+x)
        dx=side*sin(a)*s*42;dy=-cos(a)*s*(55-abs(j-3)*4)
        c=['#15162e','#283252','#35506b'] if sea else ['#221337','#572757','#ad436e']
        if sea:c=['#06182e','#0a4358','#19868b']
        pts=[(x+dx*i/10+3*s*sin(i*.55+t+j),y+dy*i/10) for i in range(11)]
        p.ribbon(c[j%2],pts,[s*4*sin(i*pi/10)+.2 for i in range(11)])
        p.lines(c[2],pts[3:],.7)
        for k in range(3,10,2):
            X,Y=pts[k];p.line(c[2],(X,Y),(X+4*s,Y-2*s))
def garden(p,t):
    for x,y,s in [(24,256,2.4),(459,268,2),(70,273,1.2),(390,275,1.1)]:fern(p,x,y,s,t)
    r=random.Random(4)
    for i in range(115):
        x=r.randrange(-20,510);y=256+r.randrange(25)-35*(abs(x-240)/240)**3
        p.ellipse('#281431',x,y,12,7)
        if i%3==0:
            p.line('#954065',(x,y),(x+3,y-10))
            p.ellipse('#f78870',x+3,y-10,3,2);p.px('#fff6a0',x+3,y-11)
def wing(p,x,y,s,t,c):
    a=t*5.1
    y+=1.3*s*sin(a-.8)
    for d in (-1,1):
        pts=[(x,y)]
        for j in range(1,10):
            v=j/9;phase=a-v*1.13
            pts.append((x+d*s*(23*v-4*v*v*cos(phase)),y+s*(v*12*sin(phase)-4*sin(v*pi))))
        p.ribbon(c,pts,[s*(4.1-3.9*j/9) for j in range(10)])
        if s>.5:
            for j,(X,Y) in enumerate(pts[2:]):
                p.line(c,(X,Y),(X+d*(4+j*.56)*s,Y+(5-j*.46)*s),2*s)
    p.capsule(c,(x-5*s,y),(x+7*s,y-2*s),2.4*s,.6*s)
def skyland(p,t,u,i):
    gradient(p,['#28204d','#954b85','#ff9373','#ffe491','#e89773','#835a9c','#44214e'])
    r=random.Random(6)
    for j in range(150):p.px('#dbacb2',r.randrange(480),r.randrange(65))
    for x,y,R in ([(388,90,21),(437,58,10)] if i==1 else [(304,103-20*u,32),(369,76-12*u,14)]):
        glow(p,x,y,145,'#c45a24');p.circle('#ffefaf',(x,y),R+1);p.circle('#fffbd7',(x,y-1),R-1)
    for j in range(11):cloud(p,r.randrange(515)+4*t,r.randrange(28,116),r.randrange(16,62),'#c36782','#ffc586')
    ridge(p,141,13,'#995786','#e78689');ridge(p,161,4,'#69497b','#a86599')
    p.rect('#cb7792',-45,167,570,140)
    for j in range(600):
        x=r.randrange(-15,500);y=r.randrange(167,259)
        p.rect('#ffe29a' if abs(x-315)<r.randrange(55) else '#ea9c94',x+sin(t*2+j)*3,y,r.randrange(2,14),1)
    spire(p,63,192,72,118,'#422953','#945083');spire(p,440,194,49,85,'#502857','#b56182')
    for j in range(20):
        x=77+j*.64;p.rect('#e3b9c0' if j%4 else '#99a3ce',x,100+sin(j)*4,1,92)
        p.rect('#fff3d6',x,105+(j*13+t*62)%82,1,4)
    for j in range(24):p.ellipse('#f2bdd0',82+sin(j*3)*j,192+3*sin(t*4+j),6,3)
    woods(p,221,.75,7,'#391e50','#7e396a')
    if i==1:
        woods(p,205,1.85,49,'#351942','#793764')
        for j in range(2):
            X=43+415*j
            p.capsule('#2c173c',(X,263),(X-35,4),30,12)
            for k in range(80):
                x=X+85*cos(k*2.3);y=22+18*sin(k*3.5)+k*.22
                p.ellipse('#381439',x,y,24,13);p.ellipse('#a33d61',x+4,y+7,12,6)
                if k%9==0:
                    p.line('#ad5669',(x,y),(x,y+49));p.ellipse('#ffbd60',x,y+49,3,6)
    for j in range(9):wing(p,120+j*22+u*58,68+17*sin(j*5)+u*9,.21+.04*(j%4),t+j,'#542947')
    if i==3:
        spire(p,12,317,85,246,'#291535','#7e3451')
        for j in range(32):
            X=49+j
            p.rect('#e29cab' if j%6 else '#784575',X,92+sin(j*2)*3,1,218)
            for k in range(4):p.rect('#ffe5c9',X,97+(k*43+j*3+t*87)%179,1,9)
        wing(p,36+365*u,163-72*u,3.2,t,'#311837')
def iris(p,x,y,R,t,u):
    for j,c in [(1.16,'#20122c'),(1.06,'#44213d'),(1,'#0d2237'),(.93,'#197581'),(.8,'#40c3ae'),(.66,'#f2d373')]:p.circle(c,(x,y),R*j)
    r=random.Random(23)
    for j in range(int(R*4)):
        a=j*2.4;v=r.uniform(.57,.9)
        p.line(r.choice(['#0e666a','#bafaad','#ffe883']),(x+R*v*cos(a),y+R*v*sin(a)),(x+R*.48*cos(a),y+R*.48*sin(a)),.8)
    p.ellipse('#0a101f',x,y,R*(.55-.23*u),R*.82)
    p.ellipse('#182446',x,y-R*.42,R*.34,R*.2)
    for j,k in [(-.26,.18),(.1,.08)]:
        a=x+R*(j+.07*sin(t));b=y-.36*R
        p.circle('#fff8c7',(a,b),k*R);glow(p,a,b,R*k*3,'#ffad64')
    p.ellipse('#ffffff',x+R*.32,y+R*.53,.11*R,.05*R)
def macro(p,t,u):
    gradient(p,['#1b1139','#8e4564','#dc8658','#43204d'])
    r=random.Random(63)
    for row in range(16):
        for j in range(25):
            x=j*23-25+row%2*11;y=row*20+8*sin(j*.5)
            p.ellipse('#472043',x,y,14,15);p.ellipse(r.choice(['#ad4451','#cd6254','#863058']),x,y-3,13,15)
            p.ellipse('#faab63',x+2,y-12,8,3)
    a=ease((u-.10)*1.52)
    p.ellipse('#491831',243,132,143,106)
    p.ellipse('#240e23',243,132,122,99)
    if a>.01:
        iris(p,243+9*sin(2*t),132,86,t,u)
    for j in range(-118,119):
        k=sqrt(max(0,1-(j/118)**2));dy=k*(1+92*a)
        tilt=11*sin(pi*j/118)*(1-a)
        for side in [-1,1]:
            X=243+j;Y=132+side*dy+tilt
            length=max(0,k*102-dy-side*tilt)
            if length>0:p.rect('#763452' if side<0 else '#c36352',X,Y-length if side<0 else Y,1,length+1)
            p.rect('#251229',X,Y-2,1,5)
            for v in [9,24,41,64,83]:
                if v+6<length:
                    p.rect('#642239' if side<0 else '#9d3c46',X,Y+side*(v+2*cos(j*.09+v)),1,2)
            p.px('#ffb978',X,Y+side*4)
    glow(p,340,35,150,'#71341e')
# Wildlife pass 2. All measurements in native engine pixels.
class Rig:
    def __init__(self,p,x,y,k=1,a=0):
        self.p=p; self.x=x; self.y=y; self.k=k; self.c=k*cos(a); self.s=k*sin(a)
    def at(self,x,y):return (self.x+x*self.c-y*self.s,self.y+x*self.s+y*self.c)
    def poly(self,c,*v):self.p.poly(c,[self.at(*q) for q in v])
    def line(self,c,*v,w=1):self.p.lines(c,[self.at(*q) for q in v],max(1,round(w*self.k)))
    def dot(self,c,x,y,a,b=None):self.p.ellipse(c,*self.at(x,y),max(1,a*self.k),max(1,(b or a)*self.k))
    def leaf(self,a,b,w,c,h,curve=0):
        x,y=a;dx=b[0]-x;dy=b[1]-y;r=max(1,math.hypot(dx,dy))
        def pt(t,d):
            f=(curve+d)*sin(t*pi)/r
            return x+dx*t-dy*f,y+dy*t+dx*f
        self.poly(c,*[pt(j/8,w) for j in range(9)],*[pt(j/8,-w) for j in range(7,0,-1)])
        self.poly(h,*[pt(j/8,-w) for j in range(9)],*[pt(j/8,-w*.39) for j in range(7,0,-1)])
def hatch(p,t,u):
    r=random.Random(807)
    lift=ease((u-.08)*2.15);peek=ease((u-.65)*3.6)
    settle=7*exp(-((u-.56)/.105)**2)
    x=225+25*lift+7*peek-6*sin(lift*pi);y=175-66*lift-11*peek+2*sin(t*5)-settle
    p.ellipse('#26132f',225,218,137,26)
    for j in range(80):
        a=r.uniform(0,6.28);X=226+cos(a)*r.uniform(82,132);Y=212+sin(a)*r.uniform(10,23)
        p.line(r.choice(['#43203d','#8f4344','#cb6650','#ffbc73']),(X-32*sin(a),Y-6*cos(a)),(X+17*sin(a),Y+7*cos(a)),2)
    p.ellipse('#341933',224,179,80,47)
    p.ellipse('#864052',224,174,74,33)
    # S-curved neck, down on the nape
    for j in range(21):
        d=j/20;X=210+(x-220)*d-14*sin(d*pi);Y=191+(y-191)*d
        p.ellipse('#431734',X,Y,37-10*d,21)
        p.ellipse('#ac3842',X+6,Y,31-11*d,19)
        p.ellipse('#ff9850',X+19,Y,17-7*d,16)
        p.ellipse('#ffe498',X+28-3*d,Y,7,9)
    for j in range(15):
        a=j/15;X=x-29-22*a;Y=y+6+63*a
        Rig(p,X,Y).leaf((3,0),(-24+4*sin(t*5-j*.3),22),6,'#67223c','#ef6441',-4)
    h=Rig(p,x,y,1,.31*(1-ease((u-.21)*2.15))-.2*peek+.04*sin(4*t)+settle*.013)
    for j in range(10):
        Y=-52+8*j+4*sin(t*4-j*.32)+12*sin(pi*ease((u-.14-.009*j)*2));X=-62-23*sin(.34*j)
        h.leaf((-8,0),(X,Y),7,'#521634','#ed6843',9)
        h.leaf((-12,1),(X+6,Y+1),4,'#ae2c3a','#ffae51',8)
    h.poly('#34142d',(-47,5),(-36,-23),(-12,-34),(12,-33),(33,-19),(43,-6),(68,4),(73,15),(61,24),(29,24),(10,36),(-24,33))
    h.poly('#c43c36',(-45,4),(-33,-22),(-10,-32),(14,-30),(44,-2),(26,21),(-17,32),(-38,20))
    h.poly('#ff863b',(-39,-9),(-17,-30),(10,-31),(28,-20),(42,-3),(27,2),(10,-11),(-22,-6))
    h.line('#ffed93',(-32,-22),(-12,-32),(11,-31),(29,-19),(42,-4),w=2)
    for j in range(6):
        h.leaf((-2+j*4,-8+j*5),(-52+j*3,6+j*6),6,'#87233c','#f06338',-3)
    h.poly('#ffbd65',(-14,18),(13,7),(39,2),(62,9),(61,21),(30,22),(6,34),(-8,32))
    h.poly('#ffe7a3',(-9,22),(19,13),(36,17),(52,19),(27,23),(7,33),(-1,32))
    h.poly('#642135',(28,-3),(58,-1),(71,7),(71,16),(64,21),(55,13),(32,12))
    h.poly('#ed7235',(30,-4),(55,-2),(68,5),(71,13),(62,9),(43,8))
    h.line('#fff5ae',(32,-7),(41,-4),(57,-2),(68,5),(71,11),w=2)
    h.dot('#361531',55,3,4,2)
    h.line('#471633',(18,12),(36,15),(54,13),(63,15),w=2)
    h.dot('#511530',6,-2,19,14);h.dot('#180e27',8,-1,14,12)
    iris(p,*h.at(10,-1),9,t,.65)
    blink=1-ease(abs(u-.71)*23)
    if blink>0:h.dot('#973234',9,-13+6*blink,14,10*blink)
    h.leaf((-22,-7),(28,-12),4,'#f17436','#ffc152',-6)
    for j in range(36):
        X=r.randrange(-32,-11);Y=r.randrange(-4,16)
        h.dot(r.choice(['#ffc064','#e75530','#902338']),X,Y,r.choice([1,1,2]),1)
    # The forelimb rises behind the shell rim.
    p.capsule('#76223a',(215,180),(254,154),13,8)
    p.capsule('#cf4d32',(250,155),(274,164),10,6)
    for j in range(4):
        Rig(p,247+j*4,151+j).leaf((0,0),(-17,14),4,'#992436','#ffc251',3)
    # Turquoise shell with cast shadows and chipped edge
    for j in range(-79,80):
        w=sqrt(1-(j/79)**2);top=171+9*sin(j*.122)+5*cos(j*.36)+4*sin(j*.64)
        Y=177+55*w
        if Y>top:
            c=tint('#462444','#50bbb0',.51+.48*sin(j*.033+.4))
            p.rect(c,224+j,top,1,Y-top);p.rect('#fff1b6',224+j,top,1,3)
            p.rect('#422344',224+j,Y-7*w,1,7*w+1)
    for j in range(100):
        X=r.randrange(-64,65);Y=r.randrange(189,211)
        p.ellipse(r.choice(['#296375','#75d7bd','#498e97']),224+X,Y,r.choice([1,1,2,3]),1)
    for X,Y in [(180,165),(259,171),(282,176)]:
        p.lines('#31223f',[(X,Y+6),(X-4,Y+23),(X+4,Y+28),(X,Y+39)])
    for j in range(4):
        X=259+j*5;Y=169+3*sin(j*1.3)
        p.capsule('#672139',(X-4,157),(X,Y),4,3)
        p.capsule('#eb763b',(X-3,156),(X+1,Y-2),3,2)
        p.line('#fff2ad',(X+2,Y-3),(X,Y+4),2)
    for j in range(20):
        X=r.randrange(125,329);Y=r.randrange(223,240)
        Rig(p,X,Y).leaf((0,0),(r.randrange(-31,28),-r.randrange(4,20)),3,'#572337','#d56b42',3)
    glow(p,326,60,84,'#612f0a')
def seascape(p,t,u,i):
    r=random.Random(62)
    gradient(p,['#67eee0','#1074a1','#123e72','#112051','#080e2b'] if i==5 else ['#1c849b','#154067','#152455','#0f153a','#060d24'])
    for j in range(22):
        x=r.randint(-40,600)+8*sin(t+j)
        q=pg.Surface(p.surf.get_size(),pg.SRCALPHA)
        Pen(q,1,p.ox,p.oy).poly((99,228,255,10),[(x,0),(x+j%7*6,0),(x-141,278),(x-226,278)])
        p.surf.blit(q,(0,0))
    for j in range(310):
        x=r.uniform(-35,540);y=r.uniform(0,30)
        p.rect('#6cdbd7' if i==5 else '#428fae',x+4*sin(t*2+j),y,2+r.random()*22,1)
    for j in range(3):ridge(p,190+j*29,8*j,'#112449' if j==0 else '#081330','#15516a')
    for j in range(18):
        x=20+j*27
        for d in range(4):
            X=x+d*5;Y=198+28*sin(x)+6*sin(j+d)
            p.line('#136080',(X,260),(X,Y),3)
            p.ellipse('#518eb3',X,Y,4,2)
    for j in range(32):
        x=508-175*u-(j%8)*15;y=58+j%4*8+12*sin(t+j*.4)
        p.ellipse('#194766',x,y,5,2);p.poly('#194766',[(x+2,y),(x+8,y-3),(x+8,y+3)])
def fish(p,x,y,s,t):
    g=Rig(p,x,y,s,.105*cos(t*4))
    d=sin(t*9-1.4)*5
    for side in [-1,1]:
        g.leaf((-10,0),(-26,10*side+d),4,'#e54e46','#ffbb64',side*2)
    g.leaf((-9,-3),(1,-12-1.5*sin(t*6)),4,'#e45c49','#ffb34f',2)
    g.leaf((-17,d*.48),(14,0),7,'#ff9c49','#ffea93',-1)
    g.leaf((-13,d*.48),(12,1),4,'#ffdc70','#fffbbc',2)
    if s>.4:
        for j in range(3):g.leaf((-9+j*4,-5),(-5+j*4,2),1,'#d24134','#f7853b',1)
        g.leaf((3,2),(-7,8+sin(t*8)*3),2,'#ec6243','#fff5af',-2)
        g.dot('#37152b',8,-1,2);g.dot('#ffffca',9,-2,1)
        glow(p,x,y,31*s,'#59300b')
def leviathan(p,t,u,i,view=None,pulse=False):
    near=i==6
    T=t+(0 if near else 46/30)
    x=360-264*u if near else 89-49*u
    y=135+5*sin(T*2)
    size=2.66 if near else .84
    if view:x,y,size=view
    h=Rig(p,x,y,size,-.034+.043*sin(T*1.7))
    def wave(q):
        a=max(0,q-60)
        return .00029*a*a*sin(a*.018-T*2.84)+.000052*a*a*sin(a*.026-T*5.68)
    def side(q,b):return q,b+wave(q)
    navy='#081531';deep='#0f2c4d';sea='#116183';aqua='#2cabb0';lit='#90f7d2'
    r=random.Random(422)
    def fin(X,Y,D,B,L):
        def pos(a,b):
            return side(X+a*D+b*29,Y+a*a*B+b*L*(1-a)**.68+a*12*sin(T*2.8-a*2))
        shape=[pos(j/22,0) for j in range(23)]+[pos(j/22,(1-j/22)**.5) for j in range(21,-1,-1)]
        h.poly(navy,*shape)
        for j in range(19):
            a=j/21
            h.leaf(pos(a,0),pos(a+.06,.94*(1-a)**.5),3,deep,sea,2)
        h.line(aqua,*shape[:23],w=2)
    fin(95,2,86,-82,34)
    fin(199,-12,89,-56,30)
    for d in [-1,1]:
        h.leaf(side(318,0),side(411,53*d+19*sin(T*3)),16,deep,aqua,10*d)
        for j in range(5):h.leaf(side(322,0),side(406-j*4,(50-j*7)*d+19*sin(T*3)),4,sea,'#3d98ac',d*10)
    # Continuous contour from the blunt rostrum to the tail stock.
    def bounds(q):
        w=sqrt(max(0,1-((q-82)/82)**2)) if q<82 else .088+.912*(1-(q-82)/270)**1.42
        mid=wave(q)+9*cos(.023*q)
        return mid-57*w,mid+47*w
    for f,g,c in [(0,1,navy),(.02,.87,deep),(.055,.42,sea),(.025,.15,'#268da0'),(.01,.04,lit),(.69,.9,'#33728b'),(.72,.84,'#65acaf')]:
        lower=[];upper=[]
        for q in range(349):
            a,b=bounds(q)
            if q<23:
                v=9*(1-q/23)**2
                a+=v;b+=v
            upper.append((q,a+(b-a)*f));lower.append((q,a+(b-a)*g))
        h.poly(c,*upper,*lower[::-1])
    h.leaf(side(309,5),side(364,0),7,deep,sea)
    for j in range(540):
        q=r.randrange(20,298);a,b=bounds(q);v=r.uniform(.045,.39)
        h.dot(r.choice([sea,'#358d9f','#174c70']),q,a+(b-a)*v,r.randrange(1,3),1)
    for j in range(17):
        q=83+13*j;a,b=bounds(q)
        h.leaf((q,a+1),(q+16,a+12+(16-j)*1.3),4,deep,'#164761',2)
        h.dot(aqua,q,a+3,5,2)
        h.dot(lit,q,a+3,2,1)
    for j in range(6):
        q=72+j*6+1.4*sin(3*T-j*.4)
        h.leaf((q,-17+j*2),(q+7,26-j),3,navy,aqua,-6)
    for j in range(6):
        h.line('#123653',*[(q,bounds(q)[1]-j*2-4) for q in range(9+j*6,103,3)])
    h.line(navy,(0,12),(13,18),(35,19),(57,12),(64,11),w=3)
    h.line('#8bd2c8',(1,14),(14,20),(34,21),(47,18))
    h.leaf((14,-2),(78,-18),9,navy,'#238297',-5)
    h.dot(navy,39,-9,10,8)
    op=ease((u-.17)*2) if near else 1
    if op>.04:
        h.dot('#fa9e49',39,-9,6,5*op);h.dot('#fff798',39,-8,5,3*op);h.dot(navy,38,-9,3,5*op)
    else:h.line('#37667b',(31,-9),(39,-8),(47,-10))
    if op>.33:h.dot('#ffffff',36,-11,1.1)
    if near and not view:fish(p,49+44*u,149-33*u+7*sin(t*4),.55,t)
    for j in range(3):
        h.line(aqua,*[side(q,22+j*5+(q-68)*.18+9*sin(q*.036-T*3+j*.6)) for q in range(65,301,3)])
    fin(104,4,129,55+16*sin(T*2.84-1),35)
    for j in range(55):
        q=111+4*j;a,b=bounds(q)
        h.dot(lit if j%3==0 else aqua,q,a+.45*(b-a)+2*sin(j*.5),1.6 if j%3==0 else 1,1)
        if pulse:
            power=exp(-((j-55*u)/10)**2)
            if power>.04:glow(p,*h.at(q,a+.45*(b-a)+2*sin(j*.5)),(5+9*power)*size,'#03b9ce')
    if not near and view is None:
        for j in range(19):fish(p,122+j*12-72*u,185+12*sin(j+t*3),.14,t)
def seabed(p,t):
    r=random.Random(43)
    for j in range(36):
        x=r.randrange(510);y=258+r.randrange(20)-51*(abs(x-240)/240)**4
        fern(p,x,y,r.uniform(.42,1.45),t,sea=True)
        for k in range(4):
            X=x+r.randrange(-18,18);Y=y-r.randrange(4,36)
            p.capsule('#703c86',(x,y),(X,Y),3,1)
            p.ellipse('#fe8197',X,Y,3,2);glow(p,X,Y,9,'#833556')
    scatter(p,t,'#79dedf',95)
def cosmos(p,t,u,i):
    gradient(p,['#04081b','#171638','#352355','#521f4b'] if i==11 else ['#030414','#070f27','#10172f','#081024'])
    r=random.Random(45)
    for j in range(65):
        X=r.randrange(-30,540);Y=191-X*.35+r.gauss(0,20)
        glow(p,X,Y,r.randrange(21,66),r.choice(['#090918','#110821','#071628']))
    for j in range(2550):
        X=r.uniform(-35,515);Y=r.uniform(-25,300) if j%4==0 else 191-X*.35+r.gauss(0,21)
        if i==12:
            f=1+u**3*.72;X=240+(X-240)*f;Y=135+(Y-135)*f
        if j%69==0:
            glow(p,X,Y,9,'#7669bc');p.line('#bbb6ed',(X,Y-2),(X,Y+2))
        p.px(r.choice(['#dbe5ff','#fff4c2','#8276ac','#635a95','#48447d']),X,Y)
    if i==12:glow(p,240,135,8+100*u**5,'#f2ce9e')
def plateau(p,t,u,i):
    gradient(p,['#261536','#713461','#ec6646','#ffb34c','#6e2b48'])
    glow(p,364,114,155,'#d85a22');p.circle('#ffe289',(364,114),44)
    for j in range(6):cloud(p,48+j*93+3*t,45+17*sin(j*4),36+j*6,'#8f4355','#ff9766')
    for j in range(3):ridge(p,152+23*j,7+j,['#a54555','#713257','#431f42'][j],['#ff9161','#dc5943','#a9454a'][j])
    for j in range(13):
        x=7+j*40;h=18+15*sin(j*3.4)
        p.capsule('#361b3b',(x,215),(x+9,195-h),4,1)
        for k in range(8):
            X=x+12*cos(k);Y=190-h+4*sin(k)
            p.ellipse('#461b40',X,Y,12,5);p.ellipse('#c04f48',X,Y-3,9,1)
    p.rect('#24152a',-40,206,580,90)
    for j in range(15):
        x=-50+j*23;y=35-5*j+13*sin(j)
        p.poly('#26132b',[(x-40,-25),(x+64,-25),(x+24,y+36),(x-5,y+26)])
        if j<5:p.poly('#321730',[(x-15,-10),(x+15,55),(x-42+j,253),(x-89,249)])
    r=random.Random(68)
    for j in range(270):
        x=r.randrange(-15,496);y=r.randrange(204,281);w=r.randrange(3,18)
        p.ellipse('#381932',x,y,w,w*.3);p.rect('#743444',x-w*.6,y-w*.26,w,1)
def solve(a,b,L,M,side=1):
    dx=b[0]-a[0];dy=b[1]-a[1];d=max(.01,math.hypot(dx,dy))
    q=(L*L-M*M+d*d)/(2*d);v=side*sqrt(max(0,L*L-q*q))
    return a[0]+(dx*q-dy*v)/d,a[1]+(dy*q+dx*v)/d

def strike(T):
    # Ready, raise, accelerate, make contact, recoil. Each strike has its own arc.
    keys=[(0,.23),(1.8,.45),(3.53,.08),(4.38,1),(4.52,0),(4.67,.34),(5.27,.88),(5.45,0),(5.6,.37),(6.55,.26),(8,.21)]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if T<=b:return x+(y-x)*ease((T-a)/(b-a))
    return .21

def sage(p,t,u,i,clock=None,view=None,tools=True):
    T=t+[0,112/30,185/30][i-8] if clock is None else clock
    close=i==10
    spark=ember=ease((T-5.65)/.67)
    hit=strike(T);follow=strike(T-.085)
    flinch=ease((T-5.49)*3.1)
    breath=sin(T*3.2)
    lean=7-12*follow-17*flinch+breath*2
    k,ox,oy=view or ((1.04,46,2) if close else (.96,7,6))
    h=Rig(p,ox,oy,k)
    ink='#1b1329';dark='#48203b';rust='#984238';copper='#e27b43'
    gold=tint('#ffbd6b','#fff394',spark)
    # Torso rotates about a braced pelvis. Feet and the striker's anvil stay in world space.
    hip=(124+lean*.24,182-2*follow)
    shoulder=(163+lean*.64,133+breath*2-7*follow-5*flinch)
    h.dot('#170f24',159,221,120,10)
    tail=[(hip[0]-j*5.5,hip[1]+35*ease(j/12)+sin(j*.4-T*2)*j*.22) for j in range(21)]
    p.ribbon(ink,[h.at(*v) for v in tail],[k*(18-.85*j) for j in range(21)])
    for j,(x,y) in enumerate(tail):
        h.leaf((x+6,y),(x-7,y-22+j*.93),max(1,7-j*.3),dark,copper,1)
    def bone(a,b,A,B,lit=True):
        p.capsule(ink,h.at(*a),h.at(*b),A*k,B*k)
        p.capsule(dark if lit else '#301833',h.at(*a),h.at(*b),(A-2)*k,(B-2)*k)
        h.leaf(a,b,(A+B)*.36,rust if lit else '#59213a',copper if lit else '#904033',-2)
    def leg(a,foot,near):
        knee=solve(a,foot,54,48,-1)
        bone(a,knee,23,13,near);bone(knee,foot,13,7,near)
        for j in range(3):
            x,y=foot;tip=x+28+j*5
            bone((x,y-3+j*2),(tip-5,y-3+j*3),5,3,near)
            h.leaf((tip-7,y-5+j*3),(tip+3,y+j*3),2,copper,gold,-1)
    leg((hip[0]+18,hip[1]-4),(175,211),False)
    bone(hip,shoulder,32,35)
    sx,sy=shoulder
    for j in range(7):
        h.leaf((sx+20-j*3,sy+j*7),(sx+4-j*7,sy+21+j*6),9,rust,copper,-5)
    for j in range(6):
        x=hip[0]+(sx-hip[0])*j/5-22;y=hip[1]+(sy-hip[1])*j/5-13
        for l in range(3):
            h.leaf((x+11*l,y-9),(x-16+11*l,y+7+l*4),10,'#182035','#366069',-2)
            h.line('#70a28c',(x-13+11*l,y+4+l*4),(x-6+11*l,y-3+l*4))
    leg(hip,(141,216),True)
    X=201+lean;Y=95+breath*2-6*follow-6*flinch
    bone((sx,sy-2),(X-9,Y+3),24,20)
    for j in range(6):
        h.leaf((X+4-j*5,Y+15+j*6),(X-21-j*6,Y+10+j*6),7,rust,gold,-4)
    g=Rig(p,*h.at(X,Y),k*.88,.48-.19*follow-.26*flinch+.03*breath)
    # Split horn and layered teal facial armour
    jade='#28646a';blue='#13283b';mint='#7fc4a7'
    for j in range(5):
        g.leaf((-6,3),(-62+j*2,-22+j*13+3*sin(T*3+j)),10,blue,jade,5)
    def horn(X,Y,size):
        pts=[]
        for j in range(26):
            a=j*.178
            R=(33-j*.98)*size
            pts.append((X+R*cos(a),Y-R*sin(a)))
        p.ribbon(ink,[g.at(*q) for q in pts],[13*k,2*k])
        p.ribbon(copper,[g.at(a,b-2) for a,b in pts],[10*k,1*k])
        g.line(gold,*[(a,b-7+j*.26) for j,(a,b) in enumerate(pts)],w=2)
        for j in range(1,17,2):
            a,b=pts[j];g.line(dark,(a,b-5+j*.2),(a-3,b+4-j*.2))
    horn(-9,-19,.84)
    g.poly(ink,(-39,-15),(-16,-37),(12,-36),(33,-20),(40,-1),(51,8),(46,25),(22,33),(-4,31),(-31,17))
    g.poly(jade,(-32,-12),(-11,-34),(14,-32),(31,-18),(40,6),(18,12),(-12,25),(-30,12))
    g.poly(blue,(-26,4),(-6,-18),(29,-9),(38,4),(10,19),(-13,21))
    g.poly(rust,(-3,15),(26,1),(48,7),(43,23),(21,31),(5,28))
    g.poly(copper,(11,17),(39,8),(48,10),(40,18),(25,17),(14,22))
    g.line(gold,(8,-34),(26,-25),(34,-15),(40,0),(50,8),(46,19),w=2)
    g.line(ink,(14,18),(26,21),(43,18),w=2)
    g.dot(ink,40,9,3,2)
    g.leaf((27,23),(30,11),3,'#edb678',gold,1)
    g.leaf((39,23),(44,14),2,'#edb678',gold,1)
    blink=ease(abs(T-2.3)*9)*ease(abs(T-5.1)*9)
    g.dot(ink,18,-4,13,10)
    g.dot('#ff871f',19,-4,8,7*blink);g.dot(gold,20,-3,6,5*blink)
    g.dot(ink,22,-3,4,5*blink)
    if blink>.5:g.dot('#fff6c4',24,-5,1.5)
    g.leaf((-7,-23),(36,-8),6,jade,mint,-2)
    for j in range(4):
        g.leaf((8-j*3,4+j*4),(-26-j*3,22+j*5),6,blue,jade,-3)
        g.dot(gold,3-j*4,8+j*4,2,1)
    horn(-30,-8,1.04)
    for j in range(3):
        g.leaf((-18,4+j*4),(-55,15+12*j+4*sin(T*3+j)),6,blue,mint,-4)
    if not tools:return
    # One palm cups a dark flint. The opposite thumb pins a honey-coloured striker.
    def hand(wrist,far,angle):
        g=Rig(p,*h.at(*wrist),k,angle)
        g.poly(ink,(-5,-6),(7,-12),(18,-10),(23,1),(16,12),(0,8))
        g.poly(rust,(-4,-5),(6,-10),(16,-7),(19,3),(12,9),(0,6))
        g.leaf((-5,-5),(15,-7),4,dark,copper,-2)
        if far:
            g.poly(ink,(0,-10),(11,-15),(22,-9),(20,4),(-7,4),(-19,-4))
            g.poly('#45617b',(-16,-4),(9,-14),(20,-8),(15,0),(-3,1))
            g.poly('#9fced1',(-16,-4),(9,-14),(4,-7))
            g.line('#fff4b2',(-16,-4),(-4,0),(14,-1))
        else:
            g.poly(ink,(6,-12),(17,-21),(28,-17),(31,1),(22,6),(9,2))
            g.poly('#975138',(8,-11),(17,-19),(26,-16),(29,0),(13,1))
            g.poly('#ffc76d',(8,-11),(17,-19),(26,-16),(18,-10))
            g.line(gold,(26,-16),(29,-1),(22,2))
        for j in range(3):
            a=4+j*6;b=6-abs(1-j)*2
            for A,B in [((a-4,b),(a+2,b+1)),((a+2,b+1),(a+4,-4+j))]:
                p.capsule(ink,g.at(*A),g.at(*B),4*k,3*k)
                p.capsule(copper,g.at(*A),g.at(*B),2.8*k,2*k)
            g.leaf((a+3,-2+j),(a+6,-7+j),1.7,'#ffe2a1',gold,1)
        p.capsule(ink,g.at(-2,-4),g.at(8,-12),5*k,4*k)
        p.capsule(rust,g.at(-2,-4),g.at(8,-12),4*k,3*k)
        g.leaf((6,-12),(16,-12),3,copper,gold,-2)
    for far in [True,False]:
        a=(sx+28,sy+2) if far else (sx-4,sy+3)
        w=(276-44*flinch,189-48*flinch) if far else (231-22*hit-39*flinch,185-39*hit-2*flinch)
        e=solve(a,w,57,54) if far else solve(a,w,50,54)
        bone(a,e,14,10,not far);bone(e,w,10,7,not far)
        h.leaf((a[0]-9,a[1]-11),(a[0]+9,a[1]+13),11,'#1e3444','#549492',-3)
        for j in range(3):
            x=e[0]+(w[0]-e[0])*(.23+.14*j);y=e[1]+(w[1]-e[1])*(.23+.14*j)
            h.leaf((x+5,y-6),(x-7,y+3),4,dark,copper,-2)
        hand(w,far,.12 if far else -.48*hit+.04)
    for moment in [4.52,5.45]:
        d=T-moment
        if 0<=d<.27:
            for j in range(19):
                def point(s):return h.at(260+s*(104+85*cos(j*3)),184-s*(115+127*sin(j*7))+685*s*s)
                p.line(gold,point(max(0,d-.03)),point(d),k)
    X,Y=h.at(264,207)
    for j in range(9):p.capsule('#6d3035',(X+42*cos(j*4),Y+7*sin(j)),(X-20*cos(j),Y-9),4,2)
    if ember:
        glow(p,X,Y-17,(12+77*ember)*k,'#903608')
        for j in range(22):
            a=X+19*cos(j*9)*k;h=(29+16*sin(8*t+j)+12*cos(j*7))*k*ember
            p.ribbon(['#f44b18','#ff9d18','#fff579'][j%3],[(a+6*sin(t*6+j+q*.7),Y-h*q/10) for q in range(11)],[9*k,.1])
        for j in range(int(25*ember)):
            d=(j*.347+T*.66)%1
            p.px('#ffde77',X+28*cos(j)+12*sin(7*d+j),Y-136*d,2)
        glow(p,X,Y-26,57*ember,'#dd7115')
def tower(p,t,u):
    for j in range(3):ridge(p,167+28*j,9+j,'#12132d','#4b3668')
    r=random.Random(22)
    for i in range(75):
        x=r.randrange(500);y=r.randrange(167,241)
        p.rect('#0a1026',x-9,y,17,142);p.poly('#263059',[(x-10,y),(x,y-16),(x+10,y)])
        for j in range(7):p.rect('#ffa555',x+r.randrange(-6,6),y+r.randrange(23),2,3)
    for i in range(4):
        x=98+46*i;y=127+7*sin(i)
        p.rect('#0e1027',x,y,48,168);p.rect('#49345a',x+40,y,6,144)
        p.ellipse('#392851',x+22,y,25,16)
        for j in range(4):
            p.rect('#da7c4e',x+6+10*j,y+21,4,18);p.ellipse('#ffce75',x+8+10*j,y+21,2,4)
    p.ellipse('#0c1022',191,129,96,8)
    p.poly('#412953',[(163,128),(197,74),(212,75),(225,133)])
    a=-.46+.12*u
    def tube(x,y):return(196+x*cos(a)-y*sin(a),89+x*sin(a)+y*cos(a))
    for x,X,w in [(-61,118,13),(85,127,18),(117,127,21),(-68,-55,9),(-82,-66,5)]:
        p.poly('#372747',[tube(x,-w),tube(X,-w),tube(X,w),tube(x,w)])
        p.line('#ebb367',tube(x,-w),tube(X,-w),2);p.line('#13122e',tube(x,w-3),tube(X,w-3),5)
        p.line('#d3724c',tube(x,-w),tube(x,w),3)
    p.line('#b6faff',tube(127,-18),tube(127,18),4);glow(p,*tube(128,0),35,'#2589d4')
    p.circle('#956044',(196,89),13);p.circle('#21172c',(196,89),9);p.ring('#e79d53',(196,89),6)
    p.ellipse('#091124',113,113,9,11);p.capsule('#091124',(112,124),(111,143),6,12)
    for j in range(4):p.line('#bd715a',(111,110),(95,101+j*5),2)
    p.capsule('#101124',(113,114),tube(-82,0),5,3)
@register('otherworld')
class World(Layer):
    def render(self,p,t):
        i=self.spec['shot'];z=self.spec['z'];u=sat(t/self.scene.duration)
        if i>=14:
            if z==0:
                from episode import episode
                episode(p,i,t,u)
            return
        if z==0:
            if i==0:macro(p,t,u)
            elif i<=3:skyland(p,t,u,i)
            elif i==4:
                gradient(p,['#3a397e','#f08180','#ffe1a5','#17a8be','#133464'])
                glow(p,282,89,89,'#ee9753');p.circle('#fff5b8',(282,89),25)
                cloud(p,118+t*5,56,82,'#794583','#ffa87e')
                wave_rng=random.Random(772)
                for j in range(70):
                    y=120+j*3-u*23
                    p.rect(tint('#579fad','#09265c',j/60),-20,y,540,4)
                    for k in range(8):
                        x=wave_rng.randrange(-23,502)+5*sin(t*2+j+k)
                        p.line('#fed994' if abs(x-275)<43 else '#6ee0d3',(x,y),(x+wave_rng.randrange(2,18),y+sin(j)),1)
                r=random.Random(712)
                for j in range(5):
                    pts=[(x,247+22*j-201*u**2+(10+2*j)*sin(x*.033+t*2+j)+4*cos(x*.089+t*3)+2*sin(x*.18+j+t)) for x in range(-32,530)]
                    p.poly(['#4bd0c7','#2fabbd','#1d79a0','#19517d','#0c3259'][j],pts+[(530,380),(-32,380)])
                    p.lines('#c9fbe2',pts,1)
                    for k in range(170):
                        X,Y=pts[r.randrange(len(pts))]
                        p.rect('#b2ebdc',X,Y+r.randrange(1,11),r.randrange(1,8),1)
                        p.px('#fffcef',X,Y-r.random()**3*18)
                glow(p,252,218,115,'#17546c')
            elif i<=7:seascape(p,t,u,i)
            elif i<=10:plateau(p,t,u,i)
            else:cosmos(p,t,u,i)
        if z==1:
            if i==1:hatch(p,t,u)
            if i==5:fish(p,95+251*u,83+77*u+8*sin(t*3),1.4,t)
            if i in (6,7):leviathan(p,t,u,i)
            if i in (8,9,10):
                if i==8:sage(p,t,u,i,view=(.78,22,46))
                elif i==9:sage(p,t,u,i,view=(1.24,-42,-34))
                else:sage(p,t,u,i)
            if i==11:tower(p,t,u)
        if z==2:
            if i in (1,2,3):garden(p,t);scatter(p,t,'#ffde8e',48)
            if i in (5,6,7):seabed(p,t)
            if i in (8,9,10):scatter(p,t,'#eca56d',29)
            if i==13:
                if u>.47:glow(p,185,90,89,'#653e16')

def setup(i,N,grain=3):
    D=N/30
    layers=[dict(type='otherworld',id=f'z{z}',parallax=k,shot=i,z=z) for z,k in enumerate([.58,1,1.35])]
    if i==85:layers.append(dict(type='earth',radius=[[0,80],[D,94]],x=244,y=136,spin=.06,lights=1,clouds=.7,sun=[-.79,-.46,.42]))
    if i==13:layers.insert(1,dict(type='earth',radius=[[0,32],[D,79]],x=240,y=118,spin=.055,lights=1,clouds=.5,sun=[-.87,-.48,.32]))
    zoom=(1.18,1.025) if i in (0,2,7,11) else (1.025,1.10)
    if i in (8,9,10,16,21,24,59,65,67,82):zoom=(1.01,1.04)
    cfg=dict(id=f'light{i}',fps=30,prewarm=0,duration=D,seed=87,layers=layers,
        camera=dict(zoom=[[0,zoom[0]],[D,zoom[1]]],x=[[0,-3],[D,3]],handheld=.12),
        post=dict(bloom=dict(threshold=218,intensity=.28,radius=3),vignette=.39,grain=grain))
    path=f'scene{i}.json'
    with open(path,'w') as f:json.dump(cfg,f)
    st=RenderSettings.from_quality('final',preset='veryfast')
    sc=load_scene(path,st)
    return sc,FrameRenderer(sc,st)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        frames=json.load(open('frames.json'))
        out=pg.Surface((1440,1080))
        for row,(i,name,poses) in enumerate([(1,'hatchling',[.18,.51,.91]),(6,'awakening',[.18,.59,.9]),(7,'tidewing',[.15,.46,.79]),(9,'firekeeper',[.23,.48,.91])]):
            for col,u in enumerate(poses):
                N=frames[i+1]-frames[i];sc,fr=setup(i,N);sc.step(u*N/30,1/30)
                im=fr.render()
                out.blit(pg.transform.scale(im,(480,270)),(480*col,270*row))
                if col==2:pg.image.save(im,name+'.png')
        pg.image.save(out,'review.png')
    else:
        frames=json.load(open('frames.json'))
        for i in map(int,sys.argv[1:]):
            N=frames[i+1]-frames[i]
            sc,fr=setup(i,N)
            writer=FFmpegWriter(f'cut{i:02}.mp4',1920,1080,30,16,'veryfast')
            for f in sc.frames():writer.write(fr.render())
            writer.close()
