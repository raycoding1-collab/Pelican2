"""Final mix: score + ambience + foley + effects + ding -> 48 kHz / 24-bit stereo master, exactly 150 s."""
import sys, os, subprocess, re, json
from mus import *
OUT = sys.argv[3]; mu = np.load(sys.argv[1]).astype(float); F = np.load(sys.argv[2])
GM = [(0, 6.5), (15, 6), (16, 3.5), (29, 4), (30, 1.5), (38, 1.5), (39, 4.5), (51, 4.5), (52, 3.5), (63.9, 3.5), (64, 1), (71.9, 1), (72, -.8), (95.9, -.8), (96, 0), (102, .5), (103, 3), (105.9, 3), (106, .5), (107.9, .5), (108, 4), (116.9, 4), (117, 2.5), (118.9, 1), (119, -1), (127.9, -1), (128.6, 4.5), (143.9, 4.5), (146, 3), (147.9, 1), (148, -.8), (158, -.8), (159, 2.5), (160.9, 1.5), (161.5, -.5), (163, -.5), (170, 9), (182, 9), (183.5, 4.5), (186, 1), (188, 0), (191.9, 0), (192, -.6), (211.9, -.6), (213.9, -.6), (214, -.4), (220, 1.5), (222, 4), (226, 5), (236, 4.5), (250, 4.5)]
m = mu*auto(GM)
GF = dict(amb=-3., amb2=-1.5, far=-1., foley=-2.5, fx=-1., storm=-4.5, ding=-1.)
air = hall(.9, .012, 21, 1.1, .6); big = hall(2.6, .03, 22); wet = {'far': (-3, big), 'foley': (-17, air), 'fx': (-12, big), 'ding': (-9, big)}
FX = {}
for k in F.files:
    x = F[k].astype(float)*db(GF[k]); x = filt(x, 30 if k in ('fx', 'storm') else 45)
    if k in wet: x = x+rev(x, wet[k][1])*db(wet[k][0])
    FX[k] = x
# ambiences lean out of the way of the big cues; foley too, a little
from scipy.ndimage import maximum_filter1d
def lev(x, w=.12): B = 480; n = len(x)//B; e = np.sqrt((x[:n*B].reshape(n, B, 2)**2).mean((1, 2))); return gaussian_filter1d(e, w*100/2)
def duck(x, key, th, amt, w=.15): e = lev(key, w); L = 20*np.log10(e+1e-7); g = -np.clip((L-th)/12., 0, 1)*amt; return x*db(np.interp(np.arange(len(x)), np.arange(len(g))*480+240, g))[:, None]
FX['amb'] = duck(FX['amb'], m, -24, 7); FX['amb2'] = duck(FX['amb2'], m, -22, 5); FX['storm'] = duck(FX['storm'], m, -20, 3); FX['foley'] = duck(FX['foley'], m, -16, 2.5)
# the score steps back for thunder, the wave, the splash and every ding
m = duck(m, FX['fx'], -20, 3.5, .06); m = duck(m, FX['ding'], -34, 2.5, .05)
# story beats: the score gets out of the way for a moment, then comes back (time s, depth dB, hold s, recover s)
sys.path.insert(0, '/home/user/Pelican2/film'); from timeline import starts as _st; S_ = _st()[0]; at_ = lambda s, f: (S_[s][0]+f-1)/24
tt = np.arange(len(m))/SR; dg = np.zeros(len(m))
for t0, dep, ho, re_ in ((at_('S15', 17), 7, .10, .35), (at_('S25', 9), 5, .30, .8), (at_('S28', 13), 9, .45, 1.1), (at_('S29', 13), 3, .3, .6), (at_('S38', 20), 3, .5, .6), (at_('S35', 6), 2.5, .1, .3), (at_('S34', 7), 2.5, .1, .3)):
    u = tt-t0; dg = np.maximum(dg, dep*np.where(u < 0, np.clip(1+u/.035, 0, 1), np.clip(1-(u-ho)/re_, 0, 1)**1.4))
m = m*db(-dg)[:, None]
fx = sum(FX.values()); mix_ = m+fx
# hard black: the cut at beat 212 is total
i, j = int(212*BEAT*SR), int(214*BEAT*SR)-int(.02*SR); e = np.ones(len(mix_)); f = int(.03*SR); q = np.arange(j-i); e[i:j] = np.maximum(np.linspace(1, 0, j-i)*0, np.where(q < f, 1-q/f, 0)); tail = mix_[i:j]*(.11*np.exp(-q/SR/.35))[:, None]; mix_ = mix_*e[:, None]; mix_[i:j] += tail*np.minimum(1, q/f)[:, None]
# master chain
x = filt(mix_, 24); x = shelf(x, 7500, 2.2, 'high'); x = peq(x, 300, -1., .8); x = peq(x, 3200, .8, .9); lo = filt(x, None, 120); x = x-lo+np.repeat(lo.mean(1, keepdims=True), 2, 1)      # bass in mono
x = comp(x, -17, 1.7, .025, .22); g0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.
def meas(p): o = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', p, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; s = o[o.rindex('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+)', s)[1]), float(re.search(r'LRA:\s+(-?[\d.]+)', s)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', s)[1])
import soundfile as sf
N_ = int(LEN*SR); fo = np.ones(N_); fo[-int(.5*SR):] = np.cos(np.linspace(0, np.pi/2, int(.5*SR)))**2; fo[:240] = np.linspace(0, 1, 240); TARGET = -15.0; g = 0.
for it in range(3):
    y = limiter(x*db(g), -1.3)[:N_]*fo[:, None]; r = np.random.default_rng(0); y24 = y+(r.random(y.shape)-r.random(y.shape))/2**23; sf.write(OUT, y24, SR, subtype='PCM_24'); I, LRA, TP = meas(OUT); print(f'pass {it}: gain {g:+.1f}  {I} LUFS  LRA {LRA}  true peak {TP}')
    if abs(I-TARGET) < .25: break
    g += TARGET-I
np.savez(OUT.replace('.wav', '_parts.npz'), m=(m[:N_]).astype('float32'), fx=fx[:N_].astype('float32'), ding=FX['ding'][:N_].astype('float32'))
