"""Shared helpers: maths, mesh building, mesh caches, materials, analytic fog."""
import bpy, math, os, struct, tempfile
import numpy as np

FPS = 24
CACHE = os.environ.get('PEL_CACHE', os.path.join(tempfile.gettempdir(), 'pelcache'))
os.makedirs(CACHE, exist_ok=True)
@__import__('atexit').register
def _tidy():                                  # caches are only for this process
    for f in os.listdir(CACHE):
        if f.endswith(f'_{os.getpid()}.pc2'): os.remove(os.path.join(CACHE, f))

# ---------------------------------------------------------------- maths
def V(*a): return np.array(a, dtype=float)
def nrm(v, axis=-1):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=axis, keepdims=True)
    return v / np.maximum(n, 1e-9)
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return np.minimum(np.maximum(x, a), b)
def smooth(x, a=0., b=1.):
    t = clamp((np.asarray(x, float) - a) / (b - a)); return t * t * (3 - 2 * t)
def rot(axis, ang):
    axis = nrm(np.asarray(axis, float)); x, y, z = axis; c, s = math.cos(ang), math.sin(ang); C = 1 - c
    return np.array([[c+x*x*C, x*y*C-z*s, x*z*C+y*s], [y*x*C+z*s, c+y*y*C, y*z*C-x*s], [z*x*C-y*s, z*y*C+x*s, c+z*z*C]])
def Rx(a): return rot((1, 0, 0), a)
def Ry(a): return rot((0, 1, 0), a)
def Rz(a): return rot((0, 0, 1), a)
D = math.radians

def bezier(p0, p1, p2, p3, t):
    t = np.asarray(t)[:, None]; m = 1 - t
    return m**3*p0 + 3*m*m*t*p1 + 3*m*t*t*p2 + t**3*p3
def catmull(P, n):
    P = np.asarray(P, float); k = len(P)
    Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    u = np.linspace(0, k-1-1e-9, n); i = u.astype(int); t = (u-i)[:, None]
    a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)

class Track:
    """Keyframed scalar/vector: list of (frame, value[, ease]). Ease in/out by default."""
    def __init__(s, keys):
        if not isinstance(keys, (list, tuple)) or not isinstance(keys[0], (list, tuple)): keys = [(0, keys)]
        s.k = [(k[0], np.asarray(k[1], float), k[2] if len(k) > 2 else 'io') for k in keys]
    def __call__(s, f):
        k = s.k
        if f <= k[0][0]: return k[0][1]
        for a, b in zip(k, k[1:]):
            if f <= b[0]:
                t = (f-a[0])/max(b[0]-a[0], 1e-6); e = b[2]
                if e == 'io': t = t*t*(3-2*t)
                elif e == 'in': t = t*t
                elif e == 'out': t = 1-(1-t)**2
                elif e == 'back': c = 1.9; t = 1+(c+1)*(t-1)**3+c*(t-1)**2
                elif e == 'hold': t = 0 if t < 1 else 1
                return a[1]+(b[1]-a[1])*t
        return k[-1][1]

def vnoise1(x, seed=0):
    """Smooth 1-D value noise in [-1,1]."""
    x = np.asarray(x, float); i = np.floor(x); t = x-i; t = t*t*t*(t*(t*6-15)+10)
    h = lambda n: np.modf(np.abs(np.sin(n*127.1+seed*311.7)*43758.5453))[0]*2-1
    return h(i)*(1-t)+h(i+1)*t
def fbm1(x, seed=0, o=3): return sum(vnoise1(np.asarray(x)*2**k, seed+k*7)*.5**k for k in range(o))/1.6

def _hash2(ix, iy, seed):
    n = (ix.astype(np.int64)*374761393 + iy.astype(np.int64)*668265263 + seed*2147483647) & 0xffffffff
    n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; n = n ^ (n >> 16)
    return (n & 0xffffff)/float(0xffffff)
