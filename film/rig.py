"""Assembles bird + bike + crab, runs the cloth, bakes caches."""
import mathutils
from core import *
from pelican import Pelican, DEF, HIP, BB, CRANK
import bird_mats, bike as bikemod
from crab import Crab

def mat4(R, t): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
def xf(M, P): return P@M[:3, :3].T+M[:3, 3]
def key_matrix(o, frames, Ms):
    """bake object matrices as linear keys"""
    o.rotation_mode = 'QUATERNION'; prev = None; act = bpy.data.actions.new(o.name); o.animation_data_create().action = act; dat = []
    for M in Ms:
        l, q, s_ = mathutils.Matrix(M.tolist()).decompose()
        if prev and prev.dot(q) < 0: q.negate()
        prev = q; dat.append([*l, *q])
    dat = np.array(dat); fr = np.asarray(frames, float)
    for i in range(7):
        c = act.fcurves.new('location' if i < 3 else 'rotation_quaternion', index=i if i < 3 else i-3); c.keyframe_points.add(len(fr)); c.keyframe_points.foreach_set('co', np.stack([fr, dat[:, i]], 1).ravel())
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
        c.update()
    bind(o)
def bind(o):
    ad = o.animation_data
    if ad.action and ad.action.slots: ad.action_slot = ad.action.slots[0]
def key_scalar(o, path, idx, frames, vals):
    if not o.animation_data: o.animation_data_create()
    if not o.animation_data.action: o.animation_data.action = bpy.data.actions.new(o.name)
    c = o.animation_data.action.fcurves.new(path, index=idx); fr = np.asarray(frames, float); c.keyframe_points.add(len(fr)); c.keyframe_points.foreach_set('co', np.stack([fr, np.asarray(vals, float)], 1).ravel())
    for k in c.keyframe_points: k.interpolation = 'LINEAR'
    c.update(); bind(o)

