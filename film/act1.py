"""ACT ONE: the harbour. He is left behind, tries, fails, and finds the bike."""
from shots import *
import shots as S
import harbor, bike as bk
shot = S.shot

POST = V(13.86, -1.56, .80)
def on_post(f):
    p, M = stand(f, POST, 0.); p['footL'] = (V(-.01, .058, .004), 0, 14); p['footR'] = (V(-.01, -.058, .004), 0, -14); return p, M

@shot('dawn')
def S01(c):
    H = harbor.build('dawn', c.fr); c.fog = H['fog']
    def fn(f):
        p, M = on_post(f); face(p, f, **EMO['sad']); p['hyaw'] = lerp(-14, 6, smooth(f, 20, 110)); p['hpitch'] = lerp(26, 8, smooth(f, 30, 115))
        p['head'] = p['head']+V(-.03, 0, .03); return dict(pose=p, root=M, wind=V(-2.6, .5, .1))
    c.actor(fn, bike=False)
    flock(c.fr, lambda f: V(6+f*.46, 6.2+f*.05, 6.4+f*.012), 13, 1.35, 1.75, 30, heading=.05)
    Cam(30).bake(c.fr, moving(V(1.6, 7.2, -.55), V(3.0, 6.6, -.35), 120, 'lin'), lambda f: V(19.5, .8, 2.35), shake=.25)

@shot('dawn')
def S02(c):
    H = harbor.build('dawn', c.fr); c.fog = H['fog']
    def fn(f):
        p, M = on_post(f); face(p, f, (30,), **EMO['sad']); a = smooth(f, 12, 80); p['hyaw'] = lerp(10, 15, a); p['hpitch'] = lerp(22, 3, a)
        p['head'] = p['head']+V(.02, 0, lerp(.05, -.02, smooth(f, 45, 88))); return dict(pose=p, root=M, wind=V(-3.2, .9-wob(f, 1.5, .06), .2))
    c.actor(fn, bike=False)
    flock(c.fr, lambda f: V(34+f*.50, 9.5+f*.10, 7.2+f*.030), 13, 1.35, 1.75, 30, heading=.10)
    Cam(48, 3.2).bake(c.fr, moving(V(11.15, -2.25, 1.62), V(11.55, -2.15, 1.66), 90, 'lin'), lambda f: V(14.2, -1.32, 1.72), shake=.35, focus=lambda f: V(13.86, -1.56, 1.7))

@shot('dawn')
def S03(c):
    """A feather from the flock lands on his bill. He goes cross-eyed. For a second it is funny; then it is all he has."""
    H = harbor.build('dawn', c.fr); c.fog = H['fog']; land = 74
    def pose(f):
        p, M = on_post(f); face(p, f, (20, 94, 99), **emo(f, [(1, 'sad'), (60, 'neutral'), (76, 'awe'), (112, 'joy')], 12))
        p['hyaw'] = lerp(-4, -30, smooth(f, 1, 62)); p['hpitch'] = Track([(1, 6), (40, 20), (66, 1), (78, -3), (135, 1)])(f)
        p['hroll'] = Track([(1, 0), (100, 0), (116, -13, 'back')])(f); p['gyaw'] = Track([(1, 20), (24, -6), (66, 0)])(f); p['gpitch'] = Track([(1, 22), (45, 24), (72, -5), (135, -4)])(f)
        if f > 70: p['verge'] = lerp(.62, 1.5, smooth(f, 74, 84))
        p['smile'] = lerp(p['smile']*.6, 1.2, smooth(f, 112, 124)); p['head'] = p['head']-V(0, 0, .012*math.exp(-((f-76)/5.)**2)); return p, M
    def fn(f): p, M = pose(f); return dict(pose=p, root=M, wind=V(-1.6, .9, .1))
    c.actor(fn, bike=False); tip = lambda f: head_pt(*pose(f), loc=(.405, 0, -.0405)); loose_feather(c.fr, feather_down(land, tip), .165)
    Cam(66, 2.8).bake(c.fr, moving(V(15.95, -3.25, 2.0), V(15.62, -3.08, 1.96), 135, 'lin'), lambda f: V(14.22, -1.66, lerp(1.94, 1.86, smooth(f, 30, 75))), shake=.35,
                      focus=lambda f: lerp(head_pt(*pose(f), loc=(.05, -.02, 0)), tip(f), .30*float(smooth(f, 66, 80))))
    keyarea(V(16.6, -.5, 2.3), 62, (1, .66, .40), V(14, -1.56, 1.95), .5); keyarea(V(12.6, -2.9, 2.7), 24, (.62, .74, 1.), V(14, -1.56, 1.9), .6)

