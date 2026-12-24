"""Blender helpers: scene setup, materials, textures, mesh primitives."""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion, noise
from PIL import Image, ImageDraw, ImageFilter, ImageFont
FONT_HAND = os.path.join(os.environ['WORK'], 'fonts/PatrickHand.ttf')
D = bpy.data
rad = math.radians

def srgb(c):
    if isinstance(c, str): c = tuple(int(c.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4))
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c[:3]) + (1,)

def lerp(a, b, t): return a+(b-a)*t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ss(a, b, x):                     # smoothstep
    x = clamp((x-a)/(b-a)); return x*x*(3-2*x)
def ease(a, b, x, v0=0, v1=1): return v0+(v1-v0)*ss(a, b, x)
def pop(a, x, d=.28):                # overshooting 0->1 "snap" for snappy blocky motion
    x = clamp((x-a)/d); s = 1.9; x -= 1
    return x*x*((s+1)*x+s)+1

# ---------- images ----------
_img = {}
def np_image(name, arr, data=False):
    """arr HxWx3/4 floats 0..1 (sRGB values unless data)"""
    if name in _img: return _img[name]
    h, w = arr.shape[:2]
    if arr.ndim == 2: arr = np.repeat(arr[..., None], 3, 2)
    if arr.shape[2] == 3: arr = np.concatenate([arr, np.ones((h, w, 1))], 2)
    im = D.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
    im.pixels.foreach_set(arr[::-1].astype('float32').ravel()); im.update()
    _img[name] = im; return im
def pil_image(name, pil): return _img.get(name) or np_image(name, np.asarray(pil.convert('RGB'))/255.)

