"""ACT THREE: the storm, the silence, the ding, the ramp."""
from shots import *
import shots as S
import storm, beach, clouds, hill, bike as bk
from act2 import rel, cruise, headlamp, spray
shot = S.shot

# ------------------------------------------------------------------ storm
@shot('storm')
def S25(c):
    R = Ride(cruise(4.2, 0, 14.), storm.path, gear=2.2, wob_amp=.14); st = lambda f: R.state(f)[0]['root']; T = lambda f: st(f)[:3, 3]
    W = storm.build(c.fr, hits=((9, 1.), (40, .6)), bolt=dict(at=(330, 420, 210), L=230, r=1.1, hit=9), wave=3.4, rain=16000, rc=lambda f: T(f)+V(-2, -8, 1.5)); c.fog = W['fog']
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.7, 14.); face(p, f, (), **EMO['strain']); return dict(pose=p, wind=V(-9., -4., .5), crab=dict(out=.4), **q)
    c.actor(fn, detail=.6); headlamp(c, st, c.fr, 90, 40, k=.07, length=7.); follow(st, c.fr, V(-1.6, 3.4, 2.6), 420, (.62, .80, 1.), V(.1, 0, 1.0), 1.); follow(st, c.fr, V(1.0, -4.0, 3.2), 160, (.55, .72, .95), V(.1, 0, 1.0), 1.5); Cam(38).bake(c.fr, lambda f: V(lerp(T(f)[0], T(30)[0], .4)-7.5, -17.5+f*.02, 5.4+.35*math.sin(f*.05)), lambda f: V(lerp(T(f)[0], T(30)[0], .4)+3.4, 0, 4.3), roll=lambda f: 1.6*math.sin(f*.06), shake=1.1, sfreq=.08)
@shot('storm')
def S26(c):
    R = Ride(cruise(2.2, 0, 20.), storm.path, gear=1.8, wob_amp=.22, wob_f=.10); st = lambda f: R.state(f)[0]['root']
    W = storm.build(c.fr, hits=((17, .9),), wave=3.2, rain=9000, rc=lambda f: rel(st(f), V(.8, 0, 1.2)), wind=(-9, 3.5, -7.)); c.fog = W['fog']
    def fn(f):
        q, cr, M = R.state(f); p = R.body(f, cr, 2.1, 22., 1.7); face(p, f, (12, 31), **EMO['strain']); p['tiltL'] = p['tiltR'] = -20; p['btiltL'] = p['btiltR'] = -22; p['ruffle'] = .3+.15*math.sin(f*1.7); p['hroll'] = 7*math.sin(f*.3); p['hpitch'] = -15+4*math.sin(cr*2); p['jaw'] = 4+3*math.sin(f*.7); return dict(pose=p, wind=V(-14., 5., .8), crab=dict(out=.35, blink=.7, ph=f*1.1), **q)
    c.actor(fn); headlamp(c, st, c.fr, 70, 44, k=.16, length=4.5); Cam(37, 3.).bake(c.fr, lambda f: rel(st(f), V(2.55, 1.15, .52)), lambda f: rel(st(f), V(.14, 0, 1.03)), roll=lambda f: 3*math.sin(f*.12), shake=1.3, sfreq=.13, focus=lambda f: rel(st(f), V(.22, 0, 1.15))); keyarea(V(0, 0, 0), 0, (1, 1, 1), V(1, 0, 0), .1)
    P0 = st(22)[:3, 3]; keyarea(P0+V(1.6, 3.2, 2.6), 62, (.60, .78, 1.), P0+V(.2, 0, 1.1), 1.2); keyarea(P0+V(-2.4, -2.0, 2.4), 170, (.55, .70, .90), P0+V(0, 0, 1.1), 1.)
