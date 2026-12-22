"""Cards, main title and end tag, built in scene-linear light so they share the film's lens, grain and tone curve."""
import numpy as np, cv2, os, math
from PIL import Image, ImageDraw, ImageFont
from post import grade
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'fonts'); SS = 2
WARM = np.array([1.70, 1.36, .96], np.float32); GOLD = np.array([2.6, 1.45, .50], np.float32); DIM = np.array([.62, .50, .37], np.float32)
sm = lambda x, a, b: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a), 0, 1)); _g = {}
def glyph(ch, size, wt):
    """supersampled coverage mask, ink offset from pen and baseline, advance (all in output px)"""
    k = (ch, size, wt)
    if k not in _g:
        f = ImageFont.truetype(f'{A}/CormorantGaramond-{wt}.ttf', int(round(size*SS*2))); q = SS*2; x0, y0, x1, y1 = f.getbbox(ch, anchor='ls'); p = 6
        im = Image.new('L', (max(1, x1-x0)+2*p, max(1, y1-y0)+2*p)); ImageDraw.Draw(im).text((p-x0, p-y0), ch, 255, font=f, anchor='ls')
        m = np.asarray(im, np.float32)/255; m = cv2.GaussianBlur(m, (0, 0), .8); _g[k] = (m, (x0-p)/q, (y0-p)/q, f.getlength(ch)/q, q)
    return _g[k]
def put(acc, m, x, y, s=1., a=1., rot=0., c=None):
    """add mask m at output position x, y (its top-left), source px -> output px scale s, sub-pixel exact"""
    h, w = acc.shape[:2]; mh, mw = m.shape; R = math.hypot(mw, mh)*s if rot else 0; x0 = int(math.floor(x-R))-1; y0 = int(math.floor(y-R))-1; x1 = int(math.ceil(x+mw*s+R))+2; y1 = int(math.ceil(y+mh*s+R))+2; x0c, y0c, x1c, y1c = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if x1c <= x0c or y1c <= y0c: return
    M = np.float32([[s, 0, x-x0c], [0, s, y-y0c]])
    if rot: cx, cy = x+mw*s/2-x0c, y+mh*s/2-y0c; co, si = math.cos(rot)*s, math.sin(rot)*s; M = np.float32([[co, -si, cx-co*mw/2+si*mh/2], [si, co, cy-si*mw/2-co*mh/2]])
    acc[y0c:y1c, x0c:x1c] = np.maximum(acc[y0c:y1c, x0c:x1c], cv2.warpAffine(m, M, (x1c-x0c, y1c-y0c), flags=cv2.INTER_LINEAR if s > .4 else cv2.INTER_AREA)*a)
def layout(t, size, tr, wt):
    """pen positions, centred optically: trailing tracking is not part of the width"""
    x = 0.; o = []
    for i, ch in enumerate(t): g = glyph(ch, size, wt) if ch != ' ' else None; o.append((ch, x, g)); x += (size*.27 if ch == ' ' else g[3])+tr*size
    return o, x-tr*size
def line(acc, t, cx, base, size, tr=.22, wt=500, z=1., alpha=lambda u: 1.):
    o, W = layout(t, size, tr, wt)
    for ch, x, g in o:
        if g: a = float(alpha((x+g[3]/2)/W)); a > 0 and put(acc, g[0], cx+(x-W/2+g[1])*z, base+g[2]*z, z/g[4], a)
    return W*z
def wheel(d, q=2):
    """a bicycle wheel as a letter O: tyre, rim, hub and tangential spokes; returned at q x size"""
    n = int(d*q)+8; Y, X = np.mgrid[0:n, 0:n].astype(np.float32); c = (n-1)/2; X -= c; Y -= c; r = np.hypot(X, Y)/(d*q/2); e = 1.2/(d*q/2); band = lambda a, b: np.clip((r-a)/e+.5, 0, 1)*np.clip((b-r)/e+.5, 0, 1); m = np.maximum(band(.885, .995), np.maximum(band(.815, .838)*.8, band(-1, .085)))
    for i in range(20):
        a = i*2*np.pi/20; sg = 1 if i % 2 else -1; p0 = np.array([math.cos(a+sg*.9), math.sin(a+sg*.9)])*.07; p1 = np.array([math.cos(a), math.sin(a)])*.82; dv = (p1-p0)/np.linalg.norm(p1-p0); u = (X*dv[0]+Y*dv[1])/(d*q/2)-p0@dv; w = np.abs(X*dv[1]-Y*dv[0]-(p0[0]*dv[1]-p0[1]*dv[0])*(d*q/2)); L = np.linalg.norm(p1-p0); m = np.maximum(m, np.clip(max(.55, d*q*.0042)-w+.5, 0, 1)*((u > 0) & (u < L))*.78)
    return m.astype(np.float32)
