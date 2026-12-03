"""Original 55-second instrumental composition rendered with a local GM SoundFont.
Requires libfluidsynth and a user-supplied licensed SF2; no samples are bundled.
"""
import argparse, ctypes as C, ctypes.util, wave
import numpy as np
SR=44100

def compose(path,sf2,duration=55):
    if duration!=55:raise ValueError('This arrangement is composed for 55 seconds')
    lib=C.CDLL(ctypes.util.find_library('fluidsynth') or 'libfluidsynth.so.3')
    P=C.c_void_p; I=C.c_int
    def bind(name,restype,*args):
        f=getattr(lib,name);f.restype=restype;f.argtypes=list(args);return f
    new_settings=bind('new_fluid_settings',P);setnum=bind('fluid_settings_setnum',I,P,C.c_char_p,C.c_double);new_synth=bind('new_fluid_synth',P,P)
    load=bind('fluid_synth_sfload',I,P,C.c_char_p,I);program=bind('fluid_synth_program_select',I,P,I,I,I,I);on=bind('fluid_synth_noteon',I,P,I,I,I);off=bind('fluid_synth_noteoff',I,P,I,I);cc=bind('fluid_synth_cc',I,P,I,I,I)
    write=bind('fluid_synth_write_float',I,P,I,P,I,I,P,I,I);delete=bind('delete_fluid_synth',None,P);delete_settings=bind('delete_fluid_settings',None,P)
    settings=new_settings();setnum(settings,b'synth.sample-rate',SR);setnum(settings,b'synth.gain',0.55);synth=new_synth(settings)
    sfid=load(synth,str(sf2).encode(),1)
    if sfid<0:raise RuntimeError('SoundFont loading failed')
    # GM programs: strings, cello, horns, ensemble brass, koto, timpani, contrabass, harp.
    for ch,patch,pan,vol in [(0,48,48,91),(1,42,35,83),(2,60,83,100),(3,61,77,92),(4,107,35,100),(5,47,64,108),(6,43,55,87),(7,46,88,88),(8,49,74,88),(9,0,64,110)]:
        program(synth,ch,sfid,128 if ch==9 else 0,patch);cc(synth,ch,10,pan);cc(synth,ch,7,vol);cc(synth,ch,91,40)
    ev=[]
    def note(ch,pitch,t,d,v):
        if 0<=t<duration:
            ev.append((round(t*SR),1,ch,pitch,v));ev.append((round(min(t+d,duration)*SR),0,ch,pitch,0))
    # D minor / Bb / C / A, with an original pentatonic-flavored motif.
    chords=[(50,57,62,65),(46,53,58,62),(48,55,60,64),(45,52,57,61)]
    melody=[(0,74,1),(1,77,.5),(1.5,79,.5),(2,81,1),(3,79,.5),(3.5,77,.5),(4,74,1),(5,72,.5),(5.5,69,.5),(6,74,1),(7,72,.5),(7.5,69,.5)]
    for bar in range(28):
        t=bar*2; chord=chords[(bar//2)%4]; quiet=3<=t<9 or 37<=t<51; high=9<=t<37; climax=28<=t<35
        for j,p in enumerate(chord):note(0,p+12,t,1.94,49 if quiet else 65 if not climax else 80)
        note(1,chord[0],t,1.92,58 if quiet else 75);note(6,chord[0]-12,t,1.75,56 if quiet else 86)
        for k in range(8):
            u=t+k*.25
            if 28.5<=u<29:continue
            if high or k%2==0:note(4,chord[k%4]+12,u,.20,60+(k%4==0)*15)
            if high:note(8,chord[(k+1)%4]+12,u,.23,49+(k%4==0)*12)
        if not quiet:
            for k in [0,2]:note(9,36,t+k*.5,.13,98 if climax else 82)
            for k in [1,3]:note(9,38,t+k*.5,.13,66 if high else 48)
        if high:
            for k in range(4):note(5,chord[0]-12,t+k*.5,.3,70 if climax else 55)
        if climax:
            for p in chord[1:]:note(3,p+12,t,1.9,78)
    for phrase in range(7):
        start=phrase*8
        for offset,p,d in melody:
            t=start+offset
            if t>=51 or 28.5<=t<29:continue
            quiet=3<=t<9 or 37<=t<51
            note(4 if quiet else 2,p,t,d*.92,75 if quiet else 98)
            if 9<=t<37:note(7,p+12,t,d*.75,62)
    for t in [0,.85,3,5.5,9,13,17,21,25,29,33,37,41,45,51]:
        note(9,36,t,.25,115 if t in [0,29] else 90);note(9,49,t,.45,86 if t in [0,29] else 58)
    for j,p in enumerate([50,57,62,65,69,74,77]):note(3,p,29+j*.02,2.3,100)
    for j,p in enumerate([50,57,62,65,74]):note(0,p+12,51,3.7,66);note(7,p+12,51+j*.12,1.6,67)
    ev.sort();audio=np.zeros((round(duration*SR),2),np.float32);pos=0
    def block(end):
        nonlocal pos
        if end<=pos:return
        n=end-pos;chunk=np.empty((n,2),np.float32);ptr=chunk.ctypes.data_as(P);write(synth,n,ptr,0,2,ptr,1,2);audio[pos:end]=chunk;pos=end
    for t,kind,ch,p,v in ev:
        block(t);on(synth,ch,p,v) if kind else off(synth,ch,p)
    block(len(audio));delete(synth);delete_settings(settings)
    # Brief anticipation before the dominant climax, then resolve with a clean ending.
    lo,hi=round(28.5*SR),round(29*SR);audio[lo:hi]*=np.linspace(1,.16,hi-lo)[:,None]
    fade=round(.7*SR);audio[-fade:]*=np.linspace(1,0,fade)[:,None];audio=np.tanh(audio*1.4);audio*=.89/max(.89,float(np.max(np.abs(audio))))
    with wave.open(str(path),'wb') as f:f.setparams((2,2,SR,0,'NONE','not compressed'));f.writeframes((audio*32767).astype('<i2').tobytes())

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--sf2',required=True);p.add_argument('--out',required=True);a=p.parse_args();compose(a.out,a.sf2)
