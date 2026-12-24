"""Sets and props. Units are studs (a character is ~5.3 tall)."""
from chars import *
from chars import _img, _dark
B = lambda size, loc, m, bev=.05, rot=(0, 0, 0), parent=None, **k: box(size, bev, 2 if bev else 1, parent=parent, loc=loc, rot=tuple(rad(a) for a in rot), m=m, **k)

# ---------- props ----------
def text_img(name, w, h, bg, items, lines=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    if lines:
        for y in range(lines, h, lines): d.line([(0, y), (w, y)], fill='#e6d27a', width=2)
    for (x, y, s, c, t) in items: d.text((x, y), t, font=ImageFont.truetype(FONT_HAND, s), fill=c, anchor='mm')
    return pil_image(name, im), d
def note(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=.8, color='#ffe169', heart=True):
    nm = 'note'+color
    if nm not in _img:
        im = Image.new('RGB', (768, 768), color); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT_HAND, 178)
        for i, t in enumerate(('Eat when', 'you have', 'time')): d.text((384 if i < 2 else 320, 165+i*185), t, font=f, fill='#33406b', anchor='mm', stroke_width=3, stroke_fill='#33406b')
        x, y, r = 555, 545, 40; d.ellipse([x-2*r, y-r, x, y+r], fill='#d8434e'); d.ellipse([x, y-r, x+2*r, y+r], fill='#d8434e'); d.polygon([(x-2*r+7, y+18), (x+2*r-7, y+18), (x, y+2.6*r)], fill='#d8434e')
        pil_image(nm, im)
    m = mat('m'+nm, '#ffffff', .8, img=_img[nm], box=False)
    return plane(size, size, parent, loc, tuple(rad(a) for a in rot), m, 'note', curl=.22, nx=8)
def fork(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), s=1.):
    e = empty('fork', parent, loc, tuple(rad(a) for a in rot)); e.scale = (s,)*3; m = mat('steel', '#d5d8de', .22, metal=1, spec=.6)
    B((.13, 1.0, .05), (0, .45, 0), m, .024, parent=e); B((.07, .3, .05), (0, -.12, .01), m, .02, parent=e); B((.30, .20, .05), (0, -.32, .02), m, .022, parent=e)
    for x in (-.115, -.038, .038, .115): B((.045, .34, .04), (x, -.55, .035), m, .015, (-4, 0, 0), parent=e)
    return e
def plate(loc=(0, 0, 0), food='stew', parent=None, yaw=0, s=1., rim='#3f7fa6'):
    e = empty('plate', parent, loc, (0, 0, rad(yaw))); e.scale = (s,)*3; w = mat('china', '#f6f2e8', .25, coat=.4)
    lathe([(0, .04), (.55, .04), (.68, .09), (.98, .17), (1.0, .20), (.97, .205), (.66, .125), (.54, .085), (0, .085)], 48, e, m=w); tube([(.86*math.cos(a), .86*math.sin(a), .182) for a in np.linspace(0, 6.283, 48, False)], .018, 6, e, m=mat('rim'+rim, rim, .35), cyclic=True)
    r = random.Random(hash(food) % 97); M = lambda n, c, ro=.5, **k: mat('fd'+n, c, ro, **k)
    def rb(rad_): a, q = r.uniform(0, 6.28), rad_*math.sqrt(r.random()); return q*math.cos(a), q*math.sin(a)
    if food == 'stew':
        ball(.36, e, (-.24, .16, .18), M('mash', '#f6e3a8', .7), (1, 1, .62), jitter=.13); B((.13, .13, .09), (-.24, .16, .42), M('butter', '#ffd34d', .35), .03, (0, 8, 20), parent=e)
        for x, y, z in ((.22, .24, .23), (.42, -.02, .22), (.14, -.10, .24), (.32, .1, .44)): ball(.19, e, (x, y, z), M('meat', '#8a4a2a', .45, coat=.5), jitter=.05)
        for i in range(26): x, y = rb(.24); ball(.055, e, (-.2+x, -.36+y*.6, .13+r.random()*.07), M('pea', '#6cb33f', .4), sub=2)
        for i in range(6): B((.10, .22, .09), (.18+i*.06, -.42+r.uniform(-.05, .05), .15), M('car', '#f28a2e', .45), .03, (0, 0, r.uniform(-50, 50)), parent=e)
    elif food == 'pasta':
        for i in range(34):
            a = r.uniform(0, 6.28); q = r.uniform(.12, .5); tube([(q*math.cos(a+t)*(1+.15*math.sin(3*t+i)), q*math.sin(a+t), .13+.30*(1-q)*1.1+.05*math.sin(t*2+i)) for t in np.linspace(0, 3.6, 14)], .032, 6, e, m=M('pasta', '#f3cf7a', .5))
        ball(.3, e, (0, 0, .42), M('sauce', '#c8371f', .35, coat=.5), (1, 1, .42), jitter=.14)
        for x, y in ((.1, .1), (-.14, -.03), (.06, -.15)): ball(.13, e, (x, y, .56), M('meat', '#8a4a2a', .45, coat=.5), jitter=.04)
        for a in (20, 140): ball(.12, e, (-.02, .02, .69), M('basil', '#3f9142', .5), (1, .45, .15), rot=(0, 0, rad(a)))
    elif food == 'pancake':
        for i in range(4): cyl(.5, .5, .1, 36, .04, e, (r.uniform(-.03, .03), r.uniform(-.03, .03), .14+i*.105), m=M('pan', '#d99a4a', .6))
        ball(.4, e, (0, 0, .52), M('syrup', '#8a3f12', .1, coat=1), (1, 1, .12), jitter=.1); B((.17, .17, .1), (0, 0, .61), M('butter', '#ffd34d', .35), .03, (0, 0, 25), parent=e)
        for x, y in ((.6, .3), (.66, .1), (-.62, .2)): ball(.12, e, (x, y, .24), M('berry', '#d62f3d', .3, coat=.6))
    elif food == 'sandwich':
        for z, sz, mm in ((.16, .13, M('bread', '#dfa45c', .75)), (.26, .07, M('let', '#7fbf4d', .5)), (.33, .07, M('tom', '#dc3e2e', .35)), (.40, .06, M('chz', '#ffc83d', .45)), (.50, .15, M('bread', '#dfa45c', .75))): B((.82, .72, sz), (-.08, .08, z), mm, .05, (0, 0, 14), parent=e)
        for i in range(7): B((.09, .42, .09), (.25+r.uniform(-.25, .3), -.50+r.uniform(-.06, .08), .19+r.random()*.09), M('fry', '#f7c948', .6), .02, (0, r.uniform(-8, 8), r.uniform(40, 130)), parent=e)
    return e
def phone(parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scr='#9fd0ff', on=2.2):
    e = empty('phone', parent, loc, tuple(rad(a) for a in rot)); B((.62, .09, 1.18), (0, 0, 0), mat('phone', '#1c1d24', .3, coat=.5), .05, parent=e)
    e2 = B((.54, .01, 1.08), (0, -.046, 0), mat('screen', scr, .3, emit=on), .0, parent=e); return e, e2
