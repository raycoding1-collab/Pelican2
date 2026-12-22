"""THE LONG WAY SOUTH - score. 96 BPM, 60 bars. D major -> storm in B minor -> finale in E major. All positions in beats (15 frames)."""
from engine import *
M = Mix()
def fr(f): return f/15.                                     # absolute film frame -> beats
PAN = dict(vln=-.38, vln2=-.12, vla=.12, vc=.34, cb=.42, hn=-.28, tpt=.18, tbn=.32, tba=.36, fl=-.10, ob=.06, cl=-.04, bn=.14, hp=-.45, gl=.22)
def vln(b, t, v=.6, **k): M.mel('strh', 'vln_sus', b, t, v, pan=PAN['vln'], **k); M.mel('strh', 'vln_sus', b, t, v*.86, pan=PAN['vln2'], det=.05, human=.013, **{**k, 'g': k.get('g', 0)-1.5})
def vla(b, t, v=.55, **k): M.mel('strh', 'vla_sus', b, t, v, pan=PAN['vla'], **k)
def vc(b, t, v=.6, **k): M.mel('strl', 'vc_sus', b, t, v, pan=PAN['vc'], **k)
def cb(b, t, v=.55, **k): M.mel('strl', 'cb_sus', b, t, v, pan=PAN['cb'], **k)
def horn(b, t, v=.7, n=2, **k):
    for i in range(n): M.mel('brass', 'horn', b, t, v, pan=PAN['hn']+.22*i, det=(-.03, .04, 0)[i], human=.012, **k)
def tbn(b, t, v=.6, **k): M.mel('brass', 'tbn', b, t, v, pan=PAN['tbn'], **k)
def tpt(b, t, v=.6, **k): M.mel('brass', 'tpt', b, t, v, pan=PAN['tpt'], **k)
def tuba(b, t, v=.6, **k): M.mel('brass', 'tuba', b, t, v, pan=PAN['tba'], **k)
def pno(b, t, v=.4, **k): M.mel('piano', 'piano', b, t, v, rel=k.pop('rel', 1.6), human=.009, **k)
def felt(b, t, v=.4, **k): M.mel('piano', 'upr', b, t, v, rel=k.pop('rel', 1.2), human=.009, layer=k.pop('layer', .0), g=k.pop('g', -1), **k)
def harp(b, t, v=.5, **k): M.mel('harp', 'harp', b, t, v, rel=1.8, pan=PAN['hp'], **k)
def glk(b, t, v=.4, **k): M.mel('harp', 'glock', b, t, v, rel=1.8, pan=PAN['gl'], **k)
def pz(b, t, v=.5, w=('vln', 'vla', 'vc'), **k):
    for i in w: M.mel('pizz', i+'_pizz', b, t, v, pan=PAN[i], human=.005, rel=.5, **k)
def sp(i, b, t, v=.55, **k): M.mel('spic', i+'_spic', b, t, v, pan=PAN[i], human=.004, rel=.22, **k)
SW = [(0, -16), (.55, -5), (1, 0)]; SD = [(0, -6), (.25, 0), (1, -9)]; HAIR = [(0, -18), (.5, -7), (1, 1)]; SFP = [(0, 0), (.12, -9), (.5, -8), (1, 1)]
def impact(b, v=1., subf=(82, 33), d=2.4, crash=True, gong=True):
    drum(M, 'bd', b, v, 1); drum(M, 'big', b, v, 1, -.1); drum(M, 'big', b, v*.9, -1, .15, pitch=-5); 
    if crash: drum(M, 'crash', b, v, -8, .1)
    if gong: drum(M, 'gong', b, v*.8, -7, -.1)
    M.add('sub', sub(*subf, d), b*BEAT, .42*v); x = filt(noise(int(.35*SR), 5)*np.exp(-T(.35)*16)[:, None], 60, 1400); M.add('syn', x, b*BEAT, .10*v)
def cresc(b, d, v=1.): x = hit(find(P1+'/varMetal/Cymbals/susp', 'roll2_cresc')[0]); p = int(np.argmax(np.convolve(np.abs(x).mean(1), np.ones(4800)/4800, 'same'))); y = x[max(0, p-int(d*BEAT*SR)):p]; e = np.linspace(0, 1, len(y))**1.6; M.add('perc', y*e[:, None], b*BEAT-len(y)/SR, .30*v)

