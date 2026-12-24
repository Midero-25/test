"""Blocky characters: jointed rig, painted faces, lock hair, outfits, dog."""
from core import *
from core import _img

# ---------- faces ----------
def face_image(skin, eyes='normal', gaze=(0, 0), blink=0., brow=0., browy=0., mouth='flat', mo=0., tears=0., blush=0., lash=False, lip=None, stache=None, age=False):
    """brow: + = worried (inner ends up), - = determined. mo: open amount."""
    q = lambda x, s=20: round(x*s)/s
    gaze = (q(gaze[0]), q(gaze[1])); blink = q(blink, 6); brow = q(brow, 10); browy = q(browy, 10); mo = q(mo, 8); tears = q(tears, 24); blush = q(blush, 5)
    key = f'face{(skin, eyes, gaze, blink, brow, browy, mouth, mo, tears, blush, lash, lip, stache, age)}'
    if key in _img_cache: return _img_cache[key]
    N = 1024; W = 1.24; u = N/W; im = Image.new('RGB', (N, N), skin); d = ImageDraw.Draw(im)
    P = lambda x, y: (N/2+x*u, N/2-y*u); ink = '#17141c'
    def ell(x, y, rx, ry, c): a = P(x-rx, y+ry); b = P(x+rx, y-ry); d.ellipse([*a, *b], fill=c)
    def line(pts, w, c=ink):
        pp = [P(*p) for p in pts]; r = w*u/2
        d.line(pp, fill=c, width=int(w*u), joint='curve')
        for p in (pp[0], pp[-1]): d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=c)
    if blush:
        ov = Image.new('L', (N, N), 0); od = ImageDraw.Draw(ov)
        for s in (-1, 1): a = P(s*.36-.11, -.06); b = P(s*.36+.11, -.19); od.ellipse([*a, *b], fill=int(110*blush))
        im.paste(Image.new('RGB', (N, N), '#e8606a'), mask=ov.filter(ImageFilter.GaussianBlur(26))); d = ImageDraw.Draw(im)
    ex, ey = .225, .05
    for s in (-1, 1):
        gx, gy = gaze[0]*.05, gaze[1]*.04; x, y = s*ex, ey
        if eyes == 'happy': line([(x-.075+.15*i/10, y-.03+.075*math.sin(math.pi*i/10)) for i in range(11)], .032)
        elif eyes == 'closed' or blink > .85: line([(x-.075+.15*i/10, y-.0-.035*math.sin(math.pi*i/10)) for i in range(11)], .028)
        elif eyes == 'wide':
            ell(x, y, .115, .135, ink); ell(x, y, .097, .117, '#ffffff'); ell(x+gx, y+gy, .046, .056, ink); ell(x+gx+.014, y+gy+.02, .014, .017, '#ffffff')
        else:
            rx, ry = .060, .092
            ell(x+gx, y+gy, rx, ry, ink); ell(x+gx+.018, y+gy+.036, .020, .027, '#ffffff'); ell(x+gx-.02, y+gy-.04, .009, .012, '#8a87a0')
            cut = blink if eyes == 'normal' else max(blink, .42)
            if cut > .02:
                t = y+gy+ry+.01; h = 2*ry*cut; a = P(x+gx-rx-.02, t+.03); b = P(x+gx+rx+.02, t-h); d.rectangle([*a, *b], fill=skin)
                line([(x+gx-rx-.012, t-h), (x+gx+rx+.012, t-h)], .022)
            if lash:
                yy = y+gy+ry*(1-2*cut)
                for k in (0, 1): line([(x+gx+s*(rx*.75), yy-.02-k*.028), (x+gx+s*(rx+.045), yy+.012-k*.03)], .016)
        by = .245+browy*.05; iy = brow*.045; line([(x-s*.075, by+iy), (x, by+.012+iy*.2), (x+s*.085, by-iy*.75)], .030)
        if tears:
            tt = tears; ty = y-.10-.30*tt; ell(x+s*.02, y-.095, .045, .018, '#bfe4ff')
            line([(x+s*.03, y-.10), (x+s*.035, ty)], .020, '#bfe4ff'); ell(x+s*.035, ty, .026, .034, '#8fcbf7'); ell(x+s*.03, ty+.008, .009, .012, '#ffffff')
    mx, my = 0, -.275; c = lip or ink
    arc = lambda k, w=.13, t=.026: line([(mx-w+2*w*i/14, my+k*(((i/7-1)**2)-.5)) for i in range(15)], t, c)
    if mo > .05:
        w, h = .075+.035*mo, .03+.10*mo; ell(mx, my, w+.014, h+.014, c); ell(mx, my, w, h, '#4b1420')
        if mo > .3: ell(mx, my-h*.55, w*.62, h*.4, '#d8606e')
    elif mouth == 'flat': line([(mx-.095, my), (mx+.095, my+.004)], .026, c)
    elif mouth == 'smile': arc(.065)
    elif mouth == 'softsmile': arc(.035, .10)
    elif mouth == 'sad': arc(-.055, .10)
    elif mouth == 'wobble': line([(mx-.11+.22*i/20, my+.014*math.sin(i*1.0)-.02*((i/10-1)**2)) for i in range(21)], .024, c)
    elif mouth == 'grin':
        a = P(mx-.15, my+.055); b = P(mx+.15, my-.13); hh = b[1]-a[1]; d.chord([a[0], a[1]-hh*.6, b[0], b[1]], 0, 180, fill=c); d.chord([a[0]+16, a[1]-hh*.6+14, b[0]-16, b[1]-14], 6, 174, fill='#ffffff')
    if stache: 
        for s in (-1, 1): d.polygon([P(0, my+.13), P(s*.10, my+.125), P(s*.23, my+.035), P(s*.10, my+.05), P(0, my+.06)], fill=stache)
    if age:
        for s in (-1, 1): line([(s*.33, .03), (s*.375, .045)], .010, _dark(skin)); line([(s*.33, .0), (s*.375, -.01)], .010, _dark(skin))
    r = np.asarray(im.resize((512, 512), Image.LANCZOS))/255.; nm = f'face{len(_img_cache)}'
    _img.pop(nm, None); _img_cache[key] = np_image(nm, r); return _img_cache[key]
