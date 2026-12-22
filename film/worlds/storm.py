from core import *; from env import *
from harbor import boxes
DECK = 2.7
def path(s): return V(s, 0, DECK+.02), 0., 0.
def flash_at(f, hits):
    v = 0.
    for h, a in hits:
        d = f-h
        if d >= 0: v = max(v, a*(math.exp(-d/2.2)*(1 if d < 2 or d > 3 else .35)+.55*math.exp(-abs(d-4)/1.3)))
    return v
def build(frames, hits=(), bolt=None, wave=3.0, rain=None, rc=None, x0=-45, x1=120, wind=(-7, 4.5, -8.)):
    rng = np.random.default_rng(2)
    def st(nt, b): p = nt.geo('Position'); r = nt.attr('rnd'); n = nt.noise(p, 1.6, 9., .65); n2 = nt.noise(p, 14., 6., .65); z = nt.sep(p)[2]; up = nt.sep(nt.geo('Normal'))[2]; c = nt.mix(nt.rng(n, .3, .7), (.030, .033, .036), (.105, .108, .108)); c = nt.mix(nt.m('MULTIPLY', r, .5), c, (.022, .026, .026)); al = nt.rng(nt.m('ADD', z, nt.m('MULTIPLY', n, 1.4)), 1.2, 2.4, 1., 0.); c = nt.mix(nt.m('MULTIPLY', al, .7), c, (.016, .030, .014)); nt.set(b.inputs['Base Color'], c); pud = nt.m('MULTIPLY', nt.rng(n, .44, .56, 1., 0., True), nt.rng(up, .8, .95)); nt.set(b.inputs['Roughness'], nt.mix(pud, (.30,)*3, (.03,)*3)); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', n, nt.m('MULTIPLY', n2, .4)), nt.mix(pud, (.7,)*3, (.03,)*3), .04))
    sm = material('stone', st, Specular_IOR_Level=.6); it = []
    for i, x in enumerate(np.arange(x0, x1, .92)):
        for j, y in enumerate(np.arange(-1.5, 1.6, .75)): it.append((V(x+.46+(j % 2)*.4, y, DECK-.14+rng.normal(0, .012)), V(.88, .72, .30), Rz(rng.normal(0, .012))@Rx(rng.normal(0, .010))))
    for i, x in enumerate(np.arange(x0, x1, 1.35)):
        for sd in (-1, 1):
            for k in range(4): it.append((V(x+(k % 2)*.66, sd*(2.12+.20*k)+rng.normal(0, .03), DECK+.02-.45-k*.88), V(1.30, .78, .84), Rx(-sd*.10)@Rz(rng.normal(0, .02))))
            if rng.random() < .80: it.append((V(x+.3, sd*2.12, DECK+.22), V(1.05+rng.uniform(-.1, .1), .42, .42), Rz(rng.normal(0, .03))))
    boxes('causeway', it, sm, .035); wm = water_mat((.004, .012, .014), (.020, .062, .056), .07, .9, 1.6, foam=2.1); sea(15, 95, (4, 4), wave, 1.15, 24., .35, D(70), 5., 1.05, wm, 0., frames=frames, foam_cov=.12, small=.01, loc=(30, 0), seed=3)
    far = mesh_obj('farsea', [(-9000, -9000, -1.6), (9000, -9000, -1.6), (9000, 9000, -1.6), (-9000, 9000, -1.6)], [(0, 1, 2, 3)], wm); w = sky((.030, .040, .050), (.110, .135, .140), V(.6, .7, .25), (.35, .42, .40), .35, 4., 0, .9999, [dict(scale=.42, cover=.80, soft=.55, col=(.120, .145, .150), shade=(.018, .024, .030), height=.13, stretch=1.5, edge=.2, seed=5, warp=.7), dict(scale=1.6, cover=.52, soft=.45, col=(.10, .12, .125), shade=(.030, .038, .044), height=.10, stretch=2.2, edge=.1, seed=9, alpha=.8, warp=.8)], strength=1.)
    base = 1.05; anim_socket(w.node_tree, 'nodes["Background"].inputs[1].default_value', frames, [base*(1+3.4*flash_at(f, hits)) for f in frames]); L = sun(V(.55, .75, .42), 0., (.72, .84, 1.), 1.5); anim_light(L, frames, [.42+13.*flash_at(f, hits) for f in frames])
    if bolt is not None:
        P = []; r2 = np.random.default_rng(bolt.get('seed', 7)); at = np.asarray(bolt['at'], float)
        def br(p, d, L, r, lv):
            n = int(22*L/90)+5; pts = [p]
            for i in range(n): pts.append(pts[-1]+d*L/n+r2.normal(0, L/n*.42, 3)*V(1, 1, .35))
            P.append(tube(pts, np.linspace(r, r*.35, n+1), 6, cap=False))
            if lv < 3:
                for i in range(5-lv): q = r2.integers(1, n-1); br(pts[q], nrm(d+r2.normal(0, .55, 3)*V(1, 1, .4)), L*r2.uniform(.22, .5), r*.45, lv+1)
        br(at, V(.05, .02, -1.), bolt.get('L', 150), bolt.get('r', .42), 0); v, f = merge(P); em = emission('NF_bolt', (.70, .82, 1.), 0.); mesh_obj('bolt', v, f, em); nd = [n for n in em.node_tree.nodes if n.type == 'EMISSION'][0]; h0 = bolt.get('hit', hits[0][0] if hits else 0); anim_socket(em.node_tree, f'nodes["{nd.name}"].inputs[1].default_value', frames, [90.*flash_at(f, [(h0, 1.)]) for f in frames])
    if rain: rainfall(frames, rc, (13, 11, 6.5), rain, wind, .26, .0013); 
    return dict(fog=dict(density=.0072, height=26., base=0, color=(.075, .094, .100), sun_color=(.12, .145, .15), sun_dir=V(.6, .7, .25), strength=1., start=3.), M=dict(stone=sm, water=wm))
