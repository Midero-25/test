"""compose.py out.mp4 [f0 f1] : assemble rendered shots, post camera moves, grade, captions -> video chunk (no audio)"""
import os, sys, json, glob, subprocess, re, ast
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W = os.environ['WORK']; OW, OH, FPS = 1080, 1920, 24; TOTAL = round(88.6*FPS)
out = sys.argv[1]; F0, F1 = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, TOTAL)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.py')).read(); SH = {}
for m in re.finditer(r"@shot\('(\w+)', ([\d.]+), ([\d.]+)(.*)\)", src):
    z = re.search(r"zoom=\(([^)]*)\)", m[4]); a = re.search(r"at=\(([^)]*)\)", m[4]); SH[m[1]] = [float(m[2]), float(m[3]), ast.literal_eval(f'({z[1]})') if z else (1, 1.06), ast.literal_eval(f'({a[1]})') if a else (.5, .45)]
aa = [45, 45.75, 46.5, 47.2, 47.9, 48.6]
for i in range(5): SH[f'07a{i}'] = [aa[i], aa[i+1], (1+.02*i, 1.02+.02*i), (.5, .6)]
XF = {'06b': .5, '07a0': .5, '07a1': .17, '07a2': .17, '07a3': .17, '07a4': .17, '08d': .35, '11a': .6, '11b': .7}       # cross-dissolves into these shots
order = sorted(SH, key=lambda s: SH[s][0]); meta = {s: json.load(open(f'{W}/frames/{s}/meta.json')) for s in order if os.path.exists(f'{W}/frames/{s}/meta.json')}
for s, M in meta.items(): SH[s][0] = M['f0']/FPS                       # cut exactly where the rendered frames start
_c = {}
def load(p):
    if p not in _c:
        if len(_c) > 6: _c.pop(next(iter(_c)))
        _c[p] = Image.open(p).convert('RGB')
    return _c[p]
