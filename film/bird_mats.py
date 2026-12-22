from core import *
def feather_mat(name, base, dark, tint=(.95, .80, .66), sss=.0):
    def b(nt, bs):
        uv = nt.t.nodes.new('ShaderNodeUVMap').outputs[0]; x, y, _ = nt.sep(uv); r = nt.attr('rnd'); dk = nt.attr('dark')
        u = nt.m('ABSOLUTE', nt.m('SUBTRACT', x, .5)); shaft = nt.rng(u, .015, .055, 1., 0., True)
        barb = nt.m('SINE', nt.m('MULTIPLY', nt.m('ADD', nt.m('SUBTRACT', y, nt.m('MULTIPLY', u, .55)), nt.m('MULTIPLY', r, .1)), 210.))
        clump = nt.noise(nt.comb(nt.m('SUBTRACT', nt.m('MULTIPLY', y, 9.), nt.m('MULTIPLY', u, 7.)), nt.m('MULTIPLY', r, 91.), nt.m('SIGN', nt.m('SUBTRACT', x, .5))), 1.6, 3.)
        c = nt.mix(nt.rng(y, 0., .75), nt.mix(.35, base, tint), base); c = nt.mix(nt.m('MULTIPLY', nt.rng(clump, .35, .7), .16), c, tuple(k*.72 for k in base))
        c = nt.mix(nt.m('MULTIPLY', r, .10), c, tint)
        edge = nt.rng(nt.m('ADD', y, nt.m('MULTIPLY', clump, .10)), .86, 1.0, 0., .55, True)
        d2 = nt.mix(edge, dark, tuple(min(1, k*3.2+.03) for k in dark)); d2 = nt.mix(nt.m('MULTIPLY', nt.rng(clump, .4, .7), .4), d2, tuple(k*.45 for k in dark))
        c = nt.mix(dk, c, d2); c = nt.mix(nt.m('MULTIPLY', shaft, .45), c, nt.mix(dk, tuple(k*.9 for k in base), (.22, .19, .17)))
        nt.set(bs.inputs['Base Color'], c); h = nt.m('ADD', nt.m('MULTIPLY', barb, .22), nt.m('ADD', nt.m('MULTIPLY', clump, .8), nt.m('MULTIPLY', shaft, .8)))
        bn = nt.bump(h, .35, .0012); nt.set(bs.inputs['Normal'], bn); nt.set(bs.inputs['Roughness'], nt.mix(dk, (.62,)*3, (.42,)*3)); bs.inputs['Sheen Weight'].default_value = .25; bs.inputs['Specular IOR Level'].default_value = .3
        tr = nt.n('ShaderNodeBsdfTranslucent', None, Color=c, Normal=bn); mx = nt.n('ShaderNodeMixShader', None, i0=nt.rng(dk, 0., 1., .30, .10), i1=bs.outputs[0], i2=tr.outputs[0]); return mx.outputs[0]
    return material(name, b)
