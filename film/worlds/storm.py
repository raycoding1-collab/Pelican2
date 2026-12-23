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
def build(frames, hits=(), bolt=None, wave=3.0, rain=None, rc=None, x0=-45, x1=120, wind=(-7, 4.5, -8.), lens=None):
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
    base = .74; anim_socket(w.node_tree, 'nodes["Background"].inputs[1].default_value', frames, [base*(1+3.4*flash_at(f, hits)) for f in frames]); L = sun(V(.55, .75, .42), 0., (.72, .84, 1.), 1.5); anim_light(L, frames, [.42+13.*flash_at(f, hits) for f in frames])
    if bolt is not None:
        P = []; r2 = np.random.default_rng(bolt.get('seed', 7)); at = np.asarray(bolt['at'], float)
        def br(p, d, L, r, lv):
            n = int(22*L/90)+5; pts = [p]
            for i in range(n): pts.append(pts[-1]+d*L/n+r2.normal(0, L/n*.42, 3)*V(1, 1, .35))
            P.append(tube(pts, np.linspace(r, r*.35, n+1), 6, cap=False))
            if lv < 3:
                for i in range(5-lv): q = r2.integers(1, n-1); br(pts[q], nrm(d+r2.normal(0, .55, 3)*V(1, 1, .4)), L*r2.uniform(.22, .5), r*.45, lv+1)
        br(at, V(.05, .02, -1.), bolt.get('L', 150), bolt.get('r', .42), 0); v, f = merge(P); em = emission('NF_bolt', (.70, .82, 1.), 0.); mesh_obj('bolt', v, f, em); nd = [n for n in em.node_tree.nodes if n.type == 'EMISSION'][0]; t_ = NT(em.node_tree); ad = t_.n('ShaderNodeAddShader', None, i0=nd.outputs[0], i1=t_.n('ShaderNodeBsdfTransparent', None).outputs[0]); em.node_tree.links.new(ad.outputs[0], em.node_tree.nodes['Material Output'].inputs['Surface']); h0 = bolt.get('hit', hits[0][0] if hits else 0); anim_socket(em.node_tree, f'nodes["{nd.name}"].inputs[1].default_value', frames, [90.*flash_at(f, [(h0, 1.)]) for f in frames])
    if rain: rainfall(frames, rc, (13, 11, 6.5), rain, wind, .26, .0013, lens=lens); 
    return dict(fog=dict(density=.0072, height=26., base=0, color=(.075, .094, .100), sun_color=(.12, .145, .15), sun_dir=V(.6, .7, .25), strength=1., start=3.), M=dict(stone=sm, water=wm))