@shot('storm')
def S27(c):
    """Something very large blots out the sky."""
    R = Ride(cruise(3.4, 0, 20.), storm.path, gear=2., wob_amp=.12); st = lambda f: R.state(f)[0]['root']; X = R.s(30)
    W = storm.build(c.fr, hits=((26, .85),), wave=3.0, rain=8000, rc=lambda f: V(X+2.5, -.5, storm.DECK+1.6)); c.fog = W['fog']; storm.rogue(c.fr, X-4.5, 13.5, 11.5, -46, 50, W['M']['water'], L=48., trav=1.0, glow=.75)
    def fn(f):
        q, cr, M = R.state(f); lk = float(smooth(f, 9, 20)); p = R.body(f, cr, lerp(1.6, .8, lk), lerp(14, 2, lk)); face(p, f, (7,), **emo(f, [(1, 'strain'), (14, 'shock')], 7)); p['hyaw'] = 62*lk; p['hpitch'] = lerp(-10, 14, lk); return dict(pose=p, wind=V(-6., -6., .5), crab=dict(out=lerp(.4, 1., lk), look=1.3*lk), **q)
    c.actor(fn); headlamp(c, st, c.fr, 60, 40, k=.07, length=4.); Cam(21, 5.6).bake(c.fr, lambda f: V(X+2.75+f*.010, -1.75, storm.DECK+.40), lambda f: V(X-1.5, 1.7, storm.DECK+lerp(1.45, 2.35, float(smooth(f, 6, 40)))), roll=-3, shake=1.4, sfreq=.1, focus=lambda f: st(f)[:3, 3]+V(.1, 0, 1.1)); P0 = V(X, 0, storm.DECK); keyarea(P0+V(2.6, -3., 2.4), 80, (.62, .80, 1.), P0+V(0, 0, 1.1), 1.2)
@shot('storm')
def S28(c):
    """The storm takes the feather."""
    R = Ride(cruise(2.4, 0, 24.), storm.path, gear=1.9, wob_amp=.16); st = lambda f: R.state(f)[0]['root']; rip = 13
    W = storm.build(c.fr, hits=((rip-1, .8),), wave=3.0, rain=8000, rc=lambda f: rel(st(f), V(.7, 0, 1.2)), wind=(-9, 3.5, -7.), lens=(lambda f: rel(st(f), V(1.98, -.79, 1.04)), 1.05)); c.fog = W['fog']
    def fn(f):
        q, cr, M = R.state(f); r = float(smooth(f, rip+2, rip+11)); p = R.body(f, cr, lerp(1.7, .5, r), 14-16*r); face(p, f, (6,), **emo(f, [(1, 'strain'), (rip, 'shock'), (rip+17, 'grief')], 5)); p['hyaw'] = lerp(0, 58, r); p['hpitch'] = lerp(-14, 20, r); p['jaw'] = 13*r; p['head'] = p['head']+V(-.05*r, .05*r, .05*r)
        if r > 0: p['wingL'] = [('grip', 1-r+1e-3), ('wave', r), ('spread', .5*r)]
        return dict(pose=p, wind=V(-13., 5., .8), crab=dict(out=lerp(.35, 1., r), look=1.2*r, claw=r, blink=.5*(1-r)), **q)
    c.actor(fn, flag=False)
    def fe(f):
        if f <= rip: P, Rr = flag_at(fn(f), f*1.6); return P, Rr
        P, Rr = flag_at(fn(rip), rip*1.6); t = (f-rip)/24.; Q = catmull(np.array([np.linalg.inv(st(rip))[:3, :3]@(P-st(rip)[:3, 3]), V(.62, .30, 1.16), V(.52, .80, 1.50), V(.36, 1.02, 1.66), V(-.10, 1.75, 1.98), V(-1.3, 3.6, 2.7), V(-3.2, 6.4, 3.9)]), 241); u = float(np.interp(f, [rip, rip+4, rip+9, rip+14, rip+20, rip+28, rip+38], np.linspace(0, len(Q)-1, 7))); i = min(int(u), len(Q)-2); return rel(st(f), lerp(Q[i], Q[i+1], u-i))+V(0, .05*math.sin(t*11), .04*math.sin(t*13))*min(1, t*3), Rx(t*6)@Rz(t*4.5)@Rr
    loose_feather(c.fr, fe, .19); P0 = st(22)[:3, 3]; Cam(28, 3.2).bake(c.fr, lambda f: rel(st(f), V(1.98, -.79, 1.04)), lambda f: rel(st(f), lerp(V(.36, .02, 1.17), V(.20, .36, 1.34), float(smooth(f, rip, rip+12)))), roll=lambda f: 2.5*math.sin(f*.13), shake=1.6, sfreq=.12, focus=lambda f: lerp(rel(st(f), V(.50, -.05, .95)), rel(st(f), V(.18, 0, 1.38)), float(smooth(f, rip+1, rip+7))))
    keyarea(P0+V(2.0, -2.8, 2.6), 60, (.62, .80, 1.), P0+V(.2, 0, 1.2), 1.2); keyarea(P0+V(-2.2, 1.6, 2.6), 170, (.55, .72, .95), P0+V(0, 0, 1.2), 1.)
