"""Performance helpers: everything that makes him act rather than move."""
from core import *
from pelican import DEF, STAND, HIP
import bike as bk
def blink(f, at, close=2.2, hold=1, open_=4.):
    v = 0.
    for a in at:
        d = f-a
        if -close < d <= 0: v = max(v, 1+d/close)
        elif 0 < d <= hold: v = 1.
        elif hold < d < hold+open_: v = max(v, 1-(d-hold)/open_)
    return v*v*(3-2*v)
def face(p, f, blinks=(), **t):
    """t: Track-able values applied to both sides when given without L/R"""
    for k, v in t.items():
        v = v(f) if callable(v) else v
        if k in ('lid', 'low', 'tilt', 'brow', 'btilt'): p[k+'L'] = p[k+'R'] = v
        else: p[k] = v
    b = blink(f, blinks)
    for s in 'LR': p['lid'+s] = lerp(p.get('lid'+s, DEF['lid'+s]), 1.12, b); p['low'+s] = lerp(p.get('low'+s, DEF['low'+s]), .72, b)
    return p
EMO = dict(
 neutral=dict(lid=.16, low=.12, tilt=7., brow=.25, btilt=9., crest=.25, smile=.3),
 sad=dict(lid=.38, low=.14, tilt=24., brow=.9, btilt=34., crest=0., smile=-.7),
 grief=dict(lid=.62, low=.22, tilt=26., brow=.8, btilt=38., crest=0., smile=-1.),
 joy=dict(lid=.04, low=.34, tilt=6., brow=1.2, btilt=6., crest=.85, smile=1.3),
 awe=dict(lid=-.06, low=-.02, tilt=6., brow=1.7, btilt=12., crest=.65, smile=.4),
 fierce=dict(lid=.40, low=.36, tilt=-22., brow=-.25, btilt=-24., crest=.75, smile=.1),
 strain=dict(lid=.52, low=.52, tilt=-8., brow=.1, btilt=-6., crest=.4, smile=-.6),
 tired=dict(lid=.55, low=.20, tilt=12., brow=.5, btilt=18., crest=.05, smile=-.4),
 shock=dict(lid=-.12, low=-.10, tilt=4., brow=2.0, btilt=4., crest=1.1, smile=-.1))
def emo(f, keys, ease=9):
    """keys: [(frame, name)], cross-faded with a quick, readable change"""
    cur = dict(EMO[keys[0][1]])
    for a, nm in keys[1:]:
        t = float(smooth(f, a, a+ease))
        for k in cur: cur[k] = lerp(cur[k], EMO[nm][k], t)
    return cur
def wob(f, a, fr, seed=0): return a*float(fbm1(f*fr, seed, 3))
class Ride:
    """bicycle kinematics along a path. s(f): distance; path(s)->(xyz, heading, slope)"""
    def __init__(r, s, path=None, gear=2.6, lean=None, crank0=.4, pedal=None, wob_amp=0., wob_f=.07, cad=None):
        r.s, r.path, r.gear, r.c0, r.leanf, r.wa, r.wf = s, path or (lambda s: (V(s, 0, 0), 0., 0.)), gear, crank0, lean, wob_amp, wob_f; r.pedal = pedal or (lambda f: 1.); r.cad = cad
    def state(r, f):
        s = r.s(f); p, h, sl = r.path(s); wa = r.wa(f) if callable(r.wa) else r.wa; w = wa*fbm1(f*r.wf, 3, 2); w2 = wa*fbm1((f+3)*r.wf, 3, 2)
        ln = (r.leanf(f) if r.leanf else 0.)+w*.9; R = Rz(h+w*.35)@Ry(-sl)@Rx(-ln); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.asarray(p, float)+Rz(h)@V(0, w*.5, 0)
        wh = s/bk.R; cr = r.c0+(r.cad(f) if r.cad else wh/r.gear); return dict(root=M, wheel=wh, crank=cr, steer=-w2*1.3), cr, M
    def body(r, f, cr, effort=1., lean=0., sway=1.):
        """bird on the pedals. Birds hold their head still while the body works, so the head counter-moves."""
        p = dict(DEF); p['crank'] = cr; b = .0065*effort*math.sin(2*cr+.4); y = .013*effort*sway*math.sin(cr+.3)
        p['hip'] = HIP+V(.004*math.sin(2*cr), y, b); p['pitch'] = 54.-lean+1.2*effort*math.sin(2*cr); p['troll'] = -3.2*effort*sway*math.sin(cr+.3); p['breath'] = math.sin(f*.24)*.6
        a = D(54-p['pitch']); p['head'] = V(.075+.33*math.sin(a)*1.55, -y*.15, 1.40-.62*(1-math.cos(a))-.10*max(0, math.sin(a))); p['hpitch'] = -10.; p['pouchsw'] = .25*effort*math.sin(cr*1.0-.6); return p
def stand(f, x=V(0, 0, 0), heading=0., breath=1.):
    p = {**DEF, **STAND}; b = math.sin(f*.20)*breath; p['breath'] = b; p['hip'] = STAND['hip']+V(0, 0, .0025*b); p['head'] = STAND['head']+V(.001*b, 0, .003*b); M = np.eye(4); M[:3, :3] = Rz(heading); M[:3, 3] = x; return p, M
