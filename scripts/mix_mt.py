import json,subprocess,textwrap,sys
sys.path.insert(0,'/home/claude/mt')
from narr import S
tl=json.load(open('out/timeline.json'));TOT=tl['total']
order=['sec0','intro']+[f'sec{i}' for i in range(1,8)]
open('out/concat.txt','w').write(''.join(f"file '/home/claude/mt/out/clips/{n}.mp4'\n" for n in order))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','out/concat.txt','-c','copy','out/video_only.mp4'],check=True)
fc=("[0:a]aresample=48000,highpass=f=70,acompressor=threshold=0.1:ratio=3:attack=5:release=90:makeup=2.5,equalizer=f=3200:t=q:w=1:g=2,pan=stereo|c0=c0|c1=c0,asplit=2[v][vs];"
    "[1:a]aresample=48000,volume=0.39[m0];[m0][vs]sidechaincompress=threshold=0.02:ratio=9:attack=20:release=450:makeup=1[md];"
    "[2:a]aresample=48000,volume=0.85[fx];"
    "[v][md][fx]amix=inputs=3:normalize=0:duration=longest,atrim=0:%.3f,loudnorm=I=-16:TP=-1.5:LRA=11[a]"%TOT)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','out/voice.wav','-i','out/music.wav','-i','out/sfx.wav','-filter_complex',fc,'-map','[a]','-c:a','aac','-b:a','192k','out/audio_mix.m4a'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','out/video_only.mp4','-i','out/audio_mix.m4a','-map','0:v','-map','1:a','-c:v','copy','-c:a','copy','-shortest','-movflags','+faststart','6-Ghost-Towns-of-Montana_full.mp4'],check=True)
def f(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60;return f"{h:02d}:{m:02d}:{s:06.3f}".replace('.',',')
out=[];n=1
for sc in tl['sections']:
    i=sc['i']; base=sc['start']+(tl['intro'] if i>0 else 0)
    for j,(txt,p) in enumerate(S[i]['sents']):
        st=sc['start']+sc['sents'][str(j)]['start']; sp=sc['sents'][str(j)]['speech']
        if i>0: st+=tl['intro']
        words=txt.split();chunks=[];cur=[]
        for w in words:
            cur.append(w)
            if len(' '.join(cur))>=70 and w[-1] in ',.:;?' or len(' '.join(cur))>=84: chunks.append(' '.join(cur));cur=[]
        if cur: chunks.append(' '.join(cur))
        tot=sum(len(c) for c in chunks);t=st
        for c in chunks:
            d=sp*len(c)/tot
            out.append(f"{n}\n{f(t)} --> {f(t+d-0.03)}\n"+'\n'.join(textwrap.wrap(c,42))+"\n");n+=1;t+=d
open('6-Ghost-Towns-of-Montana.srt','w').write('\n'.join(out))
print('done',n-1)