@shot('storm')
def S29(c):
    """The wave arrives."""
    R = Ride(lambda f: 26.+2.6*f/24., storm.path, gear=2., wob_amp=.12); st = lambda f: R.state(f)[0]['root']; X = R.s(14); hit = 13
    W = storm.build(c.fr, hits=((3, .7),), wave=3.0, rain=7000, rc=lambda f: V(X, -.8, storm.DECK+1.4)); c.fog = W['fog']; storm.rogue(c.fr, X-.6, 9.6, 11.0, -34, 17, W['M']['water'], L=40., trav=3.2, seed=5, glow=.7, dull=1.)
    def fn(f):
        q, cr, M = R.state(f); p = R.body(f, cr, .6, 18.); k = float(smooth(f, hit-2, hit+6)); face(p, f, (), **EMO['shock']); d = float(smooth(f, 4, hit)); p['lidL'] = p['lidR'] = lerp(.1, 1.1, d); p['lowL'] = p['lowR'] = lerp(0, .7, d); p['hyaw'] = 40*(1-d); p['hpitch'] = -16*d; p['head'] = p['head']+V(-.04, -.03, -.16*d)
        q = dict(q); M2 = q['root'].copy(); M2[:3, :3] = M2[:3, :3]@Rx(D(34*k)); M2[:3, 3] += V(0, -1.3*k, .12*k); q['root'] = M2; return dict(pose=p, wind=V(-4., -11., .5), crab=dict(out=0.), **q)
    c.actor(fn, flag=False); headlamp(c, st, c.fr, 40, 40, k=.10, length=4.)
    rng = np.random.default_rng(12); N = 90000; bt = hit-6+26*rng.random(N)**.8; x0 = X+rng.normal(0, 3.2, N); v0 = np.stack([rng.normal(0, 1.3, N), -rng.uniform(5., 13., N), rng.uniform(-1., 5., N)], 1); z0 = storm.DECK+rng.uniform(.2, 4.2, N); y0 = rng.uniform(.8, 3.8, N); sz = .0035+.020*rng.random(N)**5
    def foam(f): t = np.maximum(0, (f-bt)/24.); P = np.stack([x0, y0, z0], 1)+v0*t[:, None]-V(0, 0, 4.9)*(t*t)[:, None]; return P, None, sz*((t > 0) & (P[:, 2] > storm.DECK-1.))
    particles('wall', c.fr, foam, OCTA[0], OCTA[1], material('wallm', None, Base_Color=(.80, .87, .90), Roughness=.4, Emission_Color=(.7, .85, .9, 1), Emission_Strength=.10))
    n = 520; mb = hit-4+24*rng.random(n)**.8; storm.mist(c.fr, np.stack([X+rng.normal(0, 3.4, n), rng.uniform(.6, 3.6, n), storm.DECK+rng.uniform(0., 4., n)], 1), np.stack([rng.normal(0, 1., n), -rng.uniform(4.5, 11., n), rng.uniform(-.5, 3.5, n)], 1), mb, rng.uniform(.25, .75, n), amt=.42, emit=.08)
    P0 = V(X, 0, storm.DECK); Cam(27, 5.).bake(c.fr, lambda f: V(X+.6, -5.6+.02*f, storm.DECK+.55), lambda f: V(X+.3, 0, storm.DECK+1.75), roll=2, shake=lambda f: 1.4, sfreq=.12, focus=lambda f: V(X, -.2, storm.DECK+1.)); keyarea(P0+V(-1.5, -4., 3.), 110, (.66, .82, 1.), P0+V(0, 0, 1.), 1.5)

# ------------------------------------------------------------------ the morning after
def bike_down(x=0., y=-1.7, yaw=2.75, lay=72., z=.045):
    M = np.eye(4); M[:3, :3] = Rz(yaw)@Rx(D(lay)); M[:3, 3] = V(x, y, float(beach.gz(x, y))+z); return M
def sit(f, x, y, h, breath=1.):
    """collapsed on the sand, feet out in front"""
    p, M = stand(f, V(x, y, float(beach.gz(x, y))), h, breath); p.update(hip=V(-.05, 0, .185+.002*math.sin(f*.2)), pitch=40., head=V(.16, 0, .80+.004*math.sin(f*.2)), wingL='slump', wingR='slump', footL=(V(.17, .11, .035), 38, 16), footR=(V(.16, -.10, .035), 34, -14), ruffle=.42, neck0=1.1); return p, M