def noise2(x, y, seed=0):
    x = np.asarray(x, float); y = np.asarray(y, float)
    ix, iy = np.floor(x), np.floor(y); u, v = x-ix, y-iy
    u = u*u*u*(u*(u*6-15)+10); v = v*v*v*(v*(v*6-15)+10)
    a, b = _hash2(ix, iy, seed), _hash2(ix+1, iy, seed); c, d = _hash2(ix, iy+1, seed), _hash2(ix+1, iy+1, seed)
    return (a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
def fbm(x, y, o=5, seed=0, gain=.5, lac=2.03):
    s = 0; a = 1.; n = 0
    for k in range(o):
        s = s+a*noise2(x, y, seed+k*17); n += a; a *= gain; x, y = x*lac+13.7, y*lac-7.1
    return s/n
def ridged(x, y, o=5, seed=0, gain=.5, lac=2.03):
    s = 0; a = 1.; n = 0; w = 1.
    for k in range(o):
        r = 1-np.abs(2*noise2(x, y, seed+k*17)-1); r = r*r*w; w = clamp(r*1.6)
        s = s+a*r; n += a; a *= gain; x, y = x*lac+3.3, y*lac+9.1
    return s/n

# ---------------------------------------------------------------- scene / objects
def scene(): return bpy.context.scene
def link(o, coll=None): (coll or scene().collection).objects.link(o); return o
def mesh_obj(name, verts, faces, mat=None, smooth_=True, uv=None, attrs=None, edges=(), coll=None):
    me = bpy.data.meshes.new(name); verts = np.asarray(verts, np.float32)
    if isinstance(faces, np.ndarray) and faces.ndim == 2 and len(faces):
        n, k = faces.shape
        me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.ravel())
        me.loops.add(n*k); me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
        me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n*k, k, dtype=np.int32))
        me.update(calc_edges=True); me.validate(verbose=False)
    else:
        me.from_pydata(verts.tolist(), [tuple(e) for e in edges], [tuple(f) for f in faces]); me.update()
    if smooth_ and len(me.polygons): me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    if uv is not None:
        l = me.uv_layers.new(name='UVMap'); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
        l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        if a.ndim == 1: me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', a)
        else: me.attributes.new(k, 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', a.ravel())
    if mat: me.materials.append(mat)
    return link(bpy.data.objects.new(name, me), coll)

def grid_faces(nu, nv, wrap=False, off=0):
    """Quads for a nu x nv vertex grid (u major). wrap joins v."""
    i = np.arange(nu-1)[:, None]; j = np.arange(nv if wrap else nv-1)[None]
    a = i*nv+j; b = i*nv+(j+1) % nv; c = (i+1)*nv+(j+1) % nv; d = (i+1)*nv+j
    return np.stack([np.broadcast_to(x, (nu-1, j.shape[1])) for x in (a, b, c, d)], -1).reshape(-1, 4)+off
def tube(path, r, n=12, up=(0, 0, 1), cap=True):
    P = np.asarray(path, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,))
    T = nrm(np.gradient(P, axis=0)); U = np.asarray(up, float)-T*(T@np.asarray(up, float))[:, None]
    bad = np.linalg.norm(U, axis=1) < 1e-3; U[bad] = np.cross(T[bad], (0, 1, 0.01)); U = nrm(U); S = np.cross(T, U)
    a = np.linspace(0, 2*np.pi, n, endpoint=False)
    v = P[:, None]+r[:, None, None]*(np.cos(a)[None, :, None]*S[:, None]+np.sin(a)[None, :, None]*U[:, None])
    v = v.reshape(-1, 3); f = [tuple(q) for q in grid_faces(m, n, True)]
    if cap:
        f += [tuple(range(n))[::-1], tuple(range((m-1)*n, m*n))]
    return v, f
def merge(parts):
    vs, fs, o = [], [], 0
    for v, f in parts:
        vs.append(np.asarray(v)); fs += [tuple(int(i)+o for i in q) for q in f]; o += len(v)
    return np.vstack(vs), fs
