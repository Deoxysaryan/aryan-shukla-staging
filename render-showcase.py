"""The eight live Scale with Aryan films. Run with optional film stems as arguments."""
from functools import lru_cache
import importlib.util
import math
import os
from pathlib import Path
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("export", ROOT/"render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ease, smooth, unit = ov.ease, ov.smooth, ov.unit
black, white, coral, fire = "#0c0c0e", "#fafafa", "#ff9359", "#b43800"
blue, navy, ice = "#144dd5", "#091836", "#a3defd"
pi = math.pi

@lru_cache(None)
def image(name):
    src = Image.open(ROOT/"img"/(name+".jpg")).convert("RGB")
    clips={"dp_mark":(0,0,400,212),"dp_box":(88,10,670,369),"auralis_site":(0,0,760,413)}
    return src.crop(clips[name]) if name in clips else src

def put(name, x, y, w, h, zoom=1, cx=.5, cy=.5, r=0):
    src=image(name)
    w,h=round(w),round(h)
    z=min(src.width/w,src.height/h)/zoom
    a=min(max(0,cx*src.width-w*z/2),src.width-w*z)
    b=min(max(0,cy*src.height-h*z/2),src.height-h*z)
    tile=src.resize((w,h),Image.Resampling.BICUBIC,box=(max(0,a),max(0,b),min(src.width,a+w*z),min(src.height,b+h*z)))
    out.paste(tile,(round(x-w/2),round(y-h/2)),ov.rounded((w,h),r) if r else None)

def fill(c):
    out.paste(c,(0,0,1200,H))

@lru_cache(512)
def face(s,size,width):
    while ov.font(size,"Bold").getlength(s)>width:
        size-=1
    assert size>=42,(s,size)
    return ov.font(size,"Bold")

def typeat(s,y,size=82,c=white,x=600,w=1084,anchor="mm",delay=None):
    font=face(s,size,w)
    if delay is not None:
        if t<delay:
            return
        y+=round(46*(1-ease((t-delay)/.39)))
    box=d.textbbox((x,y),s,anchor=anchor,font=font)
    assert box[0]>=12 and box[2]<=1188 and box[1]>0 and box[3]<H,(s,box)
    d.text((x,y),s,c,font=font,anchor=anchor)

def circle(x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)

def line(a,b,u,c,width=9):
    x=a[0]+(b[0]-a[0])*unit(u)
    y=a[1]+(b[1]-a[1])*unit(u)
    d.line((a,(x,y)),c,width)
    circle(x,y,width/2,c)

def title(a,b,y,size=100):
    typeat(a,y,size)
    typeat(b,y+size*1.12,size,coral,delay=.13)

def credit(s,c=white):
    typeat("Aryan Shukla",62,46,c,60,405,"lm")
    typeat(s,62,46,c,1140,615,"rm")

@lru_cache(4)
def shade(h):
    row=np.uint8(244*np.clip((804-np.arange(1200))/262,0,1))
    return Image.fromarray(np.tile(row,(h,1)))

def speaker(a,b,c):
    put("aryan-daylight",600,H/2,1200,H,1.02+.12*p,.38+.06*p,.33)
    out.paste(black,(0,0,1200,H),shade(H))
    typeat("Aryan",H*.26,112,white,62,532,"lm")
    typeat("Shukla",H*.26+122,112,white,62,533,"lm")
    for j,s in enumerate([a,b,c]):
        typeat(s,H*.60+j*73,62,coral if j==0 else white,65,550,"lm",.15+j*.12)

def orbit(words,y,r,dx):
    for j,(s,x,b) in enumerate(words):
        u=ease((t-.12*j)/.8)
        dx1=x-600
        dy=b-y
        a=math.atan2(dy,dx1)
        b1=(600+math.cos(a)*dx,y+math.sin(a)*dx)
        line((600,y),b1,u,coral,5)
        if u>.3:
            typeat(s,b,53,white,x,min(544,2*min(x,1200-x)-60),delay=.12*j+.07)
    r+=round(19*ease(t/1.5))
    for j in range(3):
        k=r+13+j*10
        angle=t*72+j*120
        d.arc((600-k,y-k,600+k,y+k),angle,angle+120,coral,5)
    put("aryan-daylight",600,y,r*2,r*2,1.45,.60,.33,r)

def rails(words,y):
    for i in range(5):
        x=81+218*i
        v=ease((t-i*.14)/.6)
        a=[103,154,78,179,125][i]*v
        d.rounded_rectangle((x,y-a,x+164,y+14),22,coral if i==2 else ice)
    typeat(words,y+108,68)

def crowd(y,select=True):
    for j in range(5):
        for i in range(11):
            u=math.hypot(i-5,j-2)
            k=smooth((t-.065*u)/1.2)
            x=600+(i-5)*(82+12*k)
            b=y+(j-2)*(64+4*k)
            r=19-11*k if u else 20+21*k
            circle(x,b,r,coral if not u else ov.mix_color("#bedaf7","#45516a",k))
    r=167-105*ease(t/1.4)
    d.ellipse((600-r,y-r,600+r,y+r),None,coral,6)

def journey(words,y,choose=1):
    for i,name in enumerate(words):
        x=218+i*382
        u=ease((t-.4*i)/.75)
        if i<2:
            line((x,y),(x+382,y),u,"#8e96a3",6)
        circle(x,y,25,coral if i==choose else white)
        typeat(name,y+100,61,coral if i==choose else white,x,345)
    u=2*smooth(t/2.25)
    circle(218+382*u,y,15,coral)
    x=218+382*choose
    r=49+8*math.sin(t*5)
    d.ellipse((x-r,y-r,x+r,y+r),None,coral,5)

def plan(y):
    for i,word in enumerate(["Plan","Draft","Review"]):
        u=ease((t-i*.34)/1.05)
        x=60+310*i
        b=y+i*97
        d.rounded_rectangle((x,b,x+68+375*u,b+85),18,[ice,white,coral][i])
        if u>.76:
            typeat(word,b+38,52,black,x+215,352)
    x=72+1020*smooth(t/2.85)
    line((72,y+304),(x,y+304),1,white,4)

def waveform(y):
    for i in range(59):
        x=80+18*i
        v=(1+math.sin(.29*i-5*t))*.5
        h=8+(33+86*v)*abs(math.sin(i*.72+3.4*t))
        d.rounded_rectangle((x-5,y-h,x+5,y+h),5,coral if i<59*unit(t/2.7) else ice)

def overview(i):
    if i==0:
        typeat("Aryan Shukla",87,88)
        orbit([("Founders",225,259),("Institutions",975,259),("Students & freshers",600,664)],379,126,197)
    if i==1:
        credit("Founders & businesses")
        typeat("Losing buyers?",191,107)
        journey(["Ad","Website","Sales call"],361)
        typeat("I find where sales stall and what to fix.",628,65,coral,delay=.45)
    if i==2:
        credit("Universities & incubators")
        typeat("I coach founders on",178,79)
        typeat("their own startups.",278,88,coral,delay=.1)
        orbit([("Who buys?",216,531),("Why you?",984,531)],517,112,188)
    if i==3:
        credit("Students & freshers")
        typeat("Train for your first role.",176,83)
        plan(274)
        typeat("Marketing, sales and project planning",655,58,ice)
    if i==4:
        credit("Students & freshers")
        waveform(250)
        title("Practise a pitch.","Learn to listen.",452,88)
    if i==5:
        speaker("Marketing audits","& practical training","Let’s talk.")

def founder(i):
    if i==0:
        typeat("Sales slowing down?",142,92)
        orbit([("Your offer",600,303),("Budget",236,795),("Team",964,795)],606,150,211)
        typeat("I’m Aryan Shukla.",981,77,coral)
        typeat("I review all three together.",1082,64)
    if i==1:
        fill("#510e22")
        credit("Positioning")
        typeat("Why choose you?",177,101)
        product("dp",591,980)
        typeat("I repositioned Destination Pick",1010,65)
        typeat("around weddings, not general travel.",1100,61,"#ffded0")
    if i==2:
        fill(white)
        credit("Ad spend",black)
        typeat("Buy more ads?",231,108,black)
        typeat("Rido advertised flooring adhesive.",419,74,black,delay=.17)
        typeat("Some callers wanted",584,72,black,delay=.68)
        typeat("shoe glue.",728,round(92+35*ease((t-.92)/.55)),fire,delay=.92)
        line((294,838),(906,838),ease((t-1.35)/.42),fire,13)
        typeat("I check who’s calling",952,75,black,delay=1.54)
        typeat("before increasing spend.",1047,75,black,delay=1.62)
    if i==3:
        credit("Team & agencies")
        typeat("Three suppliers.",226,101)
        orbit([("Editing",600,382),("Ads",234,794),("Website",966,794)],641,148,205)
        typeat("At NNG, I brought them",981,76)
        typeat("under one plan.",1083,80,coral)
    if i==4:
        credit("Founder workload")
        typeat("Doing it all yourself?",248,94)
        typeat("I help you decide",355,75)
        u=smooth((t-.78)/.40)+smooth((t-1.98)/.40)
        for j,s in enumerate(["what to delegate","who to hire","where M2M fits"]):
            dist=abs(j-u)
            y=690+142*(j-u)
            if dist<1.33:
                size=round(75+39*max(0,1-dist))
                typeat(s,y,size,ov.mix_color(coral,black,min(1,dist*.58)),delay=.04)
        typeat("Let’s review your workload.",1078,62,ice,delay=2.35)

def product(name,y,w):
    src=image(name)
    # Lift the original artifact out of the background; perspective settles on axis.
    w=round(w*(.79+.21*ease(t/.85)-.04*p))
    h=round(w*src.height/src.width)
    angle=5*(1-ease(t/.9))-1.8*p
    layer=src.resize((w,h),Image.Resampling.LANCZOS).convert("RGBA")
    layer.putalpha(ov.rounded((w,h),20))
    layer=layer.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    x=600-layer.width//2
    b=round(y-layer.height/2+50*(1-ease(t/.75)))
    out.paste(layer,(x,b),layer)

def service(i):
    if i==0:
        put("dp_box",600,375,1200,750,1.69-.67*ease(t/2.5),.72,.44)
        d.rectangle((0,497,1200,750),"#540d25")
        typeat("Destination Pick",562,52,"#ffd8cd")
        typeat("From travel to weddings.",665,76)
    if i==1:
        fill("#560e26")
        typeat("I led the rebrand.",105,93)
        product("dp_mark",382,740)
        typeat("Aryan Shukla  /  M2M",663,52,"#ffe3cb")
    if i==2:
        fill("#340d1c")
        product("dp",306,842)
        typeat("M2M built the wedding website.",658,68)
    if i==3:
        fill("#4c0a1e")
        typeat("Each destination got",109,79)
        typeat("its own landing page.",209,84,"#ffd0be")
        for j in [-1,1,0]:
            x=600+j*350*ease(t/.85)
            y=497+42*abs(j)
            d.rounded_rectangle((x-207,y-161,x+207,y+161),22,white)
            put("dp",x,y,395,304,1.05+abs(j)*.27,.48+j*.25,.44,16)
    if i==4:
        credit("Destination Pick")
        title("We targeted ads by","location and interest.",198,80)
        for j,s in enumerate(["Meta","Google"]):
            y=482+112*j
            typeat(s,y,63,white,208,320)
            line((366,y),(683,538),ease((t-j*.25)/.75),coral,7)
        typeat("Landing page",535,58,coral,908,404)
    if i==5:
        credit("Destination Pick")
        typeat("When a couple enquires,",205,75)
        journey(["Form","Lead","Team"],360)
        typeat("we route the lead automatically.",625,64,coral)
    if i==6:
        fill("#50091d")
        credit("Destination Pick")
        typeat("From sitemap to launch",210,74)
        typeat("6 weeks",372,160,"#ffdbba")
        for j in range(6):
            x=166+147*j
            line((x,532),(x+123,532),ease((t-.13*j)/.4),"#ffdbba",13)
        typeat("Reported by Stanley Alexander",643,51)

def nng(i):
    fill("#161022")
    credit("NNG")
    if i==0:
        title("Three vendors.","Who leads?",208,105)
        orbit([("Website",600,571),("Ads",257,1126),("Editing",943,1126)],879,180,242)
        typeat("I took the lead as system integrator.",1332,62)
    if i==1:
        title("I aligned editing,","ads and web.",248,100)
        product("nng",755,1108)
        typeat("One launch plan.",1160,94)
        typeat("NNG’s new website went live.",1300,62,coral)
    if i==2:
        title("NNG also needed","an in-house team.",239,100)
        orbit([("Sales",198,974),("Social media",1002,974)],833,166,240)
        typeat("I set up recruitment",1190,90)
        typeat("for both roles.",1317,89,coral)
    if i==3:
        typeat("Across NNG’s Meta ads",232,72)
        for j in range(2):
            a=360*619/673
            d.arc((209,336,991,1118),-90+(a if j else 0),-90+(a if j else 0)+(.001+(360-a if j else a)*ease((t-j*.6)/1.3)),coral if j else ice,39)
        typeat("673",665,212)
        typeat("lead events",871,78)
        typeat("Includes 54 hiring leads.",1240,74,coral,delay=.79)
        typeat("20 Oct to 30 Nov 2026",1375,57)

def cohort(i):
    fill(navy)
    credit("Universities & incubators")
    if i==0:
        typeat("Bring a real startup.",177,88)
        orbit([("Offer",207,452),("Buyer",993,452)],426,130,191)
        typeat("I coach founders on their own business.",658,60,ice)
    if i==1:
        typeat("Who will buy first?",175,91)
        crowd(406)
        typeat("We pick one audience and plan a test.",658,61,ice)
    if i==2:
        typeat("Optional analytics workshop",167,55,ice)
        typeat("Your 5 Growth Numbers",259,84)
        rails("Build a weekly dashboard.",550)
    if i==3:
        typeat("Where do buyers drop out?",212,77)
        journey(["Enquiries","Quotes","Sales"],365)
        typeat("Use the numbers to choose the first fix.",641,61,ice)
    if i==4:
        typeat("For students",175,88)
        waveform(372)
        typeat("I run workshops on sales,",558,70)
        typeat("teamwork and communication.",649,68,ice)

def student(i):
    fill(navy if i in (0,2) else white)
    credit("Students & freshers",white if i in (0,2) else black)
    if i==0:
        typeat("Marketing",245,112,ice)
        typeat("Who will you reach?",395,82)
        crowd(714)
        typeat("I teach you to pick a buyer.",1056,74)
    elif i==2:
        typeat("Project management",231,93,ice)
        typeat("Deadline coming up?",405,83)
        plan(578)
        typeat("Break the work into stages.",1048,74)
    else:
        skill,goal,old,a,b={
            1:("Sales","Ask before you pitch.","Here’s our pitch.","What do you","need help with?"),
            3:("Soft skills","Handle disagreement.","You’re wrong.","What worries you","about this plan?"),
            4:("Communication","Ask for a decision.","Any thoughts?","Can you approve","this by Friday?")
        }[i]
        typeat(skill,225,98,blue)
        typeat(goal,383,75,black)
        u=smooth((t-.64)/.54)
        x=600
        y=670-126*u
        size=round(96-38*u)
        typeat(old,y,size,ov.mix_color(black,"#595959",u))
        w=face(old,size,1084).getlength(old)/2
        line((x-w,y+5),(x+w,y+5),ease((t-.3)/.4),fire,10)
        typeat(a,741,96,blue,delay=.85)
        typeat(b,858,96,blue,delay=1.01)
        if i==4:
            typeat("Practise with me. Get feedback.",1071,62,black,delay=1.42)

def ai(i):
    if i==4:
        speaker("AI workshops","Bring a task.","Check the output.")
        return
    fill("#f4f6fd")
    credit("AI workshop",black)
    if i<=2:
        typeat("Would you send this?" if not i else "Check the notes.",215,91,black)
        y=453 if i==0 else 678
        typeat("AI draft",y-97,54,blue)
        s="We’ll deliver on Friday."
        typeat(s[:int(len(s)*ease(t/1.55))] if not i else s,y,85,black)
        if i==0:
            typeat("I train founders and students",831,69,black)
            typeat("to catch mistakes like this.",932,73,blue)
        else:
            d.rounded_rectangle((70,342,1130,490),36,navy)
            typeat("Delivery date: unconfirmed",410,66,white,w=983)
            if i==1:
                u=ease((t-.22)/.63)
                line((646,465),(1010,465),u,coral,6)
                typeat("Where did Friday come from?",944,74,fire,delay=.55)
            else:
                line((646,465),(1010,465),1,coral,6)
                f=face(s,85,1084)
                x=600+f.getlength(s)/2
                line((x-f.getlength("Friday."),y+6),(x,y+6),ease(t/.49),fire,11)
                typeat("Don’t promise a date.",944,78,fire)
    elif i==3:
        typeat("Give AI a rule.",228,95,black)
        typeat("Use only confirmed details.",425,74,blue)
        line((62,545),(1138,545),ease(t/.58),blue,6)
        typeat("Revised reply",672,52,blue)
        a,b="I’ll check the date","with our team."
        n=round((len(a)+len(b))*smooth((t-.55)/2.62))
        typeat(a[:n],810,98,black)
        typeat(b[:max(0,n-len(a))],936,98,black)

def reel(i):
    if i==6:
        speaker("Brand identity","I lead the work","at M2M.")
        return
    name,brand,caption,focus=[
        ("dp_mark","Destination Pick","Monogram",.5),
        ("dp_box","Destination Pick","Packaging concept",.76),
        ("deuce_label","Deuce","Label design",.5),
        ("deuce_bottle","Deuce","On the bottle",.78),
        ("auralis_logo","Auralis","Original logo",.5),
        ("auralis_site","Auralis","Storefront",.5)
    ][i]
    if i%2:
        z=1.03+(.82 if i==3 else .53)*(1-ease(t/2.5))
        put(name,600,303,1200,606,z,focus,.29 if i==5 else .5)
    else:
        fill(image(name).getpixel((2,2)))
        product(name,302,[1000,0,824,0,678][i])
    d.rectangle((0,604,1200,H),black)
    typeat(brand,672,54,white,48,471,"lm")
    typeat(caption,672,54,coral,1152,597,"rm")

films={
    "scale-overview": (overview,750,(0,2.7,6.5,10,13.5,16.75)),
    "founder-buyer-journey": (founder,1200,(0,3.4,7.4,12.4,16)),
    "service-case": (service,750,(0,2.5,5,7.75,10.75,14,17)),
    "nng-film": (nng,1500,(0,4.5,9,13.75)),
    "work-reel": (reel,750,(0,2.5,5,7.5,10,12.5,16)),
    "ai-offer": (ai,1200,(0,3.85,6.6,9,14.85)),
    "cohort-session": (cohort,750,(0,4,8,12,16)),
    "first-brief": (student,1200,(0,4,7.75,11.5,15.5))
}

def frame(when):
    global t,p,out,d
    i=max(k for k,v in enumerate(cuts[:-1]) if v<=when)
    t=when-cuts[i]
    remaining=cuts[i+1]-when
    p=t/(t+remaining)
    out=Image.new("RGB",(1200,H),black)
    d=ImageDraw.Draw(out)
    story(i)
    # Move the viewer's eye to the active skill with a travelling audio-synced cue.
    if story in (student,ai) and not (story==ai and i==4):
        color=blue if story==ai or i in (1,3,4) else coral
        line((60,H-41),(60+1080*when/ov.LENGTH,H-41),1,color,6)
    # Match cuts on the beat. Keep the AI comparison locked for the correction.
    hold=story==ai and i in (1,2)
    enter=1-ease(t/.45) if i and not hold else 0
    leave=smooth(1-remaining/.25) if i+2<len(cuts) and not hold else 0
    z=17*smooth(p)+23*enter+10*leave if not hold else 0
    if z:
        y=z*H/1200
        out=out.resize(out.size,Image.Resampling.BILINEAR,box=(z,y,1200-z,H-y))
    return out

def score(path):
    """Original synthesised grooves and edit cues, with no third-party recordings."""
    sr=ov.RATE
    n=ov.LENGTH*sr
    rng=np.random.default_rng(idx)
    mix=np.zeros((n,2))
    def play(at,data,vol,pan=0):
        a=round(at*sr)
        length=min(n-a,len(data))
        if length>0 and a>=0:
            mix[a:a+length]+=data[:length,None]*vol*np.array([1-pan,1+pan])
    def clock(length):
        return np.arange(round(sr*length))/sr
    def note(at,key,length,volume,pan=0,pad=False):
        u=clock(length)
        ph=2*pi*u*440*2**((key-69)/12)
        env=np.minimum(1,u/(.16 if pad else .008))*np.minimum(1,(length-u)/.16)
        tone=np.sin(ph+.21*np.sin(2*ph))+.18*np.sin(ph*2.004)
        play(at,tone*env*np.exp(-(1.3 if pad else 5.8)*u),volume,pan)
    key=[40,38,41,36,43,45,38,41][idx]
    for j,at in enumerate(cuts[:-1]):
        span=cuts[j+1]-at
        root=key+[0,-4,3,-2,0,3,0][j]
        for k,step in enumerate((0,12,19,26)):
            note(at,root+step,span+.32,.056 if k==0 else .022,(k-1.5)*.32,True)
        beats=max(4,round(span*2))
        for k in range(beats):
            a=at+k*span/beats
            if k%2==0 or (idx%2 and k==3):
                u=clock(.33)
                play(a,np.sin(2*pi*(53*u+2.1*(1-np.exp(-35*u))))*np.exp(-14*u)*np.minimum(1,500*u),.14)
            if (k+idx)%3:
                scale=[12,19,24,26,31,19]
                note(a,root+scale[(j+idx+k)%6],.71,.064,(-1)**k*.37)
            u=clock(.065)
            tick=np.diff(rng.normal(size=len(u)+1))*np.exp(-83*u)
            play(a+.5*span/beats,tick,.009,(-1)**k*.43)
        if j:
            u=clock(.46)
            air=np.convolve(rng.normal(size=len(u)),np.ones(11)/11,mode="same")
            play(at-.32,air*np.sin(pi*u/.46)**3,.076,(-1)**j*.36)
    f=clock(ov.LENGTH)
    mix*=np.minimum(1,(ov.LENGTH-f)/.76)[:,None]
    with wave.open(str(path),"wb") as wav:
        wav.setparams((2,2,sr,0,"NONE","not compressed"))
        wav.writeframes(np.int16(np.tanh(6*mix)*32767).tobytes())

if __name__=="__main__":
    ov.score=score
    ov.FPS=24
    for name in sys.argv[1:] or films:
        story,H,ov.BEATS=films[name]
        idx=list(films).index(name)
        ov.H=H
        ov.LENGTH=19 if story==ai else 20
        cuts=ov.BEATS+(ov.LENGTH,)
        print(name,flush=True)
        if os.getenv("PROOF"):
            sheet=Image.new("RGB",(280*len(ov.BEATS),round(H*280/1200)))
            for i,v in enumerate(ov.BEATS):
                sheet.paste(frame(cuts[i+1]-.48).resize((280,sheet.height)),(280*i,0))
            sheet.save("/tmp/check-"+name+".jpg",quality=95)
        else:
            ov.render(ROOT/"media",name,frame,1.81)