_img_cache = {}
def _dark(c, k=.72): return '#%02x%02x%02x' % tuple(int(int(c[i:i+2], 16)*k) for i in (1, 3, 5))

# ---------- hair ----------
def _headR(phi, r=.60, p=4.2): return r/((abs(math.cos(phi))**p+abs(math.sin(phi))**p)**(1/p))
def _spline(P, n):
    P = [Vector(p) for p in P]; Q = [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; out = []
    for i in range(n+1):
        u = i/n*(len(P)-1); k = min(int(u), len(P)-2); f = u-k; a, b, c, d = Q[k:k+4]
        out.append(.5*((2*b)+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    return out
class Locks:
    def __init__(s, seed=1): s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UVMap'); s.vc = s.bm.loops.layers.color.new('tint'); s.r = random.Random(seed)
    def lock(s, pts, w, th, n=10, center=Vector((0, 0, 0)), tip=.05, root=.55, tint=None):
        path = _spline(pts, n); K = 8; rings = []; tint = tint or s.r.uniform(.78, 1.2); u0 = s.r.random()*7
        for i, p in enumerate(path):
            f = i/n; t = (path[min(i+1, n)]-path[max(i-1, 0)]).normalized(); o = (p-center); o = (o-t*o.dot(t)).normalized(); sd = t.cross(o)
            k = min(1, root+(1-root)*min(1, f*3)) if f < .5 else (1 if f < .55 else max(tip, 1-((f-.55)/.45)**1.7))
            rings.append([s.bm.verts.new(p+sd*w*k*math.cos(2*math.pi*j/K)+o*th*(.35+.65*k)*math.sin(2*math.pi*j/K)) for j in range(K)])
        for i in range(n):
            for j in range(K):
                j2 = (j+1) % K; f = s.bm.faces.new((rings[i][j], rings[i][j2], rings[i+1][j2], rings[i+1][j]))
                for l, (a, b) in zip(f.loops, ((j, i), (j+1, i), (j+1, i+1), (j, i+1))): l[s.uv].uv = (a/K+u0, b/n+u0); l[s.vc] = (tint,)*3+(1,)
        s.bm.faces.new(rings[-1]); s.bm.faces.new(rings[0][::-1])
    def drape(s, phi, zend, w=.13, th=.05, off=.05, out=0., swing=0., crown=(0, .05), wave=0., zt=.60, tip=.05):
        """crown -> over the edge -> down the side of the head, at azimuth phi (0=+x, -90deg = front)"""
        j = s.r.uniform; f = lambda ph, r, z: (math.cos(ph)*r, math.sin(ph)*r, z); R = _headR(phi)
        pts = [(crown[0]+math.cos(phi)*.05, crown[1]+math.sin(phi)*.05, zt+.05+j(0, .03)), f(phi, R*.62, zt+.045), f(phi+swing*.3, _headR(phi+swing*.3)*.94, zt-.03), f(phi+swing*.6, _headR(phi+swing*.6)+off, zt-.22)]
        z0 = zt-.22; m = max(1, int((z0-zend)/.3))
        for i in range(1, m+1):
            g = i/m; ph = phi+swing*(.6+.4*g); pts.append(f(ph, _headR(ph)+off+out*g**2+wave*math.sin(i*2.4+phi*3), z0+(zend-z0)*g))
        s.lock(pts, w, th, n=max(9, 4*len(pts)-4), center=Vector((0, 0, min(.2, zend+.3))), tip=tip)
    def done(s, parent, m): bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces); return obj('hair', finish(s.bm, 'hair', angle=0), parent, (0, 0, 0), (0, 0, 0), m)

def hair(head, style, color, seed=1):
    m = mat('hair'+color, color, .48, strand=True, ghost=True, spec=.4); cap = mat('cap'+color, _dark(color, .8), .6, ghost=True); L = Locks(seed); r = L.r; objs = []
    A = lambda d: rad(d)
    if style != 'bald':
        zf = {'messy': .34, 'short': .42, 'long': .36, 'bun': .40, 'curly': .4, 'side': .36}.get(style, .4)
        objs.append(box((1.23, 1.23, .30), .14, 4, parent=head, loc=(0, 0, .49), m=cap)); objs.append(box((1.24, .72, .9), .14, 4, parent=head, loc=(0, .27, .17), m=cap))
    if style == 'messy':
        for d in range(0, 360, 15):
            front = 215 < d < 325; z = r.uniform(.17, .30) if front else (-.02 if (d < 35 or d > 325 or 145 < d < 215) else -.42)+r.uniform(-.07, .05)
            L.drape(A(d+r.uniform(-4, 4)), z, .15, .065, .055, .05, r.uniform(-.25, .35) if front else r.uniform(-.1, .1))
        for d in range(8, 360, 20):
            front = 215 < d < 325; L.drape(A(d+r.uniform(-6, 6)), r.uniform(.28, .4) if front else r.uniform(.05, .28), .13, .07, .10, .10, r.uniform(-.3, .3), zt=.66)
        for k in range(17):                                   # flicked-up tips
            a = A(k*21+r.uniform(-9, 9)); l = r.uniform(.42, .66); h = r.uniform(.80, .98); c, s_ = math.cos(a), math.sin(a)
            L.lock([(c*.08, s_*.08, .62), (c*l*.55, s_*l*.55, .75), (c*l*.95, s_*l*.95, .76+r.uniform(0, .05)), (c*(l+.16), s_*(l+.16), h)], .13, .07, 9, tip=.03)
    elif style == 'bun':
        for d in range(0, 360, 12):
            front = 205 < d < 335; z = .27+.10*abs(math.sin(A(d*3))) if front else (.02 if (d < 35 or d > 325 or 145 < d < 215) else -.42)
            sw = (.55 if d > 270 else -.55) if front else 0; L.drape(A(d), z, .13, .05, .045, 0, sw, crown=(.0, .1), tip=.3)
        for s_ in (-1, 1): L.drape(A(-90+s_*46), -.42, .075, .045, .075, .03, s_*.12, wave=.03, tip=.08)
        for k in range(14):
            a = A(k*360/14); c, s_ = math.cos(a), math.sin(a); C = Vector((0, .12, .87))
            pp = [C+Vector((math.cos(a+q*1.7)*.31*math.sin(math.pi*(.12+.76*q)), math.sin(a+q*1.7)*.31*math.sin(math.pi*(.12+.76*q)), -.27*math.cos(math.pi*(.12+.76*q)))) for q in (0, .25, .5, .75, 1)]
            L.lock(pp, .11, .06, 10, center=C, tip=.5, root=.6)
        objs.append(ball(.27, head, (0, .12, .87), cap)); objs.append(tube([(.27*math.cos(a), .12+.27*math.sin(a), .67) for a in np.linspace(0, 6.283, 28, False)], .05, 8, head, cyclic=True, m=mat('band', '#e2725b', .6, ghost=True)))
    elif style in ('long', 'side'):
        ze = -.95 if style == 'long' else -.35
        for d in range(0, 360, 12):
            front = 225 < d < 315; z = r.uniform(.2, .32) if front else ze+r.uniform(-.08, .08); L.drape(A(d), z, .15, .06, .06, .04, (.6 if style == 'side' or d > 262 else -.5) if front else 0, wave=.015, crown=(-.12, .0))
        for d in list(range(320, 361, 13))+list(range(0, 215, 13)): L.drape(A(d+5), ze+r.uniform(.05, .25), .12, .06, .10, .04, 0, wave=.02)
    elif style == 'short':
        for d in range(0, 360, 12):
            front = 215 < d < 325; L.drape(A(d), .33+r.uniform(0, .05) if front else (.08 if (d < 40 or d > 320 or 140 < d < 220) else -.36), .14, .05, .035, 0, .35 if front else 0, tip=.3)
    elif style == 'curly':
        ms = []
        for k in range(130):
            v = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, 1))+.12)).normalized(); 
            if v.y < -.5 and v.z < .42: continue
            ms.append(ball(r.uniform(.12, .17), head, (v.x*.64, v.y*.64+.04, .26+v.z*.46), cap, sub=2))
        objs += ms
    if style in ('bald', 'curly'): L.bm.free()
    else: objs.append(L.done(head, m))
    return objs

