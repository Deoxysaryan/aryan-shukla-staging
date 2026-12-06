"""Destination Pick positioning case, with a separately attributed client result."""
import importlib.util
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("studio", ROOT/"render-overview.py")
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
s.LENGTH, s.BEATS = 18, (0, 3.55, 8.15, 13.05)
ink, rust, fog = "#172228", "#ab3b0c", "#eaf0ee"
voice = (
    (0.08, "Destination Pick used to sell trips."),
    (3.65, "The new offer helped couples plan a destination wedding without juggling vendors."),
    (8.28, "Couples could request a consultation on the website."),
    (13.18, "The client reported that cost per enquiry fell from $96 to $34."),
)
site = Image.open(ROOT/"img/dp.jpg").convert("RGB")
site.thumbnail((600, 430), Image.Resampling.LANCZOS)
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
            subprocess.run(["say","-v","Daniel","-r","180","-o",str(wav),line.replace("$96", "ninety-six dollars").replace("$34", "thirty-four dollars")],check=True)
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
    put(64,62,"M2M",36)
    s.ty(d,1136,62,"DESTINATION PICK",32,fg,anchor="rm")
    d.line((64,103,1136,103),fill="#899593",width=2)
    lift=round(15*(1-s.ease(dt/.36)))
    if j==0:
        put(64,203,"The original offer",48,accent)
        put(64,351+lift,"Selling trips",72)
        im.paste(site,(540,185))
    elif j==1:
        put(64,207,"The new offer",48,accent)
        put(64,335+lift,"Plan a destination wedding",72)
        put(64,445+lift,"without juggling vendors.",73)
    elif j==2:
        put(64,202,"On the website",48,accent)
        put(64,344+lift,"Request a",73)
        put(64,437+lift,"consultation",69)
        im.paste(site,(540,185))
    else:
        put(64,202,"Client-reported result",50,accent)
        put(64,351+lift,"$96 to $34",112)
        put(64,482,"per enquiry",76)
        put(64,594,"Stanley Alexander, Destination Pick",45)
    return im

if __name__=="__main__":
    s.score=score
    s.render(ROOT/"media","enquiry-trace",frame,1.2)
