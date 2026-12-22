"""Orchestral sampler + hall + trailer synthesis. 48 kHz stereo float."""
import numpy as np, json, os, re, math, glob, functools
from fractions import Fraction
from scipy.signal import resample_poly, fftconvolve, butter, sosfilt, sosfiltfilt
from bank import SR, IDX, VS, load
BEAT = 60/96.; FPS = 24.; LEN = 150.; TAIL = 6.; NS = int((LEN+TAIL)*SR)
OFF = dict(svln=0, harp=0, upr=0, piano=0)
SHORT = {'vln_spic', 'vln_pizz', 'vla_spic', 'vla_pizz', 'vc_spic', 'vc_pizz', 'cb_spic', 'cb_pizz', 'horn_st', 'tbn_st', 'tuba_st', 'tpt_st', 'fl_st', 'cl_st', 'bsn_st', 'harp', 'glock', 'marimba', 'xylo', 'upr', 'piano'}
LV = {'ppp': 0, 'pp': 1, 'p': 2, 'mp': 3, 'mf': 4, 'f': 5, 'ff': 6, 'fff': 7}
NN = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def N(s):
    if not isinstance(s, str): return s
    m = re.match(r'([A-G])(#|b)?(-?\d)$', s); return NN[m[1]]+{'#': 1, 'b': -1, None: 0}[m[2]]+12*(int(m[3])+1)
def hz(m): return 440*2**((m-69)/12.)
def db(x): return 10**(x/20.)
BANK = {}
for r in json.load(open(IDX)):
    if 'nom' not in r: continue
    k = r['k']; o = r['nom']+OFF.get(k, 12); c = r['cand'].get(str(o)); c = 0. if c is None or abs(c[1]) > 60 else c[1]; c = 0. if k in ('piano', 'upr') and not 44 < o < 92 else c; r['m'] = o+c/100.; v = r['vel']; r['v'] = LV[v] if v in LV else int(v) if v else 1; BANK.setdefault(k, []).append(r)
@functools.lru_cache(700)
def raw(fn): return load(fn)
@functools.lru_cache(4000)
def level(fn, on, short):
    x = raw(fn)[on:on+int((.5 if short else 3.)*SR)].mean(1); h = 1200; e = np.sqrt(np.convolve(x*x, np.ones(h)/h, 'same')+1e-12); return float(e.max() if short else np.percentile(e, 75))
_rr = {}
def pick(k, m, vel):
    B = BANK[k]; L = sorted({r['v'] for r in B}); want = L[int(round(min(1, max(0, vel))*(len(L)-1)))]; C = [r for r in B if r['v'] == want]; d = min(abs(r['m']-m) for r in C); d2 = min(abs(r['m']-m) for r in B)
    if d > d2+2.5: C = B; d = d2
    C = [r for r in C if abs(r['m']-m) < d+.7]; i = _rr.get((k, round(m)), 0); _rr[(k, round(m))] = i+1; return C[i % len(C)]
def play(r, m, need, st=0.):
    """sample r at pitch m, `need` seconds, starting `st` s after its onset"""
    q = 2**((m-r['m'])/12.); a = max(0, r['on']+int(st*SR*1.)-240); x = raw(r['fn'])[a:a+int((need+.05)*SR*q)+600]; fr = Fraction(1/q).limit_denominator(240)
    return x if fr == 1 else resample_poly(x, fr.numerator, fr.denominator, axis=0).astype('float32')
