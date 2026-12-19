import os, sys, json, subprocess, hashlib, math
sys.path.insert(0, '/home/claude/v2')
import numpy as np, soundfile as sf
from PIL import Image
import gfx, photo
from gfx import W, H, FPS
from narr2 import S
from cues import Z

OUT = '/home/claude/v2/out'; CL = OUT + '/clips'; OVD = OUT + '/ov'
for d in (OUT, CL, OVD, OUT + '/stills'): os.makedirs(d, exist_ok=True)
fr = lambda s: round(s * FPS) / FPS
LEAD = 5.0; TITLE = 7.0; TR = {'fade': 0.4, 'white': 0.3, 'cut': 0.05}

# ------------------------------------------------------------ audio timing
def trimmed(i, j):
    a, sr = sf.read(f'/home/claude/v2/audio/s{i}_{j:02d}.wav', dtype='float32')
    e = np.where(np.abs(a) > 0.012)[0]; s0, s1 = max(0, e[0] - int(0.03 * sr)), min(len(a), e[-1] + int(0.06 * sr))
    return a[s0:s1], sr

sent = {}   # (i,j) -> dict(start,speech,slot)
secs = []
t = 0.0
for i, s in enumerate(S):
    lead = LEAD if 1 <= i <= 6 else 0.0
    cur = lead; st = {}
    for j, (txt, pause) in enumerate(s['sents']):
        a, sr = trimmed(i, j); sp = len(a) / sr
        slot = fr(sp + pause + (0.5 if j == len(s['sents']) - 1 and i not in (0, 7) else 0))
        if i == 7 and j == len(s['sents']) - 1: slot = fr(sp + 0.8 + 6.0)
        if i == 0 and j == len(s['sents']) - 1: slot = fr(sp + 0.6)
        st[j] = dict(start=cur, speech=sp, slot=slot); cur += slot
    total = fr(cur); secs.append(dict(i=i, start=t, lead=lead, total=total, sents=st))
    t += total
    if i == 0: t += TITLE
TOTAL = t; title_start = secs[0]['total']
def tabs(i, j, off=0.0): return secs[i]['start'] + secs[i]['sents'][j]['start'] + off
def off_of(i, j, o, key='slot'):
    if isinstance(o, str): return float(o.strip('%')) / 100.0 * secs[i]['sents'][j][key]
    return float(o)

# ------------------------------------------------------------ overlay builders
FMT = {'dec': lambda v: f'{v:.1f}', 'lt100': lambda v: '<100' if v < 100 else f'{int(round(v)):,}'}
def make_overlay(kind, kw, dur):
    n = fr(dur)
    h = hashlib.md5((kind + repr(sorted(kw.items())) + str(n)).encode()).hexdigest()[:12]
    out = f'{OVD}/{kind}_{h}.mov'
    if os.path.exists(out): return out
    kw = dict(kw)
    if 'fmt' in kw: kw['fmt'] = FMT[kw['fmt']]
    if kind == 'slam': g = gfx.ov_slam(kw.pop('text'), n, **kw)
    elif kind == 'tag': g = gfx.ov_tag(kw['main'], kw.get('sub'), n)
    elif kind == 'counter': g = gfx.ov_counter(kw.pop('frm'), kw.pop('to'), n, kw.pop('label'), **kw)
    elif kind == 'stamp': g = gfx.ov_stamp(kw['text'], n)
    elif kind == 'list': g = gfx.ov_list(kw['title'], kw['items'], n)
    return gfx.render_overlay(g, out)

# ------------------------------------------------------------ section planning
def plan(i):
    sc = secs[i]; z = Z[i]; shots = []
    if 1 <= i <= 6: shots.append((0.0, ('clip', 'map'), 'fade'))
    for (sj, o, spec, tr) in z['shots']:
        b = fr(sc['sents'][sj]['start'] + off_of(i, sj, o)); shots.append((b, spec, tr))
    ovs = []
    for (sj, o, d, kind, kw) in z['ovs']:
        s0 = sc['sents'][sj]; b = s0['start'] + off_of(i, sj, o)
        if d is None: dd = max(1.2, s0['start'] + s0['speech'] + 0.25 - b)
        elif isinstance(d, str): dd = off_of(i, sj, d)
        else: dd = d
        dd = min(dd, sc['total'] - b - 0.05)
        ovs.append((fr(b), max(0.8, dd), kind, kw))
    return shots, ovs