# ================================================================= ACT ONE
# a lonely piano: the theme can only manage its first few notes
felt(2, 'D2+A2:6', .42); felt(3, 'E3:2 F#3:3', .34); pno(4, 'A4:2 D5:2 E5:1 F#5:2.6', .30); pno(3.99, 'D3:4', .16)
felt(10, 'G1+D2:6', .40); felt(11, 'B2:2 D3:3', .32); pno(11, 'E5:1 D5:2 A4:2', .28); pno(10, 'D4+B3:5', .16)
vla(2, 'F#4:8 E4:6', .16, att=1.4, rel=1.5, exp=[(0, -12), (.6, -3), (1, -8)]); vc(2, 'D3:8 B2:6', .20, att=1.4, rel=1.5, exp=[(0, -12), (.6, -3), (1, -8)]); cb(2, 'D2:8 G1:6', .16, att=1.5, rel=1.5)
M.mel('solo', 'svln', 9, 'F#5:1.5 E5:.5 D5:4', .22, att=.45, rel=1.2, layer=0, exp=[(0, -9), (.5, 0), (1, -8)], pan=-.1)
# C1 - EVERY WINTER / THE FLOCK FLIES SOUTH
M.add('sub', sub(60, 36, 3.2, 3), 16*BEAT, .22); drum(M, 'bd', 16, .35, -2); felt(16, 'B1+F#2:5', .5); pno(16, 'D4+F#4+C#5:5', .30); vla(16, 'D4:5', .22, att=.5, rel=1., exp=SD); vc(16, 'B2+F#3:5', .28, att=.4, rel=1., exp=SD); pno(18.5, 'B4:1 A4:2', .26)
# S03 - the feather: harp, glass and a held breath
vla(21, 'G4:5', .14, att=1., rel=1., exp=[(0, -10), (1, 0)]); vc(21, 'D3:5', .16, att=1., rel=1.); vln(22, 'D6:4', .10, att=1.4, rel=.8, exp=[(0, -12), (1, 0)])
for i, n in enumerate('B5 A5 F#5 D5 A5 F#5 D5 B4 F#5 D5 A4 F#4'.split()): harp(22+i*.33+.02*i, n+':1.6', .30-.012*i)       # it drifts down
glk(fr(389), 'D6:2', .34); harp(fr(389), 'D4+A4:3', .36); felt(26, 'G2+D3:4', .30)
M.mel('ww', 'fl', 27, 'E5:.75 F#5:.75 A5:1.6', .24, att=.10, pan=PAN['fl']); M.mel('ww', 'cl', 28.4, 'D5:.5 C#5:.5 D5:.8', .26, att=.06, pan=PAN['cl'])
# S05 - the sprint: pizzicato in a panic
R1 = 'D3 F#3 A3 D4 E3 G3 A3 E4 F#3 A3 D4 F#4 G3 B3 D4 G4 A3 C#4 E4 A4 B3 D4 F#4 B4'.split()
for i, n in enumerate(R1): v = .42+.022*i; pz(30+i*.25, n+':.3', v, ('vc',) if i < 8 else ('vc', 'vla')); (i >= 8) and pz(30+i*.25, f'{n[:-1]}{int(n[-1])+1}:.3', v*.8, ('vln',))
for i in range(22): drum(M, 'sn', 30.02+i*.25, .16+.026*i+(.14 if i % 4 == 0 else 0), -8, .1)
for b in (30, 31, 32, 33, 34, 35): timp(M, 'D2' if b % 2 == 0 else 'A2', b, .45+.05*(b-30), -3, dec=.5)
M.mel('ww', 'bsn_st', 30, 'D3:.5 A2:.5 '*5, .5, pan=PAN['bn'], g=-2)
for i, n in enumerate('A3 C#4 E4 G4 A4 C#5 E5 G5 A5 C#6 E6 G6 A6'.split()): harp(fr(533)+i*.078, n+':.5', .42+.02*i)                 # the leap
M.mel('ww', 'fl', fr(541), 'A6:.75', .34, att=.02, rel=.05, layer=0, pan=-.1); vln(fr(541), 'A6:.75', .22, att=.02, rel=.04); drum(M, 'tri', fr(551), .5, -9, .2)     # the hang ... and then nothing
pz(38.9, 'D2:.5', .55, ('vc', 'cb'))
# C2 - THIS YEAR / THEY LEFT WITHOUT ONE
M.add('sub', sub(55, 31, 3.4, 3), 39.*BEAT, .20); drum(M, 'bd', 39, .3, -3); felt(39, 'G1+D2+B2:4.6', .46); pno(39, 'F#4+A4:4.5', .26); vc(39, 'G2+D3:5', .24, att=.6, rel=1.2, exp=SD); pno(41.5, 'E4:1 D4:2.4', .24)
# S07 - snow and one cello
cb(44, 'B1:8', .20, att=1., rel=1.2); vla(44, 'D4:4 C#4:2 B3:2', .15, att=.9, rel=1., exp=[(0, -8), (.5, 0), (1, -6)]); vc(44, 'F#2:8', .14, att=1., rel=1.)
M.mel('solo', 'vc_sus', 44.5, 'F#3:1 B3:1.5 C#4:.5 D4:1.7 C#4:.5 B3:.5 F#3:2', .42, att=.16, rel=.5, leg=.2, pan=.12, exp=[(0, -4), (.45, 0), (1, -5)])
for i, (b, n) in enumerate([(44.2, 'F#6'), (45.1, 'D6'), (46.3, 'B5'), (47.2, 'A6'), (48.6, 'F#6'), (49.4, 'C#6'), (50.4, 'D6'), (51.3, 'B5')]): glk(b, n+':1', .13+.03*(i % 2)); harp(b+.5, n[:-1]+str(int(n[-1])-1)+':1', .14)
# S08 - the light passes; the bell answers (ding at beat 56 belongs to the crab)
cresc(fr(813), 2.2, .34); vln(52, 'B5:2.4', .15, att=1.3, rel=1.3, exp=[(0, -14), (.8, 0), (1, -4)]); vla(52, 'F#4:3.4', .15, att=1., rel=.6); vc(52, 'B2:3.4', .18, att=.8, rel=.5); felt(52, 'B1+F#2:3', .36)
for b, n in ((57., 'B4'), (57.5, 'D5'), (58., 'F#5'), (58.25, 'E5')): pz(b, n+':.3', .30, ('vln',))
pz(57.5, 'B2:.4', .3, ('vc',)); pz(58.5, 'B2:.4', .32, ('vc',))
# S09 - startled, then curious
b = fr(891); [M.chord('strh', k, n, b, .22, .62, att=.008, rel=.12, st=.25, pan=PAN[q]) for k, n, q in (('vln_trem', 'C5 F#5 B5', 'vln'), ('vla_trem', 'F4 B4', 'vla'))]; pz(b, 'C3+F#3:.4', .7, ('vc', 'vla'))
M.mel('ww', 'cl', 60.75, 'B3:.5 D4:.5 E4:.5 G#4:.9', .34, att=.03, pan=PAN['cl'], leg=.02); glk(62.6, 'E6:.4 G#6:.8', .18); M.mel('ww', 'bsn', 62.4, 'E3:.4 D3:.4 G#2:.9', .34, att=.03, pan=PAN['bn'], leg=.02); pz(61, 'E3:.5 r:.5 B2:.5 r:.5 E3:.5', .3, ('vc',))
# C3 / C4 - HE CAN'T FLY ... BUT HE CAN PEDAL
impact(64, .62, (70, 30), 3., False); felt(64, 'G1+D2:4', .6); vc(64, 'G2+D3:3.8', .36, att=.05, rel=.8, exp=SD); vla(64, 'B3+F#4:3.8', .30, att=.05, rel=.8, exp=SD); pno(64, 'D4+F#4+A4:4', .34); pno(66, 'B4:1.8', .26)
drum(M, 'bd', 68, .55, -1); drum(M, 'big', 68, .5, -2); M.add('syn', riser(3*BEAT, 4), 68*BEAT, .55); cb(68, 'A1:2.9', .4, att=.05, rel=.05, exp=HAIR); vc(68, 'A2+E3:2.9', .45, att=.05, rel=.05, exp=HAIR); vla(68, 'A3+D4:2.9', .45, att=.1, rel=.05, exp=HAIR); vln(68, 'E5+A5:2.9', .42, att=.2, rel=.05, exp=HAIR)
for i in range(12): sp('vc', 68+i*.25, 'A2:.25', .3+.045*i); sp('vla', 68+i*.25, 'A3:.25', .3+.045*i); drum(M, 'sn', 68+i*.25, .12+.05*i, -9)
for b, v in ((69, .4), (69.5, .4), (70, .55), (70.25, .5), (70.5, .6), (70.75, .7)): drum(M, 'ten', b, v, -3, .1)
cresc(71, 2.6, .8)                                          # beat 71: silence, and one bell.

