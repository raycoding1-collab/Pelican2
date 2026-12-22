from core import *; from env import *
from harbor import boxes
W = 4.6      # half street width to the kerb
def path(s): return V(s, -.55, .012), 0., 0.
def neon(name, curves, col, r=.022, s=14.): v, f = merge([tube(c, r, 8) for c in curves]); return mesh_obj(name, v, f, emission('neon_'+name, col, s))
def text(name, body, col, at, rot_, size=.8, s=12., depth=.018, vert=False):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = '\n'.join(body) if vert else body; cu.size = size; cu.fill_mode = 'NONE'; cu.bevel_depth = depth; cu.bevel_resolution = 2; cu.align_x = cu.align_y = 'CENTER'; cu.space_line = .82; cu.materials.append(emission('neon_'+name, col, s)); o = link(bpy.data.objects.new(name, cu)); o.location = at; o.rotation_euler = rot_; return o
def fish(at, S=1., flip=1, col=(1., .16, .34), c2=(.10, .75, 1.)):
    """the neon fish: outline, scales, eye, bubbles. Faces the street (normal along +-y)"""
    t = np.linspace(0, 2*np.pi, 90); bx = 1.25*np.cos(t); by = .56*np.sin(t)*(1-.18*np.cos(t)); at = np.asarray(at, float); q = lambda x, z: np.stack([at[0]+flip*np.asarray(x)*S, np.full(np.shape(x), at[1]), at[2]+np.asarray(z)*S], 1)
    tail = [(-1.18, .08), (-1.75, .58), (-1.55, .02), (-1.78, -.56), (-1.18, -.08)]; T = catmull(np.array([(a, b, 0) for a, b in tail]), 40); neon('fishA', [q(bx, by), q(T[:, 0], T[:, 1]), q([.62, .55, .60], [.40, 0., -.38]), q(np.linspace(-.35, .4, 20), .52+.22*np.sin(np.linspace(0, np.pi, 20)))], col, .030*S, 16.); sc = []
    for i in range(4):
        for j in range(3-(i % 2)): a = np.linspace(-1.2, 1.2, 14); cx, cz = -.72+i*.30, (j-1+.5*(i % 2))*.27; sc.append(q(cx+.13*np.cos(a), cz+.13*np.sin(a)))
    a = np.linspace(0, 2*np.pi, 24); neon('fishB', sc+[q(.86+.085*np.cos(a), .14+.085*np.sin(a))]+[q(1.55+.12*k+r*np.cos(a), .10+.34*k+r*np.sin(a)) for k, r in enumerate((.07, .10, .14))], c2, .018*S, 14.)
def hanging_fish(at, face, k=1., glow=.42, S=.17):
    """the same fish as a small double-sided shop sign on an iron bracket, turned towards `face`"""
    n0 = set(bpy.data.objects); fish((0, 0, 0), S, -1); text('fishtx', 'FRESH FISH', (1., .62, .12), (0, 0, -.185), (np.pi/2, 0, 0), .088, 13., .0034); im = material('iron', None, Base_Color=(.03, .03, .035), Metallic=1., Roughness=.45); v, f = merge([tube([V(-.42, .012, .20), V(.42, .012, .20)], .007, 8), tube([V(-.30, .012, .20), V(-.30, .012, .085)], .003, 6), tube([V(.24, .012, .20), V(.24, .012, .085)], .003, 6), tube([V(.42, .012, .20), V(.52, .012, .27), V(.55, .012, .40)], .007, 8), tube([V(-.30, .012, -.085), V(-.30, .012, -.13)], .002, 6), tube([V(.24, .012, -.085), V(.24, .012, -.13)], .002, 6)]); mesh_obj('bracket', v, f, im); e = empty('hang'); d = nrm(np.asarray(face, float)*V(1, 1, 0)); e.location = tuple(at); e.rotation_euler = (0, 0, math.atan2(d[1], d[0])+np.pi/2)
    e.scale = (k,)*3
    for o in set(bpy.data.objects)-n0-{e}:
        o.parent = e
        for sl in o.material_slots:
            for nd in sl.material.node_tree.nodes:
                if nd.type == 'EMISSION': nd.inputs['Strength'].default_value *= glow
    return e
