"""Original instrumental cue. Synthesised contact, paper, pencil, bass and percussion."""
import wave
import numpy as np

def mix(path, timing, shift):
    duration=timing['duration']
    rate=48000
    rng=np.random.default_rng(19)
    track=np.zeros((duration*rate,2))
    def clock(sec):return np.arange(round(rate*sec))/rate
    def put(beat,v,g,pan=0):
        i=round(beat*rate)
        n=min(len(track)-i,len(v))
        if n<=0:return
        track[i:i+n]+=g*v[:n,None]*np.array([1-pan,1+pan])
    def note(at,k,dur,g,pan=0,soft=False):
        u=clock(dur)
        a=2*np.pi*u*440*2**((k-69)/12)
        env=np.minimum(1,u/(.15 if soft else .007))*np.minimum(1,(dur-u)/.14)
        put(at,env*np.exp(-(1.25 if soft else 4.4)*u)*(np.sin(a+.21*np.sin(2.001*a))+.16*np.sin(2.002*a)),g,pan)
    def foley(at,dur,amount,stroke=False):
        u=clock(dur)
        n=rng.standard_normal(len(u))
        dry=np.convolve(n,np.ones(4)/4,'same')-np.convolve(n,np.ones(18)/18,'same')
        air=np.convolve(n,np.ones(32)/32,'same')
        env=np.sin(np.pi*u/dur)**1.7
        if stroke:
            dry*=.68+.17*np.sin(403*u)+.15*np.sin(512*u)
            signal=(dry+.62*air)*env
        else:signal=env*(air+.24*dry)
        put(at,signal*(1-u/dur),amount*1.4,-.54)
        put(at,signal*(u/dur),amount*1.4,.54)
    for j,key in enumerate([38,41,36,43,38,41,36,43,38,38]):
        key+=shift
        start=2*j
        for n,p in [(19,-.34),(26,.36),(31,0)]:
            note(start,n+key,2.5,.043,p,True)
        if j<9:
            for b in [0,.75,1.5]:
                note(start+b,key+(12 if b==.75 else 0),.48,.16)
            for b in [0,1,1.625]:
                u=clock(.28)
                put(start+b,np.sin(2*np.pi*(51*u+2.7*(1-np.exp(-48*u))))*np.exp(-14*u),.235 if b==0 else .126)
            for b in [.25,.5,1.25,1.5,1.875]:
                u=clock(.09)
                put(start+b,np.diff(rng.normal(size=len(u)+1))*np.exp(-64*u),.021 if b%1==.5 else .009,.26)
        for k,b in enumerate([0,.375,1.25] if j<9 else [0]):
            note(start+b,key+[31,26,24][k],1.54,.079,(-1)**k*.32)
    for cut in timing['cuts'][1:]:
        foley(cut-.24,.42,.24)
        for n in [73,85]:note(cut,n,.15,.038)
    for at,dur in timing['marks']:
        foley(at,dur,.18,True)
        u=clock(.068)
        put(at,np.sin(2*np.pi*764*u)*np.exp(-83*u),.089)
    track*=np.minimum(1,(duration-clock(duration))/.85)[:,None]
    with wave.open(str(path),'wb') as wav:
        wav.setparams((2,2,rate,0,'NONE','not compressed'))
        wav.writeframes(np.int16(np.tanh(2*track)*32767).tobytes())
