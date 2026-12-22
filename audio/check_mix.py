"""Mix review: loudness arc, score vs effects per scene, sync of key events, clicks, clipping, mono compatibility."""
from engine import *; import sys, soundfile as sf; sys.path.insert(0, '/home/user/Pelican2/film'); from timeline import EDIT, starts
y, sr = sf.read(sys.argv[1]); P = np.load(sys.argv[1].replace('.wav', '_parts.npz')); m, fx = P['m'], P['fx']; assert sr == SR; print('length', len(y)/SR, 'max', np.abs(y).max(), 'clipped', int((np.abs(y) >= .9999).sum()), 'dc', y.mean(0))
from scipy.signal import lfilter
def kw(x): x = shelf(x, 1681, 4., 'high'); return filt(x, 38)
K = kw(y); Km, Kf = kw(m.astype(float)), kw(fx.astype(float)); L = lambda x: -.691+10*np.log10((x**2).mean(0).sum()+1e-12); S, _ = starts(); o = []
for i, n, k in EDIT: a, b = int(S[i][0]/24*SR), int((S[i][0]+n)/24*SR); o.append(f'{i:7s} {L(K[a:b]):6.1f}  score {L(Km[a:b]):6.1f}  fx {L(Kf[a:b]):6.1f}')
h = (len(o)+1)//2; [print(o[i].ljust(48), o[i+h] if i+h < len(o) else '') for i in range(h)]
def onset(t, lo, hi, x=y, w=.12):
    s = filt(x, lo, hi, 4).mean(1); a = int((t-w)*SR); z = np.abs(s[a:int((t+w)*SR)]); B = 48; e = np.sqrt(np.convolve(z*z, np.ones(B)/B, 'same')); d = np.diff(np.log(e+1e-6), n=1); k = 240; r = np.array([e[i+k]-e[i] for i in range(0, len(e)-k, 24)]); return (a+int(np.argmax(r))*24+k/2)/SR-t
D = P['ding']; print('ding sync (ms):', [round(1000*onset(b*BEAT, 1500, 9000, D), 1) for b in (56, 71, 117, 181, 233, 238)])
fr = lambda s, f: (S[s][0]+f-1)/24; print('fx sync (ms): splash', round(1000*onset(fr('S06', 57), 300, 6000, fx), 1), 'leaf', round(1000*onset(fr('S15', 17), 1500, 7000, fx), 1), 'pedal', round(1000*onset(fr('S35', 6), 100, 3000, fx), 1), 'tap', round(1000*onset(fr('S32', 24), 1000, 8000, fx), 1), 'wave', round(1000*onset(fr('S29', 13), 100, 5000, fx), 1))
print('music hits (ms):', {b: round(1000*onset(b*BEAT, 30, 3000, m), 1) for b in (64, 72, 96, 106, 148, 192, 197, 198, 199, 200, 214)})
d = np.abs(np.diff(y, axis=0)).max(1); big = np.nonzero(d > .35)[0]; print('sample jumps >.35:', len(big), np.unique(np.round(big/SR, 1))[:20]); mo = y.mean(1); print('mono loss dB', round(10*np.log10((mo**2).mean()/((y**2).mean())), 2), 'corr', round(float(np.corrcoef(y[:, 0], y[:, 1])[0, 1]), 2)); s = [20*np.log10(np.sqrt((y[int(a*SR):int((a+.25)*SR)]**2).mean())+1e-9) for a in (132.75, 133.0, 133.4)]; print('black after the jump:', np.round(s, 1), 'dB')
