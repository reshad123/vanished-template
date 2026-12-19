import os, sys, json, subprocess, math
sys.path.insert(0, '/home/claude/vid')
import numpy as np, soundfile as sf
from PIL import Image
import lib
from lib import FPS, W, H

OUT = '/home/claude/vid/out'; ST = OUT + '/stills'; CL = OUT + '/clips'
for d in (OUT, ST, CL): os.makedirs(d, exist_ok=True)
secs = json.load(open('/home/claude/vid/narr.json'))
GAP = 0.45; XF = 0.5; CARD = 4.5; TITLE = 6.5; END = 7.0
fr = lambda s: round(s * FPS) / FPS

P = {}  # plan per section: list per paragraph of items
P[0] = [['pithole (7).jpg', 'Concrete City3.jpg'], ['pithole (5).jpg', 'pithole (4).jpg'], ['Concrete City1.jpg', 'concrete-city-8.jpg'],
        ['Alvira-Bunkers-2615.jpg', 'Alvira-Bunkers-IMG_3239.jpg'], ['pithole (6).jpg', 'pithole (12).jpg']]
P[1] = [['pithole (4).jpg', 'pithole (1).jpg'], ['pithole (11).jpg', 'pithole (12).jpg'],
        [('chart', 'pit_pop', 8.5), 'pithole (5).jpg'], ['pithole (7).jpg', 'pithole (5).jpg', 'pithole (2).jpg'],
        ['pithole (3).jpg', 'pithole (2).jpg'], ['pithole (6).jpg'], ['pithole (4).jpg', 'pithole (3).jpg'],
        [('card', 'census', 3.4), ('card', 'dollar', 3.6), 'pithole (6).jpg'],
        ['pithole (1).webp', 'pithole (10).jpg', 'pithole (8).jpg'], ['pithole (12).jpg']]
P[2] = [['Austin Dam failure (9).jpg'], ['Austin Dam failure (8).jpg', 'Austin Dam failure (1).jpg'],
        [('chart', 'bars', 9.0), 'Austin Dam failure (5).jpg'], ['Austin Dam failure (1).jpeg'],
        ['Austin Dam failure (6).jpg', 'Austin Dam failure (2).jpg'],
        [('card', 'd_austin', 3.4), 'Austin Dam failure (4).jpg', 'Austin Dam failure (11).jpg'],
        ['Austin Dam failure (1).tif', 'Austin Dam failure (2).tif', 'Austin Dam failure (3).jpg', 'Austin Dam failure (7).jpg'],
        ['Austin Dam failure (10).jpg', 'Austin Dam failure (2).jpeg'],
        ['Austin Dam failure (1).jpg', 'Austin Dam failure (2).jpg', 'Austin Dam failure (1).jpeg'], ['Austin Dam failure (2).jpg']]
P[3] = [['Concrete City2.jpg'], ['Concrete-City-Historical-Image-2.jpg', 'Concrete City3.jpg'], ['Concrete City1.jpg'],
        ['Concrete City5.jpg', 'concrete-city-3.jpg', 'Concrete_City_abandoned_house.jpeg'],
        ['Concrete City.jpg', 'Concrete-City-Nanticoke-7643.jpg', 'concrete-city-1.jpg', 'concrete-city-2.jpg', 'Concrete City4.jpg'],
        ['concrete-city-8.jpg']]
P[4] = [['Scotia-2013.jpg'], ['Scotia-9366.jpg', 'Scotia-2028.jpg'], ['Scotia-2018.jpg', 'Scotia-Centre-County-2058.jpg'],
        ['Scotia-4144.jpg', 'Scotia-2029.jpg'], ['Scotia-2036.jpg', 'Scotia-2029 (1).jpg', 'Scotia-Centre-County-2061.jpg'], ['Scotia-2013.jpg']]
P[5] = [['Rausch Gap1.jpg'], ['Rausch Gap2.jpg', 'Rausch Gap1.jpg'], ['Rausch Gap.jpg'],
        [('chart', 'rausch', 8.0), 'Rausch Gap1.jpg'], ['Rausch Gap4.jpg', 'Rausch Gap5.jpg', 'Rausch Gap2.jpg'], ['Rausch Gap1.jpg']]
P[6] = [['Alvira-Bunkers-Parking.jpg'], ['Alvira-Cemetery-2624.jpg'], [('card', 'd_alvira1', 3.4), 'State-Game-Lands-242-Alvira-2590.jpg'],
        [('card', 'acres', 3.6), 'Alvira-Bunkers-Parking.jpg'], ['Alvira-Bunkers-001.jpg', 'Alvira-Bunkers-2600.jpg', 'Alvira-Bunkers-2596.jpg'],
        [('card', 'd_alvira2', 3.2), 'Alvira-Bunkers-2622.jpg'], [('card', 'landuse', 9.0), 'Alvira-Bunkers-2615.jpg'],
        ['Alvira-Bunkers-2604.jpg', 'Alvira-Bunkers-2600.jpg'], ['Alvira-Bunkers-2615.jpg', 'Alvira-Bunkers-IMG_3239.jpg', 'Alvira-Cemetery-2624.jpg'],
        ['Alvira-Bunkers-001.jpg']]