# ================================================================= ACT TWO - the theme, at last, whole
TH = ['A4:1 D5:1.5 E5:.5 F#5:1', 'E5:2 C#5:.5 D5:.5 E5:1', 'F#5:1.5 B5:.5 A5:2', 'G5:1 F#5:1 E5:1 D5:1', 'A4:1 D5:1.5 E5:.5 F#5:1', 'A5:2 G5:.5 F#5:.5 E5:1', 'B5:2 A5:1 G5:1', 'A5:4']
HB = [('D', 'D2', 'D3 A3 D4 F#4'), ('A', 'C#2', 'C#3 A3 E4 A4'), ('Bm', 'B1', 'B2 F#3 D4 F#4'), ('G', 'G1', 'G2 D3 B3 D4'), ('D', 'D2', 'D3 A3 D4 F#4'), ('A', 'C#2', 'C#3 A3 E4 G4'), ('G', 'G1', 'G2 D3 B3 G4'), ('A', 'A1', 'A2 E3 A3 D4')]
def up(t, n):
    """transpose a melody line by semitones"""
    o = []
    for w in t.split():
        a, _, d = w.partition(':'); acc = ''.join(c for c in a if c in '!~'); a = a.strip('!~'); o.append((a if a == 'r' else '+'.join(name(N(p)+n) for p in a.split('+')))+acc+':'+d)
    return ' '.join(o)
def name(m): return ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'][m % 12]+str(m//12-1)
def ostin(b, root, ch, v=.5, tr=0, hi=True):
    """driving eighths and sixteenths"""
    r = N(root)+12; c = [N(x)+tr for x in ch.split()]; r += tr
    for i in range(16): ac = 1.25 if i % 4 == 0 else 1.08 if i in (6, 11, 14) else .78; sp('vc', b+i*.25, name([r, r, r+7, r, r+12, r, r+7, r][i % 8])+':.25', min(1, v*ac)); hi and sp('vla', b+i*.25, name([c[1], c[2], c[3], c[2]][i % 4]+(0 if c[1] > 55 else 12))+':.25', min(1, v*ac*.8))
    for i in range(8): sp('cb', b+i*.5, name(r-12 if r-12 >= 28 else r)+':.5', min(1, v*(1.1 if i % 4 == 0 else .8)))
def groove(b, v=.7, fill=False, kick=(0, 1.5, 2.5), light=False):
    for k in kick: drum(M, 'bd', b+k, v*(1. if k == 0 else .8), -1); drum(M, 'big', b+k, v*(.9 if k == 0 else .65), -2, -.12)
    for k in (1, 3): drum(M, 'ten', b+k, v*.95, -1, .15); drum(M, 'sn', b+k, v*.8, -7, .05); drum(M, 'stick', b+k, v*.7, -5, -.2)
    if not light:
        for i in range(16):
            if i % 4: drum(M, 'tenh', b+i*.25, v*(.42 if i % 2 else .55), -9, .3 if i % 2 else -.3)
    for i in range(8): drum(M, 'shak', b+i*.5, .5*v*(1.1 if i % 2 else .7), -12, .35); 
    if fill:
        for i in range(8): drum(M, 'ten' if i % 2 else 'big', b+3+i*.125, v*(.6+.05*i), -3, (-.3, .3)[i % 2])
def tutti(b, i, v=.8, mel=True, tr=0, brass=True, oct_=True):
    _, r, ch = HB[i]; c = ch.split(); t = up(TH[i], tr)
    if mel:
        vln(b, t, v, att=.05, g=1.5); oct_ and vln(b, up(t, 12) if max(N(w.split(':')[0].strip('!~')) for w in t.split() if w[0] != 'r') < 76+0 else t, v*.6, att=.06, g=-2); vla(b, up(t, -12), v*.8, att=.05)
        brass and horn(b, up(t, -12), v*.92, att=.03, g=1.5)
    L = [name(N(x)+tr) for x in c]; vc(b, '+'.join(L[:2])+':4', v*.62, att=.05); cb(b, name(N(r)+tr if N(r)+tr >= 28 else N(r)+tr+12)+':4', v*.75, att=.04); tuba(b, name(N(r)+tr+(12 if N(r)+tr < 29 else 0))+':3.9', v*.55, att=.05); tbn(b, '+'.join(L[1:3])+':3.9', v*.46, att=.05, g=-1)
