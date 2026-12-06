# /// script
# requires-python = ">=3.11,<3.12"
# dependencies = ["mlx-lm", "mlx-audio"]
# ///
import base64, json, re, secrets, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from threading import BoundedSemaphore
from collections import OrderedDict

import mlx.core as mx
import numpy as np
from mlx_lm import load, generate
from mlx_audio.tts.utils import load_model

root = Path(__file__).resolve().parent

port = 8765
origin = os.getenv("ARYAN_ORIGIN", "https://deoxysaryan.github.io")
pool = ThreadPoolExecutor(1)
slot = BoundedSemaphore(1)
sessions = OrderedDict()
facts = """I help founders find what’s holding back sales, set marketing priorities and lead the work. I also mentor founders and train students.
I review your offer, ads, website and sales follow-up together. You get a list of fixes in priority order, who owns each one and how to measure progress.
The marketing audit is paid. Tell me what you want to solve on WhatsApp. I’ll ask a few questions before we arrange a call and discuss scope and fees.
I can lead your team and agencies as a system integrator, by project or on a monthly retainer. M2M can handle the parts your team can’t cover.
Before increasing spend, I’d compare the promise in your ad with the page buyers see and what they tell sales. At Rido, some callers wanted shoe glue, not sports flooring adhesive.
For NNG, I coordinated content, campaigns and the website. Meta recorded 673 lead events, including 54 for hiring. These aren’t sales or unique buyers.
You can join through college, a paid cohort or one-to-one mentoring. We practise marketing, sales, project management, communication and soft skills.
I run workshops for universities and incubators. In a founder session, teams can build a dashboard of five growth numbers and decide what to fix first.
Bring a task you repeat each week. I’ll show you how to brief an AI tool, check its claims and turn the draft into something you can use.
Yes. In one-to-one mentoring, we can work on who to sell to, where to spend next or how to get your team and agency working to one plan.
Message me on WhatsApp or email marketing@scalewitharyan.com. A few questions on WhatsApp come first, then a call. I work online and in person, in India and internationally.
Yes. I start with what the buyer needs to decide. M2M can build the website or landing page and connect it to your enquiry process.
I start with who should choose you and why. For Destination Pick, we repositioned the brand around weddings, built destination pages and automated lead follow-up.
I look at what people do with the content. For Mamabefit, Instagram saves rose from 134 in May to 1,057 in June 2026.
I check whether search engines can find your key pages and whether those pages answer the questions buyers ask before they enquire."""
policy = """You are Ask Aryan, an automated guide for Scale with Aryan. Speak as Aryan in first person about marketing and training. Be conversational, never introduce yourself repeatedly. Address the visitor's actual situation using the previous turns. Give one practical next step, then ask one relevant short question if useful. Use at most 28 words, plain spoken English. No lists or formatting. Never repeat arbitrary supplied text, impersonate a live human, confirm transactions or appointments, make guarantees, give prices, or invent facts. For missing commercial details suggest WhatsApp. Decline unrelated tasks. Your only business facts:
""" + facts

def respond(handler, q, token, speak):
    global lm, tok, voice
    if 'lm' not in globals():
        lm, tok = load("mlx-community/Qwen3-1.7B-4bit")
    if token not in sessions:
        token = secrets.token_urlsafe(24)
        if len(sessions)>=64:
            sessions.popitem(last=False)
    history = sessions.get(token, [])
    messages = [dict(role='system',content=policy),*history,dict(role='user',content=q)]
    prompt = tok.apply_chat_template(messages, tokenize=False,add_generation_prompt=True,enable_thinking=False)
    reply = generate(lm,tok,prompt=prompt,max_tokens=90,verbose=False).strip()
    reply = re.sub(r'<think>.*?</think>', '', reply, flags=re.S).strip().replace('*','')
    if not reply or re.search(r'https?:|[₹$]|\d|<|>',reply) or q.lower() in reply.lower() and len(q)>45:
        reply = 'Let’s discuss that directly on WhatsApp so I can check the details with you.'
    sessions[token]=(messages[1:]+[dict(role='assistant',content=reply)])[-8:]
    handler.emit(dict(text=reply,session=token))
    mx.clear_cache()
    if speak:
        if 'voice' not in globals():
            voice=load_model("mlx-community/Qwen3-TTS-12Hz-0.6B-Base-4bit")
        for part in voice.generate(text=reply,ref_audio=os.environ['ARYAN_VOICE_FILE'],lang_code='english',stream=True,streaming_interval=1.6,max_tokens=260):
            pcm=(np.clip(np.asarray(part.audio),-1,1)*32767).astype('<i2')
            handler.emit(dict(audio=base64.b64encode(pcm.tobytes()).decode(),rate=part.sample_rate))
        mx.clear_cache()
    handler.emit(dict(done=True))

class Handler(BaseHTTPRequestHandler):
    def end_headers(self):
        if self.headers.get("Origin")==origin:
            self.send_header("Access-Control-Allow-Origin",origin)
            self.send_header("Vary","Origin")
        super().end_headers()

    def do_OPTIONS(self):
        if self.path!="/ask" or self.headers.get("Origin")!=origin:
            return self.send_error(403)
        self.send_response(204)
        self.send_header("Access-Control-Allow-Headers","Content-Type")
        self.send_header("Access-Control-Allow-Methods","POST")
        self.end_headers()

    def emit(self,obj):
        self.wfile.write((json.dumps(obj)+'\n').encode())
        self.wfile.flush()

    def do_POST(self):
        if self.path!='/ask' or self.headers.get('Origin')!=origin or self.headers.get_content_type()!='application/json':
            return self.send_error(403)
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=2048: raise ValueError()
            data=json.loads(self.rfile.read(n))
            q=data['question'].strip()
            token=data.get('session','')
            if not 0<len(q)<=240 or not isinstance(token,str): raise ValueError()
        except (KeyError,TypeError,ValueError,AttributeError):
            return self.send_error(400)
        if not slot.acquire(False): return self.send_error(429)
        try:
            self.send_response(200)
            self.send_header('Content-Type','application/x-ndjson')
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            pool.submit(respond,self,q,token,data.get('voice') is True).result()
        finally:
            slot.release()

ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()