class Mix:
    def __init__(s): s.st = {}; s.rng = np.random.default_rng(7)
    def bus(s, n):
        if n not in s.st: s.st[n] = np.zeros((NS, 2), 'float32')
        return s.st[n]
    def add(s, bus, x, t, g=1., pan=0.):
        i = int(round(t*SR)); b = s.bus(bus)
        if x.ndim == 1: x = np.stack([x, x], 1)
        if i < 0: x = x[-i:]; i = 0
        n = min(len(x), NS-i)
        if n <= 0: return
        gl, gr = g*min(1., 1-pan)**.5*(1 if pan < 0 else 1), g*min(1., 1+pan)**.5; b[i:i+n, 0] += x[:n, 0]*gl; b[i:i+n, 1] += x[:n, 1]*gr
    def note(s, bus, k, m, b, d, vel=.6, g=0., pan=0., att=None, rel=None, exp=None, st=None, human=.006, sec=False, layer=None, det=0.):
        """b, d in beats (seconds if sec). exp: [(0..1, gain dB)...]"""
        m = N(m)+det; short = k in SHORT; t = b if sec else b*BEAT; dur = d if sec else d*BEAT; t += s.rng.normal(0, human)*(b > 0); r = pick(k, m, vel if layer is None else layer); q = 2**((m-r['m'])/12.)
        rel = rel if rel is not None else (.25 if short else .30); att = att if att is not None else (.002 if short else .07); st = st if st is not None else (0. if short else min(.35, r['att']*.40)); lv = level(r['fn'], r['on'], short); G = db(g+s.rng.normal(0, .5))*(.10/max(lv, 1e-5))*(max(vel, .03)**1.35)
        need = dur+rel; av = (len(raw(r['fn']))-r['on'])/SR/q-st-.15
        if short or av >= need: x = play(r, m, need, st)
        else:                                           # re-bow with long equal-power crossfades
            seg = max(1.2, av-.1); xf = min(.55, seg*.3); x = np.zeros((int((need+.2)*SR), 2), 'float32'); p = 0.; i = 0
            while p < need:
                rr = pick(k, m, vel if layer is None else layer); y = play(rr, m, seg, st if i == 0 else st+.12); y = y*(lv/max(level(rr['fn'], rr['on'], short), 1e-5)); n = len(y); e = np.ones(n); f = int(xf*SR); f = min(f, n//2)
                if i: e[:f] *= np.sin(np.linspace(0, np.pi/2, f))
                e[-f:] *= np.cos(np.linspace(0, np.pi/2, f)); a = int(p*SR); z = min(n, len(x)-a); 
                if z <= 0: break
                x[a:a+z] += y[:z]*e[:z, None]; p += n/SR-xf; i += 1
        n = min(len(x), int(need*SR)); x = x[:n].copy(); a = max(1, int(att*SR)); e = np.ones(n); a = min(a, n); e[:a] = .5-.5*np.cos(np.linspace(0, np.pi, a)); c = min(n, int(rel*SR)); e[n-c:] *= .5+.5*np.cos(np.linspace(0, np.pi, c))
        if exp: u = np.linspace(0, need/max(dur, 1e-3), n); e *= db(np.interp(u, [q_[0] for q_ in exp], [q_[1] for q_ in exp]))
        s.add(bus, x*e[:, None], t-(.005 if short else .02), G, pan); return r
    def mel(s, bus, k, b, txt, vel=.6, leg=.12, **kw):
        """'A4:1 D5:1.5 r:1 E5+G5:.5' ; ! accents, ~ softer"""
        for w in txt.split():
            n, _, d = w.partition(':'); d = float(d or 1); ac = 1.18 if '!' in n else .8 if '~' in n else 1.; n = n.strip('!~')
            if n != 'r':
                for p in n.split('+'): s.note(bus, k, p, b, d+(leg if k not in SHORT else 0), min(1., vel*ac), **kw)
            b += d
        return b
    def chord(s, bus, k, notes, b, d, vel=.5, **kw):
        for p in notes.split() if isinstance(notes, str) else notes: s.note(bus, k, p, b, d, vel, **kw)
# ---------------------------------------------------------------- percussion one-shots
@functools.lru_cache(300)
def hit(path):
    x = load(path); m = np.abs(x).max(1); on = int(np.argmax(m > m.max()*.06)); return x[max(0, on-96):]/max(m.max(), 1e-6)
def find(sub, pat): return sorted(p for p in glob.glob(f'{VS}/{sub}/**/*.wav', recursive=True) if re.search(pat, os.path.basename(p)))
P1 = 'VSCO 1 Percussion'
KIT = {k: v for k, v in dict(
 big=[find(P1+'/drums/other/ethnic/giant', r'Mallet_hit_(f|mf)_'), find(P1+'/drums/other/ethnic/giant', r'Mallet_hit_ff_')], stick=[find(P1+'/drums/other/ethnic/giant', r'Sticks_hit_(p|mp)_'), find(P1+'/drums/other/ethnic/giant', r'Sticks_hit_(mf|f)_'), find(P1+'/drums/other/ethnic/giant', r'Sticks_hit_(f|fff)_')], hand=[find(P1+'/drums/other/ethnic/giant', r'Hand_hit_(pp|p)_'), find(P1+'/drums/other/ethnic/giant', r'Hand_hit_(mp|f)_'), find(P1+'/drums/other/ethnic/giant', r'Hand_hit_ff_')],
 rim=[find(P1+'/drums/other/ethnic/giant', r'rimshot')], bd=[find(P1+'/drums/bass', r'bdrum_(pp|p|mp)_\d'), find(P1+'/drums/bass', r'bdrum_(f|ff)_'), find(P1+'/drums/bass', r'bdrum_fff_')], ten=[find(P1+'/drums/tenor/tenor_lower', r'_(p|mp)_'), find(P1+'/drums/tenor/tenor_lower', r'_mf_'), find(P1+'/drums/tenor/tenor_lower', r'_(ff|f)_'), find(P1+'/drums/tenor/tenor_lower', r'_fff_')], tenh=[find(P1+'/drums/tenor/tenor_higher', r'_(p|mp|pp)_'), find(P1+'/drums/tenor/tenor_higher', r'_(mf|f)_'), find(P1+'/drums/tenor/tenor_higher', r'_(ff|fff)_')],
 sn=[find('Percussion', r'Snare2-HitSN_v1'), find('Percussion', r'Snare2-HitSN_v3'), find('Percussion', r'Snare2-HitSN_v5'), find('Percussion', r'Snare2-HitSN_v7'), find('Percussion', r'Snare2-HitSN_v9')], crash=[find(P1+'/varMetal/Cymbals/clash', r'mp_loose|pp_loose'), find(P1+'/varMetal/Cymbals/clash', r'ff_loose'), find(P1+'/varMetal/Cymbals/clash', r'fff_loose')], susp=[find(P1+'/varMetal/Cymbals/susp', r'softmall_(p|mp)\.'), find(P1+'/varMetal/Cymbals/susp', r'softmall_(f|ff)\.')], gong=[find(P1+'/varMetal/Gong', r'gong_hit_(mp|p)\.'), find(P1+'/varMetal/Gong', r'gong_hit_(mf|f)\.'), find(P1+'/varMetal/Gong', r'gong_hit_(ff|fff)\.')],
 tamb=[find('Percussion', r'Tamb1-Hit_v1'), find('Percussion', r'Tamb1-Hit_v2')], conga=[find('Percussion', r'Conga-HitN_v1'), find('Percussion', r'Conga-HitN_v2'), find('Percussion', r'Conga-HitN_v3')], quinto=[find('Percussion', r'Quinto-HitN_v1'), find('Percussion', r'Quinto-HitN_v2'), find('Percussion', r'Quinto-HitN_v3')], log=[find('Percussion', r'LogDrumLo_MedM_v[12]'), find('Percussion', r'LogDrumLo_MedM_v3')], logh=[find('Percussion', r'LogDrumHi_MedM_v[12]'), find('Percussion', r'LogDrumHi_MedM_v3')], shak=[find(P1+"/varWood/Camo's Shaker", r'.')], tri=[find(P1+'/varMetal/triangle/1', r'.')], ratch=[find('Percussion', r'Ratchet1-Crank')], anvil=[find('Percussion', r'Anvil_Hit1_v[23]')], clave=[find('Percussion', r'Claves1_Hit_v2')], btree=[find('Percussion', r'BellTree')], sleigh=[find('Percussion', r'Sleighbells')]).items()}
KIT = {k: [l for l in v if l] for k, v in KIT.items()}
def drum(M, k, b, vel=.7, g=0., pan=0., bus='perc', pitch=0., dec=None, sec=False, human=.004):
    L = KIT[k]; l = L[int(round(min(1, vel)*(len(L)-1)))]; i = _rr.get(('d', k), 0); _rr[('d', k)] = i+1; x = hit(l[i % len(l)])
    if pitch: q = Fraction(2**(-pitch/12.)).limit_denominator(120); x = resample_poly(x, q.numerator, q.denominator, axis=0).astype('float32')
    if dec: n = min(len(x), int(dec*SR)); x = x[:n]*(np.cos(np.linspace(0, np.pi/2, n))**1.5)[:, None]
    M.add(bus, x, (b if sec else b*BEAT)+M.rng.normal(0, human)-.002, .5*db(g)*vel**1.4, pan)
_TP = None
def timp(M, m, b, vel=.7, g=0., bus='perc', pan=-.05, dec=None):
    """timpani, tuned by measuring the principal mode of each drum"""
    global _TP; m = N(m)
    if _TP is None:
        _TP = []
        for p in find('Percussion/Timpani', r'Hit'):
            x = hit(p).mean(1)[2400:2400+SR]; S = np.abs(np.fft.rfft(x*np.hanning(len(x)), 1 << 18)); f = np.arange(len(S))*SR/(1 << 18); w = (f > 60) & (f < 260); _TP.append((69+12*math.log2(f[w][np.argmax(S[w])]/440), int(re.search(r'_v(\d)', p)[1]), p))
    L = [t for t in _TP if (t[1] >= 3) == (vel > .5)]; i = _rr.get(('t', m), 0); _rr[('t', m)] = i+1; L = sorted(L, key=lambda t: abs(t[0]-m)); r = L[i % min(2, len(L))]; q = Fraction(2**((r[0]-m)/12.)).limit_denominator(160); x = resample_poly(hit(r[2]), q.numerator, q.denominator, axis=0).astype('float32')
    if dec: n = min(len(x), int(dec*SR)); x = x[:n]*(np.cos(np.linspace(0, np.pi/2, n))**1.5)[:, None]
    M.add(bus, x, b*BEAT-.002, .5*db(g)*vel**1.4, pan)
# ---------------------------------------------------------------- synthesis
def T(d): return np.arange(int(d*SR))/SR
def filt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x, axis=0)
    return x
