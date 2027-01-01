"""Lightweight motion burst detector at the same 4 Hz as engine.envelope."""
import subprocess
import numpy as np


def motion(frames):
    # Ignore border HUDs. Remove global brightness shifts before measuring change.
    inner = frames[:, 5:-5, 6:-6].astype(np.int16)
    delta = np.diff(inner, axis=0)
    delta = np.abs(delta - delta.mean(axis=(1,2),keepdims=True))
    return np.minimum(delta,60).mean(axis=(1,2)) + 12*(delta>16).mean(axis=(1,2))


def score(values, levels, start, end, weight):
    if len(values)<5:
        return []
    # Median across three changes suppresses cuts and isolated impulses.
    smooth = np.median(np.lib.stride_tricks.sliding_window_view(values,3),axis=1)
    events=[]
    for j,value in enumerate(smooth):
        if value<3 or value<max(smooth[max(0,j-3):j+4]):
            continue
        i=j+2
        context=np.r_[smooth[max(0,j-40):max(0,j-5)],smooth[j+6:j+41]]
        if len(context)<5:
            continue
        floor=np.median(context)
        lift=value-floor
        if lift<max(2, .38*floor,1.6*np.median(np.abs(context-floor))):
            continue
        audio=levels[max(i-20,0):i+21]
        near=levels[max(i-3,0):i+5]
        pulse=bool(near and max(near)>-50 and max(near)>np.median(audio)+5)
        if not pulse and lift<max(5,.70*floor):
            continue
        t=start+i*.25
        if t>=end:
            continue
        # Alerts and menu changes can cover the entire screen for a second.
        # Rank a sustained sequence higher, keeping brief quiet events eligible.
        surrounding = np.r_[smooth[max(0,j-14):max(0,j-3)],smooth[j+4:j+15]]
        if len(surrounding) >= 8:
            support = float(np.mean(surrounding >= max(5, value*.18)))
            lift *= .48 + .52*min(1.,support/.52)
        strength=(68+lift*2.7+35*pulse)*float(weight)
        label='game · '+('motion + audio' if pulse else 'motion')
        events.append((strength,t,label))
    chosen=[]
    for r in sorted(events, reverse=True):
        if all(abs(t-r[1])>=4 for _,t,_ in chosen):
            chosen.append(r)
        if len(chosen)>=max(2,int((end-start)/6)):
            break
    return chosen


def detect(path,start,end,levels,weight=1):
    import perception
    output=[]
    left=start
    while left<end:
        right=min(left+360,end)
        pos=max(start,left-12)
        stop=min(end,right+12)
        cmd=perception.media(path,pos,stop-pos,"-an","-vf",
            "fps=4,scale=96:54:flags=fast_bilinear,format=gray","-f","rawvideo")
        cp=subprocess.run(cmd,capture_output=True,creationflags=0x08000000)
        if cp.returncode or len(cp.stdout)<96*54*2:
            if stop-pos>=2:
                raise ValueError("Cannot decode game footage / Не удалось прочитать видео")
            break
        frames=np.frombuffer(cp.stdout,'u1').reshape(-1,54,96)
        offset=round((pos-start)*4)
        output.extend(row for row in score(motion(frames),levels[offset:offset+len(frames)],pos,stop,weight)
                      if left<=row[1]<right)
        left=right
    return output