def rogue(frames, x, y0, H, t0, t1, wm, L=34., seed=2, trav=0., glow=.55, dull=0.):
    """the wall of water: rises, leans, breaks over the causeway; `dull`: plain dark water on the back of the crest, where a close key light would burn out the foam"""
    nx, ns = 420, 220; u = np.linspace(-1, 1, nx)[:, None]; s = np.linspace(0, 1, ns)[None]; rng = np.random.default_rng(seed)
    BR = np.array([(1.3, 0), (.75, .45), (.32, .86), (.05, 1.0), (-.22, .965), (-.42, .82), (-.485, .67), (-.40, .685), (-.23, .755), (-.09, .66), (-.05, .46), (-.13, .24), (-.40, .07), (-.9, 0), (-1.5, -.05)])
    HU = np.array([(1.3, 0), (.75, .42), (.32, .82), (.05, 1.), (-.10, .97), (-.18, .92), (-.24, .87), (-.28, .82), (-.32, .76), (-.38, .66), (-.46, .5), (-.58, .32), (-.75, .15), (-1.1, .03), (-1.6, -.05)])
    br, hu = catmull(BR, ns)[None], catmull(HU, ns)[None]; peel = .62+.38*smooth(u, -.9, .1)
    streak = fbm(u*L*.55, s*2.2+3, 5, 5)-.5; lump = fbm(u*L*.16+2, s*3., 4, 8)-.5
    def shape(f):
        a = float(smooth(f, t0, t1)); env = np.exp(-(u*1.30)**2*(1.5-.5*a))*(.80+.36*fbm(u*3.1+4, 0*u, 3, 3)); h = H*env*(.10+.90*a); c = (np.clip(a**1.5*1.08, 0, 1.05)*peel)[..., None]; q = hu*(1-c)+br*c
        X = np.broadcast_to(x+u*L/2, q.shape[:2]); mv = fbm(X*.8, s*9-f*.05, 4, 9)-.5
        Y = y0-a*3.2-trav*max(0., f-t0)/24.+q[..., 0]*h+(lump*1.1+streak*.55+mv*.25)*(.25+a); Z = q[..., 1]*h-1.2+(lump*.9+mv*.30)*(.3+.7*a); return np.stack([X, Y, Z], -1).reshape(-1, 3)
    w_ = lambda c, d: np.exp(-((s-c)/d)**2); thin = np.broadcast_to(np.maximum(w_(.27, .10), np.maximum(.85*w_(.52, .10), .55*w_(.66, .09))), (nx, ns)).ravel()
    def wmat(nt, b):
        p = nt.geo('Position'); fn = nt.noise(p, 2.6, 9., .68); fa = nt.attr('foam'); w = nt.rng(nt.m('ADD', nt.m('MULTIPLY', fa, 1.5), nt.m('MULTIPLY', nt.m('SUBTRACT', fn, .5), 1.7)), .55, 1.0, 0., 1., True); th = nt.attr('thin'); str_ = nt.rng(nt.noise(nt.vm('MULTIPLY', p, (1.4, 1.4, .22)), 1.1, 6., .6), .35, .65, .55, 1.25)
        c = nt.mix(th, (.004, .014, .017), (.03, .16, .15)); nt.set(b.inputs['Base Color'], nt.mix(w, c, (.78, .84, .86))); nt.set(b.inputs['Roughness'], nt.mix(w, (.10,)*3, (.75,)*3)); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', nt.noise(p, 1.1, 7., .6), nt.m('MULTIPLY', fn, .25)), .8, .25)); dull and (nt.set(b.inputs['Roughness'], nt.mix(nt.attr('back'), nt.mix(w, (.10,)*3, (.75,)*3), (.75,)*3)), nt.set(b.inputs['Specular IOR Level'], nt.rng(nt.attr('back'), 0., 1., .5, .5*(1-dull))), nt.set(b.inputs['Base Color'], nt.mix(nt.attr('back'), nt.mix(w, c, (.78, .84, .86)), (.010, .034, .036)))); nt.set(b.inputs['Emission Color'], nt.mix(w, (.022, .150, .145), (.30, .40, .42))); nt.set(b.inputs['Emission Strength'], nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('MAXIMUM', th, nt.m('MULTIPLY', w, .35)), str_), glow))
    wm = material('roguew', wmat, IOR=1.333, Specular_IOR_Level=.5)
    foam = (np.broadcast_to(.62*w_(.43, .055)+.55*w_(.93, .10)+.25*w_(.30, .06), (nx, ns))+.95*np.maximum(streak, 0)*smooth(s, .5, .62)+.45*(fbm(np.broadcast_to(u*14, (nx, ns)), np.broadcast_to(s*9, (nx, ns)), 5, 6)-.5)).ravel(); o = mesh_obj('rogue', shape(frames[0]), grid_faces(nx, ns), wm, attrs=dict(foam=np.clip(foam, 0, 1), thin=thin, **(dict(back=((1.-smooth(s, .34, .42))*smooth(u, .02, .16)).ravel()) if dull else {}))); from rig import attach_cache; attach_cache(o, np.array([shape(f) for f in frames]), frames[0])
    N = 42000; ux = rng.normal(0, .36, N); st = rng.uniform(t0+(t1-t0)*.55, t1+18, N); v0 = np.stack([rng.normal(0, 1.2, N), -rng.uniform(1., 7.5, N), rng.uniform(-.5, 5.2, N)], 1); sz = .004+.018*rng.random(N)**4.
    def spr(f): t = np.maximum(0, (f-st)/24.); a = smooth(st, t0, t1); env = np.exp(-(ux*1.35)**2*1.2); P0 = np.stack([x+ux*L/2, y0-a*3.2-trav*np.maximum(0., st-t0)/24.-H*env*.42, H*env*a*.84-1.2], 1); P = P0+v0*t[:, None]+V(-1.2, 0, 0)*t[:, None]-V(0, 0, 4.9)*(t*t)[:, None]; return P, None, sz*((t > 0) & (P[:, 2] > .3))
    particles('crest', frames, spr, OCTA[0], OCTA[1], material('spume', None, Base_Color=(.75, .82, .84), Roughness=.35, Emission_Color=(.6, .75, .8, 1), Emission_Strength=.03))

def mist(frames, P0, v0, bt, sz, life=1.1, amt=.30, col=(.62, .72, .75), g=2.2, emit=.05):
    """soft spray clouds: fresnel-faded balls with broken-up alpha"""
    from crab import sph
    def b(nt, bs): lw = nt.t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; f = nt.m('SUBTRACT', 1., lw.outputs['Facing']); p = nt.geo('Position'); nz = nt.m('ADD', nt.m('MULTIPLY', nt.noise(p, 1.5, 9., .68), .65), nt.m('MULTIPLY', nt.noise(p, 5.5, 7., .7), .35)); w = nt.rng(nt.m('ADD', f, nt.m('MULTIPLY', nt.m('SUBTRACT', nz, .5), 3.4)), .55, 1.75, 0., 1., True); nt.set(bs.inputs['Alpha'], nt.m('MULTIPLY', nt.m('MULTIPLY', w, nt.rng(f, .04, .55, 0., 1., True)), amt*1.5))
    m = material('mist', b, Base_Color=col, Roughness=1., Specular_IOR_Level=0., Emission_Color=(*col, 1), Emission_Strength=emit); bv, bf = sph((0, 0, 0), (1, 1, .85), 12, 18)
    def fn(f): k = np.maximum(0, (f-bt)/24.); a = np.clip(k/life, 0, 1); return P0+v0*k[:, None]-V(0, 0, g)*(k*k)[:, None], None, np.where((k > 0) & (a < 1), sz*(.4+2.2*a**.7)*np.minimum(1, (1-a)*4), 1e-4)
    o = particles('mist', frames, fn, bv, bf, m); o.visible_shadow = False; return o