impact(72, .95); 
for i in range(6): tutti(72+4*i, i, .78 if i < 4 else .86); ostin(72+4*i, HB[i][1], HB[i][2], .52+.02*i); (groove(72+4*i, .74, i in (3, 5)))
for i, n in enumerate('D5 F#5 A5 D6 A5 F#5'.split()): harp(72+i*.16, n+':1', .4)
for b in (88, 92): drum(M, 'crash', b, .7, -9)
for b, t in ((72, 'F#5:.5 A5:.5 D6:1.5'), (80, 'D6:.5 C#6:.5 B5:1'), (88, 'F#6:.5 E6:.5 D6:1 A5:1'), (92, 'E6:.5 C#6:.5 A5:1')): M.mel('ww', 'fl', b+1, t, .45, att=.03, pan=PAN['fl'], g=-1); M.mel('ww', 'picc', b+1, t, .3, att=.03, pan=.1, g=-7)
for i in range(24): glk(72+i, ('D6', 'A6', 'F#6', 'A6')[i % 4]+':1', .16)
# C5 - 3,000 MILES. desert: half-time, wide, horns alone against the sky
impact(96, 1., (90, 30), 2.8); tbn(96, 'G2+D3:1.7', .7, att=.02, exp=SD); horn(96, 'B3+D4:1.7', .7, att=.02, exp=SD); vc(96, 'G2+D3:2', .6, att=.03, exp=SD); vln(96, 'B5:1.9', .55, exp=SD)
horn(98, 'B4:2 A4:1 G4:1', .78, 3, att=.05, g=2.5); horn(102, 'A4:1.6', .74, 3, att=.05, g=2.5); vc(98, 'G2+D3:4 A2+E3:2', .5); cb(98, 'G1:4 A1:2', .5); vla(98, 'B3+D4:4 C#4+E4:1.6', .4, exp=[(0, -6), (.5, 0), (1, -4)]); vln(98, 'D6:4 E6:1.6', .34, att=.5)
for b in (98, 99.5, 100, 101.5, 102): drum(M, 'hand', b, .75, 0, -.2)
for i in range(20):
    if i % 4 not in (0,): drum(M, 'conga' if i % 3 else 'quinto', 98+i*.25, .35+.2*(i % 4 == 2), -7, .3)
# S17 - hot. The crab copes.
M.mel('ww', 'bsn_st', 103, 'D3:.5 A2:.5 A#2:.25 B2:.25 A2:.5 D3:.4', .55, pan=PAN['bn']); pz(103, 'D2:.5 r:.5 D2:.5 r:.5 D2:.4', .5, ('vc', 'cb'))
for i in range(12): drum(M, 'shak', 103+i*.25, .5 if i % 2 else .3, -7, .3)
M.mel('ww', 'cl_st', 103.5, 'F#4:.5 r:.5 F4:.5 r:.5', .4, pan=PAN['cl'])
# C6 - TWO WHEELS
impact(106, .9, (86, 31), 2.); vc(106, 'E2+B2:1.8', .6, att=.03, exp=SD); tbn(106, 'E3+B3:1.6', .6, att=.02, exp=SD); vln(106, 'G5:1.8', .5, exp=SD); M.add('syn', riser(1.2*BEAT, 9, 400, 7000), 106.8*BEAT, .28)
# S18 - neon. pulse, rain, reflections
def pluck(m, d=.5, v=.5, sd=0): t = T(d); f = hz(m); x = sum(np.sin(2*np.pi*f*h*t+.4*h)*np.exp(-t*(5+4.2*h))/h**.9 for h in range(1, 9)); return np.stack([x, np.roll(x, 190+sd)], 1)*.12*v*np.minimum(1, t*900)[:, None]
CT = [(108, 'B2', 'B3 D4 F#4 A4 C#5 F#4 D4 A4'), (110, 'G2', 'G3 D4 F#4 A4 B4 F#4 D4 A4'), (112, 'D3', 'A3 D4 E4 F#4 A4 E4 D4 F#4')]
for b, r, c in CT:
    n = 8 if b < 112 else 4
    for i in range(n): q = c.split()[i % 8]; [M.add('syn', pluck(N(q)+o, .7, (.95 if i % 2 == 0 else .7)*(1 if o == 0 else .5), i*31), (b+i*.25+dl)*BEAT, g) for o, dl, g in ((0, 0, 1.), (12, .375, .5), (0, .75, .35))]
    M.add('sub', (lambda t: np.tanh(1.8*np.sin(2*np.pi*hz(N(r)-12)*t))*np.minimum(1, t*60)*np.exp(-t*.9)*np.minimum(1, (n*.25*BEAT-t+.05).clip(0)*20))(T(n*.25*BEAT)), b*BEAT, .13)
