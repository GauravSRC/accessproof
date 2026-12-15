"""Compose the 1080p narrated walkthrough. No phone capture or credentials are used."""
import json, subprocess, math, re
from pathlib import Path
import numpy as np
import cv2
import imageio_ffmpeg

raw=Path('.local/media')
out=Path('deliverables')
shots=json.loads((raw/'shots.json').read_text())
marks=json.loads((raw/'marks.json').read_text())
ff=imageio_ffmpeg.get_ffmpeg_exe()
fps=30
total=round(shots[-1]['end']*fps)
cv2.setNumThreads(2)
def timecode(t):
    s=round(t*100)
    return f'{s//360000}:{s//6000%60:02}:{s//100%60:02}.{s%100:02}'

def subtitle_track():
    ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Read,Arial,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,20,20,10,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    def seconds(t):
        h,m,s,ms=map(int,re.split('[:,]',t))
        return h*3600+m*60+s+ms/1000
    for block in (out/'AccessProof_Demo.srt').read_text(encoding='utf8').strip().split('\n\n'):
        _,timing,*sent=block.splitlines()
        a,b=map(seconds,timing.split(' --> '))
        line=' '.join(sent)
        if len(line)>60:
            words=line.split()
            mid=min(range(1,len(words)),key=lambda i:abs(len(' '.join(words[:i]))-len(line)/2))
            line=' '.join(words[:mid])+r'\N'+' '.join(words[mid:])
        ass+=f'Dialogue: 0,{timecode(a)},{timecode(b)},Read,,0,0,0,,'+r'{\pos(960,1005)}'+line+'\n'
    (raw/'titles.ass').write_text(ass,encoding='utf8')

def main():
    subtitle_track()
    recording=cv2.VideoCapture(str(raw/'walkthrough.webm'))
    assert recording.isOpened()
    # Trim idle waits. These are real browser frames around each click.
    fr=recording.get(cv2.CAP_PROP_FPS)
    cmd=[ff,'-v','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','1920x1080','-framerate','30',
         '-i','-','-i',str(raw/'voice.wav'),'-vf','ass=.local/media/titles.ass,format=yuv420p',
         '-af','loudnorm=I=-16:TP=-1.8:LRA=9','-ar','48000','-c:a','aac','-b:a','128k',
         '-c:v','libx264','-threads','3','-preset','veryfast','-crf','17','-g','60','-movflags','+faststart',
         '-metadata','title=AccessProof | Concept and public web walkthrough',str(out/'AccessProof_Demo.mp4')]
    write=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    prior=None
    for i,shot in enumerate(shots):
        print(i+1,shot['title'],flush=True)
        a=round(shot['start']*fps)
        b=round(shot['end']*fps)
        phase=-1
        for j in range(a,b):
            tick=j/fps
            idx=max([0]+[k for k,line in enumerate(shot['lines']) if line[0]-.15<=tick])
            if idx!=phase:
                phase=idx
                if i!=1 or idx==0:
                    card=cv2.imread(str(raw/f'stage-{i}-{idx}.png'))
                    assert card.shape==(1080,1920,3)
                    change=j
                    prev=prior
                if i==1:
                    t=[.65,1.75,-.14,-.14,-.14][idx]+marks[str(max(0,idx-1))][1]
                    recording.set(cv2.CAP_PROP_POS_MSEC,t*1000)
                    head=j
                    last=-1
            if i==1:
                k=int((j-head)*fr/fps)
                if k!=last:
                    ok,screen=recording.read()
                    assert ok
                    card[130:904,272:1648]=cv2.resize(screen,(1376,774),interpolation=cv2.INTER_AREA)
                    last=k
            trans=11 if phase==0 else 6
            if prev is not None and j-change<trans:
                weight=.5-.5*math.cos(math.pi*(j-change+1)/trans)
                frame=cv2.addWeighted(prev,1-weight,card,weight,0)
            else:
                frame=card
            # Use a thin continuous time indicator just above the caption margin.
            frame[922:930,:,:]=(62,78,61)
            frame[922:930,:round(1920*(j+1)/total),:]=(106,199,255)
            write.stdin.write(memoryview(frame))
            prior=card
    write.stdin.close()
    assert write.wait()==0
    recording.release()
    print('Encoded',total,'frames')

if __name__=='__main__':main()
