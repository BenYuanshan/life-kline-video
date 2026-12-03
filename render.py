import argparse,json,bisect,math,subprocess,os,functools,wave
from pathlib import Path
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
p=argparse.ArgumentParser();p.add_argument('--config',required=True);p.add_argument('--audio');p.add_argument('--out',required=True);p.add_argument('--size',type=int,default=1080);p.add_argument('--fps',type=int,default=30);p.add_argument('--previews');p.add_argument('--font',default='/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc');a=p.parse_args()
c=json.load(open(a.config,encoding='utf8'));E=c['events'];D=c['duration'];assert 45<=D<60;assert E[0][0]==3 and 3<=D-E[-1][1]<=5;assert 8<=len(E)<=12;W=a.size;H=W*16//9;S=W/1080;F=a.fps;Nf=round(D*F);assert W%18==0;assert all(e[0]<e[1] and e[5]>0 and 0<=e[3]<=100 and 0<=e[4]<=100 for e in E);assert all(E[i][1]<=E[i+1][0] for i in range(len(E)-1))
I=(47,42,34);G=(153,112,52);R=(177,61,45);V=(50,119,91);M=(124,113,97);L=(221,211,193);P=(246,240,227)
def q(x):return round(x*S)
@functools.lru_cache(maxsize=32)
def font(n):return ImageFont.truetype(a.font,q(n),index=2 if 'Noto' in a.font else 0)
@functools.lru_cache(maxsize=512)
def mask(s,n):
 f=font(n);b=f.getbbox(s);im=Image.new('L',(b[2]-b[0]+4,b[3]-b[1]+4));ImageDraw.Draw(im).text((2-b[0],2-b[1]),s,font=f,fill=255);return np.asarray(im)