def controller(parent=None):
    e = empty('pad', parent); w = mat('pad', '#eceff4', .4); k = mat('padk', '#30323c', .4)
    B((1.0, .55, .24), (0, 0, 0), w, .1, parent=e); [B((.32, .72, .26), (sx*.45, -.14, -.02), w, .12, (0, 0, sx*14), parent=e) for sx in (-1, 1)]
    [cyl(.09, .09, .14, 16, .02, e, (sx*.18, -.08, .14), m=k) for sx in (-1, 1)]
    for i, c in enumerate(('#e8534f', '#4fb36a', '#4a8ee8', '#f2c14e')): cyl(.045, .045, .06, 12, .01, e, (.40+.08*math.cos(i*math.pi/2), .08+.08*math.sin(i*math.pi/2), .13), m=mat('btn'+c, c, .4))
    return e
def headset(c):
    H = c.j['headc']; k = mat('hs', '#23242c', .4); a = mat('hsa', '#39d0c8', .4, emit=1.5); o = []
    o.append(tube([(.74*math.cos(t), .05, .02+.90*math.sin(t)) for t in np.linspace(0, math.pi, 24)], .075, 10, H, m=k))
    for sx in (-1, 1): o += [cyl(.27, .27, .2, 28, .06, H, (sx*.73, .05, -.02), (0, rad(90), 0), m=k), cyl(.15, .15, .03, 24, 0, H, (sx*.84, .05, -.02), (0, rad(90), 0), m=a)]
    o.append(tube([(.7, -.1, -.12), (.62, -.5, -.36), (.36, -.72, -.42)], .028, 8, H, m=k)); o.append(ball(.06, H, (.34, -.73, -.42), k, sub=2)); return o
class Steam:
    """soft wisps; call step(t)"""
    def __init__(s, loc, w=.9, h=1.7, amt=.5, cam=None):
        m = s.m = D.materials.new('steam'); t = NT(m); tc = t.n('ShaderNodeTexCoord'); mp = s.mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3.2, 1.5, 1); t.l(tc.outputs['UV'], mp.inputs[0])
        nz = t.n('ShaderNodeTexNoise', in_Scale=1., in_Detail=2., in_Distortion=1.2); t.l(mp.outputs[0], nz.inputs['Vector']); sp = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['UV'], sp.inputs[0])
        u, v = sp.outputs[0], sp.outputs[1]; mu = t.math; ed = mu('MULTIPLY', mu('MULTIPLY', u, mu('SUBTRACT', 1., u)), 4.); vv = mu('MULTIPLY', mu('MULTIPLY', v, mu('POWER', mu('SUBTRACT', 1., v), 1.3)), 4.)
        r = t.n('ShaderNodeMapRange'); t.l(nz.outputs[0], r.inputs[0]); r.inputs[1].default_value = .48; r.inputs[2].default_value = .75; s.a = t.math('MULTIPLY', mu('MULTIPLY', mu('MULTIPLY', r.outputs[0], mu('POWER', ed, 1.6)), vv), amt); s.amt = s.a.node
        em = t.n('ShaderNodeEmission', in_Color=srgb('#fff3e2'), in_Strength=.8); tr = t.n('ShaderNodeBsdfTransparent'); ms = t.n('ShaderNodeMixShader'); t.l(s.a, ms.inputs[0]); t.l(tr.outputs[0], ms.inputs[1]); t.l(em.outputs[0], ms.inputs[2]); t.l(ms.outputs[0], t.n('ShaderNodeOutputMaterial').inputs[0])
        s.o = plane(w, h, None, (loc[0], loc[1], loc[2]+h/2), (rad(90), 0, 0), m, 'steam', nx=1); s.o.visible_shadow = False; s.o.visible_diffuse = False; s.o.visible_glossy = False
    def step(s, t, amt=None):
        s.mp.inputs['Location'].default_value = (t*.10, -t*.55, 0)
        if amt is not None: s.amt.inputs[1].default_value = amt
def chair(loc, yaw, color='#b5743a'):
    e = empty('chair', None, loc, (0, 0, rad(yaw))); m = mat('chair', color, .5, noisecol=.12)
    B((2.3, 2.1, .2), (0, 0, 1.55), m, .07, parent=e); cu = mat('cush', '#c65a4a', .85, bump=('noise', 18, .15)); B((2.0, 1.8, .16), (0, 0, 1.70), cu, .07, parent=e)
    for x in (-1, 1):
        for y in (-.88, .88): B((.2, .2, 1.5), (x*.98, y, .75), m, .04, parent=e)
        B((.22, .2, 2.6), (x*.98, .92, 2.8), m, .05, (-4, 0, 0), parent=e)
    for z in (2.4, 3.05, 3.75): B((2.0, .13, .42 if z > 3.5 else .26), (0, .92+(z-2.4)*.07, z), m, .05, (-4, 0, 0), parent=e)
    return e
def picture(loc, w, h, cols, rot=(0, 0, 0), kind=0, frame='#5b3a26'):
    e = empty('pic', None, loc, tuple(rad(a) for a in rot)); nm = f'pic{cols}{kind}'
    if nm not in _img:
        im = Image.new('RGB', (256, int(256*h/w)), cols[0]); d = ImageDraw.Draw(im); H = im.height
        if kind == 0: d.rectangle([0, H*.62, 256, H], fill=cols[1]); d.ellipse([170, 30, 225, 85], fill=cols[2]); d.polygon([(10, H*.62), (90, H*.25), (170, H*.62)], fill=cols[3])
        elif kind == 1:                       # family portrait: mom + kid blocks
            d.rectangle([58, H*.52, 128, H], fill='#2f8f86'); d.rectangle([68, H*.27, 118, H*.52], fill='#f0bf98'); d.rectangle([62, H*.2, 124, H*.33], fill='#7a3d22'); d.ellipse([78, H*.10, 108, H*.22], fill='#7a3d22')
            d.rectangle([134, H*.66, 192, H], fill='#d9542b'); d.rectangle([142, H*.44, 184, H*.66], fill='#f3c7a1'); d.rectangle([137, H*.38, 189, H*.49], fill='#5b341d')
            for cx, cy in ((93, H*.40), (163, H*.56)): [d.ellipse([cx+s*12-4, cy-5, cx+s*12+4, cy+5], fill='#17141c') for s in (-1, 1)]; d.arc([cx-10, cy+2, cx+10, cy+14], 10, 170, fill='#17141c', width=3)
        else:
            for i in range(9): d.polygon([(128, H*.5), (128+300*math.cos(i*.698), H*.5+300*math.sin(i*.698)), (128+300*math.cos(i*.698+.35), H*.5+300*math.sin(i*.698+.35))], fill=cols[1])
            d.ellipse([68, H*.5-60, 188, H*.5+60], fill=cols[2]); d.rectangle([100, H*.5-20, 118, H*.5+4], fill=cols[3]); d.rectangle([140, H*.5-20, 158, H*.5+4], fill=cols[3]); d.rectangle([96, H*.5+20, 162, H*.5+32], fill=cols[3])
        pil_image(nm, im)
    if frame: B((w+.22, .1, h+.22), (0, 0, 0), mat('fr'+frame, frame, .5), .04, parent=e)
    plane(w, h, e, (0, -.06, 0), (rad(90), 0, 0), mat('m'+nm, '#ffffff', .5, img=_img[nm], box=False)); return e
