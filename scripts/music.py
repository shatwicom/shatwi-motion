# -*- coding: utf-8 -*-
# Light synth music bed, generated from code (no samples, no rights issues): pad + pluck arp + soft pulse
#   python music.py <seconds> <out.wav> [seed]
import numpy as np
from scipy.io import wavfile
import sys
SR = 48000; DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 30.0; BAR = 1.875
OUT = sys.argv[2] if len(sys.argv) > 2 else 'music.wav'
SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 7
t = np.arange(int(DUR * SR)) / SR
out = np.zeros_like(t)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
CH = [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]]   # C G Am F (128 bpm)
rng = np.random.default_rng(SEED)
nb = int(DUR / BAR) + 1
for b in range(nb):
    ch = CH[b % 4]; t0 = b * BAR
    i0, i1 = int(t0 * SR), min(len(t), int((t0 + BAR + 0.6) * SR))
    tt = t[i0:i1] - t0
    env = np.minimum(1, tt / 0.35) * np.where(tt < BAR, 1, np.exp(-(tt - BAR) * 6))
    for m in ch:
        f = hz(m - 12)
        out[i0:i1] += 0.05 * env * (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.003 * tt) + 0.2 * np.sin(4 * np.pi * f * tt))
    # bass
    fb = hz(ch[0] - 24)
    out[i0:i1] += 0.10 * env * np.sin(2 * np.pi * fb * tt)
    # arp 8ths
    seq = [ch[0], ch[1], ch[2], ch[1] + 12, ch[2], ch[1], ch[0] + 12, ch[2]]
    for k, m in enumerate(seq):
        s = t0 + k * BAR / 8; j0 = int(s * SR); j1 = min(len(t), j0 + int(0.5 * SR))
        u = t[j0:j1] - s; f = hz(m + 12)
        out[j0:j1] += 0.045 * np.exp(-u * 9) * (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u))
    # soft kick on beats 1,3 + hat off-beats
    for k in range(4):
        s = t0 + k * BAR / 4; j0 = int(s * SR)
        if k % 2 == 0:
            j1 = min(len(t), j0 + int(0.3 * SR)); u = t[j0:j1] - s
            out[j0:j1] += 0.16 * np.exp(-u * 18) * np.sin(2 * np.pi * (50 + 80 * np.exp(-u * 30)) * u)
        h0 = j0 + int(BAR / 8 * SR); h1 = min(len(t), h0 + int(0.05 * SR))
        if h0 < len(t):
            out[h0:h1] += 0.012 * rng.standard_normal(h1 - h0) * np.exp(-np.arange(h1 - h0) / SR * 70)
fade = np.minimum(1, t / 0.4) * np.minimum(1, (DUR - t) / 1.5)
out *= fade
out /= np.abs(out).max() * 1.1
wavfile.write(OUT, SR, (out * 32767).astype(np.int16))
print('music.wav', DUR)
