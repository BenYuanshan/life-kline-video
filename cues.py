"""V3.3: explicit score grid and deterministic event synchronization."""
import copy
GRID=.25

def align(config):
    c=copy.deepcopy(config); events=c['events']; D=c['duration']
    # Keep three-second hook and final 3–5s review. Quantize shared boundaries only.
    for j in range(1,len(events)):
        t=round(events[j][0]/GRID)*GRID
        if t-events[j-1][0]>=1.5 and events[j][1]-t>=1.5:
            events[j-1][1]=t;events[j][0]=t
    assert events[0][0]==3 and 3<=D-events[-1][1]<=5
    assert all(e[0]<e[1] and (not j or events[j-1][1]<=e[0]) for j,e in enumerate(events))
    return c

def snap(t,lo,hi):
    grid=round(t/GRID)*GRID
    return grid if lo<grid<hi and abs(grid-t)<=.125 else t