def door(loc, yaw=0, color='#8a5a36', w=3.5, h=7.2, sign=None, open_=0):
    e = empty('doorhinge', None, loc, (0, 0, rad(yaw+open_))); m = mat('door'+color, color, .5, bump=('noise', 5, .08)); B((w, .22, h), (w/2, 0, h/2), m, .03, parent=e)
    dk = mat('doorp'+color, color, .6)
    for z, hh in ((h*.27, h*.36), (h*.72, h*.40)):
        for x in (w*.29, w*.71): B((w*.30, .08, hh), (x, -.10, z), dk, .06, parent=e)
    b = mat('brass', '#d9a441', .25, metal=1); ball(.15, e, (w-.35, -.27, h*.47), b); cyl(.05, .05, .25, 12, parent=e, loc=(w-.35, -.15, h*.47), rot=(rad(90), 0, 0), m=b); return e
def frame_(loc, w, h, m, d=.5, t=.42):
    x, y, z = loc
    for sx in (-1, 1): B((t, d, h+t), (x+sx*(w/2+t/2), y, z+(h+t)/2), m, .05)
    B((w+2*t+.2, d+.1, t*1.1), (x, y, z+h+t/2), m, .05)
def window(loc, w, h, glow, strength, rot=(0, 0, 0), curtains=None, frame='#f1ece0', sill=True):
    e = empty('win', None, loc, tuple(rad(a) for a in rot)); f = mat('winf'+frame, frame, .5); plane(w, h, e, (0, .02, 0), (rad(90), 0, 0), mat(f'glow{glow}{strength}', glow, .3, emit=strength))
    for sx in (-1, 1): B((.18, .16, h+.2), (sx*w/2, 0, 0), f, .03, parent=e)
    for sz in (-1, 1): B((w+.3, .16, .18), (0, 0, sz*h/2), f, .03, parent=e)
    B((.1, .1, h), (0, -.02, 0), f, .02, parent=e); B((w, .1, .1), (0, -.02, h*.05), f, .02, parent=e)
    if sill: B((w+.6, .45, .14), (0, -.16, -h/2-.1), f, .03, parent=e)
    if curtains:
        c = mat('curt'+curtains, curtains, .9, bump=('noise', 10, .2))
        for sx in (-1, 1):
            for i in range(4): cyl(.17, .19, h+.7, 14, parent=e, loc=(sx*(w/2+.32-i*.27), -.28-.05*(i % 2), -.02), m=c)
        tube([(-w/2-.7, -.3, h/2+.4), (w/2+.7, -.3, h/2+.4)], .06, 8, e, m=mat('rod', '#5a4632', .4))
    return e
def room(w, d, h, wall, floor, ceil='#efe7da', wains=None, holes=(), base='#efe8da', wallbump=.08):
    """floor centred at origin, open at the front (-y). holes: doorways in the back wall [(x, w, h)]"""
    fl = mat('floor'+floor, floor, .42, img=np_image('pl'+floor, tex_planks(1024, 7, floor)), scale=.105, coat=.15); wm = mat('wall'+wall, wall, .9, img=np_image('wl'+wall, tex_plaster(wall)), scale=.18, bump=('noise', 6, wallbump)); bm_ = mat('base'+base, base, .5)
    B((w+2, d+12, .2), (0, 2, -.1), fl, 0); B((w+2, d, .2), (0, 0, h+.1), mat('ceil'+ceil, ceil, .9), 0)
    for sx in (-1, 1): B((.3, d, h), (sx*(w/2+.15), 0, h/2), wm, 0); B((.14, d, .55), (sx*(w/2-.05), 0, .27), bm_, .04); B((.2, d, .3), (sx*(w/2-.08), 0, h-.15), bm_, .06)
    xs = [-w/2]; y = d/2
    for x, ww, hh in sorted(holes): xs += [x-ww/2, x+ww/2]; B((ww, .3, h-hh), (x, y+.15, hh+(h-hh)/2), wm, 0)
    xs.append(w/2)
    for a, b in zip(xs[::2], xs[1::2]):
        if b-a < .01: continue
        B((b-a, .3, h), ((a+b)/2, y+.15, h/2), wm, 0); B((b-a, .14, .55), ((a+b)/2, y-.05, .27), bm_, .04)
        if wains: B((b-a, .1, 3.0), ((a+b)/2, y-.03, 1.5), mat('wains'+wains, wains, .6), 0); B((b-a, .2, .2), ((a+b)/2, y-.08, 3.05), bm_, .05); [B((.09, .16, 2.4), (x, y-.05, 1.75), bm_, .02) for x in np.arange(a+.6, b-.2, 1.2)]
    B((w, .2, .3), (0, y-.08, h-.15), bm_, .06)

