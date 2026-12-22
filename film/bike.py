"""Vintage step-through bicycle with basket, lamp and a brass bell that is somebody's home."""
from core import *
R = .300; RW = V(-.42, 0, R); FW = V(.50, 0, R); BBc = V(-.02, 0, .27); CR = .095
HEAD_T = V(.355, 0, .70); HEAD_B = V(.415, 0, .50); STEER = nrm(HEAD_T-HEAD_B)
BELL = V(.262, .105, .845)
def mats():
    M = {}
    def paint(nt, b):
        p = nt.tc('Object'); n = nt.noise(p, 9., 8., .62); n2 = nt.noise(p, 60., 6., .7); e = nt.geo('Pointiness'); w = nt.rng(nt.m('ADD', nt.m('MULTIPLY', n, .75), nt.m('MULTIPLY', n2, .3)), .60, .645, 0., 1., True)
        c = nt.mix(nt.rng(n2, .3, .7), (.045, .30, .285), (.075, .38, .35)); rust = nt.mix(nt.rng(n2, .35, .65), (.20, .065, .022), (.36, .15, .055)); nt.set(b.inputs['Base Color'], nt.mix(w, c, rust))
        nt.set(b.inputs['Roughness'], nt.mix(w, (.30,)*3, (.85,)*3)); nt.set(b.inputs['Coat Weight'], nt.m('SUBTRACT', .6, nt.m('MULTIPLY', w, .6))); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', nt.m('MULTIPLY', w, -.6), nt.m('MULTIPLY', n2, .12)), .35, .0012))
    M['paint'] = material('paint', paint, Coat_Roughness=.12)
    def chrome(nt, b):
        n = nt.noise(nt.tc('Object'), 45., 7., .7); w = nt.rng(n, .56, .66, 0., 1., True); nt.set(b.inputs['Base Color'], nt.mix(w, (.78, .77, .74), (.30, .15, .07))); nt.set(b.inputs['Roughness'], nt.rng(n, .3, .7, .10, .42)); nt.set(b.inputs['Metallic'], nt.m('SUBTRACT', 1., nt.m('MULTIPLY', w, .7)))
    M['chrome'] = material('chrome', chrome)
    M['brass'] = material('brass', lambda nt, b: (nt.set(b.inputs['Base Color'], nt.mix(nt.rng(nt.noise(nt.tc('Object'), 40., 6., .65), .48, .72), (.88, .58, .20), (.34, .20, .07))), nt.set(b.inputs['Roughness'], nt.rng(nt.noise(nt.tc('Object'), 30., 6.), .3, .7, .10, .34)))[0], Metallic=1.)
    M['rubber'] = material('rubber', lambda nt, b: nt.set(b.inputs['Normal'], nt.bump(nt.noise(nt.tc('Object'), 120., 3.), .15, .001)), Base_Color=(.018, .017, .017), Roughness=.75)
    M['cream'] = material('cream', lambda nt, b: nt.set(b.inputs['Base Color'], nt.mix(nt.rng(nt.noise(nt.tc('Object'), 14., 6.), .4, .75), (.74, .66, .50), (.42, .34, .24))), Roughness=.6)
    def lea(nt, b):
        p = nt.tc('Object'); v = nt.voro(p, 130.); n = nt.noise(p, 14., 5.); nt.set(b.inputs['Base Color'], nt.mix(nt.rng(n, .35, .7), (.17, .060, .024), (.32, .14, .06))); nt.set(b.inputs['Normal'], nt.bump(v, .30, .0012))
    M['leather'] = material('leather', lea, Roughness=.48, Coat_Weight=.1)
    M['wicker'] = material('wicker', lambda nt, b: (nt.set(b.inputs['Base Color'], nt.mix(nt.noise(nt.tc('Object'), 45., 5.), (.22, .11, .045), (.62, .40, .19))), nt.set(b.inputs['Normal'], nt.bump(nt.noise(nt.tc('Object'), 220., 3.), .3, .001)))[0], Roughness=.65)
    M['lens'] = material('lens', None, Base_Color=(.75, .72, .62), Roughness=.08, Metallic=.6, Coat_Weight=1., Emission_Color=(1., .66, .30, 1), Emission_Strength=0.); M['red'] = material('reflector', None, Base_Color=(.55, .01, .008), Roughness=.12, Coat_Weight=1.)
    return M