def rogue(frames, x, y0, H, t0, t1, wm, L=34., seed=2, trav=0.):
    """the wall of water: rises, leans, breaks over the causeway"""
    nx, ns = 260, 120; u = np.linspace(-1, 1, nx)[:, None]; s = np.linspace(0, 1, ns)[None]; rng = np.random.default_rng(seed)
    def shape(f):
        a = float(smooth(f, t0, t1)); env = np.exp(-(u*1.35)**2*(1.6-.5*a))*(.72+.45*fbm(u*3.1+4, 0*u, 3, 3)); h = H*env*(.10+.90*a); cur = a**1.6*1.25
        # profile: back slope -> crest -> overhanging lip (theta grows past 90 deg)
        q = np.clip(s/.62, 0, 1); back_y = 9.*(1-q); back_z = h*(q**2*(3-2*q)); lip = np.clip((s-.62)/.38, 0, 1); th = lip*(1.1+1.75*cur); r = h*.36*(.55+.45*a); ly = -r*np.sin(th)*(.55+.9*cur); lz = h-r*(1-np.cos(th))*1.05; Y = np.where(s < .62, back_y, ly); Z = np.where(s < .62, back_z, lz)-1.2; X = np.broadcast_to(x+u*L/2, Y.shape); nz = (fbm(X*.55+f*.02, s*7+Y*.1-f*.045, 5, 5)-.5); nz2 = fbm(X*1.9, s*22-f*.09, 4, 8)-.5; Y = y0-a*3.2-trav*max(0., f-t0)/24.+Y+nz*1.0*(.3+s)+nz2*.30*s; Z = Z+nz*.85+nz2*.25; return np.stack([X, Y, Z], -1).reshape(-1, 3)
    foam = (np.broadcast_to(smooth(s, .55, .95)*.62, (nx, ns))+.40*(fbm(np.broadcast_to(u*9, (nx, ns)), np.broadcast_to(s*9, (nx, ns)), 5, 6)-.45)).ravel(); o = mesh_obj('rogue', shape(frames[0]), grid_faces(nx, ns), wm, attrs=dict(foam=np.clip(foam, 0, 1))); from rig import attach_cache; attach_cache(o, np.array([shape(f) for f in frames]), frames[0])
    N = 16000; ux = rng.normal(0, .36, N); st = rng.uniform(t0+(t1-t0)*.55, t1+18, N); v0 = np.stack([rng.normal(0, 1.2, N), -rng.uniform(1., 7.5, N), rng.uniform(-.5, 5.2, N)], 1); sz = .006+.034*rng.random(N)**3.
    def spr(f): t = np.maximum(0, (f-st)/24.); a = smooth(st, t0, t1); env = np.exp(-(ux*1.35)**2*1.2); P0 = np.stack([x+ux*L/2, y0-a*3.2-trav*np.maximum(0., st-t0)/24.-H*env*.30, H*env*a-1.4], 1); P = P0+v0*t[:, None]+V(-1.2, 0, 0)*t[:, None]-V(0, 0, 4.9)*(t*t)[:, None]; return P, None, sz*((t > 0) & (P[:, 2] > .3))
    particles('crest', frames, spr, OCTA[0], OCTA[1], material('spume', None, Base_Color=(.75, .82, .84), Roughness=.35, Emission_Color=(.6, .75, .8, 1), Emission_Strength=.03))