# ---------- kitchen ----------
class Kitchen:
    TZ = 2.78
    def __init__(s, birthday=False, night=True):
        world('#7f86a0', .42); w, d, h = 17, 14, 9.6
        room(w, d, h, '#d9c08c', '#a8683a', '#f0e6d0', holes=[(5.6, 4.6, 7.4)], base='#f1e9d8'); fr = mat('winf#f1ece0', '#f1ece0', .5); frame_((5.6, 7, 0), 4.6, 7.4, fr)
        B((22, .3, 16), (6, 13, 7), mat('hallw', '#a9b7a2', .9), 0); picture((5.2, 12.8, 5.0), 1.8, 2.2, ('#cfe3ef', '#7fae6a', '#ffe28a', '#5e7fa0'), kind=1)
        ti = mat('tiles', '#ffffff', .3, img=np_image('tiles', tex_tiles(512, 5, '#e7ead9', '#cfe0d2')), scale=.35); B((8.6, .1, 2.4), (-3.4, 6.95, 4.35), ti, 0)
        cab = mat('cab', '#4f8a80', .55, bump=('noise', 4, .06)); cab2 = mat('cabd', '#5b9a8f', .5); top = mat('ctop', '#e9e0cf', .3, img=np_image('ct', tex_plaster('#e6dccb', amt=.06)), scale=.3); br = mat('brass', '#d9a441', .25, metal=1); wd = mat('shelf', '#9a6236', .5, noisecol=.12)
        B((8.6, 2.0, 3.0), (-3.4, 6.0, 1.5), cab, .03); B((8.8, 2.2, .22), (-3.4, 5.95, 3.1), top, .05)
        for i in range(4): x = -6.6+i*2.13; B((1.9, .12, 1.7), (x, 4.97, 1.15), cab2, .05); B((1.9, .12, .7), (x, 4.97, 2.5), cab2, .05); B((.5, .1, .1), (x, 4.86, 2.5), br, .03); B((.1, .1, .5), (x+.7, 4.86, 1.55), br, .03)
        window((-3.2, 6.85, 6.2), 3.4, 2.7, '#2c4a86' if night else '#cfe8ff', .55 if night else 3., curtains='#e2a24a'); s.moon = None
        for sx in (-6.9,): 
            for z in (5.7, 7.1): B((2.4, .8, .14), (sx, 6.5, z), wd, .03)
            for i, c in enumerate(('#d9694a', '#e9e0cf', '#5e8fb5')): cyl(.27, .27, .6+.12*i, 24, .05, None, (sx-.75+i*.72, 6.45, 6.08+.06*i), m=mat('jar'+c, c, .35)); lathe([(0, 0), (.42, .02), (.45, .06), (0, .07)], 28, None, (sx-.7+i*.7, 6.7, 7.62), (rad(78), 0, 0), mat('jar'+c, c, .35))
        B((2.7, 2.4, 7.0), (1.95, 5.8, 3.5), mat('fridge', '#e9e4d6', .35, coat=.4), .18); B((2.72, .06, .08), (1.95, 4.58, 4.5), mat('fgap', '#8d8a80', .6), 0); B((.12, .2, 1.5), (.95, 4.5, 5.5), br, .05); B((.12, .2, 1.8), (.95, 4.5, 3.2), br, .05)
        for x, z, c in ((1.8, 5.6, '#f28a8a'), (2.4, 6.0, '#8ac6f2'), (2.3, 5.0, '#ffe169')): B((.45, .03, .5), (x, 4.58, z), mat('mg'+c, c, .7), 0, (0, (x*37) % 14-7, 0))
        B((2.0, 1.7, .1), (-.55, 5.9, 3.25), mat('stove', '#2b2b30', .3), .03); cyl(.55, .5, .75, 32, .06, None, (-.8, 6.0, 3.7), m=mat('pot', '#c94f3d', .3, coat=.5)); cyl(.57, .57, .08, 32, .03, None, (-.8, 6.0, 4.1), m=mat('pot', '#c94f3d', .3)); ball(.1, None, (-.8, 6, 4.2), br, sub=3)
        cl = (2.0, 6.9, 8.1); cyl(.72, .72, .16, 40, .04, None, cl, (rad(90), 0, 0), m=mat('clkf', '#8f5a30', .5)); cyl(.62, .62, .17, 40, 0, None, (cl[0], cl[1]-.02, cl[2]), (rad(90), 0, 0), m=mat('clkw', '#fbf6e8', .5)); k = mat('phone', '#1c1d24', .3)
        B((.07, .03, .42), (cl[0], cl[1]-.13, cl[2]+.2), k, 0); B((.05, .03, .5), (cl[0]+.2, cl[1]-.13, cl[2]+.12), k, 0, (0, 60, 0))
        # table
        tb = mat('table', '#a5642f', .38, img=np_image('tbl', tex_planks(1024, 4, '#a5642f', .10)), scale=(.16, .2, .2), coat=.25); TZ = s.TZ
        B((6.0, 4.4, .24), (0, 0, TZ-.12), tb, .09); B((5.2, 3.6, .4), (0, 0, TZ-.42), wd, .03); [B((.36, .36, TZ-.2), (x*2.6, y*1.8, (TZ-.2)/2), wd, .06) for x in (-1, 1) for y in (-1, 1)]
        s.mchair = chair((0.5, 3.15, 0), 0); s.hchair = chair((-3.95, -.1, 0), 90)
        rg = mat('rug', '#b8574a', .95, bump=('noise', 25, .3)); B((10, 7.5, .06), (0, 0, .03), rg, .03); B((9.2, 6.7, .07), (0, 0, .035), mat('rug2', '#e6cfa3', .95, bump=('noise', 25, .3)), .03)
        picture((-8.4, -2.4, 6.0), 2.2, 2.6, ('#cfe3ef', '#7fae6a', '#ffe28a', '#5e7fa0'), rot=(0, 0, 90), kind=1); picture((-8.4, -5.4, 6.3), 1.7, 1.7, ('#f3d9a4', '#6a9a78', '#e2725b', '#4d7a8a'), rot=(0, 0, 90)); picture((-8.4, .8, 6.2), 1.8, 1.5, ('#bcd7e6', '#c99a5b', '#fff1c4', '#6b8f5a'), rot=(0, 0, 90)); B((1.2, 5.5, .16), (-7.9, -2.2, 3.4), wd, .04); [cyl(.3, .24, .5, 20, .04, None, (-7.9, -4.2+i*1.9, 3.73), m=mat('jar'+c, c, .35)) or [ball(.34, None, (-7.9+dx, -4.2+i*1.9+dy, 4.2+dz), mat('plant', '#4f9a4f', .8, noisecol=.25), (1, .6, 1.3), sub=2, jitter=.1) for dx, dy, dz in ((0, 0, .2), (.2, .2, 0), (-.1, -.25, .05))] for i, c in enumerate(('#d9694a', '#5e8fb5', '#e9e0cf'))]
        # pendant lamp
        sh = mat('lampsh', '#e8b04a', .5); lathe([(.12, 1.0), (.3, .95), (.95, .25), (1.0, 0), (.95, 0), (.28, .85), (.1, .9)], 40, None, (0, .4, 6.9), m=sh); tube([(0, .4, 7.8), (0, .4, 9.6)], .035, 8, m=k); s.bulb = ball(.27, None, (0, .4, 7.05), mat('bulb', '#ffd9a0', .3, emit=9))
        s.key = area((0, .4, 6.75), (0, .4, 0), 1.5, 330, '#ffcb90', spread=160); s.fill = area((-5, -9, 8), (0, 0, 3), 7, 420, '#ffdcb4'); s.rim = area((-3.2, 6.3, 6.2), (0, 0, 2.5), 2.6, 130, '#7fa8ff'); s.hall = area((5.6, 10, 8.5), (5.6, 9, 0), 2.5, 120, '#ffcf98')
        if not birthday: s.p1 = plate((-1.75, -.1, TZ), 'stew', yaw=90); s.p2 = plate((.5, .95, TZ), 'stew', yaw=10); s.f1 = fork(None, (-1.7, -1.35, TZ+.04), (0, 0, 95)); s.f2 = fork(None, (1.85, 1.05, TZ+.04), (0, 0, 180)); s.st1 = Steam((-1.75, -.1, TZ+.35), amt=.5); s.st2 = Steam((.5, .95, TZ+.35), amt=.5); g = mat('glass', '#bfe0ee', .08, coat=1); s.glasses = [cyl(.24, .2, .62, 28, .03, None, (x, y, TZ+.31), m=g) for x, y in ((-1.2, 1.15), (-.75, 1.5))]
        else: s.cake()
    def cake(s):
        TZ = s.TZ; c = s.ck = empty('cake', None, (.5, -.15, TZ)); s.ck.scale = (.84,)*3; w = mat('cream', '#fff1e2', .5, coat=.3); p = mat('pinkc', '#f29aa8', .5, coat=.3); cyl(1.25, 1.25, .08, 48, .03, c, (0, 0, .04), m=mat('china', '#f6f2e8', .25)); cyl(1.0, 1.0, .72, 48, .1, c, (0, 0, .44), m=w); cyl(.68, .68, .5, 48, .09, c, (0, 0, 1.03), m=p)
        for i in range(16): a = i*math.pi/8; ball(.12, c, (math.cos(a)*.93, math.sin(a)*.93, .82), p, sub=3); ball(.13, c, (math.cos(a)*1.0, math.sin(a)*1.0, .16), p, sub=3)
        s.flames = []; s.smoke = []
        for i in range(5):
            a = i*2*math.pi/5+.3; x, y = math.cos(a)*.42, math.sin(a)*.42; col = ('#5aa9e6', '#ffd166', '#7ac74f')[i % 3]; cyl(.045, .045, .42, 12, 0, c, (x, y, 1.48), m=mat('cndl'+col, col, .4)); s.flames.append(ball(.075, c, (x, y, 1.80), mat('flame', '#ffb84d', .4, emit=14), (1, 1, 1.9), sub=3))
        s.cpt = point((.5, -.15, TZ+1.9), 90, '#ffa04d', .25)
        cols = ('#e2725b', '#f2c14e', '#5e8fb5', '#7ac74f'); pts = [(-8+i*1.0, 6.7, 8.3-.9*math.sin(math.pi*((i % 6)/6))) for i in range(17)]; tube(pts, .025, 6, m=mat('white', '#f4f1ea', .6))
        for i, q in enumerate(pts):
            bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in ((-.36, 0, 0), (0, 0, -.75), (.36, 0, 0))]); obj('flag', finish(bm, 'flag', False), None, (q[0], q[1]-.03, q[2]), m=mat('flag'+cols[i % 4], cols[i % 4], .8))
        for x, y, z, col in ((-5.6, 3.6, 6.3, '#e2725b'), (-6.5, 4.2, 7.1, '#f2c14e'), (-5.0, 4.4, 7.5, '#5e8fb5'), (4.2, 5.2, 7.0, '#7ac74f'), (5.0, 4.6, 6.2, '#f29aa8')): ball(.62, None, (x, y, z), mat('bal'+col, col, .25, coat=.6), (1, 1, 1.18)); tube([(x, y, z-.7), (x+.1, y, z-2), (x-.05, y, z-3.4)], .015, 6, m=mat('white', '#f4f1ea', .6))
        s.gift = B((1.0, 1.0, .75), (-1.9, -.5, TZ+.38), mat('gift', '#5e8fb5', .5), .04, (0, 0, 18)); B((1.03, .2, .78), (-1.9, -.5, TZ+.385), mat('rib', '#f2c14e', .4), .02, (0, 0, 18)); B((.2, 1.03, .78), (-1.9, -.5, TZ+.385), mat('rib', '#f2c14e', .4), .02, (0, 0, 18))
