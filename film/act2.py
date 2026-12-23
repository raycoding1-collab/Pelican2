"""ACT TWO: the world. Coast, forest, desert, city, mountain, and the night on the salt flats."""
from shots import *
import shots as S
import coast, forest, desert, city, mountain, salt, bike as bk
shot = S.shot
def rel(M, p): return rig.xf(M, np.asarray(p, float)[None])[0]
def cruise(v, a=0., s0=0.): return lambda f: s0+v*f/24.+.5*a*(f/24.)**2

# ------------------------------------------------------------------ coast
def coast_ride(c, v=6.2, s0=0., **k): return Ride(cruise(v, 0, s0), coast.road, gear=3.4, lean=lambda f: -.10*math.sin(coast.road(s0+v*f/24.)[1]*2.2), **k)
@shot('coast')
def S11(c):
    """The world opens up."""
    R = coast_ride(c, 7., 26.); W = coast.build(c.fr, -30, 330, gx=(8, 150), grass=90000, sd=V(.80, -.56, .15)); c.fog = W['fog']
    def fn(f):
        q, cr, M = R.state(f); p = R.body(f, cr, .8); face(p, f, (30,), **EMO['joy']); return dict(pose=p, wind=-M[:3, 0]*7.5+V(0, .8, .5), crab=dict(out=1.), **q)
    c.actor(fn); B = lambda f: coast.road(R.s(f))[0]; k = lambda f: float(smooth(f, 1, 75))
    Cam(27).bake(c.fr, lambda f: B(lerp(f, 40, .30))+lerp(V(-6.4, -1.5, 1.15), V(-15.5, -7.5, 9.5), k(f)), lambda f: B(f)+lerp(V(9, -1.2, .9), V(34, -9.5, -4.5), k(f)), roll=lambda f: lerp(-2., 1., k(f)), shake=.5)
@shot('coast')
def S12(c):
    """Look: no wings."""
    R = coast_ride(c, 6.4, 40.); W = coast.build(c.fr, 0, 150, gx=(30, 80), grass=60000, sd=V(.34, -.93, .135)); c.fog = W['fog']
    def fn(f):
        q, cr, M = R.state(f); o = float(smooth(f, 14, 26)*(1-smooth(f, 52, 60))); p = R.body(f, cr, 1.-.6*o, -7*o); face(p, f, (9,), **emo(f, [(1, 'neutral'), (12, 'joy')], 8))
        fl = .5+.5*math.sin(f*.33); p['wingL'] = p['wingR'] = [('grip', 1-o+1e-3), ('spread', o), ('up', o*.35*fl)] if o > 0 else 'grip'; p['flap'] = .4*math.cos(f*.33)*o; p['head'] = p['head']+V(-.02*o, 0, .035*o); p['hpitch'] = lerp(-8, 14, o); p['jaw'] = 9*o; p['lidL'] = p['lidR'] = lerp(p['lidL'], .78, float(smooth(f, 26, 34)*(1-smooth(f, 46, 52)))); return dict(pose=p, wind=-M[:3, 0]*7.+V(0, .6, .7), crab=dict(out=1., claw=.9*o, look=.2, ph=f*.5), **q)
    c.actor(fn); st = lambda f: R.state(f)[0]['root']
    follow(st, c.fr, V(2.2, 2.6, 2.1), 120, (1., .80, .58), V(.05, 0, 1.1), 1.8); Cam(36, 3.5).bake(c.fr, lambda f: rel(st(f), V(1.05, 3.35, .90)), lambda f: rel(st(f), V(.16, 0, 1.03)), shake=.9, sfreq=.09, focus=lambda f: rel(st(f), V(.05, .1, 1.3))); clear_view(c.n, 'grass', 2.4, .52)
@shot('coast')
def S13(c):
    R = coast_ride(c, 6.4, 60.); W = coast.build(c.fr, 20, 140, gx=(45, 90), grass=60000); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.2); return dict(pose=p, wind=-M[:3, 0]*7., **q)
    c.actor(fn); st = lambda f: R.state(f)[0]['root']; Cam(42, 3.2).bake(c.fr, lambda f: rel(st(f), V(.62, -1.18, .24)), lambda f: rel(st(f), V(-.03, -.05, .33)), shake=1.3, sfreq=.14, focus=lambda f: rel(st(f), V(.03, -.12, .28))); clear_view(c.n, 'grass', 1.0, .52)