def box(c, s, R=None, bevel=0):
    v = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])*np.asarray(s, float)
    if R is not None: v = v@np.asarray(R).T
    return v+np.asarray(c, float), [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def bevel(o, w, seg=2, ang=35):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = D(ang); m.harden_normals = False
    return o
def subsurf(o, r=2):
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = r; return o
def empty(name, parent=None):
    o = bpy.data.objects.new(name, None); link(o); o.parent = parent; return o

# ---------------------------------------------------------------- caches
def write_pc2(path, frames, start):
    """frames: (T, N, 3) float array; linear in between, so Cycles gets true deformation blur."""
    A = np.asarray(frames, np.float32)
    with open(path, 'wb') as f:
        f.write(struct.pack('<12siiffi', b'POINTCACHE2\0', 1, A.shape[1], float(start), 1.0, A.shape[0])); f.write(A.tobytes())
def attach_cache(o, frames, start):
    p = os.path.join(CACHE, f'{o.name}_{os.getpid()}.pc2'); write_pc2(p, frames, 0)
    m = o.modifiers.new('cache', 'MESH_CACHE'); m.cache_format = 'PC2'; m.filepath = p; m.frame_start = start
    m.interpolation = 'LINEAR'; m.time_mode = 'FRAME'; m.play_mode = 'SCENE'; m.deform_mode = 'OVERWRITE'
    o.modifiers.move(len(o.modifiers)-1, 0)
    return m

# ---------------------------------------------------------------- shader graph sugar
class NT:
    """Tiny expression layer over a node tree."""
    def __init__(s, tree): s.t = tree
    def n(s, typ, props=None, **inp):
        n = s.t.nodes.new(typ)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in inp.items():
            k2 = k.replace('_', ' '); key = int(k[1:]) if k[0] == 'i' and k[1:].isdigit() else k2
            s.set(n.inputs[key], v)
        return n
    def set(s, sock, v):
        if v is None: return
        if hasattr(v, 'is_output') or isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], sock)
        else:
            if sock.type == 'RGBA' and len(v) == 3: v = (*v, 1)
            sock.default_value = v
    def m(s, op, a, b=None, c=None, clamp=False):
        n = s.t.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)): s.set(n.inputs[i], v)
        return n.outputs[0]
    def vm(s, op, a, b=None, scale=None):
        n = s.t.nodes.new('ShaderNodeVectorMath'); n.operation = op; s.set(n.inputs[0], a); s.set(n.inputs[1], b)
        if scale is not None: s.set(n.inputs['Scale'], scale)
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; n.clamp_factor = True
        s.set(n.inputs[0], f); s.set(n.inputs[6], a); s.set(n.inputs[7], b); return n.outputs[2]
    def ramp(s, f, stops, interp='LINEAR'):
        n = s.t.nodes.new('ShaderNodeValToRGB'); n.color_ramp.interpolation = interp; e = n.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for el, (p, c) in zip(e, stops):
            el.position = p; el.color = (*c, 1) if hasattr(c, '__len__') and len(c) == 3 else (c if hasattr(c, '__len__') else (c, c, c, 1))
        s.set(n.inputs[0], f); return n.outputs[0]
    def rng(s, v, a, b, c=0., d=1., smooth=False):
        n = s.t.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if smooth else 'LINEAR'
        for i, x in enumerate((v, a, b, c, d)): s.set(n.inputs[i], x)
        return n.outputs[0]
    def noise(s, vec=None, scale=5., detail=4., rough=.5, dist=0., out=0, dims='3D', w=None):
        n = s.t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = dims; s.set(n.inputs['Vector'], vec)
        s.set(n.inputs['Scale'], scale); s.set(n.inputs['Detail'], detail); s.set(n.inputs['Roughness'], rough); s.set(n.inputs['Distortion'], dist)
        if w is not None: s.set(n.inputs['W'], w)
        return n.outputs[out]
    def voro(s, vec=None, scale=5., feature='F1', out='Distance', rand=1.):
        n = s.t.nodes.new('ShaderNodeTexVoronoi'); n.feature = feature; s.set(n.inputs['Vector'], vec); s.set(n.inputs['Scale'], scale)
        s.set(n.inputs['Randomness'], rand); return n.outputs[out]
    def attr(s, name, out='Fac'):
        n = s.t.nodes.new('ShaderNodeAttribute'); n.attribute_name = name; return n.outputs[out]
    def tc(s, out='Object'): return s.t.nodes.new('ShaderNodeTexCoord').outputs[out]
    def geo(s, out='Position'): return s.t.nodes.new('ShaderNodeNewGeometry').outputs[out]
    def sep(s, v):
        n = s.t.nodes.new('ShaderNodeSeparateXYZ'); s.set(n.inputs[0], v); return n.outputs
    def comb(s, x=0., y=0., z=0.):
        n = s.t.nodes.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)): s.set(n.inputs[i], v)
        return n.outputs[0]
    def bump(s, h, strength=.3, dist=.01, normal=None):
        n = s.t.nodes.new('ShaderNodeBump'); s.set(n.inputs['Height'], h); s.set(n.inputs['Strength'], strength); s.set(n.inputs['Distance'], dist)
        s.set(n.inputs['Normal'], normal); return n.outputs[0]