@shot('after')
def S30(c):
    """Quiet. A wheel, still turning."""
    W = beach.build(c.fr); c.fog = W['fog']; BM = bike_down(.55, -1.75, 2.55, 74., .05); at = (-1.75, -1.15)
    def fn(f): p, M = sit(f, *at, -.55); face(p, f, (40,), **EMO['grief']); p['hpitch'] = -40; p['head'] = p['head']+V(.05, 0, -.10); return dict(pose=p, root=M, bike=BM, steer=.35, wheel=.4, wheelF=.4-9.*(1-math.exp(-(f+18)/46.)), wind=V(-.9, .5, 0), crab=dict(out=0.), floor=float(beach.gz(*at)))
    c.actor(fn); w = front_pt(fn(1), V(.52, 0, .30)); Cam(34, 2.2).bake(c.fr, moving(w+V(1.45, -.85, .40), w+V(1.32, -.72, .36), 75, 'lin'), lambda f: lerp(w, V(*at, .55), .33)+V(.02, 0, .06), shake=.2, focus=lambda f: w)
@shot('after')
def S31(c):
    """He looks to where they went. Then he stops looking."""
    W = beach.build(c.fr); c.fog = W['fog']; at = (-.6, -1.2); h = .95
    def fn(f):
        p, M = sit(f, *at, h, 1.5); a = float(smooth(f, 8, 26)*(1-smooth(f, 40, 66))); sg = math.exp(-((f-44)/7.)**2); face(p, f, (20, 47), **emo(f, [(1, 'grief'), (10, 'sad'), (46, 'grief')], 12)); p['hpitch'] = lerp(-40, 8, a); p['head'] = p['head']+V(lerp(.05, .0, a), 0, lerp(-.10, .08, a)+.02*sg); p['pitch'] += 4*sg; p['hyaw'] = lerp(-6, 10, a); p['pouch'] = .4+.12*sg; p['gpitch'] = lerp(-12, 10, a); return dict(pose=p, root=M, wind=V(-1.4, -.6, 0), bike=bike_down(-3.4, -2.4, .6), crab=dict(out=0.), floor=float(beach.gz(*at)))
    c.actor(fn); F = V(math.cos(h), math.sin(h), 0); Sx = V(-F[1], F[0], 0); P0 = V(*at, float(beach.gz(*at))); Cam(48, 2.6).bake(c.fr, moving(P0+F*2.35-Sx*1.15+V(0, 0, .52), P0+F*2.10-Sx*1.05+V(0, 0, .56), 75, 'lin'), lambda f: P0+V(.02, 0, .67), shake=.25, focus=lambda f: P0+F*.18+V(0, 0, .78)); keyarea(P0+F*1.2+Sx*2.4+V(0, 0, 1.6), 26, (.86, .93, 1.), P0+V(0, 0, .7), 1.4)
@shot('after')
def S32(c):
    """He knocks on the bell. Nothing. He turns away. ... ding."""
    W = beach.build(c.fr); c.fog = W['fog']; tap, tap2, ding = 24, 33, 75; BM = bike_down(0., -1.6, 2.7, 52., .03); q0 = dict(root=BM, bike=BM, steer=-.10); bell = front_pt(q0, bk.BELL); BR = BM[:3, :3]@rot(bk.STEER, -.10); up = BR@V(0, 0, 1.); fw = BR@V(1., 0, 0); lf = BR@V(0, 1., 0); top = bell+up*.034
    hd = nrm(V(up[0], up[1], 0)); a = math.atan2(-hd[1], -hd[0])
    def pose(f, fz=None):
        p, M = stand(f, V(0, 0, 0), a, .6); away = float(smooth(f, 48, 66)); k = max(math.exp(-((f-tap)/1.8)**2), math.exp(-((f-tap2)/1.8)**2)); face(p, f, (12, 44), **EMO['grief'])
        p.update(pitch=24., head=V(.30, 0, .70), hpitch=-20-7*k, neck0=1.2, wingL='slump', wingR='slump'); R_, hp = Pelican.head_frame(None, p); tipw = rig.xf(M, (hp+R_@V(.452, 0, -.045))[None])[0]; aim = top+up*lerp(.055, .004, k)+V(0, 0, .02*(1-k)); M = M.copy(); M[:3, 3] += aim-tipw
        if away > 0 and fz is None:                       # feet stay where they were: only the neck unbends, up and out of frame
            M = pose(48, True)[1]; p['head'] = p['head']+V(-.26, 0, .46)*away; p['hpitch'] += -8*away; p['hyaw'] = 34*away
        return p, M
    def fn(f):
        p, M = pose(f); k = max(0, f-ding); ring = .0016*math.sin(k*2.6)*math.exp(-k/9.) if f >= ding else 0.; o = float(smooth(f, ding+5, ding+15)); jl = .0007*sum(math.sin((f-t)*2.9)*math.exp(-(f-t)/2.) for t in (tap, tap2) if f >= t); lift = .019*float(smooth(f, ding-2, ding+1)*(1-smooth(f, ding+1, ding+6)*.55))
        return dict(pose=p, root=M, bike=BM, steer=-.10, wind=V(-.7, -.4, 0), crab=dict(out=.22*float(smooth(f, ding-5, ding))+.78*o, look=.5*float(smooth(f, ding+16, ding+22)), blink=blink(f, (ding+13, ding+24)), claw=.7*float(smooth(f, ding+18, ding+24)), ph=f*.3 if o > 0 else 0., dome=lift+ring+jl), floor=-.5)
    c.actor(fn); d = nrm(lf*.80+V(0, 0, .20)+up*.30-fw*.10); d = nrm(d*V(1, 1, 1)); C0 = bell+d*.80; Cam(70, 3.4).bake(c.fr, moving(C0, bell+d*.66, 105), lambda f: bell+up*.022, roll=12, shake=.25, focus=lambda f: bell+d*.03+up*.006); keyarea(bell+d*.8+V(.7, .3, .9), 9, (.95, .97, 1.), bell, .7); L = keyarea(bell-d*.5+up*1.2+V(.5, .4, .5), 0, (1., .66, .36), bell, .5); anim_light(L, c.fr, [26*float(smooth(f, ding, ding+26)) for f in c.fr])