for b in (108, 110, 112): drum(M, 'bd', b, .7, 0); drum(M, 'bd', b+.75, .5, -2)
for b in (109, 111): drum(M, 'sn', b, .6, -6); drum(M, 'stick', b, .6, -4, .1); drum(M, 'clave', b+.5, .4, -14, .3)
for i in range(20): drum(M, 'shak', 108+i*.25, .5 if i % 4 == 2 else .28, -10, .35)
vln(108, 'F#5:2 E5:1 D5:1 A5:1', .36, att=.25, g=-1); vla(108, 'B3+F#4:2 B3+D4:2 A3+D4:1', .26, att=.3); vc(108, 'B2:2 G2:2 D3:1', .34, att=.2)
# S19 - the most beautiful fish in the world
for i, n in enumerate('G3 B3 D4 F#4 A4 B4 D5 F#5 A5 B5 D6 F#6'.split()): harp(113.2+i*.11, n+':2', .32+.012*i)
vln(113, 'F#6:3.6', .20, att=.7, rel=.6, exp=[(0, -10), (.5, 0), (1, -6)]); vla(113, 'B4+D5:3.6', .24, att=.5, rel=.6); vc(113, 'G2+D3:3.6', .3, att=.3, rel=.6); M.mel('ww', 'fl', 114.4, 'D5:.5 A5:.5 B5:1.4', .36, att=.06, pan=-.1); glk(114.9, 'B6:.5 F#6:1', .2); felt(113, 'G1+D2:3.5', .34); pz(fr(1740), 'D3:.3', .4, ('vc',))
# C7 - ONE BELL
drum(M, 'bd', 117, .7, -1); M.add('sub', sub(74, 31, 1.8), 117*BEAT, .34); vc(117, 'E2+B2:1.9', .4, att=.03, exp=SFP); vla(117, 'G3+B3:1.9', .36, att=.05, exp=SFP); cb(117, 'E2:1.9', .4, att=.03, exp=SFP); M.add('syn', riser(1.6*BEAT, 11), 117.4*BEAT, .36)
# S21 - uphill into the blizzard
BL = ['E2', 'E2', 'F2', 'F#2']
for j in range(4):
    b = 119+j; r = BL[j]; [sp('vc', b+i*.25, name(N(r)+(0, 0, 12, 0)[i])+':.25', .62+.05*j) for i in range(4)]; [sp('vla', b+i*.25, name(N(r)+(19, 24, 19, 27)[i])+':.25', .5+.05*j) for i in range(4)]; [sp('cb', b+i*.5, name(N(r))+':.5', .7) for i in range(2)]
    drum(M, 'bd', b, .85, 0); drum(M, 'big', b, .8, -1, -.1); drum(M, 'ten', b+.5, .7, -2, .15); drum(M, 'ten', b+.75, .6, -3, .2); timp(M, r, b, .75, -2, dec=.7)
impact(119, .75, crash=False); tbn(119, 'E2+B2:2 F2+C3:1 F#2+C#3:1', .72, att=.03, exp=[(0, 0), (.3, -4), (1, 1)]); tuba(119, 'E2:2 F2:1 F#2:1', .7, att=.03); horn(119, 'E4:1 G4:1 A4:1 A#4:1', .7, att=.03); vln(119, 'B5:2 C6:1 C#6:1', .55, att=.05); M.chord('strh', 'vln_trem', 'E5 B5', 119, 3.9, .4, exp=HAIR, pan=-.3)
# S22 - the ridge
impact(123, .95, (84, 32), 2.6); horn(123, 'F#4:1', .85, 3, att=.02, g=2); tpt(123, 'D5:1', .6, att=.02); vln(123, 'D6:1', .6); vc(123, 'B2+F#3:1', .7); cb(123, 'B1:1', .7); tbn(123, 'B2+F#3:1', .7); 
t = 'A4:1 D5:1.5 E5:.5 F#5:1'; horn(124, up(t, -12)+' ', .95, 3, att=.02, g=3); tpt(124, t, .72, att=.02, g=-1); vln(124, up(t, 12), .75, att=.05, g=1); vla(124, t, .7, att=.05); tbn(124, 'G2+D3:2 A2+E3:2', .75, att=.03); tuba(124, 'G2:2 A2:2', .75, att=.03); vc(124, 'G2+D3:2 A2+E3:2', .75); cb(124, 'G1:2 A1:2', .75); groove(124, .85, True, (0, .75, 1.5, 2.5)); ostin(124, 'G1', 'G2 D3 B3 D4', .6)
timp(M, 'G2', 124, .8, -1); timp(M, 'A2', 126, .85, -1); cresc(128, 3., .9); M.add('syn', riser(2*BEAT, 14), 126*BEAT, .35)

