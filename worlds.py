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
    v=sin(6*t)*12
    for d in (-1,1):
        p.poly(c,[(x,y),(x+9*d*s,y+v*s),(x+24*d*s,y+s*(v+4*cos(6*t))),(x+9*d*s,y+(v+4)*s),(x+d*s,y+3*s)])
    p.capsule(c,(x-3*s,y),(x+6*s,y-2*s),2*s,.25*s)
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
    if i==3:wing(p,20+450*u,125-60*u,1.15,t,'#391d43')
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
    p.ellipse('#2a142d',243,132,171,99*a+5)
    if a>.01:
        iris(p,243+9*sin(2*t),132,86,t,u)
    for j in range(-118,119):
        k=sqrt(max(0,1-(j/118)**2));dy=k*(1+92*a)
        for side in [-1,1]:
            X=243+j;Y=132+side*dy
            length=max(0,k*101-dy)
            if length>0:p.rect('#763452' if side<0 else '#c36352',X,Y-length if side<0 else Y,1,length+1)
            p.rect('#251229',X,Y-2,1,5)
            p.px('#ffb978',X,Y+side*4)
    glow(p,340,35,150,'#71341e')
def hatch(p,t,u):
    a=ease(u*1.7);x=237+14*a;y=176-61*a+2*sin(t*4)
    p.ellipse('#462341',240,213,133,31)
    for j in range(48):
        X=240+103*sin(j*2);Y=211+17*cos(j*2)
        p.line(['#df8156','#713546','#f49d53'][j%3],(X-19,Y+3),(X+31,Y-6),2)
    p.ellipse('#d98685',240,171,78,63)
    p.capsule('#812644',(227,192),(x,y),36,27);p.capsule('#f9ad64',(244,181),(x+15,y),22,17)
    for j in range(6):
        X=x-18+j*7;Y=y-23
        p.poly('#582043',[(X,Y+22),(X-42-8*sin(t*4+j*.4),Y-27-j*4),(X+14,Y)])
        p.line('#ff965f',(X,Y),(X-39-8*sin(t*4+j*.4),Y-25-j*4),3)
    p.ellipse('#4a1539',x,y,52,42);p.ellipse('#e06347',x,y-1,49,39)
    p.ellipse('#ffaf53',x+4,y-8,44,32)
    p.ellipse('#ffe6a0',x+21,y+13,39,19)
    p.poly('#ae433e',[(x+36,y+8),(x+67,y+12),(x+53,y+20),(x+32,y+19)])
    p.line('#492136',(x+28,y+18),(x+57,y+16),2)
    p.circle('#592036',(x+48,y+10),2)
    for j in range(6):p.ellipse('#ffe780',x-35+j*3,y+15-j*5,3,2)
    iris(p,x+9,y-5,19,t,u)
    for j in range(4):
        p.poly('#9d344d',[(x-30,y-12),(x-78,y-35+j*14+4*sin(t*4)),(x-38,y+15)])
        p.line('#ffc979',(x-35,y),(x-76,y-34+j*14+4*sin(t*4)),2)
    for j in range(-78,79):
        w=sqrt(1-(j/78)**2);top=164+15*sin(j*.134)+6*cos(j*.36)
        Y=171+63*w
        if Y>top:
            c=tint('#654980','#90e6da',.5+.5*sin(j*.023+.42))
            p.rect(c,240+j,top,1,Y-top);p.rect('#fff7ca',240+j,top,1,3)
    for j in range(40):
        X=240+70*sin(j*7);Y=191+16*sin(j*4)
        p.ellipse('#ecf8cf',X,Y,j%3+1,1)
    for j in [-1,1]:
        X=240+j*(30+65*a);Y=105-41*sin(a*3.14)+101*a
        p.poly('#b5f4e8',[(X-23,Y),(X+17,Y-24),(X+30,Y+5),(X,Y+19)])
    glow(p,318,83,89,'#352111')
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
    d=sin(t*9)*6
    p.poly('#fc926c',[(x-8*s,y),(x-24*s,y-(10+d)*s),(x-19*s,y),(x-24*s,y+(10-d)*s)])
    p.ellipse('#ffb154',x,y,15*s,7*s);p.ellipse('#fff1a1',x+4*s,y+2*s,10*s,4*s)
    p.circle('#132044',(x+8*s,y-1),2*s);glow(p,x,y,37*s,'#af6420')