def air(w, h, f, seed=0, tint=(.010, .014, .022), warm=(.030, .017, .008), k=1.):
    """not quite black: a breath of light and slow dust, so cards sit inside the film rather than on top of it"""
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u = (X-w/2)/w; v = (Y-h*.62)/w; b = np.exp(-(u*u*7+v*v*34)); b2 = np.exp(-((u-.22)**2*14+(v+.10)**2*40)); im = (b[..., None]*np.array(tint, np.float32)+b2[..., None]*np.array(warm, np.float32))*k
    r = np.random.default_rng(seed); S = w/3840
    for i in range(46):
        x = (r.random()*1.2-.1+f*r.uniform(-.00018, .00030))*w; y = (r.random()-f*r.uniform(.00005, .0006))*h; s = r.uniform(3, 26)*S; a = r.uniform(.004, .030)*(.6+.4*math.sin(f*r.uniform(.05, .15)+i))*k
        p = int(s*3)+2; xi, yi = int(x), int(y)
        if p < xi < w-p and p < yi < h-p: yy, xx = np.mgrid[-p:p+1, -p:p+1].astype(np.float32); im[yi-p:yi+p+1, xi-p:xi+p+1] += (np.exp(-((xx-(x-xi))**2+(yy-(y-yi))**2)/(2*(s*.7)**2))*a)[..., None]*np.array([1., .72, .45], np.float32)
    return im
def ripple(w, h, f, cx, cy, n=3, amp=.5):
    """what a ding looks like"""
    if f < 0: return 0.
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(X-cx, Y-cy)/w; o = np.zeros((h, w), np.float32)
    for i in range(n): t = (f-i*4)/24.; R = .46*(1-math.exp(-2.4*max(t, 0))); o += (np.exp(-((r-R)/.0008)**2)+.30*np.exp(-((r-R)/.010)**2))*math.exp(-4.2*max(t, 0))*np.clip((r-.03)/.05, 0, 1)*(t > 0)*(.8**i)
    return (o*amp)[..., None]*GOLD
LAY = {  # text, size, y offset from centre, start frame, style. sizes in px at 3840
 'C1': [('EVERY WINTER', 104, -128, 0, 'soft'), ('THE FLOCK FLIES SOUTH', 168, 104, 28, 'soft')], 'C2': [('THIS YEAR', 104, -128, 0, 'soft'), ('THEY LEFT WITHOUT ONE', 168, 104, 28, 'soft')],
 'C3': [('HE CAN\u2019T FLY', 190, 52, 0, 'soft')], 'C4': [('BUT HE CAN PEDAL', 190, 52, 0, 'soft')], 'C5': [('3,000 MILES', 300, 88, 0, 'hit')], 'C6': [('TWO WHEELS', 300, 88, 0, 'hit')], 'C7': [('ONE BELL', 300, 88, 0, 'hit')],
 'C8': [('THE SKY ISN\u2019T THE ONLY', 128, -138, 0, 'soft'), ('WAY HOME', 236, 144, 15, 'soft')], 'C9': [('COMING AS FAST AS HE CAN', 158, 44, 0, 'soft')]}
def card(name, f, n, w=3840, h=1608, seed=0):
    """f: 0-based frame of the card"""
    S = w/3840; acc = np.zeros((h, w), np.float32); im = air(w, h, f+int(name[1:])*200, int(name[1:]))
    for t, size, dy, t0, st in LAY[name]:
        g = f-t0
        if g < 0: continue
        out = 1-float(sm(f, n-7, n-1)) if name in ('C1', 'C2', 'C3', 'C4', 'C9') else 1.
        if st == 'soft': z = 1+.00042*g; tr = .20+.00030*g; al = lambda u, g=g, o=out: float(sm(g, 1+7*abs(u-.5)*2*.9, 10+7*abs(u-.5)*2*.9))*o
        else: z = 1.+.085*math.exp(-g/2.6)+.0006*g; tr = .17+.0003*g; al = lambda u: 1.
        line(acc, t, w/2, h/2+dy*S, size*S, tr, 500, z, al)
    gain = np.ones((h, w), np.float32)
    if name == 'C4':                               # the ding at +45 runs a light along the words
        X = np.arange(w, dtype=np.float32)[None]/w; k = f-45
        if k >= 0: gain = gain+2.2*np.exp(-((X-(.18+k*.075))/.05)**2)*math.exp(-k/14)
    if LAY[name][0][4] == 'hit': gain = gain*(1+1.8*math.exp(-f/2.2))
    if name == 'C7': im = im+ripple(w, h, f, w/2, h/2, 4, .30)*(1-np.minimum(1, 1.6*cv2.GaussianBlur(acc, (0, 0), 22*S+.5)))[..., None]
    im = im+(acc*gain)[..., None]*WARM
    return grade(im, 'card', seed, vig=.10, grain=.024, bloom=.10, hal=.03)
