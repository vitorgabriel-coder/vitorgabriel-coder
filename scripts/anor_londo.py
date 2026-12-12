"""Anor Londo • arte procedural e calendário de contribuições do GitHub."""
import argparse
import re
import math
import os
import random
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw

from datetime import date, timedelta
from html.parser import HTMLParser


class CalendarPage(HTMLParser):
    
    def __init__(self):
        super().__init__()
        self.days = {}
        self.headings = []
        self.in_heading = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("h1", "h2", "h3"):
            self.in_heading = True
        if tag == "td" and a.get("data-date") and "data-level" in a:
            day = date.fromisoformat(a["data-date"])
            level = int(a["data-level"])
            if not 0 <= level <= 4:
                raise ValueError("Intensidade inesperada no GitHub")
            self.days[day] = level

    def handle_endtag(self, tag):
        if tag in ("h1", "h2", "h3"):
            self.in_heading = False

    def handle_data(self, data):
        if self.in_heading:
            self.headings.append(data)

    def weeks(self):
        if not 365 <= len(self.days) <= 378:
            raise ValueError("Calendário público incompleto. GIF anterior preservado.")
        first, last = min(self.days), max(self.days)
        if (last-first).days + 1 != len(self.days):
            raise ValueError("Faltam datas no calendário do GitHub.")
        sunday = first - timedelta(days=(first.weekday()+1)%7)
        weeks = [{} for _ in range((last-sunday).days//7+1)]
        if not 52 <= len(weeks) <= 54:
            raise ValueError("Número de semanas inesperado.")
        for day, level in self.days.items():
            col, row = divmod((day-sunday).days, 7)
            weeks[col][row] = level
        active = sum(v > 0 for v in self.days.values())
        heading = " ".join(" ".join(self.headings).split())
        m = re.search(r'([0-9,]+) contributions? in the last year', heading, re.I)
        total = int(m[1].replace(",", "")) if m else None
        if total is not None and total < active:
            raise ValueError("Total incompatível com os dias ativos.")
        msg = f"Calendário público de {first} a {last} • {active} dias ativos"
        if total is not None:
            msg += f" • {total} contribuições"
        print(msg)
        if os.getenv("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
                print(msg, file=f)
        return weeks


def calendar(login):
    if not re.fullmatch(r"[a-zA-Z0-9-]{1,39}", login):
        raise ValueError("Usuário inválido")
    req = urllib.request.Request(
        f"https://github.com/users/{login}/contributions",
        headers={"User-Agent": "Anor-Londo-Profile-Calendar",
                 "Accept": "text/html", "Accept-Language": "en-US"})
    page = CalendarPage()
    with urllib.request.urlopen(req, timeout=30) as response:
        page.feed(response.read().decode("utf-8"))
    page.close()
    return page.weeks()


PAL = bytes.fromhex("""
0d0e12 16171d 202128 2b2c34 393b43 50525a 737479 99999a
c5c2b7 eee4ca 41251f 71351f a94a20 e47728 ffac42 ffda83
26232a 342e31 493a36 614639 855639 ad7646 dca965 f9ce89 551f26 982932 d94736 f16a40
503132 734037 955038 b96a39 d98a40 eead54 f6c974 ffe39a fff3c1 412a29 805035 b07747
""")
W, H, G = 464, 142, 79


def disk(d,x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r), c)


def diamond(d,x,y,r,c):
    d.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],c)


