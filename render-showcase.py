"""Render the eight site films: python3 render-showcase.py [stem ...]."""
from functools import lru_cache
import importlib.util
import math
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("score", ROOT/"render-overview.py")
ov = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ease, smooth = ov.ease, ov.smooth
ink, paper, orange, mint = "#101819", "#faf9f5", "#ffab76", "#81e7c1"
deep, red, grey = "#063e36", "#a4380d", "#465550"

@lru_cache(None)
def asset(name):
    im = Image.open(ROOT/"img"/(name+".jpg")).convert("RGB")
    crops = {"dp_box": (88,10,670,369), "dp_mark": (0,0,400,213),
             "auralis_site": (0,0,760,419), "face": None}
    return im.crop(crops[name]) if name in crops else im

@lru_cache(512)
def fit(label, size, width):
    while ov.font(size,"Bold").getlength(label)>width:
        size -= 1
    if size < 36:
        raise ValueError((label,size))
    return ov.font(size,"Bold")

def label(x,y,s,size=72,c=paper,w=1080,anchor="mm"):
    f = fit(s,size,w)
    box = d.textbbox((x,y),s,font=f,anchor=anchor)
    if box[0]<0 or box[1]<0 or box[2]>1200 or box[3]>H:
        raise ValueError((s,box))
    d.text((x,y),s,c,font=f,anchor=anchor)

def panel(box,fill,r=32,outline=None,width=3):
    d.rounded_rectangle(tuple(round(q) for q in box),r,fill,outline,width)

def disc(x,y,r,c):
    d.ellipse((x-r,y-r,x+r,y+r),c)

def shot(name,x,y,w,h,z=1,cx=.5,cy=.5,r=0):
    src=asset(name)
    k=min(src.width/w,src.height/h)/z
    a=max(0,min(src.width-w*k,cx*src.width-w*k/2))
    b=max(0,min(src.height-h*k,cy*src.height-h*k/2))
    tile=src.resize((w,h),Image.Resampling.BICUBIC,box=(a,b,a+w*k,b+h*k))
    im.paste(tile,(round(x),round(y)),ov.rounded((w,h),r) if r else None)

def portrait(x,y,r):
    r=round(r)
    disc(x,y,r+7,paper)
    shot("aryan-daylight",x-r,y-r,2*r,2*r,1.48,.6,.34,r)

