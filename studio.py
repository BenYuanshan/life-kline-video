"""Versioned studio entrypoint. Reuses the V3.1 chart renderer without changing its baseline."""
import argparse, json, sys, subprocess, tempfile, importlib.util
from pathlib import Path
import cv2
from music import compose
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--out',required=True);p.add_argument('--audio');p.add_argument('--size',type=int,default=1080);p.add_argument('--fps',type=int,default=30);p.add_argument('--font',default='/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc');p.add_argument('--hook',choices=['auto','contrast','reversal','question'],default='auto');p.add_argument('--theme',default='paper');p.add_argument('--previews');p.add_argument('--list-hooks',action='store_true');a=p.parse_args()
c=json.loads(Path(a.config).read_text(encoding='utf8')); E=c['events']; D=c['duration']; peak=max(E,key=lambda e:e[4]); low=min(E[:-1],key=lambda e:e[4]); swing=max(E,key=lambda e:e[4]-e[3]); assert 45<=D<60
hooks={'contrast':(c.get('hook',low[6]),c.get('hook_second',peak[6])),'reversal':(low[6],swing[6]),'question':(c['name']+'如何翻身？',peak[6])}
if a.list_hooks:print(json.dumps(hooks,ensure_ascii=False));sys.exit(0)
mode=a.hook if a.hook!='auto' else ('contrast' if 'hook' in c and 'hook_second' in c else 'reversal')
if not a.audio:
    cmd=[sys.executable,str(ROOT/'music_first.py'),'--config',a.config,'--out',a.out,'--report',str(Path(a.out).with_suffix('.cues.json')),'--size',str(a.size),'--fps',str(a.fps),'--theme',a.theme,'--hook',a.hook,'--font',a.font]
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    if a.previews:cmd+=['--previews',a.previews]
    subprocess.run(cmd,check=True);sys.exit(0)
with tempfile.TemporaryDirectory() as temp:
    score=Path(temp)/'score.wav'; cinematic=(ROOT/'cues.py').exists()
    c.setdefault('hook',hooks[mode][0]);c.setdefault('hook_second',hooks[mode][1])
    if cinematic:
        from cues import align
        c=c if c.get('music_first') else align(c); config=Path(temp)/'config.json';config.write_text(json.dumps(c,ensure_ascii=False),encoding='utf8')
    else:config=a.config
    if not a.audio:compose(c,score,cinematic)
    audio=a.audio or str(score)
    args=['render.py','--config',str(config),'--out',a.out,'--size',str(a.size),'--fps',str(a.fps),'--font',a.font,'--audio',audio]
    source=(ROOT/'render.py').read_text(encoding='utf8').split('if a.previews:',1)[0]
    if (ROOT/'themes.py').exists():
        from themes import palette,style_source
        source=source.replace('I=(47,42,34);G=(153,112,52);R=(177,61,45);V=(50,119,91);M=(124,113,97);L=(221,211,193);P=(246,240,227)',palette(a.theme))
        source=style_source(source,a.theme)
    elif a.theme!='paper':raise ValueError('Theme not available yet')
    if cinematic and not a.audio:
        source=source.replace('def snap(t,lo,hi):','from cues import snap as score_snap\ndef snap(t,lo,hi):\n return score_snap(t,lo,hi)\ndef legacy_snap(t,lo,hi):')
    if c.get('music_first'):
        source=source.replace('if stamp and .25<=e<min(en-st,2.5):',"delay=c.get('stamp_delays',{}).get(title,.25)\n  if stamp and delay<=e<min(en-st,2.5):").replace('(e-.25)/.23','(e-delay)/.23')
    sys.argv=args; g={};exec(compile(source,str(ROOT/'render.py'),'exec'),g)
    txt,line,rect,circ,chart=g['txt'],g['line'],g['rect'],g['circ'],g['chart']; P,I,R,V,G,M,L=[g[k] for k in 'PIRVGML']; T,N,full=g['T'],g['N'],g['full']; base=g['base']; F=a.fps; original=g['frame']; q=g['q']
    def frame(i):
        t=i/F
        if t>=3:im=original(i)
        else:
            im=base.copy(); second=t>=.85; col=R if second else V; title=hooks[mode][int(second)]
            txt(im,c['name']+' · 人生K线',540,170,43,I,'c');txt(im,title,540,295,min(120,880//len(title)),col,'c')
            line(im,100,500,980,500,L,2);v=peak[4] if second else low[4];txt(im,f'{v:04.1f}',540,550,160,col,'c');txt(im,'人生巅峰' if second else '人生低谷',540,735,38,M,'c')
            if second:
                z=min(1,(t-.85)/.68);z=z*z*(3-2*z);idx=min(N-1,int(z*(g['marks'][E.index(peak)])));chart(im,T[idx],full)
            else:chart(im,T[g['marks'][E.index(low)]],full)
            txt(im,f'一生起落 · {D:g}秒',540,1540,35,M,'c')
        if (ROOT/'scenes.py').exists():
            from scenes import decorate
            im=decorate(im,t,g,c)
        from motion42 import apply
        return apply(im,t,g,c)
    if a.previews:
        folder=Path(a.previews);folder.mkdir(parents=True,exist_ok=True)
        for t in [0,.5,.9,1.6,2.8]+[(e[0]+e[1])/2 for e in c['events']]+[e[0]+.7 for e in c['events'] if e[6] in c.get('scenes',{})]+[D-1]:cv2.imwrite(str(folder/f'{t:05.1f}.jpg'),frame(round(t*F)))
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{g["W"]}x{g["H"]}','-r',str(F),'-i','-','-i',audio,'-map','0:v','-map','1:a','-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p','-threads','4','-af','apad','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',str(out)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    for i in range(round(D*F)):proc.stdin.write(frame(i).tobytes())
    proc.stdin.close();assert proc.wait()==0
    print(out,flush=True)