class Cloth:
    """Scarf tail: verlet strip in world space with gusting wind and body collision."""
    def __init__(s, n=26, m=5, L=.62, W=.082):
        s.n, s.m = n, m; s.dl = L/(n-1); s.dw = W/(m-1); s.x = None
    def reset(s, A, T, B, dirn):
        i = np.arange(s.n)[:, None, None]*s.dl; j = (np.arange(s.m)-(s.m-1)/2)[None, :, None]*s.dw; s.x = A+i*nrm(dirn)+j*T; s.p = s.x.copy()
    def step(s, A, T, B, wind, spheres, t, dt=1/FPS, sub=10, damp=.985, g=9.8):
        x, p = s.x, s.p; h = dt/sub; jj = (np.arange(s.m)-(s.m-1)/2)[:, None]*s.dw; A0, T0 = s.pin if hasattr(s, 'pin') else (A, T); n = s.n
        for k in range(sub):
            a = (k+1)/sub; Ac = lerp(A0, A, a); Tc = nrm(lerp(T0, T, a)); tt = t+a*dt; v = (x-p)/h
            du = np.gradient(x, axis=0); dv = np.gradient(x, axis=1); N = nrm(np.cross(du, dv)); q = np.arange(n)[:, None]
            gust = 1+.38*np.sin(tt*9.1-q*.55)+.24*np.sin(tt*15.7-q*.9+1.3)+.18*np.sin(tt*5.3+q*.2); side = np.stack([0*q[..., None]*np.ones((1, s.m, 1)), (.24*np.sin(tt*11.3-q*.62)[..., None]*np.ones((1, s.m, 1))), (.20*np.sin(tt*13.1-q*.70+.7)[..., None]*np.ones((1, s.m, 1)))], -1)[..., 0, :]
            sp = np.linalg.norm(wind)+1e-6; w = wind*gust[..., None]+side*sp; rel = w-v; f = N*np.sum(rel*N, -1, keepdims=True)*4.2+rel*.75
            acc = f+V(0, 0, -g); xn = x+(x-p)*damp+acc*h*h; p = x; x = xn; ds = s.dl
            for it in range(9):
                x[0] = Ac+jj*Tc; x[1] = x[0]+(x[1]-x[0]); 
                for off in (0, 1):
                    for (a_, b_, L_) in ((x[off:-1:2], x[off+1::2], s.dl),):
                        d = b_-a_; l = np.linalg.norm(d, axis=-1, keepdims=True); c = d*(1-L_/np.maximum(l, 1e-6))*.5; a_ += c; b_ -= c
                    a_, b_ = x[:, off:-1:2], x[:, off+1::2]; d = b_-a_; l = np.linalg.norm(d, axis=-1, keepdims=True); c = d*(1-s.dw/np.maximum(l, 1e-6))*.5; a_ += c; b_ -= c
                d = x[2:]-x[:-2]; l = np.linalg.norm(d, axis=-1, keepdims=True); mn = 1.72*s.dl; c = np.where(l < mn, d*(1-mn/np.maximum(l, 1e-6))*.22, 0); x[:-2] += c; x[2:] -= c
                for c_, r_ in spheres:
                    d = x-c_; l = np.linalg.norm(d, axis=-1, keepdims=True); x = np.where(l < r_, c_+d/np.maximum(l, 1e-6)*r_, x)
        x[0] = A+jj*T; s.x, s.p = x, p; s.pin = (A, T); return x.copy()
    @staticmethod
    def mesh(x, thick=.0055, ku=4, kv=3):
        """smooth upsample + thickness, with rolled long edges and a fringe-ready end"""
        n, m, _ = x.shape
        a = np.stack([catmull(x[:, j], (n-1)*ku+1) for j in range(m)], 1); b = np.stack([catmull(a[i], (m-1)*kv+1) for i in range(a.shape[0])], 0); N = nrm(np.cross(np.gradient(b, axis=0), np.gradient(b, axis=1))); e = np.linspace(-1, 1, b.shape[1])[None, :, None]; th = thick*(1-.55*np.abs(e)**6)
        return np.vstack([(b+N*th).reshape(-1, 3), (b-N*th).reshape(-1, 3)]), b, N
    @staticmethod
    def topo(n=26, m=5, ku=4, kv=3):
        U, Vv = (n-1)*ku+1, (m-1)*kv+1; f = grid_faces(U, Vv); o = U*Vv; fs = [f[:, ::-1], f+o]; i = np.arange(U-1); L = i*Vv; Rr = i*Vv+Vv-1; fs += [np.stack([L, L+Vv, L+Vv+o, L+o], 1), np.stack([Rr+Vv, Rr, Rr+o, Rr+Vv+o], 1)]; j = np.arange(Vv-1); fs += [np.stack([j+1, j, j+o, j+1+o], 1), np.stack([(U-1)*Vv+j, (U-1)*Vv+j+1, (U-1)*Vv+j+1+o, (U-1)*Vv+j+o], 1)]
        u, v = np.meshgrid(np.arange(Vv)/(Vv-1), np.arange(U)/(U-1)); kn = np.stack([v*62., u*9., 0*u], -1).reshape(-1, 3); return np.vstack(fs), np.vstack([kn, kn])
N_FR = 18
def fringe(b):
    """tassels at the scarf end"""
    e = b[-1]; d = nrm(b[-1]-b[-4]); i = np.linspace(0, len(e)-1, N_FR); P = np.stack([np.interp(i, np.arange(len(e)), e[:, k]) for k in range(3)], 1); D_ = np.stack([np.interp(i, np.arange(len(e)), d[:, k]) for k in range(3)], 1); out = []; s = nrm(e[-1]-e[0])
    for k in range(N_FR):
        q = P[k]; pts = [q-D_[k]*.004, q+D_[k]*.018+s*.003*math.sin(k*5.), q+D_[k]*.036+s*.005*math.sin(k*3.1)+V(0, 0, -.003), q+D_[k]*.050+s*.006*math.sin(k*3.1)+V(0, 0, -.007)]; out.append(tube(catmull(pts, 7), [.0028, .0024, .0025, .0025, .0025, .0024, .0010], 6, cap=False)[0])
    return np.vstack(out)