def noise(n, seed=0, col=0.):
    x = np.random.default_rng(seed).normal(0, 1, (n, 2)); 
    if col: X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(n, 1/SR); X *= (np.maximum(f, 20)/1000.)[:, None]**(-col/2.); x = np.fft.irfft(X, n, axis=0)
    return x/np.std(x)
def sweep_noise(d, fc, q=1.2, seed=0):
    """noise through a moving band-pass, by STFT shaping. fc(t in 0..1) -> Hz"""
    n = int(d*SR); w = 2048; h = 512; x = noise(n+w*2, seed); win = np.hanning(w); out = np.zeros_like(x); f = np.fft.rfftfreq(w, 1/SR)
    for i in range(0, n+w, h):
        c = fc(min(1., max(0., (i-w/2)/max(n, 1)))); g = np.exp(-.5*(np.log2(np.maximum(f, 10)/c)*q)**2); out[i:i+w] += np.fft.irfft(np.fft.rfft(x[i:i+w]*win[:, None], axis=0)*g[:, None], w, axis=0)
    out = out[w//2:w//2+n]; return out/(np.sqrt(np.mean(out**2))+1e-9)
def sub(f0, f1, d, k=5., drive=1.6):
    t = T(d); f = f1+(f0-f1)*np.exp(-k*t); x = np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.6/d)*np.minimum(1, t*220); return np.tanh(x*drive)/math.tanh(drive)
