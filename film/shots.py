"""Shot registry and context. The shots themselves live in act1.py, act2.py, act3.py."""
from core import *
from env import *
from perf import *
import rig, mathutils
from pelican import Pelican, DEF, STAND, HIP

SHOTS = {}; LOOKS = {}
def shot(look):
    def d(fn):
        SHOTS[fn.__name__] = fn; LOOKS[fn.__name__] = look; return fn
    return d

class Ctx:
    def __init__(s, name, f0, f1, n):
        s.name, s.f0, s.f1, s.n = name, f0, f1, n
        s.fr = list(range(f0-1, f1+2)); s.spp = 1.; s.cyc = {}; s.fog = None
    def actor(s, fn, slow=1., flag=None, rolling=False, **k):
        s.A = rig.Actor(**k); s.A.bake(s.f0, s.f1, fn, start=1, slow=slow, rolling=rolling)
        if flag is None: flag = s.name in FLAGGED
        if flag: loose_feather(s.fr, lambda f: flag_at(fn(f), f*slow), .165)
        return s.A
    def finish(s):
        if s.fog: apply_fog(s.fog)

FLAGGED = {'S10', 'S11', 'S12', 'S13', 'S14', 'S15', 'S16', 'S17', 'S18', 'S19', 'S21', 'S22', 'S23', 'S24', 'S25', 'S26', 'S27', 'F1', 'F2', 'F3', 'F4'}
def front_pt(q, p):
    """bike-space point on the steering assembly -> world"""
    import bike as bk
    M = q.get('bike', q['root']); return rig.xf(M, (bk.HEAD_B+rot(bk.STEER, q.get('steer', 0.))@(np.asarray(p, float)-bk.HEAD_B))[None])[0]
FLAG_AT = V(.575, -.060, .785)
def flag_at(q, f, L=.165):
    """the flock's feather, tucked into the basket like a flag; it leans and flutters with the wind"""
    M = q.get('bike', q['root']); w = np.asarray(q['wind'], float); sp = float(np.linalg.norm(w)); k = min(1., sp/9.); R0 = M[:3, :3]
    up = nrm(R0@V(-.10, -.10, 1.)+nrm(w+1e-6)*(.25+.85*k)); up = nrm(up+V(.05*math.sin(f*1.9), .10*math.sin(f*2.7+.6), .04*math.sin(f*2.2))*(.25+k)); sd = nrm(np.cross(up, R0@V(1., .5, 0))); n = np.cross(up, sd); tw = .5*math.sin(f*2.3+1.)*(.15+k); R = np.stack([up, sd, n], 1)@Rx(tw)
    return front_pt(q, FLAG_AT)+up*L*.50, R
def head_pt(p, M, loc=(0, 0, 0)):
    """world position of a point given in head space"""
    R, hp = Pelican.head_frame(None, p)
    return rig.xf(M, (hp+R@np.asarray(loc, float))[None])[0]
def moving(a, b, n, e='io'):
    T = Track([(1, a), (n, b, e)]); return lambda f: T(f)
def keyarea(p, e, col, tgt, size=.8): return lamp(p, e, col, kind='AREA', size=size, tgt=tgt)

def snowcap(ctx, posefn, mat):
    """snow resting on his head: a lumpy drift that follows the skull and frays at the edge"""
    n, m = 34, 110; a = np.linspace(0, 1, n)[:, None]; b = np.linspace(0, 2*np.pi, m, endpoint=False)[None]; cb, sb = np.cos(b), np.sin(b)
    reach = D(40)+D(7)*np.sin(2*b+.7)+D(5)*np.sin(3*b+2.)+D(9)*(fbm(cb*2.3+4, sb*2.3+4, 4, 6)-.5); th = a*reach; d = np.stack([np.sin(th)*cb-.27*np.cos(th), np.sin(th)*sb, np.cos(th)*np.ones_like(b)], -1); P = Pelican.skull_fn(None, nrm(d)); N = nrm(P/V(.076, .06, .0625)**2)
    r = th/.7; big = fbm(r*cb*2.2+3, r*sb*2.2+3, 4, 3)-.5; fine = fbm(r*cb*11+3, r*sb*11+3, 4, 9)-.5; h = (.0175*(1-a**3.2)**.62*(1+1.15*big+.35*fine)+.0050+.0040*fine*(a < .97))*np.where(a > .985, .0, 1); L = (P+N*h[..., None]).reshape(-1, 3); out = []
    for f in ctx.fr:
        q = posefn(f); R, hp = Pelican.head_frame(None, q['pose']); out.append(rig.xf(q['root'], hp+L@R.T))
    o = mesh_obj('snowcap', out[0], grid_faces(n, m, True), mat); rig.attach_cache(o, np.array(out), ctx.fr[0]); subsurf(o, 1)