def motion(m, N, card):
    amp = 0.055 if card else 0.11
    p = f'(on/{N})'; e = f'(3*pow({p},2)-2*pow({p},3))'
    dx, dy = f'+5*sin(on/41)', f'+4*cos(on/33)'
    if m == 'in': return f"z='1+{amp}*{e}':x='iw/2-iw/zoom/2{dx}':y='ih/2-ih/zoom/2{dy}'"
    if m == 'out': return f"z='1+{amp}*(1-{e})':x='iw/2-iw/zoom/2{dx}':y='ih/2-ih/zoom/2{dy}'"
    if m == 'r': return f"z='1+{amp}':x='(iw-iw/zoom)*{e}':y='ih/2-ih/zoom/2{dy}'"
    if m == 'l': return f"z='1+{amp}':x='(iw-iw/zoom)*(1-{e})':y='ih/2-ih/zoom/2{dy}'"
    if m == 'up': return f"z='1+{amp}':x='iw/2-iw/zoom/2{dx}':y='(ih-ih/zoom)*(1-{e})'"
    return f"z='1+{amp}':x='iw/2-iw/zoom/2{dx}':y='(ih-ih/zoom)*{e}'"

bgimg = None
def get_bg():
    global bgimg
    if bgimg is None: bgimg = Image.open(photo.IMG + 'pithole (5).jpg').convert('RGB').resize((W, H))
    return bgimg

def make_clip(name, i, dur, shots_info):
    out = f'{CL}/{name}_{i}_{int(dur * 100)}.mp4'
    if os.path.exists(out): return out
    if name == 'map':
        town = {1: 'Pithole', 2: 'Austin', 3: 'Concrete City', 4: 'Scotia', 5: 'Rausch Gap', 6: 'Alvira'}[i]
        co = {1: 'Venango', 2: 'Potter', 3: 'Luzerne', 4: 'Centre', 5: 'Lebanon', 6: 'Union'}[i]
        g = gfx.map_chapter(town, i, 6, dur, done=[{1: 'Pithole', 2: 'Austin', 3: 'Concrete City', 4: 'Scotia', 5: 'Rausch Gap'}[k] for k in range(1, i)])
    elif name == 'dam': g = gfx.dam_graphic(dur, *shots_info)
    elif name == 'end': g = gfx.end_card(dur, get_bg())
    return gfx.render_clip(g, out)

