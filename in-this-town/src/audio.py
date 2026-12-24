"""Score (MIDI -> FluidSynth), sound effects (synthesized), voice, and the mix."""
import os, sys, json, subprocess, math
import numpy as np, soundfile as sf, mido, pyloudnorm
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
W = os.environ['WORK']; SR = 48000; DUR = 88.6; N = int(SR*DUR); rng = np.random.default_rng(3)
VO = json.load(open(f'{W}/vo/vo.json'))
def word(t, after=0):
    c = lambda s: ''.join(x for x in s.lower() if x.isalpha())
    return next(w['s'] for w in VO['words'] if w['s'] >= after-.01 and c(w['w']) == c(t))
flt = lambda x, f, ty, o=2: sosfilt(butter(o, f, ty, fs=SR, output='sos'), x, axis=0)
# ---------- score: list of (time, dur, channel, note, velocity) ----------
ev = []; prog = {0: 0, 1: 12, 2: 24, 3: 32, 4: 45, 5: 89, 6: 10}      # piano, marimba, nylon gtr, bass, pizz, warm pad, music box
note = lambda t, d, ch, n, v: ev.append((t, d, ch, n, int(max(1, min(127, v)))))
CH = {'C': (48, [60, 64, 67]), 'G': (43, [59, 62, 67]), 'Am': (45, [60, 64, 69]), 'F': (41, [60, 65, 69]), 'Em': (40, [59, 64, 67]), 'Dm': (50, [62, 65, 69])}
MEL = [[(0, 76), (.75, 79), (1.5, 81), (2.5, 79)], [(0, 74), (1, 71), (1.5, 74), (2.5, 79)], [(0, 76), (.75, 72), (1.5, 69), (3, 72)], [(0, 77), (1, 76), (2, 74), (3, 72)]]
bt = 60/116; t = 0.; b = 0; bar = 0
beats = []                                                             # tempo map: steady until 35 s, then slows down
while t < 37.2:
    beats.append(t); k = 1 if t < 34.6 else 1+(t-34.6)*.42; t += bt*k
