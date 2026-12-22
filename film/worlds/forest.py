from core import *; from env import *
from coast import grass_proto, grass_mat
def py(x): return 1.5*np.sin(np.asarray(x)*.10)+.6*np.sin(np.asarray(x)*.23+2)
def path(s): x = s; h = math.atan2(float(py(x+.3)-py(x-.3)), .6); return V(x, float(py(x)), float(gz(x, py(x)))+.02), h, 0.
def gz(x, y): d = np.abs(np.asarray(y)-py(x)); return (fbm(np.asarray(x)*.14, np.asarray(y)*.14, 5, 4)-.45)*1.7*smooth(d, 1.0, 5.)+.05*d*smooth(d, 1., 6)+.03*fbm(np.asarray(x)*1.4, np.asarray(y)*1.4, 3, 9)
LEAF = (np.array([(0, 0, 0), (.16, .10, .01), (.12, .30, .03), (.34, .26, .02), (.42, .48, .05), (.62, .24, .02), (1., 0, -.04), (.62, -.24, .02), (.42, -.48, .05), (.34, -.26, .02), (.12, -.30, .03), (.16, -.10, .01), (.45, 0, -.02)]), [(12, i, (i+1) % 12) for i in range(12)])
def leaf_mat():
    def b(nt, bs):
        r = nt.attr('pid'); q = nt.t.nodes.new('ShaderNodeObjectInfo').outputs['Random']; k = nt.m('FRACT', nt.m('ADD', nt.m('MULTIPLY', r, .8), nt.m('MULTIPLY', q, .45))); c = nt.ramp(k, [(0., (.42, .035, .012)), (.28, (.68, .12, .015)), (.52, (.86, .29, .025)), (.76, (.92, .50, .05)), (1., (.52, .40, .07))]); nt.set(bs.inputs['Base Color'], c); t = nt.n('ShaderNodeBsdfTranslucent', None, Color=nt.mix(.4, c, (1., .42, .05))); return nt.n('ShaderNodeMixShader', None, i0=.50, i1=bs.outputs[0], i2=t.outputs[0]).outputs[0]
    return material('leaf', b, Roughness=.5, Specular_IOR_Level=.3)
def tree(name, seed, bark, leafm, H=11., nl=9000):
    rng = np.random.default_rng(seed); P = []; tips = []
    def grow(p, d, L, r, lv):
        n = 7 if lv else 12; pts = [p]; 
        for i in range(n): d = nrm(d+rng.normal(0, .075+.05*lv, 3)+V(0, 0, .05 if lv else .02)); pts.append(pts[-1]+d*L/n)
        pts = np.array(pts); rr = np.linspace(r, r*.45, n+1);
        if lv == 0: rr = rr*(1+.9*np.exp(-np.linspace(0, 1, n+1)*16))
        P.append(tube(pts, rr, (14, 9, 6, 5)[min(lv, 3)], cap=False))
        if lv >= 2: tips.extend(pts[2:])
        if lv < 3:
            for i in range((7, 5, 4)[lv]): t = rng.uniform(.42 if lv == 0 else .3, 1.); j = min(int(t*n), n-1); a = rng.uniform(0, 6.28); s = nrm(np.cross(d, V(math.cos(a), math.sin(a), .3))); grow(pts[j]+(pts[j+1]-pts[j])*(t*n-j), nrm(d*.45+s*.9+V(0, 0, .15)), L*rng.uniform(.38, .58), rr[j]*.55, lv+1)
    grow(V(0, 0, -.3), V(0, 0, 1), H*.72, .19, 0); v, f = merge(P); t = mesh_obj(name, v, f, bark); T = np.array(tips); c = T[rng.integers(0, len(T), nl)]+rng.normal(0, .26, (nl, 3)); R = euler_mats(rng.uniform(0, 6.28, (nl, 3))*V(.5, .5, 1)); s = rng.uniform(.07, .125, nl); lv, lf = LEAF; q = (c[:, None]+np.einsum('nij,kj->nki', R, lv)*s[:, None, None]).reshape(-1, 3); F = np.array([[j+i*len(lv) for j in g] for i in range(nl) for g in lf]); l = mesh_obj(name+'l', q, F, leafm, attrs={'pid': np.repeat(rng.random(nl), len(lv))}); return t, l