# ================================================================= the salt flats. Everything stops.
M.add('sub', sub(64, 33, 3.6, 2.5), 128*BEAT, .22)
felt(128, 'G1+D2:4', .44); felt(128.5, 'B2:1 D3:1 F#3:1.5', .30); pno(128, 'E5:1.5 D5:.5 A4:2', .32)
felt(132, 'F#1+D2:4', .42); felt(132.5, 'A2:1 D3:1 F#3:1.5', .30); pno(132, 'D5:1.5 E5:.5 F#5:2', .33)
felt(136, 'E1+B1:4', .42); felt(136.5, 'G2:1 B2:1 D3:1.5', .30); pno(136, 'G5:1.5 F#5:.5 E5:1 B5:1', .34)
felt(140, 'A1+E2:4', .42); felt(140.5, 'B2:1 D3:1 E3:1.5', .30); pno(140, 'A5:3.6', .34)
vln(128, 'A5:4 F#5:4 B5:4 A5:4', .13, att=1.2, rel=1.4, exp=[(0, -8), (.5, 0), (1, -5)]); vla(128, 'B4:4 A4:4 G4:4 E4:4', .14, att=1.2, rel=1.4); vc(130, 'D3:2 D3:4 E3:4 E3:4', .17, att=1.2, rel=1.4)
M.mel('solo', 'svln', 136.5, 'B5:1.5 A5:.5 G5:.75 A5:.6 D6:1.2 E6:3', .26, att=.25, rel=1.2, layer=0, pan=-.08, leg=.22, exp=[(0, -5), (.5, 0), (1, -4)])
for i, n in enumerate('A4 D5 E5 A5 B5 D6 E6'.split()): b = fr(2089)+i*.32; glk(b, (n[:-1]+str(int(n[-1])+(1 if int(n[-1]) < 6 else 0)))+':2', .24+.02*i); harp(b, n+':3', .34+.02*i)                # seven stars, seven notes
harp(fr(2113), 'A3+E4+B4:3', .3)
# C8 - THE SKY ISN'T THE ONLY / WAY HOME
felt(144, 'B1+F#2:4', .5); pno(144, 'D4+F#4+C#5:4', .30); vc(144, 'B2+F#3:3.9', .26, att=.6, rel=.05, exp=HAIR); cb(144, 'B1:3.9', .3, att=.8, rel=.05, exp=HAIR); M.chord('strl', 'vc_trem', 'B2 D3', 145, 2.95, .34, exp=HAIR, rel=.05, pan=.3); M.chord('strh', 'vla_trem', 'F#4 C#5', 145.5, 2.45, .34, exp=HAIR, rel=.05, pan=.1); pno(146, 'B4:2', .26)
x = hit(find(P1+'/drums/bass', 'roll_long1')[0]); n = int(3*BEAT*SR); y = x[:n]*(np.linspace(0, 1, n)**2.2)[:, None]; M.add('perc', y, 145*BEAT, .5); M.add('syn', riser(2.6*BEAT, 21, 120, 3000), 145.4*BEAT, .42)

# ================================================================= ACT THREE - the storm
OS = {148: ['B2', 'B2', 'F#3', 'B2', 'D3', 'B2', 'F#3', 'B2', 'C3', 'B2', 'F#3', 'B2', 'D3', 'C#3', 'C3', 'A#2'], 152: ['B2', 'B2', 'G3', 'B2', 'D3', 'B2', 'G3', 'B2', 'C3', 'B2', 'G3', 'B2', 'D3', 'C#3', 'C3', 'A#2'], 156: ['C3', 'C3', 'G3', 'C3', 'D#3', 'C3', 'G3', 'C3', 'C#3', 'C#3', 'G3', 'C#3']}
for b0, L in OS.items():
    for i, n in enumerate(L):
        b = b0+i*.25
        if b >= fr(2383): break
        ac = 1.2 if i % 4 == 0 or i in (3, 6, 11, 14) else .8; sp('vc', b, n+':.25', min(1, .78*ac)); sp('vla', b, name(N(n)+12)+':.25', min(1, .66*ac)); (i % 2 == 0) and sp('cb', b, name(N(n)-12)+':.4', .85); sp('vln', b, name(N(n)+24)+':.25', min(1, .42*ac))
for b in np.arange(148, 158.75, 1.):
    k = int(b-148) % 4; drum(M, 'bd', b, .95 if k == 0 else .75, 1); drum(M, 'big', b, .9, 0, -.15); drum(M, 'big', b+.5, .6, -3, .1, pitch=-4); drum(M, 'ten', b+.25, .6, -3, .25); drum(M, 'ten', b+.75, .75, -2, .2); (k in (1, 3)) and drum(M, 'stick', b, .9, -2, -.2); (k == 3) and [drum(M, 'ten', b+.5+i*.125, .7+.06*i, -2, .1*i) for i in range(4)]
