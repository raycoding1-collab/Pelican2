from core import *; from env import *
def yc(x): return 7*np.sin(np.asarray(x)*.030)+2.6*np.sin(np.asarray(x)*.071+1.)
def zr(x): return 21+2.2*np.sin(np.asarray(x)*.022+.6)
def road(s):
    x = s; h = math.atan2(float(yc(x+.5)-yc(x-.5)), 1.); sl = math.atan(float(zr(x+.5)-zr(x-.5))); return V(x, float(yc(x))-.75, float(zr(x))+.02), h, sl
def grass_proto(name, mat, n=46, h=(.18, .42), spread=.16, seed=0, w=.0052, lean=.35):
    rng = np.random.default_rng(seed); vs, fs, uv = [], [], []
    for i in range(n):
        b = V(*(rng.normal(0, spread, 2)), 0); H = rng.uniform(*h); a = rng.uniform(0, 6.28); d = V(math.cos(a), math.sin(a), 0); s = V(-d[1], d[0], 0); L = rng.uniform(.1, 1)*lean; k = len(vs)
        for j, t in enumerate((0, .35, .7, 1.)): c = b+d*(L*H*t**2)+V(0, 0, H*t*(1-.25*L*t)); ww = w*(1-t)**.6+.0002; vs += [c-s*ww, c+s*ww]; uv += [[0, t], [1, t]]
        fs += [(k+2*j, k+2*j+1, k+2*j+3, k+2*j+2) for j in range(3)]
    return mesh_obj(name, np.array(vs), fs, mat, uv=np.array(uv))
def grass_mat(name, root, tip, tip2):
    def b(nt, bs):
        y = nt.sep(nt.t.nodes.new('ShaderNodeUVMap').outputs[0])[1]; r = nt.t.nodes.new('ShaderNodeObjectInfo').outputs['Random']; n = nt.noise(nt.geo('Position'), .35, 3.); c = nt.mix(y, root, nt.mix(nt.rng(nt.m('ADD', nt.m('MULTIPLY', r, .5), n), .45, 1.), tip, tip2)); nt.set(bs.inputs['Base Color'], c); tr = nt.n('ShaderNodeBsdfTranslucent', None, Color=nt.mix(.35, c, (1, .8, .3))); return nt.n('ShaderNodeMixShader', None, i0=.42, i1=bs.outputs[0], i2=tr.outputs[0]).outputs[0]
    return material(name, b, Roughness=.55, Specular_IOR_Level=.25)
def height(x, d):
    z0 = zr(x); n = fbm(x*.045, d*.045+9, 6, 3); r = ridged(x*.055, d*.075, 6, 8); up = np.maximum(d-2.3, 0); land = z0+.10*np.minimum(up, 2)+up*(.12+.20*n)+(fbm(x*.022, d*.022, 5, 21)-.42)*np.minimum(up*.55, 30)
    e = -d-4.2-5.5*fbm(x*.09, 3.3, 4, 5)+1.6; t = smooth(e, 0, 7.5); cl = z0-.35*np.minimum(np.maximum(-d-2.3, 0), 3)*.4; z = np.where(d > 0, land, cl*(1-t)+t*(-4.)+(r-.45)*9*t*(1-t)*2.2+(r-.4)*2.6*smooth(e, 6, 14)*np.exp(-np.maximum(e-14, 0)/9.)); rd = smooth(np.abs(d), 2.0, 2.5); return z0*(1-rd)+z*rd