P[7] = [['pithole (7).jpg', 'Austin Dam failure (6).jpg', 'Concrete City1.jpg', 'Scotia-2029.jpg', 'Rausch Gap1.jpg', 'Alvira-Bunkers-2615.jpg'],
        ['pithole (12).jpg'], ['Austin Dam failure (1).jpeg', 'concrete-city-8.jpg'], ['pithole (5).jpg']]

TOWN = {1: ('Pithole', 'Venango County'), 2: ('Austin', 'Potter County'), 3: ('Concrete City', 'Luzerne County'),
        4: ('Scotia', 'Centre County'), 5: ('Rausch Gap', 'Lebanon County'), 6: ('Alvira', 'Union & Lycoming Counties')}

def card_gen(kind, dur, bg):
    L = lib
    if kind == 'pit_pop': return L.card_chart('Pithole population, 1865 (estimates)', [2000, 15000, 20000], ['July', 'September', 'Christmas'], 24000, dur, note='Estimates, not census counts')
    if kind == 'bars': return L.card_bars(dur)
    if kind == 'rausch':
        return L.card_chart('Rausch Gap population', [1000, 90, 0], ['1860', '1875', '1910'], 1200, dur, fmt=lambda v: '<100' if v == 90 else f'{v:,.0f}', note='About 1,000 in 1860; fewer than 100 by 1875; gone by 1910')
    T = lambda lines, gap=130: L.card_text(lines, dur, gap=gap)
    C, TN = L.CREAM, L.TAN
    if kind == 'census': return T([('1870 CENSUS', 40, TN), ('237 people', 150, C)], 150)
    if kind == 'dollar': return T([('1879: SOLD BACK TO THE COUNTY FOR', 38, TN), ('$4.37', 200, C)], 190)
    if kind == 'd_austin': return T([('SEPTEMBER 30, 1911', 120, C), ('The dam fails.', 50, TN)], 120)
    if kind == 'd_alvira1': return T([('MARCH 7, 1942', 130, C), ('The town meeting.', 50, TN)], 120)
    if kind == 'd_alvira2': return T([('JANUARY 1944', 130, C), ('The plant closes.', 50, TN)], 120)
    if kind == 'acres': return T([('8,500', 220, C), ('ACRES TAKEN BY EMINENT DOMAIN', 40, TN)], 200)
    if kind == 'landuse':
        return T([('WHAT THE LAND BECAME', 38, TN), ('Half: Allenwood federal prison complex', 58, C), ('A large part: State Game Lands 252', 58, C), ('Another parcel: White Deer Golf Course', 58, C), ('Original residents: never got it back', 58, TN)], 110)
    raise KeyError(kind)

# ---------------- timeline ----------------
durs = {}
for i, s in enumerate(secs):
    for j in range(len(s['paras'])):
        info = sf.info(f'/home/claude/vid/audio/s{i}_p{j}.wav'); durs[(i, j)] = info.frames / info.samplerate

timeline = []   # per section: dict(start, items[(kind,payload,dur)], para_starts)
t0 = 0.0
sections = []
for i, s in enumerate(secs):
    lead = CARD if i in TOWN else 0.0
    slots = [fr(durs[(i, j)] + (GAP if j < len(s['paras']) - 1 else GAP + (END if i == 7 else 0.6))) for j in range(len(s['paras']))]
    items = []
    if lead: items.append(('town', i, lead))
    pstarts = []
    cur = lead
    for j, D in enumerate(slots):
        pstarts.append(t0 + cur)
        ent = P[i][j]
        fixed = sum(e[2] for e in ent if isinstance(e, tuple)); imgs = [e for e in ent if isinstance(e, str)]
        if j == len(slots) - 1 and i == 7: pass
        rem = D - fixed
        while imgs and rem / len(imgs) < 2.4 and len(imgs) > 1: imgs.pop()
        if fixed and rem < 2.4 and imgs:  # shrink fixed
            f = (D - 2.4 * len(imgs)) / fixed; ent = [(e[0], e[1], max(2.0, e[2] * f)) if isinstance(e, tuple) else e for e in ent]
            fixed = sum(e[2] for e in ent if isinstance(e, tuple)); rem = D - fixed
        # distribute quantized
        shots = []
        n_free = len(imgs); acc = 0.0
        order = [e for e in ent if isinstance(e, tuple)] + imgs if False else None
        seq = []
        for e in ent:
            if isinstance(e, tuple): seq.append(('card', e[1], e[2]))
            elif e in imgs: seq.append(('img', e, None))
        free = [x for x in seq if x[0] == 'img']
        share = rem / max(1, len(free))
        tot = 0.0; out = []
        for k, x in enumerate(seq):
            d = x[2] if x[0] == 'card' else share
            d = fr(d)
            out.append((x[0], x[1], d)); tot += d
        # fix rounding on last shot
        diff = fr(D) - tot
        k, x = out[-1]; out[-1] = (k, x, fr(out[-1][2] + diff))
        items += out; cur += D
    total = fr(sum(x[2] for x in items))
    sections.append({'i': i, 'start': t0, 'items': items, 'total': total, 'pstarts': pstarts})
    t0 += total

