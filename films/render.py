from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from io import BytesIO
import sys,base64,subprocess,tempfile
root=Path(__file__).parent
repo=root.parent
import os
three=Path(os.getenv('THREE_BUILD', root/'node_modules/three/build'))
if not (three/'three.module.js').is_file():
 raise SystemExit('Install three@0.174.0 in films/ or set THREE_BUILD to the three/build directory.')
files={p.name:p for p in three.glob('*.js')}
files.update({p.name:p for p in (repo/'img').glob('*.jpg')})
files['film.js']=root/'pencil.js'
for n in ['Bold','Regular']:
 files[n.lower()+'.ttf']=Path.home()/'Library/Fonts'/('PlusJakartaSans-'+n+'.ttf')
def deliver(r):
 name=r.request.url.split('/')[-1]
 if name.startswith('?') or not name:r.fulfill(content_type='text/html',body='<body style="margin:0"><script type=module src="/film.js"></script>')
 elif name in files:r.fulfill(path=files[name])
 else:r.fulfill(status=404,body='')
stems=["founder-buyer-journey","service-case","nng-film","work-reel","ai-offer","cohort-session","first-brief"]
def run(w,stem):
 b=w.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
 p=b.new_page(viewport={'width':1200,'height':750})
 p.route('**/*',deliver)
 p.on('pageerror',lambda err:print('error',err,flush=True))
 p.on('console',lambda m:print(m.text[:270]) if m.type=='error' else None)
 p.goto('https://preview.test/?'+stem)
 p.wait_for_function('window.ready===true',timeout=12000)
 def shot(t):
  return base64.b64decode(p.evaluate('t=>frame(t)',t))
 timing=p.evaluate('window.timing')
 fps=30
 print(stem,timing['duration'],flush=True)
 if '--render' in sys.argv:
  from score import mix
  with tempfile.TemporaryDirectory() as td:
   music=Path(td)/'score.wav'
   mix(music,timing,[0,3,-2,2,5,1,-1][stems.index(stem)])
   dest=repo/'media'/stem
   cmd=['ffmpeg','-loglevel','error','-y','-framerate',str(fps),'-f','image2pipe','-vcodec','mjpeg','-i','pipe:0','-i',str(music),'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart','-af','loudnorm=I=-16:TP=-2.5:LRA=7','-c:a','aac','-b:a','160k','-ar','48000',str(dest.with_suffix('.mp4'))]
   with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
    for j in range(timing['duration']*fps):
     ff.stdin.write(shot(j/fps))
   assert not ff.returncode
   poster=Image.open(BytesIO(shot(timing['cuts'][1]-.33)))
   poster.save(dest.with_suffix('.jpg'),quality=90,optimize=True)
 else:
  times=timing['cuts'][1:]+[timing['duration']]
  images=[Image.open(BytesIO(shot(t-.28))) for t in times]
  h=round(304*images[0].height/images[0].width)
  out=Image.new('RGB',(304*len(times),h))
  for i,im in enumerate(images):out.paste(im.resize((304,h)),(304*i,0))
  out.save(Path(tempfile.gettempdir())/('proof-'+stem+'.jpg'),quality=95)
 b.close()

if __name__=='__main__':
 with sync_playwright() as w:
  for stem in [k for k in sys.argv[1:] if k!='--render'] or stems:
   run(w,stem)