# ---------- rig ----------
class Char:
    L1, L2 = .72, .95
    def __init__(s, name, skin='#f2c6a0', hairstyle='messy', haircol='#4a2c1a', top='#d8893b', topstyle='hoodie', pants='#33415f', shoes='#f1eee6', scale=1., facekw=None, seed=1, sleeve=None, extra=None):
        s.name = name; s.skin = skin; s.fk = dict(facekw or {}); G = dict(ghost=True); s.parts = {}
        knit = np_image('knit', tex_knit(), True)
        sk = mat('skin'+skin, skin, .55, spec=.3, **G)
        kn = topstyle in ('cardigan', 'knit'); cloth = ('noise', 22, .12)
        tm = mat(f'top{top}{kn}', top, .85, bump=(knit, .62, .9) if kn else cloth, **G)
        dk = mat('dk'+top, _dark(top), .85, bump=cloth, **G); pm = mat('pants'+pants, pants, .85, bump=cloth, noisecol=.12, **G); sm = mat('shoe'+shoes, shoes, .5, **G)
        wh = mat('white', '#f4f1ea', .6, **G); bk = mat('blackish', '#22222a', .5, **G)
        J = s.j = {}; J['root'] = empty(name+'_root'); J['root'].scale = (scale,)*3
        J['hips'] = empty(name+'_hips', J['root'], (0, 0, 2.0)); J['torso'] = empty(name+'_torso', J['hips'], (0, 0, 0)); T = J['torso']
        def add(part, *o): s.parts.setdefault(part, []).extend(o)
        add('torso', box((1.98, 1.0, 1.72), .10, 4, parent=T, loc=(0, 0, 1.12), m=tm), box((1.92, .95, .34), .09, 4, parent=T, loc=(0, 0, .10), m=pm))
        J['head'] = empty(name+'_head', T, (0, 0, 2.0)); H = J['headc'] = empty(name+'_headc', J['head'], (0, 0, .60))
        fm = mat('face'+name, skin, .55, spec=.3, face=face_image(skin, **s.fk), **G)
        s.face = [fm, D.materials[fm.name+'~g']]
        prof = [(.0, -.6), (.46, -.6), (.54, -.575), (.59, -.52), (.605, -.45), (.607, 0), (.605, .42), (.59, .5), (.54, .565), (.46, .6), (0, .6)]
        bm = bmesh.new(); rings = []; n = 56
        for rr, z in prof:
            rings.append([bm.verts.new((_headR(2*math.pi*i/n, rr, 3.4)*math.cos(2*math.pi*i/n), _headR(2*math.pi*i/n, rr, 3.4)*math.sin(2*math.pi*i/n), z)) for i in range(n)] if rr else [bm.verts.new((0, 0, z))])
        for a, b in zip(rings, rings[1:]):
            for i in range(n):
                f = list(dict.fromkeys([a[i % len(a)], a[(i+1) % n % len(a)], b[(i+1) % n % len(b)], b[i % len(b)]])); len(f) > 2 and bm.faces.new(f)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        add('head', obj('head', finish(bm, 'head', angle=60), H, m=fm), cyl(.36, .36, .3, 24, parent=J['head'], loc=(0, 0, .0), m=sk), *[ball(.13, H, (sx*.61, .03, -.02), sk, (.55, .9, 1.15), sub=3) for sx in (-1, 1)])
        add('hair', *hair(H, hairstyle, haircol, seed))
        for sd, sx in (('L', 1), ('R', -1)):
            sh = J['sh'+sd] = empty(name+'_sh'+sd, T, (sx*1.45, 0, 1.68)); sh.rotation_mode = 'QUATERNION'
            el = J['el'+sd] = empty(name+'_el'+sd, sh, (0, 0, -s.L1)); wr = J['wr'+sd] = empty(name+'_wr'+sd, el, (0, 0, -.66))
            up = tm if topstyle != 'dress' else sk; lo = up if (sleeve or topstyle not in ('tee', 'dress')) else sk
            add('arm'+sd, box((.90, .94, 1.12), .11, 4, parent=sh, loc=(0, 0, -.25), m=up), cyl(.44, .44, .86, 24, .06, sh, (0, 0, -s.L1), (0, rad(90), 0), m=lo))
            add('fore'+sd, box((.88, .90, .74), .10, 4, parent=el, loc=(0, 0, -.32), m=lo))
            if lo is not sk: add('fore'+sd, box((.92, .94, .15), .06, 3, parent=el, loc=(0, 0, -.64), m=dk if topstyle != 'suit' else wh))
            add('hand'+sd, box((.80, .82, .56), .13, 4, parent=wr, loc=(0, 0, -.22), m=sk))
            hp = J['hp'+sd] = empty(name+'_hp'+sd, J['hips'], (sx*.5, 0, 0)); kn_ = J['kn'+sd] = empty(name+'_kn'+sd, hp, (0, 0, -.98)); ft = J['ft'+sd] = empty(name+'_ft'+sd, kn_, (0, 0, -.74))
            add('leg'+sd, box((.965, .97, 1.14), .09, 4, parent=hp, loc=(0, 0, -.42), m=pm), cyl(.46, .46, .94, 24, .05, hp, (0, 0, -.98), (0, rad(90), 0), m=pm), box((.95, .95, .82), .08, 4, parent=kn_, loc=(0, 0, -.38), m=pm),
                box((.99, 1.16, .24), .08, 3, parent=ft, loc=(0, -.07, -.04), m=sm), box((1.02, 1.20, .12), .04, 3, parent=ft, loc=(0, -.07, -.22), m=wh))
        # outfit details
        if topstyle in ('hoodie', 'cardigan', 'knit', 'tee'): add('torso', box((2.03, 1.05, .20), .07, 3, parent=T, loc=(0, 0, .33), m=dk))
        if topstyle == 'hoodie':
            add('torso', *[tube([Vector((math.cos(a)*(.66), math.sin(a)*.60+.05, 2.02+.10*math.sin(a))) for a in np.linspace(0, 2*math.pi, 40, False)], .16, 12, T, m=tm, cyclic=True)], box((1.0, .34, .62), .16, 4, parent=T, loc=(0, .62, 1.78), rot=(rad(-12), 0, 0), m=tm),
                box((1.15, .10, .52), .05, 3, taper=1.25, parent=T, loc=(0, -.50, .72), m=tm), *[tube([(sx*.2, -.55, 1.92), (sx*.21, -.575, 1.7), (sx*.2, -.565, 1.42)], .028, 8, T, m=wh) for sx in (-1, 1)], *[cyl(.036, .036, .09, 10, parent=T, loc=(sx*.2, -.565, 1.38), m=wh) for sx in (-1, 1)])
        elif topstyle == 'cardigan':
            bm = bmesh.new(); vs = [bm.verts.new(p) for p in ((-.42, -.508, 1.985), (.42, -.508, 1.985), (0, -.508, .95))]; bm.faces.new(vs[::-1])
            add('torso', obj('v', finish(bm, 'v', False), T, m=wh), *[box((.12, .07, 1.14), .03, 2, parent=T, loc=(sx*.21, -.515, 1.47), rot=(0, sx*rad(21.5), 0), m=dk) for sx in (-1, 1)], box((.14, .06, .62), .03, 2, parent=T, loc=(0, -.51, .64), m=dk),
                *[cyl(.05, .05, .05, 14, .012, T, (0, -.555, z), (rad(90), 0, 0), m=wh) for z in (.45, .65, .85)])
        elif topstyle == 'knit': add('torso', tube([Vector((math.cos(a)*.47, math.sin(a)*.46, 2.0)) for a in np.linspace(0, 2*math.pi, 32, False)], .11, 10, T, m=dk, cyclic=True))
        elif topstyle in ('jacket', 'suit'):
            add('torso', box((.52, .04, 1.62), .01, 1, parent=T, loc=(0, -.50, 1.14), m=wh), *[box((.24, .06, .95), .02, 2, parent=T, loc=(sx*.33, -.52, 1.5), rot=(0, sx*rad(9), 0), m=dk) for sx in (-1, 1)])
            if topstyle == 'suit': add('torso', box((.17, .05, 1.1), .02, 2, taper=1.3, parent=T, loc=(0, -.53, 1.38), m=mat('tie', '#b3262e', .5, **G)))
            add('torso', box((1.96, .99, .12), .03, 2, parent=T, loc=(0, 0, .32), m=bk), box((.22, .06, .13), .02, 2, parent=T, loc=(0, -.5, .32), m=mat('buckle', '#c9b07a', .3, metal=1, **G)))
        s.state = {}; s.pose()
    def add(s, part, *o): s.parts.setdefault(part, []).extend(o); return o[0]
    def objs(s, parts=None): return [o for k, v in s.parts.items() if parts is None or k in parts for o in v]
    def fade(s, v, parts=None):
        for o in s.objs(parts):
            set_fade(o, v)
    def at(s, x, y, yaw=0, z=0): s.j['root'].location = (x, y, z); s.j['root'].rotation_euler = (0, 0, rad(yaw)); return s
    def pose(s, **k):
        """degrees. arms: shL=(fwd, out, twist), elL=bend ; legs: hpL fwd, knL bend ; torso/head = (pitch fwd, roll, yaw)"""
        E = lambda a, b=0, c=0: Euler((rad(a), rad(b), rad(c)))
        J = s.j; hz = k.get('hz', 2.0); J['hips'].location = (k.get('hx', 0), k.get('hy', 0), hz); a = k.get('hips', (0, 0, 0)); J['hips'].rotation_euler = E(a[0], a[1], a[2])
        a = k.get('torso', (0, 0, 0)); J['torso'].rotation_euler = E(a[0], a[1], a[2]); a = k.get('head', (0, 0, 0)); J['head'].rotation_euler = E(a[0], a[1], a[2])
        for sd, sx in (('L', 1), ('R', -1)):
            f, o, tw = (tuple(k.get('sh'+sd, (0, 0, 0)))+(0, 0, 0))[:3]
            J['sh'+sd].rotation_quaternion = E(0, -sx*o, 0).to_quaternion() @ E(-f, 0, 0).to_quaternion() @ E(0, 0, tw).to_quaternion()
            J['el'+sd].rotation_euler = E(-k.get('el'+sd, 6)); w = k.get('wr'+sd, (0, 0, 0)); J['wr'+sd].rotation_euler = E(*w)
            J['hp'+sd].rotation_euler = E(-k.get('hp'+sd, 0), -sx*k.get('hpo'+sd, 0)); J['kn'+sd].rotation_euler = E(k.get('kn'+sd, 0)); J['ft'+sd].rotation_euler = E(k.get('ft'+sd, 0))
        return s
    def reach(s, sd, target, pole=(0, .3, -1), wr=None, w=1., flat=None):
        """2-bone IK of the hand centre to a world-space point; pole = elbow direction in torso space"""
        bpy.context.view_layer.update(); J = s.j; sh = J['sh'+sd]; t = J['torso'].matrix_world.inverted() @ Vector(target)-sh.location
        L1, L2 = s.L1, s.L2; d = clamp(t.length, .45, L1+L2-.002); c = clamp((d*d-L1*L1-L2*L2)/(2*L1*L2), -1, 1); ph = math.acos(c)
        p = Vector((0, -L2*math.sin(ph), -L1-L2*math.cos(ph))); a = p.normalized(); e = Vector((0, 0, -1)); e = (e-a*e.dot(a)); e = e.normalized() if e.length > 1e-4 else Vector((0, 1, 0))
        a2 = t.normalized(); e2 = Vector(pole); e2 = (e2-a2*e2.dot(a2)).normalized()
        M = lambda u, v: Matrix((u, v, u.cross(v))).transposed()
        q = (M(a2, e2) @ M(a, e).transposed()).to_quaternion()
        if w < 1: q = sh.rotation_quaternion.slerp(q, w); ph = lerp(-J['el'+sd].rotation_euler.x, ph, w)
        sh.rotation_quaternion = q; J['el'+sd].rotation_euler = (-ph, 0, 0)
        if flat is not None:                      # lay the hand flat, fingers pointing along world yaw `flat` (0 = -y)
            bpy.context.view_layer.update(); y = rad(flat); d = Vector((math.sin(y), -math.cos(y), 0)); up = Vector((0, 0, 1)); zc = -d; yc = up; xc = yc.cross(zc)
            Mw = Matrix((xc, yc, zc)).transposed(); J['wr'+sd].rotation_euler = (J['el'+sd].matrix_world.to_quaternion().inverted() @ Mw.to_quaternion()).to_euler()
        if wr: J['wr'+sd].rotation_euler = tuple(rad(x) for x in wr)
        return s
    def sit(s, seat, **k):
        """sit with the seat surface at height seat (character units)"""
        d = dict(hz=seat+.46, hpL=88, hpR=88, knL=88, knR=88); d.update(k); return s.pose(**d)
    def walk(s, ph, amp=1., bend=0, arms=1., **k):
        """ph in cycles"""
        a = math.sin(2*math.pi*ph); b = math.cos(2*math.pi*ph); kn = lambda x: 10+46*amp*max(0, x)
        d = dict(hz=2.0-.05*amp+.07*amp*abs(b), hpL=34*amp*a, hpR=-34*amp*a, knL=kn(b)*min(1, amp), knR=kn(-b)*min(1, amp), shL=(-36*amp*a*arms, 3), shR=(36*amp*a*arms, 3), elL=14+18*amp, elR=14+18*amp, torso=(-0+bend, 0, 5*a*amp), head=(-bend*.6, 1.5*a, -4*a*amp)); d.update(k); return s.pose(**d)
    def run(s, ph, **k): return s.walk(ph, 1.55, 14, 1.25, elL=78, elR=78, **k)
    def expr(s, **k):
        d = dict(s.fk); d.update(k); im = face_image(s.skin, **d)
        for m in s.face:
            nd = m.node_tree.nodes['FACE']
            if nd.image != im: nd.image = im
        return s
    def hide(s, h=True):
        for o in s.objs(): o.hide_render = h

