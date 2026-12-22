"""Sound design. Everything is synthesised, and placed from the same numbers that drive the animation."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'film'))
from engine import *; from timeline import starts
ST, _ = starts(); X = Mix(); R = np.random.default_rng(11)
def at(s, f=0.): return (ST[s][0]+f-1 if f else ST[s][0])/FPS                 # frame f of a shot is 1-based
def span(a, b=None): b = b or a; return at(a), (ST[b][0]+ST[b][1])/FPS
def env(n, a, r, sr=SR): e = np.ones(n); i, j = min(n, int(a*sr)), min(n, int(r*sr)); e[:i] *= .5-.5*np.cos(np.linspace(0, np.pi, i)); e[n-j:] *= .5+.5*np.cos(np.linspace(0, np.pi, j)); return e[:, None]
def put(bus, x, t, g=1., pan=0.): X.add(bus, x, t, g, pan)
def smoothn(n, rate, seed): r = np.random.default_rng(seed); k = int(n/SR*rate)+4; return np.interp(np.arange(n)/SR*rate, np.arange(k), r.random(k))
def cub(n, rate, seed): r = np.random.default_rng(seed); k = int(n/SR*rate)+5; from scipy.interpolate import CubicSpline; return np.clip(CubicSpline(np.arange(k), r.random(k))(np.arange(n)/SR*rate), 0, 1.2)
def modal(P, d, seed=0): t = T(d); r = np.random.default_rng(seed); x = sum(a*np.exp(-t/tau)*np.sin(2*np.pi*f*t+r.uniform(0, 6.28)*0) for f, a, tau in P); return x*np.minimum(1, t*2500)
# ------------------------------------------------------------ ambiences
def surf(d, seed=0, per=6.5, big=.5, near=.5):
    """waves: a rising wash, a break, a long hissing retreat"""
    n = int(d*SR); out = filt(noise(n, seed, 1.6), 40, 420)*.10*(1+.4*smoothn(n, .3, seed))[:, None]; r = np.random.default_rng(seed); t0 = -r.uniform(0, per)
    while t0 < d:
        L = per*r.uniform(.8, 1.3); m = int((L+2.5)*SR); u = np.arange(m)/SR; pk = L*.36; e = np.where(u < pk, (u/pk)**2.4, np.exp(-(u-pk)/(L*.26))); w = noise(m, r.integers(1 << 30)); lo = filt(w, 70, 700)*(e**1.2)[:, None]; hi = filt(w, 900, 9000)*(np.where(u < pk*1.03, (u/pk)**5, np.exp(-(u-pk)/(L*.34))))[:, None]; g = r.uniform(.6, 1.)*(1-np.exp(-u*3)); p = r.uniform(-.6, .6); y = (lo*.30*big+hi*.10*near)*g[:, None]*np.array([math.sqrt(.5-p/2), math.sqrt(.5+p/2)])*1.3; i = int(t0*SR); a, b = max(0, i), min(n, i+m); (b > a) and out.__setitem__(slice(a, b), out[a:b]+y[a-i:b-i]); t0 += L*r.uniform(.75, 1.05)
    return out
def lap(d, seed=0): 
    n = int(d*SR); o = np.zeros((n, 2)); r = np.random.default_rng(seed)
    for t0 in np.cumsum(r.exponential(.42, int(d*3))):
        if t0 > d-.4: break
        f0 = r.uniform(260, 700); q = T(r.uniform(.05, .14)); y = np.sin(2*np.pi*np.cumsum(f0*(1+1.2*q/q[-1]))/SR)*np.exp(-q/.035)*np.minimum(1, q*400)*r.uniform(.2, 1.)**2; i = int(t0*SR); p = r.uniform(-.8, .8); o[i:i+len(y)] += (y[:, None]*np.array([.5-p/2, .5+p/2])**.5)
    return o*.10
def wind(d, seed=0, lvl=lambda u: .6, howl=.4, f0=320):
    n = int(d*SR); w = 4096; h = 1024; x = noise(n+2*w, seed); win = np.hanning(w); out = np.zeros_like(x); fq = np.fft.rfftfreq(w, 1/SR); g1, g2, g3 = cub(n+2*w, .45, seed+1), cub(n+2*w, .8, seed+2), cub(n+2*w, 1.7, seed+3)
    for i in range(0, n+w, h):
        u = min(1, max(0, (i-w/2)/n)); L = lvl(u); s = L*(.55+.75*g1[i]); base = np.exp(-np.log2(np.maximum(fq, 20)/(170+260*s))**2/3.2); r1 = f0*(1+.9*g2[i]*L+.5*g1[i]); r2 = r1*2.35; res = np.exp(-((fq-r1)/(26+.07*r1))**2)+.5*np.exp(-((fq-r2)/(40+.08*r2))**2); air = np.exp(-np.log2(np.maximum(fq, 20)/(2200+1800*s))**2/1.6)*.16*s; out[i:i+w] += np.fft.irfft(np.fft.rfft(x[i:i+w]*win[:, None], axis=0)*((base*.8+air)*s**1.5*(.7+.5*g3[i])+howl*res*s**2*1.4)[:, None], w, axis=0)
    return out[w:w+n]*.16
def rain(d, heavy=.6, seed=0, wood=0.):
    n = int(d*SR); x = filt(noise(n, seed, .3), 500, 11000)*.055*heavy*(1+.25*smoothn(n, 2., seed))[:, None]+filt(noise(n, seed+1, 1.), 90, 700)*.03*heavy; r = np.random.default_rng(seed); K = int(d*(130+500*heavy)); o = np.zeros((n+4000, 2)); G = [modal([(f, 1, .004+.004*r.random()), (f*1.6, .4, .003)], .03, j)*(np.exp(-T(.03)/.006)) for j, f in enumerate(r.uniform(900, 5200, 40))]
    for i, k, a, p in zip(r.integers(0, n, K), r.integers(0, 40, K), r.random(K)**4, r.uniform(-1, 1, K)): y = G[k]*a; o[i:i+len(y), 0] += y*math.sqrt(.5-p/2); o[i:i+len(y), 1] += y*math.sqrt(.5+p/2)
    return x+o[:n]*.13
def crickets(d, seed=0): n = int(d*SR); t = np.arange(n)/SR; o = np.zeros((n, 2)); r = np.random.default_rng(seed)
def birds(d, seed=0, k=1.):
    """small far songbirds"""
    n = int(d*SR); o = np.zeros((n, 2)); r = np.random.default_rng(seed); t0 = r.uniform(.2, .8)
    while t0 < d-1.: 
        p = r.uniform(-.8, .8); f = r.uniform(2700, 4600); m = r.integers(3, 8)
        for j in range(m): q = T(r.uniform(.05, .11)); fr_ = f*(1+r.uniform(-.12, .12))*(1+r.uniform(-.2, .25)*q/q[-1]+.03*np.sin(2*np.pi*r.uniform(20, 40)*q)); y = np.sin(2*np.pi*np.cumsum(fr_)/SR)*np.maximum(0, np.sin(np.pi*q/q[-1]))**1.4*r.uniform(.4, 1); i = int((t0+j*r.uniform(.11, .16))*SR); y = y[:max(0, n-i)]; o[i:i+len(y)] += y[:, None]*np.array([.5-p/2, .5+p/2])**.5
        t0 += r.uniform(1., 2.4)
    return o*.02*k
def gull(seed=0, f=1000):
    r = np.random.default_rng(seed); L = []
    for j in range(r.integers(2, 5)): d = r.uniform(.22, .40)*(1+.3*(j == 0)); q = T(d); u = q/d; f0 = f*(.80+.42*np.sin(np.pi*np.minimum(1, u*1.25))**.7-.14*u)*(1+.012*np.sin(2*np.pi*31*q)); ph = 2*np.pi*np.cumsum(f0)/SR; y = sum(np.sin(h*ph)*np.exp(-((h*f-2600)/1700.)**2)*(1+.15*h) for h in range(1, 7)); y *= np.maximum(0, np.sin(np.pi*u))**.6; L += [y*.9**j, np.zeros(int(r.uniform(.05, .16)*SR))]
    y = np.concatenate(L); return y/np.abs(y).max()
# ------------------------------------------------------------ foley
def step_wood(v=.7, s=0): r = np.random.default_rng(s); k = r.uniform(.9, 1.12); x = modal([(92*k, 1., .07), (148*k, .8, .055), (233*k, .6, .04), (410*k, .35, .026), (760*k, .18, .014)], .3, s); sl = filt(noise(int(.05*SR), s)[:, 0], 700, 5200)*np.exp(-T(.05)/.009); x[:len(sl)] += sl*.30; return x*v
def flap(d=.26, v=.6, s=0, lo=90, hi=900): n = int(d*SR); u = np.linspace(0, 1, n); x = sweep_noise(d, lambda a: lo*(hi/lo)**(math.sin(math.pi*min(1, a*1.15)))**1.5, 1.1, s); return x*(np.sin(np.pi*u)**1.6*(1-.3*u))[:, None]*.32*v+filt(noise(n, s+1), 2500, 9000)*(np.sin(np.pi*u)**4)[:, None]*.018*v
def crunch(d=.14, v=.5, s=0, lo=900, hi=6500, dens=900): 
    r = np.random.default_rng(s); n = int(d*SR); o = np.zeros(n+600); 
    for i, a in zip((r.beta(1.4, 2.2, int(dens*d))*n).astype(int), r.random(int(dens*d))**2.5): m = r.integers(30, 260); o[i:i+m] += r.normal(0, 1, m)*np.exp(-np.arange(m)/(m*.25))*a
    return filt(o, lo, hi)*.34*v
def slap(v=1., s=0):
    """something flat and wet meets something feathered"""
    n = int(.22*SR); q = T(.22); w = noise(n, s); return (filt(w, 180, 1500)*(np.exp(-q/.022))[:, None]*.50+filt(w, 1500, 8000)*(np.exp(-q/.009))[:, None]*.42)*np.minimum(1, q*4000)[:, None]*v+(np.sin(2*np.pi*(150*q-160*q*q))*np.exp(-q/.045)*np.minimum(1, q*900))[:, None]*.34*v
def click(f=3800, tau=.006, v=.4, s=0): return modal([(f, 1, tau), (f*1.51, .6, tau*.7), (f*2.27, .35, tau*.5)], .05, s)*v*.25
def squeak(f0=1150, f1=1500, d=.2, v=.4, s=0):
    r = np.random.default_rng(s); q = T(d); u = q/d; f = f0+(f1-f0)*np.sin(np.pi*u*.8); f = f*(1+.02*np.interp(q, np.linspace(0, d, 9), r.normal(0, 1, 9))); ph = 2*np.pi*np.cumsum(f)/SR; y = np.sin(ph)+.5*np.sin(2*ph+.4)+.28*np.sin(3*ph)+.12*np.sin(4*ph); y *= (.72+.28*np.sin(2*np.pi*np.cumsum(38+18*u)/SR)); return y*(np.sin(np.pi*u)**.8)*v*.10
def creak(f=180, d=.5, v=.5, s=0):
    """stick-slip wood or leather: irregular pulse train through resonances"""
    r = np.random.default_rng(s); n = int(d*SR); o = np.zeros(n); t = 0.
    while t < d: i = int(t*SR); o[i:i+1] += r.uniform(.5, 1)*math.sin(math.pi*min(1, t/d))**.7; t += 1/(f*(.7+.5*math.sin(math.pi*t/d))*r.uniform(.85, 1.15))
    y = sum(sosfilt(butter(2, [c/1.12, c*1.12], 'band', fs=SR, output='sos'), o)*a for c, a in ((420, 1.), (860, .8), (1500, .5), (2600, .25))); return y/np.abs(y).max()*v*.22
def splash(v=1., s=0):
    d = 2.6; n = int(d*SR); q = T(d); r = np.random.default_rng(s); w = noise(n, s); x = filt(w, 60, 520)*(np.exp(-q/.16)*np.minimum(1, q*300))[:, None]*.9+filt(w, 500, 4200)*(np.exp(-q/.24)*np.minimum(1, q*90))[:, None]*.55+filt(w, 3000, 12000)*(np.exp(-q/.55)*np.minimum(1, q*14))[:, None]*.20; x[:int(.4*SR)] += (np.sin(2*np.pi*np.cumsum(120*np.exp(-T(.4)*7)+46)/SR)*np.exp(-T(.4)*9))[:, None]*.9
    for i in range(70): t0 = .12+r.exponential(.45); m = T(r.uniform(.03, .10)); f = r.uniform(380, 1700); y = np.sin(2*np.pi*np.cumsum(f*(1+.9*m/m[-1]))/SR)*np.exp(-m/.022)*r.uniform(.05, .22); i0 = int(t0*SR); p = r.uniform(-.7, .7); (i0+len(y) < n) and x.__setitem__(slice(i0, i0+len(y)), x[i0:i0+len(y)]+y[:, None]*np.array([.5-p/2, .5+p/2])**.5)
    return x*v*.7
def thunder(d=5., near=.6, s=0):
    n = int(d*SR); q = T(d); r = np.random.default_rng(s); w = noise(n, s, 1.8); e = np.zeros(n)
    for i in range(16): t0 = r.exponential(.55)*(1.1-near*.6); e += r.uniform(.3, 1)*np.where(q > t0, np.exp(-(q-t0)/r.uniform(.15, .9)), 0)*np.minimum(1, np.maximum(0, q-t0)*60)
    x = filt(w, 28, 300)*(e*np.exp(-q/d*2.2))[:, None]*.24
    if near > .3:
        c = noise(int(.9*SR), s+1); u = T(.9); ce = sum(r.uniform(.4, 1)*np.where(u > t0, np.exp(-(u-t0)/.018), 0) for t0 in np.sort(r.uniform(0, .16, 9)))+.5*np.exp(-u/.16); x[:len(c)] += filt(c, 160, 7500)*(ce*np.minimum(1, u*900))[:, None]*.16*near
    return x
def boom_wave(d=3.4, s=0): n = int(d*SR); q = T(d); w = noise(n, s, .8); return filt(w, 35, 900)*(np.exp(-q/.7)*np.minimum(1, q*70))[:, None]*.6+filt(w, 900, 9500)*(np.exp(-q/.9)*np.minimum(1, q*25))[:, None]*.40
def ride(d, v, surface='board', s=0, crank=None, tick=0., rattle=.4):
    """a rolling bicycle. v(u) m/s. tyre roar + surface grain + chain + loose metal"""
    n = int(d*SR); u = np.linspace(0, 1, n); vv = np.array([v(a) for a in np.linspace(0, 1, 200)]); V_ = np.interp(u, np.linspace(0, 1, 200), vv); r = np.random.default_rng(s); w = noise(n, s); dist = np.cumsum(V_)/SR; rot = 1+.22*np.sin(2*np.pi*dist/1.885); o = np.zeros((n, 2)); L = (V_/7.)**1.1
    band = dict(board=(110, 900, .30), gravel=(500, 5200, .20), snow=(500, 4200, .17), wet=(900, 9500, .22), leaf=(1200, 8500, .22), road=(250, 2200, .22), stone=(250, 2600, .24), water=(700, 6500, .12))[surface]; o += filt(w, band[0], band[1])*(band[2]*L*rot)[:, None]*.6
    sp_ = dict(board=.175, stone=.92, gravel=.045, snow=.05, leaf=.05, wet=.5, road=.4, water=.3)[surface]; K = np.floor(dist/sp_); hits = np.nonzero(np.diff(K))[0]
    for j, i in enumerate(hits):
        if surface == 'board': y = step_wood(.42*r.uniform(.5, 1), int(r.integers(12)))[:2600]*np.linspace(1, 0, 2600)
        elif surface == 'stone': y = step_wood(.30*r.uniform(.6, 1), int(r.integers(12)))[:3000]*np.linspace(1, 0, 3000)
        elif surface in ('gravel', 'snow', 'leaf'): y = crunch(.03, .5*r.random()**2, int(r.integers(1 << 20)), *((900, 7000) if surface != 'leaf' else (1600, 9500)), 1500)
        else: continue
        y = y[:max(0, n-i)]; p = r.uniform(-.3, .3); o[i:i+len(y)] += y[:, None]*np.array([.5-p/2, .5+p/2])**.5*min(1.2, .4+L[i])
    c = np.floor(dist/.052); ci = np.nonzero(np.diff(c))[0]                                                                   # chain links over the sprocket
    for i in ci[::1 if len(ci) < 900 else 2]: y = click(r.uniform(2600, 4200), .003, r.uniform(.2, .5)*rattle, 0)[:900]; y = y[:max(0, n-i)]; o[i:i+len(y)] += y[:, None]*.5
    for t0 in np.cumsum(r.exponential(.16/max(.1, rattle), int(d*40*rattle)+1)):
        if t0 > d-.1: break
        y = modal([(r.uniform(1400, 2600), 1, .02), (r.uniform(3000, 5200), .7, .012)], .09)*r.random()**3*.05*rattle; i = int(t0*SR); o[i:i+len(y)] += y[:, None]
    return o*env(n, .03, .05)
def pedals(shot, a, b, crank, f0=1000, v=.35, hard=.0):
    """a dry bottom bracket complains twice a turn"""
    k = None
    for f in np.arange(a, b, .25):
        h = math.floor(crank(f)/math.pi)
        if k is not None and h != k: put('foley', squeak(f0*R.uniform(.94, 1.06), f0*1.28*R.uniform(.95, 1.05), .16+hard, v*R.uniform(.7, 1.1), int(h) % 97), at(shot, f), 1., .05); put('foley', creak(150, .12, v*.5, int(h) % 31), at(shot, f), .5)
        k = h
def tk(v=.6, s=0): y = modal([(1975, .6, .018), (2756*1.9, .4, .010), (640, .8, .012), (5400, .3, .006)], .12, s); c = filt(noise(300, s)[:, 0], 1500, 8000)*np.exp(-np.arange(300)/50.); y[:300] += c*.16; return y*v*.4
def cloth(d, rate=9., v=.4, s=0): n = int(d*SR); r = np.random.default_rng(s); q = np.arange(n)/SR; g = np.maximum(0, np.sin(2*np.pi*np.cumsum(rate*(1+.4*(cub(n, 2., s)-.5)))/SR))**3; return filt(noise(n, s, .6), 180, 2600)*(g*(.4+.8*smoothn(n, 3., s)))[:, None]*.10*v
def breath(d=.8, v=.4, s=0, lo=350, hi=1300, out=True): n = int(d*SR); u = np.linspace(0, 1, n); x = sweep_noise(d, (lambda a: hi*(lo/hi)**a) if out else (lambda a: lo*(hi/lo)**a), 1.3, s); return x*(np.sin(np.pi*u**.6)**1.3)[:, None]*.12*v
def leather(v=.5, s=0): return creak(260, .22, v, s)
def pop(f=300, v=.5): q = T(.09); return np.sin(2*np.pi*np.cumsum(f*(1+2.2*q/q[-1]))/SR)*np.exp(-q/.028)*np.minimum(1, q*700)*v*.5
DING = bell(1975.53, 3.4); 
def ding(b_or_t, g=.5, pan=0., sec=False): put('ding', DING, b_or_t if sec else b_or_t*BEAT, g, pan)

# ================================================================= placement
# --- harbour, dawn
a, b = 0., span('S06')[1]; d = b-a+1.6; y = surf(d, 3, 7.5, .55, .40)*env(int(d*SR), 1.2, 1.6)+lap(d, 5)*env(int(d*SR), 1.5, 1.); put('amb', y, a, .80); put('amb', wind(d, 21, lambda u: .42, .10)*env(int(d*SR), 1.5, 1.6), a, .55)
for s, f, g, p, h in ((2, 14, .040, -.6, 950), (4, 95, .032, .5, 1080), (8, 210, .030, -.3, 900), (6, 470, .035, .7, 1020)): put('far', gull(s, h), f/FPS, g, p)
for k in range(9): put('far', flap(.75, .55, k, 70, 480), at('S01', 22+k*13+R.uniform(-3, 3)), .26, -.6+.10*k)                      # the flock crosses
for k in range(8): put('far', flap(.75, .7, 20+k, 70, 520), at('S02', 4+k*11+R.uniform(-2, 2)), .34, -.2+.12*k)
put('foley', creak(95, .8, .5, 3), at('S01', 60), .30, .4); put('foley', creak(120, .6, .5, 4), at('S02', 40), .30, .2); put('foley', breath(1.5, .5, 2), at('S02', 48), .5)
put('foley', cloth(3.5, 2.2, .5, 9), at('S02', 5), .7); put('foley', crunch(.05, .5, 3, 1500, 7000, 500), at('S03', 74), .40); put('foley', pop(520, .18), at('S03', 75), .5); put('foley', cloth(.5, 11, .4, 4), at('S03', 100), .5); put('foley', breath(.7, .35, 5, out=False), at('S03', 108), .45)
# sprint on the planks: contacts straight from the run cycle (3.3 strides a second)
for k in range(-2, 40):
    f = k*24/3.3/2
    if 1 <= f <= 60: put('foley', step_wood(.95, k % 9), at('S05', f), .62, .06*(-1)**k); put('foley', crunch(.03, .35, k, 900, 4000, 900), at('S05', f), .5)
    if 1 <= f < 24: put('foley', step_wood(.8, k % 9), at('S06', f), .34, -.15); put('far', step_wood(.5, k % 9), at('S06', f), .2, -.1)
for k in range(8): put('foley', flap(.30, .95, 40+k), at('S05', 2+k*9-3), .60)
for f, v in ((2, .6), (11, .7), (20, .8), (26, .9), (32, .9), (38, .8)): put('foley', flap(.24, v, 60+int(f)), at('S06', f-3), .42)
put('foley', cloth(.6, 12, .7, 7), at('S06', 42), .35); put('foley', pop(900, .2), at('S06', 41), .4); y = whoosh(.42, .85, 260, 1500, 9, (.05, .1)); put('foley', y, at('S06', 57)-.38, .30)
put('fx', splash(1., 6), at('S06', 57), .62, .08); put('far', splash(.8, 7), at('S06', 57.5), .30)
# --- card two: only wind is left
a = at('C2'); put('amb', wind(3.6, 31, lambda u: .5, .25)*env(int(3.6*SR), .8, .8), a-.3, .55)
# --- night
a, b = span('S07', 'S09'); d = b-a+.8; y = wind(d, 41, lambda u: .52+.12*math.sin(u*5), .28, 290)*env(int(d*SR), .7, .5); put('amb', y, a-.35, .85); put('amb', surf(d, 13, 8., .35, .15)*env(int(d*SR), .8, .6), a-.35, .40)
q = T(2.6); h = sum(np.sin(2*np.pi*86*k*q)*(1/k**1.1) for k in range(1, 12))*np.minimum(1, q*5)*np.minimum(1, (2.6-q)*2.2); put('far', filt(np.stack([h, h], 1), 60, 620), at('S07', 6), .055, -.4)              # a fog horn, a long way off
put('foley', creak(80, .7, .5, 12), at('S07', 30), .35, .5); put('foley', breath(1.6, .8, 14), at('S07', 58), .75); put('foley', cloth(.5, 24, .8, 15), at('S07', 38), .35); put('foley', cloth(.5, 24, .8, 16), at('S07', 95), .30)
put('fx', whoosh(1.7, .55, 90, 900, 17, (-.8, .8)), at('S08', 32)-.95, .30)
put('foley', crunch(.10, .6, 18, 700, 5000, 700), at('S08', 58), .55); put('foley', crunch(.16, .7, 19, 500, 3600, 900), at('S08', 66), .40, .2)
ding(56, .60)
for f in (68, 70, 71.5, 74, 76, 79, 83, 88): put('foley', click(4600+300*(f % 3), .003, .5, 0), at('S08', f), .42, .05)
put('foley', cloth(.35, 26, 1., 22), at('S09', 7), .8); put('foley', breath(.35, .7, 23, out=False), at('S09', 7), .7); put('foley', squeak(620, 760, .22, .28, 24), at('S09', 36), .38); put('foley', squeak(700, 560, .20, .24, 25), at('S09', 57), .34); put('foley', breath(.9, .4, 26), at('S09', 26), .5)
# --- he can pedal: the freewheel winds up under the card
b0, b1 = 68*BEAT, 70.9*BEAT; t = b0; k = 0
while t < b1: put('foley', click(3000+250*(k % 3), .005, .75, 0), t, .5*(.35+.65*(t-b0)/(b1-b0)), .1*(-1)**k); u = (t-b0)/(b1-b0); t += .17*(1-u)+.022; k += 1
ding(71, .74)
# --- first ride
gear, Rr = 2.1, .30; s10 = lambda f: .062*f+.00028*f*f; cr10 = lambda f: .4+s10(f)/Rr/gear
a, b = span('S10'); put('foley', ride(b-a, lambda u: (.062+.00056*75*u)*24, 'snow', 50, rattle=.8), a, .80); pedals('S10', 1, 75, cr10, 980, .55); put('amb', wind(b-a+.4, 51, lambda u: .5+.25*u, .1)*env(int((b-a+.4)*SR), .05, .3), a, .55)
for f in (8, 19, 31): put('foley', leather(.6, int(f)), at('S10', f), .45)
def world(s0, s1, y, g, pre=.10, post=.22, bus='amb'): a, b = span(s0, s1); d = b-a+pre+post; n = int(d*SR); z = y(d)[:n]; put(bus, z*env(len(z), pre*1.6, post*1.6), a-pre, g)
# --- coast
world('S11', 'S13', lambda d: surf(d, 61, 5.5, .9, .7), .70); world('S11', 'S13', lambda d: wind(d, 62, lambda u: .80, .08), .80)
for sh, g in (('S11', .25), ('S12', .75), ('S13', 1.)): a, b = span(sh); put('foley', ride(b-a, lambda u: 6.5, 'gravel', 63+int(g*4), rattle=.6 if sh != 'S13' else 1.), a, g*.75)
put('far', gull(71, 1000), at('S11', 20), .06, .6); put('foley', flap(.55, 1., 72, 80, 700), at('S12', 13), .70); put('foley', flap(.5, .7, 73, 80, 600), at('S12', 34), .40); put('foley', cloth(2.5, 10, .8, 74), at('S12', 1), .6); put('foley', flap(.4, .8, 75, 90, 800), at('S12', 53), .45); pedals('S13', 1, 30, lambda f: .4+(60+6.4*f/24)/Rr/3.4, 1250, .22)
# --- forest
world('S14', 'S15', lambda d: wind(d, 81, lambda u: .55, .05, 420), .60); world('S14', 'S15', lambda d: filt(noise(int(d*SR), 82), 2200, 9000)*(.012+.02*smoothn(int(d*SR), 1.2, 83))[:, None], .8); world('S14', 'S15', lambda d: birds(d, 84), .7, bus='far')
for sh, g in (('S14', .8), ('S15', .8)): a, b = span(sh); put('foley', ride(b-a, lambda u: 6., 'leaf', 85, rattle=.45), a, g)
put('fx', whoosh(.9, .62, 300, 5000, 86, (.5, -.8)), at('S14', 52)-.55, .34); put('fx', slap(1., 87), at('S15', 17), 1.25, .1); put('foley', crunch(.06, 1., 87, 900, 7000, 1800), at('S15', 17), 1.6); put('foley', cloth(.62, 17, 1.6, 88), at('S15', 36), 1.); 
for i in range(9): put('foley', pop(170+24*(i % 3), .32), at('S15', 37+i*1.45), .55, .25*(-1)**i)
put('foley', whoosh(.4, .3, 600, 5000, 89, (0, .7)), at('S15', 47), .22)
# --- desert
world('S16', 'S17', lambda d: wind(d, 91, lambda u: .70-.25*u, .22, 210), .80); a, b = span('S16'); put('foley', ride(b-a, lambda u: 6., 'gravel', 92, rattle=.4), a, .45); a, b = span('S17'); put('foley', ride(b-a, lambda u: 2.6, 'gravel', 93, rattle=.8), a, .8)
q = T(b-a+.3); cic = filt(noise(len(q), 94), 4300, 7600)*(.5+.5*np.sign(np.sin(2*np.pi*46*q))*np.minimum(1, .3+.7*np.sin(2*np.pi*.9*q)**2))[:, None]*.022; put('amb', cic*env(len(q), .08, .3), a, .8)
for i in range(int(45/24*8.4)): put('foley', filt(noise(int(.075*SR), 95+i, .8), 160, 1100)*np.sin(np.linspace(0, np.pi, int(.075*SR)))[:, None]**1.5*.16, at('S17', 1+i*2.856), .80)              # the pouch flutter, 8.4 a second
for i in range(7): put('foley', click(3900, .003, .6), at('S17', 3+i*6.98), .30, .3)
pedals('S17', 1, 45, lambda f: .4+(30+2.6*f/24)/Rr/2.2, 1060, .50)
# --- city
world('S18', 'S19', lambda d: rain(d, .55, 101), .90); q = T(span('S18', 'S19')[1]-span('S18')[0]+.3); hum = sum(np.sin(2*np.pi*120*k*q+k)*(1/k**.9) for k in range(1, 22, 1)); hum = filt(np.stack([hum, np.roll(hum, 90)], 1), 200, 4200)*(.72+.28*np.interp(q, np.arange(0, 9, .07), np.random.default_rng(5).random(129) > .12))[:, None]
put('amb', hum*env(len(q), .1, .3), at('S18')-.05, .012); put('amb', hum[:int(2.7*SR)]*env(int(2.7*SR), .15, .3), at('S19'), .016); put('amb', filt(noise(len(q), 103, 1.6), 40, 260)*env(len(q), .2, .3), at('S18')-.1, .055); a, b = span('S18'); put('foley', ride(b-a, lambda u: 3.6, 'wet', 104, rattle=.4), a, .75); put('foley', ride(1.1, lambda u: 2.2*(1-u)+.05, 'wet', 105, rattle=.5), at('S19'), .6); put('foley', creak(320, .22, .5, 106), at('S19', 20), .3)
put('foley', pop(210, .8), at('S19', 45), .75); put('foley', breath(.9, .6, 107, out=False), at('S19', 13), .5); 
ding(117, .66)
# --- mountain
world('S21', 'S21', lambda d: wind(d, 111, lambda u: 1.12, .60, 380), 1.05); a, b = span('S21'); put('foley', ride(b-a, lambda u: 1.6, 'snow', 112, rattle=.7), a, 1.); pedals('S21', 1, 60, lambda f: .4+(8+1.25*f/24)/Rr/1.7, 900, .7, .1); put('foley', cloth(2.5, 15, 1.7, 113), a, .9)
for f in (10, 26, 42, 56): put('foley', breath(.5, .9, 114+f), at('S21', f), .75)
world('S22', 'S22', lambda d: wind(d, 121, lambda u: .95, .35, 260), .95)
# --- salt flats: after all that, almost nothing
world('S23', 'S24', lambda d: wind(d, 131, lambda u: .30, .05, 240), .50, .4, .6)
a, b = span('S23'); y = ride(b-a, lambda u: 2.6, 'water', 132, rattle=.15); put('foley', y, a, .55); put('foley', lap(b-a, 133), a, 1.1); put('foley', lap(3.6, 134), at('S24', 4), .45); put('foley', breath(1.4, .5, 135, out=False), at('S24', 36), .5); put('foley', breath(1.8, .45, 136), at('S24', 72), .5); put('foley', cloth(.5, 9, .4, 137), at('S24', 68), .5)
# --- storm
a, b = at('S25')-.9, at('S29', 13); d = b-a+.1; n = int(d*SR); r_ = np.clip(np.linspace(0, 1, n)*6, 0, 1)[:, None]; y = surf(d, 141, 3.6, 1.7, 1.)*1.0+filt(noise(n, 142, 1.5), 35, 260)*.17+rain(d, 1., 143)*1.0+wind(d, 144, lambda u: 1.05, .42, 300)*.9; put('storm', y*r_*env(n, .5, .03), a, .85)
from math import isclose
for sh, f, nr, g in (('S25', 9, .95, 1.55), ('S25', 40, .2, .75), ('S26', 17, .8, .95), ('S27', 26, .5, .8), ('S28', 12, .7, .7), ('S29', 3, .5, .8)): put('fx', thunder(4.2, nr, int(f)+7), at(sh, f)+.05*(1-nr), g*.75, R.uniform(-.4, .4))
for sh in ('S26', 'S28'): a, b = span(sh); put('foley', ride(b-a, lambda u: 2.4, 'stone', 145, rattle=1.2), a, .85); put('foley', cloth(b-a, 17, 2., 146), a, .9)
put('foley', cloth(.62, 31, 1.6, 147)*np.linspace(.4, 1, int(.62*SR))[:, None], at('S28', 1), .9); put('fx', slap(.8, 148), at('S28', 13), .95, .1); put('foley', crunch(.10, 1., 148, 1200, 9500, 2200), at('S28', 13)-.02, 2.2); put('fx', whoosh(1.15, .12, 260, 3400, 149, (0, .8)), at('S28', 13)-.05, .85); put('foley', cloth(.9, 21, 1.6, 150)*np.linspace(1, 0, int(.9*SR))[:, None]**1.5, at('S28', 14), 1.5); put('foley', breath(.6, 1., 149, out=False), at('S28', 16), .7)
n = int(3.2*SR); y = filt(noise(n, 151, 1.1), 40, 1500)*(np.linspace(0, 1, n)**2.2)[:, None]*.42; put('storm', y*env(n, .2, .03), at('S29', 13)-3.2, .9)                                                 # the wave gathers
put('fx', boom_wave(3.6, 152), at('S29', 13), .95); n = int(2.6*SR); q = T(2.6); y = filt(noise(n, 153, 1.4), 35, 330)*(np.exp(-q/.8)*np.minimum(1, q*3))[:, None]*.55
for i in range(26): t0 = R.uniform(.1, 2.); y0 = pop(R.uniform(90, 260), R.uniform(.05, .2)); i0 = int(t0*SR); y[i0:i0+len(y0)] += y0[:, None]
put('fx', y, at('black1')-.02, .80)                                                                                                                                                                       # under water, then nothing
# --- the morning after
a, b = at('S30')-.55, span('S33')[1]; d = b-a; put('amb2', surf(d, 161, 8.5, .40, .55)*env(int(d*SR), 1.6, .5), a, .62); put('amb2', wind(d, 162, lambda u: .34+.22*max(0, u-.7)/.3, .06)*env(int(d*SR), 1.2, .5), a, .5)
wa = lambda f: 9.*(1-math.exp(-(f+18)/46.)); k = None
for f in np.arange(1, 150, .1):
    h = math.floor(wa(f)/(2*np.pi/13))
    if k is not None and h != k: put('foley', click(2500, .009, .9, 0), at('S30', f), .55, .15); put('foley', click(5200, .003, .5, 0), at('S30', f)+.012, .35, .15)
    k = h
put('foley', squeak(760, 820, .5, .14, 163), at('S30', 52), .4, .15); put('foley', breath(1.7, .9, 164), at('S31', 40), .85); put('foley', breath(.9, .5, 165, out=False), at('S31', 14), .5); put('foley', cloth(.4, 8, .5, 166), at('S31', 62), .5)
for f in (24, 33): put('foley', tk(.9, 1), at('S32', f), .85); put('foley', crunch(.05, .5, 167+f, 900, 5000, 700), at('S32', f)+.02, .4)
put('foley', cloth(.6, 7, .6, 168), at('S32', 50), .5); put('foley', crunch(.20, .5, 169, 700, 4200, 500), at('S32', 60), .35)
ding(181, .70)
for f in (81, 83, 85, 88, 92, 96): put('foley', click(4700, .003, .5, 0), at('S32', f), .42, .05)
put('foley', breath(.45, .7, 171, out=False), at('S33', 7), .6); put('foley', cloth(.7, 14, 1.1, 172), at('S33', 46), .8); put('far', gull(173, 1000), at('S33', 40), .045, -.5); put('foley', breath(1., .7, 174, out=False), at('S33', 50), .6)
# --- resolve: hand, foot, eyes
put('foley', leather(1.2, 181), at('S34', 5), 1.); put('foley', step_wood(.6, 4)[:5000], at('S34', 7), .9); put('foley', step_wood(1., 5), at('S35', 6), 1.); put('foley', click(1900, .02, 1.2), at('S35', 6), .9); put('foley', leather(.9, 182), at('S35', 7), .6); put('foley', breath(.8, .9, 183, out=False), at('S36', 4), .6)
# --- the ramp
a = at('S37'); b = at('F1'); world('S37', 'S38', lambda d: wind(d, 191, lambda u: .75+.35*u, .12, 330), .80, .05, .05); put('foley', ride(b-a, lambda u: 7.+10*u*.9, 'board', 192, rattle=1.), a, .62)
for i, (sh, sf) in enumerate((('F1', 'gravel'), ('F2', 'gravel'), ('F3', 'wet'), ('F4', 'snow'))): put('fx', whoosh(.60, .5, 200, 4200, 193+i, ((-.8, .8), (.8, -.8))[i % 2]), at(sh)-.30, .55); put('foley', ride(.625, lambda u: 9., sf, 197+i, rattle=.8), at(sh), .7)
a, b = at('S38'), at('S39', 34); put('foley', ride(b-a, lambda u: 10.5, 'board', 201, rattle=1.1), a, .72); put('fx', flap(.85, 1.6, 202, 70, 900), at('S38', 15), 1.7); put('fx', whoosh(1.2, .5, 180, 2600, 204, (-.5, .5)), at('S38', 27)-.6, .55); put('foley', cloth(2.4, 16, 1.3, 203), at('S38', 1), .7)
a, b = at('S39', 34), at('black2'); d = b-a; n = int(d*SR); put('amb2', wind(d, 211, lambda u: .62+.3*u, .10, 220)*env(n, .12, .02), a, .85); put('fx', whoosh(1.5, .22, 70, 700, 212, (0, .2)), a-.28, .62)
t = 0.; k = 0
while t < d-.1: put('foley', click(1500, .016, .8, 0), a+t, .42*(1-.5*t/d), .1); t += .085+.03*t; k += 1                                                                                                      # freewheel, slowed down
put('foley', cloth(d-.05, 4.2, 1.5, 213)*env(int((d-.05)*SR), .3, .02), a, .9)
# --- title and stinger
a, b = span('TITLE', 'C9'); d = b-a; put('amb2', wind(d, 221, lambda u: .42, .06, 260)*env(int(d*SR), .6, .8), a, .50)
a = at('S40')-.4; d = 150/24+.4+1.6; n = int(d*SR); put('amb2', wind(d, 231, lambda u: .32, .03, 420)*env(n, .5, 1.6), a, .45); put('far', birds(d, 232)*env(n, .3, 1.6), a, 1.0); put('amb2', filt(noise(n, 233), 3000, 9000)*.006*env(n, .5, 1.5), a, .8)
for k in range(5): f = 5+30*k; put('foley', squeak(880, 1240, .42, .62, 234+k % 3), at('S40', f+6), .95, .05); put('foley', creak(130, .5, .7, 240+k), at('S40', f+8), .65, .0); put('foley', crunch(.40, .5, 250+k, 700, 5200, 260), at('S40', f+5), .50); put('foley', breath(.62, .9, 255+k), at('S40', f+20), .60)
f = 1.
while f < 96: put('foley', click(4300+260*(int(f*3) % 3), .003, .55, 0), at('S40', f), .30*min(1., .4+f/60), -.45+.0085*f); f += R.uniform(1.5, 2.3)
ding(233, .62, .22); put('foley', breath(1.1, 1.1, 261), at('S40', 114), .85); ding(238, .40)
if __name__ == '__main__': assert all(np.isfinite(v).all() for v in X.st.values()); np.savez(sys.argv[1], **X.st); [print(f'{k:6s} peak {np.abs(v).max():.2f}') for k, v in X.st.items()]