def pill(x,y,w,s,bg=paper,fg=ink,h=106):
    panel((x-w/2,y-h/2,x+w/2,y+h/2),bg,h//2)
    label(x,y-3,s,54,fg,w-60)

def path(a,b,p,c=mint,width=8):
    x,y=a
    u,v=b
    q=(x+(u-x)*p,y+(v-y)*p)
    d.line((a,q),c,width)
    disc(*q,12,c)

def hub(y,items,t,r=122):
    for j,(x,b,w,s) in enumerate(items):
        p=ease((t-.13*j)/.7)
        path((600,y),(x,b),p,orange)
        if p>.1:
            pill(x,b+60*(1-p),w,s,mint if j==0 else paper)
    portrait(600,y,r+12*ease(t))

def push(a,b,p):
    # Move intact frames as one strip so incoming and outgoing words never mix.
    x=round(1200*smooth(p))
    strip=Image.new("RGB",a.size,ink)
    strip.paste(a,(-x,0))
    strip.paste(b,(1200-x,0))
    return strip

def brand(s,fg=mint):
    label(54,64,"Aryan Shukla",43,fg,430,"lm")
    label(1146,64,s,42,fg,642,"rm")

def end(line,sub,t):
    portrait(600,H*.30,round(H*.175+12*ease(t)))
    label(600,H*.56,"Aryan Shukla",77,orange)
    label(600,H*.71+30*(1-ease(t*2)),line,73)
    label(600,H*.84,sub,54,mint)

def route(words,y,t):
    for j,s in enumerate(words):
        x=226+374*j
        if j<2:
            path((x,y),(x+374,y),ease((t-j*.57)/.69))
        pill(x,y,342,s,mint if t>.25+j*.57 else paper)
    for j in range(2):
        p=smooth((t-.12-.57*j)/.65)
        if 0<p<1:
            disc(395+j*374+38*p,y,12,orange)

def wave(y,t):
    for i in range(33):
        x=100+i*31
        r=10+abs(math.sin(i*.44+t*5))*76*(.55+.45*math.sin(i*.6-t*6))
        panel((x-8,y-r,x+8,y+r),mint if i<32*ease(t/2) else "#536563",8)

def timeline(y,t):
    for j,s in enumerate(("Plan","Draft","Review")):
        x=62+318*j
        panel((x,y+100*j,x+440,y+82+100*j),"#28423e")
        p=ease((t-.38*j)/.9)
        if p>.1:
            panel((x,y+100*j,x+82+358*p,y+82+100*j),[orange,paper,mint][j])
        if p>.6:
            label(x+220,y+36+100*j,s,49,ink)

def overview(i,t,p):
    if i==0:
        label(600,86,"Aryan Shukla",82)
        hub(373,[(600,646,710,"Students & freshers"),(247,238,430,"Founders"),(953,238,430,"Institutions")],t,144)
    elif i==1:
        brand("Founders & businesses")
        label(600,205,"Where do you lose buyers?",78)
        route(["Ad","Website","Sales call"],375,t)
        x=226+374*smooth((t-.4)/1.0)
        d.arc((x-179,298,x+179,452),0,360*ease(t/1.2),orange,8)
        label(600,573,"I audit your marketing and show you",62)
        label(600,654,"what to fix first.",69,orange)
    elif i==2:
        brand("Universities & incubators")
        label(600,187,"I coach founders using",74)
        label(600,276,"their own startups.",80,mint)
        hub(499,[(244,537,394,"Who buys?"),(956,537,394,"Why us?")],t,122)
    elif i==5:
        end("Marketing audits & training","Let’s talk about what you need.",t)
    elif i==3:
        brand("Students & freshers")
        label(600,177,"I train you for your first role.",73)
        timeline(273,t)
        label(600,652,"Marketing, sales and project planning",56,mint)
    else:
        brand("Students & freshers")
        wave(245,t)
        label(600,423,"Practise a sales pitch.",82)
        label(600,540,"Get feedback on how you",62)
        label(600,620,"listen and respond.",68,orange)

def founders(i,t,p):
    if i==0:
        label(600,120,"Sales slowing down?",86)
        hub(546,[(600,264,562,"Your offer"),(250,783,430,"Budget"),(950,783,430,"Team")],t,165)
        label(600,983,"I’m Aryan Shukla.",75,orange)
        label(600,1082,"I review all three together.",59)
    elif i==1:
        brand("Positioning")
        label(600,222,"Why should buyers",86)
        label(600,324,"choose you?",92,mint)
        shot("dp",52,444,1096,475,1+.27*p,.39,.38,24)
        label(600,1005,"For Destination Pick, I put",60)
        label(600,1090,"weddings first, not general travel.",61,orange)
    elif i==2:
        brand("Budget")
        label(600,216,"Spend more on ads?",80)
        label(600,352,"First, I check who’s calling.",66,mint)
        pill(600,564,940,"Rido advertised flooring adhesive.")
        path((600,624),(600,748),ease(t/1.2),orange)
        if t>.45:
            pill(600,794,1050,"Some callers wanted shoe glue.",orange)
        if t>.95:
            label(600,1018,"Review targeting before spending.",69,orange)
    elif i==3:
        brand("Team & agencies")
        label(600,215,"Three teams. Three plans?",76)
        hub(614,[(600,363,400,"Website"),(265,819,390,"Ads"),(935,819,390,"Editing")],t,140)
        label(600,1000,"At NNG, I brought all three",64)
        label(600,1090,"under one plan.",72,orange)
    else:
        brand("Founder workload")
        label(600,217,"Still doing it all yourself?",80)
        label(600,398,"I help you decide:",68,mint)
        for j,s in enumerate(["What to delegate","Who to hire","Where M2M can step in"]):
            x=600+round((1-ease((t-.35*j)/.84))*48)
            if t>=j*.35:
                pill(600,585+j*156+x-600,900,s,mint)
        label(600,1080,"Let’s review your workload.",64)

def services(i,t,p):
    if i==0:
        shot("dp_box",0,0,1200,750,1.25-.25*p,.73,.46)
        panel((0,470,1200,750),"#490f21",0)
        label(600,542,"Destination Pick",56,orange)
        label(600,648,"From travel to destination weddings.",68)
    elif i==1:
        label(600,85,"I led Destination Pick’s rebrand.",84)
        shot("dp_mark",224,176,752,401,1,.5,.5,30)
        label(600,646,"Aryan Shukla  /  M2M",58,orange)
    elif i==2:
        shot("dp",124,0,952,580,1+.024*p,.5,.28,18)
        label(600,642,"M2M built the wedding planning website.",60)
    elif i==3:
        label(600,97,"Different wedding destinations.",69)
        for j in (0,2,1):
            x=600+(j-1)*341*ease(t/1.1)
            panel((x-190,206-42*(j==1),x+190,539-42*(j==1)),paper,20)
            shot("dp",x-176,245-42*(j==1),352,279,1+.33*j,.23+j*.26,.42,9)
            for k in range(3):
                disc(x-152+k*18,225-42*(j==1),6,red)
        label(600,633,"We built a landing page for each.",61,orange)
    elif i==4:
        brand("Destination Pick")
        label(600,176,"We targeted ads by location",66)
        label(600,262,"and travel interests.",71,orange)
        for j,s in enumerate(["Meta","Google"]):
            path((241,412+157*j),(703,490),ease((t-.25*j)/1.1))
            pill(233,412+157*j,327,s)
        pill(872,490,495,"Destination page",mint)
    elif i==5:
        brand("Destination Pick")
        label(600,193,"When a couple enquires,",74)
        route(["Form","Lead","Team"],367,t)
        label(600,570,"we route the lead to the team",65)
        label(600,653,"automatically.",71,mint)
    else:
        brand("Destination Pick")
        label(600,196,"From sitemap to live website",67)
        label(600,391,"6 weeks",164,mint)
        path((183,535),(183+834*ease(t/1.3),535),1,orange,10)
        label(600,634,"Reported by Stanley Alexander",52)

def nng(i,t,p):
    brand("NNG")
    if i==0:
        label(600,264,"Three vendors.",107)
        label(600,393,"Who leads?",109,orange)
        hub(886,[(600,584,480,"Website"),(268,1131,383,"Ads"),(932,1131,383,"Editing")],t,184)
        label(600,1342,"I took the lead as brand manager.",63)
    elif i==1:
        label(600,232,"I aligned the ads,",86)
        label(600,341,"editing and website.",88,mint)
        shot("nng",53,489,1094,653,1.45-.45*smooth(p),.235+.09*p,.5,32)
        label(600,1284,"We launched NNG’s new site.",69)
    elif i==2:
        label(600,262,"NNG also needed",90)
        label(600,377,"people in-house.",92,mint)
        for j,s in enumerate(["Sales","Social media"]):
            x=326+548*j
            path((600,695),(x,989),ease((t-.2*j)/1.12))
            pill(x,989,490,s)
        portrait(600,703,171)
        label(600,1225,"I set up recruitment",79)
        label(600,1331,"for both roles.",82,orange)
    else:
        label(600,226,"Across NNG’s Meta ads",78)
        label(600,478,str(round(673*ease(t/1.1))),290,mint)
        label(600,713,"lead events",95)
        panel((86,874,1114,970),"#364647",25)
        split=86+1028*619/673
        x=86+1028*ease(t/1.1)
        if x>86:
            d.rectangle((86,874,min(x,split),970),mint)
        if x>split:
            d.rectangle((split,874,x,970),orange)
        if t>1:
            path((1073,943),(1073,1074),ease((t-1)/.35),orange)
            label(565,1074,"Includes 54 hiring leads.",76,orange,945)
        label(600,1282,"20 Oct to 30 Nov 2026",59)

def reel(i,t,p):
    names=["dp_mark","dp_box","deuce_label","deuce_bottle","auralis_logo","auralis_site"]
    titles=["Destination Pick","Destination Pick","Deuce","Deuce","Auralis","Auralis"]
    note=["Monogram","Packaging concept","Label design","On the bottle","Original logo","Online store"]
    if i==6:
        end("I lead brand identity at M2M.","From logo to packaging to website.",t)
        return
    x=[.28,.75,.5,.78,.5,.5][i]
    z=[1.76,1.5,1.18,1.81,1.55,1.25][i]
    if i in (0,4):
        im.paste(asset(names[i]).getpixel((1,1)),(0,0,1200,H))
        h=round(459+112*ease(p))
        w=round(h*asset(names[i]).width/asset(names[i]).height)
        shot(names[i],(1200-w)//2,(575-h)//2,w,h)
    else:
        shot(names[i],0,0,1200,575,1.01+(z-1)*(1-smooth(p)),x,[.46,.4,.48,.52,.45,.23][i])
    panel((0,575,1200,H),ink,0)
    label(48,659,titles[i],52,paper,494,"lm")
    label(1152,659,note[i],48,orange,585,"rm")


def ai(i,t,p):
    if i<4:
        brand("AI training exercise")
    if i==0:
        label(600,220,"Would you send this?",89)
        panel((62,358,1138,724),paper,38)
        label(120,449,"AI draft",49,deep,800,"lm")
        label(120,572,"We’ll deliver on Friday."[:int(24*ease(t/1.55))],78,ink,966,"lm")
        label(600,883,"I teach founders and students",61,mint)
        label(600,974,"to catch risky AI claims.",67)
    elif i in (1,2):
        label(600,208,"Check the original notes.",75)
        panel((60,330,1140,581),paper)
        label(109,392,"Call notes",48,grey,840,"lm")
        label(109,493,"Delivery date: not confirmed",67,ink,970,"lm")
        panel((60,632,1140,882),orange)
        label(109,699,"AI draft",48,ink,850,"lm")
        label(109,796,"We’ll deliver on Friday.",72,ink,980,"lm")
        if i==1:
            if t>.5:
                label(600,1026,"Where did Friday come from?",65)
        else:
            d.line((110,800,110+ease(t/.6)*fit("We’ll deliver on Friday.",72,980).getlength("We’ll deliver on Friday."),800),red,10)
            label(600,1017,"Don’t promise a date.",75,mint)
    elif i==3:
        label(600,213,"Give AI a clear rule.",78)
        pill(600,395,1060,"Use only confirmed details.",orange)
        path((600,453),(600,637),ease(t/.8))
        panel((60,636,1140,1015),paper)
        label(118,710,"Revised reply",46,deep,880,"lm")
        s="I’ll check the delivery date"
        u="with our team."
        n=int((len(s)+len(u))*ease((t-.4)/1.7))
        label(118,822,s[:n],68,ink,970,"lm")
        label(118,911,u[:max(0,n-len(s))],68,ink,970,"lm")
    else:
        end("Bring a task to my workshop.","Practise prompting and checking AI.",t)

def cohort(i,t,p):
    brand("Universities & incubators")
    if i==0:
        label(600,209,"Founders need more than a talk.",73)
        portrait(600,415,123+round(9*ease(t)))
        label(600,627,"I coach them on their own startups.",63,mint)
    elif i==1:
        label(600,190,"Who is the first buyer?",86)
        for j in range(11):
            k=abs(j-5)
            x=130+j*94
            y=388+ease((t-.05*k)/.87)*(-34 if j==5 else 33)
            c=mint if not k else ov.mix_color("#f9f8f5","#3c4d4c",smooth(t/1.4))
            disc(x,y-34,24,c)
            panel((x-37,y,x+37,y+64),c,21)
        label(600,594,"We narrow the audience",62)
        label(600,670,"and plan a test with real buyers.",59,mint)
    elif i==2:
        label(600,178,"Optional analytics workshop",66,mint)
        label(600,277,"Your 5 Growth Numbers",81)
        for j,v in enumerate([120,174,93,132,194]):
            x=210+j*193
            panel((x-58,544-v*ease((t-.18*j)/1.2),x+58,552),orange if j==2 else mint,10)
        label(600,649,"Founders build a weekly dashboard.",60)
    elif i==3:
        label(600,188,"Where are buyers dropping out?",72)
        route(["Enquiries","Quotes","Sales"],370,t)
        if t>1:
            x=785
            d.ellipse((x-58,314,x+58,430),ink,orange,7)
            label(x,362,"?",72,orange)
        label(600,577,"I teach founders to use the data",62)
        label(600,653,"to decide what to fix first.",62,mint)
    else:
        label(600,188,"For your student cohort",77)
        wave(356,t)
        label(600,532,"I run workshops on sales,",67,mint)
        label(600,623,"teamwork and communication.",65)

def student(i,t,p):
    brand("Students & freshers")
    skills=["Marketing","Sales","Project management","Soft skills","Communication"]
    label(600,239,skills[i],88,mint)
    if i==0:
        label(600,417,"Who are you trying to reach?",66)
        for j in range(5):
            for k in range(3):
                x,y=320+j*140,616+k*100
                c=orange if j==2 and k==1 else ov.mix_color(paper,"#3c4d4c",ease(t/1.7))
                disc(x,y-20,17,c)
                panel((x-29,y+4,x+29,y+42),c,12)
        r=60+178*(1-ease(t/1.3))
        d.ellipse((600-r,716-r,600+r,716+r),None,orange,5)
        label(600,1012,"I teach you to choose an audience.",69)
    elif i==2:
        label(600,438,"How do you meet a deadline?",69)
        timeline(583,t)
        label(600,1028,"Plan the work in stages.",70,orange)
    else:
        a,b,c,e={
            1:("Talk less. Ask first.","Here’s our pitch.","What do you need","help with?"),
            3:("Handle disagreement.","You’re wrong.","What concerns you","about this plan?"),
            4:("Make the next step clear.","Any thoughts?","Can you review this","by Friday?")
        }[i]
        label(600,408,a,69)
        panel((194,551,1006,693),paper,56)
        label(600,614,b,63,ink,740)
        if t>.25:
            d.line((235,622,235+728*ease((t-.25)/.55),622),red,9)
        if t>.56:
            y=round(768+89*(1-ease((t-.56)/.51)))
            panel((151,y,1049,y+239),mint,56)
            if y<845:
                label(600,y+70,c,66,ink,827)
                label(600,y+157,e,66,ink,827)
        if i==4:
            label(600,1106,"Practise with me. Get feedback.",61,orange)

films = {
    "scale-overview": (overview,750,(0,2.6,6.6,10.3,13.75,17.2)),
    "founder-buyer-journey": (founders,1200,(0,3.4,7.7,12.1,16)),
    "service-case": (services,750,(0,2.45,4.85,7.65,10.75,14,17.0)),
    "nng-film": (nng,1500,(0,4.5,9.1,13.9)),
    "work-reel": (reel,750,(0,2.5,5,7.5,10,12.5,15.7)),
    "ai-offer": (ai,1200,(0,4,8,10.6,15.3)),
    "cohort-session": (cohort,750,(0,4,8.2,12.1,16.3)),
    "first-brief": (student,1200,(0,4,7.8,11.4,15.4))
}

def scene(i,t):
    global im,d
    duration=cuts[i+1]-cuts[i]
    im=Image.new("RGB",(1200,H),deep if story in (cohort,student) else ink)
    d=ImageDraw.Draw(im)
    story(i,t,ov.unit(t/duration))
    # A gentle push follows the main action rather than scaling the player.
    if i and story not in (services,reel) and not (story==ai and i in (1,2)):
        border=round(16*smooth(t/duration),2)
        crop=border*H/1200
        if border:
            return im.resize(im.size,Image.Resampling.BILINEAR,box=(border,crop,1200-border,H-crop))
    return im

def frame(t):
    i=max(j for j,v in enumerate(cuts[:-1]) if v<=t)
    pic=scene(i,t-cuts[i])
    remaining=cuts[i+1]-t
    if remaining<.34 and i+2<len(cuts) and not (story==ai and i==1):
        pic=push(pic,scene(i+1,0),1-remaining/.34)
    return pic

if __name__=="__main__":
    ov.FPS=24
    for key in sys.argv[1:] or films:
        story,H,ov.BEATS=films[key]
        ov.H=H
        ov.LENGTH=19 if story==ai else 20
        cuts=ov.BEATS+(ov.LENGTH,)
        print(key,flush=True)
        if "PROOF" in ov.os.environ:
            sheet=Image.new("RGB",(360*len(ov.BEATS),H*3//10))
            for i,v in enumerate(ov.BEATS):
                sheet.paste(frame(cuts[i+1]-.45).resize((360,H*3//10)),(360*i,0))
            sheet.save("/tmp/check-"+key+".jpg",quality=92)
        else:
            ov.render(ROOT/"media",key,frame,1.95)