@shot('coast')
def F1(c):
    R = coast_ride(c, 9., 84.); W = coast.build(c.fr, 40, 170, gx=(80, 120), grass=60000); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.3, 14.); face(p, f, (), **EMO['fierce']); return dict(pose=p, wind=-M[:3, 0]*10., crab=dict(out=.8), **q)
    c.actor(fn); st = lambda f: R.state(f)[0]['root']; Cam(24, 4.).bake(c.fr, lambda f: rel(st(f), V(1.95, -.85, .42)), lambda f: rel(st(f), V(0, 0, .98)), roll=7, shake=1.8, sfreq=.2, focus=lambda f: rel(st(f), V(.1, 0, 1.2)))

# ------------------------------------------------------------------ forest
@shot('forest')
def S14(c):
    R = Ride(cruise(6.6, 0, 27.), lambda s: (lambda q: (q[0], q[1]+math.pi, 0.))(forest.path(46.-s)), gear=3., lean=lambda f: .05*math.sin(f*.12)); st = lambda f: R.state(f)[0]['root']
    W = forest.build(c.fr, -20, 62, wake=lambda f: st(f)[:3, 3], falling=950); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, .9); face(p, f, (24,), **EMO['awe']); p['hyaw'] = 16*math.sin(f*.07); p['hpitch'] = -2; return dict(pose=p, wind=-M[:3, 0]*6., crab=dict(out=1., look=math.sin(f*.09), ph=f*.3), **q)
    c.actor(fn); E = st(60)[:3, 3]; S0 = st(1)[:3, 3]; d = nrm(E-S0); sx = V(-d[1], d[0], 0); Cam(35, 3.2).bake(c.fr, moving(E-d*.6+sx*1.75+V(0, 0, .46), E+d*.3+sx*1.95+V(0, 0, .62), 60, 'lin'), lambda f: lerp(st(20)[:3, 3], st(f)[:3, 3], .84)+V(0, 0, lerp(1.0, 1.16, float(smooth(f, 30, 55)))), shake=.5, focus=lambda f: st(f)[:3, 3]+V(0, 0, 1.2))
