"""Music mix: per-stem EQ, hall sends, section balance -> music.wav (float) before the final mix with effects."""
from engine import *
from scipy.ndimage import gaussian_filter1d
def auto(pts, n=NS):
    """gain automation, (beat, dB) breakpoints"""
    t = np.arange(0, n, 256)/SR/BEAT; g = np.interp(t, [p[0] for p in pts], [p[1] for p in pts]); return db(np.interp(np.arange(n), np.arange(0, n, 256), g))[:, None]
#        dry   send  eq
CH = dict(piano=(3.5, -11, [('hp', 32), ('peq', 260, -1.5, 1.), ('hi', 6500, 1.5)]), strh=(0., -6.5, [('hp', 150), ('peq', 420, -1.5, .9), ('peq', 2600, 1.0, .8), ('hi', 9000, 1.5)]), strl=(0., -9, [('hp', 32), ('peq', 230, -2., .9), ('peq', 1500, 1.5, .8)]), solo=(1.5, -7, [('hp', 60), ('peq', 3000, 1., 1.)]),
          sub=(-1., None, [('hp', 24), ('lp', 160)]), perc=(-1., -9.5, [('hp', 28), ('peq', 330, -2.5, .9), ('peq', 4200, 1.5, .8)]), harp=(2., -7, [('hp', 60)]), ww=(4., -7.5, [('hp', 90)]), pizz=(1., -8, [('hp', 45), ('peq', 1800, 1.5, .9)]), syn=(-4., -13, [('hp', 38)]), spic=(1.5, -10, [('hp', 45), ('peq', 2400, 1.5, .8)]), brass=(-1., -6.5, [('hp', 36), ('peq', 300, -1.5, .9), ('peq', 2200, 1.5, .8)]))
def eq(x, L):
    for e in L:
        if e[0] == 'hp': x = filt(x, e[1])
        elif e[0] == 'lp': x = filt(x, None, e[1])
        elif e[0] == 'peq': x = peq(x, *e[1:])
        elif e[0] == 'hi': x = shelf(x, e[1], e[2], 'high')
        elif e[0] == 'lo': x = shelf(x, e[1], e[2], 'low')
    return x
CUTS = [(212., .10), (163., .20)]            # hard musical stops: (beat, seconds of fade) - the hall is choked so the black is really black
def mix(npz):
    S = np.load(npz); dry = np.zeros((NS, 2)); snd = np.zeros((NS, 2)); parts = {}
    for k in S.files:
        g, s, e = CH[k]; x = eq(S[k].astype(float), e)*db(g); parts[k] = x; dry += x
        if s is not None: snd += x*db(s)
    ir = hall(2.5, .024, 3); wet = rev(filt(snd, 110), ir)*1.15; m = dry+wet
    for b, f in CUTS:
        i = int(b*BEAT*SR); n = int(f*SR); j = int(((b+3) if b > 200 else b+9)*BEAT*SR); pre = m[i:j]*0
        tail = wet[i:j]*db(-9); e = np.ones(j-i); r = np.minimum(1, np.arange(j-i)/n); m[i:j] = m[i:j]*(1-r)[:, None]+(tail*r[:, None]*np.exp(-np.arange(j-i)/SR/.55)[:, None] if b > 200 else tail*r[:, None])
        # new material that begins inside the window keeps full level
        q = int((214 if b > 200 else 171)*BEAT*SR)-int(.02*SR); m[q:j] = (dry+wet)[q:j]
    return m, parts, wet
if __name__ == '__main__':
    import sys; m, p, w = mix(sys.argv[1]); np.save(sys.argv[2], m.astype('float32')); print('peak', np.abs(m).max(), 'rms', 20*np.log10(np.sqrt((m**2).mean())))