@shot('after')
def S33(c):
    """He hears it. The sun finds him."""
    warm = lambda f: float(smooth(f, 22, 62)); W = beach.build(c.fr, warm=warm); c.fog = W['fog']; at = (0., -1.6); h = .30
    def pose(f):
        p, M = stand(f, V(*at, float(beach.gz(*at))), h); t = float(smooth(f, 5, 15)); r = float(smooth(f, 44, 60)); face(p, f, (3, 27, 31), **emo(f, [(1, 'grief'), (7, 'awe'), (32, 'joy'), (52, 'fierce')], 8))
        p.update(pitch=lerp(28, 46, r), head=V(lerp(.24, .14, r), 0, lerp(.92, 1.10, r)), hpitch=lerp(-34, -14, t)+9*r, hyaw=lerp(34, -4, t), hroll=float(Track([(1, 0), (14, 0), (23, 15, 'back'), (38, 15), (48, 0, 'back')])(f)), ruffle=lerp(.42, .1, r)+.5*math.exp(-((f-50)/4.)**2)*math.sin(f*2.), wingL='fold', wingR='fold', gpitch=lerp(-10, -4, r), breath=1.2*math.sin(r*np.pi)); return p, M
    def fn(f): p, M = pose(f); return dict(pose=p, root=M, wind=V(-1.2-2.4*warm(f), -.7, .1), bike=bike_down(1.9, -2.9, 2.7), crab=dict(out=1.), floor=float(beach.gz(*at)))
    c.actor(fn); F = V(math.cos(h), math.sin(h), 0); Sx = V(-F[1], F[0], 0); P0 = V(*at, float(beach.gz(*at))); tg = lambda f: head_pt(*pose(f), loc=(.10, 0, 0)); Cam(52, 2.6).bake(c.fr, moving(P0+F*1.62-Sx*.42+V(0, 0, .70), P0+F*1.56-Sx*.40+V(0, 0, 1.02), 75), lambda f: lerp(tg(25), tg(f), lerp(.8, 1., float(smooth(f, 42, 58))))-V(0, 0, .02+.035*float(smooth(f, 42, 58))), shake=.3, focus=lambda f: head_pt(*pose(f), loc=(.055, -.03, .015)))
    L = keyarea(P0+F*1.5+Sx*2.0+V(0, 0, 1.55), 0, (1., .62, .32), P0+V(0, 0, 1.), .5); anim_light(L, c.fr, [95*warm(f) for f in c.fr]); keyarea(P0+F*1.4-Sx*1.8+V(0, 0, 1.4), 9, (.80, .90, 1.), P0+V(0, 0, .9), 1.)

# ------------------------------------------------------------------ resolve
def dawn_ride(c, s, **k):
    R = Ride(s, clouds.path, gear=3.2, **k); W = clouds.build(c.fr); c.fog = W['fog']; return R, (lambda f: R.state(f)[0]['root']), W