@shot('forest')
def S15(c):
    """A leaf to the face."""
    hit, off = 17, 47; R = Ride(cruise(5.2, 0, 4.), lambda s: (lambda q: (q[0], q[1]+math.pi, 0.))(forest.path(44.-s)), gear=2.8); st = lambda f: R.state(f)[0]['root']; W = forest.build(c.fr, -10, 58, falling=900); c.fog = W['fog']
    def pose(f):
        q, cr, M = R.state(f); p = R.body(f, cr, .9); face(p, f, (hit+1,), **emo(f, [(1, 'joy'), (hit, 'shock'), (hit+12, 'tired'), (off-9, 'strain'), (off, 'joy')], 4)); k = float(smooth(f, hit, hit+2)*(1-smooth(f, hit+2, hit+9))); sh = float(smooth(f, off-11, off-7)*(1-smooth(f, off+1, off+6)))
        p['head'] = p['head']+V(-.05*k, 0, .02*k); p['hpitch'] = -11+7*k+(-6*float(smooth(f, hit+10, hit+18)*(1-smooth(f, off-10, off-6)))); p['hroll'] = 24*sh*math.sin((f-off+11)*1.35); p['hyaw'] = 13*sh*math.sin((f-off+11)*1.35+.8)-7; p['crest'] = p['crest']+.7*sh*math.sin(f*1.3); p['pouchsw'] = 1.1*sh*math.sin((f-off+11)*1.35-1.); p['gpitch'] = -8.; return p, M, q
    def fn(f): p, M, q = pose(f); return dict(pose=p, wind=-M[:3, 0]*5.5+V(0, .5, 0), crab=dict(out=1., look=float(-1.5*smooth(f, hit+6, hit+12)), ph=f*.3), **q)
    c.actor(fn); rng = np.random.default_rng(3)
    def leaf(f):
        p, M, _ = pose(f); Rh, hp = Pelican.head_frame(None, p); face_p = hp+Rh@V(.066, -.060, .040); L = Rh@np.stack([nrm(V(-.25, .30, .9)), nrm(V(.55, .8, -.2)), nrm(V(.80, -.55, .30))], 1)
        if f < hit: t = (hit-f)/24.; w = rel(M, face_p)+M[:3, 0]*4.2*t+V(0, 0, .25*t+.10*math.sin(t*14))+M[:3, 1]*.14*math.sin(t*11); return w[None], (M[:3, :3]@L@Rx(t*13)@Ry(t*7))[None], np.array([.165])
        if f <= off: return rel(M, face_p)[None], (M[:3, :3]@L)[None], np.array([.165])
        t = (f-off)/24.; M0 = pose(off)[1]; p0 = Pelican.head_frame(None, pose(off)[0]); w = rel(M0, p0[1]+p0[0]@V(.066, -.060, .040))+M0[:3, 0]*1.2*t-M0[:3, 1]*2.*t+V(0, 0, 1.4*t-1.8*t*t); return w[None], (M0[:3, :3]@L@Rx(t*15))[None], np.array([.165])
    lv = forest.LEAF[0]-V(.5, 0, 0); lv = lv+V(0, 0, -1.)*(.55*(lv[:, :1]**2+lv[:, 1:2]**2)); particles('faceleaf', c.fr, leaf, lv, forest.LEAF[1], W['leaf']); follow(st, c.fr, V(1.5, 1.6, 1.9), 34, (1., .74, .46), V(.1, 0, 1.4), .8); follow(st, c.fr, V(-1.2, -1.3, 2.1), 42, (1., .70, .38), V(0, 0, 1.4), .7); Cam(62, 2.6).bake(c.fr, lambda f: rel(st(f), V(1.95, -.62, 1.42)), lambda f: rel(st(f), V(.12, .02, 1.33)), shake=.9, sfreq=.09, focus=lambda f: rel(st(f), V(.12, -.03, 1.41)))

# ------------------------------------------------------------------ desert
@shot('desert')
def S16(c):
    R = Ride(cruise(6., 0, 18.), desert.path, gear=3.2); W = desert.build(c.fr, dust=lambda f: V(R.s(f)-.5, -.8, .10), xr=(-20, 120)); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1., 4.); face(p, f, (), **EMO['tired']); return dict(pose=p, wind=V(-5.5, 1.2, 0), crab=dict(out=1.), **q)
    c.actor(fn, detail=.6); Cam(32).bake(c.fr, moving(V(9.0, -9.5, .72), V(8.2, -11.2, 2.0), 75), lambda f: V(56, 7.5, lerp(6.4, 7.4, smooth(f, 1, 75))), shake=.2)
@shot('desert')
def S17(c):
    """Real pelicans cool down by fluttering the pouch. The crab copes in its own way."""
    R = Ride(cruise(2.6, 0, 30.), desert.path, gear=2.2, wob_amp=.10); W = desert.build(c.fr, xr=(10, 90)); c.fog = W['fog']; st = lambda f: R.state(f)[0]['root']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.3, 10., 1.5); face(p, f, (13, 34), **EMO['tired']); p['jaw'] = 13+3.5*math.sin(f*2.2); p['pouch'] = .52+.10*math.sin(f*2.2+1.); p['pouchsw'] = .5*math.sin(f*2.2); p['hpitch'] = -20+4*math.sin(f*.2); p['hroll'] = 7*math.sin(f*.13); p['head'] = p['head']+V(.03, 0, -.05); p['lidL'], p['lidR'] = max(p['lidL'], .50), max(p['lidR'], .62); p['tiltL'] = p['tiltR'] = 30.; p['btiltL'] = p['btiltR'] = 34.; p['browL'] = p['browR'] = .9; return dict(pose=p, wind=V(-1.6, .5, -.2), crab=dict(out=1., look=-.9, claw=.55+.45*math.sin(f*.9), ph=0., pitch=.4), **q)
    c.actor(fn); Cam(55, 3.2).bake(c.fr, lambda f: rel(st(f), V(2.10, 1.40, 1.14)), lambda f: rel(st(f), V(.20, .04, 1.19)), shake=.8, focus=lambda f: rel(st(f), V(.14, .04, 1.30)))
