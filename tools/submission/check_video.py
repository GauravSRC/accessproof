"""Check subtitle text/times, decoded frames, audio level and render a private contact proof."""
from pathlib import Path
import cv2, json, re, subprocess, imageio_ffmpeg
import pymupdf as pdf

root=Path('deliverables')
film=root/'AccessProof_Demo.mp4'
voice=(root/'AccessProof_Narration.md').read_text(encoding='utf8').splitlines()
subs=(root/'AccessProof_Demo.srt').read_text(encoding='utf8')
plain=' '.join(l for l in voice if l and not l.startswith('#'))
end=0
sent=[]
def timestamp(s):
    h,m,v,ms=map(int,re.split('[:,]',s))
    return h*3600+m*60+v+ms*.001
for i,part in enumerate(subs.strip().split('\n\n'),1):
    index,times,*words=part.splitlines()
    assert int(index)==i and 1<=len(words)<=2
    a,b=map(timestamp,times.split(' --> '))
    assert end<=a<b and b-a>1.2
    end=b
    sent.extend(words)
assert plain==' '.join(sent)
movie=cv2.VideoCapture(str(film))
fps=movie.get(cv2.CAP_PROP_FPS)
assert fps==30 and (movie.get(3),movie.get(4))==(1920,1080)
samples=[2,7,14,20,25,28,32,37,43,62,80,97,118,138,154,171,188,208,224,231]
proof=pdf.open()
count=0
cv2.setNumThreads(2)
while True:
    ok,frame=movie.read()
    if not ok: break
    assert frame[0:908:24,::24].std()>15,('blank',count)
    if count in [int(fps*t) for t in samples]:
        page=proof.new_page(width=960,height=540)
        page.insert_image(page.rect,stream=cv2.imencode('.png',frame)[1].tobytes())
    count+=1
movie.release()
assert 180<count/fps<240 and 0<count/fps-end<2
Path('.local/render').mkdir(exist_ok=True,parents=True)
proof.save('.local/render/probe.pdf')
print(count,'frames',len(proof),'samples',i,'subtitles')
audio=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-nostats','-i',str(film),'-vn','-af',
    'loudnorm=I=-16:TP=-1.8:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
stats,_=json.JSONDecoder().raw_decode(audio.stderr[audio.stderr.rfind('{'):])
print('Loudness LUFS',stats['input_i'],'peak dBTP',stats['input_tp'])
assert -19<float(stats['input_i'])<-13 and float(stats['input_tp'])<0