def build(frames, x0, x1, cam=None, grass=60000, sd=V(.52, -.80, .155), gx=None):
    M = {}
    def ter(nt, b):
        d = nt.attr('d'); p = nt.geo('Position'); up = nt.sep(nt.geo('Normal'))[2]; n = nt.noise(p, .9, 9., .62); n2 = nt.noise(p, 9., 7., .62); g = nt.mix(nt.rng(n, .35, .68), (.060, .105, .022), (.27, .24, .065)); g = nt.mix(nt.m('MULTIPLY', nt.rng(n2, .5, .75), .5), g, (.10, .075, .035)); st = nt.noise(nt.vm('MULTIPLY', p, (.6, .6, 4.)), .8, 8., .66)
        rk = nt.mix(nt.rng(st, .32, .70), (.075, .058, .048), (.40, .30, .21)); wet = nt.rng(nt.sep(p)[2], .6, 2.6, 1., 0., True); rk = nt.mix(wet, rk, (.022, .022, .024)); c = nt.mix(nt.rng(nt.m('ADD', up, nt.m('MULTIPLY', nt.m('SUBTRACT', n2, .5), .25)), .66, .80), rk, g)
        as_ = nt.mix(nt.rng(n2, .35, .7), (.060, .058, .060), (.115, .108, .102)); crack = nt.rng(nt.voro(p, 1.1, 'DISTANCE_TO_EDGE'), 0., .012, 1., 0.); as_ = nt.mix(nt.m('MULTIPLY', crack, nt.rng(n, .5, .6)), as_, (.018, .017, .017)); ad = nt.m('ABSOLUTE', d); s = nt.attr('sx'); dash = nt.m('MULTIPLY', nt.m('LESS_THAN', ad, .055), nt.m('LESS_THAN', nt.m('FRACT', nt.m('MULTIPLY', s, .16)), .45)); ed = nt.m('LESS_THAN', nt.m('ABSOLUTE', nt.m('SUBTRACT', ad, 1.82)), .045); pt = nt.m('MULTIPLY', nt.m('MAXIMUM', dash, ed), nt.rng(n2, .34, .44)); as_ = nt.mix(pt, as_, (.62, .58, .48)); m = nt.rng(nt.m('ADD', ad, nt.m('MULTIPLY', nt.m('SUBTRACT', n2, .5), .5)), 2.02, 2.12, 0., 1., True)
        nt.set(b.inputs['Base Color'], nt.mix(m, as_, c)); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', n2, nt.m('MULTIPLY', st, 1.)), nt.mix(m, (.25,)*3, (.75,)*3), .05))
    M['ter'] = material('coastter', ter, Roughness=.82)
    def surf(U, Vv): return None
    nx, ny = int((x1-x0)*4), 620; u = np.linspace(x0, x1, nx)[:, None]; q = np.linspace(-1, 1, ny)[None]; d = np.where(q < 0, -46*np.abs(q)**1.9, 150*q**2.3); X = np.broadcast_to(u, (nx, ny)); Dd = np.broadcast_to(d, (nx, ny)); P = np.stack([X, yc(X)+Dd, height(X, Dd)], -1).reshape(-1, 3); mesh_obj('coast', P, grid_faces(nx, ny), M['ter'], attrs=dict(d=Dd.ravel(), sx=X.ravel()))
    rng = np.random.default_rng(3); rm = material('stack', lambda nt, b: (nt.set(b.inputs['Base Color'], nt.mix(nt.rng(nt.noise(nt.vm('MULTIPLY', nt.geo('Position'), (.5, .5, 3.)), .8, 9., .65), .3, .7), (.06, .048, .042), (.34, .26, .19))), nt.set(b.inputs['Normal'], nt.bump(nt.noise(nt.geo('Position'), 1.2, 9., .65), .9, .4)))[0], Roughness=.85)
    for k, (sx, off, r, h) in enumerate([(35, -58, 6, 17), (62, -72, 9, 23), (118, -60, 7, 19), (150, -90, 12, 28), (205, -66, 8, 18), (-15, -80, 9, 20)]):
        th = np.linspace(0, 2*np.pi, 120, endpoint=False)[None]; z = np.linspace(-3, h, 70)[:, None]; t = (z+3)/(h+3); rr = r*(1.15-.42*t)*np.where(t > .93, np.sqrt(np.maximum(1-((t-.93)/.072)**2, 0)), 1)*(1+.42*(fbm(np.cos(th)*1.3+k*7, np.sin(th)*1.3+z*.10, 5, k)-.5)+.25*(ridged(th*3/np.pi*2+k, z*.16, 4, k+3)-.4)); v = np.stack([sx+rr*np.cos(th), yc(sx)+off+rr*np.sin(th), z+0*th], -1).reshape(-1, 3); mesh_obj('stack', v, grid_faces(70, 120, True), rm)
    gm = grass_mat('grass', (.035, .055, .012), (.24, .30, .06), (.62, .50, .16)); protos = [grass_proto(f'gp{i}', gm, 46, ((.14, .34), (.22, .52), (.10, .22))[i], .15, i) for i in range(3)]; a, b = gx or (x0, x1); N = grass; X = rng.uniform(a, b, N); s = rng.random(N); D_ = np.where(rng.random(N) < .72, 2.15+16*s**1.7, -2.15-3.6*s); Z = height(X, D_); ok = (D_ > 0) | (Z > zr(X)-2.2); X, D_, Z = X[ok], D_[ok], Z[ok]; n = len(X); wind = np.stack([rng.uniform(-.1, .1, n), .22+rng.uniform(-.1, .1, n), rng.uniform(0, 6.28, n)], 1); instance_on('grass', np.stack([X, yc(X)+D_, Z-.02], 1), wind, rng.uniform(.7, 1.5, n)*(1+.5*(np.abs(D_) > 3)), protos, rng.integers(0, 3, n))
    from harbor import wood, boxes; w = wood('gpost', (.30, .26, .21), (.52, .47, .40), 0, False); it = []
    for x in np.arange(x0+2, x1, 3.2): y = float(yc(x)); h = float(zr(x)); it.append((V(x, y-2.65, h+.28), V(.13, .13, 1.0), Rz(.2*math.sin(x))))
    for x in np.arange(x0+2, x1-3.2, 3.2): p, q = V(x, float(yc(x))-2.65, float(zr(x))+.58), V(x+3.2, float(yc(x+3.2))-2.65, float(zr(x+3.2))+.58); d_ = q-p; it.append(((p+q)/2, V(np.linalg.norm(d_), .05, .13), Rz(math.atan2(d_[1], d_[0]))@Ry(-math.atan2(d_[2], np.hypot(d_[0], d_[1])))))
    boxes('guard', it, w, .012)
    wm = water_mat((.008, .040, .055), (.03, .14, .14), .07, .45, 1.2, foam=1.0); sea(14, 90, (6, 6), .75, .9, 9., .5, D(95), 2., 1., wm, 0., frames=frames, loc=((x0+x1)/2, -145)); mesh_obj('far', [(-20000, -30000, -.5), (30000, -30000, -.5), (30000, 2000, -.5), (-20000, 2000, -.5)], [(0, 1, 2, 3)], wm)
    # surf line at the foot of the cliffs
    sm = material('surf', lambda nt, b: nt.set(b.inputs['Alpha'], nt.m('MULTIPLY', nt.rng(nt.noise(nt.geo('Position'), .8, 9., .7), .46, .60), nt.m('SINE', nt.m('MULTIPLY', nt.sep(nt.t.nodes.new('ShaderNodeUVMap').outputs[0])[0], math.pi)))), Base_Color=(.80, .84, .84), Roughness=.7); u = np.linspace(x0, x1, 500)[:, None]; w_ = np.linspace(0, 1, 9)[None]; yy = yc(u)-13.5-7*fbm(u*.09, 3.3*np.ones_like(u), 4, 5)-w_*9; mesh_obj('surfline', np.stack([np.broadcast_to(u, yy.shape), yy, np.full(yy.shape, .55)], -1).reshape(-1, 3), grid_faces(500, 9), sm, uv=np.stack([np.broadcast_to(w_, yy.shape), np.broadcast_to(u/10, yy.shape)], -1).reshape(-1, 2))
    sky((.13, .30, .56), (.96, .66, .40), sd, (1., .56, .24), .9, 6., 0, .9999, [dict(scale=.55, cover=.50, soft=.22, col=(1.0, .74, .55), shade=(.40, .38, .52), height=.10, stretch=2.2, edge=2.2, seed=3), dict(scale=2.4, cover=.42, soft=.4, col=(1., .80, .62), shade=(.62, .52, .58), height=.20, stretch=3.5, edge=1.2, seed=8, alpha=.5)], strength=.85); sun(sd, 5.2, (1., .66, .36), .7)
    return dict(sun=sd, fog=dict(density=.0021, height=45., base=0, color=(.50, .52, .60), sun_color=(1.25, .78, .42), sun_dir=sd, sun_pow=4., strength=.85, start=12.))