def saws(m, d, n=7, spread=11., bright=lambda t: 900., seed=0):
    t = T(d); r = np.random.default_rng(seed); L = np.zeros((len(t), 2)); f = hz(m)
    for i in range(n):
        c = (i-(n-1)/2)/max(1, (n-1)/2)*spread; ff = f*2**(c/1200.); ph = r.random(); v = np.zeros(len(t))
        for h in range(1, int(min(60, 9000/ff))+1): v += np.sin(2*np.pi*h*(ff*t+ph))/h
        p = (i/(n-1)-.5)*1.5 if n > 1 else 0.; L[:, 0] += v*math.sqrt(max(0, .5-p/2)); L[:, 1] += v*math.sqrt(max(0, .5+p/2))
    L /= n**.5; w = 2048; h = 512; out = np.zeros((len(t)+w*2, 2)); X = np.pad(L, ((w, w), (0, 0))); win = np.hanning(w); fq = np.fft.rfftfreq(w, 1/SR); nrm_ = 2.
    for i in range(0, len(X)-w, h): c = bright(max(0., (i-w/2)/SR)); g = 1/np.sqrt(1+(fq/c)**6); out[i:i+w] += np.fft.irfft(np.fft.rfft(X[i:i+w]*win[:, None], axis=0)*g[:, None], w, axis=0)/nrm_
    return out[w:w+len(t)]
