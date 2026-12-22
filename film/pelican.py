"""The pelican. A numpy puppet: pose(params) -> vertices for every part, baked to mesh caches.
Space: x forward, y left, z up (bike space); a per-frame 4x4 puts it in the world."""
import numpy as np, math
from core import *

HIP = V(-.235, 0, .725)
STAND = dict(hip=V(-.06, 0, .47), pitch=44., head=V(.20, 0, 1.13), hpitch=-14., wingL='fold', wingR='fold', footL=(V(.0, .085, .004), 0, 9), footR=(V(.0, -.085, .004), 0, -9), knee=-1.)
DEF = dict(
    hip=HIP, pitch=54., tyaw=0., troll=0., arch=0., breath=0., ruffle=0.,
    head=V(.075, 0, 1.40), hyaw=0., hpitch=-10., hroll=0., neck0=.95, neck1=.9,
    gyaw=0., gpitch=-2., verge=.62, pupil=1., lidL=.16, lidR=.16, lowL=.12, lowR=.12, tiltL=7., tiltR=7.,
    browL=.25, browR=.25, btiltL=9., btiltR=9., crest=.25, jaw=0., pouch=.40, pouchsw=0., smile=.3,
    wingL='grip', wingR='grip', crank=0., feet='pedal', tail=0., flap=0., footL=None, footR=None, knee=1.,
    gripL=V(.265, .235, .80), gripR=V(.265, -.235, .80))
BB = V(-.02, 0, .27); CRANK = .095; PED_Y = .125

# wing presets in torso-ish (bike-aligned) space, for the LEFT side. W: wrist rel shoulder, E: elbow hint dir,
# T: hand dir, di/dm/do: feather directions inner/mid/outer, ls: length scale, up: wing-surface normal hint
WP = {
 'spread': dict(W=V(.10, .47, .10), E=V(-.5, .3, .35), T=V(-.12, 1, .10), di=V(-1, .12, -.12), dm=V(-1, .35, -.02), do=V(-.22, 1, .10), ls=1.0, up=V(0, 0, 1)),
 'up':     dict(W=V(.06, .30, .38), E=V(-.6, .5, .1), T=V(-.05, .45, 1), di=V(-1, .15, -.1), dm=V(-.95, .5, .4), do=V(-.2, .55, 1), ls=1.0, up=V(0, -.75, .6)),
 'down':   dict(W=V(.12, .36, -.27), E=V(-.4, .6, .3), T=V(.0, .6, -.8), di=V(-1, .1, -.2), dm=V(-.9, .4, -.4), do=V(-.2, .7, -.8), ls=1.0, up=V(.05, .6, .7)),
 'fold':   dict(W=V(.045, .052, -.10), E=V(-1, .16, -.42), T=V(-.75, .05, -.75), di=V(-.75, .05, -.9), dm=V(-.8, .0, -.85), do=V(-.85, -.05, -.75), ls=.95, up=V(.1, 1, .1)),
 'grip':   dict(W=None, E=V(-.35, .85, -.55), T=V(.55, -.25, -.12), di=V(-.75, .18, -.75), dm=V(-.72, .30, -.72), do=V(-.80, .38, -.42), ls=.62, up=V(.35, .9, .35)),
 'wave':   dict(W=V(.16, .26, .34), E=V(-.2, .9, -.4), T=V(.1, .35, 1), di=V(-.6, .5, -.6), dm=V(-.5, .8, .1), do=V(-.1, .5, 1), ls=.85, up=V(.9, -.3, .2)),
 'chest':  dict(W=V(.20, -.02, .02), E=V(.0, .9, -.6), T=V(.25, -.75, .35), di=V(-.4, .5, -.8), dm=V(-.1, .2, -1), do=V(.2, -.7, -.45), ls=.7, up=V(1, .5, .2)),
 'slump':  dict(W=V(.02, .075, -.25), E=V(-1, .45, -.1), T=V(-.38, .02, -1), di=V(-.5, .1, -1), dm=V(-.35, .1, -1), do=V(-.15, .05, -1), ls=.9, up=V(.1, 1, .1)),
 'face':   dict(W=V(.22, .05, .30), E=V(.1, .9, -.6), T=V(.1, -.5, .75), di=V(-.4, .6, -.6), dm=V(-.1, .7, -.6), do=V(.1, -.6, .9), ls=.7, up=V(1, .3, .1)),
}

def along(nx): return 1-(1-np.linspace(0, 1, nx))**1.55      # more cross-sections near the tip, so it is round and not cut off
def blade(nx, ny, kind='contour'):
    """Unit feather template: x along, y across [-1,1], and half-width profile."""
    x = along(nx); y = np.linspace(-1, 1, ny)
    if kind == 'contour': w = np.clip(x*5+.25, 0, 1)**.7*np.clip(1-x**4.5, 0, 1)**.55
    elif kind == 'flight': w = np.clip(x*7+.12, 0, 1)**.8*(1-.18*x)*np.clip(1-x**12, 0, 1)**.6
    elif kind == 'tuft': w = np.clip(x*2.6+.04, 0, 1)**.75*np.clip(1-x**2.6, 0, 1)**.8
    else: w = np.clip(x*4+.2, 0, 1)*np.clip(1-x**3, 0, 1)**.7
    return x, y, np.maximum(w, .02)

def feathers(R, d, n, L, W, nx=8, ny=5, kind='flight', camber=.12, droop=.10, vee=0.):
    """World-space feather sheets. R,d,n: (N,3); L,W: (N,) -> (N*nx*ny,3)."""
    x, y, w = blade(nx, ny, kind); d = nrm(d); s = nrm(np.cross(n, d)); n = np.cross(d, s)
    L = np.asarray(L)[:, None, None]; W = np.asarray(W)[:, None, None]
    X = L*x[None, :, None]*np.ones((1, 1, ny)); Y = W*w[None, :, None]*y[None, None]
    Z = camber*W*(1-y[None, None]**2)*w[None, :, None]-np.asarray(droop).reshape(-1, 1, 1)*L*x[None, :, None]**2
    return (R[:, None, None]+X[..., None]*d[:, None, None]+Y[..., None]*s[:, None, None]+Z[..., None]*n[:, None, None]).reshape(-1, 3)
def feather_topo(N, nx, ny, seed=0, extra=None):
    f = grid_faces(nx, ny); F = (f[None]+np.arange(N)[:, None, None]*nx*ny).reshape(-1, 4)
    u, v = np.meshgrid(np.linspace(0, 1, ny), along(nx)); uv = np.tile(np.stack([u, v], -1).reshape(-1, 2), (N, 1))
    rnd = np.repeat(np.random.default_rng(seed).random(N), nx*ny); return F, uv, rnd