def backdrop():
    im = Image.new("P",(W,H))
    im.putpalette(PAL)
    d = ImageDraw.Draw(im)
    rng = random.Random(47)
  
    for y,c in [(0,28),(6,29),(13,30),(20,31),(28,32),(37,33),(47,34),(60,35)]:
        d.rectangle((0,y,W,G),c)
    for r,c in [(34,33),(28,34),(23,35),(17,36)]:
        disk(d,80,40,r,c)
    for x in [5,43,133,180,247,354]:
        d.polygon([(80,39),(x,78),(x+15,78)],35)
    for x,y,w,c in [(0,13,71,29),(97,8,60,28),(13,26,45,31),(100,29,79,31),
                    (166,19,109,29),(265,10,98,28),(343,21,132,30),(209,35,91,32),
                    (12,46,69,33),(83,52,121,33),(352,42,82,32)]:
        for i in range(w//2):
            u=x+rng.randrange(w)
            v=y+rng.randrange(-4,3)
            r=rng.randrange(3,15)
            d.rectangle((u-r,v,u+r,v+2),min(35,c+2))
            d.rectangle((u-r,v-1,u+r,v+1),c)
    for i in range(64):
        x,y=rng.randrange(W),rng.randrange(24,63)
        d.line((x,y,x+rng.randrange(2,14),y),rng.choice([33,34,35]))

    def tower(x,y,w,shade,lit):
        b=y+3*w
        d.rectangle((x-w,b,x+w,G),shade)
        d.polygon([(x-w-1,b),(x,y),(x+w+1,b)],shade)
        d.line((x,y-4,x,y+3),shade)
        d.line((x-1,y-2,x+1,y-2),shade)
        side=1 if x<80 else -1
        edge=x+side*w
        d.line((x,y+4,edge,b,edge,G),lit)
        d.line((x-w-1,b+1,x+w+1,b+1),shade,2)
        if w>=4:
            for a in range(x-w+2,x+w,3):
                d.line((a,b+4,a,b+12),lit)
                d.point((a,b+3),22)
            for j in (-1,1):
                a=x+j*(w+1)
                d.line((a,b-6,a,G),shade)
                d.line((a,b+14,a+j*6,b+20,a+j*6,G),shade,2)
            d.line((x-w-2,b+14,x+w+2,b+14),shade,2)
            d.line((x-w,b+15,x+w,b+15),lit)
    for i in range(58):
        tower(rng.randrange(W),rng.randrange(37,66),rng.randrange(1,5),39,32)
    for x,y,w in [(60,27,3),(95,33,3),(172,26,4),(182,36,3),(267,28,4),
                  (274,35,3),(301,22,4),(366,19,4),(379,29,3),(451,17,4)]:
        tower(x,y,w,38,32)

    for x in range(-10,W,38):
        d.rectangle((x,52,x+38,55),37)
        d.line((x,52,x+38,52),22)
        d.arc((x,55,x+38,108),180,360,37,3)
        d.rectangle((x-2,48,x+2,79),37)
        d.line((x,44,x,51),37)
    for x,y,w in [(29,3,6),(15,17,5),(44,24,4),(121,14,5),(152,14,5),
                  (137,2,7),(317,9,6),(346,9,6),(331,-3,7),(293,28,3)]:
        tower(x,y,w,37,21)
    for x in (137,331):
        d.polygon([(x-16,65),(x-16,47),(x,30),(x+16,47),(x+16,69)],37)
        d.line((x-16,47,x,30,x+16,47),22)
        disk(d,x,46,7,20)
        disk(d,x,46,6,17)
        for i in range(8):
            a=i*math.pi/4
            d.line((x,46,x+round(5*math.cos(a)),46+round(5*math.sin(a))),22)
        disk(d,x,46,2,23)
        for j in range(-3,4):
            d.line((x+3*j,56,x+3*j,65),21)
    for x,y,w in [(3,4,6),(111,26,4),(162,23,4),(308,22,4),(356,19,4),(462,5,6)]:
        tower(x,y,w,1,20)
   
    for x in (405,421,437,453):
        d.polygon([(x-8,73),(x-8,55),(x,43),(x+8,55),(x+8,73)],17)
        d.line((x-8,55,x,43,x+8,55),19)
    for x in range(0,W,6):
        d.rectangle((x,68,x+1,G),17)
        d.line((x,68,x+6,68),19)
        d.line((x,69,x+6,69),1)
    d.rectangle((0,73,W,79),1)
    for x in range(0,W,12):
        d.rectangle((x,74,x+8,79),0)
        d.line((x,74,x+8,74),4)
        d.rectangle((x,80,x+10,82),3)
        d.line((x,80,x+9,80),6)
        d.line((x+3,83,x+10,83),2)
    d.rectangle((0,84,W,H),0)
    
    for side in (-1,1):
        for i in range(3):
            a=427+side*(14+6*i)
            d.line((a,135,a,112,a-side*3,104,a-side*8,97,427,91-i*3),[4,3,2][i],2)
        d.line((427+side*5,130,427+side*5,112,427,105),19,2)
        d.line((427+side*9,130,427+side*9,114,427+side*5,108),3,2)
        d.line((427+side*12,132,427+side*32,132),3)
        diamond(d,427+side*30,111,2,5)
    diamond(d,427,100,4,20)
    diamond(d,427,100,2,22)
    d.line((427,113,427,130),21)
    d.polygon([(173,14),(182,6),(282,6),(291,14),(282,22),(182,22)],16,21)
   
    glyph = dict(A='0e1111111f1111',R='1e11111e141211',D='1e11111111111e',
                 O='0e11111111110e',U='1111111111110e',L='1010101010101f',
                 T='1f040404040404',I='0e04040404040e',M='111b1515111111',
                 S='0f10100e01011e',N='11191915131311')
    for i,ch in enumerate("ANOR LONDO"):
        x=189+9*i
        if ch==' ':
            continue
        for j,bits in enumerate(bytes.fromhex(glyph[ch])):
            for k in range(5):
                if bits & (16>>k):
                    d.point((x+k,12+j),0)
                    d.point((x+k,11+j),36 if j<4 else 35)

    for x,s in [(179,-1),(284,1)]:
        d.line((x,14,x+s*23,14),20)
        diamond(d,x,14,2,22)
    return im


def bell(d,t):
    a=t-102
    shift=round(8*math.sin(a*.61)*math.exp(-a/10)) if a>0 else 0
    x=427+shift
    for k in (-1,1):
        d.line((427+k*24,0,427,8),0,2)
        for i in range(7):
            d.point((427+k*i*4,8-i),6)
    d.line((427,0,427,9),0,3)
    d.polygon([(427,5),(x-9,11),(x-11,22),(x-16,27),(x+16,27),
               (x+11,22),(x+9,11)],0)
    d.polygon([(427,6),(x-8,12),(x-10,22),(x-13,25),(x+13,25),
               (x+9,22),(x+7,11)],19)
    d.line((427,7,x-6,12,x-8,21,x-12,25),22,2)
    d.line((x-9,21,x+9,21),21)
    d.line((x-14,26,x+14,26),15 if a>0 else 22)
    diamond(d,x,16,3,21)
    diamond(d,x,16,1,0)
    disk(d,x-shift,29,2,22)
    if a>0:
        for r in (a*4,a*4-10):
            if r>12:
                for start in (145,325):
                    d.arc((427-r,24-r,427+r,24+r),start,start+70,21)


def ease(t,start,end):
    u=max(0,min(1,(t-start)/(end-start)))
    return u*u*(3-2*u)


def boss(d,t):
   
    fall=ease(t,98,108)
    x=428+round(6*fall)
    y=G+round(15*fall)
    def poly(c,*pts):
        d.polygon([(x+a,y+b) for a,b in pts],c)
    def line(c,*pts):
        d.line([(x+a,y+b) for a,b in pts],c)
    flutter=round(2*math.sin(t*.35))
    
    poly(24,(2,-27),(13,-22),(22,-6+flutter),(16,-8),(19,-1),(5,-7))
    line(25,(10,-22),(18,-8+flutter))
    for side in (-1,1):
        b=side*10
        poly(0,(0,-17),(b,-13),(b+3,0),(b-5,0),(b-3,-4))
        poly(21,(b,-13),(b+2,-7),(b,-2),(b-3,-8))
        line(23,(b-2,-10),(b,-12),(b+2,-9))
        line(22,(b-4,-1),(b,-2))
    poly(0,(-11,-29),(10,-29),(6,-17),(11,-10),(0,-5),(-12,-10),(-7,-17))
    for j in (0,4,8):
        poly(20,(-8,-26+j),(7,-26+j),(5,-22+j),(-2,-18+j),(-7,-22+j))
        line(22,(-7,-24+j),(-2,-20+j),(6,-24+j))
    poly(22,(-10,-28),(7,-29),(4,-24),(-3,-20),(-8,-23))
    diamond(d,x-2,y-25,3,19)
    diamond(d,x-2,y-25,1,15)
   
    for k in (-1,1):
        for j in (6,3,0):
            tip=k*(18-j)
            poly(0,(6*k,-26+j),(tip,-35+j),(14*k,-24+j),(8*k,-22+j))
            poly(21,(7*k,-26+j),(tip,-33+j),(12*k,-25+j),(9*k,-24+j))
            line(23,(7*k,-26+j),(tip,-34+j))
    
    poly(24,(-5,-39),(3,-47),(12,-48),(26,-41+flutter),(17,-42+flutter),
         (22,-37+flutter),(6,-41),(0,-36))
    poly(26,(-4,-39),(1,-46),(10,-48),(24,-42+flutter),(12,-44),(4,-43))
    line(27,(0,-44),(6,-47),(14,-46+flutter))
    
    poly(0,(-14,-32),(-8,-41),(1,-43),(7,-38),(2,-28),(-6,-26),(-8,-31))
    poly(21,(-12,-33),(-7,-40),(1,-42),(5,-38),(0,-29),(-5,-28),(-6,-34))
    poly(22,(-13,-32),(-7,-40),(0,-41),(-4,-36))
    line(15,(-13,-32),(-7,-40),(0,-42))
    poly(0,(-10,-35),(1,-37),(-6,-32))
    line(9 if 65<t<98 else 14,(-9,-35),(-5,-35))
    line(23,(5,-39),(-2,-33),(-4,-28))

    lift=ease(t,65,77)
    sweep=ease(t,78,86)
    hx=x-13+round(2*lift-9*sweep)
    hy=min(G-6,y-17-round(3*lift-5*sweep))
    angle=math.radians(196+53*lift-66*sweep-5*fall)
    u,v=math.cos(angle),math.sin(angle)
    def point(a,b=0):
        return (round(hx+a*u-b*v),round(hy+a*v+b*u))
    if 79<=t<=87:
        for j in range(3):
            r=55-j*2
            start=round(math.degrees(angle))
            d.arc((hx-r,hy-r,hx+r,hy+r),start,max(start+1,min(249,start+48)),[9,22,21][j])
    d.line((x-11,y-24,hx,hy),1,6)
    d.line((x-11,y-25,hx,hy-1),21,2)
  
    d.line([point(-16),point(43)],0,4)
    d.line([point(-16),point(43)],21,2)
    d.line([point(-16,1),point(43,1)],23)
    diamond(d,*point(-16),2,22)
    for k in (-9,9,31,37):
        d.line([point(k,-1),point(k,1)],19,2)
    a,b=point(37)
    drift=round(2*math.sin(t*.42))
    d.polygon([(a,b),(a+3,b+4),(a+11,b+6+drift),(a+6,b+7+drift),
               (a+7,b+10+drift),(a,b+6)],25)
    d.line([(a,b),(a+3,b+4),(a+10,b+6+drift)],27)
    d.polygon([point(38),point(44,-5),point(59),point(44,5)],0)
    d.polygon([point(39),point(44,-4),point(57),point(44,4)],7)
    d.polygon([point(40),point(44,3),point(57)],9)
    d.line([point(41),point(55)],23)
    diamond(d,*point(40),2,22)
    disk(d,hx,hy,3,19)
    d.line((hx-2,hy-2,hx+1,hy-2),23)


def knight(d,t,x):
    if 79<=t<=87:

        disk(d,x,G-6,6,0)
        disk(d,x,G-6,5,5)
        a=(t-79)*.78
        u,v=round(4*math.cos(a)),round(4*math.sin(a))
        disk(d,x+u,G-6+v,3,8)
        d.arc((x-7,G-13,x+7,G),150,330,14,2)
        d.line((x-18,G-2,x-6,G-2),12)
        return
    run=t<67
    y=G-(int(t%6<3) if run else 0)+round(4*(ease(t,87,91)-ease(t,91,96)))
    step=round(6*math.sin(t*math.pi/4)) if run else 4
    for s in (-1,1):
        foot=x+s*step
        d.line((x,y-8,foot,G-1),0,4)
        d.line((foot-1,G-1,foot+2,G-1),6,2)
    wave=round(2*math.sin(t*.7))
    d.polygon([(x,y-15),(x-10,y-17+wave),(x-21,y-13-wave),(x-14,y-12),
               (x-18,y-9),(x-6,y-11),(x,y-7)],11)
    d.line((x,y-15,x-9,y-17+wave,x-20,y-13-wave),14,2)
    d.rectangle((x-5,y-15,x+4,y-6),0)
    d.rectangle((x-3,y-14,x+3,y-9),6)
    d.line((x-4,y-8,x+3,y-8),21)
    d.polygon([(x-4,y-16),(x-4,y-22),(x,y-25),(x+5,y-23),(x+6,y-16),(x,y-14)],0)
    d.polygon([(x-3,y-17),(x-3,y-21),(x,y-24),(x+4,y-22),(x+5,y-17)],7)
    d.line((x-2,y-22,x+4,y-22),9)
    d.line((x,y-20,x+6,y-20),0,2)
    d.line((x+2,y-20,x+5,y-20),15)
    d.line((x-5,y-15,x+4,y-15),13,2)
    disk(d,x-3,y-12,3,3)
    d.line((x-5,y-13,x-2,y-14,x,y-12),8)
    a=.38-.9*ease(t,66,73)+1.1*ease(t,87,91)-1.9*ease(t,91,98)+1.6*ease(t,101,110)
    h=x+6
    k=y-10
    hot=88<=t<=104
    u,v=round(20*math.cos(a)),round(20*math.sin(a))
    d.line((h,k,h+u,k+v),10 if hot else 1,4)
    d.line((h,k,h+u,k+v),14 if hot else 7,2)
    d.line((h,k-1,h+u,k+v-1),15 if hot else 9)
    d.line((h-v//5,k+u//5,h+v//5,k-u//5),22,2)
    if 93<=t<=101:
        for j,col in enumerate([12,14,15]):
            r=30-j*2
            d.arc((h-r,k-r,h+r,k+r),int(360+math.degrees(a)),
                  int(390-13*max(0,t-97)),col,2)


def frame(bg,weeks,t):
    im=bg.copy()
    d=ImageDraw.Draw(im)
    x=round(12+374*min(t/66,1)+16*ease(t,78,88)+5*ease(t,91,97))
    active=[]
    for col,week in enumerate(weeks):
        a=10+col*7
        for row,level in week.items():
            b=87+row*7
            passed=x>=a+2
            tone=(2,11,12,13,14)[level] if passed else (2,20,21,22,23)[level]
            d.rectangle((a,b,a+4,b+4),tone)
            d.line((a+1,b,a+3,b),tone+1)
            if level and passed:
                active.append((a+2,b+2))
                d.rectangle((a+1,b+1,a+3,b+3),tone+1)
                if level>=3:
                    d.point((a+2,b+2),9)
                if x-a<20 and t<68:
                    d.line((a+2,b-1,a+2,b-5),14)
            if 0<=x-a<8 and t<67 and not level:
                d.line((a,b,a+4,b),6)
    for i in range(12):
        a=x-((t*3+i*7)%33)
        b=79-((t+i*3)%9)
        if t<68:
            d.point((a,b),[12,13,15][i%3])
    if 83<=t<97:
        for i,(a,b) in enumerate(active[::max(1,len(active)//24)]):
            u=ease(t,83+i%4,94+i%3)
            p=round(a+(419-a)*u)
            q=round(b+(62-b)*u-25*math.sin(math.pi*u))
            d.line((p,q,p+2,q-1),15)
    bell(d,t)
    boss(d,t)
    knight(d,t,x)
    if 96<=t<=110:
        for i in range(21):
            s=(t-96)*(.9+i%4*.46)
            p=round(426+s*math.cos(i*2.4))
            q=round(58+s*math.sin(i*2.4)-s*.45)
            d.line((p,q,p+1,q-1),[13,15,22][i%3])

    im.paste(bg.crop((0,G+1,W,85)),(0,G+1))
    if t<67:
        d.line((x-13,80,x,80),13)
        d.line((x-4,80,x,80),15)
    return im


def render(weeks,out):
    bg=backdrop()
    start=frame(bg,weeks,0)
    frames=[]
    for t in range(128):
        im=frame(bg,weeks,t)
        if t>=110:

            edge=round(469-500*ease(t,110,128))
            for y in range(H):
                p=max(0,min(W,edge+round(12*((y-24)/120)**2)))
                if p<W:
                    im.paste(start.crop((p,y,W,y+1)),(p,y))
                    if p>0:
                        im.putpixel((p,y),20 if y<80 else 5)
        frames.append(im.resize((W*2,H*2),Image.Resampling.NEAREST))
    out=Path(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    frames[0].save(out,save_all=True,append_images=frames[1:],duration=70,
                   loop=0,disposal=1,optimize=True)
    print(out, out.stat().st_size, "bytes")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("login", nargs="?",default=os.getenv("GITHUB_REPOSITORY_OWNER","vitorgabriel-coder"))
    parser.add_argument("--out",default="assets/anor-londo.gif")
    args=parser.parse_args()
    render(calendar(args.login),args.out)