def build(frames, x0=-22, x1=70, sd=V(1., .22, .30), falling=700, wake=None, near=None):
    lm = leaf_mat()
    def bark(nt, b): p = nt.tc('Object'); n = nt.noise(nt.vm('MULTIPLY', p, (9., 9., 1.6)), 1.5, 9., .65); m = nt.rng(nt.noise(p, 1.3, 6.), .50, .66); c = nt.mix(nt.rng(n, .3, .7), (.028, .020, .016), (.17, .125, .095)); nt.set(b.inputs['Base Color'], nt.mix(nt.m('MULTIPLY', m, nt.rng(nt.sep(p)[2], .2, 3.2, 1., 0.)), c, (.07, .10, .018))); nt.set(b.inputs['Normal'], nt.bump(n, 1., .03))
    bm = material('bark', bark, Roughness=.88); pr = [tree(f't{i}', 20+i, bm, lm, (11, 13, 9.5)[i], 9500) for i in range(3)]; rng = np.random.default_rng(8); pts = []
    while len(pts) < 250:
        x, y = rng.uniform(x0-8, x1+22), rng.uniform(-30, 30); d = abs(y-float(py(x)))
        if d < 2.1 or (d > 8 and rng.random() < .35): continue
        if all((x-a)**2+(y-b)**2 > 2.6 for a, b, _ in pts): pts.append((x, y, float(gz(x, y))))
    P = np.array(pts); n = len(P); R = np.stack([rng.normal(0, .05, n), rng.normal(0, .05, n), rng.uniform(0, 6.28, n)], 1); S = rng.uniform(.75, 1.25, n); I = rng.integers(0, 3, n); instance_on('trunks', P, R, S, [a for a, _ in pr], I); instance_on('crowns', P, R, S, [b for _, b in pr], I)
    def gm(nt, b): p = nt.geo('Position'); n = nt.noise(p, 3., 9., .65); v = nt.voro(p, 9., out='Color'); c = nt.mix(nt.sep(v)[0], (.16, .045, .012), (.42, .17, .035)); d = nt.attr('d'); dirt = nt.mix(nt.rng(n, .3, .7), (.060, .038, .024), (.17, .11, .07)); w = nt.rng(nt.m('ADD', d, nt.m('MULTIPLY', nt.m('SUBTRACT', n, .5), 1.1)), .45, .95, 0., 1., True); nt.set(b.inputs['Base Color'], nt.mix(w, dirt, c)); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', n, nt.m('MULTIPLY', nt.voro(p, 9.), .4)), .8, .05))
    terrain('floor', gz, x0-12, x1+45, -48, 48, 700, 560, material('floor', gm, Roughness=.85), warp=lambda u, v: (u, .5+.5*np.sign(v-.5)*np.abs(2*v-1)**1.7), attrs=dict(d=lambda X, Y, Z: np.abs(Y-py(X))))
    # leaf litter
    lv, lf = LEAF; lp = []
    for i in range(4):
        m = 60; c = np.stack([rng.uniform(-.4, .4, m), rng.uniform(-.4, .4, m), rng.uniform(.005, .035, m)], 1); Rr = euler_mats(np.stack([rng.normal(0, .35, m), rng.normal(0, .35, m), rng.uniform(0, 6.28, m)], 1)); s = rng.uniform(.06, .11, m); q = (c[:, None]+np.einsum('nij,kj->nki', Rr, lv)*s[:, None, None]).reshape(-1, 3); lp.append(mesh_obj(f'lit{i}', q, np.array([[j+k*len(lv) for j in g] for k in range(m) for g in lf]), lm, attrs={'pid': np.repeat(rng.random(m), len(lv))}))
    N = 15000; X = rng.uniform(x0-2, x1, N); Dd = rng.choice([-1, 1], N)*(.35+9*rng.random(N)**1.5); keep = rng.random(N) < smooth(np.abs(Dd), .2, 1.1)*.9+.10; X, Dd = X[keep], Dd[keep]; Y = py(X)+Dd; n = len(X); instance_on('litter', np.stack([X, Y, gz(X, Y)], 1), np.stack([np.zeros(n), np.zeros(n), rng.uniform(0, 6.28, n)], 1), rng.uniform(.8, 1.3, n), lp, rng.integers(0, 4, n))
    fm = grass_mat('fern', (.03, .04, .01), (.22, .20, .03), (.50, .30, .05)); fp = grass_proto('fernp', fm, 60, (.2, .55), .22, 5, .008, .9); N = 2600; X = rng.uniform(x0, x1, N); Dd = rng.choice([-1, 1], N)*rng.uniform(1.3, 11, N); Y = py(X)+Dd; Dd = np.where(np.abs(Dd) < 1.9, np.sign(Dd)*(1.9+.5*np.abs(Dd)), Dd); Y = py(X)+Dd; instance_on('ferns', np.stack([X, Y, gz(X, Y)], 1), np.stack([0*X, 0*X, rng.uniform(0, 6.28, N)], 1), rng.uniform(.6, 1.4, N), [fp])
    if falling: leaves(frames, lm, falling, (x0, x1), wake)
    # sun shafts 
    m = beam_mat('shaft', (1., .70, .34), .26, .55); sdn = nrm(sd); vs, fs, uv = [], [], []
    for i in range(26):
        c = V(rng.uniform(x0+6, x1), rng.uniform(-9, 9), 0); L = 13.; w = rng.uniform(.25, .9)
        if abs(c[1]-py(c[0])) < 2.6: c[1] = py(c[0])+(3.2+rng.uniform(0, 4))*(1 if c[1] > py(c[0]) else -1)
        a = c-sdn*1.5; b = c+sdn*L; s = nrm(np.cross(sdn, V(-1, .1, .2)))*w; k = len(vs); vs += [a-s*1.25, a+s*1.25, b+s, b-s]; uv += [[0, .75], [1, .75], [1, 0], [0, 0]]; fs.append((k, k+1, k+2, k+3))
    o = mesh_obj('shafts', np.array(vs), fs, m, False, uv=np.array(uv)); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    sky((.42, .52, .62), (1., .78, .50), sd, (1., .62, .28), 1.4, 5., strength=.9); sun(sd, 7.5, (1., .68, .36), 1.0); return dict(leaf=lm, sun=sd, fog=dict(density=.017, height=9., base=0, color=(.42, .34, .24), sun_color=(1.6, .92, .42), sun_dir=sd, sun_pow=4., strength=.75, start=2.5))
