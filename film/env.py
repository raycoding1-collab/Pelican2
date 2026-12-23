"""World building blocks: skies, sea, terrain, particles, lights, camera."""
import mathutils
from core import *
from core import _hash2

# ---------------------------------------------------------------- sky (all shader: infinite resolution at 4K)
def sky(zen, hor, sun_dir, sun_col=(1, .6, .3), glow=1.0, glow_pow=8., disc=0., disc_size=.9999, clouds=None, stars=None, strength=1., low=None, curve=.45, sat_mist=None, warm=None):
    """clouds: list of dict(scale, cover, soft, col, shade, height, detail, stretch, drift, seed, edge)"""
    w = bpy.data.worlds.new('sky'); scene().world = w; w.use_nodes = True; nt = NT(w.node_tree); bg = w.node_tree.nodes['Background']
    d = nt.tc('Generated'); d = nt.vm('NORMALIZE', d); x, y, z = nt.sep(d); sd = nrm(sun_dir); ca = nt.m('MAXIMUM', nt.vm('DOT_PRODUCT', d, tuple(sd)), 0.)
    h = nt.m('POWER', nt.m('MAXIMUM', z, 0.), curve); col = nt.mix(h, hor, zen)
    if low is not None: col = nt.mix(nt.rng(z, -.02, .0, 1., 0.), col, low)
    wn = None
    if warm: wn = w.node_tree.nodes.new('ShaderNodeValue'); wn.name = 'warm'; anim_socket(w.node_tree, 'nodes["warm"].outputs[0].default_value', *warm['key']); glow = nt.m('ADD', glow, nt.m('MULTIPLY', wn.outputs[0], warm['glow']))
    g1 = nt.m('MULTIPLY', nt.m('POWER', ca, glow_pow), glow); band = nt.m('EXPONENT', nt.m('MULTIPLY', nt.m('ABSOLUTE', z), -5.)); g2 = nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('POWER', ca, glow_pow*9), 1.3), glow)
    g = nt.m('ADD', nt.m('MULTIPLY', g1, nt.m('ADD', .35, band)), g2); col = nt.mix(1., col, nt.vm('SCALE', sun_col, scale=g), 'ADD')
    if stars:
        st = stars; acc = None
        for sc, th, br in ((70., .085, 4.2), (170., .13, 1.5), (380., .19, .60)):
            v = nt.t.nodes.new('ShaderNodeTexVoronoi'); nt.set(v.inputs['Vector'], d); v.inputs['Scale'].default_value = sc; r = nt.sep(v.outputs['Color'])[0]
            s_ = nt.m('MULTIPLY', nt.rng(v.outputs['Distance'], 0., th*(.35 if sc < 100 else .6), 1., 0., True), nt.m('MULTIPLY', nt.m('POWER', r, 6.), br*9)); tw = nt.ramp(nt.sep(v.outputs['Color'])[1], [(0, (.65, .78, 1)), (.6, (1, 1, 1)), (1, (1, .78, .55))])
            q = nt.vm('SCALE', tw, scale=s_); acc = q if acc is None else nt.vm('ADD', acc, q)
        # milky way: a noisy great-circle band
        n = nrm(st.get('mw_n', (.55, .35, .75))); b = nt.vm('DOT_PRODUCT', d, tuple(n)); wob = nt.noise(d, 2.2, 5., .55); b2 = nt.m('ADD', b, nt.m('MULTIPLY', nt.m('SUBTRACT', wob, .5), .28)); core_ = nt.m('EXPONENT', nt.m('MULTIPLY', nt.m('MULTIPLY', b2, b2), -26.))
        dust = nt.rng(nt.noise(d, 5.5, 9., .62, .4), .36, .62); fine = nt.noise(d, 60., 6., .7); lane = nt.m('EXPONENT', nt.m('MULTIPLY', nt.m('POWER', nt.m('ADD', b2, .015), 2.), -420.)); mw = nt.m('MULTIPLY', core_, nt.m('MULTIPLY', nt.m('ADD', .20, dust), nt.m('ADD', .55, fine)))
        mw = nt.m('MULTIPLY', mw, nt.m('SUBTRACT', 1., nt.m('MULTIPLY', lane, .75))); mw = nt.m('POWER', mw, 1.35); mc = nt.mix(dust, (.30, .42, .95), (.95, .84, .80)); acc = nt.vm('ADD', acc, nt.vm('SCALE', mc, scale=nt.m('MULTIPLY', mw, st.get('mw', .5))))
        fade = nt.rng(z, .0, .22); acc = nt.vm('SCALE', acc, scale=nt.m('MULTIPLY', fade, st.get('gain', 1.))); col = nt.vm('ADD', col, acc)
    for c in (clouds or []):
        zz = nt.m('MAXIMUM', nt.m('ADD', z, c.get('height', .06)), .012); px, py = nt.m('DIVIDE', x, zz), nt.m('DIVIDE', y, zz); se = c.get('seed', 0)*17.3; st = c.get('stretch', 1.); dr = c.get('drift', (0, 0, 0))
        if len(dr) == 3 and hasattr(dr[2], 'default_value'): pass
        P = nt.comb(nt.m('ADD', px, se), nt.m('MULTIPLY', nt.m('ADD', py, se), st), se); sc = c['scale']
        wv = nt.vm('SCALE', nt.noise(P, sc*1.7, 3., out=1), scale=c.get('warp', .35)/sc); P = nt.vm('ADD', P, wv)
        f = nt.noise(P, sc, c.get('detail', 9.), c.get('rough', .56)); off = tuple(np.array([sd[0], sd[1], 0])*c.get('soff', .22)/sc/max(.35, np.linalg.norm(sd[:2]))); f2 = nt.noise(nt.vm('ADD', P, off), sc, 5., c.get('rough', .56))
        cv = c['cover']; dn = nt.rng(f, 1-cv, 1-cv+c['soft'], 0., 1., True); sh = nt.rng(nt.m('SUBTRACT', f2, f), -.10, .10); body = nt.rng(f, 1-cv, 1-cv+c['soft']*2.2)
        ed = nt.m('MULTIPLY', nt.m('POWER', ca, c.get('edge_pow', 5.)), nt.m('SUBTRACT', 1., nt.m('MULTIPLY', body, .85)))
        eg = c.get('edge', 1.5) if wn is None else nt.m('ADD', c.get('edge', 1.5), nt.m('MULTIPLY', wn.outputs[0], warm['edge']))
        cc = nt.mix(nt.m('MULTIPLY', nt.m('ADD', nt.m('MULTIPLY', sh, .65), nt.m('MULTIPLY', body, .45)), 1.), c['col'], c['shade']); cc = nt.mix(1., cc, nt.vm('SCALE', sun_col, scale=nt.m('MULTIPLY', ed, eg)), 'ADD')
        a = nt.m('MULTIPLY', dn, nt.m('MULTIPLY', nt.rng(z, c.get('z0', .005), c.get('z1', .10), 0., 1., True), c.get('alpha', 1.))); col = nt.mix(a, col, cc)
    if disc: col = nt.vm('ADD', col, nt.vm('SCALE', sun_col, scale=nt.m('MULTIPLY', nt.rng(nt.vm('DOT_PRODUCT', d, tuple(sd)), disc_size, disc_size+(1-disc_size)*.35, 0., 1., True), disc)))
    nt.set(bg.inputs[0], col); bg.inputs[1].default_value = strength; w.cycles.sampling_method = 'MANUAL'; w.cycles.sample_map_resolution = 512; return w