def at(x): i = min(int(x), len(beats)-2); return beats[i]+(beats[i+1]-beats[i])*(x-i)
for bar in range(len(beats)//4):
    c = ['C', 'G', 'Am', 'F'][bar % 4]; root, tri = CH[c]; q = bar*4; T = at(q); late = T > 34.4; mont = 25.5 < T
    hum = lambda: rng.uniform(-.006, .006)
    for x, vv in ((0, 82), (1.5, 62), (2, 74), (3.5, 58)): note(at(q+x)+hum(), .35, 3, root if x != 1.5 else root+12, vv*(.75 if late else 1))
    for x in (0, 1, 1.5, 2.5, 3, 3.5):
        if late and x % 1: continue
        for i, n in enumerate(tri): note(at(q+x)+.012*i+hum(), .22, 2, n, (60 if x % 1 == 0 else 46)*(.7 if late else 1))
    if bar >= 1:
        for x, n in MEL[bar % 4]: note(at(q+x)+hum(), .4, 1, n, 74 if not late else 48); note(at(q+x)+hum(), .25, 4, n-12, 50 if not late else 0)
    if not late:
        for x in range(8): note(at(q+x*.5)+hum(), .05, 9, 70, 44 if x % 2 else 30)      # shaker
        for x in (0, 2.5): note(at(q+x), .1, 9, 36, 62)
        for x in (1, 3): note(at(q+x), .1, 9, 39, 42)
        if mont and bar % 2: [note(at(q+3+i*.25), .05, 9, 76, 50) for i in range(4)]
for x, n in ((37.3, 76), (38.1, 79), (39.2, 81), (40.7, 79), (42.0, 76)): note(x, 1.4, 6, n, 44-(x-37)*3)   # music thins to a lone music box
for x, c in ((37.2, 'Am'), (40.2, 'F')): [note(x, 3.0, 5, n, 34) for n in CH[c][1]]
def piano(t0, bars, B, vel, mel=True, end=False):
    for i, (c, ml) in enumerate(bars):
        T = t0+i*4*B; root, tri = CH[c]; arp = [root, tri[0], tri[1], tri[2], tri[1], tri[0]] if False else [root, root+7 if c != 'F' else root+12, tri[1], tri[2]]
        for j, n in enumerate(arp): note(T+j*B+rng.uniform(0, .02), (4-j)*B, 0, n, vel*(.62 if j else .75))
        for x, n in ml: note(T+x*B+rng.uniform(0, .025), 1.6*B, 0, n, vel)
        if end and i == len(bars)-1: pass
piano(45.0, [('Am', [(0, 76), (1.5, 79), (2.5, 81)]), ('F', [(0, 79), (2, 76)]), ('C', [(0, 76), (1.5, 74), (2.5, 72)])], .74, 58)     # 45-54 solo piano
piano(57.6, [('Am', [(0, 72), (2, 76)]), ('Em', [(0, 71), (2, 67)])], .74, 42)                                                          # quiet piano in the kitchen
piano(63.6, [('F', [(0, 69), (2, 72)]), ('C', [(0, 76), (2, 72)]), ], .84, 36); note(70.4, 2.4, 0, 69, 26); note(70.4, 2.4, 0, 57, 20)     # fades to nothing
piano(79.2, [('F', [(0, 76), (1, 79), (2, 81)]), ('G', [(0, 79), (2, 74)]), ], .80, 44)
for i, n in enumerate((48, 55, 64, 67, 72)): note(85.6+i*.17, 3.2, 0, n, 40-i)
note(86.9, 2, 0, 76, 34); note(87.5, 1.6, 0, 79, 28)
mid = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=1000000))
for c, p in prog.items(): tr.append(mido.Message('program_change', channel=c, program=p))
raw = [(a, 1, c, n, v) for a, d, c, n, v in ev if v > 1]+[(a+d, 0, c, n, 0) for a, d, c, n, v in ev if v > 1]
raw += [(x, 2, 0, 64, 127) for x in np.arange(45, 88, 2.96)]+[(x-.05, 2, 0, 64, 0) for x in np.arange(47.96, 88, 2.96)]
now = 0
for a, k, c, n, v in sorted(raw):
    tk = int(round(max(0, a)*1000)); m = mido.Message(('note_off', 'note_on', 'control_change')[k], channel=c, **(dict(control=n, value=v) if k == 2 else dict(note=n, velocity=v)), time=tk-now); now = tk; tr.append(m)
os.makedirs(f'{W}/aud', exist_ok=True); mid.save(f'{W}/aud/m.mid')
subprocess.run(['fluidsynth', '-ni', '-g', '0.7', '-r', str(SR), '-F', f'{W}/aud/m.wav', '-R', '1', '-C', '0', '/usr/share/sounds/sf2/FluidR3_GM.sf2', f'{W}/aud/m.mid'], check=True, capture_output=True)
m, _ = sf.read(f'{W}/aud/m.wav'); m = np.pad(m, ((0, max(0, N-len(m))), (0, 0)))[:N]
tt = np.arange(N)/SR
gain = np.interp(tt, [0, 33, 35, 37, 44, 44.8, 45, 53.2, 54.3, 57.4, 57.6, 66, 72.2, 73, 79.0, 79.2, 88.2, 88.6], [1, 1, .85, 1.1, .9, 0, 4.2, 4.2, .4, .4, 5.0, 4.8, .0, 0, 0, 5.2, 5.2, .5])
m *= gain[:, None]; m = flt(m, 60, 'highpass')
# ---------- sfx ----------
fx = np.zeros((N, 2)); amb = np.zeros((N, 2))
def put(x, t, g=1., pan=0., bus=fx):
    i = int(t*SR); x = x[:max(0, N-i)]; bus[i:i+len(x), 0] += x*g*math.cos((pan+1)*math.pi/4)*1.2; bus[i:i+len(x), 1] += x*g*math.sin((pan+1)*math.pi/4)*1.2
