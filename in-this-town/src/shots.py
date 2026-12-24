"""The film, shot by shot. Every shot: setup(cam) -> (update(t), dynamic objects). t is film time in seconds."""
from sets import *
from chars import _img
import json, wave
WK = os.environ['WORK']; VO = json.load(open(f'{WK}/vo/vo.json'))
def _env():
    w = wave.open(f'{WK}/vo/vo.wav'); a = np.frombuffer(w.readframes(w.getnframes()), 'int16')/32768.; n = w.getframerate()//24
    e = np.sqrt((a[:len(a)//n*n].reshape(-1, n)**2).mean(1)); return e/np.percentile(e[e > .01], 90)
ENV = _env()
def word(txt, after=0.):                                  # start time of a spoken word
    for w in VO['words']:
        if w['s'] >= after-.01 and re_(w['w']) == re_(txt): return w['s']
    raise KeyError(txt)
def re_(s): return ''.join(c for c in s.lower() if c.isalpha())
def talk(t, a, b):                                        # mouth opening from the voice track
    return clamp(ENV[min(len(ENV)-1, int(t*24))]*1.05) if a <= t <= b else 0.
def blink(t, sd=0, per=2.7):
    x = (t+sd*.83) % per; return 1. if x < .10 else (.5 if x < .15 else 0.)
def bob(t, f=.5, a=1., p=0.): return a*math.sin(2*math.pi*f*t+p)
SHOTS = []
def shot(id, t0, t1, step=2, full=False, zoom=(1.0, 1.06), at=(.5, .45), spp=6, res=1., pad=.03, still=False, base=24):
    def deco(fn): SHOTS.append(dict(id=id, t0=t0, t1=t1, step=step, full=full, zoom=zoom, at=at, spp=spp, res=res, pad=pad, still=still, base=base, fn=fn)); return fn
    return deco

# ---------- extras ----------
def cone(parent, loc=(0, 0, 0), col='#f7a8c4', s=1.):
    e = empty('cone', parent, loc); e.scale = (s,)*3; cyl(.02, .2, .6, 20, parent=e, loc=(0, 0, -.1), m=mat('waf', '#dc9a4e', .7)); ball(.27, e, (0, 0, .33), mat('ice'+col, col, .5), jitter=.04); ball(.21, e, (0, 0, .62), mat('ice#fff3df', '#fff3df', .5), jitter=.04); ball(.07, e, (0, 0, .86), mat('cherry', '#d3342f', .2, coat=1), sub=3); return e
NP = dict(
 suit=dict(skin='#e9b48c', hairstyle='short', haircol='#2a2026', top='#39435c', topstyle='suit', pants='#39435c', shoes='#23242c', seed=2),
 friend=dict(skin='#c98a5e', hairstyle='curly', haircol='#2a1c18', top='#f2b63d', topstyle='tee', pants='#4a7fb0', shoes='#f4f1ea', seed=5),
 blonde=dict(skin='#f6cfae', hairstyle='long', haircol='#d9a441', top='#e2725b', topstyle='knit', pants='#3f5f8f', shoes='#f4f1ea', facekw=dict(lash=True), seed=6),
 gran=dict(skin='#f0c8a8', hairstyle='bun', haircol='#b9b4b8', top='#8a6fb0', topstyle='cardigan', pants='#5b5566', shoes='#4a3b36', facekw=dict(age=True, lash=True), seed=7),
 kid=dict(skin='#8a5a3c', hairstyle='curly', haircol='#1d1617', top='#4fb36a', topstyle='tee', pants='#d9a441', shoes='#d3342f', seed=8),
 jog=dict(skin='#f3c7a1', hairstyle='short', haircol='#b5562a', top='#3aa7c9', topstyle='tee', pants='#23242c', shoes='#e8f05a', seed=11),
 neigh=dict(skin='#eab38d', hairstyle='short', haircol='#6b5a50', top='#4f7a4a', topstyle='jacket', pants='#7a6248', shoes='#4a3b36', facekw=dict(stache='#5a4a42', age=True), seed=12))
def npc(n, **k): d = dict(NP[n]); d.update(k); return Char(n, **d)
def hold_phone(c, sd='R', on=2.2):
    e, scr = phone(c.j['wr'+sd], (0, -.45, -.50), (-90, 0, 0), on=on); e.scale = (.95,)*3; return e
def meshes(*xs):
    out = []
    for x in xs:
        if isinstance(x, Char): out += [o for v in x.parts.values() for o in v]
        elif isinstance(x, Dog): out += x.o
        elif isinstance(x, Steam): out.append(x.o)
        elif isinstance(x, (list, tuple)): out += meshes(*x)
        elif x is not None: out += [x]+list(x.children_recursive)
    return [o for o in out if o.type in ('MESH', 'CURVE')]

# ---------- 1: the town ----------
@shot('01a', 0, 1.8, step=1, full=True, zoom=(1, 1), spp=5)
def _(cam):
    Street(); A = [(npc('suit'), 1.95, .6, 1., 0), (npc('blonde'), -3.1, 3.4, .55, .3), (npc('kid', scale=.72), -.35, 1.0, .62, .55), (npc('gran', scale=.93), 4.2, 7.5, .38, .15), (npc('friend'), .1, 9, .42, .7), (npc('jog'), -4.6, 10, .55, .4), (npc('neigh'), 1.6, 14, .4, .1)]
    for c, x, y, f, p in A: c.fade(f)
    hold_phone(A[0][0]); cone(A[2][0].j['wrL'], (0, -.3, -.42)); e = empty('bl', A[2][0].j['root'], (-1.9, 0, 0)); ball(.75, e, (0, 0, 7.6), mat('bal', '#d3342f', .25, coat=.6), (1, 1, 1.18)); tube([(0, 0, 6.7), (.1, 0, 5.4), (.35, -.4, 3.2)], .02, 6, e, m=mat('white', '#f4f1ea', .6))
    hat = lathe([(0, .5), (.42, .48), (.5, 0), (.95, -.04), (.95, .03), (.5, .06)], 32, A[4][0].j['headc'], (0, 0, .62), m=mat('hat', '#e9cf9a', .8)); hold_phone(A[6][0])
    def up(t):
        for i, (c, x, y, f, p) in enumerate(A):
            sp = 3.4 if c.name == 'jog' else 2.1; c.at(x, y-sp*t*1.25, 0)
            k = dict(shR=(64, -4), elR=62, head=(16, 0, 0)) if c.name in ('suit', 'neigh') else (dict(shL=(50, 0), elL=70) if c.name == 'kid' else {})
            (c.run if c.name == 'jog' else c.walk)(t*(1.75 if c.name == 'jog' else 1.15)+p, **k)
            c.expr(mouth={'suit': 'flat', 'kid': 'smile', 'blonde': 'smile', 'gran': 'softsmile', 'friend': 'flat', 'jog': 'grin', 'neigh': 'flat'}[c.name], gaze=(0, -.8) if c.name in ('suit', 'neigh') else (0, 0), blink=blink(t, i))
        cam.set((.9, -12.6+t*.9, 2.5+t*.1), (.1, 3, 3.9), 23, (0, .5-2*t, 3.5), 5)
    return up, []
def pair():
    a = npc('suit').at(2.35, 6, -30); b = npc('friend').at(-2.25, 6.4, 30); hold_phone(a, 'L'); cs = [cone(b.j['wr'+s], (0, -.12, -.72), c) for s, c in (('L', '#f7a8c4'), ('R', '#a8e0c4'))]
    for q in cs: q.rotation_euler = (rad(80), 0, 0)
    return a, b
@shot('01b', 1.8, 3.3, zoom=(1.0, 1.06), at=(.5, .4), step=1)
def _(cam):
    Street(); a, b = pair(); cam.set((.2, -5.6, 4.0), (.05, 6, 3.65), 25, (0, 6, 4), 6); t1 = word('busy')
    def up(t):
        h = ss(t1-.45, t1-.2, t); a.pose(shL=(66, 0), elL=74, shR=(lerp(8, 82, h), 4), elR=lerp(8, 22, h), wrR=(-60*h, 0, 0), head=(14-6*h, 0, -6+14*h), torso=(0, 0, bob(t, 1.2, 1))); a.expr(gaze=(0, -.7), mo=talk(t, t1-.4, t1+.45), brow=-.4, blink=blink(t, 1))
        b.pose(shL=(62, 0), elL=36, shR=(62, 0), elR=36, wrL=(0, 0, 0), wrR=(0, 0, 0), torso=(3+bob(t, 2, 1.2), 0, 0), head=(0, 4+bob(t, 1, 2), 0)); b.expr(mouth='grin' if t < t1+.05 else 'flat', brow=.6*(t > t1+.05), browy=.6, blink=blink(t, 4))
    return up, [a, b]
@shot('01c', 3.3, 5.0, spp=10, zoom=(1.0, 1.08), at=(.5, .4), step=1)
def _(cam):
    Street(); a, b = pair(); a.at(6.8, 10, -80); b.at(-2.2, 6, 14); cam.set((-.3, -1.3, 4.3), (-2.15, 6, 3.95), 27, (-2.2, 5, 4.4), 4); t1 = word('fade')+.12
    def up(t):
        f = lerp(1, .5, ss(t1, t1+.55, t)); b.fade(f); g = ss(t1+.15, t1+.4, t); k = ss(4.25, 4.45, t); a.walk(t*1.1, shL=(66, 0), elL=74)
        b.pose(shL=(64, 0), elL=lerp(36, 62, g), shR=(64, 0), elR=lerp(36, 62, g), torso=(2, 0, 0), head=(lerp(0, 17, g)*(1-k)-2*k, bob(t, 9, 2)*k, lerp(0, 16, g)*(1-k)))
        b.expr(eyes='wide' if t > t1+.3 else 'normal', gaze=(.5*g*(1-k), -.9*g*(1-k)), mo=.9*k, mouth='flat', brow=.8, browy=g)
    return up, [a, b]

# ---------- 2: neighbour + dog ----------
def leash(m0, pts): return tube(pts, .045, 8, m=mat('leash', '#d3342f', .5))
@shot('02a', 5, 7.55, zoom=(1.0, 1.07), at=(.5, .55))
def _(cam):
    Street(); n = npc('neigh').at(8.9, 6.2, -14); d = Dog().at(6.6, 4.9, 50); hold_phone(n); leash(0, [(7.75, 5.75, 2.1), (7.6, 5.6, 1.5), (7.35, 5.5, 1.35), (7.15, 5.4, 1.7)]); cam.set((6.0, -3.6, 3.5), (7.75, 6, 2.85), 26, (8, 5.6, 3), 5); t1 = word('dog')+.35
    def up(t):
        d.pose(1, bob(t, 3.2), (-20+bob(t, 1, 3), bob(t, .8, 7), 14), pant=1); d.fade(lerp(1, .6, ss(t1, t1+.6, t))); m = 5.7 < t < 6.3
        n.pose(shR=(66, -6), elR=70, shL=(6, 6), elL=14, head=(17, 0, 6), torso=(2, 0, bob(t, .6, 1.2))); n.expr(gaze=(0, -.8), mo=.55*abs(math.sin(t*13)) if m else 0, brow=-.2, blink=blink(t, 2))
    return up, [n, d]
@shot('02b', 7.55, 8.75, spp=10, zoom=(1.0, 1.09), at=(.5, .5))
def _(cam):
    Street(); n = npc('neigh').at(9.4, 7.0, -14); hold_phone(n); d = Dog().at(6.9, 5.3, 8); cam.set((6.3, -1.4, 2.6), (7.0, 5.0, 1.75), 30, (6.9, 4.2, 2), 3)
    def up(t): s = ss(7.6, 8.0, t); d.pose(1, bob(t, 1.2, .6), (4*s, 14*s, 6), sad=s, pant=1-s); d.fade(lerp(.6, .3, ss(8.0, 8.65, t))); n.pose(shR=(66, -6), elR=70, head=(17, 0, 6))
    return up, [d]
@shot('02c', 8.75, 12, step=1, full=True, zoom=(1, 1), spp=5)
def _(cam):
    Street(); n = npc('neigh'); hold_phone(n); e = empty('ls', None); ma = mat('leash', '#d3342f', .5)
    pts = [(1.45, -.55, 2.35), (1.5, -1.2, 2.0), (1.45, -2.0, 1.75), (1.3, -2.75, 1.62)]; tube(_spline_pts(pts), .05, 8, e, m=ma); col = tube([(1.3+.42*math.cos(a), -3.15+.42*math.sin(a), 1.55) for a in np.linspace(0, 6.283, 28, False)], .085, 8, e, m=ma, cyclic=True); cyl(.13, .13, .05, 20, .01, e, (1.3, -3.6, 1.38), (rad(85), 0, 0), m=mat('tag', '#f2c14e', .3, metal=1))
    def up(t):
        u = t-8.75; stop = ss(10.7, 11.2, t); dist = min(u, 1.95+.25*ss(1.95, 2.4, u))*1.9; ph = dist/1.9*1.15; y = 14-dist; n.at(7.9, y, 0); L = ss(10.6, 10.95, t); w = ss(11.0, 11.7, t); sw = w*math.sin(2*math.pi*.9*(t-11))*math.exp(-.7*max(0, t-11.3))   # settle: head sinks, leash swings, camera creeps in
        n.walk(ph, 1-.93*stop, shR=(lerp(66, 38, L), -4), elR=lerp(66, 40, L), shL=(24, 2), elL=16, head=(lerp(17, 20, L)+4*w, 0, lerp(0, 17, L)+3*w)); n.expr(gaze=(.7*L, -.8), brow=.9*L, mouth='sad' if L > .5 else 'flat', eyes='wide' if 10.85 < t < 11.35 else 'normal', blink=blink(t, 3))
        e.location = (7.98, y, .06*abs(math.sin(ph*math.pi*2))*(1-stop)-.35*ss(11.0, 11.5, t)*0); e.rotation_euler = (rad(bob(t, 2.3, 3)*(1-stop)+2.2*sw), rad(.8*sw), 0)
        cam.set((8.3, y-10.6+.6*stop+.7*ss(11.0, 12.8, t), 3.3), (8.45, y, 2.75), 25, (8, y-.6, 3), 6)
    return up, []
def _spline_pts(p):
    from chars import _spline
    return [tuple(v) for v in _spline(p, 16)]

# ---------- 3/4: bedroom ----------
def gamer(c, pad, t, lean=0., one=False):
    m = lambda f, p: math.sin(t*f+p); c.sit(1.62, torso=(6+lean+1.2*m(5.1, 0), 1.5*m(3.7, 1), 0), head=(-3-lean*.6+1.3*m(6.3, 2), 2.5*m(2.9, 0), 4*m(1.7, 2)))
    x = .06*m(8, 0); T = Vector((x, -1.5, 3.12+.04*m(11, 1))); pad.location = T; pad.rotation_euler = (rad(28+4*m(6, 0)), rad(9*m(3.1, 0)), 0)
    for sd, sx in (('L', 1), ('R', -1)):
        if one and sd == 'R': continue
        c.reach(sd, (x+sx*.72, -1.35, 3.02+.03*m(13, sx)), (sx*.9, .3, -.8), (20, 0, 0))
def bed_scene(mom_in=True):
    R = Bedroom(); h = hero(); hs = headset(h); pad = controller(); m = mom() if mom_in else None
    if m: m.at(3.45, 7.5, 0)
    return R, h, hs, pad, m
@shot('03a', 12, 14.05, zoom=(1.0, 1.05), at=(.45, .42), full=True, spp=5)
def _(cam):
    R, h, hs, pad, m = bed_scene(); cam.set((.6, -8.6, 5.0), (.75, 1, 4.0), 24, (0, -.4, 4.2), 5)
    def up(t):
        R.flicker(t); gamer(h, pad, t, 3); h.expr(mouth='grin' if t < 13.2 else 'smile', gaze=(-.5, -.1), brow=-.5, blink=blink(t, 1.2)); u = ease(13.0, 13.9, t); m.at(lerp(6.6, 3.7, u), 9.0, -90+80*ss(13.6, 14.0, t)); m.walk(u*1.2, 1-u*.95); m.expr(mouth='smile')
    return up, []
@shot('03b', 14.05, 17.2, zoom=(1.0, 1.10), at=(.62, .40))
def _(cam):
    R, h, hs, pad, m = bed_scene(); cam.set((2.5, -7.2, 5.1), (1.85, 7.6, 3.95), 24, (3.4, 7.2, 4.5), 5); a = word('Wanna')
    def up(t):
        gamer(h, pad, t, 3); h.expr(gaze=(-.5, 0)); k = ss(a-.15, a+.2, t); m.at(3.5, 7.6, -14); s = bob(t, .55, 1.2)
        m.pose(shR=(lerp(20, 66, k), lerp(-4, 16, k)), elR=lerp(30, 58, k), shL=(26, -8), elL=66, torso=(0, 0, s), head=(2, lerp(0, 9, k)+bob(t, .8, 1.5), -4)); m.expr(mouth='smile', mo=talk(t, a, 16.6), brow=.35, browy=.5, blink=blink(t, 2.2))
    return up, [h, hs, pad, m]
@shot('03c', 17.2, 19, zoom=(1.02, 1.12), at=(.45, .42), full=True, spp=5)
def _(cam):
    R, h, hs, pad, m = bed_scene(); cam.set((-.7, -6.6, 4.9), (.55, 0, 4.15), 28, (0, -.6, 4.3), 3.2); a = word('Im', 17)
    def up(t): R.flicker(t); gamer(h, pad, t, 4); h.expr(mo=talk(t, a, 18.8), gaze=(-.4, -.15), eyes='half', brow=-.3); m.at(3.5, 7.6, -10); m.pose(shL=(26, -8), elL=66, shR=(26, -8), elR=66, head=(ss(18.3, 18.7, t)*9, 0, 0)); m.expr(mouth='smile' if t < 18.35 else 'flat', brow=.6*(t > 18.35))
    return up, []
@shot('04a', 19, 21.9, zoom=(1.0, 1.08), at=(.5, .42), spp=8)
def _(cam):
    R, h, hs, pad, m = bed_scene(); h.hide(); [setattr(o, 'hide_render', True) for o in hs+meshes(pad)]; cam.set((2.4, -.8, 4.7), (3.35, 7.5, 4.05), 28, (3.3, 6.7, 4.4), 4); t1 = word('faded')
    def up(t):
        m.at(3.5, 7.4, 4); u = ss(19.05, 19.5, t); f = lerp(1, .22, ss(t1, t1+.8, t)); m.fade(f, ['handR']); w = ss(t1+.6, t1+.9, t)
        m.pose(shR=(20, 0), elR=30, shL=(10, 2), elL=16, head=(13*u, 0, -13*u), torso=(0, 0, 0)); m.reach('R', (2.75+.03*bob(t, .5), 6.0, lerp(3.2, 4.0, u)), (-.9, .1, -1), (-18, 0, 20*bob(t, .8)*w)); m.expr(gaze=(-.55*u, -.8*u), mouth='flat' if t < t1+.4 else 'wobble', brow=.3+.7*ss(t1, t1+.4, t), blink=blink(t, .6), eyes='wide' if t1+.35 < t < t1+.95 else 'normal')
    return up, [m]
@shot('04b', 21.9, 26, zoom=(1.0, 1.10), at=(.5, .38), spp=8)
def _(cam):
    R, h, hs, pad, m = bed_scene(); h.hide(); [setattr(o, 'hide_render', True) for o in hs+meshes(pad)]; cam.set((3.0, -.4, 4.9), (3.45, 7.5, 4.25), 32, (3.4, 6.8, 4.6), 4); a = word('Its', 23)
    def up(t):
        m.at(3.5, 7.4, 4); m.fade(.22, ['handR']); b = ease(22.15, 22.9, t); m.pose(shR=(20, 0), elR=30, shL=(12*(1-b), 2), elL=16, torso=(0, 0, 9*b), head=(lerp(13, -2, b)+7*ss(25.0, 25.6, t), 6*ss(a-.3, a, t), lerp(-13, 0, b)))
        P0, P1, P2 = Vector((2.75, 6.0, 4.0)), Vector((1.35, 6.9, 3.2)), Vector((2.75, 8.45, 2.75)); T = P0*(1-b)**2+P1*2*b*(1-b)+P2*b*b; m.reach('R', T, (-1, .4*b, -.6), (0, 0, 0)); k = t > a-.35
        m.expr(gaze=(-.5*(1-b), -.8*(1-b)) if t < 25.0 else (0, -.6), eyes='happy' if a-.2 < t < 24.9 else 'normal', mouth='smile' if k and t < 25.05 else ('wobble' if not k else 'softsmile'), mo=talk(t, a, 24.8)*.8, brow=1., blush=.5, blink=blink(t, 1.6))
    return up, [m]

# ---------- 5: montage ----------
@shot('05a', 26, 28, zoom=(1.0, 1.08), at=(.45, .42), full=True, spp=5)
def _(cam):
    L = Living(); m = mom().at(-1.9, 1.7, 0); m.fade(.72); cam.set((-.6, -7.8, 4.5), (-1.15, 2, 3.65), 24, (-1.9, 1.4, 4.3), 5)
    e = empty('pop', None); st = [mat('pw', '#fbf6e8', .6), mat('pr', '#d3342f', .6)]
    for i in range(14): a = i*2*math.pi/14; B((.21, .05, .8), (math.cos(a)*.46, math.sin(a)*.46, 0), st[i % 2], 0, (0, 0, math.degrees(a)+90), parent=e)
    r = random.Random(3); [ball(.12, e, (r.uniform(-.36, .36), r.uniform(-.36, .36), .42+r.uniform(0, .16)), mat('corn', '#ffe9a8', .7), jitter=.05, sub=2) for _ in range(34)]
    def up(t):
        L.flicker(t); m.sit(2.02, torso=(-3, 0, 0), head=(0, 5, 14*ss(26.3, 26.6, t)), shL=(20, 20), elL=20); e.location = (-2.25, -.25, 3.05); m.reach('R', (-3.0, .0, 2.95), (-1, .4, -.5)); p = abs(math.sin((t-26.2)*7)) if t > 26.4 else 0; m.reach('L', (.15, 1.0, 2.75+.4*p), (.9, .5, -.3)); m.expr(mouth='grin', gaze=(.4, 0), brow=.2, browy=.5, blink=blink(t, 1))
    return up, []
def busy(cam, R, h, pad, m, k):
    if k == 0: cam.set((-1.6, -5.6, 4.7), (.35, 0, 4.2), 32, (0, -.6, 4.3), 3)
    if k == 1: cam.set((1.7, -4.9, 4.4), (-.2, 0, 4.25), 32, (0, -.6, 4.3), 3)
    if k == 2: cam.set((-.5, -7.0, 4.8), (-.25, 0, 4.0), 27, (0, -.8, 4.3), 3)
@shot('05b', 28, 29, zoom=(1.0, 1.10), at=(.45, .4), full=True, spp=5)
def _(cam):
    R, h, hs, pad, m = bed_scene(False); busy(cam, R, h, pad, m, 0); 
    def up(t): R.flicker(t); gamer(h, pad, t, 5); h.expr(mo=talk(t, 28, 29), gaze=(-.4, -.1), eyes='half', brow=-.5)
    return up, []
@shot('05c', 29, 30, spp=10, zoom=(1.0, 1.08), at=(.5, .42), step=1)
def _(cam):
    Street(); m = mom().at(8.0, 5, -8); T = m.j['torso']; sc = mat('scarf', '#e2a24a', .95, bump=(np_image('knit', tex_knit(), True), 1.1, .8), ghost=True); m.add('acc', tube([(math.cos(a)*.62, math.sin(a)*.60, 2.06) for a in np.linspace(0, 6.283, 36, False)], .19, 12, T, m=sc, cyclic=True), box((.42, .16, 1.15), .06, 3, parent=T, loc=(.42, -.62, 1.45), m=sc)); m.fade(.6); cam.set((7.9, -5.2, 3.7), (7.75, 5, 3.6), 26, (8, 4.6, 4), 5)
    def up(t): m.pose(shR=(18, 128), elR=26+bob(t, 2.6, 24), shL=(8, 4), torso=(0, bob(t, 1.3, 2), 0), head=(0, 6+bob(t, 1.3, 3), 0)); m.expr(eyes='happy', mouth='grin', browy=.5)
    return up, [m]
@shot('05d', 30, 31, zoom=(1.0, 1.10), at=(.5, .4), full=True, spp=5)
def _(cam):
    R, h, hs, pad, m = bed_scene(False); busy(cam, R, h, pad, m, 1)
    def up(t): R.flicker(t, 230); gamer(h, pad, t, 6); h.expr(mo=talk(t, 30, 31), gaze=(-.6, -.1), eyes='half', brow=-.8)
    return up, []
def bday(cam):
    K = Kitchen(True); m = mom().at(.5, 2.75, 0); party_hat(m); cam.set((.9, -8.6, 5.7), (.48, 1.6, 4.25), 27, (.5, 1.6, 4.3), 5); return K, m
@shot('05e', 31, 32.7, zoom=(1.0, 1.08), at=(.5, .42))
def _(cam):
    K, m = bday(cam); m.fade(.42)
    def up(t):
        c = abs(math.sin((t-31)*6.5)); m.sit(1.75, hz=2.75, head=(2, bob(t, 1.1, 5), 0), torso=(3, 0, 0)); [m.reach(s, (.5+q*(.42+.42*c), 1.25, 4.35), (q, .2, -.5)) for s, q in (('L', 1), ('R', -1))]; m.expr(mouth='grin', eyes='happy' if t > 31.9 else 'normal', browy=.5)
        for i, f in enumerate(K.flames): k = 1+.16*math.sin(t*17+i*2); f.scale = (1, 1, k); f.rotation_euler = (0, .15*math.sin(t*9+i), 0)
    return up, [m]+K.flames
@shot('05f', 32.7, 34.8, zoom=(1.0, 1.08), at=(.5, .4), full=True, spp=5)
def _(cam):
    R, h, hs, pad, m = bed_scene(False); busy(cam, R, h, pad, m, 2); a = word('Five')
    def up(t):
        R.flicker(t); u = ss(a-.4, a-.12, t)-ss(34.3, 34.7, t); gamer(h, pad, t, 4, one=u > .02)
        if u > .02: h.reach('R', Vector((-.72, -1.35, 3.0)).lerp(Vector((-1.3, -2.0, 4.35)), u), (-1, .2, -.7), (20-95*u, 0, bob(t, 3, 6)*u))
        h.expr(mo=talk(t, a, 34.3), gaze=(-.3, -.1), eyes='half', brow=-.4)
    return up, []
@shot('05g', 34.8, 37, zoom=(1.0, 1.07), at=(.5, .42), spp=8)
def _(cam):
    K, m = bday(cam); m.fade(.2); [setattr(f, 'hide_render', True) for f in K.flames]; K.cpt.data.energy = 0; K.key.data.energy = 60; K.key.data.color = (.8, .75, .8); K.fill.data.energy = 110; K.fill.data.color = (.55, .65, 1); K.rim.data.energy = 260; K.bulb.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .4
    sk = mat('smoke', '#cfd3de', 1, emit=.25); st = []
    for i in range(5): a = i*2*math.pi/5+.3; st.append(tube([((.02+.10*q)*math.sin(q*6+i*2), 0, 1.35*q) for q in np.linspace(0, 1, 26)], .017, 6, None, (.5+math.cos(a)*.35, -.15+math.sin(a)*.35, K.TZ+1.44), sk))
    def up(t): m.sit(1.75, hz=2.6, torso=(4, 0, 0), head=(15, 0, 0), shL=(20, -6), elL=40, shR=(20, -6), elR=40); m.expr(mouth='sad', gaze=(0, -.8), brow=1, eyes='half'); [(setattr(o, 'rotation_euler', (0, .05*math.sin(t*2+i), t*.9+i)), setattr(o, 'scale', (1, 1, max(.02, (1-.75*ss(35.2, 37, t))*(1-.12*i))))) for i, o in enumerate(st)]
    return up, st

# ---------- 6/7: the hallway ----------
@shot('06a', 37, 40.6, zoom=(1.0, 1.12), at=(.55, .68), base=28, spp=10)
def _(cam):
    H = Hall(); plate((.9, .9, .05), 'stew', yaw=15); st = Steam((.9, .85, .35), .9, 1.7, .75); cam.set((1.2, -12.2, 4.3), (.45, 1, 3.4), 26, (.9, 1, 1), 6)
    return (lambda t: st.step(t)), [st]
@shot('06b', 40.6, 45, zoom=(1.0, 1.10), at=(.5, .66), base=28, spp=10)
def _(cam):
    H = Hall(); plate((.9, .7, .05), 'stew', yaw=15); st = Steam((.9, .65, .35), 1.0, 1.9, .85); cam.set((1.7, -5.2, 1.9), (.7, 1.2, 1.75), 25, (.9, .4, .3), 4)
    return (lambda t: st.step(t, .85*(1-ss(42.6, 44.6, t)))), [st]
NIGHTS = [('stew', '#ffe169'), ('pasta', '#a9e5bb'), ('pancake', '#ffb3c1'), ('sandwich', '#a9d6ff'), ('stew', '#ffe169')]
def dinners(n, spread=True):
    P = [(-1.35, 1.15, 12), (1.35, 1.0, -20), (-1.5, -1.15, 30), (1.2, -1.35, 5), (-.1, -3.5, -12)]
    for i in range(n): x, y, w = P[i]; plate((x, y, .05), NIGHTS[i][0], yaw=w); note(None, (x+.75, y-.72, .22), (14, 0, w*.4-8), .95, NIGHTS[i][1])
for _i in range(5):
    def _mk(i):
        a = [45, 45.75, 46.5, 47.2, 47.9, 48.6]
        @shot(f'07a{i}', a[i], a[i+1], zoom=(1.0+.02*i, 1.02+.02*i), at=(.5, .6), still=True, base=24)
        def _(cam):
            H = Hall(); dinners(i+1); cam.set((.3, -8.6, 7.4), (.05, .3, 1.0), 25, None); c = [('#ffd3a0', 330), ('#c7ccff', 230), ('#ffd9b0', 330), ('#aebcff', 190), ('#ffcf98', 300)][i]; H.ceil.data.color = srgb(c[0])[:3]; H.ceil.data.energy = c[1]
            return (lambda t: None), []
    _mk(_i)
@shot('07b', 48.6, 52, zoom=(1.0, 1.10), at=(.5, .45), still=True, base=32)
def _(cam):
    H = Hall(); plate((-.3, 1.6, .05), 'pasta', yaw=12); note(None, (.35, -.05, .30), (24, 0, -5), 1.7); cam.set((.35, -3.6, 3.9), (.2, -.2, .15), 28, (.35, -.1, .4), 4); H.fill.data.energy = 420
    return (lambda t: None), []
@shot('07c', 52, 54, zoom=(1.0, 1.10), at=(.5, .36), spp=8)
def _(cam):
    H = Hall(); H.door.rotation_euler = (0, 0, rad(82)); h = hero().at(.25, 3.7, 0); hs = headset(h)
    for o in hs: o.hide_render = True
    dinners(5); cam.set((.4, -5.6, 1.6), (.2, 3, 3.3), 25, (.25, 3.2, 4.4), 4)
    def up(t): u = ss(52.2, 52.6, t); h.pose(shL=(6, 2), shR=(6, 2), elL=12, elR=12, head=(16*u, 0, 6*bob(t, .35)), torso=(3*u, 0, 0)); h.expr(gaze=(.3*bob(t, .35), -.9*u), brow=1*ss(52.5, 53, t), mouth='flat' if t < 52.9 else 'wobble', eyes='wide' if 52.6 < t < 53.3 else 'normal', blink=blink(t, .9))
    return up, [h]

# ---------- 8: the kitchen ----------
@shot('08a', 54, 56.3, step=1, full=True, zoom=(1, 1), spp=5)
def _(cam):
    H = Hall(); h = hero(); H.door.rotation_euler = (0, 0, rad(82))
    def up(t):
        x = -6.5+(t-54)*6.3; h.at(x, -.3, 78); h.walk((t-54)*1.95, 1.55, 14, .72, elL=74, elR=74); h.expr(mouth='flat', mo=.45, brow=.9, eyes='wide'); cam.set((x+3.6, -7.6, 3.4), (x+.7, .2, 3.0), 25, (x, -.4, 3.6), 5, roll=bob(t, 1.95, .5))
    return up, []
@shot('08b', 56.3, 58.3, step=1, zoom=(1.0, 1.08), at=(.5, .4))
def _(cam):
    K = Kitchen(); h = hero(); K.hall.data.energy = 420; K.fill.location = (1, -5, 8); look(K.fill, (5.5, 6, 3.5)); K.fill.data.energy = 520; cam.set((3.2, -2.6, 4.7), (5.3, 6.5, 3.9), 27, (5.5, 5.4, 4.2), 5)
    def up(t):
        u = clamp((t-56.3)/.75); y = lerp(10.2, 5.7, 1-(1-u)**1.8); h.at(5.55, y, -14); st = ss(56.95, 57.15, t); br = bob(t, 1.5, 1)*st
        h.run((t-56.3)*2) if st < .5 else h.pose(shL=(10-4*br, 5), shR=(10-4*br, 5), elL=24, elR=24, torso=(8*(1-ss(57.1, 57.6, t))+1.6*br, 0, 0), head=(-4+2*br, 0, -8*ss(57.4, 57.7, t))); h.expr(mo=.4+.25*br if t < 57.6 else 0, mouth='flat', brow=1, eyes='wide' if t < 57.8 else 'normal', gaze=(-.5*st, -.3*st), blink=blink(t, .3))
    return up, [h]
@shot('08c', 58.3, 60.7, zoom=(1.0, 1.10), at=(.45, .58), base=28, spp=10, pad=.01)
def _(cam):
    K = Kitchen(); cam.set((2.6, -7.6, 6.6), (-.45, .7, 3.0), 27, (-.4, .5, 3), 7)
    return (lambda t: (K.st1.step(t), K.st2.step(t+5))), [K.st1, K.st2]
@shot('08d', 60.7, 63, zoom=(1.0, 1.12), at=(.5, .42), base=28, spp=10, pad=.01)
def _(cam):
    K = Kitchen(); cam.set((.1, -4.9, 4.5), (.45, 2.4, 3.25), 26, (.5, 3.0, 3.3), 4)
    return (lambda t: K.st2.step(t+5)), [K.st2]
@shot('09a', 63, 66, zoom=(1.0, 1.05), at=(.5, .5))
def _(cam):
    K = Kitchen(); h = hero(); cam.set((.6, -9.6, 5.3), (-1.75, .5, 3.75), 25, (-2.8, .2, 4), 7)
    K.hchair.rotation_euler = (0, 0, rad(76))
    def up(t):
        u = ease(63.35, 64.35, t); hz = lerp(2.75, 2.28, u); h.at(lerp(-4.6, -3.75, u), -.1, 76); lean = 20*math.sin(math.pi*u); h.pose(hz=lerp(2.9, 2.2, u), hpL=88*u+20*(1-u), hpR=88*u+20*(1-u), knL=88*u+20*(1-u), knR=88*u+20*(1-u), torso=(lean+3, 0, 0), head=(-lean*.4+7*ss(64.4, 64.9, t), 0, 12*ss(64.6, 65.2, t)), shL=(18, 0), shR=(18, 0), elL=30, elR=30)
        [h.reach(s, (-2.55, q, 2.78+.36), (sx, .4, -.5), w=ss(63.6, 64.4, t), flat=90 if t > 64.2 else None) for s, q, sx in (('L', .95, 1), ('R', -1.0, -1))]; h.expr(mouth='flat', brow=.9, gaze=(.6*ss(64.6, 65.2, t), -.3), blink=blink(t, 1.4)); K.st1.step(t); K.st2.step(t+5)
    return up, [h, K.st1, K.st2]
@shot('09b', 66, 67.9, zoom=(1.0, 1.06), at=(.5, .5), spp=8)
def _(cam):
    K = Kitchen(); h = hero().at(-3.75, -.1, 90); [setattr(o, 'hide_render', True) for o in meshes(K.p1, K.st1, K.f1)+h.objs(['head', 'hair'])+K.glasses]
    e = empty('ph', None); im = Image.new('RGB', (540, 1080), '#2b3a78'); d = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype(FONT_HAND, s)
    for y in range(1080): d.line([(0, y), (540, y)], fill=(int(60+y*.10), int(60+y*.03), int(150-y*.03)))
    d.text((270, 170), '7:42', font=F(170), fill='#ffffff', anchor='mm')
    for i, (a, b, c) in enumerate((('GAME ON!', '3 friends online', '#7ac74f'), ('Squad', 'u coming??', '#5aa9e6'), ('Daily quest', 'ends in 5 min', '#f2c14e'))): y = 330+i*190; d.rounded_rectangle([30, y, 510, y+165], 34, fill='#f4f1fa'); d.rounded_rectangle([54, y+38, 144, y+128], 22, fill=c); d.text((170, y+52), a, font=F(60), fill='#23242c', anchor='lm'); d.text((170, y+116), b, font=F(50), fill='#6a6a78', anchor='lm')
    B((.95, 1.75, .12), (0, 0, 0), mat('phone', '#1c1d24', .3, coat=.5), .06, parent=e); sm = mat('lock', '#ffffff', .2, img=pil_image('lock', im), box=False, emit=1.0); plane(.85, 1.64, e, (0, 0, .066), (0, 0, 0), sm); em = sm.node_tree.nodes['Principled BSDF']; imn = [n for n in sm.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; cam.set((-3.5, -.3, 6.7), (-1.55, -.12, 2.95), 27, (-1.8, -.1, 3.1), 5, roll=2)
    off = pil_image('lockoff', Image.new('RGB', (8, 8), '#0b0c12'))
    def up(t):
        on = t < 67.0; em.inputs['Emission Strength'].default_value = 1.0 if on else 0.; imn.image = _img['lock'] if on else off; u = ease(67.25, 67.75, t); e.location = (lerp(-1.75, -1.35, u), -.1, lerp(3.35, 2.86, u)); e.rotation_euler = (rad(0), rad(lerp(-16, 0, u)), rad(-90)); h.sit(1.75, torso=(10, 0, 0), head=(20, 0, 0)); pr = ss(66.75, 66.95, t)-ss(67.05, 67.2, t)
        h.reach('L', (lerp(-2.15, -2.0, u), .72-.10*pr, lerp(3.32, 3.05, u)), (1, .4, -.3), (-30, 0, 0)); h.reach('R', (-2.35, -1.0, 3.1), (-1, .4, -.5), (-30, 0, 0))
    return up, [h, e]
@shot('09c', 67.9, 73, zoom=(1.0, 1.14), at=(.5, .36), spp=8)
def _(cam):
    K = Kitchen(); h = hero().at(-3.75, -.1, 90); cam.set((1.5, 3.0, 4.7), (-3.4, .1, 4.0), 27, (-3.3, .2, 4.4), 4); a = word('Mom', 68); K.fill.location = (4, 3, 8); look(K.fill, (-3.7, 0, 4)); K.fill.data.energy = 170; K.key.data.energy = 250; [setattr(o, 'hide_render', True) for o in K.glasses]
    def up(t):
        q = ss(68.0, 68.4, t); g = ss(71.0, 71.6, t); h.sit(1.75, torso=(5, 0, 10), head=(lerp(14, 1, q)+9*g, 3*bob(t, .3), 18)); [h.reach(s, (-2.35, y, 3.14), (sx, .4, -.5), flat=90+sx*-12) for s, y, sx in (('L', 1.15, 1), ('R', -.9, -1))]
        h.expr(mo=talk(t, a, 71.3)*.8, mouth='wobble', gaze=(.1, lerp(-.8, .1, q)-.7*g), brow=1, tears=ss(69.6, 72.6, t), blink=blink(t, .55, 2.3), blush=.3); K.st2.step(t+5)
    return up, [h, K.st2]
@shot('10', 73, 79, zoom=(1.0, 1.05), at=(.5, .5), full=True, spp=7)
def _(cam):
    K = Kitchen(); h = hero().at(-3.75, -.1, 90); f = K.f2; f.rotation_mode = 'YXZ'; K.fill.location = (7, -5, 8); look(K.fill, (-2, 0, 3.5)); K.fill.data.energy = 230; K.key.data.energy = 270; [setattr(o, 'hide_render', True) for o in K.glasses]
    def up(t):
        q = ss(75.3, 76.0, t); h.sit(1.75, torso=(5, 0, 4), head=(3+6*ss(76.3, 76.7, t)-1*bob(t, .3), 0, lerp(16, 4, ss(73.9, 74.4, t)))); [h.reach(s, (-2.35, y, 3.14), (sx, .4, -.5), flat=90+sx*-12) for s, y, sx in (('L', 1.15, 1), ('R', -.9, -1))]
        L = ease(75.7, 77.0, t); f.location = (1.85-.1*L, .85-.05*L, K.TZ+.04+1.25*L+.02*bob(t, .4)*L); f.rotation_euler = (rad(-42*L+2*bob(t, .5)*L), rad(-72*L), rad(180-12*L)); w = t > 76.45
        h.expr(eyes='wide' if w and t < 78.0 else 'normal', gaze=(lerp(.7, .2, ss(73.9, 74.4, t)), -.25), brow=1, tears=.45+.5*ss(77.6, 78.8, t), mouth='wobble' if t < 77.9 else 'softsmile', mo=.35*ss(76.5, 76.7, t)*(1-ss(77.6, 77.9, t)), blink=blink(t, .2)); K.st1.step(t); K.st2.step(t+5)
        cam.set((7.6, -.2, 4.6), (-1.4, .42, 3.6), 30, Vector((-3.4, 0, 4.2)).lerp(Vector((1.75, .8, 3.8)), q), 4)
    return up, []
@shot('11a', 79, 84.2, zoom=(1.42, 1.0), at=(.36, .52), res=1.3, spp=6)
def _(cam):
    K = Kitchen(); h = hero().at(-3.75, -.1, 62); K.hchair.rotation_euler = (0, 0, rad(62)); cam.set((1.0, -14.6, 6.4), (-.75, .8, 3.7), 26, (-1.5, .4, 3.6), 9); f1, f2 = K.f1, K.f2; bite = ball(.12, f1, (0, -.62, .08), mat('fdmeat', '#8a4a2a', .45, coat=.5), jitter=.03, sub=3)
    def up(t):
        c = ((t-79.2)/2.3) % 1; u = ss(.12, .42, c)-ss(.60, .92, c); ch = .5+.5*math.sin(t*15) if c > .5 else 0; h.sit(1.75, torso=(5+3*u, 0, 3), head=(5+3*u, 0, 8*ss(.6, .75, c)-8*ss(.95, 1, c))); h.reach('L', (-2.5, 1.2, 3.14), (1, .4, -.5), flat=80)
        T = Vector((-2.35, -.95, 3.55)).lerp(Vector((-2.55, -.85, 4.05)), u); h.reach('R', T, (-1, .4, -.5), (-35, 0, 0)); tip = Vector((-1.75, -.25, 3.05)).lerp(Vector((-3.02, -.12, 4.25)), u); d = (T-tip).normalized(); f1.location = T-d*.15; f1.rotation_mode = 'QUATERNION'; f1.rotation_quaternion = d.to_track_quat('Y', 'Z'); f1.scale = (1, (T-tip).length/.85, 1); bite.hide_render = not (.1 < c < .44)
        h.expr(mo=.7 if .36 < c < .46 else .25*ch*(c > .5), mouth='softsmile', tears=.8, brow=.7, gaze=(.7, -.2) if c > .5 else (0, -.5), eyes='happy' if .62 < c < .95 else 'normal')
        v = .5+.5*math.sin((t-79)*1.25-1.2); f2.location = (1.73, .9+.35*v, K.TZ+.55+.95*v); f2.rotation_euler = (rad(-24+20*v), rad(8), rad(152+30*v)); K.st1.step(t); K.st2.step(t+5)
    return up, [h, f1, f2, K.st1, K.st2]
@shot('11b', 84.2, 88.6, zoom=(1.0, 1.08), at=(.5, .55), spp=10, base=28)
def _(cam):
    K = Kitchen(); h = hero().at(-3.75, -.1, 90); m = mom().at(.45, 2.55, -6); m.fade(0); cam.set((2.3, -3.3, 7.0), (-1.0, 1.05, 2.85), 28, (-.9, .8, 3.0), 5); [setattr(o, 'hide_render', True) for o in K.glasses]; [setattr(o, 'hide_render', True) for o in meshes(K.f2)]; K.p1.location = (-1.95, -.95, K.TZ); K.st1.o.location.y = -1.0; K.st1.o.location.x = -1.95; K.f1.location = (-.7, -1.3, K.TZ+.04); K.p2.location = (.75, -.75, K.TZ); K.st2.o.hide_render = True; K.st1.o.hide_render = True
    def up(t):
        h.sit(1.75, torso=(8, 0, 6), head=(6, 0, 16)); sq = ss(87.0, 87.5, t); h.reach('L', (-1.5, .62, 3.05), (.1, .3, -1), flat=84); h.reach('R', (-2.4, -1.5, 3.1), (-1, .4, -.5)); m.sit(1.75, torso=(8, 0, 0)); m.reach('R', (-.62-.16*sq, .98-.08*sq, 3.05), (-.15, .3, -1), flat=-14); m.fade(0); u = ease(85.0, 87.4, t); m.fade(.97*u, ['handR']); m.fade(.62*u, ['foreR']); m.fade(.30*u, ['armR']); K.st1.step(t); K.st2.step(t+5)
        h.expr(mouth='softsmile', tears=.8)
    return up, [h, m]