def party_hat(c):
    H = c.j['headc']; o = [lathe([(.36, 0), (0, .95)], 32, H, (0, -.18, .56), (rad(8), 0, 0), mat('ph', '#5aa9e6', .5, ghost=True)), ball(.13, H, (0, -.31, 1.5), mat('phb', '#ffd166', .7, ghost=True), sub=3)]
    for i in range(3): r = .33*(1-i*.3); o.append(tube([(r*math.cos(a), r*math.sin(a), 0) for a in np.linspace(0, 6.283, 24, False)], .03, 6, H, (0, -.18-.14*i*.28, .64+i*.28), mat('phb', '#ffd166', .7, ghost=True), cyclic=True))
    c.add('acc', *o)

# ---------- bedroom ----------
class Bedroom:
    def __init__(s):
        world('#6d7bb0', .42); w, d, h = 17, 14, 9.6; room(w, d, h, '#5b7391', '#8a5f3e', '#c9cfd8', holes=[(3.6, 4.6, 7.4)], base='#dfe3e6'); frame_((3.6, 7, 0), 4.6, 7.4, mat('winf#f1ece0', '#f1ece0', .5))
        B((12, .3, 9.6), (4, 13.5, 4.8), mat('hw', '#d9b98a', .9), 0); picture((3.0, 13.3, 5.4), 1.8, 2.2, ('#cfe3ef', '#7fae6a', '#ffe28a', '#5e7fa0'), kind=1); picture((5.6, 13.3, 5.7), 1.5, 1.5, ('#f3d9a4', '#6a9a78', '#e2725b', '#4d7a8a')); s.door = door((5.9, 6.9, 0), 0, '#e7e2d6', 4.5, 7.3, open_=-80)
        picture((-1.2, 6.9, 6.3), 2.0, 2.7, ('#20264a', '#e2725b', '#f2c14e', '#20264a'), kind=2, frame=None, rot=(0, 2, 0)); picture((-3.8, 6.9, 5.8), 1.8, 2.4, ('#143d3a', '#2fa58f', '#f4f1ea', '#143d3a'), kind=2, frame=None, rot=(0, -3, 0))
        wd = mat('shelf', '#9a6236', .5, noisecol=.12)
        B((3.4, .9, .16), (-6.7, 6.5, 6.2), wd, .03)
        for i, c in enumerate(('#d9542b', '#2f8f86', '#f2c14e', '#5e6fb5', '#e9e0cf', '#b3262e')): B((.24, .62, .9+.12*(i % 3)), (-7.9+i*.27, 6.5, 6.75+.06*(i % 3)), mat('bk'+c, c, .7), .02)
        ball(.38, None, (-5.6, 6.5, 6.66), mat('globe', '#4a8ee8', .4))
        # bed
        B((4.2, 7.2, 1.0), (-6.2, 2.6, .7), wd, .08); B((4.0, 7.0, .8), (-6.2, 2.6, 1.5), mat('sheet', '#e7e9ee', .9), .22); B((4.15, 4.8, .45), (-6.2, 1.4, 1.85), mat('blanket', '#3f5f8f', .95, bump=('noise', 6, .5)), .2); B((2.8, 1.4, .6), (-6.2, 5.3, 2.05), mat('pillow', '#f4f1ea', .9), .28)
        led = mat('led', '#8a5cff', .5, emit=4); B((w-.3, .06, .08), (0, 6.75, 9.15), led, 0)
        B((9, 6, .06), (-.6, -1, .03), mat('rugb', '#39436b', .95, bump=('noise', 25, .3)), .03)
        # desk + monitor (seen from behind) in front of the hero
        s.deskz = 2.75; B((7.2, 2.6, .2), (0, -2.9, s.deskz-.1), mat('desk', '#3a3c4a', .4), .05); [B((.2, 2.3, 2.6), (x, -2.9, 1.3), mat('desk', '#3a3c4a', .4), .04) for x in (-3.4, 3.4)]
        k = mat('phone', '#1c1d24', .3, coat=.5); s.mon = empty('mon', None, (-3.1, -3.5, 0), (0, 0, rad(38))); B((3.6, .16, 2.1), (0, 0, 4.25), k, .06, parent=s.mon); B((.3, .3, 1.0), (0, -.15, 3.1), k, .05, parent=s.mon); B((1.4, .9, .1), (0, -.1, 2.8), k, .04, parent=s.mon); B((1.0, .05, .08), (0, -.1, 4.3), mat('led', '#8a5cff', .5, emit=7), 0, parent=s.mon)
        cn = mat('can', '#39d0c8', .25, coat=.6); cyl(.2, .2, .62, 24, .04, None, (1.9, -3.2, 3.07), m=cn); cyl(.2, .2, .62, 24, .04, None, (2.4, -2.8, 3.07), m=mat('can2', '#e2725b', .25, coat=.6))
        # gaming chair
        c1, c2 = mat('gc', '#23242c', .5), mat('gc2', '#d9542b', .5); g = s.gc = empty('gc', None, (0, .1, 0)); B((2.4, 2.2, .4), (0, 0, 1.45), c1, .15, parent=g); B((2.3, .5, 3.6), (0, 1.15, 3.2), c1, .22, (-6, 0, 0), parent=g); [B((.28, .54, 3.3), (x*.9, 1.12, 3.2), c2, .12, (-6, 0, 0), parent=g) for x in (-1, 1)]; cyl(.18, .18, 1.2, 16, parent=g, loc=(0, 0, .7), m=c1); cyl(1.0, 1.0, .2, 24, .05, g, (0, 0, .2), m=c1)
        s.screen = area((-1.7, -3.2, 4.5), (0, .2, 4.0), 2.6, 210, '#9cc8ff', 1.5); s.fill = area((5, -8, 8), (0, 0, 3), 6, 260, '#b4bcff'); s.rim = area((-6, 5, 8.8), (0, 0, 4), 3, 200, '#a987ff'); s.hall = area((3.6, 10, 8.8), (3.6, 9.4, 0), 3, 330, '#ffc27a'); s.warm = area((3.6, 3.6, 8.9), (3.6, 7.4, 2.8), 1.6, 130, '#ffc890', spread=90)
    def flicker(s, t, base=210):
        v = .75+.25*math.sin(t*7.3)*math.sin(t*3.1+1)+(.25 if int(t*5) % 7 == 0 else 0); s.screen.data.energy = base*v; h = (math.sin(t*2.1)+1)/2; s.screen.data.color = (.35+.35*h, .62, 1.0-.25*h)