@shot('dawn')
def S05(c):
    H = harbor.build('dawn', c.fr); c.fog = H['fog']; X = lambda f: -4.2+f*.142
    def fn(f): p, M = run_pose(f, X(f)); face(p, f, (), **EMO['fierce']); p['jaw'] = 5+4*math.sin(f*.8); return dict(pose=p, root=M, wind=V(-5.5, .5, .4))
    c.actor(fn, bike=False)
    Cam(34, 4.).bake(c.fr, lambda f: V(X(f)+1.55, -3.4, .80), lambda f: V(X(f)+.22, 0, .82), shake=1.5, sfreq=.12, focus=lambda f: V(X(f)+.1, -.1, .9))
    keyarea(V(9, -5, 3), 160, (1, .72, .5), V(0, 0, .8), 2.)

@shot('dawn')
def S06(c):
    """Deadpan locked-off wide: sprint, leap, hang, look at camera, gone."""
    H = harbor.build('dawn', c.fr); c.fog = H['fog']; J, HG, SP = 24, 41, 57
    def path(f):
        if f < J: return 14.35+(f-J)*.142, 0.
        x = 14.35+.95*(1-math.exp(-(f-J)/9.)); z = .42*math.sin(min(1, (f-J)/9.)*np.pi/2) if f < HG else .42-.5*9.8*((f-HG)/24.)**2*1.15; return x, z
    def fn(f):
        x, z = path(f); p, M = run_pose(f, x, z, 3.3 if f < J else 4.6, 9 if f < J else 6, 1. if f > J else 0.); face(p, f, (), **emo(f, [(1, 'fierce'), (HG-5, 'shock')], 3))
        lk = float(smooth(f, HG-6, HG-2)); p['hyaw'] = -55*lk; p['hpitch'] = lerp(2, -16, lk); p['head'] = p['head']+V(0, 0, .10*float(smooth(f, HG, HG+6))); fr = float(smooth(f, HG-3, HG))
        if fr: p['wingL'] = p['wingR'] = [('up', 1.), ('spread', .15)] if f > HG+2 else [('spread', 1-fr+.01), ('up', fr+.3)]
        return dict(pose=p, root=M, wind=V(-4., .4, .2) if f < HG else V(0, .3, 7.))
    c.actor(fn, bike=False); Cam(42).bake(c.fr, lambda f: V(17.2, -12.5, .35), lambda f: V(14.4, 0, .28), shake=.12)
    rng = np.random.default_rng(4); N = 9000; a = rng.uniform(0, 6.28, N); cr = rng.random(N) < .62
    v0 = np.where(cr, rng.uniform(1.2, 3.4, N), rng.uniform(.1, 1.0, N)); vz = np.where(cr, rng.uniform(1.6, 4.4, N), rng.uniform(3., 7.6, N)); sz = .003+.013*rng.random(N)**2.5; xs = path(SP)[0]; st = rng.uniform(0, 3, N)
    def drops(f):
        t = np.maximum(0, (f-SP-st)/24.); r = .12+v0*t; z = harbor.SEA+vz*t-4.9*t*t
        return np.stack([xs+.05+r*np.cos(a), r*np.sin(a), z], 1), None, sz*((z > harbor.SEA-.02) & (f > SP+st))
    particles('splash', c.fr, drops, OCTA[0], OCTA[1], material('spray', None, Base_Color=(.90, .93, .95), Roughness=.25, Emission_Color=(1., .85, .75, 1), Emission_Strength=.12))
    N = 1500; a2 = rng.uniform(0, 6.28, N); r2 = rng.uniform(.0, 1., N)**.6; sf = rng.uniform(.012, .045, N); dl = rng.uniform(0, 5, N); from crab import sph; fb = sph((0, 0, 0), (1, 1, .28), 6, 9)
    def foam(f):
        t = np.maximum(0, (f-SP-1-dl)/24.); r = (.10+.95*(1-np.exp(-2.2*t)))*(.35+.75*r2); return np.stack([xs+.05+r*np.cos(a2+.3*t), r*np.sin(a2+.3*t), harbor.SEA+.045+.012*np.sin(a2*5+r*9)+0*r], 1), None, sf*np.minimum(t*6, 1)*np.exp(-t*.55)*(t > 0)+1e-5
    particles('foam', c.fr, foam, fb[0], fb[1], material('foamring', None, Base_Color=(.80, .84, .86), Roughness=.5))