@shot('desert')
def F2(c):
    R = Ride(cruise(9., 0, 40.), desert.path, gear=3.4); W = desert.build(c.fr, dust=lambda f: V(R.s(f)-.5, -.8, .10), xr=(20, 110)); c.fog = W['fog']; st = lambda f: R.state(f)[0]['root']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.3, 16.); face(p, f, (), **EMO['fierce']); return dict(pose=p, wind=V(-7.5, 5.2, -2.6), crab=dict(out=.8), **q)
    c.actor(fn, rolling=True); Cam(20, 5.).bake(c.fr, lambda f: rel(st(f), V(-1.50, -1.62, .36)), lambda f: rel(st(f), V(1.0, .25, 1.24)), roll=6, shake=1.8, sfreq=.2, focus=lambda f: rel(st(f), V(-.2, 0, .8))); clear_view(c.n, 'sage', 1.5, .42)

# ------------------------------------------------------------------ city
def headlamp(c, st, fr, e=60, spread=38, beam=True, col=(1., .74, .42), length=6.5, k=.30):
    c.A.bike['M']['lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 26.; l = bpy.data.lights.new('hl', 'SPOT'); l.energy = e*6; l.color = col; l.spot_size = D(spread*1.6); l.spot_blend = .8; l.shadow_soft_size = .02; o = link(bpy.data.objects.new('hl', l)); o.parent = c.A.bike['front']; o.location = tuple(c.A.bike['lamp_pos']+V(.045, 0, 0)); o.rotation_euler = mathutils.Vector((1, 0, -.12)).to_track_quat('-Z', 'Y').to_euler()
    if beam: b = cone_beam('hlc', length, .03, length*math.tan(D(spread*.42)), cone_mat('hlb', col, k, 2.2), c.A.bike['front']); b.location = o.location; b.rotation_euler = (0, .10, 0)
@shot('city')
def S18(c):
    R = Ride(cruise(4.0, 0, 27.6), lambda s: (V(46.-s, .10, .012), math.pi, 0.), gear=2.6); st = lambda f: R.state(f)[0]['root']; W = city.build(c.fr, -14, 62, rain=11000, rc=V(5.5, 0, 2.6)); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, .7); face(p, f, (40,), **EMO['awe']); p['hyaw'] = 26*math.sin(f*.055-.6); p['hpitch'] = 5; return dict(pose=p, wind=V(3., .4, -.6), crab=dict(out=1., look=1.2*math.sin(f*.08)), **q)
    c.actor(fn); headlamp(c, st, c.fr, 34, k=.12); follow(st, c.fr, V(.9, 1.9, 2.0), 95, (1., .28, .62), V(.1, 0, 1.0), .8); follow(st, c.fr, V(1.6, -2.0, 1.6), 60, (.35, .80, 1.), V(.1, 0, 1.0), .8); follow(st, c.fr, V(-1.8, .3, 2.6), 90, (1., .72, .50), V(0, 0, 1.1), .6); Cam(36, 2.8).bake(c.fr, moving(V(1.0, -1.05, .20), V(1.9, -.95, .24), 75, 'lin'), lambda f: V(22, .20, lerp(2.5, 2.75, smooth(f, 1, 75))), shake=.25, focus=lambda f: st(f)[:3, 3]+V(0, 0, 1.))