_rng = np.random.default_rng(7)
def smooth_noise(n, cells, octaves=4, sx=1, sy=1):
    """tileable value noise n x n"""
    out = np.zeros((n, n)); amp = 1; tot = 0
    for o in range(octaves):
        cx, cy = max(1, int(cells*sx*2**o)), max(1, int(cells*sy*2**o))
        g = _rng.random((cy, cx))
        x = np.arange(n)*cx/n; y = np.arange(n)*cy/n
        xi, yi = x.astype(int), y.astype(int); fx, fy = x-xi, y-yi
        fx = fx*fx*(3-2*fx); fy = (fy*fy*(3-2*fy))[:, None]
        a = g[yi % cy][:, xi % cx]; b = g[yi % cy][:, (xi+1) % cx]
        c = g[(yi+1) % cy][:, xi % cx]; d = g[(yi+1) % cy][:, (xi+1) % cx]
        out += amp*((a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy); tot += amp; amp *= .5
    return out/tot

def tex_knit(n=512):
    k = 12; y, x = np.mgrid[0:n, 0:n]/n
    u = (x*k) % 1; v = (y*k*1.5+np.abs(u-.5)*1.1) % 1
    st = np.sqrt(np.clip(1-((v-.5)*2)**2, 0, 1))*np.clip(np.sin(np.pi*((u*2) % 1)), 0, 1)**.5
    col = ((x*k).astype(int) % 6)                                   # cable every 6 ribs
    ph = np.sin(2*np.pi*y*4); cu = ((x*k) % 6)-1.0
    c1 = np.exp(-((cu-.5*ph)/.32)**2); c2 = np.exp(-((cu+.5*ph)/.32)**2)
    cab = np.maximum(c1, c2)*(.75+.25*np.sin(2*np.pi*(y*k*1.5+x*k*.7)))
    return np.clip(np.where(np.abs(cu) < 1.05, .15+cab*.85, .2+.55*st), 0, 1)
def tex_planks(n=1024, rows=6, base='#a8703f', var=.12):
    c = np.array([int(base[i:i+2], 16)/255 for i in (1, 3, 5)])
    img = np.zeros((n, n, 3)); h = n//rows; g = smooth_noise(n, 3, 4, .5, 14)
    for r in range(rows):
        off = _rng.integers(0, n); cuts = [0, int(n*_rng.uniform(.35, .65)), n]
        for a, b in zip(cuts, cuts[1:]):
            s = 1+_rng.uniform(-var, var); xs = (np.arange(a, b)+off) % n
            patch = (c*s)[None, None]*(.80+.4*np.roll(g, _rng.integers(0, n), 1)[r*h:(r+1)*h][:, xs][..., None])
            patch[:, :3] *= .45; patch[:4] *= .5; img[r*h:(r+1)*h, xs] = patch
    img[rows*h:] = c*.5
    return np.clip(img, 0, 1)
def tex_plaster(base, n=512, amt=.10, cells=6):
    c = np.array([int(base[i:i+2], 16)/255 for i in (1, 3, 5)])
    return np.clip(c*(1-amt+2*amt*smooth_noise(n, cells, 5))[..., None], 0, 1)
def tex_grass(n=1024):
    a = smooth_noise(n, 6, 5); b = smooth_noise(n, 90, 2)
    lo, hi = np.array([.27, .43, .16]), np.array([.47, .64, .25])
    return np.clip((lo+(hi-lo)*a[..., None])*(.8+.4*b[..., None]), 0, 1)
def tex_asphalt(n=1024):
    a = smooth_noise(n, 5, 4); b = _rng.random((n, n))
    return np.clip((np.array([.33, .335, .37]))*(.82+.25*a+.16*b)[..., None], 0, 1)
def tex_tiles(n=512, k=4, a='#e9e2cf', b=None, grout='#b9ae98', gw=.03):
    y, x = np.mgrid[0:n, 0:n]/n*k; h = lambda s: np.array([int(s[i:i+2], 16)/255 for i in (1, 3, 5)])
    img = np.broadcast_to(h(a), (n, n, 3)).copy()
    if b: img[((x.astype(int)+y.astype(int)) % 2) == 1] = h(b)
    img *= (.94+.12*smooth_noise(n, 4))[..., None]
    img[(x % 1 < gw) | (y % 1 < gw)] = h(grout)
    return img

# ---------- materials ----------
_mats = {}
class NT:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear()
    def n(s, ty, **kw):
        nd = s.t.nodes.new(ty)
        for k, v in kw.items():
            if k.startswith('in_'):
                key = k[3:]; key = int(key) if key.isdigit() else key.replace('_', ' ')
                nd.inputs[key].default_value = v
            else: setattr(nd, k, v)
        return nd
    def l(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=0.):
        nd = s.n('ShaderNodeMath', operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): nd.inputs[i].default_value = v
            else: s.l(v, nd.inputs[i])
        return nd.outputs[0]

_ghost = {}
def mat(name, *a, ghost=False, **k):
    if ghost and name not in _mats: g = _mat(name+'~g', *a, ghost=True, **k); s = _mat(name, *a, **k); _ghost[s.name] = g; _ghost[g.name] = s
    return _mats.get(name) or _mat(name, *a, **k)
def set_fade(o, v):
    v = float(v); hid = v <= .004
    if o.hide_render != hid: o.hide_render = hid
    if o.get('fade') == v: return
    if (o['fade'] < .995) != (v < .995):
        ms = o.data.materials
        for i, m in enumerate(ms):
            if m and m.name in _ghost and m.name.endswith('~g') != (v < .995): ms[i] = _ghost[m.name]
    o['fade'] = v; o.update_tag()

def _mat(name, color='#ffffff', rough=.6, bump=None, emit=0, img=None, scale=1., ghost=False, spec=.35,
        strand=False, face=None, haze=0., coat=0., metal=0., box=True, noisecol=0.):
    """One uber-material. bump: (image,scale,strength) box mapped in object space.
    ghost: per-object 'fade' custom property drives a clean layered see-through look."""
    if name in _mats: return _mats[name]
    m = D.materials.new(name); t = NT(m); out = t.n('ShaderNodeOutputMaterial')
    p = t.n('ShaderNodeBsdfPrincipled', in_Roughness=rough, in_Metallic=metal)
    p.inputs['Specular IOR Level'].default_value = spec; p.inputs['Coat Weight'].default_value = coat
    p.inputs['Base Color'].default_value = srgb(color); col = None
    tc = t.n('ShaderNodeTexCoord')
    if img:
        mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,)*3 if not isinstance(scale, tuple) else scale
        t.l(tc.outputs['Object' if box else 'UV'], mp.inputs[0])
        im = t.n('ShaderNodeTexImage', image=img, projection='BOX' if box else 'FLAT', projection_blend=.1 if box else 0)
        t.l(mp.outputs[0], im.inputs[0]); col = im.outputs[0]
    if strand:                                    # hair: streaks along UV v, per-lock tint from vertex colour
        uv = t.n('ShaderNodeUVMap'); mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, .55, 1); t.l(uv.outputs[0], mp.inputs[0])
        nz = t.n('ShaderNodeTexNoise', in_Scale=1.6, in_Detail=2.); t.l(mp.outputs[0], nz.inputs['Vector'])
        vc = t.n('ShaderNodeVertexColor', layer_name='tint'); rmp = t.n('ShaderNodeMapRange'); t.l(nz.outputs[0], rmp.inputs[0])
        rmp.inputs[1].default_value = .3; rmp.inputs[2].default_value = .7; rmp.inputs[3].default_value = .55; rmp.inputs[4].default_value = 1.35
        mu = t.math('MULTIPLY', rmp.outputs[0], vc.outputs[0]); mx = t.n('ShaderNodeVectorMath', operation='SCALE')
        mx.inputs[0].default_value = srgb(color)[:3]; t.l(mu, mx.inputs[3]); col = mx.outputs[0]
        b = t.n('ShaderNodeBump', in_Strength=.55, in_Distance=.03); t.l(nz.outputs[0], b.inputs['Height']); t.l(b.outputs[0], p.inputs['Normal'])
    if noisecol:
        nz = t.n('ShaderNodeTexNoise', in_Scale=3., in_Detail=3.); t.l(tc.outputs['Object'], nz.inputs['Vector'])
        r = t.n('ShaderNodeMapRange'); t.l(nz.outputs[0], r.inputs[0]); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7
        r.inputs[3].default_value = 1-noisecol; r.inputs[4].default_value = 1+noisecol
        mx = t.n('ShaderNodeVectorMath', operation='SCALE'); mx.inputs[0].default_value = srgb(color)[:3]; t.l(r.outputs[0], mx.inputs[3]); col = mx.outputs[0]
    if face:                                      # face painting projected on the front of the head
        sep = t.n('ShaderNodeSeparateXYZ'); t.l(tc.outputs['Object'], sep.inputs[0])
        cmb = t.n('ShaderNodeCombineXYZ'); W = 1.24
        t.l(t.math('ADD', t.math('DIVIDE', sep.outputs[0], W), .5), cmb.inputs[0]); t.l(t.math('ADD', t.math('DIVIDE', sep.outputs[2], W), .5), cmb.inputs[1])
        im = t.n('ShaderNodeTexImage', extension='EXTEND', image=face); im.name = 'FACE'; t.l(cmb.outputs[0], im.inputs[0])
        mx = t.n('ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = srgb(color)
        t.l(t.math('LESS_THAN', sep.outputs[1], -.2), mx.inputs[0]); t.l(im.outputs[0], mx.inputs[7]); col = mx.outputs[2]
    if bump:
        mp = t.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (bump[1],)*3; t.l(tc.outputs['Object'], mp.inputs[0])
        if bump[0] == 'noise': im = t.n('ShaderNodeTexNoise', in_Detail=3.); t.l(mp.outputs[0], im.inputs['Vector'])
        else: im = t.n('ShaderNodeTexImage', image=bump[0], projection='BOX', projection_blend=.15); t.l(mp.outputs[0], im.inputs[0])
        b = t.n('ShaderNodeBump', in_Strength=bump[2], in_Distance=.05); t.l(im.outputs[0], b.inputs['Height']); t.l(b.outputs[0], p.inputs['Normal'])
        if bump[0] != 'noise' and col is None:    # darken the grooves so the knit reads
            r = t.n('ShaderNodeMapRange'); t.l(im.outputs[0], r.inputs[0]); r.inputs[3].default_value = .55; r.inputs[4].default_value = 1.12
            mx = t.n('ShaderNodeVectorMath', operation='SCALE'); mx.inputs[0].default_value = srgb(color)[:3]; t.l(r.outputs[0], mx.inputs[3]); col = mx.outputs[0]
    if col: t.l(col, p.inputs['Base Color'])
    if emit:
        p.inputs['Emission Strength'].default_value = emit; p.inputs['Emission Color'].default_value = srgb(color)
        if col: t.l(col, p.inputs['Emission Color'])
    sh = p.outputs[0]
    if haze:
        cd = t.n('ShaderNodeCameraData'); f = t.math('MINIMUM', t.math('MULTIPLY', t.math('MAXIMUM', t.math('SUBTRACT', cd.outputs['View Z Depth'], 22.), 0.), haze), .88)
        em = t.n('ShaderNodeEmission', in_Color=srgb(HAZE[0]), in_Strength=HAZE[1]); ms = t.n('ShaderNodeMixShader')
        t.l(f, ms.inputs[0]); t.l(sh, ms.inputs[1]); t.l(em.outputs[0], ms.inputs[2]); sh = ms.outputs[0]
    if ghost:
        at = t.n('ShaderNodeAttribute', attribute_type='OBJECT', attribute_name='fade'); f = at.outputs['Fac']
        lw = t.n('ShaderNodeLayerWeight', in_Blend=.35); lp = t.n('ShaderNodeLightPath')
        solid = t.math('GREATER_THAN', f, .995); inv = t.math('SUBTRACT', 1., f)
        rim = t.math('MULTIPLY', t.math('MULTIPLY', t.math('POWER', lw.outputs['Facing'], 2.), .5), t.math('MINIMUM', t.math('MULTIPLY', f, 3.), 1.))
        a = t.math('MINIMUM', t.math('ADD', f, rim), 1.)
        a = t.math('MULTIPLY', a, t.math('LESS_THAN', lp.outputs['Transparent Depth'], .5))
        a = t.math('MAXIMUM', a, solid)
        em = t.n('ShaderNodeEmission', in_Color=srgb('#a9d4ff'), in_Strength=.9); g = t.n('ShaderNodeMixShader')
        t.l(t.math('MULTIPLY', t.math('MULTIPLY', inv, t.math('SUBTRACT', 1., solid)), .30), g.inputs[0]); t.l(sh, g.inputs[1]); t.l(em.outputs[0], g.inputs[2])
        tr = t.n('ShaderNodeBsdfTransparent'); ms = t.n('ShaderNodeMixShader'); t.l(a, ms.inputs[0]); t.l(tr.outputs[0], ms.inputs[1]); t.l(g.outputs[0], ms.inputs[2]); sh = ms.outputs[0]
    t.l(sh, out.inputs[0]); _mats[name] = m; return m
HAZE = ['#cfe0ea', .9]

# ---------- objects ----------
def obj(name, me, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m=None):
    o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    if m and me is not None and hasattr(me, 'materials') and not me.materials: me.materials.append(m)
    o['fade'] = 1.0
    return o
def empty(name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)): return obj(name, None, parent, loc, rot)
_mesh = {}
def finish(bm, name, smooth=True, angle=40):
    me = D.meshes.new(name); bm.normal_update(); bm.to_mesh(me); bm.free()
    if smooth:
        me.shade_smooth()
        if angle: me.set_sharp_from_angle(angle=rad(angle))
    return me
