"""A director's portfolio: follow three real identities into use."""
import importlib.util
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("ov",ROOT/"render-overview.py")
ov=importlib.util.module_from_spec(spec)
spec.loader.exec_module(ov)
ov.W,ov.H,ov.FPS,ov.LENGTH=960,600,24,20
ov.BEATS=(0,2.8,5.0,7.5,10.0,12.6,17.25)
names=("aryan-daylight","dp_box","dp","deuce_label","deuce_bottle","auralis_logo","auralis_site")
art={n:Image.open(ROOT/"img"/(n+".jpg")).convert("RGB") for n in names}
paper,ink="#f6f4eb","#182627"


def portrait(t,closing):
    im=Image.new("RGB",(960,600),ink)
    d=ImageDraw.Draw(im)
    ov.ty(d,480,45,"Aryan Shukla",57,paper,anchor="mm")
    ov.ty(d,480,107,"Talk to me about your brand." if closing else "I lead brand identity projects at M2M.",
          43,paper,anchor="mm")
    k=ov.ease(t/.48)
    w=round(566+50*k)
    h=round(w*244/440)
    pic=art["aryan-daylight"].resize((w,h),Image.Resampling.LANCZOS,(94,22,534,266))
    im.paste(pic,((960-w)//2,314-h//2),ov.rounded(pic.size,15))
    return im


def plate(name,client,caption,bg,box1,box2,p):
    im=Image.new("RGB",(960,600),bg)
    box=tuple(a+(b-a)*p for a,b in zip(box1,box2))
    width,height=box[2]-box[0],box[3]-box[1]
    scale=min(960/width,395/height)
    size=round(width*scale),round(height*scale)
    pic=art[name].resize(size,Image.Resampling.LANCZOS,box)
    im.paste(pic,((960-size[0])//2,100+(395-size[1])//2))
    d=ImageDraw.Draw(im)
    ov.ty(d,30,52,client,48,paper)
    ov.ty(d,929,52,caption,49 if name=="dp" else 41,paper,anchor="rm")
    return im


# The bottle and storefront pulls begin on the printed / masthead detail.
shots=[
    (2.8,"dp_box","Destination Pick","Box concept","#511b30",(385,39,665,272),(85,12,673,371)),
    (5.0,"dp","Destination Pick","Wedding site","#511b30",(235,65,720,390),(0,0,760,475)),
    (8.0,"deuce_label","Vsasj Deuce","Label artwork","#242322",(0,0,760,506),(84,90,676,423)),
    (10.0,"deuce_bottle","Vsasj Deuce","On the bottle","#66330a",(523,196,677,306),(150,0,759,427)),
    (12.6,"auralis_logo","Auralis","Original identity","#0c1931",(0,0,613,494),(0,0,613,494)),
    (14.7,"auralis_site","Auralis","Online storefront","#0c1931",(311,5,462,99),(0,0,760,419)),
]


def frame(t):
    if t<2.8:
        return portrait(t,False)
    if t>=17.25:
        front=portrait(t-17.25,True)
        if t<17.65:
            prior=plate(*shots[-1][1:],1)
            # Close the portfolio like two proof sheets sliding off the desk.
            gap=round(480*ov.smooth((t-17.25)/.4))
            front.paste(prior.crop((0,0,480,600)),(-gap,0))
            front.paste(prior.crop((480,0,960,600)),(480+gap,0))
        return front
    i=max(j for j,s in enumerate(shots) if t>=s[0])
    dt=t-shots[i][0]
    current=plate(*shots[i][1:],ov.smooth((dt-.17)/1.12))
    if dt<.26:
        prev=plate(*shots[i-1][1:],1) if i else portrait(2.8,False)
        if i in (3,5):
            return Image.blend(prev,current,ov.smooth(dt/.26))
        shift=round(960*ov.smooth(dt/.26))
        prev.paste(current.crop((0,0,shift,600)),(960-shift,0))
        return prev
    return current


if __name__=="__main__":
    ov.render(ROOT/"media","work-reel",frame,1.6)