@shot('city')
def S19(c):
    """He has never seen anything so beautiful. It is a fish shop."""
    X = 14.; W = city.build(c.fr, -6, 40, rain=8000, rc=V(X+.6, 1.2, 2.0)); c.fog = W['fog']; R = Ride(lambda f: X-.9+.9*float(smooth(f, -20, 26)), lambda s: (V(s, .7, .012), 0., 0.), gear=2.6)
    P0 = V(X+.30, .7, 1.46); C0 = P0+V(1.86, 1.60, .27); dv = nrm(P0-C0); rt = nrm(np.cross(dv, V(0, 0, 1))); F = C0+dv*1.30-rt*.265+V(0, 0, .012)
    def pose(f):
        q, cr, M = R.state(f); p = R.body(f, 1.2+.9*float(smooth(f, -20, 26)), .3); face(p, f, (6, 40), **emo(f, [(1, 'neutral'), (11, 'awe')], 9)); a = float(smooth(f, 7, 24)); p['hyaw'] = lerp(-14, 22, a); p['hpitch'] = lerp(-10, 9, a); p['hroll'] = lerp(0, -9, a)+4*float(smooth(f, 30, 44)); p['gyaw'] = 8*a; p['gpitch'] = 8*a; g = math.exp(-((f-45)/4.5)**2); p['pouch'] = .40+.42*g; p['jaw'] = 5*a+5*g; p['head'] = p['head']+V(.02*a, .02*a, .035*a-.03*g); p['crest'] = lerp(.25, .9, a); p['footL'] = None; return p, M, q
    def fn(f): p, M, q = pose(f); q = dict(q); q['crank'] = p['crank']; return dict(pose=p, wind=V(-.8, .5, -.8), crab=dict(out=1., look=.5*float(smooth(f, 14, 24)), pitch=.6*float(smooth(f, 14, 24)), claw=.9*float(smooth(f, 24, 32))), **q)
    c.actor(fn); city.hanging_fish(F, C0-F, .70); lamp(tuple(F+V(0, 0, .02)+nrm(P0-F)*.12), 13, (1., .20, .40), .22); lamp(tuple(F+nrm(P0-F)*.12+rt*.12-V(0, 0, .12)), 7, (1., .62, .22), .15); lamp(tuple(P0+V(.5, -1.7, .7)), 30, (.20, .72, 1.), .5); lamp(tuple(P0+V(-1.6, .6, 1.2)), 45, (.70, .45, 1.), .5)
    Cam(46, 3.2).bake(c.fr, lambda f: C0+V(-.10, -.085, 0)*float(smooth(f, 1, 60)), lambda f: C0+dv*2.4-rt*.15-V(0, 0, .02), shake=.4, focus=lambda f: lerp(F, head_pt(*pose(f)[:2], loc=(.05, .03, .016)), float(smooth(f, 2, 14))))
@shot('city')
def F3(c):
    R = Ride(cruise(8.5, 0, 8.), city.path, gear=3.2, lean=lambda f: .22); st = lambda f: R.state(f)[0]['root']; W = city.build(c.fr, -8, 60, rain=9000, rc=V(14, 0, 2.6)); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.2, 14.); face(p, f, (), **EMO['fierce']); return dict(pose=p, wind=V(-8., .5, 0), crab=dict(out=.8), **q)
    c.actor(fn); headlamp(c, st, c.fr, 34, k=.12); spray(c, lambda f: rel(st(f), V(.44, 0, .02)), 5200, 5.2); follow(st, c.fr, V(1.4, -1.8, 1.8), 60, (.40, .80, 1.), V(.1, 0, 1.0), .8); Cam(25, 3.5).bake(c.fr, lambda f: rel(st(f), V(1.95, -1.50, .22)), lambda f: rel(st(f), V(.12, .10, .90)), roll=-5, shake=1.6, sfreq=.2, focus=lambda f: rel(st(f), V(.3, 0, .5)))
def spray(c, at, n=4000, v=4., seed=4, col=(.75, .80, .90), z=.01):
    rng = np.random.default_rng(seed); bt = rng.uniform(-14, c.n+2, n); sd = rng.choice([-1, 1], n); v0 = np.stack([rng.uniform(1., 5.5, n), sd*rng.uniform(.5, 1., n)*v*.62*rng.random(n)**.6, rng.uniform(.1, .62, n)*v*rng.random(n)**.5], 1); P0 = np.array([at(x) for x in bt]); sz = .0016+.0058*rng.random(n)**3
    def fn(f): t = np.maximum(0, (f-bt)/24.); P = P0+v0*t[:, None]-V(0, 0, 4.9)*(t*t)[:, None]; return P, None, sz*((t > 0) & (P[:, 2] > z))
    return particles('spray', c.fr, fn, OCTA[0], OCTA[1], material('spraym', None, Base_Color=col, Roughness=.05, Specular_IOR_Level=1., Emission_Color=(*col, 1), Emission_Strength=.03))

