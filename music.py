"""Original procedural score, with melody, harmony, bass and percussion."""
import wave
import numpy as np
SR=44100

def compose(config, path, cinematic=False):
    duration=config['duration']; n=round(duration*SR); audio=np.zeros((n,2),np.float32)
    rng=np.random.default_rng(93)
    def add(start,length,note,kind,amp,pan=0):
        i=round(start*SR); m=min(round(length*SR),n-i)
        if i<0 or m<=0:return
        t=np.arange(m)/SR; f=440*2**((note-69)/12); ph=2*np.pi*f*t
        env=np.minimum(t/.012,1)*np.minimum((length-t)/.07,1).clip(0,1)
        if kind=='pluck':
            s=(np.sin(ph)+.42*np.sin(2*ph)+.16*np.sin(3*ph))*np.exp(-3.8*t)
        elif kind=='strings':
            s=(np.sin(ph+.1*np.sin(2*np.pi*5*t))+.30*np.sin(2*ph)+.14*np.sin(3*ph)) * np.minimum(t/.15,1)
        elif kind=='brass':
            s=(np.sin(ph)+.38*np.sin(2*ph)+.23*np.sin(3*ph)+.12*np.sin(4*ph))*np.minimum(t/.07,1)
        elif kind=='bass': s=np.sin(ph)+.28*np.sin(2*ph)
        elif kind=='drum': s=(np.sin(2*np.pi*(88*t-45*t*t))+.15*rng.normal(size=m))*np.exp(-10*t)
        elif kind=='hat': s=rng.normal(size=m)*np.exp(-34*t)*.5
        else: s=np.sin(ph)
        s=s*env*amp
        audio[i:i+m,0]+=s*np.sqrt((1-pan)/2); audio[i:i+m,1]+=s*np.sqrt((1+pan)/2)
    chords=[(50,57,62,65),(46,53,58,62),(48,55,60,64),(45,52,57,61)]
    motif=[74,77,79,81,79,77,74,72,69,72,74,77,76,74,72,69]
    beat=.5
    peak=max(config['events'],key=lambda e:e[4])[0]
    for b in range(int(duration/beat)):
        t=b*beat; chord=chords[(b//8)%4]; intense=9<=t<peak+4
        if b%8==0:
            for j,k in enumerate(chord):add(t,min(3.96,duration-t),k,'strings',.037 if cinematic else .025,(-1)**j*.55)
        if b%2==0:add(t,.88,chord[0]-12,'bass',.095 if intense else .055)
        note=motif[b%len(motif)]
        add(t,.46,note,'pluck',.105 if intense else .072,-.3)
        if cinematic and intense:
            add(t,.48,chord[(b//2)%4]+12,'strings',.048,-.55)
            add(t+.25,.24,chord[1]+12,'pluck',.045,.5)
            if b%2==0:add(t,.82,note-12,'brass',.055,.25)
        if b%2==0:add(t,.33,38,'drum',.17 if intense else .08)
        if cinematic:
            add(t+.25,.12,42,'hat',.035)
            if b%4==2:add(t,.24,42,'drum',.10,.3)
            if peak-4<=t<peak:add(t+.25,.25,chord[1]+24,'pluck',.07,.4)
    if cinematic:
        for t in [0,.85,2.75]:
            add(t,.6,38,'drum',.27);add(t,.5,74,'brass',.09)
        for event in config['events']:
            t=event[0]; delta=event[4]-event[3]
            if event[-1] or abs(delta)>20:
                add(t,.65,36,'drum',.26)
                if event[-1]:add(t+.25,.48,36,'drum',.18)
                if delta>0:
                    for j,k in enumerate([62,65,69,74]):add(t+j*.06,.95,k,'brass',.065,(-1)**j*.4)
                else:add(t,1.1,38,'bass',.14)
        # Short anticipation gap, then chord and percussion hit at the historic climax.
        lo=max(0,round((peak-.5)*SR));hi=round(peak*SR);audio[lo:hi]*=np.linspace(1,.14,hi-lo)[:,None]
        for j,k in enumerate([50,57,62,65,69,74]):add(peak,1.7,k,'brass',.08,(-1)**j*.45)
    if cinematic:
        # Short stereo reflections for depth; do not include external recordings.
        delay=round(.073*SR);audio[delay:,0]+=audio[:-delay,1]*.09;audio[delay:,1]+=audio[:-delay,0]*.07
    fade=min(round(1.25*SR),n);audio[-fade:]*=np.linspace(1,0,fade)[:,None]
    audio=np.tanh(audio*2.2); audio*=.9/max(.9,float(np.max(np.abs(audio))))
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((audio*32767).astype('<i2').tobytes())
