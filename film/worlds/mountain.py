from core import *; from env import *
def snow_mat(rocky=.62, tint=(.84, .89, .97)):
    def b(nt, bs):
        p = nt.geo('Position'); up = nt.sep(nt.geo('Normal'))[2]; n = nt.noise(p, .08, 11., .62); n2 = nt.noise(p, 1.6, 9., .62); s = nt.rng(nt.m('ADD', up, nt.m('MULTIPLY', nt.m('SUBTRACT', n, .5), .55)), rocky-.07, rocky+.07, 0., 1., True); rk = nt.mix(nt.rng(nt.noise(nt.vm('MULTIPLY', p, (1, 1, 3.)), .25, 10., .68), .3, .7), (.028, .030, .036), (.15, .145, .145)); nt.set(bs.inputs['Base Color'], nt.mix(s, rk, tint)); nt.set(bs.inputs['Roughness'], nt.mix(s, (.85,)*3, (.55,)*3)); nt.set(bs.inputs['Normal'], nt.bump(nt.m('ADD', nt.m('MULTIPLY', n2, .5), nt.noise(p, 14., 5.)), nt.mix(s, (.9,)*3, (.35,)*3), .10))
    return material('snowrock', b)
def peak_mat():
    """big mountains: snow fills the gullies and shoulders and thins out on steep faces, streaked downhill"""
    def b(nt, bs):
        p = nt.geo('Position'); z = nt.sep(p)[2]; up = nt.sep(nt.geo('Normal'))[2]; st = nt.noise(nt.vm('MULTIPLY', p, (1, 1, .22)), .016, 9., .60); bg = nt.noise(p, .0034, 5., .5); s = nt.m('ADD', nt.m('ADD', up, nt.m('MULTIPLY', nt.m('SUBTRACT', st, .5), .62)), nt.m('ADD', nt.m('MULTIPLY', nt.m('SUBTRACT', bg, .5), .30), nt.rng(z, 200., 1100., -.06, .10))); s = nt.rng(s, .40, .54, 0., 1., True)
        rk = nt.mix(nt.rng(nt.noise(nt.vm('MULTIPLY', p, (1, 1, 2.6)), .035, 11., .66), .3, .7), (.030, .031, .036), (.135, .128, .126)); nt.set(bs.inputs['Base Color'], nt.mix(s, rk, (.80, .85, .94))); nt.set(bs.inputs['Roughness'], nt.mix(s, (.88,)*3, (.6,)*3)); nt.set(bs.inputs['Normal'], nt.bump(nt.m('ADD', nt.noise(p, .055, 12., .64), nt.m('MULTIPLY', st, .4)), nt.mix(s, (.85,)*3, (.30,)*3), 6.))
    return material('peakrock', b)
def climb_z(x): return .16*np.asarray(x)
def road(s): return V(s*math.cos(.159), 0., climb_z(s*math.cos(.159))+.015), 0., math.atan(.16)
def pass_world(frames, dens=.040):
    """steep snow road inside a blizzard"""
    def h(X, Y):
        d = np.abs(Y); z = climb_z(X); bank = smooth(d, 1.5, 2.6)*(.55+.5*fbm(X*.5, Y*.5, 5, 2)); wall = np.maximum(Y-3., 0)*1.1*(1+.8*(fbm(X*.12, Y*.12, 5, 4)-.4))+(ridged(X*.16, Y*.12, 6, 7)-.3)*4*smooth(Y, 3.5, 9); drop = -np.maximum(-Y-3.2, 0)*1.3; tr = -.035*(np.exp(-((Y+.05)/.045)**2))*(X < 60)+.03*fbm(X*2.2, Y*2.2, 4, 9); return z+bank+wall+drop+tr
    terrain('pass', h, -14, 60, -16, 22, 900, 620, snow_mat(.50), warp=lambda u, v: (u, .42+.58*np.where(v < .42, -((.42-v)/.42)**1.5*.7241, ((v-.42)/.58)**1.6)))
    from harbor import wood, boxes; w = wood('mk', (.35, .06, .04), (.55, .12, .07), 0, False); boxes('markers', [(V(x, -1.95, float(climb_z(x))+.75), V(.06, .06, 1.7), Rx(.06*math.sin(x))) for x in np.arange(-8, 60, 6.)], w, .008)
    sky((.10, .14, .21), (.26, .31, .40), V(-.3, .6, .6), (.5, .6, .8), .15, 4., strength=1.05); sun(V(-.35, .55, .62), .55, (.72, .82, 1.), 22.); return dict(fog=dict(density=dens, height=40., base=0, color=(.27, .32, .41), sun_color=(.30, .36, .46), sun_dir=V(-.3, .6, .6), strength=1., start=.8))