T_ = lambda d: np.arange(int(d*SR))/SR
def chime():
    t = T_(2.6); x = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f, a, d in ((1318.5, 1, 2.2), (1975.5, .6, 2.8), (2637, .35, 3.6), (3951, .16, 5.5), (5274, .08, 8)))
    u = T_(2.6)[:len(t)]; d = int(.085*SR); y = x.copy(); y[d:] += .55*np.interp(np.arange(len(t)-d)*1.5, np.arange(len(t)), x); y[:200] *= np.linspace(0, 1, 200); return y*.16
def noise(d): return rng.standard_normal(int(d*SR))
def tick(f=2500, d=.03, tone=0):
    x = flt(noise(d), [f*.6, min(f*1.6, 20000)], 'bandpass')*np.exp(-T_(d)*160); return x+tone*np.sin(2*np.pi*f*T_(d))*np.exp(-T_(d)*120)
def step(): t = T_(.16); return np.sin(2*np.pi*(95-160*t)*t)*np.exp(-t*34)*.9+flt(noise(.16), 900, 'lowpass')*np.exp(-t*60)*.8
def clink(f=2900, d=.7, n=1.): t = T_(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*q) for r, a, q in ((1, .5, 14), (1.48, .35, 18), (2.31, .3, 26), (3.17, .16, 40)))*.35*n+tick(4500, d)[:len(t)]*.25
def whoosh(d=.32): t = T_(d); return flt(noise(d), [350, 2600], 'bandpass')*np.sin(np.pi*t/d)**2*.35
def bird(): 
    t = T_(.5); f = 3300+700*np.sin(2*np.pi*rng.uniform(7, 13)*t)+rng.uniform(-400, 500); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(np.sin(2*np.pi*rng.uniform(5, 8)*t), 0, 1)*np.exp(-t*4)*.05
CHIMES = [word('fade')+.12, word('dog')+.35, word('faded'), 28.42, 30.42, word('Five')+.62]
for c in CHIMES: put(chime(), c, 1.)
for c in (1.8, 3.3, 7.55, 28, 29, 30, 31, 32.7): put(whoosh(), c-.14, .5, rng.uniform(-.4, .4))
street = [(0, 12), (29, 30)]
for a, b_ in street:
    for x in np.arange(a+.3, b_-.3, .62): put(bird(), x+rng.uniform(-.2, .2), .8, rng.uniform(-.8, .8), amb)
    n = flt(noise(b_-a), 700, 'lowpass')*.018; e = np.minimum(1, np.minimum(np.arange(len(n)), np.arange(len(n))[::-1])/(SR*.15)); put(n*e, a, 1, 0, amb)
for k in range(26): put(step(), .1+k*.21, .10, rng.uniform(-.7, .7))
for x in np.arange(8.8, 11.0, .435): put(step(), x, .26, .1)
for a, b_ in ((12.05, 21.8), (28, 29), (30, 31), (32.7, 33.0), (34.3, 34.8)):
    x = a
    while x < b_: put(tick(rng.uniform(1900, 3400), .025), x, .30 if x < 14.05 or x > 17.2 else .13, rng.uniform(-.3, .3)); x += rng.choice([.07, .11, .16, .24])
