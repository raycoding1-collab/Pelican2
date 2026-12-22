"""Grade + lens: scene-linear EXR in, display-referred out."""
import numpy as np, cv2, os, sys, math

def read_exr(p):
    import OpenEXR
    with OpenEXR.File(p) as f:
        ch = f.channels()
        if 'RGB' in ch: return ch['RGB'].pixels.astype(np.float32)
        return np.stack([ch[c].pixels for c in 'RGB'], -1).astype(np.float32)

IN = np.array([[0.842479062253094, 0.0784335999999992, 0.0792237451477643],
               [0.0423282422610123, 0.878468636469772, 0.0791661274605434],
               [0.0423756549057051, 0.0784336, 0.879142973793104]], np.float32)
OUT = np.linalg.inv(IN).astype(np.float32)
LUM = np.array([.2126, .7152, .0722], np.float32)

def agx(x, slope=(1, 1, 1), power=1.12, sat=1.14, offset=0.):
    v = np.maximum(x@IN.T, 1e-10)
    v = np.clip((np.log2(v)+12.47393)/(4.026069+12.47393), 0, 1)
    v2 = v*v; v4 = v2*v2
    v = 15.5*v4*v2-40.14*v4*v+31.96*v4-6.868*v2*v+.4298*v2+.1191*v-.00232
    v = np.maximum(v*np.asarray(slope, np.float32)+offset, 0)**power
    l = v@LUM
    return np.clip((l[..., None]+(v-l[..., None])*sat)@OUT.T, 0, 1)

BASE = dict(exp=0., temp=0., tint=0., power=1.12, sat=1.16, slope=(1, 1, 1), offset=0., bloom=.055, bloom_th=1.1, hal=.018,
            vig=.22, grain=.020, ca=.00035, shafts=None, shadows=(0, 0, 0), highs=(0, 0, 0), streak=0., haze=0.)
LOOK = {  # one line per world: this is the colour script
    'dawn':    dict(exp=.20, power=1.26, sat=1.22, shadows=(-.010, .000, .022), highs=(.018, .004, -.014), bloom=.085),
    'night':   dict(exp=.55, sat=1.18, shadows=(-.010, -.002, .020), highs=(.016, .004, -.010), bloom=.11, hal=.03, grain=.026),
    'morning': dict(exp=.18, power=1.18, sat=1.20, shadows=(-.006, .000, .016), highs=(.012, .004, -.006)),
    'coast':   dict(exp=.10, sat=1.24, shadows=(-.012, .004, .018), highs=(.020, .006, -.018), bloom=.08),
    'forest':  dict(exp=.18, sat=1.26, shadows=(-.004, .004, .004), highs=(.022, .006, -.018), bloom=.09),
    'desert':  dict(exp=.05, sat=1.20, shadows=(-.010, .000, .016), highs=(.020, .004, -.014), bloom=.06),
    'city':    dict(exp=.35, sat=1.24, shadows=(-.008, .000, .018), highs=(.006, .000, .006), bloom=.14, hal=.045, streak=.035, grain=.026),
    'snow':    dict(exp=.20, sat=1.10, shadows=(-.010, .000, .022), highs=(.012, .002, -.006), bloom=.10),
    'salt':    dict(exp=.45, sat=1.22, shadows=(-.004, -.004, .018), highs=(.006, .000, .004), bloom=.10, vig=.28),
    'storm':   dict(exp=.30, sat=1.14, shadows=(-.012, .004, .012), highs=(.004, .002, -.002), bloom=.10, grain=.028, power=1.42),
    'after':   dict(exp=.10, sat=.92, shadows=(-.004, .002, .010), highs=(.004, .002, .000), bloom=.06),
    'finale':  dict(exp=.08, sat=1.26, shadows=(-.010, -.002, .022), highs=(.024, .006, -.020), bloom=.10),
    'hill':    dict(exp=.08, sat=1.20, shadows=(-.008, .002, .014), highs=(.014, .006, -.010), bloom=.06)}