def wheel(name, M, parent, seed=0):
    e = empty(name, parent); NW = 192; a = np.linspace(0, 2*np.pi, NW+1)[:-1]
    def tor(r, prof):                                       # closed ring from a profile of (dr, y)
        pr = np.asarray(prof); v = np.stack([(r+pr[None, :, 0])*np.cos(a)[:, None], np.broadcast_to(pr[None, :, 1], (NW, len(pr))), (r+pr[None, :, 0])*np.sin(a)[:, None]], -1).reshape(-1, 3); f = grid_faces(NW+1, len(pr), True); f = np.where(f >= NW*len(pr), f-NW*len(pr), f); return v, [tuple(q) for q in f]
    b = np.linspace(0, 2*np.pi, 20, endpoint=False); tw = .0195
    tread = [(np.cos(t)*tw*(1.0+.03*(np.cos(t) > .5)), np.sin(t)*tw) for t in b]; v, f = tor(R-tw, tread); o = mesh_obj(name+'_tire', v, f, M['cream']); o.parent = e; o.data.materials.append(M['rubber'])
    for p, k in zip(o.data.polygons, range(len(o.data.polygons))):
        if np.cos(b[k % 20]+np.pi/20) > .62: p.material_index = 1
    v, f = tor(R-.044, [(.008, -.013), (.008, .013), (-.002, .014), (-.010, .005), (-.010, -.005), (-.002, -.014)]); o = mesh_obj(name+'_rim', v, f, M['chrome']); o.parent = e
    # tread knobs so the spin reads
    kn = [];
    for i in range(72):
        t = i/72*2*np.pi; Rk = np.array([[np.cos(t), 0, -np.sin(t)], [0, 1, 0], [np.sin(t), 0, np.cos(t)]]); fi = (-1)**i*.36; Rf = Rk@np.array([[np.cos(fi), -np.sin(fi), 0], [np.sin(fi), np.cos(fi), 0], [0, 0, 1]]); kn.append(box(Rk@V(R-tw+(tw-.0010)*np.cos(fi), (tw-.0010)*np.sin(fi), 0), (.004, .009, .011), Rf))
    v, f = merge(kn); o = mesh_obj(name+'_knob', v, f, M['rubber'], False); o.parent = e
    sp = []
    for i in range(28):
        t = i/28*2*np.pi; s = 1 if i % 2 else -1; t2 = t+(.55 if (i//2) % 2 else -.55); sp.append(tube([V(np.cos(t2)*.018, s*.026, np.sin(t2)*.018), V(np.cos(t)*(R-.050), 0, np.sin(t)*(R-.050))], .0011, 5))
    v, f = merge(sp); o = mesh_obj(name+'_spokes', v, f, M['chrome']); o.parent = e
    v, f = merge([tube([V(0, -.032, 0), V(0, .032, 0)], .013, 16), tube([V(0, -.030, 0), V(0, -.024, 0)], .021, 20), tube([V(0, .024, 0), V(0, .030, 0)], .021, 20), tube([V(0, -.050, 0), V(0, .050, 0)], .005, 10)]); o = mesh_obj(name+'_hub', v, f, M['chrome']); o.parent = e
    v, f = box(V((R-.115), 0, 0), (.040, .008, .016)); o = bevel(mesh_obj(name+'_refl', v, f, M['red']), .002); o.parent = e; return e
def build_bike():
    M = mats(); root = empty('bike'); steer = empty('steer', root); piv = HEAD_B
    # steer empty: local z along the steering axis, so rotation_euler.z steers
    import mathutils
    q = mathutils.Vector((0, 0, 1)).rotation_difference(mathutils.Vector(STEER)); steer.rotation_mode = 'QUATERNION'; steer.location = piv; steer.rotation_quaternion = q
    sp = empty('steer_turn', steer); inv = mathutils.Matrix.LocRotScale(mathutils.Vector(piv), q, None).inverted()
    front = empty('front', sp); front.matrix_local = inv
    def add(n, parts, m, par, b=0, sm=True):
        v, f = merge(parts); o = mesh_obj(n, v, f, M[m], sm); o.parent = par
        if b: bevel(o, b)
        return o
    s1 = V(-.150, 0, .610); P = [tube([HEAD_T-STEER*.02, HEAD_B-STEER*.02], .019, 20), tube(catmull([HEAD_B+STEER*.03, V(.27, 0, .385), V(.10, 0, .295), BBc], 24), .0155, 16), tube(catmull([HEAD_T-STEER*.05, V(.22, 0, .50), V(.06, 0, .42), V(-.075, 0, .43)], 24), .0125, 14), tube([BBc, s1], .0145, 16), tube([BBc+V(0, -.036, 0), BBc+V(0, .036, 0)], .021, 20)]
    for y in (1, -1): P += [tube([BBc+V(-.02, y*.022, 0), V(-.16, y*.034, .283), RW+V(0, y*.044, 0)], .0085, 12), tube([s1+V(.0, y*.016, -.03), RW+V(0, y*.044, 0)], .0075, 12)]
    add('frame', P, 'paint', root)
    # fenders
    def fender(c, r, a0, a1, n=170, k=17):
        a = np.linspace(D(a0), D(a1), n); y = np.linspace(-1, 1, k); e = np.minimum(a-a[0], a[-1]-a)*r; w = .030*np.sqrt(np.clip(1-(1-np.clip(e/.030, 0, 1))**2, 0, 1))[:, None]+.0015; yy = y[None]*w; q = yy/.030; v = np.stack([c[0]+(r-.012*q**2)*np.cos(a)[:, None], yy, c[2]+(r-.012*q**2)*np.sin(a)[:, None]], -1).reshape(-1, 3); return v, [tuple(x) for x in grid_faces(n, k)]
    o = add('fend_r', [fender(RW, R+.020, 20, 178)], 'paint', root); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .0026
    o = add('fend_f', [fender(FW, R+.020, 28, 150)], 'paint', front); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .0026
    add('stays', [tube([RW+V(0, y*.046, 0), RW+V((R+.014)*math.cos(D(150)), y*.028, (R+.014)*math.sin(D(150)))], .0022, 6) for y in (1, -1)]+[tube([RW+V(0, y*.046, 0), RW+V((R+.014)*math.cos(D(100)), y*.028, (R+.014)*math.sin(D(100)))], .0022, 6) for y in (1, -1)], 'chrome', root)
    # fork
    cr = HEAD_B-STEER*.045; P = [tube([cr+V(0, -.036, 0), cr+V(0, .036, 0)], .012, 14), tube([HEAD_B-STEER*.05, HEAD_B-STEER*.0], .015, 14)]
    for y in (1, -1): P.append(tube(catmull([cr+V(0, y*.034, 0), lerp(cr, FW, .55)+V(-.012, y*.042, 0), FW+V(0, y*.046, 0)], 16), np.linspace(.0105, .0065, 16), 12))
    add('fork', P, 'paint', front)
    # handlebar
    top = HEAD_T+STEER*.055; hb = [catmull([top, V(.345, y*.05, .805), V(.350, y*.15, .845), V(.320, y*.225, .835), V(.265, y*.240, .800), V(.195, y*.240, .775)], 40) for y in (1, -1)]
    add('bars', [tube(h, .0088, 14) for h in hb]+[tube([HEAD_T-STEER*.01, top+STEER*.004], .013, 16)]+[tube([HEAD_T-STEER*.005, HEAD_T+STEER*.012], .021, 20)], 'chrome', front)
    add('grips', [tube([h[-1]+(h[-14]-h[-1])*k for k in np.linspace(-.05, 1, 150)], (.0138+.0008*np.sin(np.linspace(0, 1, 150)*2*np.pi*17))*np.sqrt(np.clip(1-(np.abs(np.linspace(-1, 1, 150))-.955)/.045*(np.abs(np.linspace(-1, 1, 150)) > .955)*.86, 0, 1)), 36) for h in hb], 'leather', front)
    add('lever', [tube(catmull([V(.330, y*.205, .838), V(.335, y*.235, .815), V(.300, y*.250, .785), V(.240, y*.250, .757)], 14), .0032, 8) for y in (1, -1)], 'chrome', front)
    # seat
    n, k = 26, 17; u = np.linspace(0, 1, n)[:, None]; y = np.linspace(-1, 1, k)[None]; wd = .105*(1-smooth(u, .15, .75))+.020+.010*np.sin(u*np.pi); X = -.355+.265*u; Z = .655+.012*(1-u)**2-.040*np.abs(y)**3*(1-.3*u)-.010*np.sin(u*np.pi)+.012*smooth(u, .8, 1)
    v = np.stack([np.broadcast_to(X, (n, k)), wd*y, Z+0*y], -1).reshape(-1, 3); o = add('saddle', [(v, [tuple(q) for q in grid_faces(n, k)])], 'leather', root); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .016; m.offset = -1; subsurf(o, 1)
    sprs = []
    for yy in (1, -1):
        t = np.linspace(0, 1, 90); sprs.append(tube(np.stack([-.315+.017*np.cos(t*2*np.pi*5), yy*.055+.017*np.sin(t*2*np.pi*5), .585+.055*t], 1), .0030, 6))
    add('springs', sprs+[tube([s1-V(0, 0, .02), V(-.172, 0, .655)], .0105, 14), tube([V(-.315, .06, .585), V(-.17, .012, .605)], .004, 8), tube([V(-.315, -.06, .585), V(-.17, -.012, .605)], .004, 8), tube([V(-.17, .012, .64), V(-.10, 0, .652)], .004, 8)], 'chrome', root)
    # drivetrain
    crank = empty('crank', root); crank.location = BBc; t = np.linspace(0, 2*np.pi, 73)[:-1]; rr = .056+.0035*np.sign(np.sin(t*18)); ring = []
    for yy in (-.030, -.034): ring.append(np.stack([rr*np.cos(t), np.full(72, yy), rr*np.sin(t)], 1))
    v = np.vstack(ring+[np.stack([.040*np.cos(t), np.full(72, yy), .040*np.sin(t)], 1) for yy in (-.030, -.034)]); f = []
    for i in range(72): j = (i+1) % 72; f += [(i, j, 72+j, 72+i), (i, 144+i, 144+j, j), (72+i, 72+j, 216+j, 216+i), (144+i, 216+i, 216+j, 144+j)]
    add('chainring', [(v, f)]+[tube([V(0, -.032, 0), V(.043*np.cos(a), -.032, .043*np.sin(a))], .0042, 8) for a in np.linspace(0, 2*np.pi, 6)[:-1]], 'chrome', crank, 0, False)
    add('arms', [tube([V(0, -.040, 0), V(CR, -.048, 0)], .0085, 12), tube([V(0, .040, 0), V(-CR, .048, 0)], .0085, 12), tube([V(0, -.046, 0), V(0, .046, 0)], .010, 14), tube([V(CR, -.045, 0), V(CR, -.165, 0)], .0045, 8), tube([V(-CR, .045, 0), V(-CR, .165, 0)], .0045, 8)], 'chrome', crank)
    ped = []
    for s, y in ((1, -.115), (-1, .115)):
        p = empty(f'pedal{s}', crank); p.location = (s*CR, y, 0); add(f'ped{s}', [box(V(dx, 0, 0), (.022, .088, .017)) for dx in (-.026, .026)]+[box(V(0, dy, 0), (.066, .006, .012)) for dy in (-.043, .043)], 'rubber', p, .003); ped.append(p)
    rc = .024; d = RW-BBc; ang = math.atan2(d[2], d[0]); L = np.hypot(d[0], d[2]); al = math.asin((.058-rc)/L); pts = []
    for a in np.linspace(ang-np.pi/2-al, ang-np.pi*1.5+al, 26)[::1]: pts.append(BBc+V(.058*math.cos(a), -.032, .058*math.sin(a)))
    up = [];
    for a in np.linspace(ang+np.pi/2+al, ang-np.pi/2-al, 16): up.append(RW+V(rc*math.cos(a), -.032, rc*math.sin(a)))
    path = np.array(pts+up+[pts[0]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]); N = int(s[-1]/.0098); lk = []
    chain = empty('chainroot', root); link_v, link_f = merge([box(V(0, .0022, 0), (.0100, .0012, .0056)), box(V(0, -.0022, 0), (.0100, .0012, .0056)), tube([V(0, -.003, 0), V(0, .003, 0)], .0026, 8)]); chain['path'] = path.ravel().tolist(); chain['N'] = N
    me = mesh_obj('chain', np.tile(link_v, (N, 1)), [tuple(i+j*len(link_v) for i in q) for j in range(N) for q in link_f], M['chrome'], False); me.parent = root
    add('cog', [tube([RW+V(0, -.036, 0), RW+V(0, -.029, 0)], .024, 24)], 'chrome', root)
    # basket
    bk = []; bx, bz = .505, .690
    def bring(h, k): a = np.linspace(0, 2*np.pi, 61); s = 1+.24*h; ex = lambda c: np.sign(c)*np.abs(c)**.55; return np.stack([bx+ex(np.cos(a))*.074*s+.016*h, ex(np.sin(a))*.108*s, np.full(61, bz+.122*h)+.0*a], 1)
    for j, h in enumerate(np.linspace(0, 1, 15)):
        P = bring(h, j); w = np.arange(61); c = np.array([bx+.018*h, 0, 0]); o_ = nrm((P-c)*V(1, 1, 0)); bk.append(tube(P+o_*(.0040*np.cos(w*np.pi+j*np.pi))[:, None], .0045 if j < 14 else .0085, 7, cap=False))
    for i in range(0, 60, 1):
        bk.append(tube([bring(h, 0)[i] for h in np.linspace(0, 1, 6)], .0026, 5))
    for i in range(-5, 6): bk.append(tube([V(bx-.071, i*.019, bz+.002+.002*(i % 2)), V(bx+.071, i*.019, bz+.002+.002*(i % 2))], .0042, 6))
    for i in range(-3, 4): bk.append(tube([V(bx+i*.020, -.10, bz), V(bx+i*.020, .10, bz)], .0042, 6))
    add('basket', bk, 'wicker', front); add('straps', [box(V(.408, y, .800), (.030, .016, .004), Ry(.5)) for y in (.05, -.05)]+[box(V(.424, y, .765), (.005, .016, .060)) for y in (.05, -.05)], 'leather', front, .001); add('bkstay', [tube([FW+V(0, y*.050, 0), V(.52, y*.085, bz)], .0032, 8) for y in (1, -1)], 'chrome', front)
    # lamp
    lp = V(.545, 0, .640); a = np.linspace(0, 1, 14); prof = np.stack([-.045+.065*a, .008+.029*np.sin(a*np.pi*.5)**.8], 1); t = np.linspace(0, 2*np.pi, 28, endpoint=False)
    v = np.stack([np.broadcast_to(prof[:, :1], (14, 28)), prof[:, 1:]*np.cos(t)[None], prof[:, 1:]*np.sin(t)[None]], -1).reshape(-1, 3)+lp; add('lamp', [(v, [tuple(q) for q in grid_faces(14, 28, True)])]+[tube([V(.43, 0, .54), lp-V(.035, 0, 0)], .005, 8)], 'chrome', front)
    r = np.linspace(0, .036, 6); v = np.stack([np.broadcast_to((.020+.006*(1-(r/.036)**2))[:, None], (6, 28)), r[:, None]*np.cos(t)[None], r[:, None]*np.sin(t)[None]], -1).reshape(-1, 3)+lp; o = add('lens', [(v, [tuple(q) for q in grid_faces(6, 28, True)])], 'lens', front)
    bell = empty('bellroot', front); bell.location = BELL
    return dict(root=root, turn=sp, front=front, crank=crank, ped=ped, chain=me, chain_v=link_v, chain_path=path, chain_N=N, bell=bell, M=M, lamp_pos=lp)
def chain_verts(b, phase):
    P = b['chain_path']; N = b['chain_N']; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); q = ((np.arange(N)+phase) % N)/N*s[-1]
    c = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1); e = s[-1]*.002; t = nrm(np.stack([np.interp((q+e) % s[-1], s, P[:, i])-np.interp((q-e) % s[-1], s, P[:, i]) for i in range(3)], 1)); lv = b['chain_v']; n = np.cross(t, V(0, 1, 0))
    return (c[:, None]+lv[None, :, :1]*t[:, None]+lv[None, :, 1:2]*V(0, 1, 0)+lv[None, :, 2:3]*n[:, None]).reshape(-1, 3)