def leaves(frames, lm, n, xr, wake=None, seed=6):
    """drifting leaves; wake(f)->rider position: leaves within reach get sucked up into a swirl behind him"""
    rng = np.random.default_rng(seed); p0 = np.stack([rng.uniform(*xr, n), rng.uniform(-9, 9, n), rng.random(n)*9], 1); ph = rng.random((n, 3))*6.28; sz = rng.uniform(.07, .125, n); vz = rng.uniform(.7, 1.25, n); w = rng.uniform(1.5, 4., (n, 3)); m = int(n*.62) if wake else 0; ps = rng.uniform(-10, 135, m); sd = rng.normal(0, .34, m); up = rng.uniform(1.2, 3.6, m); sp = rng.uniform(3, 7, m)*rng.choice([-1, 1], m); fw = rng.uniform(.8, 3., m)
    P0 = np.array([wake(x) for x in ps]) if m else None
    def fn(f):
        t = f/24.; z = (p0[:, 2]-vz*t) % 9.; q = np.stack([p0[:, 0]+.45*np.sin(ph[:, 0]+t*1.3)-.3*t, p0[:, 1]+.45*np.cos(ph[:, 1]+t*1.1), z], 1); a = ph+w*t
        if m:
            k = np.maximum(0, (f-ps)/24.); r = .22+.5*k; g = P0+np.stack([-.55+fw*k*np.exp(-k*.8), sd+r*np.sin(sp*k+ph[:m, 0]), .06+up*k*np.exp(-k*1.1)+.12*np.cos(sp*k)*np.minimum(k*4, 1)], 1); s_ = np.where(f > ps, 1, 0); q[:m] = np.where(s_[:, None], g, q[:m]); q[:m, 2] = np.maximum(q[:m, 2], .03); a[:m] = np.where(s_[:, None], ph[:m]+w[:m]*k[:, None]*3.5, a[:m])
        q[:, 2] += gz(q[:, 0], q[:, 1]); return q, euler_mats(a), sz
    return particles('fall', frames, fn, LEAF[0], LEAF[1], lm)
