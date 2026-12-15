"""Offline voice track, shot timings and subtitles from one editable script."""
from pathlib import Path
import json, wave, hashlib, textwrap
import numpy as np
from piper import PiperVoice, SynthesisConfig

raw = Path('.local/media')
out = Path('deliverables')
model = raw/'en_US-ljspeech-medium.onnx'
config = model.with_suffix('.onnx.json')
assert hashlib.sha256(model.read_bytes()).hexdigest() == '6f52a751e2349abe7a76735eb09dc1875298c77ea2342ffd2fef79ff81b87f22'
assert hashlib.sha256(config.read_bytes()).hexdigest() == '141d612cc0a95ed7efc1ca936b845c2364967f2e9217c5dbfcf69fc4d6c65860'
voice = PiperVoice.load(str(model))
cfg = SynthesisConfig(length_scale=1.03, noise_scale=.46, noise_w_scale=.54)
hz = voice.config.sample_rate
parts, cues, shots = [], [], []
duration = 0

def add(samples):
    global duration
    parts.append(samples)
    duration += len(samples)

def silence(seconds):
    add(np.zeros(round(seconds*hz),np.float32))

def stamp(seconds):
    ms=round(1000*seconds)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

for segment in (out/'AccessProof_Narration.md').read_text(encoding='utf8').split('## ')[1:]:
    title,*paragraphs=segment.strip().splitlines()
    scene = dict(title=title,start=duration/hz,lines=[])
    silence(.45)
    for line in filter(bool,paragraphs):
        spoken=line.replace('AccessProof','Access Proof')
        fingerprint=hashlib.sha256(str((spoken, cfg)).encode()).hexdigest()[:16]
        file=raw/(fingerprint+'.npy')
        if not file.exists():
            samples=np.concatenate([np.array(c.audio_float_array) for c in voice.synthesize(spoken,syn_config=cfg)])
            bound=np.flatnonzero(np.abs(samples)>.003)
            samples=samples[max(0,bound[0]-1200):bound[-1]+2800]
            np.save(file,samples)
        samples=np.load(file)
        samples=samples/np.max(np.abs(samples))*.87
        start=duration/hz
        add(samples)
        end=duration/hz
        # Split long lines at a clause or a word boundary. Word counts approximate timing within a sentence.
        chunks=textwrap.wrap(line,width=82,break_on_hyphens=False)
        if len(chunks)>1:
            words=line.split()
            mid=min(range(3,len(words)-2),key=lambda i: abs(len(' '.join(words[:i]))-len(line)/2)-(8 if words[i-1].endswith(',') else 0))
            chunks=[' '.join(words[:mid]),' '.join(words[mid:])]
        t=start
        for i,chunk in enumerate(chunks):
            finish=t+(end-start)*len(chunk.split())/len(line.split()) if i+1<len(chunks) else end+.18
            subtitle='\n'.join(textwrap.wrap(chunk,width=43,break_on_hyphens=False))
            cues.append((t,finish,subtitle))
            t=finish
        scene['lines'].append((start,end,line))
        silence(.29)
    silence(.40)
    scene['end']=duration/hz
    shots.append(scene)
    print(title,round(scene['start'],1),round(scene['end'],1),flush=True)
with wave.open(str(raw/'voice.wav'),'wb') as dest:
    dest.setparams((1,2,hz,0,'NONE','NONE'))
    dest.writeframes((np.concatenate(parts)*32767).astype('<i2').tobytes())
(raw/'shots.json').write_text(json.dumps(shots,indent=2),encoding='utf8')
subtitles = '\n\n'.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{t}' for i,(a,b,t) in enumerate(cues,1))
(out/'AccessProof_Demo.srt').write_text(subtitles+'\n', encoding='utf8')
