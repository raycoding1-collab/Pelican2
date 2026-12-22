from core import *; from env import *; import mathutils
SEA = -1.75; END = 14.
def wood(name, c0, c1, snow=0., wet=True):
    def b(nt, bs):
        p = nt.geo('Position'); o = nt.tc('Object'); r = nt.attr('rnd'); g = nt.attr('grain', 'Vector'); n = nt.noise(nt.vm('MULTIPLY', g, (1.2, 26., 26.)), 1.5, 8., .62, .4); c = nt.mix(nt.rng(n, .3, .72), c0, c1); c = nt.mix(nt.m('MULTIPLY', r, .6), c, tuple(k*.45 for k in c0)); st = nt.rng(nt.noise(p, 1.3, 6., .6), .45, .7); c = nt.mix(nt.m('MULTIPLY', st, .35), c, (.10, .12, .09)); h = n
        if wet: z = nt.sep(p)[2]; w = nt.rng(z, SEA+.1, SEA+.9, 1., 0., True); c = nt.mix(w, c, (.012, .018, .014)); nt.set(bs.inputs['Roughness'], nt.mix(w, (.74,)*3, (.22,)*3))
        if snow:
            up = nt.sep(nt.geo('Normal'))[2]; s = nt.rng(nt.m('ADD', up, nt.m('MULTIPLY', nt.m('SUBTRACT', nt.noise(p, 5., 6.), .5), snow*.9)), .70, .92, 0., 1., True); c = nt.mix(s, c, (.80, .86, .95)); h = nt.mix(s, h, nt.noise(p, 20., 4.))
        nt.set(bs.inputs['Base Color'], c); nt.set(bs.inputs['Normal'], nt.bump(h, .5, .006))
    return material(name, b, Roughness=.75)
def boxes(name, items, mat, bev=.006, seed=0):
    """items: (centre, size, R|None). grain attribute runs along the longest axis"""
    rng = np.random.default_rng(seed); vs, fs, gr, rn = [], [], [], []
    for i, (c, s, R) in enumerate(items):
        v, f = box((0, 0, 0), s, None); ax = int(np.argmax(s)); g = np.roll(v, -ax, 1)+rng.random(3)*37; v = (v@np.asarray(R).T if R is not None else v)+np.asarray(c); vs.append(v); fs += [tuple(k+8*i for k in q) for q in f]; gr.append(g); rn += [rng.random()]*8
    o = mesh_obj(name, np.vstack(vs), fs, mat, False, attrs=dict(grain=np.vstack(gr), rnd=np.array(rn)));
    if bev: bevel(o, bev, 2)
    return o