# ---------- hallway (hero's door in the back wall; corridor runs along x) ----------
class Hall:
    def __init__(s):
        world('#7f86a0', .45); w, d, h = 30, 5.6, 9.2; room(w, d, h, '#8fa58f', '#8a5530', '#e9e0d0', wains='#e6ddca', holes=[(0, 4.2, 7.3)], base='#efe8da'); fr = mat('winf#f1ece0', '#f1ece0', .5); frame_((0, 2.8, 0), 4.2, 7.3, fr); s.door = door((-2.1, 2.85, 0), 0, '#9a6238', 4.2, 7.3); s.dark = B((16, .2, 22), (0, 8.5, 8), mat('drk', '#46608a', .9), 0)
        im = Image.new('RGB', (384, 256), '#d8434e'); dr = ImageDraw.Draw(im); dr.rectangle([12, 12, 372, 244], outline='#fff6e8', width=8); f = ImageFont.truetype(FONT_HAND, 104); dr.text((192, 84), 'GAMING', font=f, fill='#fff6e8', anchor='mm'); dr.text((192, 178), 'do not disturb', font=ImageFont.truetype(FONT_HAND, 60), fill='#fff6e8', anchor='mm'); plane(1.5, 1.0, s.door, (2.1, -.17, 5.3), (rad(90), rad(3), 0), mat('sign', '#ffffff', .6, img=pil_image('sign', im), box=False))
        B((26, 2.9, .05), (0, -.4, .025), mat('runner', '#8f3d3a', .95, bump=('noise', 25, .3)), .02); [B((26, .12, .055), (0, -.4+sy*1.2, .03), mat('runner2', '#e0b36a', .95), 0) for sy in (-1, 1)]
        for x, c, k in ((-5.2, ('#cfe3ef', '#7fae6a', '#ffe28a', '#5e7fa0'), 1), (4.9, ('#f3d9a4', '#6a9a78', '#e2725b', '#4d7a8a'), 0), (8.6, ('#bcd7e6', '#c99a5b', '#fff1c4', '#6b8f5a'), 0), (-9.0, ('#f0cdb5', '#8a9fc0', '#ffe28a', '#7a5a6e'), 0)): picture((x, 2.72, 5.6), 1.7, 2.1, c, kind=k)
        # console table with lamp
        wd = mat('shelf', '#9a6236', .5, noisecol=.12); B((2.4, 1.0, .16), (5.2, 2.1, 2.7), wd, .04); [B((.16, .16, 2.6), (5.2+x, 2.1+y, 1.3), wd, .03) for x in (-1.05, 1.05) for y in (-.35, .35)]
        lathe([(0, 0), (.3, 0), (.34, .1), (.12, .25), (.2, .6), (.08, .95), (0, .95)], 28, None, (5.2, 2.1, 2.78), m=mat('lb', '#5e8fb5', .3, coat=.5)); lathe([(.62, 0), (.40, .85)], 32, None, (5.2, 2.1, 3.65), m=mat('lsh', '#ffd9a0', .8, emit=2.6)); s.lamp = point((5.2, 1.6, 4.1), 85, '#ffb765', .35)
        s.ceil = area((-1.5, -.3, 9.0), (-.5, .3, 0), 2.4, 330, '#ffd3a0'); s.fill = area((3, -10, 7), (0, 1, 2), 6, 330, '#c4cdf0'); s.under = area((0, 3.4, .12), (0, 0, 0.0), 3.6, 14, '#7fb8ff', .12); s.inner = area((0, 6, 7), (0, 3, 2), 3, 60, '#8fb0ff')

# ---------- living room ----------
class Living:
    def __init__(s):
        world('#7f86b0', .4); room(17, 12, 9.6, '#a4785a', '#7d4d2c', '#e6d8c4', holes=[], base='#eadfca'); c = mat('sofa', '#5e7f93', .9, bump=('noise', 16, .25)); c2 = mat('sofa2', '#6c90a6', .9, bump=('noise', 16, .25))
        B((9, 3, 1.3), (0, 2.6, .9), c, .2); B((9, 1.1, 3.6), (0, 4.0, 2.4), c, .35); [B((1.2, 3.3, 2.5), (x*4.7, 2.6, 1.6), c, .35) for x in (-1, 1)]; [B((4.1, 2.8, .6), (x*2.07, 2.3, 1.7), c2, .22) for x in (-1, 1)]; [B((3.9, .8, 1.9), (x*2.07, 3.4, 2.9), c2, .3, (-8, 0, 0)) for x in (-1, 1)]; B((1.5, .5, 1.4), (3.2, 2.7, 2.7), mat('pil', '#f2c14e', .9, bump=('noise', 16, .25)), .22, (-15, 12, 0))
        picture((-2.6, 5.9, 6.6), 2.0, 2.4, ('#cfe3ef', '#7fae6a', '#ffe28a', '#5e7fa0'), kind=1); picture((1.2, 5.9, 6.9), 2.8, 1.9, ('#f3d9a4', '#6a9a78', '#e2725b', '#4d7a8a')); tube([(6.8, 4.6, 0), (6.8, 4.6, 5.6)], .07, 10, m=mat('rod', '#5a4632', .4)); lathe([(.95, 0), (.6, 1.2)], 32, None, (6.8, 4.6, 5.4), m=mat('lsh', '#ffd9a0', .8, emit=2.6)); point((6.8, 4.2, 6.0), 150, '#ffb765', .5)
        s.tv = area((0, -6, 4), (0, 2, 3), 4.5, 420, '#a9cdff', 2.6); area((-5, -4, 9), (0, 2, 3), 5, 520, '#ffd2a0')
    def flicker(s, t): k = int(t*3.1); r = random.Random(k); s.tv.data.energy = 420*r.uniform(.7, 1.25); s.tv.data.color = r.choice([(.5, .72, 1), (.62, .8, 1), (.95, .75, .6)])