BIKE_N = (V(9.35, .98, 0), math.pi*.985, D(9))
def parked(steer=.35):
    M = np.eye(4); M[:3, :3] = Rz(BIKE_N[1])@Rx(BIKE_N[2]); M[:3, 3] = BIKE_N[0]; return M, steer
def lh_beam(c, H, ph):
    e = empty('beam'); e.location = tuple(H['lh']); m = cone_mat('lhb', (1., .84, .58), .42, 1.1)
    for k in (0, np.pi): b = cone_beam('lhc', 260, .9, 15, m, e); b.rotation_euler = (0, .01, k)
    rig.key_scalar(e, 'rotation_euler', 2, c.fr, [2*np.pi*f/120+ph for f in c.fr])

@shot('night')
def S07(c):
    H = harbor.build('night', c.fr); c.fog = H['fog']; lh_beam(c, H, 2.25); at = V(7.75, .30, .05); hd = -.62
    def fn(f):
        p, M = stand(f, at, hd, 1.6); face(p, f, (34, 82), **EMO['sad']); sg = float(smooth(f, 44, 58)-smooth(f, 62, 92)); shiver = float(smooth(math.sin(f*.11), .5, .8))
        p.update(pitch=33+4*sg, head=V(.155, 0, .90+.035*sg-.03*float(smooth(f, 64, 100))), hpitch=-30+8*sg-7*float(smooth(f, 62, 96)), neck0=1.3, wingL='slump', wingR='slump', ruffle=.30+.10*math.sin(f*1.9)*shiver, hyaw=-4., gpitch=-16.)
        p['hip'] = p['hip']-V(0, 0, .045); p['lidL'] = max(p['lidL'], .46); p['lidR'] = max(p['lidR'], .46); BM, st = parked()
        return dict(pose=p, root=M, wind=V(-1., -.7, 0), bike=BM, steer=st, crab=dict(out=0.), floor=.03)
    c.actor(fn); snowcap(c, fn, H['M']['snow']); bikesnow(c, H['M']['snow']); eb = c.A.ob['eye'].data.materials[0].node_tree.nodes['Principled BSDF']; eb.inputs['Coat Weight'].default_value = .22; eb.inputs['Specular IOR Level'].default_value = .1      # lamplit snow mirrored in the cornea made him look blind
    Cam(46, 2.4).bake(c.fr, moving(V(11.9, -3.65, 1.02), V(10.95, -2.72, .98), 120), lambda f: V(8.05, .42, lerp(.92, .84, smooth(f, 1, 120))), shake=.3, focus=lambda f: V(7.95, .25, .85))
    snowfall(c.fr, V(8.5, -.8, 1.8), (8, 7, 4.6), 5200, (-.35, .15, -.85), (.0035, .010), .22, emit=.02)
    snowfall(c.fr, V(-2, 0, 4), (18, 26, 11), 9000, (-.35, .15, -.85), (.008, .018), .3, 9, emit=.02)

