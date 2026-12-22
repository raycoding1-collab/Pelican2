"""Sample bank: indexes VSCO-2-CE (CC0) and Salamander piano (via npm), measuring true pitch, onset and loudness."""
import numpy as np, soundfile as sf, os, re, glob, json, sys
from concurrent.futures import ProcessPoolExecutor
SR = 48000; VS = os.environ.get('VSCO', '/home/user/sgossner/vsco-2-ce'); PN = os.environ.get('PIANO', '/home/user/smp/package/audio'); IDX = os.environ.get('BANKIDX', '/home/user/smp/index.json')
SETS = dict(
 vln_sus='Strings/Violin Section/susVib', vln_trem='Strings/Violin Section/Trem', vln_spic='Strings/Violin Section/Spic', vln_pizz='Strings/Violin Section/Pizz',
 vla_sus='Strings/Viola Section/susvib', vla_trem='Strings/Viola Section/trem', vla_spic='Strings/Viola Section/spic', vla_pizz='Strings/Viola Section/pizz',
 vc_sus='Strings/Cello Section/susvib', vc_trem='Strings/Cello Section/trem', vc_spic='Strings/Cello Section/spic', vc_pizz='Strings/Cello Section/pizzT',
 cb_sus='Strings/Solo Contrabass/SusVib', cb_spic='Strings/Solo Contrabass/Spic', cb_pizz='Strings/Solo Contrabass/Pizz', cb_trem='Strings/Solo Contrabass/Trem', svln='Strings/Solo Violin/Arco Vib', harp='Strings/Harp',
 horn='Brass/F Horn/sus', horn_st='Brass/F Horn/stac', tbn='Brass/Tenor Trombone/sus', tbn_st='Brass/Tenor Trombone/stac', tuba='Brass/Tuba/sus', tuba_st='Brass/Tuba/stac', tpt='Brass/Trumpet/sus', tpt_v='Brass/Trumpet/susvib', tpt_st='Brass/Trumpet/stac',
 fl='Woodwinds/Flute/susvib', fl_x='Woodwinds/Flute/expvib', fl_st='Woodwinds/Flute/stac', cl='Woodwinds/Clarinet/susLong', cl_st='Woodwinds/Clarinet/stac', ob='Woodwinds/Oboe/Vib', bsn='Woodwinds/Bassoon/vib', bsn_sus='Woodwinds/Bassoon/sus', bsn_st='Woodwinds/Bassoon/stac', picc='Woodwinds/Piccolo/Sus',
 glock='Percussion/Glock', marimba='Percussion/Marimba', xylo='Percussion/Xylo', timp='Percussion/Timpani', timp_roll='Percussion/Timpani/Rolls', upr='Keys/Upright Nr1', organ='Keys/Organ/Quiet', piano=None)
NN = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def nominal(fn):
    m = re.findall(r'(?:^|[_\-\s.])([A-G])(#|b|s)?(-?\d)(?=[_\-\s.v]|$)', os.path.splitext(os.path.basename(fn))[0]); 
    if not m: return None
    a, s, o = m[0]; return NN[a]+(1 if s in ('#', 's') else -1 if s == 'b' else 0)+12*(int(o)+1)
def load(fn):
    x, sr = sf.read(fn, dtype='float32', always_2d=True)
    if x.shape[1] == 1: x = np.repeat(x, 2, 1)
    if sr != SR: from scipy.signal import resample_poly; from math import gcd; g = gcd(SR, sr); x = resample_poly(x, SR//g, sr//g, axis=0).astype('float32')
    return x[:, :2]
def f0_near(m, fc):
    """sub-cent f0 around candidate fc: harmonic sum on a long zero-padded spectrum"""
    n = min(len(m), SR*2); w = m[:n]*np.hanning(n); N = 1 << 19; S = np.abs(np.fft.rfft(w, N)); S = S/(S.max()+1e-12); best = (-1, fc)
    c = fc*2**(np.arange(-90, 91, 1)/1200.); sc = np.zeros(len(c))
    for h in range(1, 7):
        k = c*h*N/SR; ok = k < len(S)-2; i = np.where(ok, k, 0).astype(int); sc += np.where(ok, np.sqrt(S[i]*(1-(k-i))+S[np.minimum(i+1, len(S)-1)]*(k-i)), 0)/h**.5
    j = int(np.argmax(sc)); return float(sc[j]), float(c[j])
def analyse(a):
    k, fn = a
    try: x = load(fn)
    except Exception as e: return None
    m = x.mean(1); pk = float(np.abs(m).max())
    if pk < 1e-4: return None
    h = 240; e = np.sqrt(np.convolve(m*m, np.ones(h)/h, 'same')); em = e.max(); on = int(np.argmax(e > em*.10)); on = max(0, on-int(.006*SR)); nom = nominal(fn); body = m[on+int(.10*SR):on+int(2.2*SR)]
    if len(body) < 4000: body = m[on:on+SR]
    r = dict(k=k, fn=fn, on=on, n=len(m), pk=pk, rms=float(np.sqrt(np.mean(body**2)))); at = int(np.argmax(e > em*.6)); r['att'] = (at-on)/SR
    if nom is not None:
        c = [(f0_near(body, 440*2**((nom+o-69)/12)), nom+o) for o in (0, 12, -12) if 20 < 440*2**((nom+o-69)/12) < 6000]
        # weight: prefer the candidate whose *fundamental* series is strongest and lowest
        s0 = {o: a[0] for a, o in c}; b = max(c, key=lambda q: q[0][0]); r.update(nom=nom, cand={str(o): [round(a[0], 3), round(1200*np.log2(a[1]/(440*2**((o-69)/12))), 1)] for a, o in c})
    q = re.search(r'_v(\d)|[_-](pp|p|mp|mf|f|ff)[_\-.]', fn); r['vel'] = q.group(1) or q.group(2) if q else None; return r
if __name__ == '__main__':
    J = []
    for k, d in SETS.items(): J += [(k, f) for f in sorted(glob.glob(f'{VS}/{d}/*.wav') if d else glob.glob(PN+'/*.ogg'))]
    with ProcessPoolExecutor(4) as ex: R = [r for r in ex.map(analyse, J, chunksize=8) if r]
    json.dump(R, open(IDX, 'w')); print(len(R), 'samples')