def bake_sky(w=4096, spp=2, view=None):
    """Recomputing the procedural sky (cloud noise, stars) for every sample is most of the cost of many shots, so it is painted once per job:
      - light bouncing around the scene reads a 4096 px panorama;
      - the camera reads a window covering exactly what it sees in these frames, painted finer than the final picture (view = output width);
      - whatever falls outside that window still gets the exact shader."""
    import tempfile, os
    wd = scene().world; t = wd.node_tree if wd and wd.use_nodes else None
    if t is None or not wd.name.startswith('sky'): return False
    bg = t.nodes['Background']; SP, WP = 'nodes["Background"].inputs[1].default_value', 'nodes["warm"].outputs[0].default_value'; cur = {q.data_path: q for q in t.animation_data.action.fcurves} if t.animation_data else {}
    if set(cur)-{SP, WP}: return False
    for q in cur.values(): q.mute = True
    st0 = bg.inputs[1].default_value; bg.inputs[1].default_value = 1.; out = next(n for n in t.nodes if n.type == 'OUTPUT_WORLD'); starry = any(n.type == 'TEX_VORONOI' for n in t.nodes)
    sc = bpy.data.scenes.new('skybake'); sc.world = wd; cd = bpy.data.cameras.new('pano'); cd.type = 'PANO'; cd.panorama_type = 'EQUIRECTANGULAR'; co = bpy.data.objects.new('pano', cd); sc.collection.objects.link(co); sc.camera = co
    B = mathutils.Matrix(((0, 0, -1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); r = sc.render; r.engine = 'CYCLES'; r.use_motion_blur = False; r.use_compositing = r.use_sequencer = False
    c = sc.cycles; c.device = 'CPU'; c.use_adaptive_sampling = c.use_denoising = False; c.pixel_filter_type = 'BOX'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'Standard'
    nt = NT(t); tmp = tempfile.mkdtemp(); warm = (0., 1.) if WP in cur else (None,)                      # the sky is linear in 'warm': two pictures cover every state
    def paint(tag, W_, H_, az, n, box=None):
        co.matrix_world = mathutils.Matrix.Rotation(az, 4, 'Z')@B; r.resolution_x, r.resolution_y = W_, H_; c.samples = n; r.use_border = r.use_crop_to_border = box is not None; I = []
        if box: r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = box[0]/W_, box[1]/W_, box[2]/H_, box[3]/H_
        for v in warm:
            if v is not None: t.nodes['warm'].outputs[0].default_value = v
            r.filepath = os.path.join(tmp, f'{tag}{v}.exr'); bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(r.filepath); im.colorspace_settings.name = 'Linear Rec.709'; im.pack(); os.remove(r.filepath); I.append(im)
        return I
    def shade(I, mk):
        E = [mk(im) for im in I]; b = t.nodes.new('ShaderNodeBackground'); t.links.new(E[0] if len(E) == 1 else nt.mix(t.nodes['warm'].outputs[0], E[0], E[1]), b.inputs[0]); b.inputs[1].default_value = st0
        if SP in cur: k_ = [tuple(p.co) for p in cur[SP].keyframe_points]; anim_socket(t, f'nodes["{b.name}"].inputs[1].default_value', [a for a, _ in k_], [q for _, q in k_])
        return b
    def env_(im): e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = im; return e.outputs[0]
    seen = bg; win = None
    if view and Cam.last:                                              # which directions does the camera look in?
        D_ = []; cam = Cam.last; a = np.linspace(-1, 1, 13); gx, gy = np.meshgrid(a*1.04, a*1.06*1608/3840)
        for f, M in cam.M.items(): L_ = cam.L.get(f, cam.c.lens); d = nrm(np.stack([gx, gy, np.full(gx.shape, -L_/18.)], -1).reshape(-1, 3))@M[:3, :3].T; D_.append(d)
        D_ = np.concatenate(D_); mid = D_.mean(0); az0 = math.atan2(mid[1], mid[0]); az = (np.arctan2(D_[:, 1], D_[:, 0])-az0+np.pi) % (2*np.pi)-np.pi; el = np.arcsin(np.clip(D_[:, 2], -1, 1)); lens = max([cam.c.lens]+list(cam.L.values()))
        e0, e1 = (0., np.abs(el).max()) if starry else (max(el.min(), -.02), el.max()); e0 -= .006; e1 += .012; a0, a1 = az.min()-.012, az.max()+.012; dens = view*lens/36.
        for ov in (1.7, 1.5, 1.3):
            W_ = int(math.ceil(2*np.pi*dens*ov/2)*2); H_ = W_//2; x0, x1 = int((.5-a1/(2*np.pi))*W_), int((.5-a0/(2*np.pi))*W_)+1; y0, y1 = int((.5+e0/np.pi)*H_), int((.5+e1/np.pi)*H_)+1
            if W_ <= 65000 and (x1-x0)*(y1-y0) <= 45e6: win = (x0, x1, y0, y1); break
        if win and (np.degrees(np.abs(el).max()) > 72 or y1-y0 < 16 or a1-a0 > 2.6): win = None
        if win:
            I = paint('win', W_, H_, az0, 10 if starry else 2, win); d = nt.vm('NORMALIZE', nt.tc('Generated')); ca, sa = math.cos(az0), math.sin(az0); x_, y_, z_ = nt.sep(d)
            u = nt.m('SUBTRACT', .5, nt.m('DIVIDE', nt.m('ARCTAN2', nt.vm('DOT_PRODUCT', d, (-sa, ca, 0.)), nt.vm('DOT_PRODUCT', d, (ca, sa, 0.))), 2*np.pi)); v_ = nt.m('ADD', .5, nt.m('DIVIDE', nt.m('ARCSINE', z_), np.pi))
            U = nt.m('DIVIDE', nt.m('SUBTRACT', nt.m('MULTIPLY', u, float(W_)), float(x0)), float(x1-x0)); V_ = nt.m('DIVIDE', nt.m('SUBTRACT', nt.m('MULTIPLY', v_, float(H_)), float(y0)), float(y1-y0)); q = nt.comb(U, V_, 0.); eps = .0008
            def flat(im): e = t.nodes.new('ShaderNodeTexImage'); e.image = im; e.extension = 'EXTEND'; e.interpolation = 'Linear'; t.links.new(q, e.inputs[0]); return e.outputs[0]
            inside = nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('GREATER_THAN', U, eps), nt.m('LESS_THAN', U, 1-eps)), nt.m('MULTIPLY', nt.m('GREATER_THAN', V_, eps), nt.m('LESS_THAN', V_, 1-eps)))
            seen = nt.n('ShaderNodeMixShader', None, i0=inside, i1=bg.outputs[0], i2=shade(I, flat).outputs[0])
    b2 = shade(paint('all', w, w//2, 0., spp), env_); os.rmdir(tmp); bpy.data.scenes.remove(sc); bpy.data.objects.remove(co); bg.inputs[1].default_value = st0
    for q_ in t.animation_data.action.fcurves if cur else (): q_.mute = False
    lp = t.nodes.new('ShaderNodeLightPath'); k = nt.m('MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']) if starry else lp.outputs['Is Camera Ray']          # stars mirrored on the salt flat stay sharp as well
    mx = nt.n('ShaderNodeMixShader', None, i0=k, i1=b2.outputs[0], i2=seen.outputs[0]); t.links.new(mx.outputs[0], out.inputs['Surface']); return f'window {win[1]-win[0]}x{win[3]-win[2]} x{ov}' if win else True
def sun(direction, energy, color, angle=.7):
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.color = color; l.angle = D(angle); o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = mathutils.Vector(nrm(direction).tolist()).to_track_quat('Z', 'Y').to_euler(); return o
def lamp(p, e, col, r=.05, kind='POINT', tgt=None, size=1., spot=45., blend=.5):
    l = bpy.data.lights.new('lamp', kind); l.energy = e; l.color = col
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = r
    if kind == 'SPOT': l.spot_size = D(spot); l.spot_blend = blend
    o = link(bpy.data.objects.new('lamp', l)); o.location = p
    if tgt is not None: o.rotation_euler = (mathutils.Vector(tuple(tgt))-mathutils.Vector(tuple(p))).to_track_quat('-Z', 'Y').to_euler()
    return o

# ---------------------------------------------------------------- camera
class Cam:
    last = None
    def __init__(s, lens=40, fstop=None):
        c = bpy.data.cameras.new('cam'); s.o = link(bpy.data.objects.new('cam', c)); s.c = c; scene().camera = s.o; c.lens = lens; c.sensor_width = 36; c.clip_start = .02; c.clip_end = 60000; s.f = fstop
        if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.aperture_blades = 9; c.dof.aperture_ratio = 1.35
    def bake(s, frames, pos, tgt, roll=0., shake=0., focus=None, lens=None, seed=1, sfreq=.055):
        """pos,tgt: f->vec. Hand-held feel is layered low-frequency noise."""
        fr = list(frames); Ms = []; L = []; Fo = []
        def view(f):
            p = np.asarray(pos(f), float); t = np.asarray(tgt(f), float); d = np.linalg.norm(t-p); k = shake(f) if callable(shake) else shake
            n = np.array([fbm1(f*sfreq, seed+i*11, 4) for i in range(6)]); p = p+n[:3]*k*.5*min(d*.04, .3); t = t+n[3:]*k*d*.045
            q = (mathutils.Vector((t-p).tolist())).to_track_quat('-Z', 'Y'); r = roll(f) if callable(roll) else roll; q = q@mathutils.Quaternion((0, 0, 1), D(r+n[0]*k*1.2)); M = np.eye(4); M[:3, :3] = np.array(q.to_matrix()); M[:3, 3] = p; return M, p
        s.view = view; s.lens = lens or (lambda f: s.c.lens)
        for f in fr:
            M, p = view(f); Ms.append(M)
            if lens: L.append(lens(f))
            if focus: Fo.append(np.linalg.norm(np.asarray(focus(f), float)-p) if np.ndim(focus(f)) else focus(f))
        from rig import key_matrix, key_scalar
        key_matrix(s.o, fr, Ms)
        if L: key_scalar(s.c, 'lens', 0, fr, L) if False else s._ks('lens', fr, L)
        if Fo: s._ks('dof.focus_distance', fr, Fo)
        s.M = dict(zip(fr, Ms)); s.L = dict(zip(fr, L)); Cam.last = s
    def _ks(s, path, fr, v):
        c = s.c
        if not c.animation_data: c.animation_data_create()
        if not c.animation_data.action: c.animation_data.action = bpy.data.actions.new('camdata')
        q = c.animation_data.action.fcurves.new(path); q.keyframe_points.add(len(fr)); q.keyframe_points.foreach_set('co', np.stack([np.asarray(fr, float), np.asarray(v, float)], 1).ravel())
        for k in q.keyframe_points: k.interpolation = 'LINEAR'
        q.update(); c.animation_data.action_slot = c.animation_data.action.slots[0]
def follow(st, frames, off, e, col, tgt, size=.8):
    """area light rigged to the rider: off/tgt are in his space, st(f) -> 4x4"""
    import rig; o = lamp((0, 0, 0), e, col, kind='AREA', size=size, tgt=(1, 0, 0)); Ms = []
    for f in frames:
        M = st(f); a, b = rig.xf(M, np.array([off, tgt], float)); q = mathutils.Vector((b-a).tolist()).to_track_quat('-Z', 'Y').to_matrix(); K = np.eye(4); K[:3, :3] = np.array(q); K[:3, 3] = a; Ms.append(K)
    rig.key_matrix(o, frames, Ms); return o
def anim_light(o, frames, vals):
    l = o.data; l.animation_data_create().action = bpy.data.actions.new('le'); q = l.animation_data.action.fcurves.new('energy'); q.keyframe_points.add(len(frames)); q.keyframe_points.foreach_set('co', np.stack([np.asarray(frames, float), np.asarray(vals, float)], 1).ravel()); [setattr(k_, 'interpolation', 'LINEAR') for k_ in q.keyframe_points]; q.update(); l.animation_data.action_slot = l.animation_data.action.slots[0]
def anim_socket(tree, sock_path, frames, vals):
    if not tree.animation_data: tree.animation_data_create()
    if not tree.animation_data.action: tree.animation_data.action = bpy.data.actions.new('ns')
    q = tree.animation_data.action.fcurves.new(sock_path); q.keyframe_points.add(len(frames)); q.keyframe_points.foreach_set('co', np.stack([np.asarray(frames, float), np.asarray(vals, float)], 1).ravel())
    for k in q.keyframe_points: k.interpolation = 'LINEAR'
    q.update(); tree.animation_data.action_slot = tree.animation_data.action.slots[0]

# ---------------------------------------------------------------- terrain
def terrain(name, hf, x0, x1, y0, y1, nx, ny, mat, warp=None, attrs=None):
    """grid heightfield; warp maps (u,v in 0..1) -> denser sampling where it matters"""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing='ij')
    if warp: u, v = warp(u, v)
    X, Y = x0+(x1-x0)*u, y0+(y1-y0)*v; Z = hf(X, Y)
    P = np.stack([X, Y, Z], -1).reshape(-1, 3) if not isinstance(Z, tuple) else np.stack(Z, -1).reshape(-1, 3); f = grid_faces(nx, ny); a = {k: g(X, Y, Z).ravel() for k, g in (attrs or {}).items()}
    return mesh_obj(name, P, f, mat, attrs=a)