def build(frames, x0=-14, x1=95, rain=9000, rc=None, fishat=None, seed=11, hang=None):
    rng = np.random.default_rng(seed)
    def asph(nt, b):
        p = nt.geo('Position'); n = nt.noise(p, .42, 6., .55); n2 = nt.noise(p, 46., 5., .7); pud = nt.rng(n, .47, .56, 1., 0., True); c = nt.mix(nt.rng(n2, .3, .7), (.012, .013, .016), (.036, .037, .042)); y = nt.m('ABSOLUTE', nt.sep(p)[1]); x = nt.sep(p)[0]; ln = nt.m('MULTIPLY', nt.m('LESS_THAN', y, .06), nt.m('LESS_THAN', nt.m('FRACT', nt.m('MULTIPLY', x, .2)), .5)); c = nt.mix(nt.m('MULTIPLY', ln, nt.rng(n2, .3, .5)), c, (.40, .38, .32)); nt.set(b.inputs['Base Color'], nt.mix(pud, c, (.004, .004, .006))); nt.set(b.inputs['Roughness'], nt.mix(pud, nt.mix(n2, (.16,)*3, (.36,)*3), (.012,)*3))
        # rain rings on the puddles (animated via the W of a voronoi)
        v = nt.t.nodes.new('ShaderNodeTexVoronoi'); v.voronoi_dimensions = '3D'; nt.set(v.inputs['Vector'], nt.vm('MULTIPLY', p, (3.4, 3.4, 0.))); tv = nt.n('ShaderNodeValue'); tv.name = 'time'; ph = nt.m('FRACT', nt.m('ADD', tv.outputs[0], nt.sep(v.outputs['Color'])[0])); d = nt.m('SUBTRACT', v.outputs['Distance'], nt.m('MULTIPLY', ph, .55)); ring = nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('SINE', nt.m('MULTIPLY', d, 60.)), nt.m('EXPONENT', nt.m('MULTIPLY', nt.m('MULTIPLY', d, d), -260.))), nt.m('SUBTRACT', 1., ph)); h = nt.mix(pud, n2, ring); nt.set(b.inputs['Normal'], nt.bump(h, nt.mix(pud, (.32,)*3, (.20,)*3), .006))
    am = material('asphalt', asph, Specular_IOR_Level=.6); anim_socket(am.node_tree, 'nodes["time"].outputs[0].default_value', frames, [f/24*1.7 for f in frames]); terrain('road', lambda X, Y: .02*(1-(np.abs(Y)/W)**2)-.02, x0-20, x1+120, -W, W, 40, 24, am)
    pav = material('pave', lambda nt, b: (nt.set(b.inputs['Base Color'], nt.mix(nt.noise(nt.geo('Position'), 6., 6.), (.030, .031, .036), (.085, .085, .09))), nt.set(b.inputs['Roughness'], nt.rng(nt.noise(nt.geo('Position'), .9, 5.), .42, .60, .05, .34))) and None); it = []
    for s in (1, -1):
        for x in np.arange(x0-20, x1+120, 1.2): it.append((V(x, s*(W+1.25), .06), V(1.185, 2.5, .16), None))
    boxes('pave', it, pav, .012)
    def wallm(k, base):
        def b(nt, bs):
            p = nt.geo('Position'); x, y, z = nt.sep(p); br = nt.n('ShaderNodeTexBrick', None, Vector=nt.comb(x, z, 0.), Scale=3.4); br.inputs['Color1'].default_value = (*base, 1); br.inputs['Color2'].default_value = (*(c*.55 for c in base), 1); br.inputs['Mortar'].default_value = (.02, .02, .022, 1); br.inputs['Mortar Size'].default_value = .012; g = nt.rng(nt.noise(nt.vm('MULTIPLY', p, (1.6, 1.6, .25)), 1.4, 8., .65), .42, .70); nt.set(bs.inputs['Base Color'], nt.mix(nt.m('MULTIPLY', g, .7), br.outputs[0], (.010, .010, .012))); nt.set(bs.inputs['Roughness'], nt.rng(g, 0., 1., .30, .70)); nt.set(bs.inputs['Normal'], nt.bump(br.outputs[1], -.4, .01))
        return material(f'wall{k}', b)
    WM = [wallm(k, c) for k, c in enumerate([(.13, .055, .040), (.085, .080, .085), (.050, .062, .080), (.15, .115, .080)])]; walls = {k: [] for k in range(4)}; dark, warm, cool, frames_, ac, aw, shop = [], [], [], [], [], [], []
    for s in (1, -1):
        x = x0-10.
        while x < x1+110:
            w = rng.uniform(7, 12); h = rng.uniform(13, 30); k = int(rng.integers(4)); yy = s*(W+2.5); off = rng.uniform(0, .5); walls[k].append((V(x+w/2, yy+s*(3.5+off), h/2), V(w-.05, 7, h), None)); fy = yy+s*off; cx = x+.9
            while cx < x+w-.9:
                for fl in range(1, int(h/3.1)):
                    z = 3.6+(fl-1)*3.05; l = rng.random(); c = (V(cx+.5, fy-s*.01, z+.9), V(.98, .05, 1.55), None); (warm if l < .20 else cool if l < .28 else dark).append(c); frames_ += [(V(cx+.5, fy-s*.05, z+.08), V(1.16, .16, .07), None), (V(cx+.5, fy-s*.045, z+.9), V(.04, .06, 1.55), None), (V(cx+.5, fy-s*.04, z+1.72), V(1.16, .10, .08), None)]
                    if rng.random() < .14: ac.append((V(cx+.5, fy-s*.26, z-.30), V(.78, .46, .54), None))
                cx += 1.75
            shop.append((V(x+w/2, fy-s*.02, 1.45), V(w-1.6, .06, 2.1), rng.integers(0, 4))); aw.append((V(x+w/2, fy-s*.55, 2.85), V(w-1.0, 1.25, .05), Rx(s*.38), rng.integers(0, 3)))
            for q in np.arange(x+.8, x+w-.7, 1.6): frames_.append((V(q, fy-s*.06, 1.45), V(.07, .10, 2.2), None))
            x += w
    for k in range(4): boxes(f'bld{k}', walls[k], WM[k], 0)
    def win(col, st):
        def b(nt, bs): p = nt.geo('Position'); n = nt.noise(p, .55, 2.); q = nt.voro(nt.vm('MULTIPLY', p, (.57, .2, .33)), 1., out='Color'); nt.set(bs.inputs['Emission Color'], nt.mix(nt.sep(q)[0], col, tuple(c*.55 for c in col))); nt.set(bs.inputs['Emission Strength'], nt.m('MULTIPLY', nt.rng(n, .3, .7, .35, 1.25), st))
        return material('win', b, Base_Color=(.02, .02, .025), Roughness=.08)
    boxes('wwarm', warm, win((1., .58, .24), 1.9), 0); boxes('wcool', cool, win((.45, .75, 1.), 1.3), 0); boxes('wdark', dark, material('wdark', None, Base_Color=(.012, .015, .022), Roughness=.05, Specular_IOR_Level=.8), 0); boxes('wfr', frames_, material('wfr', None, Base_Color=(.035, .035, .04), Roughness=.4), .008); boxes('ac', ac, material('ac', None, Base_Color=(.20, .20, .20), Roughness=.5), .02)
    for j, (c, st) in enumerate([((1., .62, .30), 3.2), ((1., .30, .42), 2.6), ((.35, .85, 1.), 2.4), ((1., .80, .52), 3.4)]):
        q = [(a, b, None) for a, b, k in shop if k == j]
        if q: boxes(f'shop{j}', q, win(c, st), 0)
    for j, c in enumerate([(.40, .035, .045), (.03, .16, .20), (.42, .26, .05)]):
        q = [(a, b, R) for a, b, R, k in aw if k == j]
        if q: boxes(f'aw{j}', q, material(f'aw{j}', None, Base_Color=c, Roughness=.35), .01)
    # signs: a rhythm of verticals down the street, glowing panels with neon lettering
    P = [(1., .10, .32), (.08, .78, 1.), (1., .55, .10), (.55, .20, 1.), (.15, 1., .55), (1., .22, .75)]; WD = ['NOODLES', 'HOTEL', 'BAR', 'RADIO', 'CINEMA', 'SOUP', 'TAXI', 'BOOKS', 'OPEN', 'MOTEL', 'JAZZ', 'CAFE']; x = x0+4.; i = 0; bk_ = []
    while x < x1+100:
        for s in (1, -1):
            if rng.random() < .82 and not (fishat is not None and abs(x-fishat) < 4.5 and s > 0):
                w = WD[i % len(WD)]; c = P[(i*5+2) % 6]; z = rng.uniform(4.6, 7.6); yy = s*(W+1.35); H = len(w)*.62+.4
                if z+H/2 > 9.5: z = 9.5-H/2
                bk_.append((V(x, yy, z), V(.16, .95, H), None))
                for sx in (-1, 1): text(f'sg{i}{sx}', w, c, (x+sx*.11, yy, z), (np.pi/2, 0, sx*np.pi/2), .74, 13., .016, True)
                if x < x1: lamp((x-.8, yy-s*.8, z), 26, c, .5)
                i += 1
        x += rng.uniform(4.2, 7.5)
    boxes('signs', bk_, material('signb', None, Base_Color=(.015, .015, .02), Roughness=.25), .02)
    if fishat is not None: f_ = V(fishat, W+.9, 5.3); fish(f_, 1.55, -1); boxes('fishbk', [(f_+V(.2, .22, 0), V(6.2, .10, 2.9), None)], material('fb', None, Base_Color=(.012, .012, .018), Roughness=.2), .03); text('fishtx', 'FRESH FISH', (1., .62, .12), tuple(f_+V(.2, -.02, -1.95)), (np.pi/2, 0, 0), .72, 14., .018); lamp(tuple(f_+V(0, -1.2, 0)), 230, (1., .20, .38), 1.); lamp(tuple(f_+V(0, -1.6, -1.8)), 90, (1., .6, .2), .5); lamp(tuple(f_+V(-1.6, -1.6, .4)), 90, (.15, .72, 1.), .5)
    # cables, lamp posts, far traffic bokeh
    C = []
    for k in range(26): a = x0+k*4.3+rng.uniform(-1, 1); u = np.linspace(0, 1, 18)[:, None]; z0, z1 = rng.uniform(6.5, 10.5, 2); q = V(a, -(W+2.4), z0)*(1-u)+V(a+rng.uniform(-2, 2), W+2.4, z1)*u; q[:, 2] -= rng.uniform(.4, 1.2)*np.sin(np.pi*u[:, 0]); C.append(tube(q, .014, 5, cap=False))
    ir = material('iron', None, Base_Color=(.02, .022, .025), Roughness=.35, Metallic=.7)
    for x in np.arange(x0+6, x1+80, 15.):
        for s in (1, -1): xx = x+(7.5 if s > 0 else 0); C += [tube(catmull([V(xx, s*(W+.45), 0), V(xx, s*(W+.45), 4.6), V(xx, s*(W+.1), 5.25), V(xx, s*(W-.9), 5.4)], 22), np.linspace(.065, .035, 22), 9)]; o = boxes('lh', [(V(xx, s*(W-1.1), 5.36), V(.24, .62, .07), None)], emission('NF_lh', (1., .74, .42), 22.), .01); lamp((xx, s*(W-1.1), 5.25), 95, (1., .70, .40), .15)
    v, f = merge(C); mesh_obj('cables', v, f, ir); from crab import sph; v, f = merge([sph((x1+rng.uniform(20, 110), rng.choice([-1.9, 1.9])+rng.uniform(-.6, .6), rng.uniform(.55, .8)), .11, 8, 10) for _ in range(16)]); mesh_obj('traffic', v, f, emission('NF_tr', (1., .80, .55), 40.)); v, f = merge([sph((x1+rng.uniform(20, 110), 2.4+rng.uniform(-.6, .6), rng.uniform(.6, .8)), .09, 8, 10) for _ in range(12)]); mesh_obj('traffic2', v, f, emission('NF_tr2', (1., .05, .03), 26.))
    if rain: rcc = V(6, 0, 2.6) if rc is None else rc; rainfall(frames, rcc, (16, 9.6, 5.4), rain, (-.9, .3, -9.2), .17, .0010); splashes(frames, rcc, (16, 8.8), 700)
    sky((.012, .012, .030), (.060, .034, .070), V(0, 0, 1), (.2, .1, .2), .0, 5., strength=1.); return dict(fog=dict(density=.016, height=14., base=0, color=(.090, .050, .115), sun_color=(.12, .07, .13), sun_dir=V(1, 0, .1), strength=1., start=5.))