def fuzz_object(name, n, K, mat, r0, coll=None):
    """hair as edge mesh -> curves (so a mesh cache can drive it)"""
    i = np.arange(n*K).reshape(n, K); e = np.stack([i[:, :-1], i[:, 1:]], -1).reshape(-1, 2); me = bpy.data.meshes.new(name); me.vertices.add(n*K); me.edges.add(len(e)); me.edges.foreach_set('vertices', e.astype(np.int32).ravel()); me.update(); me.attributes.new('rr', 'FLOAT', 'POINT').data.foreach_set('value', np.tile(np.array([1., .85, .6, .15])[:K], n).astype(np.float32)*r0*np.repeat(np.random.default_rng(1).uniform(.6, 1.2, n), K).astype(np.float32))
    o = link(bpy.data.objects.new(name, me), coll); g = bpy.data.node_groups.new('hair', 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); L = g.links.new
    go = g.nodes.new('NodeGroupOutput'); gi = g.nodes.new('GeometryNodeObjectInfo'); gi.inputs['Object'].default_value = o; mc = g.nodes.new('GeometryNodeMeshToCurve'); sr = g.nodes.new('GeometryNodeSetCurveRadius'); a = g.nodes.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT'; a.inputs['Name'].default_value = 'rr'; sm = g.nodes.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = mat
    L(gi.outputs['Geometry'], mc.inputs[0]); L(mc.outputs[0], sr.inputs['Curve']); L(a.outputs[0], sr.inputs['Radius']); L(sr.outputs[0], sm.inputs[0]); L(sm.outputs[0], go.inputs[0]); h = link(bpy.data.objects.new(name+'_h', bpy.data.hair_curves.new(name+'_h')), coll); h.data.materials.append(mat); m = h.modifiers.new('hair', 'NODES'); m.node_group = g; o.hide_render = True; return o