# ---------- street ----------
def house(x, y, yaw, col, roof, lit=True, seed=0):
    r = random.Random(seed); s0 = len(D.objects); W, Dp, H = 10, 9, 6.2; P = empty('house', None, (x, y, 0), (0, 0, rad(yaw))); wl = mat('hs'+col, col, .8, noisecol=.05); tr = mat('trim', '#f6f1e4', .6); rf = mat('rf'+roof, roof, .85, noisecol=.18); b = lambda size, loc, m, bev=.04, rot=(0, 0, 0): B(size, loc, m, bev, rot, parent=P)
    b((W, Dp, H), (0, 0, H/2+.7), wl, .05); b((W+.4, Dp+.4, .8), (0, 0, .4), mat('fnd', '#a59c90', .9), .05)
    for z in np.arange(1.1, H+.6, .42): b((W+.09, Dp+.09, .05), (0, 0, z), mat('sid'+col, _dark(col, .80), .9), 0)
    bm = bmesh.new(); v = [bm.verts.new(q) for q in ((-W/2, -Dp/2-.0, H+.7), (W/2, -Dp/2, H+.7), (0, -Dp/2, H+4.0), (-W/2, Dp/2, H+.7), (W/2, Dp/2, H+.7), (0, Dp/2, H+4.0))]; [bm.faces.new(f) for f in ((v[0], v[1], v[2]), (v[4], v[3], v[5]))]; obj('gable', finish(bm, 'g', False), P, m=wl)
    L = math.hypot(W/2+.7, 3.3+.46); an = math.degrees(math.atan2(3.76, W/2+.7)); [b((L, Dp+1.4, .3), (sx*(W/2+.7)/2, 0, H+2.42), rf, .05, (0, sx*an, 0)) for sx in (-1, 1)]; b((.4, Dp+1.5, .3), (0, 0, H+4.32), rf, .08); b((1.0, 1.0, 2.4), (2.6, 1.5, H+3.6), mat('brick', '#a4513c', .9, noisecol=.2), .05)
    gl = mat('hglow' if lit else 'hglass', '#ffd98a' if lit else '#9cc3da', .15, emit=1.6 if lit else .25)
    for wx, wz in ((-3.0, 3.9), (3.0, 3.9), (0, 8.3)): ww = 1.9 if wz < 5 else 1.3; b((ww+.4, .16, ww*1.15+.4), (wx, -Dp/2-.06, wz), tr, .04); b((ww, .1, ww*1.15), (wx, -Dp/2-.12, wz), gl, 0); b((.1, .1, ww*1.15), (wx, -Dp/2-.17, wz), tr, 0); b((ww, .1, .1), (wx, -Dp/2-.17, wz), tr, 0)
    b((2.5, .2, 4.7), (0, -Dp/2-.05, 3.0), tr, .04); b((2.0, .2, 4.3), (0, -Dp/2-.12, 2.9), mat('hd'+roof, r.choice(['#b3402e', '#2f6f66', '#3c5a8c']), .5), .04); ball(.1, P, (.7, -Dp/2-.3, 2.8), mat('brass', '#d9a441', .25, metal=1), sub=2)
    b((W, 3.2, .25), (0, -Dp/2-1.6, .72), mat('deck', '#b08a62', .8), .04); b((W+.5, 3.8, .22), (0, -Dp/2-1.7, 5.5), rf, .05, (-9, 0, 0)); [b((.28, .28, 4.6), (px, -Dp/2-3.0, 3.1), tr, .04) for px in (-4.8, -1.7, 1.7, 4.8)]
    for sx in (-1, 1): b((3.1, .12, .14), (sx*3.25, -Dp/2-3.0, 2.0), tr, .03); [b((.1, .1, 1.2), (sx*(1.9+i*.44), -Dp/2-3.0, 1.4), tr, 0) for i in range(7)]
    [b((3.0, .7, .24), (0, -Dp/2-3.5-i*.6, .5-i*.22), mat('fnd', '#a59c90', .9), .04) for i in range(2)]
    return P
def pine(h=9, seed=0, col='#2f5d46'):
    r = random.Random(seed); o = [cyl(.35, .28, 1.6, 8, m=mat('trunk', '#6b4730', .9), loc=(0, 0, .8), smooth=False)]
    n = 5
    for i in range(n): f = i/n; c = cyl(2.3*(1-f*.72), .25*(1-f), h*.36, 9, m=mat('pine'+col, col, .9, haze=.0042, noisecol=.15), loc=(0, 0, 1.2+h*.16+f*h*.74), rot=(r.uniform(-.04, .04), r.uniform(-.04, .04), r.random()*3), smooth=False); o.append(c)
    return join(o, 'pine')
def tree(seed=0, col='#7fae3e'):
    r = random.Random(seed); o = [cyl(.42, .3, 4.2, 10, m=mat('trunk', '#6b4730', .9), loc=(0, 0, 2.1), smooth=False)]
    for x, y, z, s_ in ((0, 0, 6.2, 3.6), (1.5, .4, 5.1, 2.4), (-1.6, -.3, 5.3, 2.5), (.2, -.6, 7.8, 2.4)): o.append(B((s_, s_*.95, s_*.8), (x, y, z), mat('leaf'+col, col, .9, noisecol=.2), .5, (r.uniform(-9, 9), r.uniform(-9, 9), r.uniform(0, 60))))
    return join(o, 'tree')
def lamp_post(x, y, sx):
    k = mat('post', '#2c3036', .5); cyl(.26, .2, .8, 14, .04, None, (x, y, .4), m=k); tube([(x, y, 0), (x, y, 8.2), (x+sx*.3, y, 9.0), (x+sx*1.1, y, 9.4), (x+sx*1.9, y, 9.2)], .12, 10, m=k); lathe([(.1, .35), (.55, 0), (.5, 0), (0, .22)], 24, None, (x+sx*1.9, y, 8.85), m=k); ball(.27, None, (x+sx*1.9, y, 8.85), mat('lbulb', '#fff0c8', .4, emit=3), sub=3)
def car(x, y, yaw, col='#4a8ec2'):
    P = empty('car', None, (x, y, 0), (0, 0, rad(yaw))); m = mat('car'+col, col, .3, coat=.6); k = mat('phone', '#1c1d24', .3, coat=.5); g = mat('cglass', '#26323f', .1, coat=1); ch = mat('chrome', '#dfe3e6', .2, metal=1); b = lambda s, l, mm, bv=.1: B(s, l, mm, bv, parent=P)
    b((4.4, 9.2, 1.5), (0, 0, 1.75), m, .25); b((3.9, 5.0, 1.5), (0, .9, 3.1), m, .35); b((3.5, .1, 1.0), (0, -1.62, 3.1), g, .05); b((3.95, 4.3, .95), (0, .9, 3.12), g, .1); b((4.6, .5, .5), (0, -4.7, 1.2), ch, .12); b((4.6, .5, .5), (0, 4.7, 1.2), ch, .12); b((2.2, .1, .55), (0, -4.62, 1.95), k, .03)
    for sx in (-1, 1):
        b((.8, .12, .55), (sx*1.6, -4.62, 1.95), mat('hl', '#fff3cf', .2, emit=1.2), .08)
        for yy in (-2.9, 2.9): cyl(.95, .95, .7, 28, .1, P, (sx*1.95, yy, .95), (0, rad(90), 0), m=mat('tyre', '#22232a', .8)); cyl(.5, .5, .74, 20, .04, P, (sx*1.95, yy, .95), (0, rad(90), 0), m=ch)
    return P