# ---------------------------------------------------------------- sea
def sea(res=14, size=60, rep=(3, 3), wave=.6, chop=.9, wind=12., align=.4, wdir=0., t0=1., speed=1., mat=None, z=0., depth=200., seed=0, frames=None, foam=True, small=.02, foam_cov=0., loc=(0, 0)):
    o = mesh_obj('sea', [(0, 0, 0), (1, 0, 0), (0, 1, 0)], [(0, 1, 2)], mat); m = o.modifiers.new('o', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x, m.repeat_y = rep; m.resolution = m.viewport_resolution = res; m.spatial_size = size; m.size = 1.; m.wave_scale = wave; m.choppiness = chop; m.wind_velocity = wind; m.wave_alignment = align; m.wave_direction = wdir; m.random_seed = seed; m.depth = depth; m.wave_scale_min = small
    if foam: m.use_foam = True; m.foam_layer_name = 'foam'; m.foam_coverage = foam_cov
    f0, f1 = frames[0], frames[-1]; m.time = t0; o.animation_data_create().action = bpy.data.actions.new('sea'); q = o.animation_data.action.fcurves.new('modifiers["o"].time'); q.keyframe_points.add(2); q.keyframe_points.foreach_set('co', [f0, t0+f0/FPS*speed, f1, t0+f1/FPS*speed]); q.extrapolation = 'LINEAR'
    for k in q.keyframe_points: k.interpolation = 'LINEAR'
    q.update(); o.animation_data.action_slot = o.animation_data.action.slots[0]; o.location = (loc[0]-size*rep[0]/2, loc[1]-size*rep[1]/2, z); o.data.polygons[0].use_smooth = True; return o
def water_mat(deep=(.006, .022, .030), shallow=(.02, .10, .11), rough=.06, bump=.35, bscale=2.2, foam=0., sss=0.):
    def b(nt, bs):
        p = nt.geo('Position'); n1 = nt.noise(p, bscale, 6., .62); n2 = nt.noise(p, bscale*7, 3., .6); h = nt.m('ADD', n1, nt.m('MULTIPLY', n2, .18)); cam = nt.t.nodes.new('ShaderNodeCameraData').outputs['View Distance']; k = nt.rng(cam, 5., 260., 1., .12); nt.set(bs.inputs['Normal'], nt.bump(h, nt.m('MULTIPLY', k, bump), .08)); nt.set(bs.inputs['Roughness'], nt.rng(cam, 5., 700., rough, min(.34, rough*3.4)))
        lw = nt.t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; c = nt.mix(lw.outputs['Facing'], shallow, deep)
        if foam:
            fa = nt.attr('foam'); fn = nt.noise(p, 5., 9., .68); w = nt.rng(nt.m('ADD', nt.m('MULTIPLY', fa, foam), nt.m('MULTIPLY', nt.m('SUBTRACT', fn, .5), 1.5)), .45, .85, 0., 1., True); c = nt.mix(w, c, (.72, .78, .80)); nt.set(bs.inputs['Roughness'], nt.mix(w, (rough,)*3, (.8,)*3))
        nt.set(bs.inputs['Base Color'], c)
    return material('water', b, IOR=1.333, Specular_IOR_Level=.5)

# ---------------------------------------------------------------- particles: position functions baked into one mesh
def particles(name, frames, posfn, base_v, base_f, mat, coll=None, attrs=None):
    """posfn(f) -> (centres (N,3), rot (N,3,3) or None, scale (N,)). One mesh, true motion blur."""
    fr = list(frames); out = []; bv = np.asarray(base_v, float)
    for f in fr:
        c, R, s_ = posfn(f); q = bv[None]*np.broadcast_to(np.asarray(s_), (len(c),))[:, None, None] if R is None else np.einsum('nij,kj->nki', R, bv)*np.broadcast_to(np.asarray(s_), (len(c),))[:, None, None]; out.append((c[:, None]+q).reshape(-1, 3))
    N = len(out[0])//len(bv); F = np.array([[j+i*len(bv) for j in q] for i in range(N) for q in base_f]) if len(set(map(len, base_f))) == 1 else [tuple(j+i*len(bv) for j in q) for i in range(N) for q in base_f]
    o = mesh_obj(name, out[0]+np.random.default_rng(0).random((len(out[0]), 3))*1e-4, F, mat, attrs={'pid': np.repeat(np.random.default_rng(2).random(N), len(bv)), **(attrs or {})}, coll=coll)
    from rig import attach_cache; attach_cache(o, np.array(out), fr[0]); return o
OCTA = (np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1.]]), np.array([[0, 2, 4], [2, 1, 4], [1, 3, 4], [3, 0, 4], [2, 0, 5], [1, 2, 5], [3, 1, 5], [0, 3, 5]]))
def euler_mats(a):
    cx, cy, cz = np.cos(a).T; sx, sy, sz = np.sin(a).T
    return np.stack([np.stack([cy*cz, sx*sy*cz-cx*sz, cx*sy*cz+sx*sz], -1), np.stack([cy*sz, sx*sy*sz+cx*cz, cx*sy*sz-sx*cz], -1), np.stack([-sy, sx*cy, cx*cy], -1)], 1)
