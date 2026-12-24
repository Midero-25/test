"""Voiceover: synthesize each script line, place it in its slot, extract word timings."""
import sys, os, json, re, difflib, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from script_lines import LINES
import numpy as np, soundfile as sf, sherpa_onnx
from kokoro_onnx import Kokoro
W = os.environ['WORK']; SR = 24000; PITCH = 1.035
k = Kokoro(f'{W}/models/kokoro/kokoro-v1.0.onnx', f'{W}/models/kokoro/voices-v1.0.bin')
d = f'{W}/models/sherpa-onnx-zipformer-small-en-2023-06-26/'
rec = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d+'encoder-epoch-99-avg-1.onnx', decoder=d+'decoder-epoch-99-avg-1.onnx',
      joiner=d+'joiner-epoch-99-avg-1.onnx', tokens=d+'tokens.txt', num_threads=4)
norm = lambda w: re.sub(r"[^a-z']", '', w.lower().replace('’', "'"))
track = np.zeros(int(SR*90)); words = []; segs = []
for t0, tend, speed, text in LINES:
    speed *= .92
    sp = speed / PITCH
    for _ in range(5):
        a, sr = k.create(text, voice='am_fenrir', speed=sp, lang='en-us')
        a = np.interp(np.arange(0, len(a)-1, PITCH), np.arange(len(a)), a)   # slight pitch-up: younger narrator
        idx = np.where(np.abs(a) > .012)[0]; a = a[max(0, idx[0]-480): idx[-1]+1400]
        if len(a)/SR <= tend-t0: break
        sp *= (len(a)/SR)/(tend-t0)*1.02
    a = a / np.sqrt((a[np.abs(a) > .02]**2).mean()) * .11
    a[-600:] *= np.linspace(1, 0, 600)
    i = int(t0*SR); track[i:i+len(a)] += a
    pad = np.concatenate([np.zeros(SR//2), a, np.zeros(SR//2)]).astype('float32')
    s = rec.create_stream(); s.accept_waveform(SR, pad); rec.decode_stream(s)
    aw = []
    for tok, ts in zip(s.result.tokens, s.result.timestamps):
        if tok.startswith(' ') or tok.startswith('▁') or not aw: aw.append([tok.strip(' ▁'), ts-.5])
        else: aw[-1][0] += tok
    ref = [w for w in text.replace('"', '').split()]
    rn, an = [norm(w) for w in ref], [norm(w[0]) for w in aw]
    st = [None]*len(ref)
    for b in difflib.SequenceMatcher(None, rn, an, autojunk=False).get_matching_blocks():
        for j in range(b.size): st[b.a+j] = aw[b.b+j][1]
    dur = len(a)/SR; st[0] = 0.0
    # interpolate unmatched words by character length
    kn = [j for j in range(len(ref)) if st[j] is not None] + [len(ref)]
    for x, y in zip(kn, kn[1:]):
        e = st[y] if y < len(ref) else dur
        L = [len(rn[q])+1.5 for q in range(x, y)]; c = 0
        for q in range(x, y): q0 = c/sum(L); c += L[q-x]; st[q] = st[x]+(e-st[x])*q0 if q > x else st[x]
    for j, w in enumerate(ref):
        e = st[j+1] if j+1 < len(ref) else dur
        words.append(dict(w=w, s=round(t0+max(0, st[j]-(.04 if j else 0)), 3), e=round(t0+e, 3)))
    segs.append(dict(text=text, s=t0, e=round(t0+dur, 3)))
    print(f'{t0:6.2f}-{t0+dur:6.2f} (slot {tend}) | {text} | ASR: {" ".join(x[0] for x in aw)}', flush=True)
sf.write(f'{W}/vo/vo.wav', track, SR); json.dump(dict(words=words, segs=segs), open(f'{W}/vo/vo.json', 'w'), indent=0)