class Street:
    """road along y; camera normally looks toward +y"""
    def __init__(s):
        HAZE[:] = ['#d3e6f0', 1.0]; world('#dcebf5', .95, '#5fa4e6'); s.sun = sun((48, 14, -32), 4.2, '#ffe0b0', 2.5); r = random.Random(5)
        gr = mat('grass', '#6a9a3e', .95, img=np_image('grass', tex_grass()), scale=.035, haze=.0022); B((400, 400, .2), (0, 120, -.12), gr, 0); B((11, 260, .1), (0, 90, 0), mat('road', '#54565e', .85, img=np_image('asph', tex_asphalt()), scale=.09), 0)
        for y in np.arange(-24, 110, 5): B((.26, 2.6, .02), (0, y, .06), mat('yl', '#f2b63d', .7), 0)
        sw = mat('walk', '#cfc7b8', .85, img=np_image('sw', tex_plaster('#cbc3b4', amt=.10, cells=9)), scale=.1)
        for sx in (-1, 1): B((.4, 220, .34), (sx*5.7, 80, .1), mat('curb', '#b8b0a2', .9), .06); [B((3.9, 3.9, .26), (sx*7.95, y, .1), sw, .05) for y in np.arange(-22, 70, 4)]
        hc = [('#e9d8a6', '#5b6472'), ('#a9c4cf', '#6e4a3a'), ('#e3a08a', '#4f5b66'), ('#bcd0a4', '#6e4a3a'), ('#f0e4cf', '#8a4b3a'), ('#c3b2d6', '#4f5b66')]
        for i in range(4): house(-18.5, 4+i*17, 90, *hc[(i*2) % 6], seed=i); house(18.5, 10+i*17, -90, *hc[(i*2+1) % 6], seed=i+9)
        p = [pine(9+i*1.5, i, c) for i, c in enumerate(('#2f5d46', '#3a6b4c', '#28523f'))]; t = [tree(i, c) for i, c in enumerate(('#86b440', '#e0973a', '#6fa544'))]
        hill = mat('hill', '#5d8a5c', .95, haze=.0034)
        for x, y, R in ((-70, 170, 60), (10, 200, 75), (85, 175, 62)): ball(R, None, (x, y, -R*.42), hill, (1.25, 1, .85), sub=4)
        for k in range(330):
            x, y = r.uniform(-130, 130), r.uniform(84, 175); z = 0
            for hx, hy, R in ((-70, 170, 60), (10, 200, 75), (85, 175, 62)): q = 1-((x-hx)/(1.25*R))**2-((y-hy)/R)**2; z = max(z, -R*.42+.85*R*math.sqrt(q)) if q > 0 else z
            if abs(x) < 9 and y < 95: continue
            inst(r.choice(p), (x, y, z-.6), (0, 0, r.random()*6), r.uniform(1.0, 1.9))
        for i in range(26): sx = r.choice((-1, 1)); inst(r.choice(p), (sx*r.uniform(28, 48), r.uniform(-5, 80), 0), (0, 0, r.random()*6), r.uniform(.9, 1.6))
        for x, y, k, sc in ((-11.8, 13, 0, .85), (12.2, 1, 1, .8), (12, 19, 2, .9), (-12, 30, 1, .9), (12.2, 36, 0, .9), (-12, 47, 2, .9), (12, 53, 1, .9), (-12.4, -5, 1, .8)): inst(t[k], (x, y, 0), (0, 0, r.random()*6), sc)
        for o in p+t: o.location = (0, -500, 0)
        for y in (-4, 16, 36, 56): lamp_post(-6.4, y, 1); lamp_post(6.4, y+10, -1)
        pl = mat('pole', '#6e5340', .9); ps = [(10.3, y) for y in (-20, 6, 32, 58, 84)]; [(cyl(.24, .18, 15, 10, m=pl, loc=(x, y, 7.5)), B((3.6, .2, .22), (x, y, 13.6), pl, .03)) for x, y in ps]
        for (x, a), (_, b) in zip(ps, ps[1:]): [tube([(x+dx, lerp(a, b, q), 13.8-1.3*4*q*(1-q)) for q in np.linspace(0, 1, 12)], .035, 6, m=mat('wire', '#23242c', .7)) for dx in (-1.6, 0, 1.6)]
        fw = mat('fence', '#f3eee2', .7)
        for sx in (-1, 1):
            f = [B((.14, .5, 1.7), (sx*10.4, y, .85), fw, .04) for y in np.arange(-16, 62, .82) if (y+100) % 17 > 4]+[B((.1, 12.6, .16), (sx*10.42, y0, z), fw, .02) for y0 in np.arange(-13.7, 62, 17) for z in (.55, 1.25)]; join(f, 'fence')
            for y in (2, 19, 36): B((.18, .18, 1.9), (sx*10.0, y+1, .95), pl, .03); B((.62, 1.0, .6), (sx*10.0, y+1, 2.1), mat('mbox', '#b3402e' if sx < 0 else '#3c5a8c', .4), .14)
        for i in range(70): x = r.choice((-1, 1))*r.uniform(10.9, 13.5); y = r.uniform(-8, 50); B((r.uniform(.8, 1.7),)*2+(r.uniform(.8, 1.4),), (x, y, .5), mat('bush', '#4f8a3f', .95, noisecol=.25), .3, (0, 0, r.uniform(0, 90))) if i < 22 else [cyl(.05, 0, r.uniform(.3, .6), 4, m=mat('blade', '#7fb045', .9), loc=(x+r.uniform(-.2, .2), y+r.uniform(-.2, .2), .2), rot=(r.uniform(-.3, .3), r.uniform(-.3, .3), 0), smooth=False) for _ in range(3)]
        for i in range(60): plane(.22, .16, None, (r.uniform(-9.5, 9.5), r.uniform(-14, 34), .27 if False else .30), (r.uniform(-.3, .3), r.uniform(-.3, .3), r.random()*6), mat('lf%d' % (i % 3), ('#d98a2e', '#c75a2a', '#e8b93e')[i % 3], .8))
        cl = mat('cloud', '#ffffff', 1, emit=.75)
        for x, y, z, q in ((-60, 260, 105, 1), (45, 280, 125, 1.3), (110, 260, 95, .9), (-120, 270, 130, 1.2)): [ball(12*q*k, None, (x+dx*q, y, z+dz*q), cl, (1.3, 1, .75), sub=3) for dx, dz, k in ((0, 0, 1), (14, -2, .75), (-14, -2, .7), (7, 6, .7))]
