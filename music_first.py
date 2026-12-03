"""V4.1: analyze real audio, align event starts, and mix separate accents.
Run as a wrapper around stable studio.py. External music needs cleared rights.
"""
import argparse, json, subprocess, tempfile, copy, wave, os, sys
from pathlib import Path
import numpy as np
SR=44100
ROOT=Path(__file__).resolve().parent

def decode(path):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ac','2','-ar',str(SR),'-f','f32le','-'])
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()

def analyze(x):
    # 10ms hop, 40ms window; spectral flux with broadband and low-band emphasis.
    y=x.mean(axis=1)[::4]; sr=SR/4; hop=110; n=440
    fr=np.lib.stride_tricks.sliding_window_view(np.pad(y,(n//2,n//2)),n)[::hop]
    sp=np.log1p(80*np.abs(np.fft.rfft(fr*np.hanning(n),axis=1))/n)
    flux=np.maximum(0,np.diff(sp,axis=0,prepend=sp[:1])).mean(axis=1)
    low=np.maximum(0,np.diff(sp[:,1:12],axis=0,prepend=sp[:1,1:12])).mean(axis=1)
    strength=flux+.35*low; threshold=np.quantile(strength,.77)
    candidates=[i for i in range(1,len(strength)-1) if strength[i]>=threshold and strength[i]>strength[i-1] and strength[i]>=strength[i+1]]
    peaks=[]
    for i in candidates:
        if peaks and i-peaks[-1]<9:
            if strength[i]>strength[peaks[-1]]:peaks[-1]=i
        else:peaks.append(i)
    return np.asarray(peaks)*hop/sr,strength,hop/sr

def plan(config,x,offset=0):
    c=copy.deepcopy(config);D=float(c['duration']); n=round(D*SR); i=round(offset*SR)
    if i<0 or len(x)-i<n:raise ValueError('Music must cover the full video, without silence padding; choose another offset or longer music')
    clip=x[i:i+n].copy(); times,strength,dt=analyze(clip); E=c['events']; rows=[]
    for j,e in enumerate(E):
        old=e[0]; prev=E[j-1][0] if j else 0
        # Keep 3s hook and final review; adjust only internal boundaries.
        if j:
            options=times[(abs(times-old)<=.38)&(times-prev>=1.65)&(e[1]-times>=1.65)]
            if len(options):
                k=np.minimum(np.round(options/dt).astype(int),len(strength)-1)
                v=options[np.argmax(strength[k]/(np.max(strength[k])+1e-9)-.45*abs(options-old)/.38)]
                e[0]=round(float(v)*30)/30;E[j-1][1]=e[0]
        # Use a separate onset for stamp: 0.25s after boundary by default, nearest real accent within 0.20s.
        stamp=e[0]+.25; options=times[(abs(times-stamp)<=.2)&(times>=e[0])&(times<e[1])]
        cue=float(options[np.argmin(abs(options-stamp))]) if len(options) else stamp
        rows.append({'title':e[6],'original_start':old,'start':e[0],'shift_ms':round((e[0]-old)*1000),'stamp_at':round(cue,3),'stamp_delay':round(cue-e[0],3),'stamp':e[-1],'nearest_detected_ms':round(float(np.min(abs(times-e[0])))*1000) if len(times) else None})
    c['music_first']=True;c['stamp_delays']={r['title']:r['stamp_delay'] for r in rows}
    assert E[0][0]==3 and 3<=D-E[-1][1]<=5 and all(e[1]-e[0]>=1.5 for e in E)
    return c,clip,{'duration':D,'offset':offset,'onset_count':len(times),'events':rows}

def mix(clip,report,out):
    # Mix sparse, low-level original accent effects, leaving music as the primary track.
    x=clip.copy(); peak=max(float(np.max(np.abs(x))),1e-6);x*=.80/peak
    for r in report['events']:
        if not r['stamp']:continue
        i=round(r['stamp_at']*SR);n=min(round(.28*SR),len(x)-i)
        if n<=0:continue
        t=np.arange(n)/SR;fx=.06*np.sin(2*np.pi*(93*t-38*t*t))*np.exp(-15*t)*np.minimum(t/.008,1)
        x[i:i+n]+=fx[:,None]
    fade=round(.35*SR);x[-fade:]*=np.linspace(1,0,fade)[:,None]
    p=max(float(np.max(np.abs(x))),1e-6);x*=min(1,.88/p)
    report['peak_dbfs']=round(20*np.log10(max(float(np.max(np.abs(x))),1e-9)),2);report['rms_dbfs']=round(20*np.log10(max(float(np.sqrt(np.mean(x*x))),1e-9)),2)
    with wave.open(str(out),'wb') as w:w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((x.clip(-1,1)*32767).astype('<i2').tobytes())

def main():
    p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--audio',default=None);p.add_argument('--out',required=True);p.add_argument('--report',required=True);p.add_argument('--offset',type=float,default=None);p.add_argument('--size',type=int,default=1080);p.add_argument('--fps',type=int,default=30);p.add_argument('--plan-only',action='store_true');p.add_argument('--theme',default='paper');p.add_argument('--hook',default='auto');p.add_argument('--font');p.add_argument('--previews');a=p.parse_args()
    original=not a.audio
    if original:
        a.audio=os.environ.get('LIFE_KLINE_BGM',str(ROOT/'assets'/'bgm.aac'))
        if not Path(a.audio).is_file():p.error('Original BGM missing: place original skill bgm.aac in assets/ or set LIFE_KLINE_BGM; no synthetic fallback.')
    if a.offset is None:a.offset=37.4 if original else 0.0
    config=json.loads(Path(a.config).read_text(encoding='utf8'));c,clip,report=plan(config,decode(a.audio),a.offset)
    with tempfile.TemporaryDirectory() as td:
        cf=Path(td)/'config.json';cf.write_text(json.dumps(c,ensure_ascii=False),encoding='utf8');wav=Path(td)/'mix.wav';mix(clip,report,wav)
        Path(a.report).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
        if not a.plan_only:
            cmd=[sys.executable,str(ROOT/'studio.py'),'--config',str(cf),'--audio',str(wav),'--out',a.out,'--size',str(a.size),'--fps',str(a.fps),'--theme',a.theme,'--hook',a.hook]
            if a.font:cmd+=['--font',a.font]
            if a.previews:cmd+=['--previews',a.previews]
            subprocess.run(cmd,check=True)
if __name__=='__main__':main()