def bikesnow(ctx, m, amt=1.):
    """drifts on saddle, basket and mudguards of the parked bike"""
    b = ctx.A.bike
    def pad(name, cx, cy, cz, rx, ry, h, par, seed):
        a = np.linspace(0, 1, 12)[:, None]; t = np.linspace(0, 2*np.pi, 30, endpoint=False)[None]; w = 1+.10*np.sin(3*t+seed)+.06*np.sin(7*t+seed*2)
        v = np.stack([cx+rx*a*np.cos(t)*w, cy+ry*a*np.sin(t)*w, cz+h*(1-a**2.4)*(1+.12*np.sin(5*t+a*6+seed))-.012*a**4], -1).reshape(-1, 3)
        o = mesh_obj(name, v, grid_faces(12, 30, True), m); o.parent = par; subsurf(o, 1)
    pad('s_seat', -.255, 0, .652, .115, .085, .055*amt, b['root'], 1); pad('s_bask', .515, 0, .765, .085, .112, .075*amt, b['front'], 2)
    pad('s_fr', .52, 0, .622, .085, .026, .030, b['front'], 4); pad('s_rr', -.47, 0, .622, .12, .026, .032, b['root'], 5)

def feather_down(land, tip):
    """swinging fall that settles exactly on tip(f) at frame `land`"""
    def fn(f):
        t = max(0., (land-f)/24.); sw = min(1., t*1.6); ph = t*3.3
        p = tip(f)+V(.26*math.sin(ph)*sw+.10*t, .20*math.sin(ph*.8+.6)*sw-.05*t, .0045+t*.42+.05*(1-math.cos(2*ph))*sw)
        return p, Rz(1.9+.8*math.sin(ph*.5)*sw)@Ry(.9*math.cos(ph)*sw)@Rx(.6*math.cos(ph*.8+.6)*sw)
    return fn

def run_pose(f, x, z=0., hz=3.3, flap=9., air=0.):
    """a frantic, flapping sprint"""
    p, M = stand(f, V(x, 0, z)); w = 2*np.pi*hz*f/24
    for s, o in (('L', 0), ('R', np.pi)):
        a = (w+o) % (2*np.pi); sd = 1 if s == 'L' else -1
        if a < np.pi: q = a/np.pi; fx, fz, pt = lerp(.24, -.22, q), 0., 4-34*float(smooth(q, .7, 1.))
        else: q = a/np.pi-1; fx, fz, pt = lerp(-.22, .24, float(smooth(q))), .17*math.sin(q*np.pi), lerp(-55, 12, float(smooth(q, .2, .9)))
        p['foot'+s] = (V(fx-.04, .075*sd, .004+fz+air*.05), pt, 6*sd)
    b = abs(math.sin(w)); u = .5+.5*math.sin(2*np.pi*f/flap)
    p['hip'] = V(-.10, .018*math.sin(w), .475+.035*b); p['pitch'] = 30.; p['troll'] = 6*math.sin(w)
    p['wingL'] = p['wingR'] = [('spread', .55), ('up', u*1.3), ('down', (1-u)*1.3)]; p['flap'] = math.cos(2*np.pi*f/flap)
    p['head'] = V(.36, 0, .93+.012*b); p['hpitch'] = 2.; p['neck0'] = 1.2; p['tail'] = .5*u
    return p, M

import act1                                                     # noqa: E402  (registers shots)
for _m in ('act2', 'act3'):
    try: __import__(_m)
    except ModuleNotFoundError as e:
        if e.name != _m: raise
