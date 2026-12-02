"""Read voice/NN.wav, decide each scene's length and subtitle cue times from the real voice.
Writes timing.json and voice_track.wav (voice placed at scene offsets)."""
import json, re, subprocess, sys
import numpy as np
from scipy.io import wavfile
sys.argv = ['x', 'stills']  # avoid render side effects
import importlib.util
spec = importlib.util.spec_from_file_location('r', 'render.py'); r = importlib.util.module_from_spec(spec)
src = open('render.py').read().split("if __name__ == '__main__':")[0]
exec(compile(src.replace("TIMING = json.load", "TIMING = None and json.load"), 'render.py', 'exec'), r.__dict__)

SR = 48000; LEAD = 0.25; TAIL = 0.55
def load(p):
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(out, np.int16).astype(np.float32) / 32768

def pauses(x, thr=0.012, min_len=0.18):
    win = int(0.02 * SR); n = len(x) // win
    e = np.sqrt((x[:n * win].reshape(n, win) ** 2).mean(1))
    quiet = e < thr; res = []; i = 0
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * 0.02 >= min_len: res.append(((i + j) / 2) * 0.02)
            i = j
        else: i += 1
    return res

timing, track = [], []
for si, (_, D0, cues) in enumerate(r.SCENES):
    x = load(f'voice/{si+1:02d}.wav')
    # trim leading/trailing silence
    nz = np.where(np.abs(x) > 0.01)[0]
    x = x[max(0, nz[0] - int(0.03 * SR)): nz[-1] + int(0.08 * SR)]
    vd = len(x) / SR
    lead = 0.40 if si == 0 else LEAD  # hook: let the opening hit pass before the first word
    D = round(lead + vd + TAIL, 3)
    ps = pauses(x)
    w = [r.syl(c) for c in cues]; tot = sum(w); bounds = []; acc = 0
    for k in w[:-1]:
        acc += k; est = vd * acc / tot
        near = min(ps, key=lambda p: abs(p - est)) if ps else est
        bounds.append(near if abs(near - est) < 1.2 else est)
    edges = [0] + bounds + [vd]
    cue_t = [[round(lead + edges[i], 3), round(lead + edges[i + 1], 3)] for i in range(len(cues))]
    cue_t[0][0] = 0.0; cue_t[-1][1] = D
    timing.append({'D': D, 'voice': round(vd, 3), 'lead': lead, 'cues': cue_t})
    seg = np.zeros(int(round(D * 30)) * SR // 30, np.float32)
    i0 = int(lead * SR); seg[i0:i0 + len(x)] = x[:len(seg) - i0]
    track.append(seg)
json.dump(timing, open('timing.json', 'w'), indent=1)
v = np.concatenate(track)
wavfile.write('voice_track.wav', SR, (v / (np.abs(v).max() + 1e-9) * 0.95 * 32767).astype(np.int16))
print('total', round(sum(t['D'] for t in timing), 2), [t['D'] for t in timing])
