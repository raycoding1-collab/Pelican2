from core import *; from env import *
import harbor
SD = V(1., .10, .085)
def billow(x, y):
    n = 0; a = 1.; t = 0; fx, fy = np.asarray(x)*.0085+3.1, np.asarray(y)*.0085+1.7; w = fbm(fx*.6, fy*.6, 3, 5)*1.6; fx, fy = fx+w, fy+w*.7
    for k in range(7): q = np.abs(2*noise2(fx, fy, 40+k*9)-1); n = n+a*(1-q)**1.6*0+a*(1-(1-np.minimum(q*1.25, 1))**2); t += a; a *= .52; fx, fy = fx*2.07+5.3, fy*2.07-2.2
    return n/t
def ramp_z(x): return np.where(np.asarray(x) < 0, -np.asarray(x)*.115, 0.)+np.where(np.asarray(x) > 6, .012*(np.maximum(np.asarray(x)-6, 0))**2, 0)
END = 15.
def path(s): z = float(ramp_z(s)); sl = math.atan(float(ramp_z(s+.3)-ramp_z(s-.3))/.6); return V(s, 0, z+.03), 0., sl
def build(frames, jetty=True, sd=SD, disc=26., low=True):
    def cl(nt, b):
        p = nt.geo('Position'); n = nt.noise(p, .05, 10., .62); nt.set(b.inputs['Normal'], nt.bump(n, .9, 7.)); t = nt.n('ShaderNodeBsdfTranslucent', None, Color=(1., .86, .74, 1)); return nt.n('ShaderNodeMixShader', None, i0=.45, i1=b.outputs[0], i2=t.outputs[0]).outputs[0]
    cm = material('cloudsea', cl, Base_Color=(.93, .91, .92), Roughness=1., Specular_IOR_Level=0.); big = lambda X, Y: -46+30*billow(X, Y)+34*(fbm(X*.0022, Y*.0022, 4, 3)-.5)+26*smooth(np.hypot(X-500, Y-160), 260, 0)*fbm(X*.01, Y*.01, 4, 8)
    terrain('cloudsea', big, -500, 9000, -4200, 4200, 1500, 1300, cm, warp=lambda u, v: (.0526+np.where(u < .12, (u-.12)*.44, ((np.maximum(u-.12, 0))/.88)**2.1*.9474), .5+.5*np.sign(v-.5)*np.abs(2*v-1)**2.0))
    def far(X, Y): r = np.hypot(X-3800, Y+1500); r2 = np.hypot(X-5200, Y-2300); return -160+np.maximum(560*np.exp(-(r/620)**1.3), 700*np.exp(-(r2/760)**1.3))*(.62+.7*ridged(X*.0016, Y*.0016, 8, 4))
    from mountain import snow_mat; terrain('islands', far, 2200, 7200, -3200, 4200, 560, 700, snow_mat(.72, (.72, .74, .82)))
    sky((.10, .20, .44), (1., .56, .34), sd, (1., .50, .20), 1.15, 6., disc, .99978, [dict(scale=.40, cover=.50, soft=.26, col=(1., .62, .46), shade=(.36, .30, .46), height=.09, stretch=2.6, edge=3., seed=14), dict(scale=1.8, cover=.44, soft=.4, col=(1., .76, .58), shade=(.55, .42, .52), height=.18, stretch=3.6, edge=1.8, seed=3, alpha=.6)], strength=.92, curve=.40); sun(sd, 5.0, (1., .60, .32), .9); M = {}
    if jetty:
        M['deck'] = harbor.wood('deck', (.20, .15, .11), (.44, .35, .26), 0, False); M['post'] = harbor.wood('post', (.15, .11, .08), (.32, .24, .17), 0, False); rng = np.random.default_rng(3); it = []; x = -46.
        while x < END: w = rng.uniform(.15, .20); z = float(ramp_z(x+w/2)); sl = math.atan(float(ramp_z(x+.3)-ramp_z(x-.3))/.6); it.append((V(x+w/2, rng.normal(0, .03), z-.03), V(w-.014, 2.5+rng.uniform(-.12, .12)+.25*(rng.random() < .1), .055), Ry(-sl)@Rz(rng.normal(0, .012)))); x += w
        harbor.boxes('deck', it, M['deck'], .007); it = []
        for a in np.arange(-46, END-.3, 2.6):
            for y in (-1.05, 1.05): z = float(ramp_z(a)); it.append((V(a, y, z-4.6), V(.20, .20, 9.0), Rx(-.045*np.sign(y)))); it.append((V(a+1.3, y*.98, float(ramp_z(a+1.3))-.17), V(2.75, .15, .20), Ry(-math.atan(float(ramp_z(a+1.6)-ramp_z(a+1.))/.6))))
            it.append((V(a, 0, z-.9), V(.14, 2.6, .14), Rx(.42))); it.append((V(a, 0, z-.30), V(.16, 2.5, .18), None)); it.append((V(a+1.3, .0, z-2.6), V(3.4, .12, .14), Ry(.85)))
        harbor.boxes('trestle', it, M['post'], .012, 4)
        # the headland it is built from
        from coast import grass_mat, grass_proto
        def hg(X, Y): e = smooth(-X, -1.-3*fbm(Y*.11, 0*Y+2, 4, 5), 9.); return -120*(1-e)+e*(np.where(X < 0, -X*.115, 0)-.55-1.6*smooth(np.abs(Y), 1.2, 7)*fbm(X*.09, Y*.09, 5, 7)-np.maximum(np.abs(Y)-9, 0)**1.15*.55)+(ridged(X*.05, Y*.05, 7, 9)-.4)*10*(1-e)*e*4
        def gm(nt, b): p = nt.geo('Position'); up = nt.sep(nt.geo('Normal'))[2]; n = nt.noise(p, .8, 9., .62); g = nt.mix(nt.rng(n, .35, .65), (.075, .10, .025), (.26, .21, .06)); r = nt.mix(nt.noise(nt.vm('MULTIPLY', p, (.5, .5, 2.)), .8, 9., .66), (.05, .042, .04), (.26, .20, .16)); nt.set(b.inputs['Base Color'], nt.mix(nt.rng(up, .62, .78), r, g)); nt.set(b.inputs['Normal'], nt.bump(n, .9, .2))
        terrain('head', hg, -90, 6, -46, 46, 620, 560, material('headland', gm, Roughness=.9)); gp = [grass_proto(f'cg{i}', grass_mat('cgrass', (.04, .05, .015), (.26, .27, .07), (.62, .46, .16)), 44, (.16, .44), .15, i+3) for i in range(2)]; N = 30000; X = rng.uniform(-60, -1.5, N); Y = rng.normal(0, 6, N); Z = hg(X, Y); ok = Z > (-X*.115-5.); n = int(ok.sum()); instance_on('hgrass', np.stack([X, Y, Z], 1)[ok], np.stack([rng.normal(0, .1, n), .25+rng.normal(0, .1, n), rng.uniform(0, 6.28, n)], 1), rng.uniform(.7, 1.6, n), gp, rng.integers(0, 2, n))
    return dict(M=M, sun=sd, fog=dict(density=.00030, height=190., base=-60., color=(.60, .47, .56), sun_color=(1.7, .92, .46), sun_dir=sd, sun_pow=5., strength=.88, start=18.))