@shot('night')
def S08(c):
    """The lighthouse finds the bell. The bell finds him."""
    H = harbor.build('night', c.fr); c.fog = H['fog']; pop = 58; ding = 60; BM, st = parked(-.25)
    def fn(f):
        p, M = stand(f, V(7.2, -.75, .05), .6); face(p, f, (), **EMO['sad']); k = max(0, f-ding); ring = .0016*math.sin(k*2.6)*math.exp(-k/9.) if f >= ding else 0.; o = float(smooth(f, pop+8, pop+20))
        lift = .020*float(smooth(f, pop, pop+3)*(1-smooth(f, pop+3, pop+9)*.55))
        cr = dict(out=.25*float(smooth(f, pop-6, pop))+.75*o, look=lerp(-.6, .75, float(smooth(f, pop+22, pop+30)))-.5*float(smooth(f, 97, 102)), blink=blink(f, (pop+19, pop+36)), ph=f*.35 if o > .1 else 0., claw=.55*float(smooth(f, pop+30, pop+36))*(.6+.4*math.sin(f*.9)), dome=lift+ring, pitch=.25)
        return dict(pose=p, root=M, wind=V(-.8, -.5, 0), bike=BM, steer=st, crab=cr, floor=.03)
    c.actor(fn); BR = BM[:3, :3]@rot(bk.STEER, st); bell = rig.xf(BM, (bk.HEAD_B+rot(bk.STEER, st)@(bk.BELL-bk.HEAD_B))[None])[0]
    na, nt_ = 40, 96; a = np.linspace(0, 1, na)[:, None]; t = np.linspace(0, 2*np.pi, nt_, endpoint=False)[None]; reach = 1.02+.20*np.sin(2*t+.6)+.13*np.sin(5*t+2)+.06*np.sin(11*t); th = a*reach; n1 = fbm(np.cos(t)*a*3+5, np.sin(t)*a*3+5, 5, 3)-.5; n2 = fbm(np.cos(t)*a*14+5, np.sin(t)*a*14+5, 4, 9)-.5; thick = (.0085*np.sqrt(np.maximum(1-a**4, 0))*(1+1.1*n1+.5*n2)+.0016*n2*(1-a)+.0012)
    cv = np.stack([(.0315+thick)*np.sin(th)*np.cos(t), (.0315+thick)*np.sin(th)*np.sin(t), (.027+thick*1.25)*np.cos(th)+.001], -1).reshape(-1, 3); ci = np.stack([.0312*np.sin(th)*np.cos(t), .0312*np.sin(th)*np.sin(t), .0268*np.cos(th)+.001], -1).reshape(-1, 3); K_ = na*nt_
    cv = np.vstack([cv, ci]); gf = grid_faces(na, nt_, True); rimf = np.array([(K_-nt_+q, K_-nt_+(q+1) % nt_, 2*K_-nt_+(q+1) % nt_, 2*K_-nt_+q) for q in range(nt_)]); fc = np.vstack([gf, gf[:, ::-1]+K_, rimf])
    def cs(nt, b): p = nt.tc('Object'); n = nt.noise(p, 900., 6., .7); n2 = nt.noise(p, 210., 5., .6); nt.set(b.inputs['Base Color'], nt.mix(nt.rng(n2, .3, .7), (.42, .47, .56), (.60, .63, .68))); nt.set(b.inputs['Normal'], nt.bump(nt.m('ADD', n, n2), .65, .0016))
    csm = material('capsnow', cs, Roughness=.85, Specular_IOR_Level=.3)
    def cap(f): k = max(0, f-pop)/24.; q = Ry(1.6*k)@Rx(-3.8*k); return bell+(cv@q.T+V(-.35*k, -.55*k, .020*float(smooth(f, pop, pop+3))+.25*k-4.9*k*k))@BR.T
    o = mesh_obj('bellcap', cap(1), fc, csm); rig.attach_cache(o, np.array([cap(f) for f in c.fr]), c.fr[0])
    d = nrm(V(-.52, -1.0, .34)); Cam(85, 3.6).bake(c.fr, moving(bell+d*.86, bell+d*.62, 105), lambda f: bell+V(0, 0, .008), shake=.25, focus=lambda f: bell+d*.026+V(0, 0, .004))
    L = keyarea(bell+V(1.6, -2.6, 1.0), 0, (1., .86, .62), bell, .35); anim_light(L, c.fr, [88*math.exp(-((f-32)/9.)**2)+15 for f in c.fr]); keyarea(bell+V(-.9, .7, .9), 9, (.45, .62, 1.), bell, .6)
    snowfall(c.fr, bell+V(0, -.1, .1), (1.5, 1.5, 1.2), 420, (-.25, .1, -.62), (.0014, .0036), .10, emit=.02, lens=lens_zone(.135)); snowfall(c.fr, bell+V(0, 3., .6), (6, 5, 4), 2600, (-.3, .1, -.8), (.004, .009), .2, 11, emit=.02)