def foot_mesh():
    """rigid webbed foot in foot space: three jointed toes with nails, a small heel spur and a thin scalloped web"""
    parts, web = [], []; A = D(44)
    def toe(a, L, r0, n=34):
        t = np.linspace(0, 1, n); x = -.030+t*(math.cos(a)*L+.030); y = np.sin(a)*t*L*1.02; z = .0098*(1-.42*t)-.0075*t**3+.0026*(1-smooth(t, 0, .3)); kn = 1+.13*np.exp(-((t-.46)/.055)**2)+.12*np.exp(-((t-.74)/.05)**2)
        r = r0*(1-.40*t)*kn*np.sqrt(np.clip(1-((t-.93)/.07)**2*(t > .93)*.97, 0, 1)); v, f = tube(np.stack([x, y, z], 1), r, 14, up=(0, 0, 1), cap=False); d = nrm(V(math.cos(a), math.sin(a), 0)); e = V(x[-1], y[-1], z[-1])
        cl, cf = tube(catmull([e-d*.006+V(0, 0, .0016), e+d*.004+V(0, 0, .0014), e+d*.0105-V(0, 0, .0016)], 9), np.array([.0030, .0031, .0030, .0028, .0025, .0021, .0016, .0011, .0002])*r0/.0082, 10, cap=False); return [((v, f), 1.), ((cl, cf), 2.)]
    for a, L in ((A, .128), (0., .136), (-A, .128)):
        for g, w in toe(a, L, .0082): parts.append(g); web.append(np.full(len(g[0]), w))
    v, f = tube(catmull([V(-.020, 0, .008), V(-.036, 0, .006), V(-.047, 0, .002)], 12), .0066*np.sqrt(np.linspace(1, .01, 12)), 12, cap=False); parts.append((v, f)); web.append(np.ones(len(v)))
    nr, na = 26, 73; r = np.linspace(0, 1, nr)[:, None]; a = np.linspace(-1, 1, na)[None]; toe_ = np.abs(np.cos(a*np.pi)); edge = (.094+.026*toe_**2.5-.004*np.abs(a)); ang = a*A
    X = -.030+r*(np.cos(ang)*edge+.030); Y = np.sin(ang)*r*edge*1.02; tt = r*edge/.13; zm = .0098*(1-.42*tt)-.0075*tt**3-.0034*(1-toe_**2)*np.sin(r*np.pi*.9)-.0010*np.sin(r*34+3*np.cos(a*6))*(1-toe_**2)*r; th = .0011+.0022*toe_**8
    up, dn = np.stack([X, Y, zm+th], -1).reshape(-1, 3), np.stack([X, Y, zm-th], -1).reshape(-1, 3); q = grid_faces(nr, na); K = nr*na; rim = [[(nr-1)*na+j, (nr-1)*na+j+1, K+(nr-1)*na+j+1, K+(nr-1)*na+j] for j in range(na-1)]
    parts.append((np.vstack([up, dn]), [tuple(x) for x in np.vstack([q, q[:, ::-1]+K, np.array(rim)])])); web.append(np.tile(np.broadcast_to(toe_**6, (nr, na)).ravel(), 2))
    v, f = merge(parts); return v, np.array(f), np.concatenate(web)
SAD_X, SAD_L = -.355, .265
def seat(X):
    """soft body on a hard saddle: whatever would sink into the leather is pressed up on top of it"""
    x, y, z = X[..., 0], np.abs(X[..., 1]), X[..., 2]; u = np.clip((x-SAD_X)/SAD_L, 0, 1); w = .105*(1-smooth(u, .15, .75))+.020+.010*np.sin(u*np.pi); top = .655+.012*(1-u)**2-.010*np.sin(u*np.pi)+.012*smooth(u, .8, 1)-.040*np.minimum(y/w, 1)**3*(1-.3*u)+.009
    m = (1-smooth(y, w+.004, w+.050))*smooth(x, SAD_X-.060, SAD_X-.006)*(1-smooth(x, SAD_X+SAD_L+.004, SAD_X+SAD_L+.060)); d = top-z; k = .012; lift = np.where(d > 5*k, d, k*np.log1p(np.exp(np.minimum(d/k, 6.)))); lift = np.where(d < -4*k, 0, lift); Z = X.copy(); Z[..., 2] += m*lift; return Z