def txt(im,s,x,y,n,col=I,anchor='l'):
 m=mask(str(s),n);h,w=m.shape;x=q(x)-(w//2 if anchor=='c' else w if anchor=='r' else 0);y=q(y);X=max(0,x);Y=max(0,y);B=min(H,y+h);A=min(W,x+w)
 if A<=X or B<=Y:return
 m=m[Y-y:B-y,X-x:A-x];roi=im[Y:B,X:A];alpha=m.astype(np.uint16);inv=255-alpha
 for i,v in enumerate(col[::-1]):roi[:,:,i]=((roi[:,:,i].astype(np.uint16)*inv+v*alpha+127)//255).astype(np.uint8)
def line(im,x,y,X,Y,col,w=1):cv2.line(im,(q(x),q(y)),(q(X),q(Y)),col[::-1],max(1,q(w)),cv2.LINE_AA)
def rect(im,x,y,X,Y,col,w=-1):cv2.rectangle(im,(q(x),q(y)),(q(X),q(Y)),col[::-1],-1 if w<0 else max(1,q(w)),cv2.LINE_AA)
def circ(im,x,y,r,col,w=1):cv2.circle(im,(q(x),q(y)),max(1,q(r)),col[::-1],-1 if w<0 else max(1,q(w)),cv2.LINE_AA)
rng=np.random.default_rng(1368);base=np.full((H,W,3),P[::-1],dtype=np.uint8);line(base,72,125,1008,125,L);line(base,72,1628,1008,1628,L);txt(base,'人 生 K 线',72,65,30);txt(base,'LIFE / CHRONICLE',1008,72,21,M,'r');txt(base,'指数为艺术化演绎 · 非历史统计数据',72,1720,24,M);txt(base,'年龄按虚岁',1008,1720,24,M,'r')
beats=[]
if a.audio:
 raw=subprocess.check_output(['ffmpeg','-v','error','-i',a.audio,'-vn','-ac','1','-ar','8000','-f','f32le','-']);sig=np.frombuffer(raw,np.float32);fr=np.lib.stride_tricks.sliding_window_view(np.pad(sig,(160,160)),320)[::80];sp=np.abs(np.fft.rfft(fr*np.hanning(320),axis=1));fl=np.maximum(0,np.diff(np.log1p(sp[:,2:75]),axis=0)).mean(axis=1);th=np.quantile(fl,.83);beats=[(i+1)*.01 for i in range(1,len(fl)-1) if fl[i]>th and fl[i]>=fl[i-1] and fl[i]>=fl[i+1]]
def snap(t,lo,hi):
 k=bisect.bisect_left(beats,t);opts=[b for b in beats[max(0,k-2):k+2] if lo<b<hi and abs(b-t)<.12];return min(opts,key=lambda b:abs(b-t)) if opts else t
C=[];T=[];marks=[]
for e in E:
 st,en,yr,v0,v1,n,*_=e;prev=v0
 for k in range(n):
  cl=float(np.clip(v0+(v1-v0)*(k+1)/n+(0 if k==n-1 else rng.normal(0,1.1)),0,100));dt=(en-st)/n;T.append(snap(st+(k+.68)*dt,st+k*dt,st+(k+1)*dt));C.append((prev,cl,min(100,max(prev,cl)+rng.uniform(.3,2.2)),max(0,min(prev,cl)-rng.uniform(.3,2.2))));prev=cl
 marks.append(len(C)-1)
N=len(C);starts=[e[0] for e in E];closes=np.array([z[1] for z in C]);full=(-2,N+4,-5,108)
def target(t):
 i=max(0,bisect.bisect_right(T,t)-1);j=max(0,bisect.bisect_right(starts,t)-1);span=min(20 if E[j][-1] or abs(E[j][4]-E[j][3])>15 else 30,N+2);left=max(-1,i-span*.77);loc=closes[max(0,int(left)):min(N,i+2)];lo=max(0,min(loc)-13);hi=min(106,max(loc)+15);mid=(lo+hi)/2;ext=max(37,hi-lo);return np.array([left,span,max(-5,mid-ext/2),min(110,mid+ext/2)])
cam=[];v=target(0)
for fi in range(Nf):
 v=v+(target(fi/F)-v)*(1-math.exp(-1/(F*.22)));cam.append(v.copy())
def chart(im,t,view,overview=False):
 left,span,lo,hi=view;x0,x1=82,985;y0,y1=810,1480;now=N-1 if overview else bisect.bisect_right(T,t)-1
 X=lambda i:x0+(i-left)/span*(x1-x0);Y=lambda v:y1-(v-lo)/(hi-lo)*(y1-y0)
 for g in range(0,101,10):
  y=Y(g)
  if y0+6<y<y1-5:line(im,x0,y,x1,y,L);txt(im,str(g),x1-3,y-24,18,M,'r')
 for i in range(max(0,int(left)-1),min(N,now+1)):
  op,cl,h,l=C[i];x=X(i);wd=max(2,min(13,(x1-x0)/span*.59));col=R if cl>=op else V
  if x-wd/2<x0 or x+wd/2>x1:continue
  clamp=lambda v:max(y0,min(y1,Y(v)));yh,yl,yo,yc=map(clamp,(h,l,op,cl));line(im,x,yh,x,yl,col,1.5);rect(im,x-wd/2,min(yo,yc),x+wd/2,max(min(yo,yc)+2,max(yo,yc)),col)
 if now>=0 and not overview:
  x=X(now);y=Y(C[now][1]);col=R if C[now][1]>=C[now][0] else V
  if x0+10<x<x1-5 and y0<y<y1:
   age=max(0,t-T[now]);circ(im,x,y,10,col,2)
   if age<.5:circ(im,x,y,12+30*age/.5,tuple(int(z+(p-z)*age/.5) for z,p in zip(col,P)))
   line(im,x,y,x1,y,col);lx=min(x+19,910);rect(im,lx-7,y-23,lx+65,y+21,col);txt(im,f'{C[now][1]:.1f}',lx+29,y-14,23,P,'c')
 if overview:
  for j,e in enumerate(E):
   if e[-1] and (e[4]>95 or j in [4,6,10,len(E)-1]):
    i=marks[j];x=X(i);y=Y(C[i][1]);circ(im,x,y,9,G,2);line(im,x,y-12,x,y-40,G);txt(im,e[-1],x,y-69,24,G,'c')
 line(im,x0,y1+43,x1,y1+43,L)
def yr(y):return ('前'+str(-y) if y<0 else str(y))+'年'
@functools.lru_cache(maxsize=32)
def card(j):
 im=base.copy();st,en,y,v0,v1,n,title,desc,stamp=E[j];col=R if v1>v0 else V;age=y-c['birth']+1-(1 if c['birth']<0<y else 0);txt(im,f'{j+1:02d} / {len(E):02d}',77,174,25,G);txt(im,f'{yr(y)} · {age}岁（虚岁）',1003,174,30,M,'r');txt(im,title,74,254,min(82,900//len(title)));rect(im,77,376,297,381,col);txt(im,desc,77,426,min(36,900//len(desc)));txt(im,c['name']+' / 人生指数',77,580,30,M);txt(im,'叙事指数 / 100',1000,710,25,M,'r');return im
hook=base.copy();txt(hook,c['name'],76,205,36,M);txt(hook,c['hook'],76,295,min(87,900//len(c['hook'])));txt(hook,'一条人生K线，看尽一生起落',78,433,38,G);txt(hook,f'{c["birth"]} — {c["death"]}',79,518,34,M);chart(hook,0,full,True)
legacy=base.copy();txt(legacy,'终 章 / 一生回望',77,175,29,G);txt(legacy,c['closing'],73,264,min(64,900//len(c['closing'])));txt(legacy,f'{c["birth"]} — {c["death"]}',76,520,65);chart(legacy,D,full,True)
end=base.copy();txt(end,'人 生 K 线 / 终',540,535,31,G,'c');line(end,350,612,730,612,L);txt(end,c['name'],540,710,140,I,'c');txt(end,c['subtitle'],540,909,43,G,'c');txt(end,f'{c["birth"]} — {c["death"]}',540,1005,48,M,'c');txt(end,'史实参考：原版人物配置',540,1195,26,M,'c')
def frame(fi):
 t=fi/F;j=max(0,bisect.bisect_right(starts,t)-1);st,en,y,v0,v1,n,title,desc,stamp=E[j];e=t-st;col=R if v1>v0 else V
 if t<3:
  im=base.copy();second=t>=.85;col=R if second else V
  txt(im,c['hook_second'] if second else c['hook'],540,260,110,col,'c');txt(im,c['name'],540,440,90,I,'c');txt(im,f'{c["birth"]} — {c["death"]}',540,585,38,M,'c')
  if second:
   z=min(1,(t-.85)/.9);z=z*z*(3-2*z);chart(im,T[min(N-1,round(z*(N-1)))],full)
  else:
   chart(im,T[min(6,N-1)],(-1,15,-5,36));txt(im,'人生谷底',540,1530,45,V,'c')
  if second:txt(im,c['closing'],540,1530,min(45,900//len(c['closing'])),R,'c')
 elif t<E[-1][1]:
  im=card(j).copy();idx=bisect.bisect_right(T,t)-1;v=C[idx][1] if idx>=0 else E[0][3];txt(im,f'{v:04.1f}',76,632,108,col);chart(im,t,cam[fi]);
  if stamp and .25<=e<min(en-st,2.5):
   z=min(1,(e-.25)/.23);x=815;y=537;r=67+int(32*(1-z)**2);circ(im,x,y,r,G if v1>95 else col,2);circ(im,x,y,r+10,G if v1>95 else col);rect(im,x-55,y-34,x+55,y+34,col);rect(im,x-49,y-28,x+49,y+28,P,2);txt(im,stamp,x,y-21,36,P,'c')
 else:im=legacy.copy()
 line(im,78,1670,1002,1670,L,2);line(im,78,1670,78+924*min(t/D,1),1670,G,3);circ(im,78+924*min(t/D,1),1670,6,G,-1);return im
if a.previews:
 Path(a.previews).mkdir(parents=True,exist_ok=True)
 for t in sorted(set([.2,1.5,2.6,D-2]+[min((e[0]+e[1])/2,D-.1) for e in E if e[-1]]+[E[-1][1]+1])):cv2.imwrite(str(Path(a.previews)/f'{t:05.1f}.jpg'),frame(min(Nf-1,round(t*F))))
out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix('.silent.mp4');pr=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-an','-c:v','libx264','-preset','ultrafast','-crf','20','-pix_fmt','yuv420p','-threads','4',str(tmp)],stdin=subprocess.PIPE)
for fi in range(Nf):
 pr.stdin.write(frame(fi).tobytes())
 if fi%(F*10)==0:print(fi,Nf,flush=True)
pr.stdin.close();assert pr.wait()==0
sr=44100;ns=round(D*sr);aud=np.zeros(ns,np.float32)
for e in E:
 if not e[-1]:continue
 pos=int((e[0]+.25)*sr);ts=np.arange(min(round(.8*sr),ns-pos))/sr;freq=62 if e[4]<e[3] else 96;aud[pos:pos+len(ts)]+=((np.sin(2*np.pi*(freq*ts-22*ts**2))+.24*np.sin(2*np.pi*440*ts))*np.exp(-ts*9)*.11).astype(np.float32)
# Original procedural percussion bed and hook accents.
for t in np.arange(0,D,.5):
 if 28.5<=t<29:continue
 pos=int(t*sr);ts=np.arange(min(round(.30*sr),ns-pos))/sr;aud[pos:pos+len(ts)]+=(np.sin(2*np.pi*(80*ts-20*ts**2))*np.exp(-ts*13)*(.13 if round(t*2)%4==0 else .055)).astype(np.float32)
for t in [.03,.85,2.65]:
 pos=int(t*sr);ts=np.arange(min(round(.55*sr),ns-pos))/sr;aud[pos:pos+len(ts)]+=(np.sin(2*np.pi*(105*ts-25*ts**2))*np.exp(-ts*8)*.27).astype(np.float32)
wav=out.with_suffix('.fx.wav')
with wave.open(str(wav),'wb') as f:f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes((aud.clip(-1,1)*32767).astype('<i2').tobytes())
cmd=['ffmpeg','-y','-v','error','-i',str(tmp)]
if a.audio:cmd+=['-i',a.audio,'-i',str(wav),'-filter_complex','[1:a]volume=0.92,apad[a];[a][2:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[m]','-map','0:v','-map','[m]']
else:cmd+=['-i',str(wav),'-map','0:v','-map','1:a']
cmd+=['-c:v','copy','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',str(out)];subprocess.run(cmd,check=True);tmp.unlink();wav.unlink();print(out)