def lens_zone(r):
    """a clear zone that travels with the camera baked last"""
    M = Cam.last.M; lo, hi = min(M), max(M); return lambda f: M[min(max(f, lo), hi)][:3, 3], r
def clear_view(n, prefix, depth, hmax, spread=.32, margin=.05):
    """no tuft of `prefix` stands between the camera baked last and its subject: those that reach into the picture nearer than `depth` metres are sunk into the ground.
    Looks at all n frames of the shot, so every separately rendered piece gets the same grass."""
    c = Cam.last; tot = 0; vw = [(c.view(f)[0], c.lens(f)/36) for f in range(0, n+2)]; hv = 1608/3840/2
    off = np.array([(a, b, t) for a in (-1, 0, 1) for b in (-1, 0, 1) for t in np.linspace(.1, 1, 9)])*(spread, spread, hmax)
    for o in [o for o in bpy.data.objects if o.name.startswith(prefix+'_')]:
        m = len(o.data.vertices); co = np.zeros(m*3, np.float32); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); at = o.data.attributes['scl']; sc = np.zeros(m, np.float32); at.data.foreach_get('value', sc); bad = np.zeros(m, bool)
        for M, L in vw:
            i = np.where((np.linalg.norm(co[:, :2]-M[:2, 3], axis=1) < depth+1.2) & ~bad)[0]
            if not len(i): continue
            Z = (co[i, None]+off[None]*sc[i, None, None]-M[:3, 3])@M[:3, :3]; d = -Z[..., 2]; dd = np.maximum(d, .02)
            bad[i] |= (((d > .02) & (d < depth) & (abs(Z[..., 0])/dd*L < .5+margin) & (abs(Z[..., 1])/dd*L < hv+margin)) | (np.linalg.norm(Z, axis=2) < .22)).any(1)
        sc[bad] = 1e-3; at.data.foreach_set('value', sc); o.data.update(); tot += int(bad.sum())
    print('CLEAR', prefix, tot, 'tufts', flush=True)