def leviathan(p,t,u,i):
    x=475-240*u if i==6 else 40-40*u;y=131+7*sin(t*1.8)
    if i==6:
        p.ellipse('#0e1e3b',x+147,y,197,78)
        p.ellipse('#105674',x+128,y-45,147,34)
        for j in range(7):p.ellipse('#0c213a',x+64+j*28,y-66,21,21+9*sin(j))
        for j in range(4):
            p.lines('#3ad4cc',[(x+105+k*3,y-55+j*8+10*sin(k*.15+j)) for k in range(54)],2)
        iris(p,x+21,y-6,21,t,u)
        for side in [-1,1]:
            h=(1-ease((u-.24)*2.55))*25
            if h>0:p.ellipse('#0f223e',x+21,y-6+side*(25-h/2),25,h)
        p.lines('#40718c',[(x-39,y+20),(x+9,y+34),(x+57,y+26)],2)
        fish(p,95+95*u,136+7*sin(t*4),.6,t)
    else:
        for j in range(3):
            pts=[(x+100+j*26+k*6,y+22+sin(k*.12-t*2)*10+k*(.32+j*.19)) for k in range(44)]
            p.ribbon('#237295',pts,[5,.3]);p.lines('#64e9d6',pts[::3])
        pts=[(x+25+k*5,y+sin(k*.08-t*2)*k*.26) for k in range(65)]
        p.ribbon('#102844',pts,[47*(1-(k/73)**1.3) for k in range(65)])
        X,Y=pts[-1];v=sin(3*t)*27
        p.poly('#133351',[(X-18,Y),(X+43,Y-45+v),(X+20,Y),(X+43,Y+38+v)])
        p.ellipse('#153050',x+61,y,76,54);p.ellipse('#20678a',x+61,y-17,71,36)
        for j in range(16):
            X=x+22+j*16;Y=y-34+sin(j*.37-t*2)*j+1.6*j
            p.circle('#78ffe2',(X,Y),2+j%2);glow(p,X,Y,12,'#008569')
        p.poly('#19456c',[(x+79,y),(x+159,y+63+sin(3*t)*19),(x+111,y-7)])
        p.line('#57bdc4',(x+79,y),(x+159,y+63+sin(3*t)*19),2)
        iris(p,x+21,y-8,6,t,u)
        for j in range(12):fish(p,110+j*14-72*u,178+9*sin(j+t*5),.17,t)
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
def sage(p,t,u,i):
    close=i==10
    x=175 if not close else 179;y=(126 if not close else 106)+3*sin(3*t)
    k=1 if not close else 1.77
    def pt(a,b):return (x+a*k,y+b*k)
    def shape(c,*pts):p.poly(c,[pt(*j) for j in pts])
    def oval(c,a,b,w,h):p.ellipse(c,*pt(a,b),w*k,h*k)
    ember=ease((u-.73)*7) if i==9 else 1 if i==10 else 0
    bone=tint('#a34e53','#ffa65b',ember)
    shape('#16112c',(-88,95),(-45,11),(-17,-2),(20,34),(37,92))
    shape('#512442',(-79,81),(-41,18),(-24,11),(7,65),(-9,77))
    oval('#28152c',-23,77,49,17)
    for j in range(5):
        a=-55-j*7
        shape('#38112d',(-17,4),(a-16,-38+j*14),(-30,17))
        p.line(bone,pt(-17,3),pt(a-16,-38+j*14),k)
    oval('#231631',0,0,36,32);oval('#743049',6,2,32,26)
    shape(bone,(1,-15),(29,-5),(48,9),(20,28),(6,17))
    for d in [-1,1]:
        pts=[pt(-18+q*3,-12-q*3+d*q*q*.14+sin(t+q*.23)*2) for q in range(12)]
        p.ribbon('#431833',pts,[4*k,1]);p.circle('#ffe094',pts[-1],2*k)
    oval('#2b1129',17,-1,15,12);oval('#ffb848',19,0,11,9)
    oval('#1a132d',24,1,4,8);oval('#fff9bc',26,-2,2,2)
    for j in range(6):oval('#ffc165',-19+j*4,4+6*sin(j*.5),1.5,1.5)
    for j in range(3):p.lines('#e4a05e',[pt(-43,19+j*5),pt(-18,31+j*6),pt(6,26+j*4)],2)
    for d in [1,-1]:
        A=pt(-15*d,35);B=pt(18,61+11*d);C=pt(63+6*d,63+4*d-(16*abs(sin(u*8)) if i==9 and d==1 and u<.42 else 0))
        p.capsule('#321533',A,B,9*k,6*k);p.capsule('#692244',B,C,7*k,4*k)
        p.line(bone,B,C,2)
        for j in range(3):p.capsule(bone,C,(C[0]+k*(8+j),C[1]+k*j*3),k*2,k)
        if not close:p.ellipse('#af7459',C[0]+10,C[1],8,5)
    X,Y=(308,214) if close else (264,207)
    for j in range(9):p.capsule('#6d3035',(X+42*cos(j*4),Y+7*sin(j)),(X-20*cos(j),Y-9),4,2)
    if ember:
        glow(p,X,Y-17,126*k,'#ab4310')
        for j in range(22):
            a=X+19*cos(j*9)*k;h=(29+16*sin(8*t+j)+12*cos(j*7))*k*ember
            p.ribbon(['#f44b18','#ff9d18','#fff579'][j%3],[(a+6*sin(t*6+j+q*.7),Y-h*q/10) for q in range(11)],[9*k,.1])
        for j in range(37):
            d=(j*.347+t*.66)%1
            p.px('#ffde77',X+28*cos(j)+12*sin(7*d+j),Y-136*d,2)
        glow(p,X,Y-32,70,'#ff8319')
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
        if z==0:
            if i==0:macro(p,t,u)
            elif i<=3:skyland(p,t,u,i)
            elif i==4:
                gradient(p,['#3a397e','#f08180','#ffe1a5','#17a8be','#133464'])
                glow(p,282,89,89,'#ee9753');p.circle('#fff5b8',(282,89),25)
                cloud(p,118+t*5,56,82,'#794583','#ffa87e')
                for j in range(70):
                    y=120+j*3-u*23
                    p.rect(tint('#579fad','#09265c',j/60),-20,y,540,4)
                    for k in range(8):
                        x=240+239*sin(k*973+j*131+t*.37)
                        p.line('#fed994' if abs(x-275)<43 else '#6ee0d3',(x,y),(x+20,y+sin(j)),1)
                r=random.Random(712)
                for j in range(5):
                    pts=[(x,247+22*j-201*u**2+(10+2*j)*sin(x*.033+t*2+j)+4*cos(x*.089+t*3)+2*sin(x*.18+j+t)) for x in range(-32,530)]
                    p.poly(['#4bd0c7','#2fabbd','#1d79a0','#19517d','#0c3259'][j],pts+[(530,380),(-32,380)])
                    p.lines('#c9fbe2',pts,1)
                    for k in range(170):
                        X,Y=pts[r.randrange(len(pts))]
                        p.rect('#b2ebdc',X,Y+r.randrange(1,11),r.randrange(1,8),1)
                        p.px('#fffcef',X,Y-r.random()**3*18)
                glow(p,252,218,175,'#3297b5')
            elif i<=7:seascape(p,t,u,i)
            elif i<=10:plateau(p,t,u,i)
            else:cosmos(p,t,u,i)
        if z==1:
            if i==1:hatch(p,t,u)
            if i==5:fish(p,95+251*u,83+77*u+8*sin(t*3),1.4,t)
            if i in (6,7):leviathan(p,t,u,i)
            if i in (8,9,10):sage(p,t,u,i)
            if i==11:tower(p,t,u)
        if z==2:
            if i in (1,2,3):garden(p,t);scatter(p,t,'#ffde8e',48)
            if i in (5,6,7):seabed(p,t)
            if i in (8,9,10):scatter(p,t,'#eca56d',29)
            if i==13:
                if u>.47:glow(p,185,90,89,'#653e16')