def picture(s, f):
    M = meta[s]; d = f'{W}/frames/{s}'; base = f'{d}/base.png'; fr = M['f0']+max(0, (min(f, M['f1']-1)-M['f0']))//M['step']*M['step']; p = f'{d}/{fr:05d}.png'
    if not os.path.exists(p): return load(base)
    im = load(p)
    if not M['region']: return im
    x0, y0, x1, y1 = M['region']; b = load(base).copy(); w, h = im.size; k = 14; mk = Image.new('L', (w, h), 0)
    l, t, r, bt = (0 if x0 <= 1 else k), (0 if y1 >= M['H']-1 else k), (w if x1 >= M['W']-1 else w-k), (h if y0 <= 1 else h-k)
    ImageDraw.Draw(mk).rectangle([l, t, r-1, bt-1], fill=255); a = np.asarray(mk.filter(ImageFilter.BoxBlur(k//2))).astype('float32')
    for c, ax in ((l, 0), (t, 1)):                       # keep full strength on edges that touch the frame border
        if c == 0: a[(slice(None), slice(0, k)) if ax == 0 else (slice(0, k), slice(None))] = np.maximum(a[(slice(None), slice(0, k)) if ax == 0 else (slice(0, k), slice(None))], a[:, k:k+1] if ax == 0 else a[k:k+1])
    if r == w: a[:, -k:] = np.maximum(a[:, -k:], a[:, -k-1:-k])
    if bt == h: a[-k:] = np.maximum(a[-k:], a[-k-1:-k])
    b.paste(im, (x0, M['H']-y1), Image.fromarray(a.astype('uint8'))); return b
def view(s, f):
    t0, t1, (z0, z1), (ax, ay) = SH[s]; im = picture(s, f); u = min(1.12, max(0, (f/FPS-t0)/(t1-t0))); u = u if s not in ('11a',) else (lambda q: q*q*(3-2*q))(min(1, u))
    z = z0*(z1/z0)**u; w, h = im.size; cw, ch = w/z, h/z; x, y = (w-cw)*ax, (h-ch)*ay
    return im.transform((OW, OH), Image.AFFINE, (cw/OW, 0, x, 0, ch/OH, y), Image.BICUBIC)
def smooth(x): return x*x*(3-2*x)
yy, xx = np.mgrid[0:OH, 0:OW].astype('float32'); vig = 1-.26*np.clip(((xx/OW-.5)**2*1.5+(yy/OH-.48)**2*1.7)*2-.18, 0, 1)[..., None]
GR = {'day': (1.10, 1.14, (1.02, 1.0, .97)), 'in': (1.05, 1.06, (1.0, 1.0, 1.0)), 'sad': (1.03, .84, (.97, 1.0, 1.05)), 'warm': (1.01, .95, (1.0, 1.0, 1.0))}
def grade(im, s, f):
    g = 'day' if s[:2] in ('01', '02') or s == '05c' else 'sad' if s in ('05g', '06b') else 'warm' if s[:2] in ('09', '10', '11') else 'in'; ex, sat, tint = GR[g]
    if s == '06b': u = smooth(min(1, max(0, (f/FPS-42.4)/2))); ex, sat, tint = ex-.08*u, 1.0-.28*u, tuple(1+(a-1)*u for a in tint)
    sm = im.resize((OW//8, OH//8), Image.BILINEAR); bl = np.asarray(sm).astype('float32')/255; bl = Image.fromarray((np.clip(bl-.62, 0, 1)*255*1.6).clip(0, 255).astype('uint8')).filter(ImageFilter.GaussianBlur(7)).resize((OW, OH), Image.BILINEAR)
    a = np.asarray(im.filter(ImageFilter.UnsharpMask(1.6, 45, 2))).astype('float32')/255; a = a+np.asarray(bl).astype('float32')/255*.35
    L = a@np.array([.2126, .7152, .0722], 'float32'); a = L[..., None]+(a-L[..., None])*sat; a = a*ex*np.array(tint, 'float32'); a = np.clip(a, 0, None); a = np.where(a > .8, .8+.2*np.tanh((a-.8)/.2), a)
    a = a+.055*(a-.45)*(1-np.abs(2*np.clip(a, 0, 1)-1)); return a*vig
VO = json.load(open(f'{W}/vo/vo.json'))['words']; CAP = {}
def cap(txt):
    if txt not in CAP:
        fo = ImageFont.truetype(f'{W}/fonts/Nunito.ttf', 92); fo.set_variation_by_axes([900]); w = int(fo.getlength(txt))+80; im = Image.new('RGBA', (w, 190), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((w/2, 101), txt, font=fo, fill=(0, 0, 0, 150), anchor='mm', stroke_width=12, stroke_fill=(0, 0, 0, 150)); im = sh.filter(ImageFilter.GaussianBlur(5))
        ImageDraw.Draw(im).text((w/2, 95), txt, font=fo, fill='#fafafa', anchor='mm', stroke_width=10, stroke_fill='#26262e'); CAP[txt] = im
    return CAP[txt]
def caption(im, f):
    t = f/FPS+.02
    for i, w in enumerate(VO):
        nx = VO[i+1]['s'] if i+1 < len(VO) else 1e9
        if w['s'] <= t < min(nx, w['e']+.28):
            c = cap(re.sub(r"[^\w']", '', w['w'])); q = min(1, (t-w['s'])/.10); k = .86+.14*(1-(1-q)**2); c = c.resize((int(c.width*k), int(c.height*k)), Image.BICUBIC) if k < 1 else c; im.paste(c, ((OW-c.width)//2, int(OH*.685)-c.height//2), c); break
    return im
if __name__ == '__main__':
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '2', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', out], stdin=subprocess.PIPE)
    for f in range(F0, F1):
        t = f/FPS+1e-6; i = max(k for k, s in enumerate(order) if SH[s][0] <= t); s = order[i]; a = grade(view(s, f), s, f); d = XF.get(s)
        if d and t-SH[s][0] < d: p = order[i-1]; u = smooth((t-SH[s][0])/d); a = a*u+grade(view(p, f), p, f)*(1-u)
        if t > 88.1: a = a*max(0, 1-(t-88.1)/.42)
        im = Image.fromarray((np.clip(a, 0, 1)*255+.5).astype('uint8')); ff.stdin.write(caption(im, f).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