@shot('finale')
def S34(c):
    R, st, W = dawn_ride(c, lambda f: -34.)
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, .3); face(p, f, (), **EMO['fierce']); k = float(smooth(f, 2, 7)); o = float(smooth(f, 8, 11)); tip = (.013+.009*float(smooth(f, 7.5, 9.5)))*(1-float(smooth(f, 11, 14))); b = math.exp(-((f-7.5)/1.6)**2); p['gripL'] = DEF['gripL']+V(-.05, .06, .11)*(1-k)-V(0, 0, .004*b); p['gripR'] = DEF['gripR']; return dict(pose=p, wind=V(-3., .6, .2), crab=dict(out=.2+.8*o, look=-.4, dome=tip, lift=-.010*(1-float(smooth(f, 9, 13)))), **q)
    c.actor(fn, fine=2); Cam(50, 2.8).bake(c.fr, lambda f: rel(st(f), V(.78, .72, 1.00+.001*f)), lambda f: rel(st(f), V(.25, .18, .82)), shake=.7, focus=lambda f: rel(st(f), V(.262, .19, .83)))
@shot('finale')
def S35(c):
    R, st, W = dawn_ride(c, lambda f: -34.+.25*float(smooth(f, 6, 16)), pedal=None)
    def fn(f):
        q, cr, M = R.state(f); p = R.body(f, cr, .3); k = float(smooth(f, 1, 6)); face(p, f, (), **EMO['fierce'])
        if f < 6:                                         # the foot comes straight down onto its own pedal
            import pelican as PL; a = cr; pit = -8-14*math.sin(a+.6); ped = PL.BB+V(PL.CRANK*math.cos(a), -PL.PED_Y, -PL.CRANK*math.sin(a))+V(0, 0, .016)-Rz(D(-6))@Ry(-D(pit))@V(.040, 0, 0); p['footR'] = (ped+V(-.015, -.022, .135)*(1-k), pit+22*(1-k), -6)
        return dict(pose=p, wind=V(-3., .6, .2), crab=dict(out=1.), **q)
    c.actor(fn); Cam(48, 3.).bake(c.fr, lambda f: rel(st(f), V(.60, -.98, .20)), lambda f: rel(st(f), V(.0, -.10, .30)), shake=.8, focus=lambda f: rel(st(f), V(.05, -.14, .28)))
@shot('finale')
def S36(c):
    """Eyes."""
    R, st, W = dawn_ride(c, lambda f: -34.+.9*(f/24.)**2)
    def pose(f): q, cr, M = R.state(f); p = R.body(f, cr, .5, 12.*float(smooth(f, 12, 28))); e = emo(f, [(1, 'neutral'), (6, 'fierce')], 9); face(p, f, (3,), **e); p['lidL'] = p['lidR'] = max(p['lidL'], 1.05*float(1-smooth(f, 2, 7))); p['hpitch'] = -11; p['gpitch'] = 2.; return p, M, q
    def fn(f): p, M, q = pose(f); return dict(pose=p, wind=V(-4.5, .8, .3), crab=dict(out=1.), **q)
    c.actor(fn); Cam(82, 2.4).bake(c.fr, lambda f: rel(st(f), V(1.62-.004*f, -.50, 1.40)), lambda f: head_pt(*pose(f)[:2], loc=(.07, 0, .005)), shake=.5, focus=lambda f: head_pt(*pose(f)[:2], loc=(.060, -.036, .018)))
@shot('finale')
def S37(c):
    R, st, W = dawn_ride(c, lambda f: -43.+7.*f/24+.5*3.2*(f/24.)**2)
    def fn(f): q, cr, M = R.state(f); p = R.body(f, cr, 1.6, lerp(4, 18, float(smooth(f, 5, 50)))); face(p, f, (), **EMO['fierce']); return dict(pose=p, wind=V(-7-f*.05, 1.2, .3), crab=dict(out=1.), **q)
    c.actor(fn); Cam(27).bake(c.fr, lambda f: V(lerp(R.s(f), R.s(1), .28)-4.6, lerp(-2.6, -1.7, float(smooth(f, 1, 75))), float(clouds.ramp_z(lerp(R.s(f), R.s(1), .28)-4.6))+lerp(1.25, 2.5, float(smooth(f, 1, 75)))), lambda f: rel(st(f), V(3.5, .5, lerp(1.25, 1.0, float(smooth(f, 1, 75))))), shake=.9, sfreq=.09)