def bell(f=1975.53, d=3.2, seed=1, bright=1.):
    """Ding. Modal synthesis of a small brass dome: doublet partials so it shimmers, plus the clapper's click."""
    t = T(d); P = [(1., 1., 1.05, 1.1), (1.003, .55, 1.0, .0), (2.09, .22, .55, 0), (2.756, .50*bright, .62, .6), (2.763, .28*bright, .6, 0), (4.12, .16*bright, .30, 0), (5.404, .24*bright, .24, .4), (7.1, .08*bright, .12, 0), (8.93, .10*bright, .09, 0), (.5, .07, .5, 0)]; r = np.random.default_rng(seed); L = np.zeros((len(t), 2))
    for k, a, tau, _ in P:
        if f*k > 21000: continue
        ph = r.uniform(0, 6.28); e = np.exp(-t/tau)*np.minimum(1, t*3500); p = r.uniform(-.25, .25); s = a*e*np.sin(2*np.pi*f*k*t+ph); L[:, 0] += s*(1-p); L[:, 1] += s*(1+p)
    c = noise(int(.006*SR), 3)*np.exp(-np.linspace(0, 6, int(.006*SR)))[:, None]; L[:len(c)] += filt(c, 3000)*.28; return L/np.abs(L).max()
def braam(m, d=3.2, seed=0): t = T(d); x = saws(m, d, 9, 14, lambda s: 180+1500*math.exp(-((s-.28)/.42)**2)+300*math.exp(-s), seed)+.8*saws(m-12, d, 5, 8, lambda s: 140+500*math.exp(-s*1.6), seed+1); e = np.minimum(1, t/.05)*np.exp(-np.maximum(0, t-d*.35)/(d*.22)); x = np.tanh(x*1.6)*e[:, None]; return x/np.abs(x).max()
def whoosh(d=1.2, peak=.6, lo=180, hi=3800, seed=0, pan=(-.7, .7)):
    n = int(d*SR); u = np.linspace(0, 1, n); x = sweep_noise(d, lambda a: lo*(hi/lo)**(math.exp(-((a-peak)/.28)**2)), 1.0, seed); e = np.where(u < peak, (u/peak)**2.6, np.maximum(0, (1-u)/(1-peak))**1.7); p = np.interp(u, [0, 1], pan); return x*e[:, None]*np.stack([np.sqrt(.5-p/2), np.sqrt(.5+p/2)], 1)*.35
