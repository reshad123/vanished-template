import sys,os,soundfile as sf
sys.path.insert(0,'.')
from narr import S
from kokoro_onnx import Kokoro
k=Kokoro('/tmp/kok/kokoro-v1.0.onnx','/tmp/kok/voices-v1.0.bin')
def fix(t):
    return (t.replace('Bannack','Ban-nack').replace('Meagher','Marr').replace('Drumlummon','Drum-lummon').replace('Cruse','Crews')
             .replace('diphtheria','dip-theer-ia').replace('Granite County','Granite County'))
for i,s in enumerate(S):
    for j,(t,p) in enumerate(s['sents']):
        f=f'audio/s{i}_{j:02d}.wav'
        if os.path.exists(f): continue
        sp=0.9 if i==0 else 0.93
        a,sr=k.create(fix(t),voice='am_michael',speed=sp,lang='en-us')
        sf.write(f,a,sr)
print('DONE')