@shot('finale')
def S38(c):
    """Both wings. No hands."""
    R, st, W = dawn_ride(c, lambda f: -19.+10.*f/24)
    def fn(f):
        q, cr, M = R.state(f); o = float(smooth(f, 16, 40)); p = R.body(f, cr, lerp(1.7, .9, o), lerp(20, 2, o)); face(p, f, (), **emo(f, [(1, 'fierce'), (26, 'joy')], 14)); fl = .5+.5*math.sin(f*.7); p['wingL'] = p['wingR'] = [('grip', 1-o+1e-3), ('spread', o), ('up', .30*o+.10*fl*o)] if o > 0 else 'grip'; p['jaw'] = 7*o; p['head'] = p['head']+V(0, 0, .03*o); p['hpitch'] = lerp(-12, 6, o); p['tail'] = .5*o; return dict(pose=p, wind=V(-11., 1.2, .4), crab=dict(out=1., claw=o, look=.1, ph=f*.8), **q)
    c.actor(fn); Cam(28, 4.).bake(c.fr, lambda f: rel(st(f), V(1.85, -3.10, .62)), lambda f: rel(st(f), V(.05, 0, 1.02)), shake=1.6, sfreq=.15, focus=lambda f: rel(st(f), V(.05, -.1, 1.2)))
@shot('finale')
def S39(c):
    """The end of the ramp. Everything slows down."""
    slow = .40; J = 34; E_ = clouds.END; v = 9.5
    def path(s):
        if s <= E_: return clouds.path(s)
        t = (s-E_)/v; sl0 = math.atan(.012*2*(E_-6)); vz = v*math.sin(sl0)+1.4; z0 = float(clouds.ramp_z(E_)); return V(E_+v*math.cos(sl0)*t, .35*t, z0+.03+vz*t-.5*3.4*t*t), .04*t, math.atan2(vz-3.4*t, v)+.03
    R = Ride(lambda f: E_+(f-J)/24.*slow*v, path, gear=3.2); st = lambda f: R.state(f)[0]['root']; W = clouds.build(c.fr); c.fog = W['fog']
    def fn(f):
        q, cr, M = R.state(f); p = R.body(f, cr, .5, -4.); face(p, f, (), **EMO['awe']); a = float(smooth(f, J+18, J+46)); b = float(smooth(f, J+46, J+74)); p['wingL'] = p['wingR'] = [('spread', 1.), ('up', .45+.55*float(smooth(f, J-6, J+16))*(1-a)+.2*b+.001), ('down', .55*a*(1-b)+.001)]; p['flap'] = -.5*float(smooth(f, J+18, J+30)*(1-smooth(f, J+40, J+50))); p['head'] = p['head']+V(.03, 0, .05); p['hpitch'] = 12.; p['tail'] = 1.; p['jaw'] = 5.; return dict(pose=p, wind=V(-9., .9, .6), crab=dict(out=1., claw=1., pitch=.2, ph=f*.3), **q)
    c.actor(fn, slow=slow); zc = float(clouds.ramp_z(E_-4.4)); Cam(30, 5.6).bake(c.fr, moving(V(E_-4.6, -1.05, zc+.42), V(E_-3.7, -.98, zc+.50), 105, 'lin'), lambda f: V(E_+7., lerp(-.05, .35, float(smooth(f, 1, 105))), lerp(1.75, 3.75, float(smooth(f, 4, 36)))-.20*float(smooth(f, 50, 90))), shake=.35, focus=lambda f: V(lerp(E_-1., E_+3.2, float(smooth(f, 1, 100))), 0, 2.))
    rng = np.random.default_rng(3); from pelican import blade
    for i in range(7):
        j = J-8+i*7; o0 = V(rng.uniform(-.2, .2), rng.uniform(-.8, .8), 1.35); w = rng.uniform(2., 5., 3); d0 = rng.uniform(-.5, .5, 3)
        def fe(f, j=j, o0=o0, w=w, d0=d0): t = max(0., (f-j)/24.*slow); P = rel(st(j), o0)+V(2.2*(1-math.exp(-1.6*t))/1.6, d0[1]*t, .55*t-.5*t*t)+.05*np.sin(w*t*2+d0*6); return (P if f > j else P+V(0, 0, -500)), Rx(w[0]*t*2)@Ry(w[1]*t*2+1.)@Rz(w[2]*t)
        loose_feather(c.fr, fe, .05+.05*rng.random())
