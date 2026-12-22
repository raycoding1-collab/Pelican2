"""Ding: the hermit crab who lives in the bell."""
from core import *
def sph(c, r, nu=14, nv=18):
    th = np.linspace(.001, np.pi-.001, nu)[:, None]; ph = np.linspace(0, 2*np.pi, nv, endpoint=False)[None]
    return np.stack([np.sin(th)*np.cos(ph), np.sin(th)*np.sin(ph), np.cos(th)*np.ones_like(ph)], -1).reshape(-1, 3)*np.asarray(r)+np.asarray(c), [tuple(q) for q in grid_faces(nu, nv, True)[:, ::-1]]
class Crab:
    """pose(out, look yaw, blink, walk phase, claw) in bell-local space (z up, x forward). Dome radius .032."""
    def __init__(s, parent, brass, walking=False):
        s.w = walking; s.root = empty('crab', parent); t = np.linspace(0, 2*np.pi, 40, endpoint=False); a = np.linspace(0, 1, 18); R = .034
        prof = [(R*math.sin(x*np.pi/2)**.85*1.0, .026*math.cos(x*np.pi/2)**.9) for x in a]; prof += [(R*1.06, -.0015), (R*1.06, -.004), (R*.97, -.004)]+[(R*.93*math.sin(x*np.pi/2)**.85, .023*math.cos(x*np.pi/2)**.9-.002) for x in a[::-1]]
        pr = np.array(prof); v = np.stack([pr[:, :1]*np.cos(t)[None], pr[:, :1]*np.sin(t)[None], np.broadcast_to(pr[:, 1:], (len(pr), 40))], -1).reshape(-1, 3); s.dome = mesh_obj('dome', v, [tuple(q) for q in grid_faces(len(pr), 40, True)[:, ::-1]], brass); s.dome.parent = s.root
        kv, kf = merge([tube([V(0, 0, .024), V(0, 0, .031)], np.array([.0055, .0042]), 14), sph(V(0, 0, .031), .0042)]); k = mesh_obj('knob', kv, kf, brass); k.parent = s.dome
        def shell(nt, b):
            p = nt.tc('Object'); n = nt.noise(p, 90., 4.); nt.set(b.inputs['Base Color'], nt.mix(nt.rng(n, .35, .65), (.72, .17, .06), (.92, .42, .16))); nt.set(b.inputs['Normal'], nt.bump(nt.voro(p, 420.), .4, .0007))
        s.m = material('crab', shell, Roughness=.36, Subsurface_Weight=.12, Subsurface_Radius=(.01, .004, .002), Subsurface_Scale=.2); s.em = material('crabeye', None, Base_Color=(.004, .004, .005), Roughness=.05, Coat_Weight=1.)
        v, f, ve, fe = s.build(); s.body = mesh_obj('crabbody', v, f, s.m); s.body.parent = s.root; s.eye = mesh_obj('crabeyes', ve, fe, s.em); s.eye.parent = s.root
        if not walking:
            c, f = merge([tube([V(-.012, 0, -.030), V(-.004, 0, -.006)], .006, 10), tube([V(-.012, -.016, -.036), V(-.012, .016, -.036)], .012, 12), tube([V(0, 0, -.008), V(0, 0, .02)], .004, 8)]); k = mesh_obj('bellmount', c, f, brass); k.parent = parent
    def build(s, out=1., look=0., pitch=0., blink=0., ph=0., claw=0., lift=0.):
        P = []; o = out; hid = max(0., 1-o/.12); z0 = lerp(.010, -.006, o)+lift; x0 = lerp(.0, .020, o); P.append(sph(V(x0-.006, 0, z0), (.020, .017, .0105)))
        E = []; H = V(x0+.010, 0, z0+.003); Rl = Rz(look)@Ry(-pitch)
        for sd in (1, -1):
            top = H+Rl@V(.010, sd*.0085, lerp(.004, .023, o)+.001*math.sin(ph*2+sd)); P.append(tube(catmull([H+V(-.002, sd*.005, 0), lerp(H, top, .5)+V(.002, sd*.0015, 0), top], 8), np.linspace(.0026, .0019, 8), 9)); e = sph(top, (.0052, .0052, .0062*(1-.85*blink)+.0004)); E.append(e)
            P.append(tube(catmull([H+V(.004, sd*.002, 0), H+Rl@V(.022, sd*.010, .010+.002*math.sin(ph*3)), H+Rl@V(.036, sd*.020, .004+.004*math.sin(ph*2.3+sd))], 10), np.linspace(.0009, .0003, 10), 5))
            # claws: the left one is big
            k = 1.35 if sd > 0 else .9; b = H+V(-.002, sd*.012, -.004); el = b+V(.012*o, sd*.012, -.004+.012*claw*o); w = el+V(.013*o, -sd*.003, .003+.020*claw*o); P.append(tube(catmull([b, el, w], 9), np.linspace(.0036, .0046, 9)*k, 9)); d = nrm(V(1, -sd*.25, .15+1.5*claw)); P.append(sph(w+d*.007*k, V(.0085, .0052, .0068)*k)); up = nrm(np.cross(d, V(0, sd, 0)))*sd
            for g in (1, -1): P.append(tube(catmull([w+d*.010*k+up*g*.003*k, w+d*.018*k+up*g*(.0048+.002*claw)*k, w+d*.024*k+up*g*.0012*k], 8), np.linspace(.0036, .0006, 8)*k, 8))
            for i in range(3):
                a = D(60+34*i)*sd; f = ph+i*2.1+(0 if sd > 0 else np.pi); st = .006*math.sin(f); up_ = max(0, math.cos(f))*.006; r0 = V(x0-.006, 0, z0-.004)+V(math.cos(a)*.013, math.sin(a)*.013, 0); kn = r0+V(math.cos(a)*.017*o+st*.5, math.sin(a)*.019*o, .007+up_); ft = kn+V(math.cos(a)*.010*o+st, math.sin(a)*.011*o, -.020-(.0 if s.w else -.006)+up_*.6)
                P.append(tube(catmull([r0, kn, ft], 10), np.array([.0030, .0031, .0030, .0028, .0027, .0025, .0021, .0017, .0011, .0004]), 7))
        v, f = merge(P); ve, fe = merge(E); k = 1-.62*hid; c0 = V(-.004, 0, .010); return c0*hid+(v-c0*hid)*k, f, c0*hid+(ve-c0*hid)*k, fe
