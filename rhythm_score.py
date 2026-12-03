"""Deterministic, original rhythm-game-inspired stereo music; no external samples."""
import argparse, wave
import numpy as np
SR=44100

def compose(path, style='arcade', duration=55):
    bpm=144 if style=='arcade' else 160; beat=60/bpm; n=round(duration*SR)
    rng=np.random.default_rng(405 if style=='arcade' else 406)
    drums=np.zeros((n,2),np.float32); music=np.zeros_like(drums)
    def put(buf,t,s,pan=0):
        i=round(t*SR); m=min(len(s),n-i)
        if m<=0 or i<0:return
        buf[i:i+m,0]+=s[:m]*np.sqrt((1-pan)/2);buf[i:i+m,1]+=s[:m]*np.sqrt((1+pan)/2)
    def tone(t,note,d,v,kind='lead',pan=0):
        x=np.arange(round(d*SR))/SR; p=2*np.pi*440*2**((note-69)/12)*x
        env=np.minimum(x/.008,1)*np.minimum((d-x)/.055,1).clip(0,1)
        if kind=='bass':s=(np.sin(p)+.27*np.sin(2*p)+.12*np.sin(3*p))*np.exp(-1.6*x)
        elif kind=='pluck':s=(np.sin(p)+.42*np.sin(2*p)+.2*np.sin(3*p)+.07*np.sin(5*p))*np.exp(-5*x)
        elif kind=='chord':s=(np.sin(p)+.22*np.sin(2*p)+.1*np.sin(3*p)+.10*np.sin(p*1.004)+.10*np.sin(p*.996))*np.exp(-2.7*x)
        else:s=(np.sin(p+.16*np.sin(2*p)*np.exp(-4*x))+.25*np.sin(2*p)+.13*np.sin(3*p)+.07*np.sin(5*p))*np.exp(-1.5*x)
        put(music,t,s*env*v,pan)
    def hit(t,kind,v=1,pan=0):
        d={'kick':.30,'snare':.19,'hat':.075,'open':.20,'clap':.14,'fill':.18}[kind]; x=np.arange(round(d*SR))/SR; noise=rng.normal(size=len(x)); high=np.r_[0,np.diff(noise)]*.7
        if kind=='kick':s=(np.sin(2*np.pi*(49*x+3*(1-np.exp(-x*42))))*.92+.10*high*np.exp(-75*x))*np.exp(-x*14)
        elif kind=='snare':s=.62*high*np.exp(-x*22)+.45*np.sin(2*np.pi*185*x)*np.exp(-x*32)
        elif kind=='clap':s=high*np.exp(-x*24)*(.55+.45*np.sin(2*np.pi*38*x)**2)
        elif kind=='fill':s=(np.sin(2*np.pi*(150*x-120*x*x))+.22*high)*np.exp(-x*19)
        else:s=high*np.exp(-x*(42 if kind=='hat' else 14))
        put(drums,t,s*v*np.minimum(x/.0015,1),pan)
    chords=[(42,54,57,61),(38,54,57,62),(45,57,61,64),(40,56,59,64)]
    motif=[[(0,73,.70),(.75,76,.22),(1,78,.46),(1.75,81,.20),(2,80,.46),(2.75,76,.22),(3,73,.72)],[(0,74,.46),(.75,76,.22),(1,78,.70),(2,81,.46),(2.75,78,.22),(3,76,.72)],[(0,73,.46),(.75,76,.22),(1,81,.70),(2,83,.46),(2.75,81,.22),(3,76,.72)],[(0,80,.46),(.75,78,.22),(1,76,.70),(2,73,.46),(2.75,71,.22),(3,73,.72)]]
    peak_bar=round(29/(4*beat)); bars=int(np.ceil(duration/(4*beat)))
    for bar in range(bars):
        start=bar*4*beat; ch=chords[bar%4]; drop=peak_bar<=bar<peak_bar+5; build=peak_bar-2<=bar<peak_bar; final=start>=51
        for b in range(4):
            t=start+b*beat;hit(t,'kick',.72 if drop else .59)
            if b%2:hit(t,'snare',.21);hit(t+.012,'clap',.11,.22)
            hit(t+.5*beat,'open',.09,.26)
            for k in [0,.25,.75]:hit(t+k*beat,'hat',.048 if k==0 else .032,(-1)**b*.34)
            for off,step,length in [(0,0,.20),(.5,12,.29),(.85,0,.11)]:tone(t+off*beat,ch[0]+step,length*beat,.17 if drop else .14,'bass')
        for off in [.5,1.5,2.75,3.5]:
            for k,p in enumerate(ch[1:]):tone(start+off*beat,p+12,.44*beat,.038 if drop else .028,'chord',[-.6,0,.6][k])
        for j,(off,p,d) in enumerate(motif[bar%4]):
            if final and j>3:break
            t=start+off*beat;tone(t,p,d*beat,.125 if drop else .105,'lead',-.15)
            tone(t+.013,p,d*beat,.047,'pluck',.55)
            if drop:tone(t,p-12,d*beat,.045,'lead',.25)
            if style=='rush' or drop:tone(t+.25*beat,p+12,.19*beat,.027,'pluck',.6)
        for k in range(8):tone(start+k*.5*beat,ch[1+k%3]+12,.23*beat,.022 if not final else .012,'pluck',(-1)**k*.45)
        if bar%4==3 or build:
            count=8 if build else 4
            for k in range(count):hit(start+(3+k/count)*beat,'fill',.055+k*.009,(-1)**k*.24)
    phase=(np.arange(n)/SR)%beat; duck=.42+.58*(1-np.exp(-phase/.074));music*=duck[:,None]
    delay=round(beat*.75*SR);music[delay:,0]+=music[:-delay,1]*.105;music[delay:,1]+=music[:-delay,0]*.09
    audio=np.tanh((music+drums)*1.55);fade=min(n,round(.28*SR));audio[-fade:]*=np.linspace(1,0,fade)[:,None];audio*=.89/max(.89,float(np.max(np.abs(audio))))
    with wave.open(str(path),'wb') as w:w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((audio*32767).astype('<i2').tobytes())
    print(f'{style}: {bpm} BPM, {duration}s, peak={20*np.log10(np.max(np.abs(audio))):.2f}dBFS')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--style',choices=['arcade','rush'],default='arcade');p.add_argument('--duration',type=float,default=55);a=p.parse_args();compose(a.out,a.style,a.duration)