def blur(x, s):
    if s < 1.2: return cv2.GaussianBlur(x, (0, 0), s)
    k = max(1, int(s/2.5)); h, w = x.shape[:2]
    y = cv2.resize(x, (max(4, w//k), max(4, h//k)), interpolation=cv2.INTER_AREA)
    y = cv2.GaussianBlur(y, (0, 0), s/k, borderType=cv2.BORDER_REPLICATE)
    return cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)

def grade(x, look, seed=0, **kw):
    p = dict(BASE); p.update(LOOK.get(look, {})); p.update(kw)
    h, w = x.shape[:2]; S = w/3840.
    x = np.minimum(np.nan_to_num(np.maximum(x, 0), posinf=60.), 60.)*2.**p['exp']
    if p['temp'] or p['tint']: x = x*np.array([1+p['temp'], 1-p['tint'], 1-p['temp']], np.float32)
    if p['shafts']:                      # radial light scattering from the sun: ((x,y) 0..1, amount, colour, threshold)
        (sx, sy), amt, col, th = p['shafts']; ds = 4
        q = cv2.resize(x, (w//ds, h//ds), interpolation=cv2.INTER_AREA)
        l = np.clip(q.max(-1)-th, 0, 6).astype(np.float32); cx, cy = sx*(w//ds), sy*(h//ds); acc = np.zeros_like(l)
        Y, X = np.mgrid[0:h//ds, 0:w//ds].astype(np.float32); N = 48
        for i in range(N):
            t = 1-.55*i/N
            acc += cv2.remap(l, cx+(X-cx)*t, cy+(Y-cy)*t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)*(1-i/N)
        acc = cv2.GaussianBlur(acc/N*2, (0, 0), 3*S*4/ds+.5)
        x = x+cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR)[..., None]*np.asarray(col, np.float32)*amt
    b = np.minimum(np.maximum(x-p['bloom_th'], 0), 14.); acc = 0
    for s, k in ((6, .30), (18, .26), (55, .22), (160, .22)): acc = acc+blur(b, s*S)*k
    x = x+acc*p['bloom']*2.2
    x = x+blur(np.minimum(np.maximum(x-1.4, 0), 8.), 26*S)*np.array([1., .28, .08], np.float32)*p['hal']*2
    if p['streak']:
        q = cv2.resize(np.minimum(np.maximum(x-2.2, 0), 10), (w//8, h//2), interpolation=cv2.INTER_AREA)
        q = cv2.GaussianBlur(q, (0, 0), sigmaX=60*S, sigmaY=.8)
        x = x+cv2.resize(q, (w, h))*np.array([.45, .65, 1.], np.float32)*p['streak']*6
    if p['haze']: x = x+blur(x, 220*S)*p['haze']
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); u = (X-w/2)/(w/2); v = (Y-h/2)/(w/2); r2 = u*u+v*v
    x = x*(1-p['vig']*np.clip(r2, 0, 1.3)**1.15)[..., None]
    y = agx(x.astype(np.float32), p['slope'], p['power'], p['sat'], p['offset']); l = y@LUM
    sh = (1-np.clip(l/.55, 0, 1))**1.5*np.clip(l/.05, 0, 1); hi = np.clip((l-.45)/.55, 0, 1)**1.2
    y = y+sh[..., None]*np.array(p['shadows'], np.float32)+hi[..., None]*np.array(p['highs'], np.float32)
    if p['ca']:
        k = p['ca']
        for c, g in ((0, 1+k), (2, 1-k)):
            M = np.float32([[g, 0, w/2*(1-g)], [0, g, h/2*(1-g)]])
            y[..., c] = cv2.warpAffine(y[..., c], M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if p['grain']:                       # fine, luminance-weighted, slightly soft like scanned film
        rng = np.random.default_rng(seed+77)
        g = cv2.GaussianBlur(rng.standard_normal((h, w), np.float32), (0, 0), max(.35, .95*S))*(1+2.1*S)
        gc = cv2.resize(cv2.GaussianBlur(rng.standard_normal((h//2, w//2, 3), np.float32), (0, 0), .8), (w, h))
        a = p['grain']*(.35+1.1*np.sqrt(np.clip(l, 0, 1))*(1-.75*l))
        y = y+(g*a)[..., None]*.44+gc*a[..., None]*.16
    return np.clip(y, 0, 1)