for x in np.arange(26.4, 27.9, .449): put(flt(noise(.09), 500, 'lowpass')*np.exp(-T_(.09)*45), x, 1.0, .2)      # pats on the sofa
put(flt(noise(.45), [500, 3500], 'bandpass')*np.exp(-T_(.45)*7), 34.75, .35)                                      # candles out
for i, x in enumerate((45.02, 45.75, 46.5, 47.2, 47.9)): put(clink(2300+130*i, .8), x, .42, (-.4, .4, -.4, .4, 0)[i])
put(flt(noise(.25), [2500, 9000], 'bandpass')*np.exp(-T_(.25)*14), 48.65, .10)
t = T_(.7); put(np.sin(2*np.pi*np.cumsum(260+130*t+22*np.sin(2*np.pi*31*t))/SR)*np.sin(np.pi*t/.7)*.05, 51.95, .8)    # door creak
for k in range(9): put(step(), 54.03+k/3.9, .75+.15*(k % 2), -.5+k*.12)
for k in range(3): put(step(), 56.36+k*.25, .6, .3-.1*k)
put(flt(noise(.22), [700, 3000], 'bandpass')*np.exp(-T_(.22)*13), 57.0, .22)                                      # skid to a stop
put(step(), 64.1, .35, -.3); put(flt(noise(.35), [180, 900], 'bandpass')*np.sin(np.pi*T_(.35)/.35), 63.6, .30, -.3)
put(tick(2100, .04, .6), 66.98, 1.1); put(tick(1300, .05, .5), 67.045, .7); put(step(), 67.72, .5)                # phone click, set down
put(clink(3600, .9, .55), 75.72, .34, .25)                                                                        # the fork
for x in (79.35, 81.65, 83.95): put(clink(3300, .4, .5), x, .16, -.3)
room = flt(noise(DUR), 260, 'lowpass')*.010; put(room*np.interp(tt, [0, 11.9, 12, 88, 88.6], [0, 0, 1, 1, 0]), 0, 1, 0, amb)
ir = rng.standard_normal((int(1.5*SR), 2))*np.exp(-np.arange(int(1.5*SR))/SR*4.2)[:, None]; ir = flt(flt(ir, 5500, 'lowpass'), 250, 'highpass'); ir /= np.sqrt((ir**2).sum(0))
rev = lambda x, g: x+g*np.stack([fftconvolve(x[:, i], ir[:, i])[:len(x)] for i in (0, 1)], 1)
fx = rev(fx, .22)
# ---------- voice ----------
v, r = sf.read(f'{W}/vo/vo.wav'); v = resample_poly(v, SR, r); v = np.pad(v, (0, max(0, N-len(v))))[:N]
v = flt(v, 85, 'highpass'); v = v+.22*flt(v, 3200, 'highpass')-.12*(flt(flt(v, 220, 'highpass'), 420, 'lowpass'))
env = np.sqrt(np.maximum(1e-9, sosfilt(butter(1, 12, 'lowpass', fs=SR, output='sos'), v**2))); th = .09; v *= np.where(env > th, (np.maximum(env, 1e-6)/th)**(-.45), 1)
v = rev(np.stack([v, v], 1), .045)
duck = np.clip(sosfilt(butter(1, 3.5, 'lowpass', fs=SR, output='sos'), (env > .012).astype(float)), 0, 1)
L = pyloudnorm.Meter(SR); seg = lambda x, a, b_: L.integrated_loudness(x[int(a*SR):int(b_*SR)]+1e-9)
v *= 10**((-15.5-seg(v, 0, 88))/20); m *= 10**((-25.5-seg(m, 1, 33))/20); m *= (1-.38*duck)[:, None]
mix = v+m+fx*.42+amb*1.0; mix *= 10**((-14-L.integrated_loudness(mix))/20)
pk = np.abs(mix).max(1); g = np.minimum(1, .86/np.maximum(pk, 1e-9)); k = int(.004*SR); from_ = np.lib.stride_tricks.sliding_window_view(np.pad(g, (k, k), mode='edge'), 2*k+1).min(1); g = np.convolve(np.pad(from_, (k, k), mode='edge'), np.ones(2*k+1)/(2*k+1), 'valid'); mix *= g[:, None]
mix[-int(.35*SR):] *= np.linspace(1, 0, int(.35*SR))[:, None]
sf.write(f'{W}/aud/mix.wav', mix, SR); sf.write(f'{W}/aud/music.wav', m, SR)
print('LUFS', round(L.integrated_loudness(mix), 2), 'peak', round(np.abs(mix).max(), 3), 'chimes', [round(c, 2) for c in CHIMES])
for a, b_ in ((0, 12), (12, 35), (37, 43), (45, 54), (58, 63), (73, 79), (79, 88)): print(a, b_, 'music rms dB', round(20*np.log10(np.sqrt((m[int(a*SR):int(b_*SR)]**2).mean())+1e-9), 1))