def render_section(i):
    out = f'{CL}/sec{i}.mp4'
    if os.path.exists(out): return out
    sc = secs[i]; shots, ovs = plan(i); T = sc['total']
    n = len(shots); B = [b for b, _, _ in shots]; B.append(T)
    D = [0.0] + [TR[shots[k][2]] if k > 0 else 0.0 for k in range(n)]  # D[k] transition into shot k (k>=1)
    D = [0.0] + [TR[shots[k][2]] for k in range(1, n)] + [0.0]   # index by k: D[k] into shot k, D[n]=0
    D = [0.0] + [TR[shots[k][2]] for k in range(1, n)]; D.append(0.0)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error']; fl = []; idx = 0
    for k, (b, spec, tr) in enumerate(shots):
        length = fr((B[k + 1] - B[k]) + (D[k] if k > 0 else 0) / 2 + (D[k + 1] if k + 1 < n else 0) / 2) if True else 0
        length = max(length, 0.2); N = round(length * FPS)
        if spec[0] == 'p':
            o = dict(spec[2]); l = o.pop('l'); m = o.pop('m')
            kw = {k_: v for k_, v in o.items() if k_ in ('fw', 'cx', 'cy', 'cap', 'rot', 'src2', 'scale')}
            path = photo.still(spec[1], l, **kw)
            cmd += ['-i', path]
            fl.append(f"[{idx}:v]zoompan={motion(m, N, l == 'card')}:d={N}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p,settb=AVTB[v{k}]")
        else:
            name = spec[1]
            info = ()
            if name == 'dam':
                # anchor bar2 / slab to sentences 5 and 6 of the Austin section
                s5 = secs[2]['sents'][5]['start'] - B[k]; s6 = secs[2]['sents'][6]['start'] - B[k]
                info = (max(1.5, s5 + 0.4), max(3.0, s6 + 0.4))
            p = make_clip(name, i, length, info)
            cmd += ['-i', p]
            fl.append(f"[{idx}:v]fps={FPS},setsar=1,format=yuv420p,settb=AVTB[v{k}]")
        idx += 1
    last = 'v0'
    for k in range(1, n):
        off = B[k] - D[k] / 2
        trn = 'fadewhite' if shots[k][2] == 'white' else 'fade'
        fl.append(f"[{last}][v{k}]xfade=transition={trn}:duration={D[k]}:offset={off:.4f}[x{k}]"); last = f'x{k}'
    # grain + dust
    cmd += ['-stream_loop', '-1', '-i', OUT + '/dust.mp4']; di = idx; idx += 1
    fl.append(f"[{last}]noise=alls=9:allf=t+u,format=yuv420p[g]")
    fl.append(f"[{di}:v]fps={FPS},format=yuv420p,trim=duration={T:.3f},setpts=PTS-STARTPTS[d]")
    fl.append(f"[g][d]blend=all_mode=screen:all_opacity=0.55,format=yuv420p[gd]"); last = 'gd'
    for q, (b, dd, kind, kw) in enumerate(ovs):
        p = make_overlay(kind, kw, dd); cmd += ['-i', p]
        fl.append(f"[{idx}:v]format=rgba,setpts=PTS-STARTPTS+{b:.3f}/TB[o{q}]")
        fl.append(f"[{last}][o{q}]overlay=eof_action=pass:repeatlast=0:format=auto[y{q}]"); last = f'y{q}'; idx += 1
    fi = 0.5 if i == 0 else 0.5
    fl.append(f"[{last}]fade=t=in:st=0:d={fi}:color=black,fade=t=out:st={T - 0.5:.3f}:d=0.5:color=black,format=yuv420p[out]")
    tmp = out + '.tmp.mp4'
    cmd += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-t', f'{T:.4f}', '-r', str(FPS), '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast',
            '-pix_fmt', 'yuv420p', '-threads', '2', tmp]
    r = subprocess.run(cmd)
    if r.returncode: raise SystemExit('FAILED section %d' % i)
    os.rename(tmp, out); return out

def title_clip():
    out = f'{CL}/title.mp4'
    return gfx.render_clip(gfx.title_seq(TITLE, get_bg()), out)

def dump_timeline():
    tl = dict(total=TOTAL, title_start=title_start, title=TITLE, lead=LEAD,
              sections=[dict(i=s['i'], start=s['start'], total=s['total'], lead=s['lead'], sents={str(j): v for j, v in s['sents'].items()}) for s in secs])
    json.dump(tl, open(OUT + '/timeline.json', 'w'), indent=1)

def voice_track():
    SR = 24000; v = np.zeros(int((TOTAL + 3) * SR), np.float32)
    for sc in secs:
        for j, st in sc['sents'].items():
            a, sr = trimmed(sc['i'], j); k = int((sc['start'] + st['start']) * SR); v[k:k + len(a)] += a
    sf.write(OUT + '/voice.wav', v, SR)

if __name__ == '__main__':
    dump_timeline()
    print('TOTAL', round(TOTAL, 1), [round(s['total'], 1) for s in secs])
    if '--timeline' in sys.argv: sys.exit()
    voice_track()
    which = [int(a) for a in sys.argv[1:] if a.isdigit()]
    title_clip()
    for s in secs:
        if not which or s['i'] in which:
            print('render', s['i'], flush=True); render_section(s['i'])
    print('DONE')