# ------------------------------------------------------------------ mountain
@shot('snow')
def S21(c):
    R = Ride(cruise(1.25, 0, 8.), mountain.road, gear=1.7, wob_amp=.12); st = lambda f: R.state(f)[0]['root']; W = mountain.pass_world(c.fr); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 2.1, 20., 1.7); face(p, f, (22, 46), **EMO['strain']); p['tiltL'] = p['tiltR'] = -18; p['btiltL'] = p['btiltR'] = -20; p['ruffle'] = .35+.12*math.sin(f*1.3); p['hpitch'] = -14+3*math.sin(cr*2); p['hroll'] = 5*math.sin(f*.23); p['head'] = p['head']+V(0, 0, -.03); return dict(pose=p, wind=V(-13., 4.5, .6), crab=dict(out=.30, blink=.8, ph=f*.9), **q)
    c.actor(fn); headlamp(c, st, c.fr, 46, 44, k=.20, length=5.); b = c.A.bike; m = [x for x in bpy.data.materials if x.name == 'snowrock'][0]; bikesnow(c, m, .6)
    follow(st, c.fr, V(1.9, -1.9, 1.9), 60, (.74, .86, 1.), V(.1, 0, 1.1), .9); follow(st, c.fr, V(-1.6, 1.5, 2.), 60, (.62, .78, 1.), V(0, 0, 1.1), .9); Cam(40, 3.).bake(c.fr, lambda f: rel(st(f), V(2.55, -.95, .62)), lambda f: rel(st(f), V(.14, 0, 1.02)), shake=1.0, sfreq=.10, focus=lambda f: rel(st(f), V(.24, 0, 1.15))); ct = lambda f: rel(st(f), V(.9, 0, 1.))
    snowfall(c.fr, ct, (4.6, 3.6, 3.), 5200, (-9.5, 3.6, -1.3), (.0022, .0065), .35, emit=.10); snowfall(c.fr, lambda f: ct(f)-V(5, 0, 0), (12, 10, 7), 9000, (-9.5, 3.6, -1.3), (.005, .012), .4, 6, emit=.10)
@shot('snow')
def S22(c):
    R = Ride(cruise(3.4, 0, 60.), mountain.ridge_path, gear=2.); st = lambda f: R.state(f)[0]['root']; W = mountain.ridge_world(c.fr); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.2, 6.); face(p, f, (), **EMO['fierce']); return dict(pose=p, wind=V(-3., -7., .8), crab=dict(out=1.), **q)
    c.actor(fn, detail=.6); headlamp(c, st, c.fr, 60, 40, k=.5, length=7.); desert.puffs(c.fr, lambda f: st(f)[:3, 3]+V(-.4, .2, .1), (1., .72, .58), 200, 6, .13, 1.7, .3, (-40, 76), .30, .55); T = lambda f: lerp(st(38)[:3, 3], st(f)[:3, 3], .5)
    k = lambda f: float(smooth(f, 1, 75)); Cam(32).bake(c.fr, lambda f: T(f)+lerp(V(-13., -8.5, -2.6), V(-15.5, -10., -1.2), k(f)), lambda f: T(f)+lerp(V(5.5, 2.4, 2.6), V(6.5, 3.2, 3.1), k(f)), roll=1.5, shake=.35); snowfall(c.fr, lambda f: T(f)+V(-4, -3, 1), (18, 16, 9), 5000, (-3., -6., -.5), (.005, .012), .4, 8, emit=.05)
@shot('snow')
def F4(c):
    R = Ride(cruise(9., 0, 30.), lambda s: (lambda q: (q[0], q[1], q[2]))(mountain.road(s)), gear=3.); st = lambda f: R.state(f)[0]['root']; W = mountain.pass_world(c.fr); c.fog = dict(W['fog'], density=.026); follow(st, c.fr, V(1.9, 1.9, 1.9), 60, (.74, .86, 1.), V(.1, 0, 1.1), .9)
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.6, 20.); face(p, f, (), **EMO['fierce']); return dict(pose=p, wind=V(-12., 3., .6), crab=dict(out=.6), **q)
    c.actor(fn); headlamp(c, st, c.fr, 60, 44, k=.16, length=4.5); m = [x for x in bpy.data.materials if x.name == 'snowrock'][0]; spray(c, lambda f: rel(st(f), V(.45, 0, .03)), 5200, 4.5, 6, (.9, .94, 1.), -99); Cam(24, 4.).bake(c.fr, lambda f: rel(st(f), V(2.15, 1.05, .34)), lambda f: rel(st(f), V(.0, 0, 1.0)), roll=6, shake=1.8, sfreq=.2, focus=lambda f: rel(st(f), V(.2, 0, .9))); snowfall(c.fr, lambda f: rel(st(f), V(.9, 0, 1.)), (5, 4, 3.4), 4200, (-9., 3., -1.3), (.0025, .007), .35, emit=.10)