TOTAL = t0 + 0
# title card after the hook
title_start = sections[0]['start'] + sections[0]['total']
for sct in sections[1:]: sct['start'] += TITLE
TOTAL += TITLE
for sct in sections[1:]: sct['pstarts'] = [p + TITLE for p in sct['pstarts']]
json.dump({'sections': [{k: v for k, v in s.items()} for s in sections], 'title_start': title_start, 'total': TOTAL}, open(OUT + '/timeline.json', 'w'), indent=1)
print('TOTAL', TOTAL, [round(s['total'], 1) for s in sections])

# ---------------- voice track ----------------
SR = 24000
voice = np.zeros(int(TOTAL * SR) + SR * 2, dtype=np.float32)
for sct in sections:
    for j, st in enumerate(sct['pstarts']):
        a, sr = sf.read(f'/home/claude/vid/audio/s{sct["i"]}_p{j}.wav', dtype='float32')
        k = int(st * SR); voice[k:k + len(a)] += a
sf.write(OUT + '/voice.wav', voice, SR)

if '--audio-only' in sys.argv: sys.exit()

# ---------------- stills ----------------
need = sorted({x[1] for s in sections for x in s['items'] if x[0] == 'img'})
for n in need:
    o = f'{ST}/{abs(hash(n)) % 10**9}.jpg'
    if not os.path.exists(o): lib.make_still(n, o)
sp = lambda n: f'{ST}/{abs(hash(n)) % 10**9}.jpg'

# ---------------- clips for cards ----------------
bgimg = Image.open(lib.IMG + 'pithole (5).jpg').convert('RGB').resize((W, H))
def clip_for(sct_i, k, kind, dur):
    f = f'{CL}/s{sct_i}_{k}.mp4'
    if os.path.exists(f): return f
    d = dur + XF
    if kind == 'town':
        nm, co = TOWN[sct_i]
        gen = lib.card_town(nm, co, sct_i, 6, [TOWN_ORDER[x] for x in range(1, sct_i)], d)
    else:
        gen = card_gen(kind, d, bgimg)
    lib.render_frames(gen, f); return f
TOWN_ORDER = {i: TOWN[i][0] for i in TOWN}

# ---------------- title / end ----------------
tf = f'{CL}/title.mp4'
if not os.path.exists(tf): lib.render_frames(lib.card_title(TITLE, bgimg), tf)

# ---------------- section render ----------------
def motion(k, N):
    m = k % 4
    if m == 0: return f"z='1+0.09*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    if m == 1: return f"z='1.07':x='(iw-iw/zoom)*on/{N}':y='ih/2-(ih/zoom/2)'"
    if m == 2: return f"z='1.09-0.09*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
    return f"z='1.07':x='(iw-iw/zoom)*(1-on/{N})':y='ih/2-(ih/zoom/2)'"

def render_section(sct):
    i = sct['i']; out = f'{CL}/sec{i}.mp4'
    if os.path.exists(out): return out
    items = sct['items']; n = len(items); cmd = ['ffmpeg', '-y', '-loglevel', 'error']; fl = []
    for k, (kind, payload, d) in enumerate(items):
        if kind == 'img':
            N = round((d + (XF if k < n - 1 else 0)) * FPS)
            cmd += ['-i', sp(payload)]
            fl.append(f"[{k}:v]zoompan={motion(k, N)}:d={N}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p,settb=AVTB[v{k}]")
        else:
            kd = 'town' if kind == 'town' else payload
            f = clip_for(i, k, kd, d); cmd += ['-i', f]
            fl.append(f"[{k}:v]fps={FPS},setsar=1,format=yuv420p,settb=AVTB[v{k}]")
    acc = 0.0; last = 'v0'
    for k in range(1, n):
        acc += items[k - 1][2]
        fl.append(f"[{last}][v{k}]xfade=transition=fade:duration={XF}:offset={acc:.4f}[x{k}]"); last = f'x{k}'
    T = sct['total']
    fl.append(f"[{last}]fade=t=in:st=0:d=0.6,fade=t=out:st={T - 0.6:.3f}:d=0.6,format=yuv420p[out]")
    tmp = out + '.tmp.mp4'
    cmd += ['-filter_complex', ';'.join(fl), '-map', '[out]', '-t', f'{T:.4f}', '-r', str(FPS), '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp]
    r = subprocess.run(cmd)
    if r.returncode: raise SystemExit('section fail %d' % i)
    os.rename(tmp, out); return out

if __name__ == '__main__':
    which = [int(a) for a in sys.argv[1:] if a.isdigit()]
    for sct in sections:
        if not which or sct['i'] in which: print('render', sct['i'], flush=True); render_section(sct)
    print('SECTIONS DONE')
