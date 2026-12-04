"""Original music bed + SFX for CASE #06 (iPhone price ladder). No third-party audio. Writes music.wav."""
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
durs = json.load(open('durations.json'))
OLD = [4.0, 5.5, 11.5, 9.0, 15.0, 8.5, 11.5]  # estimated scene lengths used by render.py
SC = [n / o for n, o in zip(durs, OLD)]
starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
def A(k, off): return starts[k] + off * SC[k]
TOT = float(sum(durs))
N = int(TOT * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(11)
L = np.zeros(N); R = np.zeros(N)

def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, f1, f2): return sosfilt(butter(2, [f1, f2], 'band', fs=SR, output='sos'), x)
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); sig = sig[: max(0, N - i)]
    L[i:i + len(sig)] += sig * gain * (1 - max(0, pan)); R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))

def tone(freqs, dur, amp):
    tt = np.arange(int(dur * SR)) / SR
    return sum(np.sin(2 * np.pi * f * tt + k) * (0.6 if f > 200 else 1) for k, f in enumerate(freqs)) * amp
lesson_at = A(6, 5.8)
pad = np.concatenate([tone([55, 110, 164.81, 130.81, 220], lesson_at, 0.05),
                      tone([65.41, 130.81, 196.0, 164.81, 261.63], TOT - lesson_at, 0.05)])
pad = np.pad(pad, (0, max(0, N - len(pad))))[:N]
env = np.minimum(1, t / 1.5) * np.minimum(1, (TOT - t) / 2.5)
pad = pad * (0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)) * env
sh = lp(rng.standard_normal(N), 900) * 0.012 * env
L += pad + sh; R += pad * 0.97 + np.roll(sh, 900)

def kick():
    tt = np.arange(int(0.35 * SR)) / SR
    f = 52 + 60 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
k = kick(); beat = 60 / 72; x = starts[1]
while x < lesson_at - 0.2:
    add(k, x, 0.16 + 0.12 * (x - starts[1]) / (lesson_at - starts[1])); x += beat

def whoosh(dur=0.45):
    n = int(dur * SR); tt = np.arange(n) / n
    return bp(rng.standard_normal(n), 300, 5000) * np.sin(np.pi * tt) ** 2
def hit():
    tt = np.arange(int(1.1 * SR)) / SR
    return np.sin(2 * np.pi * (40 + 30 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 3.2) + lp(rng.standard_normal(len(tt)), 3000) * np.exp(-tt * 40) * 0.6
def tick():
    tt = np.arange(int(0.025 * SR)) / SR
    return np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 260)
def cash():
    tt = np.arange(int(0.35 * SR)) / SR
    return (np.sin(2 * np.pi * 1568 * tt) + 0.6 * np.sin(2 * np.pi * 2093 * tt)) * np.exp(-tt * 12)

W_ = whoosh()
for i, s in enumerate(starts):
    if i > 0: add(W_, s - 0.18, 0.22, pan=(-0.3 if i % 2 else 0.3))
# no hit at 0: the first word of the hook starts at 0.1 s
for at in [A(0, 1.6), A(1, 2.0), A(4, 0.6), A(4, 7.6)]:
    add(hit(), at, 0.40)
for at in [A(2, 3.6), A(2, 5.0), A(3, 1.4), A(3, 2.6), A(5, 4.6), A(5, 5.4)]:
    add(cash(), at, 0.12)
x = A(5, 0.8)
while x < A(5, 3.6): add(tick(), x, 0.10); x += 0.06
add(W_, A(1, 2.4), 0.2, 0.3); add(W_, A(6, 5.6), 0.2); add(hit(), A(6, 8.0), 0.35)

mix = np.stack([L, R], 1)
mix /= np.max(np.abs(mix)) + 1e-9
wavfile.write('music.wav', SR, (mix * 0.89 * 32767).astype(np.int16))
print('ok', round(TOT, 2), 's')