# ------------------------------------------------------------------ salt flats
@shot('salt')
def S23(c):
    """Sky above, sky below."""
    R = Ride(cruise(2.6), salt.path, gear=2.4); st = lambda f: R.state(f)[0]['root']; W = salt.build(c.fr, wake=lambda f: R.s(f)); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, .45); face(p, f, (60,), **EMO['awe']); p['hpitch'] = lerp(-6, 14, float(smooth(f, 40, 90))); p['hyaw'] = 14*float(smooth(f, 50, 100)); return dict(pose=p, wind=V(-2.4, .3, .1), crab=dict(out=1., look=.4), **q)
    c.actor(fn); headlamp(c, st, c.fr, 14, 40, k=.10, length=5.); mid = R.s(74); Cam(24).bake(c.fr, lambda f: V(lerp(R.s(f), mid, .55)-1.6, -9.2+.6*float(smooth(f, 1, 135)), .30), lambda f: V(lerp(R.s(f), mid, .55)+3.0, 6., lerp(1.15, 1.75, float(smooth(f, 1, 135)))), shake=.12)
    keyarea(V(mid-3, -5, 4), 20, (.50, .66, 1.), V(mid, 0, .8), 3.)
@shot('salt')
def S24(c):
    """The stars arrange themselves. He sees them. They could be anyone. They are his."""
    d = V(.86, .50, .40); W = salt.build(c.fr, vdir=d, mwn=(.62, -.70, .22), vshow=lambda f, line: float(smooth(f, 34, 62)) if not line else float(smooth(f, 52, 78))); c.fog = W['fog']; at = V(0, 0, 0); M0 = np.eye(4); M0[:3, :3] = Rz(.30)@Rx(-.05)
    def pose(f):
        p = dict(DEF); b = math.sin(f*.16); p['crank'] = .9; p['breath'] = b; p['footR'] = (V(.12, -.30, .004), 0, -8); face(p, f, (18, 70), **emo(f, [(1, 'neutral'), (40, 'awe'), (84, 'sad')], 22)); a = float(smooth(f, 14, 50)); p.update(pitch=50, hip=HIP+V(0, -.012, .001*b), head=V(.085, 0, 1.39+.012*a+.002*b), hyaw=lerp(-14, 2, a), hpitch=lerp(-14, 24, a), gpitch=lerp(0, 14, a), hroll=lerp(0, -5, float(smooth(f, 70, 95))), wingR=[('grip', 1.001-float(smooth(f, 66, 88))), ('chest', float(smooth(f, 66, 88)))]); p['smile'] = lerp(p['smile'], .5, float(smooth(f, 80, 100))); return p
    def fn(f): return dict(pose=pose(f), root=M0, bike=M0, crank=.9, wheel=0., wind=V(-.7, .4, 0), steer=.12, crab=dict(out=1., look=float(lerp(-.5, .1, smooth(f, 26, 40))), pitch=float(.75*smooth(f, 26, 40)), blink=blink(f, (58,))))
    c.actor(fn); Cam(36, 2.8).bake(c.fr, moving(V(-1.05, -1.62, .74), V(-.88, -1.46, .80), 105), lambda f: V(1.75, 1.05, lerp(1.80, 1.98, float(smooth(f, 1, 105)))), shake=.25, focus=lambda f: V(.1, 0, 1.35)); keyarea(V(1.9, -1.2, 1.9), 13, (.55, .72, 1.), V(0, 0, 1.2), .8); keyarea(V(-.6, 1.8, 1.3), 7, (1., .60, .40), V(0, 0, 1.2), .8)