def box(size, bevel=.06, seg=3, taper=1., parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m=None, name='box', off=(0, 0, 0)):
    """bevelled box; off shifts geometry relative to the origin (pivot); taper scales the bottom."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        k = taper if v.co.z < 0 else 1
        v.co = Vector((v.co.x*size[0]*k, v.co.y*size[1]*k, v.co.z*size[2]))
    if bevel:
        b = min(bevel, min(size)*.49)
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=b, segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(off))
    return obj(name, finish(bm, name, angle=60 if bevel else 30), parent, loc, rot, m)
def cyl(r1, r2, h, n=32, bevel=0, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m=None, name='cyl', smooth=True, off=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h)
    if bevel:
        e = [e for e in bm.edges if len(e.link_faces) == 2 and any(len(f.verts) > 4 for f in e.link_faces)]
        bmesh.ops.bevel(bm, geom=e, offset=bevel, segments=3, profile=.5, affect='EDGES')
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector(off))
    return obj(name, finish(bm, name, smooth), parent, loc, rot, m)
def ball(r, parent=None, loc=(0, 0, 0), m=None, sc=(1, 1, 1), name='ball', rot=(0, 0, 0), jitter=0, sub=4):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x*sc[0], v.co.y*sc[1], v.co.z*sc[2]))
        if jitter: v.co += v.co.normalized()*jitter*noise.noise(v.co*2.3/r)
    return obj(name, finish(bm, name, angle=0), parent, loc, rot, m)
def lathe(prof, n=40, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m=None, name='lathe', angle=50):
    bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z)) for i in range(n)] if r > 1e-5 else [bm.verts.new((0, 0, z))])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i+1) % n
            f = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; f = list(dict.fromkeys(f))
            if len(f) > 2: bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, finish(bm, name, angle=angle), parent, loc, rot, m)
def tube(pts, r, n=8, parent=None, loc=(0, 0, 0), m=None, name='tube', cyclic=False):
    cu = D.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, n//4)
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u = cyclic; sp.use_smooth = True
    for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
    return obj(name, cu, parent, loc, (0, 0, 0), m)
def plane(w, h, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), m=None, name='plane', curl=0, nx=1):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new(); g = [[bm.verts.new(((i/nx-.5)*w, (j-.5)*h if nx == 1 else (j/nx-.5)*h, curl*((j/nx if nx > 1 else j))**2*h)) for i in range(nx+1)] for j in range(nx+1)]
    for j in range(nx):
        for i in range(nx):
            f = bm.faces.new((g[j][i], g[j][i+1], g[j+1][i+1], g[j+1][i])); 
            for l, (a, b) in zip(f.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): l[uv].uv = (a/nx, b/nx)
    return obj(name, finish(bm, name, angle=0), parent, loc, rot, m)
def inst(o, loc, rot=(0, 0, 0), sc=1, parent=None):
    c = D.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(c); c.location = loc; c.rotation_euler = rot
    c.scale = (sc,)*3 if not isinstance(sc, tuple) else sc; c['fade'] = 1.0
    if parent: c.parent = parent
    return c
def join(objs, name):
    """bake a list of objects into one mesh (keeps materials)"""
    bpy.context.view_layer.update()
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs, selected_objects=objs, object=objs[0]):
        bpy.ops.object.join()
    objs[0].name = name; return objs[0]

# ---------- lights / camera ----------
def area(loc, target, size, power, color='#ffffff', size_y=None, spread=180, gloss=False):
    l = D.lights.new('area', 'AREA'); l.energy = power; l.color = srgb(color)[:3]; l.size = size; l.spread = rad(spread)
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = D.objects.new('area', l); bpy.context.scene.collection.objects.link(o); o.location = loc; look(o, target); o.visible_glossy = gloss; return o
def point(loc, power, color='#ffffff', r=.3, parent=None):
    l = D.lights.new('pt', 'POINT'); l.energy = power; l.color = srgb(color)[:3]; l.shadow_soft_size = r
    o = D.objects.new('pt', l); bpy.context.scene.collection.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o
def sun(rot, power, color='#ffffff', angle=3):
    l = D.lights.new('sun', 'SUN'); l.energy = power; l.color = srgb(color)[:3]; l.angle = rad(angle)
    o = D.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = tuple(rad(a) for a in rot); return o
def look(o, target, roll=0):
    d = Vector(target)-Vector(o.location); q = d.to_track_quat('-Z', 'Y')
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q @ Quaternion((0, 0, 1), rad(roll))
def world(color, strength, top=None):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background'] if 'Background' in nt.nodes else nt.nodes.new('ShaderNodeBackground')
    bg.inputs[1].default_value = strength; bg.inputs[0].default_value = srgb(color)
    if top:
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .55
        nt.links.new(mr.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = srgb(color); mx.inputs[7].default_value = srgb(top); nt.links.new(mx.outputs[2], bg.inputs[0])
    return bg
class Cam:
    def __init__(s):
        c = D.cameras.new('cam'); s.o = D.objects.new('cam', c); sc = bpy.context.scene; sc.collection.objects.link(s.o); sc.camera = s.o
        c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.clip_end = 600
    def set(s, loc, target, lens=30, focus=None, fstop=2.8, roll=0):
        s.o.location = loc; look(s.o, target, roll); c = s.o.data; c.lens = lens
        c.dof.use_dof = focus is not None
        if focus is not None:
            d = (Vector(focus)-Vector(loc)).length if not isinstance(focus, (int, float)) else focus
            c.dof.focus_distance = d; c.dof.aperture_fstop = fstop/4      # scene is in studs, so open up for visible blur

def setup(w, h, spp, threads):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _img.clear()
    s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'
    c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.adaptive_min_samples = min(8, spp)
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    try: c.denoising_quality = 'BALANCED'; c.denoising_prefilter = 'FAST'
    except Exception as e: print('denoise opts', e)
    c.max_bounces = 3; c.diffuse_bounces = 1; c.glossy_bounces = 1; c.transmission_bounces = 2; c.transparent_max_bounces = 64
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.blur_glossy = 1
    c.use_light_tree = False; c.seed = 3; c.use_animated_seed = False
    r.resolution_x, r.resolution_y = w, h; r.use_persistent_data = True; r.threads_mode = 'FIXED'; r.threads = threads
    r.image_settings.file_format = 'PNG'; r.image_settings.compression = 15; r.filter_size = 1.3
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .62
    return s