def material(name, build=None, **bsdf):
    """Principled material; build(nt, bsdf_node) may wire extra nodes and return a replacement shader socket."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree); b = m.node_tree.nodes['Principled BSDF']
    for k, v in bsdf.items(): nt.set(b.inputs[k.replace('_', ' ')], v)
    r = build(nt, b) if build else None
    if r is not None: m.node_tree.links.new(r, m.node_tree.nodes['Material Output'].inputs['Surface'])
    return m
def emission(name, color, strength=1.):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = NT(m.node_tree)
    e = nt.n('ShaderNodeEmission', None, Color=color, Strength=strength)
    m.node_tree.links.new(e.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface']); return m

# ---------------------------------------------------------------- analytic fog (noise-free, DOF/motion-blur correct)
def fog_group(p):
    """p: density, height (falloff m), base (z), color, sun_color, sun_dir, sun_pow, start, max"""
    g = bpy.data.node_groups.new('Fog', 'ShaderNodeTree')
    g.interface.new_socket('Shader', in_out='INPUT', socket_type='NodeSocketShader')
    g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader')
    nt = NT(g); gi = g.nodes.new('NodeGroupInput'); go = g.nodes.new('NodeGroupOutput')
    lp = g.nodes.new('ShaderNodeLightPath'); cam = g.nodes.new('ShaderNodeCameraData')
    pos = nt.geo('Position'); inc = nt.geo('Incoming')
    z = nt.sep(pos)[2]; vz = nt.m('MULTIPLY', nt.sep(inc)[2], -1.)        # view ray z
    dist = nt.m('MAXIMUM', nt.m('SUBTRACT', cam.outputs['View Distance'], p.get('start', 0.)), 0.)
    # integral of exp(-(z-base)/H) along the ray
    H = p.get('height', 30.); dz = nt.m('MULTIPLY', vz, cam.outputs['View Distance'])
    k = nt.m('DIVIDE', dz, H); ka = nt.m('MAXIMUM', nt.m('ABSOLUTE', k), 1e-3)
    k2 = nt.m('MULTIPLY', ka, nt.m('SIGN', nt.m('ADD', k, 1e-6)))
    dens_end = nt.m('EXPONENT', nt.m('MINIMUM', nt.m('DIVIDE', nt.m('SUBTRACT', p.get('base', 0.), z), H), 2.))
    integ = nt.m('DIVIDE', nt.m('SUBTRACT', nt.m('EXPONENT', nt.m('MINIMUM', k2, 12.)), 1.), k2)
    tau = nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('MULTIPLY', dist, p['density']), dens_end), integ)
    fac = nt.m('MINIMUM', nt.m('SUBTRACT', 1., nt.m('EXPONENT', nt.m('MULTIPLY', tau, -1.))), p.get('max', 1.))
    fac = nt.m('MULTIPLY', fac, lp.outputs['Is Camera Ray'])
    sd = nrm(p.get('sun_dir', (0, 0, 1)))
    ca = nt.m('MAXIMUM', nt.m('MULTIPLY', nt.vm('DOT_PRODUCT', inc, tuple(-sd)), 1.), 0.)
    sc = p.get('sun_color', p['color'])
    if 'warm' in p:                            # light that changes during the shot: keyed per frame, never per chunk
        from env import anim_socket; w = nt.t.nodes.new('ShaderNodeValue'); w.name = 'warm'; anim_socket(g, 'nodes["warm"].outputs[0].default_value', *p['warm']); sc = nt.mix(w.outputs[0], sc, p['sun_color2'])
    col = nt.mix(nt.m('POWER', ca, p.get('sun_pow', 6.)), p['color'], sc)
    em = nt.n('ShaderNodeEmission', None, Color=col, Strength=p.get('strength', 1.))
    mx = nt.n('ShaderNodeMixShader', None, i0=fac, i1=gi.outputs[0], i2=em)
    g.links.new(mx.outputs[0], go.inputs[0]); return g
def apply_fog(p, skip=()):
    g = fog_group(p)
    for m in bpy.data.materials:
        if not m.use_nodes or m.name.startswith('NF_') or m.name in skip: continue
        out = next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].links: continue
        src = out.inputs['Surface'].links[0].from_socket
        # fog is an emission term seen by camera rays only: without this Cycles would treat every triangle of every
        # fogged mesh as a lamp and waste nearly all of its light samples (and time) on them
        def lit(q):
            if q.type == 'EMISSION': return True
            if q.type == 'BSDF_PRINCIPLED': e, c_ = q.inputs['Emission Strength'], q.inputs['Emission Color']; return bool(e.links) or (e.default_value > .5 and (bool(c_.links) or max(c_.default_value[:3]) > 0))
            return False
        if m.name.startswith('roguew') or not any(lit(q) for q in m.node_tree.nodes): m.cycles.emission_sampling = 'NONE'
        n = m.node_tree.nodes.new('ShaderNodeGroup'); n.node_tree = g
        m.node_tree.links.new(src, n.inputs[0]); m.node_tree.links.new(n.outputs[0], out.inputs['Surface'])

# ---------------------------------------------------------------- scattering via geometry nodes
REALIZE = [9.0e6]                              # polygons we may still merge into one mesh (memory budget of a 16 GB runner)
def instance_on(name, pts, rots, scales, protos, idx=None, coll=None):
    """Instance prototype objects on points. rots: euler xyz (N,3). protos hidden from render.
    Overlapping instances are slow to trace, so while memory allows they are merged into one mesh: same geometry, about 2x faster."""
    pts = np.asarray(pts, np.float32); N = len(pts); obs = []
    if idx is None: idx = np.zeros(N, int)
    for k, pr in enumerate(protos):
        s = np.asarray(idx) == k
        if not s.any(): continue
        o = mesh_obj(f'{name}_{k}', pts[s], [], None, attrs={'rot': np.asarray(rots, np.float32)[s], 'scl': np.broadcast_to(np.asarray(scales, np.float32), (N,))[s], 'iid': np.random.default_rng(k).random(int(s.sum()))}, coll=coll)
        g = bpy.data.node_groups.new('inst', 'GeometryNodeTree')
        g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
        gi = g.nodes.new('NodeGroupInput'); go = g.nodes.new('NodeGroupOutput'); L = g.links.new
        oi = g.nodes.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = pr; oi.inputs['As Instance'].default_value = True
        ip = g.nodes.new('GeometryNodeInstanceOnPoints'); L(gi.outputs[0], ip.inputs['Points']); L(oi.outputs['Geometry'], ip.inputs['Instance'])
        a = g.nodes.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT_VECTOR'; a.inputs['Name'].default_value = 'rot'
        e = g.nodes.new('FunctionNodeEulerToRotation'); L(a.outputs[0], e.inputs[0]); L(e.outputs[0], ip.inputs['Rotation'])
        b = g.nodes.new('GeometryNodeInputNamedAttribute'); b.data_type = 'FLOAT'; b.inputs['Name'].default_value = 'scl'
        L(b.outputs[0], ip.inputs['Scale']); np_ = int(s.sum())*len(pr.data.polygons)
        if len(pts[s]) > 60 and np_ <= REALIZE[0]:
            REALIZE[0] -= np_; rz = g.nodes.new('GeometryNodeRealizeInstances'); L(ip.outputs[0], rz.inputs[0]); L(rz.outputs[0], go.inputs[0])
            for m_ in pr.data.materials:                       # per-instance random number travels along as an attribute
                if m_ and m_.use_nodes:
                    for nd in [q for q in m_.node_tree.nodes if q.type == 'OBJECT_INFO']:
                        at = m_.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'iid'
                        for l in list(nd.outputs['Random'].links): m_.node_tree.links.new(at.outputs['Fac'], l.to_socket)
        else: L(ip.outputs[0], go.inputs[0]); print(f'INSTANCED {name} {len(pts[s])} x {len(pr.data.polygons)}')
        m = o.modifiers.new('inst', 'NODES'); m.node_group = g; obs.append(o)
        pr.hide_render = True; pr.hide_viewport = True
    return obs