def splashes(frames, c, bx, n, z=.012, seed=9):
    """little crowns where drops land"""
    rng = np.random.default_rng(seed); q0 = rng.random((n, 2)); ph = rng.random(n); K = 5; a = rng.uniform(0, 6.28, (n, K)); v0 = rng.uniform(.25, .7, (n, K)); vz = rng.uniform(.7, 1.6, (n, K)); sz = rng.uniform(.0018, .0042, (n, K)); per = 11.
    def fn(f):
        cc = np.asarray(c(f) if callable(c) else c, float); cyc = np.floor(f/per+ph); k = (f/per+ph-cyc)*per/24.; h = np.modf(np.abs(np.sin(cyc*12.9+np.arange(n)*78.2)*43758.5))[0]; g = np.modf(np.abs(np.sin(cyc*39.3+np.arange(n)*11.1)*24634.6))[0]; b = np.stack([(q0[:, 0]+h) % 1, (q0[:, 1]+g) % 1], 1)*np.asarray(bx)-np.asarray(bx)/2+cc[:2]; P = np.stack([b[:, :1]+v0*np.cos(a)*k[:, None], b[:, 1:]+v0*np.sin(a)*k[:, None], z+vz*k[:, None]-4.9*k[:, None]**2], -1).reshape(-1, 3); return P, None, (sz*(P[:, 2].reshape(n, K) > z*.8)).ravel()
    return particles('splash', frames, fn, OCTA[0], OCTA[1], material('drop', None, Base_Color=(.7, .75, .8), Roughness=.05, Specular_IOR_Level=1.))