def ridge_z(x): return 220+10*np.sin(np.asarray(x)*.017+.6)+5*np.sin(np.asarray(x)*.041+2)+.35*np.asarray(x)*.16
def ridge_y(x): return 9*np.sin(np.asarray(x)*.013)+4*np.sin(np.asarray(x)*.037+1)
def ridge_path(s): x = s; return V(x, float(ridge_y(x)), float(ridge_z(x))+.02), math.atan2(float(ridge_y(x+1)-ridge_y(x-1)), 2.), math.atan2(float(ridge_z(x+1)-ridge_z(x-1)), 2.)
def ridge_world(frames, sd=V(.86, .46, .10)):
    """a knife-edge ridge above everything, first light on the peaks"""
    def h(X, Y):
        d = Y-ridge_y(X); a = np.abs(d); z = ridge_z(X)-np.maximum(a-.9, 0)**.94*(1.0+.55*(ridged(X*.020+np.sign(d)*7, Y*.020, 7, 3)-.4))+(fbm(X*.10, Y*.10, 6, 6)-.5)*np.minimum(a*.35, 9); cor = np.where((d > 0) & (d < 4), .35*np.exp(-((d-1.6)/.8)**2), 0); return np.maximum(z+cor, -40)
    m = snow_mat(.60); terrain('ridge', h, -260, 420, -330, 330, 1000, 900, m, warp=lambda u, v: (u, .5+.5*np.sign(v-.5)*np.abs(2*v-1)**2.0))
    def far(X, Y): r = np.hypot(X-80, Y); an = np.abs(np.arctan2(Y, X-80)-.49); return -300+(ridged(X*.00050+3, Y*.00050+1, 9, 12)**1.35*(560+1500*smooth(an, .10, .42))+fbm(X*.0002, Y*.0002, 4, 2)*160)*smooth(r, 420, 2100)-260*(1-smooth(r, 300, 900))
    terrain('peaks', far, 420, 9000, -5600, 5600, 2100, 2000, peak_mat(), warp=lambda u, v: (u**1.7, .5+.5*np.sign(v-.5)*np.abs(2*v-1)**1.35)); 
    # sea of cloud in the valleys
    def cl(nt, b): p = nt.geo('Position'); n = nt.noise(p, .0035, 10., .60); nt.set(b.inputs['Alpha'], nt.rng(n, .36, .56, 0., 1., True))
    terrain('vcloud', lambda X, Y: 25+70*(fbm(X*.0022, Y*.0022, 7, 5)-.5), -3500, 12000, -7000, 7000, 500, 460, material('vcloud', cl, Base_Color=(.86, .88, .94), Roughness=1., Specular_IOR_Level=0., Subsurface_Weight=.0))
    sky((.055, .115, .27), (.92, .50, .36), sd, (1., .50, .24), .9, 6., 0, .9999, [dict(scale=.8, cover=.42, soft=.3, col=(1., .62, .46), shade=(.34, .30, .46), height=.12, stretch=3., edge=1.8, seed=9, alpha=.75)], dict(gain=.35, mw=.0), strength=.8, curve=.38); sun(sd, 4.2, (1., .54, .30), .8); return dict(sun=sd, fog=dict(density=.00015, height=260., base=0, color=(.26, .33, .56), sun_color=(1.25, .66, .40), sun_dir=sd, sun_pow=5., strength=.80, start=140.))