class Dog:
    def __init__(s, scale=.95):
        G = dict(ghost=True); a = mat('dogA', '#d98a3d', .8, bump=('noise', 14, .25), noisecol=.12, **G); w = mat('dogW', '#fbf3e4', .8, bump=('noise', 14, .2), **G); k = mat('dogK', '#1b171b', .25, **G); p = mat('dogP', '#e8808a', .5, **G); c = mat('collar', '#d3342f', .5, **G)
        J = s.j = {'root': empty('dog')}; R = J['root']; R.scale = (scale,)*3; J['body'] = B = empty('db', R, (0, 0, .95)); O = s.o = []
        O += [box((1.0, 1.9, .95), .2, 5, parent=B, loc=(0, .1, 0), m=a), box((.8, .5, .8), .18, 5, parent=B, loc=(0, -.72, -.1), m=w), box((.84, 1.5, .2), .09, 3, parent=B, loc=(0, .1, -.42), m=w)]
        J['head'] = H = empty('dh', B, (0, -.85, .62)); O += [box((1.12, .98, .95), .22, 5, parent=H, loc=(0, -.1, .25), m=a), box((.62, .5, .42), .15, 4, parent=H, loc=(0, -.68, .06), m=w), box((.24, .1, .85), .05, 3, parent=H, loc=(0, -.57, .33), m=w), ball(.13, H, (0, -.93, .19), k, (1.2, .8, .85)), lathe([(.50, -.33), (.55, -.30), (.55, -.2), (.50, -.17)], 28, H, m=c), cyl(.11, .11, .04, 20, .01, H, (0, -.62, -.33), (rad(80), 0, 0), m=mat('tag', '#f2c14e', .3, metal=1, **G))]
        s.eyes = [ball(.09, H, (sx*.27, -.57, .33), k, (1, .5, 1.3), sub=3) for sx in (-1, 1)]; O += s.eyes+[ball(.025, H, (sx*.27+.025, -.615, .385), mat('white', '#f4f1ea', .6, **G), sub=2) for sx in (-1, 1)]
        s.brow = [box((.17, .05, .05), .02, 2, parent=H, loc=(sx*.27, -.585, .55), m=mat('dogB', '#7a4316', .8, **G)) for sx in (-1, 1)]; O += s.brow
        J['earL'], J['earR'] = [empty('ear', H, (sx*.4, .05, .62)) for sx in (1, -1)]
        for sx, e in ((1, J['earL']), (-1, J['earR'])): O += [box((.36, .16, .58), .07, 3, taper=1., parent=e, loc=(0, 0, .22), m=a), box((.2, .05, .38), .03, 2, parent=e, loc=(0, -.075, .2), m=p)]
        J['tongue'] = t = empty('tg', H, (0, -.82, -.08)); s.tongue = box((.2, .08, .3), .035, 3, parent=t, loc=(0, 0, -.13), m=p); O.append(s.tongue)
        J['tail'] = t = empty('tail', B, (0, 1.0, .35)); O += [box((.24, .24, .7), .1, 4, parent=t, loc=(0, 0, .3), m=a), box((.2, .2, .22), .09, 3, parent=t, loc=(0, 0, .66), m=w)]
        for n, x, y in (('fl', .3, -.6), ('fr', -.3, -.6), ('bl', .3, .75), ('br', -.3, .75)): l = J[n] = empty(n, B, (x, y, -.35)); O += [box((.34, .38, .6), .09, 3, parent=l, loc=(0, 0, -.22), m=a), box((.38, .46, .2), .08, 3, parent=l, loc=(0, -.03, -.50), m=w)]
    def at(s, x, y, yaw=0): s.j['root'].location = (x, y, 0); s.j['root'].rotation_euler = (0, 0, rad(yaw)); return s
    def fade(s, v): 
        for o in s.o: set_fade(o, v)
    def pose(s, sit=0., tail=0., head=(0, 0, 0), ears=0., sad=0., pant=1.):
        J = s.j; J['body'].rotation_euler = (rad(-27*sit), 0, 0); J['body'].location = (0, 0, .95-.10*sit); E = lambda *a: Euler([rad(x) for x in a])
        J['head'].rotation_euler = E(head[0]+20*sit, head[1], head[2]); J['tail'].rotation_euler = E(-35-20*sit, tail*32*(1-.8*sad), 0)
        for n in ('fl', 'fr'): J[n].rotation_euler = E(27*sit, 0, 0); J[n].location.z = -.35-.20*sit
        for n in ('bl', 'br'): J[n].rotation_euler = E(-52*sit, 0, 0); J[n].location.z = -.35+.10*sit
        J['earL'].rotation_euler = E(18*sad, 12+58*sad+ears*6, 0); J['earR'].rotation_euler = E(18*sad, -12-58*sad-ears*6, 0); s.tongue.hide_render = pant < .5 or s.o[0].hide_render
        for sx, b in zip((-1, 1), s.brow): b.rotation_euler = (0, rad(sx*26*sad), 0); b.location.z = .55+.03*sad

# ---------- cast ----------
def hero(): return Char('hero', '#f3c7a1', 'messy', '#5b341d', '#c4431f', 'hoodie', '#2f3b57', '#efece4', .97, seed=4)
def mom(top='#2f8f86', style='cardigan'): return Char('mom', '#f0bf98', 'bun', '#7a3d22', top, style, '#6b4a3a', '#8a4b3a', 1.0, dict(lash=True, lip='#a8413f', blush=.4), seed=9)