def pier(M, x0=-34., snow=False, rng=None):
    rng = rng or np.random.default_rng(1); it = []; x = x0
    while x < END:
        w = rng.uniform(.15, .19); it.append((V(x+w/2, rng.normal(0, .02), -.03+rng.normal(0, .004)), V(w-.014, 3.3+rng.uniform(-.06, .06), .055), Rz(rng.normal(0, .006))@Rx(rng.normal(0, .004)))); x += w
    boxes('deck', it, M['deck'], .007); it = []
    for y in (-1.35, 0, 1.35): it.append((V((x0+END)/2, y, -.17), V(END-x0, .16, .22), None))
    boxes('beams', it, M['deck'], .01, 2); P = []; k = 0; tops = []
    for x in np.arange(END-.15, x0, -2.9):
        for y in (-1.56, 1.56):
            h = .80+rng.uniform(-.05, .08) if k % 2 == 0 else .16; t = np.linspace(-4.5, h, 14); pt = np.stack([x+.012*np.sin(t*2+k), np.full(14, y)+.012*np.cos(t*1.7+k), t], 1); P.append(tube(pt, .125+.008*np.sin(t*3+k)+(-.02*(t > h-.05)), 14)); k += .5
            if h > .5: tops.append(V(x, y, h))
    v, f = merge(P); mesh_obj('posts', v, f, M['post'], attrs=dict(grain=v[:, [2, 0, 1]], rnd=np.repeat(rng.random(len(P)), 14*14)))
    R = []
    for s in (-1, 1):
        T = [t for t in tops if t[1]*s > 0]
        for a, b in zip(T, T[1:]):
            u = np.linspace(0, 1, 26)[:, None]; q = a*(1-u)+b*u; q[:, 2] += -.12-.30*np.sin(np.pi*u[:, 0]); R.append(tube(q, .017, 8))
        for t in T: a = np.linspace(0, 6*np.pi, 60); R.append(tube(np.stack([t[0]+.142*np.cos(a), t[1]+.142*np.sin(a), t[2]-.30+a/150.], 1), .017, 7))
    v, f = merge(R); mesh_obj('ropes', v, f, M['rope'])
    if snow:
        it = []
        for t in tops: it.append(t)
        for i, t in enumerate(it): a = np.linspace(0, np.pi/2, 7)[:, None]; b = np.linspace(0, 2*np.pi, 18, endpoint=False)[None]; v = np.stack([t[0]+.135*np.cos(a)**.7*np.cos(b), t[1]+.135*np.cos(a)**.7*np.sin(b), t[2]-.01+.085*np.sin(a)*np.ones_like(b)], -1).reshape(-1, 3); mesh_obj('cap', v, grid_faces(7, 18, True), M['snow'])
        g = lambda X, Y: .012+.050*fbm(X*1.1, Y*1.4, 5, 3)**1.2+.10*smooth(np.abs(Y), .9, 1.6)*fbm(X*.7, Y*.7, 4, 9)-.04*np.exp(-((Y+.05+.10*np.sin(X*.4))/.20)**2)*M.get('track', 0)-.20*smooth(np.abs(Y), 1.60, 1.70); terrain('snowdeck', g, x0, END, -1.70, 1.70, 1500, 90, M['snow'])
    return tops
def lamp_post(p, M, on=0., col=(1., .62, .26), h=3.1, sn=False):
    p = np.asarray(p, float); v, f = merge([tube([p, p+V(0, 0, .5)], [.075, .055], 14), tube([p+V(0, 0, .5), p+V(0, 0, h)], .030, 12), tube(catmull([p+V(0, 0, h-.05), p+V(.0, -.10, h+.20), p+V(0, -.38, h+.24), p+V(0, -.52, h+.06)], 24), .017, 10)]); mesh_obj('lp', v, f, M['iron']); c = p+V(0, -.52, h-.10); a = np.linspace(0, 2*np.pi, 25)[:-1]
    prof = [(.03, .16), (.07, .15), (.20, .04), (.215, .02), (.20, .025), (.06, .13)]; v = np.vstack([np.stack([c[0]+r*np.cos(a), c[1]+r*np.sin(a), np.full(24, c[2]+z)], 1) for r, z in prof]); mesh_obj('shade', v, grid_faces(len(prof), 24, True), M['iron']); from crab import sph; v, f = sph(c+V(0, 0, .0), V(.075, .075, .09)); mesh_obj('bulb', v, f, emission('NF_bulb', col, 30.*on+.02))
    if on: lamp(c-V(0, 0, .11), (520 if on > .9 else 60)*on, col, .06)
    return c