class Actor:
    """The hero. Call bake(frames, poseFn) once per chunk.
    poseFn(f) -> dict(pose=..., root=4x4, wind=vec, steer, wheel(rad), crank(rad), crab=dict, scarf=bool)"""
    def __init__(s, bike=True, crab=True, detail=1.0, scarf=True, fine=1):
        s.P = Pelican(detail); s.M = bird_mats.build_mats(); s.ob = {}; T = s.P.topo
        for k, t in T.items():
            n = t['f'].max()+1; at = dict(t.get('a', {}))
            if k == 'scarf': at['knit'] = np.stack([t['uv'][:, 0]*44, t['uv'][:, 1]*13, 0*t['uv'][:, 0]], -1)
            s.ob[k] = mesh_obj('pel_'+k, np.zeros((n, 3))+np.random.default_rng(0).random((n, 3))*.01, t['f'], s.M[k], uv=t.get('uv'), attrs=at)
        s.nf = len(s.P.f_r)//4+s.P.h_n; s.ob['fuzz'] = fuzz_object('pel_fuzz', s.nf, 4, s.M['fuzz'], .00030)
        for k in ('skull', 'pouch', 'lids', 'skin', 'bill', 'rim', 'leg', 'foot'): subsurf(s.ob[k], 1)
        for k in ('covert', 'finger', 'crest', 'brow', 'flight', 'tail', 'armcoat'):       # round feather outlines, even filling a 4K screen
            if k in s.ob: subsurf(s.ob[k], fine)
        s.bike = bikemod.build_bike() if bike else None; s.scarf = scarf; f, kn = Cloth.topo(); s.cl = [Cloth(), Cloth(L=.46)]
        if scarf:
            for i in (0, 1): s.ob[f'tail{i}'] = mesh_obj(f'scarf_tail{i}', np.random.default_rng(0).random((f.max()+1, 3)), f, s.M['scarf'], attrs=dict(knit=kn))
            ff = np.vstack([grid_faces(7, 6, True)+i*42 for i in range(N_FR*2)]); s.ob['fringe'] = mesh_obj('fringe', np.random.default_rng(0).random((N_FR*2*42, 3)), ff, s.M['scarf'], attrs=dict(knit=np.random.default_rng(0).random((N_FR*2*42, 3))*4))
        else: s.ob['scarf'].hide_render = True
        s.crab = Crab(s.bike['bell'], s.bike['M']['brass']) if (bike and crab) else None
    def bake(s, f0, f1, fn, start=None, preroll=36, slow=1., rolling=False):
        """bake frames f0-1..f1+1; cloth always simulated from `start` so any chunk reproduces the same motion"""
        start = f0 if start is None else start; fr = list(range(f0-1, f1+2)); out = {k: [] for k in s.ob}; bk = {k: [] for k in ('root', 'turn', 'wheelF', 'wheelR', 'crank', 'p1', 'p-1', 'chain')}; cr = {'body': [], 'eye': [], 'dome': []}; s.log = {}
        need = s.scarf; sim0 = start-preroll if need else f0-1
        for f in range(sim0, f1+2):
            q = fn(max(f, start-1) if f < start-1 else f)
            if rolling and f < start-1: q = dict(q); M = q['root'].copy(); M[:3, 3] += (f-start+1)*(fn(start)['root'][:3, 3]-M[:3, 3]); q['root'] = M      # already at speed while the scarf settles
            M = q['root']; full = f >= f0-1; p = q['pose']
            if full: o = s.P.pose(**p); g = s.P.g
            else: pp = dict(DEF); pp.update(p); g = s.P.body_grid(pp)
            if s.scarf:
                sph = [(xf(M, g['C'][i][None])[0], g['rad'][i]+.022) for i in (14, 20, 26, 31, 36, 40, 44, 50, 58)]
                if p.get('ground') is not None: pass
                for i, c in enumerate(s.cl):
                    A, T, B, rad = s.P.scarf_anchor(g, off=(0, 26)[i]); A, T, rad = xf(M, A[None])[0], M[:3, :3]@T, M[:3, :3]@rad
                    if c.x is None: c.reset(A, T, B, rad*.4+nrm(np.asarray(q['wind'])+V(0, 0, -2.)))
                    x = c.step(A, T, B, np.asarray(q['wind'], float), sph, f*slow/FPS, dt=slow/FPS); fl = q.get('floor')
                    if fl is not None: c.x[..., 2] = np.maximum(c.x[..., 2], fl+.008)
                    if full: v, b, N = Cloth.mesh(c.x); out[f'tail{i}'].append(v); out['fringe'].append(fringe(b))
                if full: a, b = out['fringe'].pop(), out['fringe'].pop(); out['fringe'].append(np.vstack([b, a]))
            if not full: continue
            for k in s.ob:
                if k in o: out[k].append(xf(M, o[k]))
            if s.bike:
                st = q.get('steer', 0.); bM = q.get('bike', M); bk['root'].append(bM); bk['turn'].append(mat4(Rz(st), V(0, 0, 0))); w = q.get('wheel', 0.); bk['wheelF'].append(q.get('wheelF', w)); bk['wheelR'].append(w); c = q.get('crank', 0.); bk['crank'].append(c)
                s.log[f] = dict(hp=xf(M, s.P.hp[None])[0], Rh=M[:3, :3]@s.P.Rh, root=bM); bk['chain'].append(bikemod.chain_verts(s.bike, -c/(2*np.pi)*36))
                if s.crab:
                    k = dict(q.get('crab', {})); dl = k.pop('dome', 0.); v, _, ve, _ = s.crab.build(**k); cr['body'].append(v); cr['eye'].append(ve); cr['dome'].append(dl)
            else: s.log[f] = dict(hp=xf(M, s.P.hp[None])[0], Rh=M[:3, :3]@s.P.Rh, root=M)
        for k, A in out.items():
            if A: attach_cache(s.ob[k], np.array(A), f0-1)
        if s.bike:
            b = s.bike; key_matrix(b['root'], fr, bk['root']); key_matrix(b['turn'], fr, bk['turn'])
            for k in ('wheelF', 'wheelR'): key_scalar(s.wheels()[k], 'rotation_euler', 1, fr, bk[k])
            key_scalar(b['crank'], 'rotation_euler', 1, fr, bk['crank'])
            for p, off in zip(b['ped'], (0., np.pi)): ck = np.array(bk['crank']); key_scalar(p, 'rotation_euler', 1, fr, -ck+np.radians(8+14*np.sin(ck+off+.6)))
            attach_cache(b['chain'], np.array(bk['chain']), f0-1)
            if s.crab: attach_cache(s.crab.body, np.array(cr['body']), f0-1); attach_cache(s.crab.eye, np.array(cr['eye']), f0-1); key_scalar(s.crab.dome, 'location', 2, fr, cr['dome'])
    def wheels(s):
        if not hasattr(s, '_w'):
            b = s.bike; r = bikemod.wheel('wr', b['M'], b['root']); r.location = bikemod.RW; f = bikemod.wheel('wf', b['M'], b['front']); f.location = bikemod.FW; s._w = dict(wheelF=f, wheelR=r)
            for w in (r, f):
                for c in w.children: c.cycles.motion_steps = 3
        return s._w