def snowfall(frames, center, box_, n, vel=(-.4, .2, -1.1), size=(.004, .011), swirl=.25, seed=5, mat=None, emit=0., lens=None):
    """periodic box of flakes around `center(f)`; none within `lens` = (camera position fn, radius)"""
    rng = np.random.default_rng(seed); p0 = rng.random((n, 3)); ph = rng.random((n, 3))*6.28; sz = rng.uniform(*size, n); vk = rng.uniform(.7, 1.3, n)[:, None]; bx = np.asarray(box_, float); vel = np.asarray(vel, float)
    def fn(f):
        t = f/FPS; q = p0*bx+vel*vk*t+swirl*np.sin(ph+t*np.array([1.3, 1.7, .9])*1.6); c = np.asarray(center(f) if callable(center) else center, float); q = (q-c+bx/2) % bx+c-bx/2
        e = np.min(np.minimum(q-(c-bx/2), c+bx/2-q)/bx, axis=1); return q, None, sz*smooth(e, 0, .03)*(1. if lens is None else np.linalg.norm(q-np.asarray(lens[0](f)), axis=1) > lens[1])
    m = mat or material('flake', None, Base_Color=(.95, .96, 1.), Roughness=.6, Emission_Color=(.8, .88, 1., 1), Emission_Strength=emit); return particles('snow', frames, fn, OCTA[0], OCTA[1], m)