def title(x, f, seed=0, look='finale', **kw):
    """x: scene-linear TITLE plate. THE LONG WAY SOUTH: both O's are wheels, and they are still rolling."""
    h, w = x.shape[:2]; S = w/3840; T = 'THE LONG WAY SOUTH'; size, tr = 238*S, .135+.00014*f; o, W = layout(T, size, tr, 500); acc = np.zeros((h, w), np.float32); z = 1+.055*math.exp(-f/4.)+.00030*f; base = h*.405; cap = -glyph('H', size, 500)[2]-6/(SS*2); ang = 9.5*(1-math.exp(-f/38.))+.020*f
    for ch, px, g in o:
        if g is None: continue
        if ch == 'O': d = cap*1.13; m = wheel(d*z); cx = w/2+(px+g[3]/2-W/2)*z; cy = base-cap/2*z; put(acc, m, cx-m.shape[1]/4, cy-m.shape[0]/4, .5, 1., ang)
        else: put(acc, g[0], w/2+(px-W/2+g[1])*z, base+g[2]*z, z/g[4], 1.)
    fade = float(sm(f, 0, 3)); fl = 1+2.6*math.exp(-f/3.2); sh = cv2.GaussianBlur(cv2.resize(acc, (w//8, h//8), interpolation=cv2.INTER_AREA), (0, 0), 5*S*4/4+1); sh = cv2.resize(sh, (w, h)); x = x*np.array([.50, .43, .42], np.float32)*(1-.25*np.clip(sh*1.5, 0, 1)*fade)[..., None]*fl
    a = (acc*fade)[..., None]; kw = dict(dict(bloom_th=1.0, bloom=.05, power=1.2), **kw); return grade(x*(1-a)+a*np.array([4.6, 4.0, 3.2], np.float32)*(.8+.2*fl), look, seed, **kw)
def end(f, w=3840, h=1608, seed=0):
    S = w/3840; acc = np.zeros((h, w), np.float32); im = air(w, h, f+3000, 77, k=.7); out = 1-float(sm(f, 53, 59))
    if f < 28: line(acc, 'STARRING A PELICAN', w/2, h/2+34*S, 118*S, .24+.0004*f, 500, 1., lambda u: float(sm(f, 1, 8))*(1-float(sm(f, 23, 28))))
    else: line(acc, 'AND DING', w/2, h/2+44*S, 168*S, .26+.0004*f, 500, 1+.05*math.exp(-(f-30)/3) if f >= 30 else 1., lambda u: float(f >= 30)*out)
    b = np.zeros((h, w), np.float32); al = lambda u: float(sm(f, 3, 12))*out
    line(b, 'PIANO: SALAMANDER GRAND BY ALEXANDER HOLM (CC BY)  \u00b7  ORCHESTRA: VSCO 2 CE  \u00b7  MADE IN BLENDER', w/2, h*.90, 40*S, .16, 500, 1., al)
    im = im+acc[..., None]*WARM*(1+1.6*math.exp(-(f-30)/3.) if f >= 30 else 1.)+b[..., None]*DIM+ripple(w, h, f-30, w/2, h/2, 3, .26)*out*(1-np.minimum(1, 1.6*cv2.GaussianBlur(acc, (0, 0), 22*S+.5)))[..., None]
    return grade(im, 'card', seed, vig=.10, grain=.024, bloom=.10, hal=.03)
if __name__ == '__main__':
    import sys; W = int(sys.argv[2]) if len(sys.argv) > 2 else 960; H = int(W*1608/3840)//2*2; ims = []
    for n, f in (('C1', 50), ('C2', 20), ('C3', 30), ('C4', 48), ('C5', 1), ('C6', 12), ('C7', 9), ('C8', 40), ('C9', 30)): ims.append(card(n, f, 75 if n < 'C3' else 60 if n in ('C3', 'C4', 'C8', 'C9') else 30, W, H))
    ims += [end(20, W, H), end(36, W, H)]; g = np.zeros((H, W, 3), np.float32); Y = np.linspace(0, 1, H)[:, None, None]; g[:] = np.array([.10, .16, .34])*(1-Y)+np.array([1.1, .55, .28])*Y; ims.append(title(g, 40)); ims = [(i*255).astype(np.uint8)[..., ::-1] for i in ims]; cv2.imwrite(sys.argv[1], np.vstack([np.hstack(ims[i:i+3]) for i in range(0, 12, 3)]))