@shot('finale')
def TITLE(c):
    W = clouds.build(c.fr, jetty=False); c.fog = W['fog']; flock(c.fr, lambda f: V(120+f*.20, 30-f*.11, 13.5+f*.012), 13, 1.35, 1.75, 30, heading=-.25)
    def fe(f): t = f/24.; ph = t*2.0+.4; return V(2.6+.02*t, .62-.13*t+.16*math.sin(ph), 1.02-.235*t+.05*(1-math.cos(2*ph))), Rz(.8+.5*math.sin(ph*.5))@Ry(.75*math.cos(ph))@Rx(.5*math.cos(ph*.8+.6))
    loose_feather(c.fr, fe, .13); keyarea(V(4.2, -1.2, 1.4), 26, (1., .66, .40), V(2.6, .3, .3), .8); Cam(34, 3.4).bake(c.fr, lambda f: V(0, 0, .02*f/24.), lambda f: V(100, 4., 13.5), shake=.12, focus=lambda f: V(2.65, 0, .3))

# ------------------------------------------------------------------ stinger
@shot('hill')
def S40(c):
    """Determination is not the same thing as speed."""
    from crab import Crab
    W = hill.build(c.fr); c.fog = W['fog']; stop, ding = 96, 105; s0 = -.55
    R = Ride(lambda f: s0+.012*f*.55+.045*math.sin(f*2*np.pi/30-.6), hill.path, gear=.62, wob_amp=.16, wob_f=.05); st = lambda f: R.state(f)[0]['root']; TF = 131
    def pose(f):
        q, cr, M = R.state(f); p = R.body(f, cr, 2.2, 21., 1.9); lk = float(smooth(f, 70, 80)*(1-smooth(f, TF-4, TF+2))); face(p, f, (30, 88, 116, TF), **emo(f, [(1, 'strain'), (72, 'tired'), (TF, 'fierce')], 7)); p['hyaw'] = -34*lk; p['hpitch'] = -14-10*lk; p['gyaw'] = lerp(0, -18+34*float(smooth(f, 74, 100)), lk); p['gpitch'] = -14*lk; p['jaw'] = 6+3*math.sin(f*.5); p['hroll'] = 5*math.sin(f*.21); p['ruffle'] = .15*abs(math.sin(cr)); return p, M, q
    def fn(f): p, M, q = pose(f); return dict(pose=p, wind=V(-.9, .5, 0), **q)
    c.actor(fn, crab=False); e = empty('walker'); C = Crab(e, c.A.bike['M']['brass'], walking=True); y = -1.60; k = 2.0
    X = lambda f: -.62+.0142*min(f, stop)-.0142*2.5*(1-math.exp(-max(0, f-stop)/2.5))*0.
    def cr(f): mv = f < stop; o = float(smooth(f, stop+2, stop+7)); t = max(0, f-ding); return dict(out=1., look=1.9*o, ph=min(f, stop)*1.15, claw=.95*float(smooth(f, ding+14, ding+20)*(1-smooth(f, 140, 146)))*(.7+.3*math.sin(f*.8)), blink=blink(f, (40, 101, 124)), pitch=.45*o), .017*float(smooth(f, ding-3, ding)*(1-smooth(f, ding+1, ding+7)))+(.0016*math.sin(t*2.6)*math.exp(-t/9.) if f >= ding else 0.)
    B = [C.build(**cr(f)[0]) for f in c.fr]; rig.attach_cache(C.body, np.array([b[0] for b in B]), c.fr[0]); rig.attach_cache(C.eye, np.array([b[2] for b in B]), c.fr[0]); rig.key_scalar(C.dome, 'location', 2, c.fr, [cr(f)[1] for f in c.fr]); sl = math.atan(hill.SL)
    def cm(f): M = np.eye(4); M[:3, :3] = Ry(-sl)*k; M[:3, 3] = V(X(f), y, float(hill.gz(X(f), y))+.024*k+.002*abs(math.sin(f*1.15))*(f < stop)); return M
    e.scale = (k,)*3
    rig.key_matrix(e, c.fr, [np.block([[Ry(-sl), cm(f)[:3, 3:]], [np.zeros((1, 3)), np.ones((1, 1))]]) for f in c.fr])
    Cam(25, 7.1).bake(c.fr, lambda f: V(.55, -3.50, .56), lambda f: V(.24, .0, .63), roll=0, shake=.12, focus=lambda f: lerp(V(-.1, -.15, 1.), V(X(f), y, .2), .35*float(smooth(f, 40, 70)*(1-smooth(f, 112, 122)))))