def riser(d, seed=0, lo=220, hi=6500): n = int(d*SR); u = np.linspace(0, 1, n); x = sweep_noise(d, lambda a: lo*(hi/lo)**(a**1.4), 1.5, seed)*.30; t = u*d; f = 110*2**(2.*u**1.6); s = np.sin(2*np.pi*np.cumsum(f)/SR)+.6*np.sin(2*np.pi*np.cumsum(f*1.5033)/SR); trem = .65+.35*np.sin(2*np.pi*np.cumsum(5+11*u**2)/SR); return (x+.10*np.stack([s, np.roll(s, 300)], 1)*trem[:, None])*(u**2.4)[:, None]
# ---------------------------------------------------------------- hall
def hall(t60=2.6, pre=.022, seed=3, dark=1., size=1.):
    n = int((t60*1.35+pre)*SR); r = np.random.default_rng(seed); out = np.zeros((n, 2)); t = np.arange(n)/SR
    for fc, k in [(45, 1.15), (90, 1.18), (180, 1.12), (360, 1.04), (720, 1.), (1440, .90), (2880, .74), (5760, .50), (11520, .30)]:
        w = r.normal(0, 1, (n, 2)); w[:, 1] = w[:, 1]*(.94 if fc > 150 else .6)+w[:, 0]*(.10 if fc > 150 else .6); lo, hi = fc/2**.5, min(fc*2**.5, SR*.49); b = sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), w, axis=0); tt = t60*(1+(k-1)*dark if k < 1 else k); out += b*(10**(-3*t/tt))[:, None]*(1. if fc < 2000 else .8)
    out *= (1-np.exp(-t/.018/size))[:, None]; er = np.zeros((n, 2))
    for i in range(26): d = .006+.070*size*r.random()**1.3; j = int(d*SR); er[j, r.integers(2)] += r.choice([-1, 1])*math.exp(-d*22)*.8
    er = sosfilt(butter(1, 5200, 'low', fs=SR, output='sos'), er, axis=0); out = out/np.sqrt((out**2).sum(0).mean())+er*.38; p = int(pre*SR); out = np.vstack([np.zeros((p, 2)), out[:-p]]); return (out/np.sqrt((out**2).sum(0).mean())).astype('float32')
def rev(x, ir): return np.stack([fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in (0, 1)], 1)
def shelf(x, f, g, kind='high'):
    """RBJ shelf"""
    A = 10**(g/40); w = 2*np.pi*f/SR; c, s = math.cos(w), math.sin(w); al = s/2*math.sqrt(2); q = 2*math.sqrt(A)*al
    if kind == 'high': b = [A*((A+1)+(A-1)*c+q), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-q)]; a = [(A+1)-(A-1)*c+q, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-q]
    else: b = [A*((A+1)-(A-1)*c+q), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-q)]; a = [(A+1)+(A-1)*c+q, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-q]
    from scipy.signal import lfilter; return lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0)
def peq(x, f, g, q=1.):
    A = 10**(g/40); w = 2*np.pi*f/SR; al = math.sin(w)/2/q; c = math.cos(w); b = [1+al*A, -2*c, 1-al*A]; a = [1+al/A, -2*c, 1-al/A]
    from scipy.signal import lfilter; return lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0)
def comp(x, th=-18., ratio=2., att=.02, rel=.18, knee=6.):
    """linked stereo compressor (block-wise detector, smooth gain)"""
    B = 48; n = len(x)//B; e = np.sqrt(np.mean(x[:n*B].reshape(n, B, 2)**2, (1, 2))+1e-12); L = 20*np.log10(e); ov = L-th; g = np.where(ov < -knee/2, 0, np.where(ov > knee/2, ov, (ov+knee/2)**2/(2*knee)))*(1/ratio-1); o = np.zeros(n); s = 0.; aa, ar = math.exp(-B/SR/att), math.exp(-B/SR/rel)
    for i in range(n): c = aa if g[i] < s else ar; s = c*s+(1-c)*g[i]; o[i] = s
    G = np.interp(np.arange(len(x)), np.arange(n)*B+B/2, o); return x*db(G)[:, None]
def limiter(x, ceil=-1.2, look=.004, rel=.12):
    """look-ahead limiter working on 4x-oversampled peaks (true-peak safe)"""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    pk = np.abs(x).max(1); up = np.abs(resample_poly(x, 4, 1, axis=0)).max(1)[:len(x)*4].reshape(-1, 4).max(1); pk = np.maximum(pk, up); c = db(ceil); g = np.minimum(1., c/np.maximum(pk, 1e-9)); w = int(look*SR)*2+1; g = minimum_filter1d(g, w); B = 16; n = len(g)//B; gb = g[:n*B].reshape(n, B).min(1); o = np.empty(n); s = 1.; r = math.exp(-B/SR/rel)
    for i in range(n): s = min(gb[i], 1-(1-s)*r); o[i] = s
    G = np.interp(np.arange(len(x)), np.arange(n)*B+B/2, o); G = np.minimum(uniform_filter1d(G, w//2), 1.); G = np.minimum(G, uniform_filter1d(np.minimum(g, G), 33)); return x*G[:, None]