def rainfall(frames, center, box_, n, vel=(-1.5, .5, -9.), length=.16, r=.0011, seed=8, mat=None, lens=None):
    """periodic box of streaks around `center(f)`; none that pass within `lens` = (camera position fn, radius)"""
    rng = np.random.default_rng(seed); p0 = rng.random((n, 3)); bx = np.asarray(box_, float); vel = np.asarray(vel, float); d = nrm(vel); a = nrm(np.cross(d, (0, 1, .1))); b = np.cross(d, a); bv = np.array([a*r, (-.5*a+.866*b)*r, (-.5*a-.866*b)*r]); bv = np.vstack([bv-d*length/2, bv+d*length/2]); sk = rng.uniform(.6, 1.25, n)
    def fn(f):
        c = np.asarray(center(f) if callable(center) else center, float); q = p0*bx+vel*sk[:, None]*f/FPS; q = (q-c+bx/2) % bx+c-bx/2; e = np.min(np.minimum(q-(c-bx/2), c+bx/2-q)/bx, axis=1); k = sk*(e > .02)
        if lens is not None:
            o = np.asarray(lens[0](f))-q; s = np.clip(o@d, -length, length+.2); k = k*(np.linalg.norm(o-s[:, None]*d, axis=1) > lens[1])
            # a drop that jumps to the other side of the box must not be seen sweeping across
            cell = lambda g: np.floor((p0*bx+vel*sk[:, None]*g/FPS-np.asarray(center(g) if callable(center) else center, float)+bx/2)/bx); j = cell(f); k = k*np.all(j == cell(f-1), axis=1)*np.all(j == cell(f+1), axis=1)
        return q, None, k
    m = mat or material('rain', None, Base_Color=(.8, .85, .9), Roughness=.05, Transmission_Weight=.0, Alpha=.32, Specular_IOR_Level=1., Emission_Color=(.6, .7, .85, 1), Emission_Strength=.03); o = particles('rain', frames, fn, bv, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], m); o.visible_shadow = o.visible_diffuse = False; return o      # glassy threads: seen and mirrored, but they do not shade the scene