def lighthouse(at, M, H=24., on=0.):
    at = np.asarray(at, float); z = np.linspace(0, 1, 30); r = 2.9*(1-.42*z)**1.1; a = np.linspace(0, 2*np.pi, 49)[:-1]; v = np.stack([at[0]+r[:, None]*np.cos(a), at[1]+r[:, None]*np.sin(a), np.broadcast_to((at[2]+z*H)[:, None], (30, 48))], -1).reshape(-1, 3)
    def pm(nt, b): zz = nt.rng(nt.sep(nt.geo('Position'))[2], at[2], at[2]+H); s = nt.m('FRACT', nt.m('MULTIPLY', zz, 2.5)); n = nt.noise(nt.geo('Position'), .8, 7., .65); nt.set(b.inputs['Base Color'], nt.mix(nt.m('MULTIPLY', nt.rng(n, .45, .7), .45), nt.mix(nt.m('GREATER_THAN', s, .5), (.74, .72, .68), (.50, .045, .035)), (.22, .18, .15)))
    mesh_obj('tower', v, grid_faces(30, 48, True), material('tower', pm, Roughness=.7)); top = at+V(0, 0, H); P = [tube([top, top+V(0, 0, .35)], [2.35, 2.35], 40), tube([top+V(0, 0, 2.5), top+V(0, 0, 3.0), top+V(0, 0, 4.2)], [1.75, 1.6, .1], 32), tube([top+V(0, 0, 4.1), top+V(0, 0, 5.4)], .05, 6)]
    for t in np.linspace(0, 2*np.pi, 13)[:-1]: P += [tube([top+V(1.4*np.cos(t), 1.4*np.sin(t), .3), top+V(1.4*np.cos(t), 1.4*np.sin(t), 2.55)], .045, 6), tube([top+V(2.25*np.cos(t), 2.25*np.sin(t), .3), top+V(2.25*np.cos(t), 2.25*np.sin(t), 1.35)], .035, 6)]
    for h in (.9, 1.35): t = np.linspace(0, 2*np.pi, 49); P.append(tube(np.stack([top[0]+2.25*np.cos(t), top[1]+2.25*np.sin(t), np.full(49, top[2]+h)], 1), .035, 6))
    v, f = merge(P); mesh_obj('gallery', v, f, M['iron']); mesh_obj('lantern', *tube([top+V(0, 0, .35), top+V(0, 0, 2.5)], 1.25, 24), emission('NF_lh', (1., .80, .48), 14.*on+.12)); return top+V(0, 0, 1.5)
def hull(at, heading, M, L=6.5, c=(.10, .22, .30), k=0):
    n, m = 26, 15; u = np.linspace(0, 1, n)[:, None]; q = np.linspace(-1, 1, m)[None]; w = 1.12*(np.sin(np.pi*np.clip(u*.80+.18, 0, 1))**.62)*(1-smooth(u, .72, 1.)**1.5*.98); d = .95+.55*u**3+.10*(1-u)**2; Y = w*np.sign(q)*np.abs(q)**.62; Z = -.62+(d+.62-.0)*np.abs(q)**2.3+.0*u; X = (u-.5)*L+.35*np.abs(q)**2*u**4; v = np.stack([X+0*q, Y, Z], -1).reshape(-1, 3); R = Rz(heading)@Rx(.03)
    def pm(nt, b): z = nt.sep(nt.tc('Object'))[2]; n_ = nt.noise(nt.tc('Object'), 3., 7., .65); cc = nt.mix(nt.m('GREATER_THAN', z, .55), c, (.72, .70, .64)); cc = nt.mix(nt.m('LESS_THAN', z, -.02), cc, (.26, .05, .035)); nt.set(b.inputs['Base Color'], nt.mix(nt.m('MULTIPLY', nt.rng(n_, .48, .7), .55), cc, (.14, .10, .08)))
    o = mesh_obj(f'hull{k}', v, [tuple(q) for q in grid_faces(n, m)]+[tuple(range(m))[::-1]], material(f'hull{k}', pm, Roughness=.45)); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .05; T = mathutils.Matrix.LocRotScale(mathutils.Vector(tuple(at)), mathutils.Matrix(R.tolist()), None); o.matrix_world = T
    it = [(V(.35, 0, 1.15), V(1.5, 1.25, 1.25), None), (V(.35, 0, 1.83), V(1.8, 1.55, .08), None), (V(-1.2, 0, .55), V(3., 1.75, .05), None), (V(-1.9, .3, .85), V(.6, .5, .5), None)]; b = boxes(f'cab{k}', it, M['white'], .02, k); b.matrix_world = T; w = boxes(f'win{k}', [(V(1.105, y, 1.42), V(.02, .42, .42), None) for y in (-.3, .3)]+[(V(.35, y, 1.42), V(.9, .02, .42), None) for y in (-.63, .63)], M['glass'], 0); w.matrix_world = T
    v, f = merge([tube([V(-.2, 0, 1.8), V(-.25, 0, 4.6)], [.05, .025], 8), tube([V(-.22, 0, 2.3), V(-2.7, 0, 3.6)], .025, 6), tube([V(-.25, 0, 4.5), V(3.0, 0, 1.35)], .008, 4), tube([V(-.25, 0, 4.5), V(-3.1, 0, .9)], .008, 4), tube([V(-.25, 0, 4.5), V(-.2, .95, 1.)], .008, 4), tube([V(-.25, 0, 4.5), V(-.2, -.95, 1.)], .008, 4)]); r = mesh_obj(f'rig{k}', v, f, M['iron']); r.matrix_world = T; return o
