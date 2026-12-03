"""V4.0: procedural 2.5D historical cutaways, with independent depth layers."""
import math
import cv2
import numpy as np

# Layer geometry is illustrative, not a reconstruction of historical architecture.
def decorate(im,t,g,config):
    events=config['events']; mapping=config.get('scenes',{}); j=next((i for i,e in enumerate(events) if e[0]<=t<e[1]),None)
    if j is None:return im
    e=events[j]; kind=mapping.get(e[6]); u=t-e[0]; span=min(1.65,(e[1]-e[0])*.55)
    if not kind or u>=span:return im
    q=g['q']; P,I,G,M,L=[g[k] for k in 'PIGML']; x0,y0,x1,y1=82,790,985,1495
    w,h=q(x1)-q(x0),q(y1)-q(y0); panel=np.full((h,w,3),P[::-1],dtype=np.uint8)
    mix=lambda a,b,f:tuple(round((1-f)*x+f*y) for x,y in zip(a,b))
    far=mix(P,I,.13); mid=mix(P,I,.27); near=mix(P,I,.56); shade=mix(P,I,.78)
    z=min(1,u/span); camera=math.sin((z-.5)*math.pi/2)*42
    def pt(x,y,d=1):
        # Closer layers move more and scale more during the camera dolly.
        scale=1+.11*z*d;return (round((450+(x-450)*scale-camera*d)*w/903),round((350+(y-350)*scale+8*z*d)*h/705))
    def poly(points,col,d=1):cv2.fillPoly(panel,[np.array([pt(x,y,d) for x,y in points],np.int32)],col[::-1],lineType=cv2.LINE_AA)
    def line(a,b,col,d=1,width=2):cv2.line(panel,pt(*a,d),pt(*b,d),col[::-1],max(1,round(width*w/903)),cv2.LINE_AA)
    def box(x,y,X,Y,col,d=1):poly([(x,y),(X,y),(X,Y),(x,Y)],col,d)
    def roof(x,y,width,d=1):
        poly([(x-width/2,y+40),(x-width*.34,y+23),(x,y-18),(x+width*.34,y+23),(x+width/2,y+40)],shade,d)
        line((x-width/2,y+42),(x+width/2,y+42),G,d,3)
    def house(x,y,width,d=1):
        box(x-width*.37,y+40,x+width*.37,y+140,mid,d);roof(x,y,width,d);box(x-15,y+90,x+15,y+140,shade,d)
    poly([(-180,470),(-100,320),(85,160),(210,300),(355,120),(535,335),(675,170),(980,345),(1100,470),(1100,705),(-180,705)],far,.27)
    poly([(-180,550),(20,415),(130,322),(280,410),(430,280),(580,405),(760,305),(1040,480),(1100,705),(-180,705)],mid,.55)
    if kind=='palace':
        # Three tiers, columns and roofline, separate foreground balustrade.
        box(-100,530,1000,705,near,.8)
        for x in [150,750]:house(x,315,240,.8)
        box(250,310,650,550,near,1.15);roof(450,235,530,1.15);roof(450,155,310,1.0)
        for x in range(290,650,70):box(x,355,x+17,550,shade,1.15)
        box(410,405,490,550,shade,1.15)
        for x in range(-100,1050,120):box(x,590,x+13,705,shade,1.7)
        line((-100,598),(1050,598),shade,1.7,14)
    elif kind=='lake':
        box(-150,420,1100,705,mix(P,G,.18),.7)
        for x,y,d in [(220,470,.8),(540,540,1.3),(785,440,.65)]:
            poly([(x-85,y),(x+95,y),(x+65,y+25),(x-60,y+25)],shade,d)
            line((x,y),(x,y-145),shade,d,4);poly([(x+5,y-135),(x+65,y-25),(x+5,y-25)],near,d)
        for k in range(9):line((-100,460+k*28),(1050,460+k*28),mix(P,I,.14),1.25,2)
    elif kind=='village':
        for x,y,wid,d in [(180,355,185,.7),(410,388,210,1),(690,335,155,.6)]:house(x,y,wid,d)
        poly([(-100,625),(220,560),(480,640),(720,550),(1020,615),(1100,705),(-100,705)],near,1.5)
        line((110,600),(110,450),shade,1.6,8)
        for x,y in [(60,440),(160,420),(80,480)]:line((110,470),(x,y),shade,1.6,5)
    elif kind=='gate':
        box(40,390,865,605,near,1.05);roof(450,285,410,1.15);box(300,330,600,420,mid,1.1)
        box(385,450,515,605,shade,1.15)
        for x in range(80,860,80):box(x,363,x+38,408,near,1.05)
        poly([(-100,625),(450,590),(1050,625),(1100,705),(-100,705)],shade,1.5)
    else:return im
    # Depth layers stay inside chart region, preserving date, headline, score and progress bar.
    a=min(1,u/.10,(span-u)/.20);roi=im[q(y0):q(y1),q(x0):q(x1)]
    cv2.addWeighted(panel,a,roi,1-a,0,roi)
    g['rect'](im,x0,y0,x1,y1,L,1);g['rect'](im,x0+8,y1-47,x0+286,y1-8,P);g['txt'](im,'历史场景 · 艺术示意',x0+20,y1-39,23,I)
    return im