def brm(b, n, d=3., v=1.): m = N(n); M.add('syn', braam(m, d*BEAT*1.3, int(b)), b*BEAT, .30*v); tbn(b, f'{name(m)}+{name(m+7)}:{d*.8}', .95, att=.015, exp=[(0, 2), (.4, -2), (1, -8)], g=2); tuba(b, f'{name(m)}:{d*.8}', .95, att=.015, exp=[(0, 2), (.4, -2), (1, -8)], g=2); horn(b, f'{name(m+12)}+{name(m+15)}:{d*.8}', .9, att=.015, exp=[(0, 0), (.4, -3), (1, -9)])
impact(148, 1.); brm(148, 'B1', 3.); brm(151, 'A#1', 1., .7); impact(152, .9, crash=False); brm(152, 'G1', 2.6); impact(155, 1.); brm(155, 'C2', 3.4, 1.1)
vln(148, 'F#5:2 G5:1 F#5:.5 F5:.5', .7, att=.03); vln(152, 'G5:1.5 A5:.5 A#5:1', .75, att=.03); M.chord('strh', 'vln_trem', 'B5 D6', 148, 4, .55, exp=SFP, pan=-.3); M.chord('strh', 'vln_trem', 'B5 D#6', 152, 3, .6, exp=SFP, pan=-.3); M.chord('strh', 'vla_trem', 'F#4 G4', 148, 7, .5, exp=SFP)
M.chord('strh', 'vln_trem', 'C6 C#6 F#6', 155, 3.85, .7, exp=HAIR, rel=.05, pan=-.3); M.chord('strh', 'vla_trem', 'G4 A#4 C#5', 155, 3.85, .7, exp=HAIR, rel=.05); horn(155, 'G3+C#4:3.8', .8, att=.05, rel=.05, exp=HAIR); tpt(156, 'G4+C#5+F#5:2.8', .6, att=.05, rel=.05, exp=HAIR); timp(M, 'C2', 155, .9)
# the feather goes. One violin.
M.add('syn', whoosh(1.1, .25, 300, 6000, 5, (.3, -.9)), fr(2380)*BEAT, .5); M.mel('solo', 'svln', fr(2384), 'D6:.9 C#6:.45 B5:.9', .5, att=.05, rel=.8, layer=1, leg=.2, exp=[(0, 0), (1, -4)], pan=-.1, g=2); vc(159, 'G2+D3:2', .3, att=.3, rel=.3); vln(159, 'F#5:2', .22, att=.4, rel=.2)
M.chord('strh', 'vln_trem', 'B4 C5 F#5 G5', 161, fr(2428)-161, .8, exp=[(0, -14), (1, 3)], rel=.04, pan=-.2); M.chord('strl', 'vc_trem', 'B2 C3 F#3', 161, fr(2428)-161, .8, exp=[(0, -14), (1, 3)], rel=.04, pan=.2); M.add('perc', x[:int(.6*SR)]*(np.linspace(0, 1, int(.6*SR))**1.5)[:, None], fr(2428)*BEAT-.6, .8)
impact(fr(2428), 1.15, (96, 26), 3.4); brm(fr(2428), 'B1', .9, 1.2)
# silence is scored too: beats 163-171
felt(171.5, 'D3+A3:3', .24); pno(171.5, 'A4:1.5 D5:1.5 E5:2.2', .22)                                                           # he can't finish it
# beats 177.6 and 178.2: two dull taps. beat 181: ding.
# S33 - the note he couldn't reach
pno(183, 'F#5:2', .34); felt(183, 'D2+A2:3', .36); vln(182.4, 'F#6:1.8', .12, att=1., rel=.8); vla(183, 'A4:1 B4:2 C#5:2', .30, att=.5, exp=[(0, -7), (1, 0)]); vc(183, 'D3:1 G2+D3:2 A2+E3:2', .36, att=.5, exp=[(0, -7), (1, 0)]); cb(184, 'G1:2 A1:2', .34, att=.4)
horn(184, 'D4:.5 G4:.5 A4:.5 B4:.5', .42, att=.05); horn(186, 'C#4+A4:1 E4+C#5:1', .56, att=.05); vln(184, 'B5:2 C#6:1 E6:1', .42, att=.3, exp=[(0, -5), (1, 1)])
for i in range(8): timp(M, 'A2', 186+i*.25, .22+.07*i, -3)
cresc(188, 3.4, .9)
# S34-S36: hand. foot. eyes.
impact(188, .85, crash=False); drum(M, 'anvil', 188, .7, -12); vc(188, 'B1+F#2+B2:.7', .85, att=.01, rel=.15); tbn(188, 'B2+F#3:.6', .85, att=.01, rel=.15); horn(188, 'B3+D#4:.6', .85, att=.01, rel=.15)
impact(189, .95, crash=False); drum(M, 'anvil', 189, .8, -11); vc(189, 'B1+F#2+B2:.7', .9, att=.01, rel=.15); tbn(189, 'B2+F#3:.6', .9, att=.01, rel=.15); horn(189, 'F#4+B4:.6', .9, att=.01, rel=.15); tuba(188, 'B1:.6 r:.4 B1:.6', .9, att=.01)
M.add('syn', riser(1.75*BEAT, 31, 300, 9000), 190*BEAT, .75); vln(190, 'F#5+A5:.5 G#5+B5:.5 A5+C#6:.5 B5+D#6:.25', .8, att=.03, rel=.04, leg=0); vla(190, 'B4+D#5:1.75', .7, att=.05, rel=.04, exp=HAIR, leg=0); horn(190, 'B3+F#4:1.75', .8, att=.05, rel=.04, exp=HAIR, leg=0); vc(190, 'B2+A3:1.75', .8, att=.05, rel=.04, exp=HAIR, leg=0)
for i in range(14): drum(M, 'sn', 190+i*.125, .3+.05*i, -5); drum(M, 'ten', 190+i*.125, .4+.04*i, -4, (-.2, .2)[i % 2])

# ================================================================= the ramp: E major
TR = 2; impact(192, 1.15, (98, 33), 3.)
FIN = ['A4:1 D5:1.5 E5:.5 F#5:1', 'E5:2 C#5:.5 D5:.5 E5:1', 'F#5:1.5 B5:.5 A5:2', 'G5:1 A5:1 B5:1 C#6:1']; HF = [HB[0], HB[1], HB[2], HB[3]]
for i in range(4):
    b = 192+4*i; TH[i] = FIN[i]; full = i < 3; HB[i] = HF[i]
    if full: tutti(b, i, 1., tr=TR); ostin(b, HB[i][1], HB[i][2], .74, tr=TR); groove(b, .98, i == 2, (0, .75, 1.5, 2.5)); tpt(b, up(FIN[i], TR), .82, att=.02, g=.5); M.chord('strh', 'vln_trem', [N(x)+TR+24 for x in HB[i][2].split()[1:3]], b, 4, .5, pan=-.4, g=-3)
