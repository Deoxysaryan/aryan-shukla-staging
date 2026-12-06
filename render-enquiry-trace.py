"""An illustrative founder decision: diagnose an unanswered lead before buying more."""
import importlib.util
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("studio", ROOT/"render-overview.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
s.LENGTH, s.BEATS = 18, (0, 3.55, 8.15, 13.05)
ink, rust, fog = "#172228", "#ab3b0c", "#eaf0ee"
voice = (
    (.08, "Sales are flat. Should we spend more on ads?"),
    (3.65, "The ad brought a buyer. They asked for a quote. Nobody replied."),
    (8.28, "Aryan checks the handoff. His recommendation? Keep the budget. Fix follow-up."),
    (13.18, "Give each enquiry an owner. Check how many buyers get a reply."),
)
portrait=ImageOps.fit(Image.open(ROOT/"img/aryan-daylight.jpg").convert("RGB"),(474,462),centering=(.63,.4))
score_music=s.score

def score(path):
    with TemporaryDirectory() as td:
        folder=Path(td)
        bed=folder/"score.wav"
        score_music(bed)
        cmd=["ffmpeg","-loglevel","error","-y","-i",str(bed)]
        fx=["[0:a]volume=0.16[bed]"]
        for i,(when,line) in enumerate(voice,1):
            wav=folder/f"line-{i}.aiff"
            subprocess.run(["say","-v","Daniel","-r","180","-o",str(wav),line],check=True)
            sec=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(wav)]))
            limit=(s.BEATS[i] if i<len(s.BEATS) else s.LENGTH)-when-.10
            cmd+=["-i",str(wav)]
            fx.append(f"[{i}:a]atempo={max(1,sec/limit):.4f},aresample=48000,adelay={round(1000*when)}:all=1[v{i}]")
        fx.append("[bed][v1][v2][v3][v4]amix=inputs=5:duration=first:normalize=0[out]")
        subprocess.run(cmd+["-filter_complex",";".join(fx),"-map","[out]","-ac","2",str(path)],check=True)

def frame(t):
    j=max(i for i,a in enumerate(s.BEATS) if a<=t)
    dt=t-s.BEATS[j]
    im=Image.new("RGB",(1200,750), (ink if j in (0,3) else fog))
    d=ImageDraw.Draw(im)
    fg,accent=(("#fffdf8","#ffae76") if j in (0,3) else (ink,rust))
    def put(x,y,label,n,c=None):
        s.ty(d,x,y,label,n,c or fg)
    put(64,62,"SCALE WITH ARYAN",30)
    s.ty(d,1136,62,"FOUNDER EXAMPLE",27,fg,anchor="rm")
    d.line((64,103,1136,103),fill="#899593",width=2)
    lift=round(15*(1-s.ease(dt/.36)))
    if j==0:
        put(64,209,"A founder's question",44,accent)
        put(64,342+lift,"Sales are flat.",96)
        put(64,481+lift,"Buy more ads?",100)
        if dt>.55:
            d.line((67,564,67+round(721*s.ease((dt-.55)/.42)),558),fill=accent,width=8)
    elif j==1:
        put(64,201,"Follow one buyer.",78)
        for i,(x,title,sub) in enumerate(((66,"Ad","Clicked"),(433,"Quote","Requested"),(800,"Sales","No reply"))):
            p=s.ease((dt-.17*i)/.43)
            y=round(324+18*(1-p))
            d.line((x,y,x+round(280*p),y),fill=accent if i==2 else "#879a91",width=5)
            put(x,y+65,title,58)
            put(x,y+148,sub,46,accent if i==2 else ink)
        put(65,620,"The ad worked. The handoff didn't.",50)
    elif j==2:
        im.paste(portrait,(660,152)); d=ImageDraw.Draw(im)
        put(64,195,"Aryan's recommendation",40,accent)
        put(64,335+lift,"Keep the",74);put(64,423+lift,"ad budget.",77)
        put(64,557,"Fix follow-up first.",54,accent)
    else:
        put(64,197,"The team's next move",44,accent)
        put(64,345+lift,"Give every enquiry",85)
        put(64,445+lift,"one reply owner.",88)
        d.line((65,534,65+round(1000*s.ease(dt/.55)),534),fill="#66817b",width=3)
        put(64,622,"Track how many buyers get a reply.",52)
    return im

if __name__=="__main__":
    s.score=score
    s.render(ROOT/"media","enquiry-trace",frame,9.8)
