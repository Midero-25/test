import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from chars import *
import time
which = sys.argv[1]; W = os.environ['WORK']
s = setup(720, 720, 24, 2); world('#b9cbe0', .5); cam = Cam()
box((40, 40, .1), 0, loc=(0, 0, -.05), m=mat('fl', '#9c8f86'))
area((-6, -9, 10), (0, 0, 3), 5, 1100, '#ffe2bd'); area((8, -4, 6), (0, 0, 3), 5, 350, '#a9c8ff'); area((3, 8, 9), (0, 0, 3), 4, 700, '#ffffff')
if which == 'a':
    h = hero().at(-2.3, 0, 12); m = mom().at(2.3, 0, -14); h.pose(shL=(20, 8), elL=70); h.expr(mouth='flat'); m.pose(shR=(60, 5), elR=60, head=(4, 5, 0)); m.expr(mouth='smile', brow=.5); m.fade(.35, ['handR'])
    cam.set((0, -15, 4.6), (0, 0, 2.9), 40)
elif which == 'b':
    d = Dog().at(-2.2, -.6, 25); d.pose(1, .5, (0, 0, 0)); d2 = Dog().at(1.9, -.8, -30); d2.pose(0, -.5, sad=1, pant=0); d2.fade(.4)
    m = mom().at(0, 2.5, 0); m.fade(.45); m.expr(mouth='sad', brow=1, tears=.5); cam.set((0, -11, 4), (0, 0, 2.6), 40)

def go(tag, **k):
    for a, v in k.items(): setattr(s.cycles, a, v)
    t = time.time(); s.render.filepath = f'{W}/t_{which}{tag}.png'; bpy.ops.render.render(write_still=True); print('TIME', which+tag, k, round(time.time()-t, 2), flush=True)
if which == 'p':
    import bpy
    h = hero().at(-2.3, 0, 12); m = mom().at(2.3, 0, -14); m.fade(.4, ['handR']); cam.set((0, -19, 4.6), (0, 0, 2.9), 30); s.render.resolution_x, s.render.resolution_y, s.render.threads = 576, 1024, 4
    go('0', samples=16); go('1', samples=16, use_denoising=False); go('2', samples=8, use_denoising=True); go('3', samples=16, use_light_tree=False); go('4', denoising_quality='FAST'); go('5', denoising_quality='BALANCED', max_bounces=2, diffuse_bounces=1, glossy_bounces=1)
else: go('')
