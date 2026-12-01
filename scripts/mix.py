# -*- coding: utf-8 -*-
# Mix music + SFX (+ optional voice) → mix.wav, loudness -14 LUFS (TikTok / Reels / YouTube)
#   python mix.py <project>          reads hf/sfx.json, work/music.wav, voice/voice.wav (optional)
import json, sys, subprocess, os
import numpy as np
from scipy.io import wavfile
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

P = sys.argv[1] if len(sys.argv) > 1 else '.'
HF = os.path.join(P, 'hf'); WORK = os.path.join(P, 'work'); SR = 48000
ev = json.load(open(os.path.join(HF, 'sfx.json'), encoding='utf8'))
N = int(ev['dur'] * SR)


def load(path):
    tmp = os.path.join(WORK, '_tmp_' + os.path.basename(path) + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), tmp], check=True)
    sr, x = wavfile.read(tmp); os.remove(tmp)
    return x.astype(np.float32) / 32768


def fitlen(x):
    y = np.zeros(N, np.float32); y[:min(N, len(x))] = x[:N]; return y


def db(d): return 10 ** (d / 20)


VPATH = os.path.join(P, 'voice', 'voice.wav')
has_voice = os.path.exists(VPATH)
music = fitlen(load(os.path.join(WORK, 'music.wav'))) if os.path.exists(os.path.join(WORK, 'music.wav')) else np.zeros(N, np.float32)

if has_voice:
    voice = fitlen(load(VPATH))
    win = int(0.05 * SR)
    env = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, 'same'))
    talk = (env > 0.02).astype(np.float32)
    k = int(0.25 * SR); talk = np.convolve(talk, np.ones(k) / k, 'same').clip(0, 1)
    mus_gain = db(-27) * (1 - talk) + db(-34) * talk
    sfx_off = 4
else:
    # no voice: music is the bed, SFX sit just above it
    voice = np.zeros(N, np.float32)
    mus_gain = db(-12)
    sfx_off = -2

sfx = np.zeros(N, np.float32)
cache = {}
for t, f, g in ev['sfx']:
    if f not in cache: cache[f] = load(os.path.join(HF, 'assets', 'media', f))
    x = cache[f] * db(g + sfx_off); i = int(t * SR); j = min(N, i + len(x))
    if i < N: sfx[i:j] += x[:j - i]

mix = voice + music * mus_gain + sfx
mix /= max(1.0, np.abs(mix).max() / 0.95)
pre = os.path.join(WORK, 'premix.wav')
wavfile.write(pre, SR, (mix * 32767).astype(np.int16))
# two-pass loudnorm: measure, then a linear gain to -14 LUFS (one pass undershoots on voice mixes)
LN = 'loudnorm=I=-14:TP=-1.5:LRA=20'
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', pre, '-af', LN + ':print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
m = json.loads(r.stderr[r.stderr.rindex('{'):r.stderr.rindex('}') + 1])
LN2 = (f"{LN}:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}"
       f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', pre, '-af', LN2,
                '-ar', '48000', '-ac', '2', os.path.join(WORK, 'mix.wav')], check=True)
print('mix ✓', ev['dur'], 's', '(with voice)' if has_voice else '(music + SFX)')
