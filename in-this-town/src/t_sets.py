import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from sets import *
import time
which = sys.argv[1]; W = os.environ['WORK']; T0 = time.time()
s = setup(432, 768, 8, 1); cam = Cam()
if which == 'street': k = Street(); hero().at(0, 0); cam.set((1.5, -13, 3.2), (0, 3, 4.2), 24)
if which == 'kitchen': k = Kitchen(); cam.set((1.5, -15.5, 6.4), (0, 1, 3.3), 27); h = hero().at(-3.8, -.1, 90); h.sit(1.75); k.st1.step(3); k.st2.step(4)
if which == 'bday': k = Kitchen(True); cam.set((1.5, -10, 5.6), (.5, 1, 4), 26); h = mom().at(.5, 2.9, 0); party_hat(h); h.sit(1.75); h.fade(.4)
if which == 'bed': k = Bedroom(); h = hero().at(0, 0); headset(h); h.sit(1.6, shL=(30, -10), shR=(30, -10), elL=70, elR=70); m = mom().at(3.4, 7.6); cam.set((-3.0, -11, 5.4), (1.0, 2, 4.0), 27)
if which == 'hall': k = Hall(); plate((.9, 1.2, .05)); note(None, (2.2, .9, .1), (0, 0, 10), .8); cam.set((3, -11, 4.2), (.2, 1, 3.0), 27)
if which == 'living': k = Living(); m = mom().at(-2, 2.0); m.sit(2.0); m.fade(.6); cam.set((-1, -10, 4.4), (-.4, 2, 3.8), 27)
t = time.time(); print('TIME build', which, round(t-T0, 1), 'objs', len(bpy.data.objects)); s.render.filepath = f'{W}/t_{which}.png'; bpy.ops.render.render(write_still=True); print('TIME', which, round(time.time()-t, 1), flush=True)