for i in range(12): glk(192+i, ('E6', 'B6', 'G#6', 'B6')[i % 4]+':1', .30)
for b, v in ((197, .9), (198, .92), (199, .95), (200, 1.)): impact(b, v, (92, 34), 1.4, b in (197, 199, 200), False)                          # the four worlds, one per beat
for b in (192, 194, 196, 198, 200, 202): timp(M, 'E2' if b % 4 == 0 else 'B2', b, .9, -1)
# bar 51: the end of the ramp
b = 204; t = up(FIN[3], TR); vln(b, t, .95, att=.05, g=1.5); vln(b, up(t, 12), .6, att=.06, g=-1); vla(b, up(t, -12), .85, att=.05); horn(b, up(t, -12), .95, 3, att=.02, g=2); tpt(b, t, .85, att=.02); tbn(b, 'A2+E3:4', .8, att=.03); tuba(b, 'A2:4', .85, att=.03); vc(b, 'A2+E3:4', .85); cb(b, 'A1:4', .85)
ostin(204, 'G1', 'G2 D3 B3 D4', .8, tr=TR); 
for k in (0, .75, 1.5, 2.5): drum(M, 'bd', 204+k, .95, 0); drum(M, 'big', 204+k, .9, -1, -.1)
for i in range(13): drum(M, 'ten', 204+i*.25, .6+.03*i, -2, (-.2, .2)[i % 2]); drum(M, 'sn', 204+i*.25, .45+.035*i, -6)
cresc(fr(3109), 3.2, 1.)
# airborne: every drum stops. Only the chord, opening.
a = fr(3109); M.add('sub', sub(70, 41, 4.2, 2.), a*BEAT, .34); drum(M, 'gong', a, .7, -6); drum(M, 'susp', a, .8, -6)
OP = [(0, -3), (.3, -1), (1, 3.5)]; vln(208, 'E6:3.95', .95, att=.05, rel=.03, exp=OP, g=2, leg=0); vln(208, 'B5:3.95', .85, att=.05, rel=.03, exp=OP, leg=0); vla(208, 'E5+F#4:3.95', .85, att=.05, rel=.03, exp=OP, leg=0); vc(208, 'A2+E3+B3:3.95', .9, att=.05, rel=.03, exp=OP, leg=0); cb(208, 'A1:3.95', .85, att=.05, rel=.03, exp=OP, leg=0); horn(208, 'A3+E4+B4:3.95', .9, att=.05, rel=.03, exp=OP, leg=0); tbn(208, 'A2+E3:3.95', .75, att=.05, rel=.03, exp=OP, leg=0); tpt(208, 'E5+B5:3.95', .7, att=.08, rel=.03, exp=OP, leg=0); M.chord('strh', 'vln_trem', 'B5 E6', 208, 3.95, .6, exp=HAIR, rel=.03)
for i, n in enumerate('E3 A3 B3 E4 F#4 B4 E5 F#5 A5 B5 E6 F#6 B6 E7'.split()): harp(207.4+i*.13, n+':2', .5)
M.add('syn', riser(3.95*BEAT, 41, 200, 8000), 208*BEAT, .34)

# ================================================================= TITLE
impact(214, 1.1, (88, 41), 4.); W = dict(att=.03, rel=1.6)
vln(214, 'B5:4 A5:2 G#5:4', .72, **W, exp=[(0, 0), (.6, -4), (1, -9)]); vln(214, 'G#5:4 F#5:2 E5:4', .6, **W, exp=[(0, 0), (.6, -4), (1, -9)]); vla(214, 'E4+B4:4 E4+C#5:2 E4+B4:4', .55, **W, exp=[(0, 0), (.6, -4), (1, -9)]); vc(214, 'E2+B2+E3:4 A2+E3:2 E2+B2:4', .66, **W, exp=[(0, 0), (.6, -4), (1, -9)]); cb(214, 'E1:4 A1:2 E1:4', .65, **W, exp=[(0, 0), (.6, -4), (1, -9)]); tuba(214, 'E2:3.6', .7, att=.02, rel=1., exp=SD); tbn(214, 'E3+B3:3.6', .66, att=.02, rel=1., exp=SD)
horn(214, 'B3:1 E4:1.5 F#4:.5 G#4:1.6', .74, 3, att=.03, g=2); horn(218.2, 'C#5:1.4 B4:2.4', .5, 2, att=.08, g=1); pno(214, 'E2+B2+E3:4', .6); pno(218, 'A2+E3:4', .4); pno(218, 'E5:.5 F#5:.5 C#6:1 B5:2.5', .34)
for i, n in enumerate('E4 G#4 B4 E5 G#5 B5 E6 G#6'.split()): harp(214+i*.09, n+':3', .5)
glk(214, 'E6+B6:4', .4); glk(218, 'C#6:1 B5:2', .22)
felt(222, 'E2+B2:4', .36); pno(222.5, 'G#5:.5 F#5:.5 E5:2.6', .28)
# ================================================================= stinger: the theme, uphill
for i, (r, q) in enumerate([('E2', 'G#3+B3'), ('B1', 'F#3+A3'), ('E2', 'G#3+B3'), ('B1', 'F#3+A3'), ('C#2', 'G#3+C#4'), ('A1', 'E3+A3')]): pz(226.5+i, r+':.5', .52, ('cb',)); M.mel('brass', 'tuba_st', 226.5+i, name(N(r)+(12 if N(r) < 29 else 0))+':.4', .3, pan=PAN['tba'], g=-3); pz(227.+i, q+':.4', .34, ('vla',))
M.mel('ww', 'bsn', 227.5, 'B3:.9 E4:1.35 F#4:.45 G#4:1.1', .50, att=.04, rel=.12, leg=.03, pan=PAN['bn'], g=2); M.mel('ww', 'bsn', 231.6, 'F#4:.6 D#4:.55', .40, att=.04, rel=.12, leg=.02, pan=PAN['bn'], g=1)     # ...runs out of breath
M.mel('ww', 'cl_st', 234.25, 'B3:.3 r:.2', .34, pan=PAN['cl']); pz(235, 'B2+F#3:.4', .5, ('vc',)); pz(235.5, 'B2+A3:.4', .45, ('vc',)); pz(236, 'E3+B3:.6', .72, ('vc', 'vla')); pz(236, 'E2:.8', .8, ('cb',)); felt(236, 'E1+E2:2', .5, layer=.5); M.mel('ww', 'bsn_st', 236, 'E2:.3', .5) if False else None; drum(M, 'bd', 236, .45, -4)
if __name__ == '__main__':
    import pickle, sys; np.savez(sys.argv[1], **{k: v for k, v in M.st.items()}); [print(f'{k:6s} peak {np.abs(v).max():.2f}') for k, v in M.st.items()]
