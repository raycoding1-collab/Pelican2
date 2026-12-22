from core import *; from env import *
def path(s): return V(s, 0, .004), 0., 0.
VSTAR = [(0, 0), (-1, .62), (-1.05, -.60), (-2.05, 1.25), (-2.1, -1.22), (-3.1, 1.86), (-3.15, -1.84)]
def build(frames, wake=None, vdir=None, vshow=None, mwn=(.20, .72, -.45), sd=V(1., .10, -.04)):
    def salt(nt, b):
        p = nt.geo('Position'); cam = nt.t.nodes.new('ShaderNodeCameraData').outputs['View Distance']; e = nt.voro(p, .55, 'DISTANCE_TO_EDGE'); w = nt.noise(p, 2.2, 4.); ed = nt.rng(nt.m('ADD', e, nt.m('MULTIPLY', nt.m('SUBTRACT', w, .5), .05)), .0, .045, 1., 0., True); nr = nt.rng(cam, 1.5, 26., 1., 0.); c = nt.mix(nt.m('MULTIPLY', ed, nt.m('MULTIPLY', nr, .55)), (.030, .034, .042), (.34, .36, .40)); nt.set(b.inputs['Base Color'], c)
        r = nt.noise(p, 3.1, 3., .5); h = nt.m('MULTIPLY', r, nt.rng(cam, 2., 60., .045, .006)); 
        if wake: tv = nt.n('ShaderNodeValue'); tv.name = 'wx'; rel = nt.vm('SUBTRACT', p, nt.comb(tv.outputs[0], 0., 0.)); x, y, _ = nt.sep(rel); ay = nt.m('ABSOLUTE', y); k = nt.m('ADD', ay, nt.m('MULTIPLY', x, .30)); wv = nt.m('MULTIPLY', nt.m('SINE', nt.m('MULTIPLY', k, 46.)), nt.m('MULTIPLY', nt.m('EXPONENT', nt.m('MULTIPLY', nt.m('MULTIPLY', k, k), -7.)), nt.m('MULTIPLY', nt.rng(x, .55, -.1, 0., 1.), nt.m('EXPONENT', nt.m('MULTIPLY', nt.m('MINIMUM', x, 0.), .22))))); h = nt.m('ADD', h, nt.m('MULTIPLY', wv, .050))
        nt.set(b.inputs['Normal'], nt.bump(h, .55, .05))
    m = material('salt', salt, Roughness=.0, Specular_IOR_Level=1., IOR=1.6, Coat_Weight=1., Coat_Roughness=0., Coat_IOR=1.7); mesh_obj('flat', [(-30000, -30000, 0), (30000, -30000, 0), (30000, 30000, 0), (-30000, 30000, 0)], [(0, 1, 2, 3)], m)
    if wake: anim_socket(m.node_tree, 'nodes["wx"].outputs[0].default_value', frames, [wake(f)+.5 for f in frames])
    # distant hills
    for k, (r, a, c) in enumerate([(9000, 260, (.012, .016, .034)), (14000, 420, (.020, .026, .052))]): t = np.linspace(-np.pi, np.pi, 1400); z = a*(ridged(t*9+k*5, 0*t+k, 6, k+3)**1.5*.9+.05)*(.35+.65*fbm(t*2+k, 0*t, 3, 2)); v = np.vstack([np.stack([r*np.cos(t), r*np.sin(t), 0*t-5], 1), np.stack([r*np.cos(t), r*np.sin(t), z], 1)]); mesh_obj(f'hill{k}', v, grid_faces(2, 1400), emission(f'NF_hill{k}', c, 1.), False)
    sky((.0022, .0050, .022), (.026, .070, .130), sd, (1., .42, .24), .20, 16., strength=1., stars=dict(mw=.13, gain=1.25, mw_n=mwn), curve=.34)
    if vdir is not None:
        # a V of brighter stars: the flock, drawn in the sky
        d = nrm(vdir); s = nrm(np.cross(d, V(0, 0, 1))); u = np.cross(s, d); R = 9500.; P = [d*R+(s*(x+1.6)*.9+u*(y*.62+.12*x))*620 for x, y in VSTAR]; from crab import sph; v, f = merge([sph(p, 15 if i else 21, 10, 12) for i, p in enumerate(P)]); stm = emission('NF_vs', (.85, .92, 1.), 0.); mesh_obj('vstars', v, f, stm); L = merge([tube([P[a], P[b]], 2.2, 6) for a, b in ((0, 1), (0, 2), (1, 3), (2, 4), (3, 5), (4, 6))]); lm = emission('NF_vl', (.45, .68, 1.), 0.); mesh_obj('vlines', *L, lm)
        for mm, g in ((stm, 26.), (lm, .75)):
            # unlit, they are clear glass: never a dark dot or line in front of the sky
            nd = [n for n in mm.node_tree.nodes if n.type == 'EMISSION'][0]; nd.inputs[1].default_value = g; t_ = NT(mm.node_tree); mx = t_.t.nodes.new('ShaderNodeMixShader'); mm.node_tree.links.new(t_.n('ShaderNodeBsdfTransparent', None).outputs[0], mx.inputs[1]); mm.node_tree.links.new(nd.outputs[0], mx.inputs[2]); mm.node_tree.links.new(mx.outputs[0], mm.node_tree.nodes['Material Output'].inputs['Surface'])
            anim_socket(mm.node_tree, f'nodes["{mx.name}"].inputs[0].default_value', frames, [vshow(f, g < 2) for f in frames])
    sun(V(.9, .1, .25), .16, (.55, .68, 1.), 6.); return dict(fog=dict(density=.00012, height=60., base=0, color=(.05, .10, .18), sun_color=(.45, .24, .20), sun_dir=sd, sun_pow=8., strength=1., start=40.))