# ---------------------------------------------------------------- props
def beam_mat(name, col, strength, falloff=1.4):
    """additive light shaft: UV.x across, UV.y along"""
    m = bpy.data.materials.new('NF_'+name); m.use_nodes = True; nt = NT(m.node_tree); m.node_tree.nodes.remove(m.node_tree.nodes['Principled BSDF']); uv = nt.t.nodes.new('ShaderNodeUVMap').outputs[0]; x, y, _ = nt.sep(uv)
    a = nt.m('POWER', nt.m('SINE', nt.m('MULTIPLY', x, math.pi)), 1.6); b = nt.m('POWER', nt.m('SUBTRACT', 1., y), falloff); n = nt.noise(nt.vm('MULTIPLY', nt.geo('Position'), (1, 1, .3)), .9, 4.); e = nt.n('ShaderNodeEmission', None, Color=col, Strength=nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('MULTIPLY', a, b), nt.rng(n, .25, .75, .45, 1.2)), strength)); t = nt.n('ShaderNodeBsdfTransparent')
    ad = nt.n('ShaderNodeAddShader', None, i0=e.outputs[0], i1=t.outputs[0]); m.node_tree.links.new(ad.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface']); return m
def cone_beam(name, length, r0, r1, mat, parent=None, planes=1):
    """soft headlight / lighthouse beam: open cone, fresnel-softened by UV profile"""
    n = 48; a = np.linspace(0, 2*np.pi, n+1); t = np.linspace(0, 1, 12)[:, None]; r = r0+(r1-r0)*t; v = np.stack([np.broadcast_to(length*t, (12, n+1)), r*np.cos(a), r*np.sin(a)], -1).reshape(-1, 3); uv = np.stack([np.full((12, n+1), .5), np.broadcast_to(t, (12, n+1))], -1).reshape(-1, 2); o = mesh_obj(name, v, grid_faces(12, n+1), mat, uv=uv); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; o.parent = parent; return o
def cone_mat(name, col, strength, falloff=1.6):
    m = bpy.data.materials.new('NF_'+name); m.use_nodes = True; nt = NT(m.node_tree); m.node_tree.nodes.remove(m.node_tree.nodes['Principled BSDF']); y = nt.sep(nt.t.nodes.new('ShaderNodeUVMap').outputs[0])[1]; g = nt.t.nodes.new('ShaderNodeNewGeometry'); f = nt.m('ABSOLUTE', nt.vm('DOT_PRODUCT', g.outputs['Normal'], g.outputs['Incoming'])); e = nt.n('ShaderNodeEmission', None, Color=col, Strength=nt.m('MULTIPLY', nt.m('MULTIPLY', nt.m('POWER', f, 2.6), nt.m('POWER', nt.m('SUBTRACT', 1., y), falloff+.6)), strength)); t = nt.n('ShaderNodeBsdfTransparent'); ad = nt.n('ShaderNodeAddShader', None, i0=e.outputs[0], i1=t.outputs[0]); m.node_tree.links.new(ad.outputs[0], m.node_tree.nodes['Material Output'].inputs['Surface']); return m
def flock(frames, path, n=11, scale=1., gap=1.6, flapT=26, mat=None, seed=4, heading=0., sp=1.1, lead=None, detail=.35, dirv=(1, 0, 0)):
    """V of flying pelicans; the real bird mesh (no hair) in a flap cycle"""
    from pelican import Pelican; P = Pelican(detail, 3); rng = np.random.default_rng(seed); import bird_mats; M = bird_mats.build_mats() if mat is None else None; parts = ('skin', 'coat', 'skull', 'bill', 'rim', 'pouch', 'flight', 'covert', 'arm', 'armcoat', 'tail', 'leg', 'foot'); K = 24; cyc = {k: [] for k in parts}
    for i in range(K):
        a = 2*np.pi*i/K; u = .5+.5*math.sin(a); w = [('spread', 1.), ('up', max(0, u*1.5-.55)), ('down', max(0, (1-u)*1.25-.55))]; o = P.pose(hip=V(0, 0, -.02*math.sin(a-.6)), pitch=6., head=V(.44, 0, .055), hpitch=-4., neck0=1.5, neck1=1.2, wingL=w, wingR=w, flap=-math.cos(a)*.8, footL=(V(-.42, .05, -.03), -70, 0), footR=(V(-.42, -.05, -.03), -70, 0), tail=.0)
        for k in parts: cyc[k].append(o[k]-V(0, 0, 0))
    row = []; k = 0
    for i in range(n): s_ = 1 if i % 2 else -1; r = (i+1)//2; row.append(V(-r*gap*sp, s_*r*gap*.72, rng.uniform(-.12, .12))+rng.normal(0, .10, 3))
    ph = rng.random(n)*K; Rz_ = Rz(heading); fr = list(frames); objs = []
    for k_ in parts:
        out = []
        for f in fr:
            c = np.asarray(path(f), float); vs = []
            for i in range(n):
                q = (ph[i]*.6-row[i][0]*2.2+f*K/flapT) % K; a = int(q); t = q-a; v = cyc[k_][a]*(1-t)+cyc[k_][(a+1) % K]*t; vs.append((v+row[i]+V(0, 0, .05*math.sin(f*.05+i)))@Rz_.T*scale+c)
            out.append(np.vstack(vs))
        T = P.topo[k_]; nv = T['f'].max()+1; F = np.vstack([T['f']+i*nv for i in range(n)]); at = {kk: np.tile(vv, (n,)+(1,)*(np.ndim(vv)-1)) for kk, vv in T.get('a', {}).items()}
        o = mesh_obj('flock_'+k_, out[0]+np.random.default_rng(0).random(out[0].shape)*1e-3, F, mat or M[k_], uv=np.tile(T['uv'], (n, 1)) if 'uv' in T else None, attrs=at); from rig import attach_cache; attach_cache(o, np.array(out), fr[0]); objs.append(o)
    return objs
def loose_feather(frames, fn, L=.12, mat=None):
    """fn(f)->(pos, R) hero feather"""
    from pelican import blade; import bird_mats; m = mat or bird_mats.feather_mat('heroF', bird_mats.WHITE, bird_mats.CHAR); nx, ny = 24, 9; x, y, w = blade(nx, ny, 'flight'); W = L*.13; v = np.stack([np.broadcast_to((x-.45)[:, None]*L, (nx, ny)), y[None]*w[:, None]*W, -(x[:, None]-.4)**2*L*.35+W*.35*(1-y[None]**2)*w[:, None]], -1).reshape(-1, 3); q = tube([V(-.62*L, 0, -.12*L), V(-.45*L, 0, -.06*L), V(.1*L, 0, .003), V(.5*L, 0, -.005*L)], [.0011, .0011, .0007, .0002], 6); f = np.vstack([grid_faces(nx, ny)]); uv, vv = np.meshgrid(np.linspace(0, 1, ny), np.linspace(0, 1, nx)); fr = list(frames)
    def P(f): p, R = fn(f); return v@np.asarray(R).T+p
    def Q(f): p, R = fn(f); return q[0]@np.asarray(R).T+p
    o = mesh_obj('feather', P(fr[0]), f, m, uv=np.stack([uv, vv], -1).reshape(-1, 2), attrs=dict(rnd=np.full(nx*ny, .3), dark=smooth(vv, .45, .95).ravel()*.85)); from rig import attach_cache; attach_cache(o, np.array([P(f) for f in fr]), fr[0]); s_ = mesh_obj('quill', Q(fr[0]), q[1], material('quill', None, Base_Color=(.75, .68, .55), Roughness=.35)); attach_cache(s_, np.array([Q(f) for f in fr]), fr[0]); return o