def town(M, lit=0., snow=False, seed=3, x=-52.):
    rng = np.random.default_rng(seed); walls, roofs, wins, ch = {i: [] for i in range(5)}, [], [], []; cols = [(.55, .16, .10), (.62, .52, .34), (.20, .33, .38), (.68, .64, .56), (.45, .30, .16)]; vR, fR = [], []
    for row in range(4):
        y = -46.
        while y < 46:
            w = rng.uniform(4., 6.8); h = rng.uniform(3.6, 7.2)+row*.5; d = rng.uniform(5, 7); xx = x-row*11-rng.uniform(0, 3); z = -.8+row*2.3; c = V(xx, y+w/2, z+h/2); k = int(rng.integers(5)); walls[k].append((c, V(d, w-.3, h), None)); rh = w*.42; t = z+h; e = .35; xs = (xx-d/2-e, xx+d/2+e); ys = (y+.15-e, y+w-.15+e, y+w/2); b = len(vR); vR += [V(xs[0], ys[0], t-.15), V(xs[1], ys[0], t-.15), V(xs[1], ys[1], t-.15), V(xs[0], ys[1], t-.15), V(xs[0], ys[2], t+rh), V(xs[1], ys[2], t+rh)]; fR += [(b, b+1, b+5, b+4), (b+2, b+3, b+4, b+5), (b+1, b+2, b+5), (b+3, b, b+4)]; ch.append((V(xx+rng.uniform(-1.5, 1.5), y+w*.3, t+rh*.8), V(.55, .55, 1.6), None))
            for fl in range(int(h//2.4)):
                for i in range(int((w-1.)//1.35)):
                    if rng.random() < .9: wins.append((V(xx+d/2+.03, y+.95+i*1.35, z+1.5+fl*2.35), V(.05, .62, .95), rng.random() < .55))
            y += w
    for k in range(5): boxes(f'wall{k}', walls[k], material(f'wall{k}', lambda nt, b, c=cols[k]: nt.set(b.inputs['Base Color'], nt.mix(nt.rng(nt.noise(nt.geo('Position'), .9, 8., .65), .35, .75), c, tuple(q*.55 for q in c))), Roughness=.85), .03, k)
    o = mesh_obj('roofs', np.array(vR), fR, M['roof'], False); boxes('chim', ch, M['brick'], .03); boxes('winlit', [w[:2]+(None,) for w in wins if w[2]], emission('winlit', (1., .60, .25), .05+3.2*lit), 0); boxes('windark', [w[:2]+(None,) for w in wins if not w[2]], M['glass'], 0)
    q = lambda X, Y: np.where(X > x+5, -4., -1.+np.maximum(0, x-X)*.20+fbm(X*.02, Y*.02, 6, 7)*np.maximum(0, x-20-X)*.55); terrain('hills', q, x+9, x-420, -420, 420, 160, 220, M['hill'])
def build(mode, frames, track=0., bump=.35, lampon=None):
    night, morn = mode == 'night', mode == 'morning'; sn = night or morn; s_ = 1.0 if sn else 0.; M = {}
    M['deck'] = wood('deck', (.20, .165, .13), (.40, .35, .29), s_*0); M['post'] = wood('post', (.15, .115, .085), (.30, .24, .18), s_); M['rope'] = material('rope', lambda nt, b: nt.set(b.inputs['Normal'], nt.bump(nt.noise(nt.geo('Position'), 160., 3.), .6, .004)), Base_Color=(.42, .33, .20), Roughness=.9); M['iron'] = material('iron', None, Base_Color=(.025, .03, .032), Roughness=.45, Metallic=.6); M['white'] = wood('cabin', (.62, .60, .55), (.74, .72, .67), s_, False); M['glass'] = material('glass', None, Base_Color=(.03, .05, .07), Roughness=.05, Specular_IOR_Level=.9); M['brick'] = material('brick', None, Base_Color=(.28, .11, .07), Roughness=.9)
    def snowm(nt, b): p = nt.geo('Position'); n = nt.noise(p, 9., 8., .6); sp = nt.voro(p, 900., out='Color'); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', n, nt.m('MULTIPLY', nt.noise(p, 90., 3.), .3)), .45, .02)); nt.set(b.inputs['Coat Weight'], nt.m('MULTIPLY', nt.m('GREATER_THAN', nt.sep(sp)[0], .985), .9))
    M['snow'] = material('snow', snowm, Base_Color=(.86, .90, .96), Roughness=.62, Subsurface_Weight=.22, Subsurface_Radius=(.02, .035, .06), Subsurface_Scale=.6, Coat_Roughness=.08); M['track'] = track
    def roof(nt, b):
        p = nt.geo('Position'); u = nt.sep(nt.geo('Normal'))[2]; w = nt.m('SINE', nt.m('MULTIPLY', nt.sep(p)[2], 22.)); c = nt.mix(nt.noise(p, 1.2, 6.), (.09, .075, .07), (.19, .13, .10)); nt.set(b.inputs['Base Color'], nt.mix(nt.rng(nt.noise(p, 1.5, 6.), .25, .35), c, (.78, .84, .93)) if sn else c); nt.set(b.inputs['Normal'], nt.bump(w, .3, .03))
    M['roof'] = material('roof', roof, Roughness=.8); M['hill'] = material('hill', lambda nt, b: nt.set(b.inputs['Base Color'], nt.mix(nt.rng(nt.noise(nt.geo('Position'), .06, 9., .65), .38, .62), (.62, .68, .78) if sn else (.055, .070, .050), (.05, .065, .06) if sn else (.12, .115, .07))), Roughness=.95)
    tops = pier(M, snow=sn); rng = np.random.default_rng(6)
    LP = [lamp_post(V(x, 1.42, 0), M, (lampon if lampon is not None else (1. if night else .25 if morn else .10))) for x in (8.4, -3.2, -14.8, -26.4)]
    lh = lighthouse(V(120, -58, 2.), M, on=1. if night else .5); rk = lambda X, Y: -5.+9.5*np.exp(-(((X-120)/17)**2+((Y+58)/13)**2)**1.4)+3.*(ridged(X*.10, Y*.10, 6, 5)-.4); terrain('islet', rk, 92, 148, -84, -32, 180, 160, material('rock', lambda nt, b: (nt.set(b.inputs['Base Color'], nt.mix(nt.noise(nt.geo('Position'), .7, 9., .65), (.045, .042, .040), (.20, .18, .16))), nt.set(b.inputs['Normal'], nt.bump(nt.noise(nt.geo('Position'), 1.4, 9., .65), .8, .3)))[0], Roughness=.85))
    hull(V(-15.5, 5.2, SEA+.62), .12, M, 6.5, (.07, .20, .26), 1); hull(V(-13., -4.6, SEA+.62), -.1, M, 7.2, (.42, .10, .06), 2); hull(V(-24.5, 5.4, SEA+.62), 3.0, M, 6., (.12, .26, .16), 3); hull(V(46., 24, SEA+.62), .8, M, 7.5, (.10, .13, .20), 4)
    town(M, 1. if night else .35 if morn else .22, sn)
    it = []; 
    for (x, y, z, s, a) in ((5.2, 1.0, 0, .55, .2), (5.9, 1.12, 0, .48, -.3), (5.45, 1.05, .55, .42, .5), (-6.4, -1.05, 0, .6, .1), (-7.1, -1.1, 0, .5, .4), (-17, 1.0, 0, .6, -.2)):
        for k in range(4):
            for ax in (0, 1):
                for sg in (-1, 1): it.append((V(x, y, z+s*(.14+.24*k))+Rz(a)@(V(0, sg*s/2, 0) if ax == 0 else V(sg*s/2, 0, 0)), V(s if ax == 0 else .022, .022 if ax == 0 else s, s*.19), Rz(a)))
        it.append((V(x, y, z+.02), V(s, s, .03), Rz(a)))
        if z == 0: it.append((V(x, y, z+s*.95), V(s, s, .025), Rz(a)))
    boxes('crates', it, wood('crate', (.34, .23, .12), (.55, .40, .24), s_, False), .004, 5)
    P = []
    for (x, y) in ((2.4, 1.1), (-9.5, 1.05)):
        a = np.linspace(0, 2*np.pi*7, 300); P.append(tube(np.stack([x+(.12+a/44*.16)*np.cos(a), y+(.12+a/44*.16)*np.sin(a), .03+.035*((a/6.28) % 2 > 1)+0*a], 1), .020, 7))
    v, f = merge(P); mesh_obj('coil', v, f, M['rope'])
    wm = water_mat((.010, .030, .042) if not night else (.002, .005, .010), (.03, .085, .095) if not night else (.004, .010, .018), .045, bump); sea(13, 60, (9, 7), .22 if not morn else .16, .5, 5.5, .3, .6, 3., .8, wm, SEA, frames=frames, foam=False, loc=(150, 0))
    mesh_obj('farsea', [(-300, -9000, SEA-.12), (9000, -9000, SEA-.12), (9000, 9000, SEA-.12), (-300, 9000, SEA-.12)], [(0, 1, 2, 3)], wm)
    if mode == 'dawn':
        sd = V(1, .16, .075); sky((.17, .27, .45), (.98, .60, .42), sd, (1., .48, .20), .85, 7., 28., .99985, [dict(scale=.42, cover=.50, soft=.30, col=(.66, .52, .56), shade=(.26, .28, .40), height=.10, stretch=2.6, edge=2.2, seed=1, alpha=.85), dict(scale=1.5, cover=.40, soft=.35, col=(.85, .62, .54), shade=(.42, .38, .48), height=.16, stretch=3.4, edge=1.6, seed=4, alpha=.55)], strength=.95, curve=.42)
        sun(sd, 4.4, (1., .58, .32), 1.0); fog = dict(density=.0044, height=14., base=SEA, color=(.50, .47, .54), sun_color=(1.35, .72, .40), sun_dir=sd, sun_pow=5., strength=.88, start=4.)
    elif night:
        sd = V(-.45, -.8, .62); sky((.006, .012, .034), (.026, .045, .090), sd, (.30, .42, .75), .10, 10., 0, .9999, [dict(scale=.5, cover=.62, soft=.35, col=(.040, .055, .100), shade=(.012, .017, .034), height=.14, stretch=1.6, edge=.25, seed=2)], strength=1.)
        sun(sd, .42, (.45, .60, 1.), 1.5); fog = dict(density=.010, height=22., base=SEA, color=(.020, .036, .075), sun_color=(.030, .045, .085), sun_dir=sd, strength=1., start=3.)
    else:
        sd = V(-.30, -.92, .34); sky((.20, .38, .66), (.88, .76, .68), sd, (1., .70, .42), .55, 7., 0, .9999, [dict(scale=.55, cover=.50, soft=.25, col=(.95, .86, .80), shade=(.45, .50, .64), height=.12, stretch=2., edge=.8, seed=7)], strength=.80)
        sun(sd, 5.4, (1., .80, .60), .8); fog = dict(density=.0060, height=18., base=SEA, color=(.68, .70, .78), sun_color=(1.05, .84, .66), sun_dir=sd, strength=.85, start=4.)
    return dict(M=M, fog=fog, lh=lh, tops=tops, lamps=LP, sun=sd)