def setup(i,N):
    D=N/30
    layers=[dict(type='otherworld',id=f'z{z}',parallax=k,shot=i,z=z) for z,k in enumerate([.58,1,1.35])]
    if i==13:layers.insert(1,dict(type='earth',radius=[[0,32],[D,79]],x=240,y=118,spin=.055,lights=1,clouds=.5,sun=[-.87,-.48,.32]))
    zoom=(1.18,1.025) if i in (0,2,7,8,11) else (1.025,1.14)
    cfg=dict(id=f'light{i}',fps=30,prewarm=0,duration=D,seed=87,layers=layers,
        camera=dict(zoom=[[0,zoom[0]],[D,zoom[1]]],x=[[0,-3],[D,3]],handheld=.12),
        post=dict(bloom=dict(threshold=218,intensity=.28,radius=3),vignette=.39,grain=3))
    path=f'scene{i}.json'
    with open(path,'w') as f:json.dump(cfg,f)
    st=RenderSettings.from_quality('final',preset='veryfast')
    sc=load_scene(path,st)
    return sc,FrameRenderer(sc,st)
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        out=pg.Surface((1440,1350))
        for i in range(14):
            sc,fr=setup(i,66);sc.step(1.38,1/30)
            out.blit(pg.transform.scale(fr.render(),(480,270)),(480*(i%3),270*(i//3)))
        pg.image.save(out,'review.png')
    else:
        frames=json.load(open('frames.json'))
        for i in map(int,sys.argv[1:]):
            N=frames[i+1]-frames[i]
            sc,fr=setup(i,N)
            writer=FFmpegWriter(f'cut{i:02}.mp4',1920,1080,30,16,'veryfast')
            for f in sc.frames():writer.write(fr.render())
            writer.close()