class Pelican:
    NT, NN, NS = 46, 46, 40          # torso rings, neck rings, sides
    RE = .0290                       # eye radius
    NB = 84; browj = np.random.default_rng(12).uniform(-1, 1, (84, 4))      # every brow feather has its own mind
    EYE = V(.031, .0385, .0175)

    def __init__(s, detail=1.0, seed=3):
        s.rng = np.random.default_rng(seed); s.detail = detail
        s.R = s.NT+s.NN; s.foot0 = foot_mesh()
        P = {k: v for k, v in DEF.items()}; s._rest = None
        g = s.body_grid(P); s._rest = g
        C = g['C']; s.arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); s.radr = g['rad']
        s._init_body_feathers(); s._init_fuzz(); s._init_head(); s._init_wings(); s._init_tail()
        s.topo = s._topology()

    # ------------------------------------------------------------ frames
    def torso_frame(s, p):
        R = Rz(D(p['tyaw']))@Rx(D(p['troll'])); a = D(p['pitch'])
        ax = R@V(math.cos(a), 0, math.sin(a)); n = R@V(-math.sin(a), 0, math.cos(a)); return ax, n, R@V(0, 1, 0)
    def head_frame(s, p):
        return Rz(D(p['hyaw']))@Ry(-D(p['hpitch']))@Rx(D(p['hroll'])), np.asarray(p['head'], float)
    def body_grid(s, p):
        ax, n, sd = s.torso_frame(p); hip = np.asarray(p['hip'], float); br = 1+.025*p['breath']; ar = p['arch']
        ctl = np.array([[-.215, .075], [-.15, .068], [-.07, .055], [.03, .038+ar*.02], [.13, .025+ar*.03], [.235, .022+ar*.01], [.315, .04], [.365, .058]])
        T = catmull(hip+ctl[:, :1]*ax+ctl[:, 1:]*n, s.NT)
        rt = np.interp(np.linspace(0, 1, s.NT), np.linspace(0, 1, 8), [.022, .068, .122, .158, .170*br, .158*br, .118, .078])
        k = np.array([1, 2, 1])/4.
        for _ in range(4): rt[1:-1] = np.convolve(rt, k, 'valid')
        Rh, hp = s.head_frame(p); p0 = T[-1]; p3 = hp+Rh@V(-.018, 0, -.010)
        t0 = nrm(T[-1]-T[-3]); t1 = Rh@nrm(V(.42, 0, 1)); d = np.linalg.norm(p3-p0)
        N = bezier(p0, p0+t0*d*.42*p['neck0'], p3-t1*d*.46*p['neck1'], p3, np.linspace(0, 1, s.NN+1)[1:])
        C = np.vstack([T, N]); q = np.linspace(0, 1, s.NN+1)[1:]
        rn = np.interp(q, [0, .12, .3, .55, .8, 1], [.078, .066, .054, .049, .049, .044]); rad = np.concatenate([rt, rn])
        for _ in range(10):
            a, b = s.NT-7, s.NT+9; C[a:b] = (C[a-1:b-1]+2*C[a:b]+C[a+1:b+1])/4; rad[a:b] = (rad[a-1:b-1]+2*rad[a:b]+rad[a+1:b+1])/4
        Tn = nrm(np.gradient(C, axis=0)); w = np.concatenate([np.zeros(s.NT), smooth(q)])[:, None]
        U = n*(1-w)+(Rh@V(-1, 0, .42))*w; U = nrm(U-Tn*np.sum(U*Tn, 1, keepdims=True)); S = np.cross(U, Tn)
        ph = np.linspace(0, 2*np.pi, s.NS, endpoint=False)
        bel = np.concatenate([smooth(np.linspace(0, 1, s.NT), .1, .5)*(1-smooth(np.linspace(0, 1, s.NT), .75, 1)), np.zeros(s.NN)])  # belly sag
        cs, sn = np.cos(ph)[None], np.sin(ph)[None]; dn = np.where(sn < 0, 1+.10*bel[:, None], 1-.06*bel[:, None])
        X = C[:, None]+(rad[:, None]*cs*(1+.03*bel[:, None]))[..., None]*S[:, None]+(rad[:, None]*sn*dn)[..., None]*U[:, None]
        return dict(C=C, rad=rad, T=Tn, U=U, S=S, X=X)
    @staticmethod
    def grid_normals(X):
        du = np.gradient(X, axis=0); dv = np.roll(X, -1, 1)-np.roll(X, 1, 1); return nrm(np.cross(dv, du))
    def sample(s, G, r, ph):
        """bilinear sample of a ring grid at ring coordinate r and angle ph"""
        r = np.clip(r, 0, G.shape[0]-1.001); i = r.astype(int); t = (r-i)[:, None]; q = (ph/(2*np.pi) % 1.)*s.NS; j = q.astype(int) % s.NS; u = (q-np.floor(q))[:, None]; j1 = (j+1) % s.NS
        return (G[i, j]*(1-u)+G[i, j1]*u)*(1-t)+(G[i+1, j]*(1-u)+G[i+1, j1]*u)*t

    # ------------------------------------------------------------ precomputation
    def _place(s, a0, a1, lf, rowk, colk, wf):
        """staggered rows of (arc, phi) between arc lengths a0..a1; lf(a)->length"""
        out = []; a = a0; k = 0
        while a < a1:
            l = lf(a); r = np.interp(a, s.arc, s.radr); w = l*wf; n = max(6, int(2*np.pi*r/(w*colk)))
            ph = (np.arange(n)+.5*(k % 2)+s.rng.uniform(-.22, .22, n))/n*2*np.pi
            out.append(np.stack([np.full(n, a)+s.rng.uniform(-.18, .18, n)*l*rowk, ph, l*s.rng.uniform(.85, 1.15, n), np.full(n, w)*s.rng.uniform(.9, 1.1, n)], 1)); a += l*rowk; k += 1
        return np.vstack(out)
    def _init_body_feathers(s):
        A = s.arc; tot = A[-1]; na = A[s.NT-1]
        lf = lambda a: float(np.interp(a, [0, .12, .3, na-.02, na+.08, tot], [.085, .070, .056, .040, .023, .013]))
        F = s._place(.02, tot-.004, lf, .30/s.detail**.5, 1.05/s.detail**.5, .30); N = len(F); s.bf = F
        nx, ny = 6, 4; s.bfn = (nx, ny); x, y, w = blade(nx, ny, 'contour')
        yaw = s.rng.normal(0, .13, N); L, W = F[:, 2, None, None], F[:, 3, None, None]
        X = L*x[None, :, None]*np.ones((1, 1, ny)); Y = W*w[None, :, None]*y[None, None]
        c, sn = np.cos(yaw)[:, None, None], np.sin(yaw)[:, None, None]; dx = X*c-Y*sn; dy = X*sn+Y*c
        a = F[:, 0, None, None]-dx; s.b_over = np.maximum(-a, 0).ravel(); a = np.maximum(a, 0)
        r = np.interp(a, s.arc, np.arange(s.R)); rr = np.maximum(np.interp(a, s.arc, s.radr), .02)
        s.b_r = r.ravel(); s.b_ph = (F[:, 1, None, None]+dy/rr).ravel()
        lift = s.rng.uniform(.10, .24, N)[:, None, None]; s.b_off = (.0018+lift*X*.55+.10*W*(1-y[None, None]**2)*w[None, :, None]).ravel()
        s.b_ruf = (X*(.5+s.rng.random(N)[:, None, None])).ravel()
    def _init_fuzz(s):
        rng = s.rng; na = s.arc[s.NT-1]; tot = s.arc[-1]; k = s.detail
        def pts(n, lo, hi): return rng.uniform(lo, hi, int(n*k)), rng.uniform(0, 2*np.pi, int(n*k))
        a1, p1 = pts(34000, .03, na); a2, p2 = pts(46000, na, tot)
        a = np.concatenate([a1, a2]); ph = np.concatenate([p1, p2]); N = len(a)
        L = np.concatenate([rng.uniform(.012, .030, len(a1)), rng.uniform(.007, .017, len(a2))])
        lift = rng.uniform(.18, .75, N); yaw = rng.normal(0, .35, N); K = 4; t = np.linspace(0, 1, K)[None]
        dx = L[:, None]*t*np.cos(yaw)[:, None]; aa = np.maximum(a[:, None]-dx, 0); rr = np.maximum(np.interp(aa, s.arc, s.radr), .02)
        s.f_r = np.interp(aa, s.arc, np.arange(s.R)).ravel(); s.f_ph = (ph[:, None]+L[:, None]*t*np.sin(yaw)[:, None]/rr).ravel()
        base = np.interp(a, [0, .3, na, na+.1], [.010, .008, .005, .002])
        s.f_off = (base[:, None]+L[:, None]*(t*np.sin(lift)[:, None])*(1-.25*t)).ravel(); s.f_ruf = (L[:, None]*t).ravel(); s.f_n = N; s.f_K = K

    def skull_fn(s, d):
        """unit direction (head space) -> point on skull"""
        x, y, z = d[..., 0], d[..., 1], d[..., 2]
        r = V(.076, .0600, .0625); P = d*r
        f = smooth(x, .15, 1.)                        # taper forehead into bill
        P = P.copy(); P[..., 2] = P[..., 2]*(1-.45*f)-.010*f; P[..., 1] *= 1-.36*f; P[..., 0] += .012*f
        P[..., 2] += .006*smooth(z, .3, 1)*(1-f)*smooth(x, -.8, .1)
        chk = np.exp(-((x-.25)**2/.10+(z+.45)**2/.10)); P[..., 1] += np.sign(y)*chk*.007*np.abs(y)**.5
        return P
    def _init_head(s):
        nu, nv = 40, 48; th = np.linspace(.02, np.pi-.02, nu)[:, None]; ph = np.linspace(0, 2*np.pi, nv, endpoint=False)[None]
        d = np.stack([np.cos(th)*np.ones_like(ph), np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph)], -1); s.sk = s.skull_fn(d).reshape(-1, 3); s.sk_f = grid_faces(nu, nv, True)
        e = s.EYE*V(1, 1, 1); q = s.sk*V(1, 0, 1)+np.abs(s.sk*V(0, 1, 0)); dv = (q-e)*V(.80, .8, 1.15); dv[:, 0] = np.where(dv[:, 0] > 0, dv[:, 0]*.62, dv[:, 0])
        s.sk_skin = 1-smooth(np.linalg.norm(dv, axis=1), .034, .044)
        rng = s.rng; n = int(52000*s.detail); d = nrm(rng.normal(size=(n, 3))); P = s.skull_fn(d)
        q = P*V(1, 0, 1)+np.abs(P*V(0, 1, 0)); dv = (q-e)*V(.80, .8, 1.15); dv[:, 0] = np.where(dv[:, 0] > 0, dv[:, 0]*.62, dv[:, 0]); r = np.linalg.norm(dv, axis=1)
        keep = (r > .0385+rng.normal(0, .0015, n)) & (P[:, 0] < .070+rng.normal(0, .002, n)); P, d = P[keep], d[keep]
        N = nrm(d/V(.076, .0585, .0625)); flow = V(-1, 0, .10)+rng.normal(0, .16, P.shape); flow[:, 2] -= .35*np.sign(-P[:, 2])*0; flow = nrm(flow-N*np.sum(flow*N, 1, keepdims=True))
        L = rng.uniform(.005, .012, len(P))*(1+1.3*smooth(-P[:, 0], .0, .07)*smooth(P[:, 2], -.02, .04)); lift = rng.uniform(.25, .7, len(P)); K = 4; t = np.linspace(0, 1, K)[None, :, None]
        s.h_K = K; s.h_n = len(P); s.hf = (P[:, None]+L[:, None, None]*t*(flow[:, None]*np.cos(lift)[:, None, None]+N[:, None]*np.sin(lift)[:, None, None]*(1-.35*t))).reshape(-1, 3)
        s.hf_lift = (N[:, None]*L[:, None, None]*t).reshape(-1, 3)
        # eye sphere
        nu, nv = 48, 64; th = np.linspace(0, np.pi, nu)[:, None]; ph = np.linspace(0, 2*np.pi, nv, endpoint=False)[None]
        e = np.stack([np.cos(th)*np.ones_like(ph), np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph)], -1).reshape(-1, 3)
        bulge = 1+.055*np.exp(-(np.arccos(np.clip(e[:, 0], -1, 1))/.55)**2); s.eye_u = e; s.eye_v = e*bulge[:, None]; s.eye_f = grid_faces(nu, nv, True)
        # crest: long soft plumes at the nape
        m = 26; s.cr_y = rng.normal(0, .5, m); s.cr_a = rng.uniform(0, 1, m); s.cr_L = rng.uniform(.055, .115, m)
    def _init_wings(s):
        rng = s.rng; F = []
        def row(n, q0, q1, L0, L1, W, lay, top, dark, kind): # layer: normal offset; top: +1 upper, -1 under
            for i in range(n):
                q = lerp(q0, q1, i/(n-1)); F.append((q, lerp(L0, L1, i/(n-1))*rng.uniform(.96, 1.04), W, lay+i*.00035, top, dark, rng.normal(0, .03), kind, 0))
        row(11, .73, 1.0, .235, .285, .0185, .0, 1, 1., 1); row(16, .28, .72, .165, .225, .0175, -.002, 1, .92, 1); row(7, .02, .26, .15, .165, .021, -.003, 1, .25, 1)
        for top in (1, -1):
            row(30, .02, .97, .095, .105, .0165, .007, top, .06, 2); row(32, .0, .98, .066, .070, .0145, .012, top, 0, 2)
            row(34, .0, .98, .046, .046, .0125, .017, top, 0, 2); row(36, .0, .99, .034, .030, .0105, .021, top, 0, 2)
        s.wf = np.array(F); A = []
        for i in range(30):
            q = .0+.96*i/29; n = int(lerp(17, 9, q))
            for j in range(n): A.append((q+rng.normal(0, .008), (j+.5*(i % 2)+rng.uniform(-.2, .2))/n*2*np.pi, lerp(.050, .030, q)*rng.uniform(.85, 1.15), lerp(.0165, .0105, q), rng.uniform(.12, .30)))
        yk = np.array([(-(k+.5)/4*.055, 2*np.pi*(j+.5*(k % 2))/16+rng_y.uniform(-.1, .1), rng_y.uniform(.060, .072), rng_y.uniform(.0125, .0150), rng_y.uniform(.02, .05)) for rng_y in [np.random.default_rng(77)] for k in range(4) for j in range(16)])      # shoulder yoke: feathers rooted inside the body that lie out over the joint
        s.af = np.vstack([np.array(A), yk])
    def _init_tail(s):
        n = 15; s.tl = np.linspace(-1, 1, n); s.tlL = .135-.03*np.abs(s.tl)

    # ------------------------------------------------------------ parts
    def bill(s, p, Rh, hp):
        sm = p['smile']; n = 44; t = np.linspace(0, 1, n); x = .050+.405*t
        zc = -.010-.040*t**1.6; hook = smooth(t, .955, 1.)
        w = np.interp(t, [0, .1, .35, .6, .82, .93, 1], [.0365, .0335, .0255, .0215, .0225, .0190, .0075]); h = np.interp(t, [0, .1, .3, .6, .9, 1], [.0275, .021, .0135, .0095, .0085, .0050])
        lift = sm*.009*np.exp(-((t-.02)/.10)**2)-sm*.0015*np.exp(-((t-.32)/.14)**2)
        m = 18; a = np.linspace(0, 2*np.pi, m, endpoint=False); ca, sa = np.cos(a), np.sin(a)
        ridge = np.exp(-(ca/.30)**2)*(sa > 0)
        Y = w[:, None]*np.sign(ca)*np.abs(ca)**.85; Zt = np.where(sa > 0, h[:, None]*(np.abs(sa)**.8+.30*ridge), h[:, None]*.32*sa)
        Z = zc[:, None]+Zt-.011*hook[:, None]**1.6+lift[:, None]*(np.abs(ca)**.6)
        X = np.broadcast_to((x-.004*hook)[:, None], Y.shape); U = np.stack([X, Y, Z], -1)
        # lower rim (hinged)
        j = -D(p['jaw']); hg = V(.040, 0, -.020); rl = np.stack([x[:-1]*1., np.maximum(w[:-1]-.0035, .003), (zc-.0075-.004*(1-t)+lift)[:-1]], -1)
        Rj = Ry(-j); mir = V(1, -1, 1); q = lambda P: hg+(P-hg)@Rj.T
        rim = np.vstack([rl, (rl*mir)[::-1][1:]]) if False else np.vstack([rl, [[x[-1]-.012, 0, zc[-2]-.0085]], (rl*mir)[::-1]])
        rim = q(rim); rv, _ = tube(rim, np.interp(np.linspace(0, 1, len(rim)), [0, .1, .5, .9, 1], [.0062, .0050, .0034, .0050, .0062]), 8, cap=False)
        # pouch: from the throat (behind the hinge) to near the tip
        pu = 34; pv = 21; u = np.linspace(0, 1, pu); xs = np.linspace(-.012, .425, pu); ts = clamp((xs-.050)/.405)
        ww = np.interp(ts, t, w)-.0045; ww = np.where(xs < .05, lerp(.026, .032, smooth(xs, -.012, .05)), ww); zr = np.interp(ts, t, zc-.008-.004*(1-t)+lift)
        zr = zr-.030*(1-smooth(xs, -.012, .055)); full = p['pouch']; dep = (.016+.150*full)*np.sin(np.pi*clamp(u**.62))**.85*(1-.35*u)+.003
        v = np.linspace(-1, 1, pv); sag = (1-np.abs(v)**2.3)**.72; bulge = 1+.38*full*np.sin(np.pi*u)[:, None]*np.sin(np.pi*np.abs(v))[None]*(1-u[:, None]*.5)
        PY = ww[:, None]*np.sign(v)[None]*np.abs(v)[None]**.8*bulge+p['pouchsw']*.05*dep[:, None]/.1*sag[None]
        wr = .0011*np.sin(v[None]*26+4*np.sin(u[:, None]*7))*np.sin(np.pi*u)[:, None]*(1-full*.7)
        PZ = zr[:, None]-(dep[:, None]+wr)*sag[None]; G = np.stack([np.broadcast_to(xs[:, None], PY.shape), PY, PZ], -1)
        wj = smooth(xs, -.012, .05)[:, None, None]; G = G*(1-wj)+q(G)*wj
        W = lambda P: hp+P.reshape(-1, 3)@Rh.T
        return dict(bill=W(U), rim=W(rv), pouch=W(G))
    def eyes(s, p, Rh, hp):
        E, L, B = [], [], []; r = s.RE
        for sd, k in ((1, 'L'), (-1, 'R')):
            c = s.EYE*V(1, sd, 1); F = nrm(V(.72, sd*.69, .05)); U = nrm(V(0, 0, 1)-F*F[2]); S = np.cross(U, F)*-sd   # S points to the bill side
            B0 = np.stack([F, np.cross(U, F), U], 1)
            gy, gp = p['gyaw'], p['gpitch']; tgt = V(math.cos(D(gy))*math.cos(D(gp)), math.sin(D(gy))*math.cos(D(gp)), math.sin(D(gp))); axx = np.cross(F, tgt); sn = np.linalg.norm(axx); an = math.atan2(sn, F@tgt)
            an = D(31)*math.tanh(an*p['verge']/D(31)); gz = rot(axx/max(sn, 1e-6), an) if sn > 1e-5 else np.eye(3)
            ev = s.eye_v@(gz@B0).T; hide = smooth(-(ev@F), -.20, .10)*smooth(ev@S, .15, .45)      # the back of the eyeball, towards the bill, tucks in behind the lid
            E.append(hp+(c+ev*(r*(1-.16*hide))[:, None])@Rh.T)
            na, ne = 33, 12; a = np.linspace(-D(92), D(92), na); ca = np.maximum(np.cos(a), 0)**.75; sa = np.sin(a)
            for up in (1, 0):
                if up:
                    e0 = lerp(D(62), -D(16), p['lid'+k]); ed = e0*ca+D(p['tilt'+k])*sa*(np.maximum(np.cos(a), 0)**.35); top = D(100)
                else:
                    e0 = lerp(-D(58), D(4), p['low'+k]); ed = e0*ca; top = -D(100)
                if up: edU = ed
                else: ed = np.minimum(ed, edU-D(.5))
                tt = np.linspace(0, 1, ne)[:, None]; el = ed+(top-ed)*tt**1.15; rr = r*np.where(tt < .02, 1.030, np.where(tt < .14, 1.095+.02*np.sin(np.pi*tt/.14), 1.085+.03*tt))
                P = c+rr[..., None]*(np.cos(el)[..., None]*(np.cos(a)[None, :, None]*F+np.sin(a)[None, :, None]*S)+np.sin(el)[..., None]*U); sr_ = V(.076, .0600, .0625); wb = smooth(np.maximum(tt*np.ones_like(a), np.abs(a)[None]/D(92)*(tt > .10)), .80, 1.)[..., None]; P = P*(1-wb)+s.skull_fn(nrm(P/sr_))*1.012*wb; L.append(hp+P.reshape(-1, 3)@Rh.T)
            # brow tuft
            nb = s.NB; J = s.browj; q = np.clip(np.linspace(-1, .66, nb)+J[:, 3]*.06, -1, .70); row = (np.arange(nb) % 4-1.5)[:, None]; bt = D(p['btilt'+k]); lift = p['brow'+k]
            base = c+U*(r*1.22+lift*.015-.0040*q[:, None]**2+np.sin(bt)*q[:, None]*.020+row*.00125*(1-.55*np.abs(q[:, None])))+F*(r*.45)+S*(q*.0200-.001)[:, None]
            sr = V(.076, .0600, .0625); dd = nrm(base/sr); base = s.skull_fn(dd)*1.012+nrm(dd/sr)*(.0010+.0016*np.exp(-(q[:, None]/.5)**2))   # hug the skull, ride over the eye
            nn = nrm(nrm(dd/sr)+F*.25); out_ = nrm(-S-U*np.sin(bt)*1.0-F*.22); upw = np.cross(nn, out_); upw = nrm(upw*np.sign(upw@U)[:, None])
            dr = nrm(out_*.80+upw*(.44+.16*lift+.10*row+.34*J[:, :1])+nn*(.24+.13*J[:, 1:2])); B.append((base, dr, nrm(nn-dr*np.sum(nn*dr, 1, keepdims=True))))
        bb = [np.vstack([b[i] for b in B]) for i in range(3)]; m = len(bb[0]); LL = np.tile((.0128+.0062*np.cos(np.linspace(-1.35, 1.35, m//2)))*(1+.26*s.browj[:, 2]), 2)
        x7 = np.array([0, .16, .34, .54, .74, .90, 1.]); pr = np.array([.55, .95, 1., .92, .70, .40, .08])*.00108; a5 = np.linspace(0, 2*np.pi, 5, endpoint=False); sd_ = nrm(np.cross(bb[2], bb[1]))      # round, tapering filaments: they read from every side
        bv = (bb[0][:, None, None]+(LL[:, None]*x7)[..., None, None]*bb[1][:, None, None]+(LL[:, None]*.17*x7**2)[..., None, None]*bb[2][:, None, None]+pr[None, :, None, None]*(np.cos(a5)[None, None, :, None]*sd_[:, None, None]*1.25+np.sin(a5)[None, None, :, None]*bb[2][:, None, None])).reshape(2, -1, 3)
        for i, sd in enumerate((1, -1)):                      # the brow rides on top of eyelid and skull, it never sinks into them
            c = s.EYE*V(1, sd, 1); lay = .0004*(np.repeat(np.arange(m//2), 35) % 4)[:, None]
            for _ in range(2):
                e = bv[i]-c; d_ = np.linalg.norm(e, axis=1, keepdims=True); need = r*1.155+lay; bv[i] = np.where(d_ < need, c+e/d_*need, bv[i])
                sk = nrm(bv[i]/V(.076, .0600, .0625)); w_ = s.skull_fn(sk)*1.03; short = np.linalg.norm(bv[i], axis=1, keepdims=True) < np.linalg.norm(w_, axis=1, keepdims=True); bv[i] = np.where(short, w_, bv[i])
        brow = hp+bv.reshape(-1, 3)@Rh.T
        return dict(eye=np.vstack(E), lids=np.vstack(L), brow=brow)
    def crest(s, p, Rh, hp):
        c = p['crest']; b = np.stack([-.050-.018*s.cr_a, s.cr_y*.020, .036-.030*s.cr_a], -1)
        el = D(-28)+c*D(88)+(s.cr_a-.5)*D(-34); d = np.stack([-np.cos(el), s.cr_y*.30, np.sin(el)], -1); n = np.stack([np.sin(el), 0*el, np.cos(el)], -1)
        return feathers(hp+b@Rh.T, d@Rh.T, n@Rh.T, s.cr_L, s.cr_L*.075, 10, 3, 'plume', .2, .34-.2*c)

    def wing(s, p, side):
        sd = 1 if side == 'L' else -1; ax, n, lat = s.torso_frame(p); hip = np.asarray(p['hip'], float); mir = V(1, sd, 1)
        Rt = Rz(D(p['tyaw']))@Rx(D(p['troll'])); S0 = hip+ax*.262+n*.045+lat*sd*.118
        spec = p['wing'+side]; spec = [(spec, 1.)] if isinstance(spec, str) else spec; tot = sum(w for _, w in spec); P = {}
        for nm, w in spec:
            q = dict(WP[nm]); w = w/tot
            for k, v in q.items():
                if k == 'ls': val = v
                elif k == 'W': val = (np.asarray(p['grip'+side], float)-S0) if v is None else Rt@(v*mir)
                else: val = (Rt@nrm(v*mir)) if nm != 'grip' else nrm(v*mir)
                P[k] = P.get(k, 0)+w*val
        la, lb, lh = .245, .265, .145*lerp(.62, 1, clamp((P['ls']-.62)/.38)); W = S0+P['W']; dv = W-S0; d = np.linalg.norm(dv); mx = (la+lb)*.985
        if d > mx: W = S0+dv/d*mx; dv = W-S0; d = mx
        d = max(d, .06); u = dv/np.linalg.norm(dv); h = nrm(P['E']-u*(P['E']@u)); x = (la*la-lb*lb+d*d)/(2*d); y = math.sqrt(max(la*la-x*x, 0)); El = S0+u*x+h*y
        tip = W+nrm(P['T'])*lh; J = np.array([S0-lat*sd*.03, S0, El, W, tip]); arm_ = catmull(J, 41); arm = arm_[10:]          # S..tip
        qa = np.concatenate([np.linspace(0, .28, 11), np.linspace(.28, .72, 11)[1:], np.linspace(.72, 1, 11)[1:]]); f = s.wf
        q = f[:, 0]; R = np.stack([np.interp(q, qa, arm[:, i]) for i in range(3)], 1); A = nrm(np.gradient(arm, axis=0)); A = nrm(np.stack([np.interp(q, qa, A[:, i]) for i in range(3)], 1))
        di, dm, do = nrm(P['di']), nrm(P['dm']), nrm(P['do']); t1 = smooth(q, 0, .6)[:, None]; t2 = smooth(q, .66, 1.)[:, None]
        dr = nrm((di*(1-t1)+dm*t1)*(1-t2)+do*t2); dr = nrm(dr+f[:, 6:7]*A)
        up = nrm(P['up']); N = np.cross(A, dr); N *= np.sign(N@up)[:, None]; bad = np.linalg.norm(N, axis=1) < .15; N[bad] = up; N = nrm(N*.8+up*.2)
        ls = P['ls']; top = f[:, 4:5]; big = f[:, 7] == 1; L = f[:, 1]*np.where(big, ls, lerp(1, ls, .5)); wd = f[:, 2]*np.where(big, lerp(1, ls, .35), 1)
        flex = p['flap']*.22; R0 = R+N*top*f[:, 3:4]*np.where(big, 1, .75)[:, None]
        dir2 = nrm(dr-N*top*np.where(big, 0, .16)[:, None]); out = []
        for k, nx in ((1, 12), (2, 7)):
            m = f[:, 7] == k; out.append(feathers(R0[m], dir2[m], (N*top)[m], L[m], wd[m], nx, 5, 'flight' if k == 1 else 'contour', .18, (.07+(.10*q[m]*flex/.22 if k == 1 else .02))*np.where(k == 1, 1, 1)))
        rad = np.interp(np.linspace(0, 1, len(arm)), [0, .3, .5, .72, 1], [.056, .036, .029, .022, .007]); bare = rad*(1-.10*(1-smooth(np.linspace(0, 1, len(arm)), 0, .22))); u_ = (np.arange(10)/10.)[:, None]; in_ = hip+ax*.215-S0; stub = arm[0]+(1-u_)*.8*in_; av, _ = tube(np.vstack([stub, arm]), np.concatenate([bare[0]*u_[:, 0]**.8+.0004, bare]), 12, cap=False)      # the shoulder tapers to a closed point deep inside the body
        yoke = np.minimum(s.af[:, :1], 0); i = np.maximum(s.af[:, 0], 0)*(len(arm)-1.001); k0 = i.astype(int); tt = (i-k0)[:, None]; Lp = lambda Q: Q[k0]*(1-tt)+Q[k0+1]*tt
        Ta = nrm(np.gradient(arm, axis=0)); c = Lp(arm)+yoke*nrm(-in_*.6+(arm[3]-arm[0])*4); Ta = nrm(Lp(Ta)); e1 = nrm(np.cross(Ta, V(.03, .02, 1))); e2 = np.cross(Ta, e1); rd = np.cos(s.af[:, 1:2])*e1+np.sin(s.af[:, 1:2])*e2; ra = np.interp(i, np.arange(len(arm)), rad)[:, None]
        q2 = np.maximum(s.af[:, 0], 0); drA = nrm((di*(1-smooth(q2, 0, .6))[:, None]+dm*smooth(q2, 0, .6)[:, None])*.55+Ta*.62); drA = nrm(drA-rd*np.sum(drA*rd, 1, keepdims=True))
        out.append(feathers(c+rd*(ra-.002), nrm(drA+rd*s.af[:, 4:5]), rd, s.af[:, 2], s.af[:, 3], 6, 4, 'contour', .22, .14))
        # three fingertip feathers curling over the grip
        g = sum(w for nm, w in spec if nm == 'grip')/tot; fd = nrm(P['T']); fn = nrm(np.cross(fd, lat)*1.0+V(0, 0, .3)); k = np.arange(4)-1.5
        fr = W+fd*lh*.35+lat*sd*(-k[:, None]*.013)+V(0, 0, .010); L4 = np.full(4, .092)*(.35+.65*g)
        fing = feathers(fr, nrm(fd+V(0, 0, .10)+lat*sd*(-k[:, None]*.10)), np.ones((4, 1))*fn, L4, np.full(4, .0105), 9, 5, 'flight', .25, .10+.62*g)
        return out[0], out[1], av, fing, out[2]
    def leg(s, p, side):
        sd = 1 if side == 'L' else -1; ax, n, lat = s.torso_frame(p); hip = np.asarray(p['hip'], float); H = hip+ax*.055-n*.055+lat*sd*.078
        ft = p['foot'+side]
        if ft is None:
            a = p['crank']+(0 if side == 'R' else np.pi); ped = BB+V(CRANK*math.cos(a), sd*PED_Y, -CRANK*math.sin(a)); pit = -8-14*math.sin(a+.6); yaw = 6*sd; pos = ped+V(0, 0, .016)-Rz(D(yaw))@Ry(-D(pit))@V(.040, 0, 0)
        else: pos, pit, yaw = np.asarray(ft[0], float), ft[1], ft[2]
        Rf = Rz(D(yaw))@Ry(-D(pit)); ank = pos+Rf@V(-.038, 0, .040); la, lb = .285, .285; dv = ank-H; d = np.linalg.norm(dv); d0 = min(d, (la+lb)*.995); u = dv/d
        kd = nrm(V(p['knee'], sd*(.35 if p['knee'] > 0 else .10), .25 if p['knee'] > 0 else .05)); h = nrm(kd-u*(kd@u)); x = (la*la-lb*lb+d0*d0)/(2*d0); K = H+u*x+h*math.sqrt(max(la*la-x*x, 0))
        P = np.vstack([catmull([H, lerp(H, K, .5), K, lerp(K, ank, .5), ank], 41), ank+bezier(V(0, 0, 0), Rf.T@nrm(ank-K)*.016, V(.004, 0, -.030), V(.034, 0, -.0315), np.linspace(0, 1, 10)[1:])@Rf.T]); sl = np.linspace(0, 1, 41); rr = np.concatenate([np.interp(sl, [0, .28, .45, .50, .56, .75, .93, 1], [.058, .036, .0165, .0178, .0145, .0112, .0124, .0138]), np.interp(np.linspace(0, 1, 10)[1:], [0, .3, 1], [.0140, .0136, .0068])])
        lv, _ = tube(P, rr, 18, up=lat, cap=False)            # reference axis sideways: a leg never points sideways, so it never twists
        fv = pos+s.foot0[0]@Rf.T
        # feathered thigh
        m = 70; q = s.tq[side]; i = q[:, 0]; Th = P[:21]; c = np.stack([np.interp(i, np.linspace(0, 1, 21), Th[:, k]) for k in range(3)], 1); T = nrm(K-H); e1 = nrm(np.cross(T, V(0, 1, .01))); e2 = np.cross(T, e1)
        rd = np.cos(q[:, 1:2])*e1+np.sin(q[:, 1:2])*e2; tr = np.interp(i, [0, .5, .92], [.056, .040, .020])[:, None]
        tv = feathers(c+rd*tr, T+rd*.16, rd, q[:, 2], q[:, 2]*.30, 6, 5, 'contour', .3, .12)
        return lv, fv, tv
    def tail_f(s, p):
        ax, n, lat = s.torso_frame(p); hip = np.asarray(p['hip'], float); q = s.tl[:, None]; b = hip-ax*.175+n*(.075-.010*q**2)+lat*q*.030
        d = -ax*1.0+n*(-.05+.45*p['tail'])+lat*q*.55; return feathers(b, d, np.ones((len(q), 1))*n+lat*q*.25, s.tlL, np.full(len(q), .0165), 9, 5, 'flight', .2, .08)
    def scarf_wrap(s, g):
        """two overlapping knitted loops that ride on the neck"""
        out = []
        for k, (r0, bulk, ph0, slope) in enumerate(((s.NT+1.2, .0205, .3, 1.4), (s.NT+5.2, .0185, 2.2, -1.3))):
            m = 72; a = np.linspace(0, 2*np.pi, m, endpoint=False); ri = r0+slope*np.sin(a+ph0); i = ri.astype(int); t = (ri-i)[:, None]; L = lambda A: A[i]*(1-t)+A[i+1]*t
            C, S, U, T = L(g['C']), L(g['S']), L(g['U']), L(g['T']); r = (g['rad'][i]*(1-t[:, 0])+g['rad'][i+1]*t[:, 0])+.010+.0035*np.sin(a*3+k)+.002*np.sin(a*7+2*k)
            rad = np.cos(a)[:, None]*S+np.sin(a)[:, None]*U; cen = C+rad*r[:, None]; nb = 14; b = np.linspace(0, 2*np.pi, nb, endpoint=False)
            th = bulk*(1+.10*np.sin(a*5+k)); P = cen[:, None]+(np.cos(b)[None]*th[:, None]*.62)[..., None]*rad[:, None]+(np.sin(b)[None]*th[:, None]*1.28)[..., None]*T[:, None]; out.append(P.reshape(-1, 3))
        return np.vstack(out)
    def scarf_anchor(s, g, off=0.):
        """where the loose tail leaves the wrap: back-left of the neck"""
        i = s.NT+3; a = D(128+off); rad = math.cos(a)*g['S'][i]+math.sin(a)*g['U'][i]; return g['C'][i]+rad*(g['rad'][i]+.018), g['T'][i], np.cross(g['T'][i], rad), rad

    # ------------------------------------------------------------ whole bird
    def pose(s, **kw):
        p = dict(DEF); p.update(kw); g = s.body_grid(p); X = g['X']; X = seat(X) if p.get('seat', p['footL'] is None or p['footR'] is None) else X; g['X'] = X; N = s.grid_normals(X); Rh, hp = s.head_frame(p); o = {}
        o['skin'] = X.reshape(-1, 3); ruf = p['ruffle']
        P = s.sample(X, s.b_r, s.b_ph); Nn = nrm(s.sample(N, s.b_r, s.b_ph)); ax = g['T'][0]; o['coat'] = P+Nn*(s.b_off+s.b_ruf*ruf*.45)[:, None]-ax*s.b_over[:, None]
        P = s.sample(X, s.f_r, s.f_ph); Nn = nrm(s.sample(N, s.f_r, s.f_ph)); o['fuzz'] = np.vstack([P+Nn*(s.f_off+s.f_ruf*ruf*.6)[:, None], hp+(s.hf+s.hf_lift*ruf*.6)@Rh.T])
        o['skull'] = hp+s.sk@Rh.T; o.update(s.bill(p, Rh, hp)); o.update(s.eyes(p, Rh, hp)); o['crest'] = s.crest(p, Rh, hp); wl, wr = s.wing(p, 'L'), s.wing(p, 'R')
        o['flight'] = np.vstack([wl[0], wr[0]]); o['covert'] = np.vstack([wl[1], wr[1]]); o['arm'] = np.vstack([wl[2], wr[2]]); o['finger'] = np.vstack([wl[3], wr[3]]); o['armcoat'] = np.vstack([wl[4], wr[4]])
        ll, lr = s.leg(p, 'L'), s.leg(p, 'R'); o['leg'] = np.vstack([ll[0], lr[0]]); o['foot'] = np.vstack([ll[1], lr[1]]); o['thigh'] = np.vstack([ll[2], lr[2]])
        o['tail'] = s.tail_f(p); o['scarf'] = s.scarf_wrap(g); s.g = g; s.Rh, s.hp = Rh, hp; return o
    def _topology(s):
        rng = s.rng; s.tq = {k: np.stack([rng.uniform(0, .92, 90), rng.uniform(0, 2*np.pi, 90), rng.uniform(.035, .055, 90)], 1) for k in 'LR'}
        T = {}; o = s.pose()
        T['skin'] = dict(f=np.vstack([grid_faces(s.R, s.NS, True)]))
        nx, ny = s.bfn; F, uv, r = feather_topo(len(s.bf), nx, ny); dk = np.zeros(len(r)); T['coat'] = dict(f=F, uv=uv, a=dict(rnd=r, dark=dk))
        T['skull'] = dict(f=s.sk_f, a=dict(skin=s.sk_skin)); n = 44; fb = grid_faces(n, 18, True); T['bill'] = dict(f=fb, a=dict(t=np.repeat(np.linspace(0, 1, n), 18)))
        m = (n-1)*2+1; T['rim'] = dict(f=grid_faces(m, 8, True), a=dict(t=np.repeat(1-np.abs(np.linspace(-1, 1, m)), 8)))
        T['pouch'] = dict(f=grid_faces(34, 21), uv=np.stack(np.meshgrid(np.linspace(0, 1, 21), np.linspace(0, 1, 34)), -1).reshape(-1, 2))
        k = len(s.eye_v); T['eye'] = dict(f=np.vstack([s.eye_f, s.eye_f+k]), a=dict(loc=np.vstack([s.eye_u, s.eye_u]), side=np.repeat([1., -1.], k)))
        lf = grid_faces(12, 33); T['lids'] = dict(f=np.vstack([lf+i*396 for i in range(4)]), a=dict(t=np.tile(np.repeat(np.linspace(0, 1, 12), 33), 4)))
        def ft(N, nx, ny, dark, seed): F, uv, r = feather_topo(N, nx, ny, seed); return dict(f=F, uv=uv, a=dict(rnd=r, dark=np.repeat(np.broadcast_to(dark, (N,)), nx*ny).astype(float)))
        T['brow'] = ft(2*s.NB, 7, 5, .82, 1); T['brow']['f'] = (grid_faces(7, 5, True)[None]+np.arange(2*s.NB)[:, None, None]*35).reshape(-1, 4); T['crest'] = ft(26, 10, 3, 0., 2); f = s.wf; b = f[:, 7] == 1
        T['flight'] = ft(2*b.sum(), 12, 5, np.tile(f[b, 5], 2), 3); T['covert'] = ft(2*(~b).sum(), 7, 5, np.tile(f[~b, 5], 2), 4); T['finger'] = ft(8, 9, 5, .75, 5); T['armcoat'] = ft(2*len(s.af), 6, 4, 0., 8)
        ta = grid_faces(41, 12, True); T['arm'] = dict(f=np.vstack([ta, ta+41*12])); T['tail'] = ft(15, 9, 5, .35, 6); T['thigh'] = ft(180, 6, 5, 0., 7)
        tl = grid_faces(50, 18, True); T['leg'] = dict(f=np.vstack([tl, tl+50*18]), a=dict(t=np.tile(np.repeat(np.concatenate([np.linspace(0, .96, 41), np.linspace(.965, 1, 9)]), 18), 2)))
        fv, ff, fw = s.foot0; T['foot'] = dict(f=np.vstack([ff, ff+len(fv)]), a=dict(web=np.tile(fw, 2)))
        w = grid_faces(73, 14, True); w = np.where(w >= 72*14, w-72*14, w); uvw = np.stack([np.repeat(np.arange(72)/72., 14), np.tile(np.arange(14)/14., 72)], -1); T['scarf'] = dict(f=np.vstack([w, w+72*14]), uv=np.tile(uvw, (2, 1)))
        return T
