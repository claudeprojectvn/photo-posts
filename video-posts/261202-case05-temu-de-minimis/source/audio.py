"""Original music bed + SFX for CASE #05 (Temu) (no third-party audio). Writes music.wav."""
import json, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 48000
durs = json.load(open('durations.json'))
OLD = [8.6, 8.6, 7.4, 6.0, 8.0, 5.8, 9.2, 9.0, 14.5, 10.5]
SC = [n / o for n, o in zip(durs, OLD)]
starts = np.concatenate([[0], np.cumsum(durs)[:-1]])
def A(k, off): return starts[k] + off * SC[k]
TOT = float(sum(durs)) + 0.0
N = int(TOT * SR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)

def lp(x, f): return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
def bp(x, f1, f2): return sosfilt(butter(2, [f1, f2], 'band', fs=SR, output='sos'), x)
def add(sig, at, gain=1.0, pan=0.0):
    i = int(at * SR); sig = sig[: max(0, N - i)]
    L[i:i + len(sig)] += sig * gain * (1 - max(0, pan)); R[i:i + len(sig)] += sig * gain * (1 + min(0, pan))

# --- drone pad: A minor, slow swell, resolves to C major in the last scene
def tone(freqs, dur, amp):
    tt = np.arange(int(dur * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * tt + k) * (0.6 if f > 200 else 1) for k, f in enumerate(freqs))
    return s * amp
lesson_at = A(9, 5.6)
pad1 = tone([55, 110, 164.81, 130.81, 220], lesson_at, 0.05)
pad2 = tone([65.41, 130.81, 196.0, 164.81, 261.63], TOT - lesson_at, 0.05)
pad = np.concatenate([pad1, pad2]); pad = np.pad(pad, (0, max(0, N - len(pad))))[:N]
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * t)
env = np.minimum(1, t / 2.0) * np.minimum(1, (TOT - t) / 2.5)
xf = int(lesson_at * SR); ramp = np.ones(N); ramp[xf - 2400:xf + 2400] = np.abs(np.linspace(1, -1, 4800)) ** .5
pad = pad * lfo * env * ramp
shimmer = lp(rng.standard_normal(N), 900) * 0.012 * env
L += pad + shimmer; R += pad * 0.97 + np.roll(shimmer, 900)

# --- pulse (70 bpm) from scene 2 to the lesson, slowly louder
def kick():
    tt = np.arange(int(0.35 * SR)) / SR
    f = 52 + 60 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
k = kick(); beat = 60 / 70
x = starts[1]
while x < lesson_at - 0.2:
    g = 0.16 + 0.12 * (x - starts[1]) / (lesson_at - starts[1])
    add(k, x, g); x += beat

# --- SFX
def whoosh(dur=0.45):
    n = int(dur * SR); tt = np.arange(n) / n
    s = bp(rng.standard_normal(n), 300, 5000) * np.sin(np.pi * tt) ** 2
    return s
def hit():
    tt = np.arange(int(1.1 * SR)) / SR
    boom = np.sin(2 * np.pi * (40 + 30 * np.exp(-tt * 12)) * tt) * np.exp(-tt * 3.2)
    crack = lp(rng.standard_normal(len(tt)), 3000) * np.exp(-tt * 40) * 0.6
    return boom + crack
def tick():
    tt = np.arange(int(0.025 * SR)) / SR
    return np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 260)
def blip():
    tt = np.arange(int(0.18 * SR)) / SR
    return (np.sin(2 * np.pi * 880 * tt) + 0.5 * np.sin(2 * np.pi * 1320 * tt)) * np.exp(-tt * 22)
def crowd(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    base = bp(rng.standard_normal(n), 180, 900)
    swell = np.clip(np.interp(tt, np.linspace(0, dur, 9), rng.uniform(0.4, 1, 9)), 0, 1)
    vow = sum(np.sin(2 * np.pi * f * tt + rng.uniform(0, 6)) * rng.uniform(.2, .5) for f in rng.uniform(110, 220, 14))
    fade = np.minimum(1, tt / 0.4) * np.minimum(1, (dur - tt) / 0.8)
    return (base * 0.9 + lp(vow, 600) * 0.25) * swell * fade

W_ = whoosh()
for i, s in enumerate(starts):
    if i == 0: add(hit(), 0.0, 0.30)  # quieter so it never masks the first word of the hook
    else: add(W_, s - 0.18, 0.22, pan=(-0.3 if i % 2 else 0.3))
S = starts
for at in [A(1, 0.9), A(1, 5.6), A(4, 1.4), A(4, 4.6), A(5, 1.2), A(8, 4.0), A(8, 7.4), A(9, 6.6)]:
    add(hit(), at, 0.42)
for a, b in [(A(2, 1.2), A(2, 4.6)), (A(6, 0.8), A(6, 2.4)), (A(6, 4.2), A(6, 5.8)), (A(7, 5.0), A(7, 6.4))]:
    x = a
    while x < b: add(tick(), x, 0.12); x += 0.055
for at in [A(4, 1.6), A(4, 5.6), A(4, 5.85), A(4, 6.1)] + [A(6, 2.5 + 0.3 * i) for i in range(6)] + [A(7, 7.6), A(7, 8.2), A(7, 8.8), A(9, 5.9)]:
    add(blip(), at, 0.10)
add(W_, A(3, 0.2), 0.22, -0.3); add(W_, A(5, 0.4), 0.25, 0.3); add(W_, A(7, 4.3), 0.2); add(W_, A(9, 5.4), 0.2)

mix = np.stack([L, R], 1)
mix /= np.max(np.abs(mix)) + 1e-9
wavfile.write('music.wav', SR, (mix * 0.89 * 32767).astype(np.int16))
print('ok', round(TOT, 2), 's')
