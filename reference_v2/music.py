import sys, json, numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
SR = 32000
T = json.load(open('/home/claude/vid/out/timeline.json'))['total'] + 4
N = int(T * SR); rng = np.random.default_rng(11)
def f(m): return 440.0 * 2 ** ((m - 69) / 12)
# MIDI chords (A minor feel)
CH = [[45, 52, 57, 60, 64], [41, 48, 53, 57, 60, 64], [48, 55, 60, 64, 67], [40, 47, 52, 55, 59, 64],
      [45, 52, 57, 60, 64], [41, 48, 53, 57, 60, 65], [43, 50, 55, 59, 62], [40, 47, 52, 55, 59, 64]]
t_full = np.arange(N) / SR
L = np.zeros(N, np.float32); R = np.zeros(N, np.float32)
CL = 12.0; i = 0; pos = 0.0
def add(buf, start, sig):
    s = int(start * SR); e = min(N, s + len(sig))
    if s < N and e > s: buf[s:e] += sig[:e - s]
while pos < T:
    ch = CH[i % len(CH)]; dur = CL + 5
    tt = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, tt / 4.5) * np.minimum(1, (dur - tt) / 5.0); env = env ** 1.5
    for m in ch:
        fr = f(m); amp = 0.05 if m < 50 else 0.035
        for det, pan in ((-0.0012, 0.35), (0.0012, 0.65)):
            ph = rng.uniform(0, 6.28)
            vib = 1 + 0.0006 * np.sin(2 * np.pi * 0.17 * tt + ph)
            s = np.zeros_like(tt)
            for h, a in ((1, 1.0), (2, 0.45), (3, 0.22), (4, 0.1)):
                s += a * np.sin(2 * np.pi * fr * (1 + det) * h * tt * vib + ph * h)
            s = (s * env * amp).astype(np.float32)
            add(L, pos, s * (1 - pan)); add(R, pos, s * pan)
    # low drone
    d = (np.sin(2 * np.pi * f(33) * tt) * 0.05 * env).astype(np.float32); add(L, pos, d); add(R, pos, d)
    pos += CL; i += 1
# plucks
tp = 6.0; i = 0
pent = [0, 3, 5, 7, 10]
while tp < T - 6:
    ch = CH[int(tp // CL) % len(CH)]
    m = ch[rng.integers(1, len(ch))] + 12 * rng.integers(0, 2) + (12 if rng.random() < 0.3 else 0)
    fr = f(m); dur = 5.0; tt = np.arange(int(dur * SR)) / SR
    e = np.exp(-tt * 1.15) * np.minimum(1, tt / 0.006)
    s = (np.sin(2 * np.pi * fr * tt) + 0.35 * np.sin(2 * np.pi * fr * 2.003 * tt) * np.exp(-tt * 2.5) + 0.15 * np.sin(2 * np.pi * fr * 3.01 * tt) * np.exp(-tt * 4)) * e * 0.06
    pan = rng.uniform(0.3, 0.7)
    add(L, tp, (s * (1 - pan)).astype(np.float32)); add(R, tp, (s * pan).astype(np.float32))
    tp += rng.choice([3.5, 4.5, 6.0, 7.5, 9.0])
# reverb
def ir(seed, dur=3.8):
    r = np.random.default_rng(seed); n = int(dur * SR)
    x = r.normal(0, 1, n) * np.exp(-np.arange(n) / SR * 1.7)
    sos = butter(2, 3500, 'low', fs=SR, output='sos'); x = sosfilt(sos, x)
    x[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
    return (x / np.sqrt((x ** 2).sum())).astype(np.float32)
wetL = fftconvolve(L, ir(1), mode='full')[:N].astype(np.float32); wetR = fftconvolve(R, ir(2), mode='full')[:N].astype(np.float32)
oL = 0.55 * L + 0.9 * wetL; oR = 0.55 * R + 0.9 * wetR
sos = butter(2, 120, 'high', fs=SR, output='sos'); oL = sosfilt(sos, oL); oR = sosfilt(sos, oR)
pk = max(np.abs(oL).max(), np.abs(oR).max()); oL /= pk; oR /= pk
fade = np.minimum(1, t_full / 3) * np.minimum(1, (T - t_full) / 4)
out = np.stack([oL * fade * 0.8, oR * fade * 0.8], 1).astype(np.float32)
sf.write('/home/claude/vid/out/music.wav', out, SR); print('music', T)
