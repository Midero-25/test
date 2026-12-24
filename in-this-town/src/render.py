"""render.py <shot> preview n | final  -- renders one shot (static plate + moving region, or full frames)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shots import *
import time
from bpy_extras.object_utils import world_to_camera_view
sid, mode = sys.argv[1], sys.argv[2]; TH = int(os.environ.get('TH', 2)); FPS = 24
S = next(s for s in SHOTS if s['id'] == sid); prev = mode == 'preview'
SPP = {5: 4, 6: 5, 7: 5, 8: 5, 10: 8}[S['spp']]
W, H = (360, 640) if prev else tuple(int(x*S['res'])//2*2 for x in (648, 1152))
sc = setup(W, H, 4 if prev else SPP, TH); cam = Cam(); up, dyn = S['fn'](cam); out = f'{WK}/frames/{sid}' if not prev else f'{WK}/prev'; os.makedirs(out, exist_ok=True)
def render(path, spp=None):
    if spp: sc.cycles.samples = spp
    tmp = path+'.tmp.png'; sc.render.filepath = tmp; bpy.ops.render.render(write_still=True); os.replace(tmp, path)
if prev:
    n = int(sys.argv[3])
    for i in range(n): t = S['t0']+(S['t1']-S['t0'])*(i+.5)/n; up(t); render(f'{out}/{sid}_{i}.png')
    sys.exit()
S['step'] = 1                                    # every shot animates at the full frame rate
old = json.load(open(f'{out}/meta.json')) if os.path.exists(f'{out}/meta.json') else {}      # resuming: keep the same crop region
f0, f1 = round(S['t0']*FPS), round(S['t1']*FPS); frames = list(range(f0, f1, S['step'])); meta = dict(step=S['step'], f0=f0, f1=f1, W=W, H=H, region=None); T0 = time.time()
if S['still']: frames = []
if not S['full']:
    if not S['still']:
        lo, hi = [1, 1], [0, 0]; ms = meshes(*dyn)
        for f in frames[::2]+[frames[-1]]:
            up(f/FPS); bpy.context.view_layer.update()
            for o in ms:
                if o.hide_render: continue
                for c in o.bound_box:
                    v = world_to_camera_view(sc, cam.o, o.matrix_world @ Vector(c)); lo = [min(lo[0], v.x), min(lo[1], v.y)]; hi = [max(hi[0], v.x), max(hi[1], v.y)]
        p = S['pad']; lo = [clamp(q-p) for q in lo]; hi = [clamp(q+p) for q in hi]; meta['region'] = [int(lo[0]*W), int(lo[1]*H), int(math.ceil(hi[0]*W)), int(math.ceil(hi[1]*H))]
        if (hi[0]-lo[0])*(hi[1]-lo[1]) > .85: meta['region'] = None
        if old.get('region') and old['W'] == W: meta['region'] = old['region']
    if S['still'] or meta['region']: up(S['t0']); os.path.exists(f'{out}/base.png') or render(f'{out}/base.png', S['base'])
    if meta['region']: r = sc.render; a = meta['region']; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = a[0]/W, a[1]/H, a[2]/W, a[3]/H
json.dump(meta, open(f'{out}/meta.json', 'w')); sc.cycles.samples = SPP
for f in frames:
    p = f'{out}/{f:05d}.png'
    if not os.path.exists(p): up(f/FPS); render(p)
print('DONE', sid, len(frames), meta['region'], round(time.time()-T0, 1), flush=True); open(f'{out}/done', 'w').write('ok')