@shot('night')
def S09(c):
    """Seen from the bell: startled, then leaning in, then the head tilt."""
    H = harbor.build('night', c.fr); c.fog = H['fog']; BM, st = parked(); at = V(8.25, .10, .05); hd = .55
    def pose(f):
        p, M = stand(f, at, hd); face(p, f, (25, 29, 62), **emo(f, [(1, 'sad'), (7, 'shock'), (30, 'awe')], 4)); r = float(smooth(f, 7, 11)*(1-smooth(f, 20, 40))); ln = float(smooth(f, 26, 58))
        p.update(pitch=lerp(40, 27, ln)+9*r, head=V(.17+.17*ln-.10*r, 0, .98-.13*ln+.13*r), hpitch=lerp(-20, -13, float(smooth(f, 5, 12)))-4*ln, hroll=float(Track([(1, 0), (34, 0), (44, 17, 'back'), (57, 17), (66, -11, 'back')])(f)), ruffle=.25+.5*r, wingL='fold', wingR='fold', gpitch=-9., gyaw=-3.)
        p['pouchsw'] = .3*math.sin(f*.5)*math.exp(-max(0, f-11)/10.) if f > 9 else 0.; return p, M
    def fn(f): p, M = pose(f); return dict(pose=p, root=M, wind=V(-.8, -.6, 0), bike=BM, steer=st, crab=dict(out=1., look=2.6, ph=f*.2), floor=.03)
    c.actor(fn); snowcap(c, fn, H['M']['snow']); tgt = lambda f: head_pt(*pose(f), loc=(.10, 0, 0)); F = V(math.cos(hd), math.sin(hd), 0); Sx = V(-F[1], F[0], 0)
    Cam(50, 2.6).bake(c.fr, lambda f: at+F*1.42-Sx*.30+V(0, 0, .73), lambda f: lerp(tgt(30), tgt(f), .55)-V(0, 0, .015), shake=.45, focus=lambda f: head_pt(*pose(f), loc=(.055, -.03, .015)))
    keyarea(at+F*1.0-Sx*1.3+V(0, 0, 1.75), 24, (1., .68, .36), at+V(0, 0, .95), .45); keyarea(at-F*1.3+Sx*.9+V(0, 0, 1.5), 15, (.42, .58, 1.), at+V(0, 0, .95), .7)
    snowfall(c.fr, at+F*.3+V(0, 0, .9), (3, 3, 2.4), 1500, (-.3, .12, -.75), (.002, .0055), .15, emit=.02, lens=lens_zone(.09)); snowfall(c.fr, at-F*6+V(0, 0, 2), (10, 10, 6), 5000, (-.3, .1, -.8), (.006, .013), .2, 12, emit=.02)

@shot('morning')
def S10(c):
    """First ride: terrible, then less terrible, then wonderful."""
    H = harbor.build('morning', c.fr, track=1.); c.fog = H['fog']
    R = Ride(lambda f: .062*f+.00028*f*f, lambda s: (V(4.6-s, -.12+.10*math.sin(s*1.3), .028), math.pi, 0.), wob_amp=lambda f: .30*(1-.45*float(smooth(f, 40, 75))), wob_f=.085, gear=2.1)
    def fn(f):
        q, cr, M = R.state(f); p = R.body(f, cr, 1.35, -2., 1.6); face(p, f, (33,), **emo(f, [(1, 'shock'), (40, 'strain'), (56, 'joy')], 10)); w = float(fbm1(f*.085, 3, 2))
        p['troll'] += w*16; p['hroll'] = -w*20; p['head'] = p['head']+V(0, w*.07, .02); p['jaw'] = 7*float(smooth(f, 5, 20)*(1-smooth(f, 40, 52)))+5*float(smooth(f, 60, 70))
        return dict(pose=p, wind=V(1.8+f*.05, .3, .2), crab=dict(out=lerp(.35, 1., float(smooth(f, 44, 60))), look=0., ph=f*.6, claw=float(smooth(f, 50, 60))*.9), **q)
    c.actor(fn)
    Cam(27, 4.5).bake(c.fr, moving(V(-2.05, -.72, .42), V(-3.6, -.98, .55), 75, 'lin'), lambda f: V(lerp(2.6, -.9, smooth(f, 1, 75)), -.08, lerp(.78, .90, smooth(f, 1, 55))+.26*float(smooth(f, 52, 75))), shake=.9, focus=lambda f: V(4.6-R.s(f)-.1, 0, 1.0))
    snowfall(c.fr, V(1, 0, 1.6), (9, 6, 3.6), 1800, (-.2, .3, -.6), (.003, .008), .2, emit=.05)
    rng = np.random.default_rng(5); N = 900; bt = rng.uniform(-10, 76, N); vv = np.stack([rng.uniform(-.5, .9, N), rng.choice([-1, 1], N)*rng.uniform(.1, .7, N), rng.uniform(.4, 1.5, N)], 1); sz = rng.uniform(.002, .007, N); b0 = np.array([4.6-R.s(x) for x in bt])
    def kick(f): t = np.maximum(0, (f-bt)/24.); P = np.stack([b0-.45+vv[:, 0]*t, -.1+vv[:, 1]*t, .05+vv[:, 2]*t-4.9*t*t], 1); return P, None, sz*((t > 0) & (P[:, 2] > .02))
    particles('kick', c.fr, kick, OCTA[0], OCTA[1], H['M']['snow'])