WHITE = (.86, .83, .78); CHAR = (.028, .030, .038)
def build_mats():
    M = {}
    M['coat'] = feather_mat('feather', WHITE, CHAR)
    def fuzz(nt, bs):
        r = nt.t.nodes.new('ShaderNodeHairInfo'); c = nt.mix(nt.m('MULTIPLY', r.outputs['Random'], .5), WHITE, (.90, .80, .68)); nt.set(bs.inputs['Base Color'], c)
        tr = nt.n('ShaderNodeBsdfTranslucent', None, Color=c); return nt.n('ShaderNodeMixShader', None, i0=.45, i1=bs.outputs[0], i2=tr.outputs[0]).outputs[0]
    M['fuzz'] = material('fuzz', fuzz, Roughness=.75, Specular_IOR_Level=.15)
    M['skin'] = material('underdown', None, Base_Color=WHITE, Roughness=.9, Specular_IOR_Level=.1)
    def skull(nt, bs):
        s = nt.attr('skin'); p = nt.tc('Generated'); n = nt.noise(p, 26., 5.); c = nt.mix(nt.rng(n, .3, .7), (.86, .40, .20), (.95, .56, .34))
        nt.set(bs.inputs['Base Color'], nt.mix(s, WHITE, c)); nt.set(bs.inputs['Normal'], nt.bump(nt.voro(p, 60.), .25, .0010)); nt.set(bs.inputs['Subsurface Weight'], nt.m('MULTIPLY', s, .25))
    M['skull'] = material('skull', skull, Roughness=.5, Subsurface_Radius=(.02, .008, .004), Subsurface_Scale=.3)
    M['lids'] = material('lids', lambda nt, bs: (nt.set(bs.inputs['Base Color'], nt.mix(nt.rng(nt.attr('t'), .04, .22), (.38, .13, .075), nt.mix(nt.noise(nt.tc('Object'), 160., 3.), (.88, .42, .22), (.95, .56, .34)))), nt.set(bs.inputs['Normal'], nt.bump(nt.m('SINE', nt.m('MULTIPLY', nt.attr('t'), 40.)), .12, .0008)))[0], Roughness=.42, Subsurface_Weight=.2, Subsurface_Radius=(.02, .008, .004), Subsurface_Scale=.3)
    def bill(nt, bs):
        t = nt.attr('t'); p = nt.tc('Object'); g = nt.noise(p, 34., 6., .6); st = nt.noise(nt.comb(nt.m('MULTIPLY', t, 3.), nt.m('MULTIPLY', nt.sep(p)[1], 260.), 0.), 1.4, 4.)
        c = nt.ramp(t, [(0., (.93, .47, .14)), (.30, (.95, .56, .20)), (.72, (.93, .60, .30)), (.93, (.88, .42, .20)), (.965, (.70, .14, .055)), (1., (.55, .09, .04))])
        c = nt.mix(nt.m('MULTIPLY', nt.rng(st, .42, .72), .40), c, (.62, .30, .20)); c = nt.mix(nt.m('MULTIPLY', nt.rng(g, .5, .75), .30), c, (.98, .78, .55)); nt.set(bs.inputs['Base Color'], c)
        nt.set(bs.inputs['Roughness'], nt.rng(g, .3, .7, .26, .46)); nt.set(bs.inputs['Normal'], nt.bump(nt.m('ADD', st, nt.m('MULTIPLY', g, .5)), .22, .0016))
    M['bill'] = M['rim'] = material('bill', bill, Subsurface_Weight=.12, Subsurface_Radius=(.02, .009, .004), Subsurface_Scale=.4, Coat_Weight=.12, Coat_Roughness=.25)
    def pouch(nt, bs):
        uv = nt.t.nodes.new('ShaderNodeUVMap').outputs[0]; x, y, _ = nt.sep(uv); q = nt.comb(nt.m('MULTIPLY', x, 2.2), nt.m('MULTIPLY', y, 5.), 0.)
        ve = nt.noise(q, 2.2, 5., .55, .8); v = nt.rng(nt.m('ABSOLUTE', nt.m('SUBTRACT', ve, .5)), 0., .035, 1., 0., True); wr = nt.noise(nt.comb(nt.m('MULTIPLY', x, 26.), nt.m('MULTIPLY', y, 5.), 0.), 1., 4.)
        c = nt.mix(nt.rng(y, .0, .8), (.96, .50, .13), (.96, .66, .30)); c = nt.mix(nt.m('MULTIPLY', v, .45), c, (.70, .20, .10)); nt.set(bs.inputs['Base Color'], c)
        bn = nt.bump(nt.m('ADD', nt.m('MULTIPLY', wr, 1.), nt.m('MULTIPLY', v, .25)), .45, .003); nt.set(bs.inputs['Normal'], bn)
        tr = nt.n('ShaderNodeBsdfTranslucent', None, Color=nt.mix(.5, c, (1., .36, .08)), Normal=bn); return nt.n('ShaderNodeMixShader', None, i0=.38, i1=bs.outputs[0], i2=tr.outputs[0]).outputs[0]
    M['pouch'] = material('pouch', pouch, Roughness=.38, Coat_Weight=.15, Coat_Roughness=.3)
    def eye(nt, bs):
        l = nt.attr('loc', 'Vector'); x, y, z = nt.sep(l); a = nt.m('ARCCOSINE', nt.m('MINIMUM', x, 1.)); pu = nt.attr('pupil') if False else nt.n('ShaderNodeValue'); pu.name = 'pupil'; pu.outputs[0].default_value = .43
        pr = pu.outputs[0]; ang = nt.m('ARCTAN2', z, y); fib = nt.noise(nt.comb(nt.m('MULTIPLY', nt.m('COSINE', ang), 5.), nt.m('MULTIPLY', nt.m('SINE', ang), 5.), nt.m('MULTIPLY', a, 1.2)), 3., 4., .6)
        k = nt.rng(a, pr, .72); iris = nt.ramp(k, [(0., (.045, .014, .006)), (.35, (.24, .075, .016)), (.75, (.46, .17, .035)), (1., (.10, .032, .010))]); iris = nt.mix(nt.rng(fib, .4, .7, 0., .45), iris, (.80, .38, .09))
        c = nt.mix(nt.rng(a, nt.m('SUBTRACT', pr, .035), nt.m('ADD', pr, .02), 0., 1., True), (.003, .003, .004), iris); scl = nt.mix(nt.rng(a, .8, 1.5), (.88, .85, .82), (.80, .55, .45))
        c = nt.mix(nt.rng(a, .70, .77, 0., 1., True), c, nt.mix(nt.rng(a, .74, .84, 1., 0.), scl, (.10, .06, .05))); nt.set(bs.inputs['Base Color'], c)
    M['eye'] = material('eye', eye, Roughness=.35, Coat_Weight=1., Coat_Roughness=.015, Coat_IOR=1.45, Specular_IOR_Level=.4)
    def leg(nt, bs):
        w = nt.attr('web'); p = nt.tc('Object'); v = nt.voro(p, 190.); c = nt.mix(nt.rng(nt.noise(p, 50., 4.), .3, .7), (.90, .36, .10), (.95, .50, .20)); c = nt.mix(nt.rng(w, 0., .8), nt.mix(nt.m('MULTIPLY', .28, 1.), c, (.80, .22, .07)), c); c = nt.mix(nt.rng(w, 1.3, 1.7), c, (.10, .055, .035)); nt.set(bs.inputs['Base Color'], c); nt.set(bs.inputs['Normal'], nt.bump(v, .30, .0016))
        tr = nt.n('ShaderNodeBsdfTranslucent', None, Color=(1, .34, .08)); return nt.n('ShaderNodeMixShader', None, i0=nt.rng(w, 0., .5, .32, .04), i1=bs.outputs[0], i2=tr.outputs[0]).outputs[0]
    M['foot'] = material('foot', leg, Roughness=.45); M['leg'] = material('leg', lambda nt, bs: (nt.set(bs.inputs['Base Color'], nt.mix(nt.rng(nt.attr('t'), .40, .46), WHITE, nt.mix(nt.rng(nt.noise(nt.tc('Object'), 50., 4.), .3, .7), (.90, .36, .10), (.95, .50, .20)))), nt.set(bs.inputs['Normal'], nt.bump(nt.voro(nt.tc('Object'), 170.), .35, .0018)))[0], Roughness=.45)
    def knit(nt, bs):
        uv = nt.t.nodes.new('ShaderNodeUVMap').outputs[0]; su = nt.attr('knit', 'Vector'); x, y, _ = nt.sep(su)       # x: stitches along, y: across
        fx = nt.m('FRACT', y); s = nt.m('ABSOLUTE', nt.m('SUBTRACT', fx, .5)); vy = nt.m('FRACT', nt.m('ADD', x, nt.m('MULTIPLY', s, 1.25)))
        rope = nt.m('MULTIPLY', nt.m('SINE', nt.m('MULTIPLY', vy, math.pi)), nt.m('SINE', nt.m('MULTIPLY', nt.m('FRACT', nt.m('MULTIPLY', fx, 2.)), math.pi)))
        fine = nt.noise(nt.comb(nt.m('MULTIPLY', x, 7.), nt.m('MULTIPLY', y, 9.), 0.), 2.5, 4.); h = nt.m('ADD', rope, nt.m('MULTIPLY', fine, .35))
        c = nt.mix(nt.rng(rope, .05, .8), (.16, .006, .008), (.62, .030, .026)); c = nt.mix(nt.m('MULTIPLY', nt.rng(fine, .45, .75), .35), c, (.80, .10, .07)); nt.set(bs.inputs['Base Color'], c); nt.set(bs.inputs['Normal'], nt.bump(h, .9, .0045))
    M['scarf'] = material('scarf', knit, Roughness=.85, Sheen_Weight=.45, Sheen_Tint=(1, .45, .40, 1), Specular_IOR_Level=.15)
    for a, b in dict(brow='coat', crest='coat', flight='coat', covert='coat', arm='skin', finger='coat', armcoat='coat', tail='coat', thigh='coat').items(): M[a] = M[b]
    return M
