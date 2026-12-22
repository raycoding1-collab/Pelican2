"""studio turntable for character design: blender -b -P tools/studio.py -- out.png view w h spp [poseexpr]"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'film'))
import bpy, time; bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *; from rig import *; from pelican import STAND
a = sys.argv[sys.argv.index('--')+1:]; out, view, w, h, spp = a[0], a[1], int(a[2]), int(a[3]), int(a[4]); extra = eval(a[5]) if len(a) > 5 and a[5] else {}; crab = eval(a[6]) if len(a) > 6 and a[6] else {}
t = time.time(); A = Actor(bike='hip' not in extra, detail=1.0)
A.bake(1, 1, lambda f: dict(pose=dict(crank=.7, **extra), root=np.eye(4), wind=V(-5.5, .6, .4), crank=.7, wheel=.2, crab=crab), preroll=30); print('BUILD', time.time()-t)
s = scene(); s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.30, .38, .48, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .55
mesh_obj('floor', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], material('fl', None, Base_Color=(.16, .20, .22), Roughness=.5))
def area(p, tgt, size, e, col):
    l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = e; l.color = col; o = link(bpy.data.objects.new('l', l)); o.location = p; o.rotation_euler = (mathutils.Vector(tgt)-mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler()
area((2.2, -2.6, 3.0), (0, 0, .9), 1.2, 170, (1, .86, .70)); area((-2.5, 2.0, 2.4), (0, 0, 1), .8, 200, (.75, .87, 1)); area((1.5, 3, 1.2), (0, 0, 1), 1.5, 40, (1, .8, .7))
c = bpy.data.cameras.new('c'); co = link(bpy.data.objects.new('c', c)); s.camera = co
VW = dict(stand=((2.6, -2.2, .95), (.0, 0, .62), 58), fly=((3.6, -.9, .55), (.0, 0, 1.0), 45), dead=((2.6, -.12, 1.42), (.10, 0, 1.30), 100), left=((1.0, 1.35, 1.50), (.17, 0, 1.36), 62), side=((.15, -4.6, 1.0), (.03, 0, .74), 62), front=((3.4, -1.9, 1.35), (.05, 0, .85), 62), head=((1.05, -1.25, 1.52), (.17, 0, 1.36), 62), face=((1.35, -.42, 1.50), (.10, 0, 1.38), 80), back=((-2.8, -2.2, 1.6), (0, 0, .8), 55), feet=((.9, -1.5, .5), (0, 0, .40), 60), bell=((.75, .55, 1.02), (.262, .105, .85), 90), top=((-.4, -.6, 4.6), (0, 0, .8), 50), wide=((3.2, -4.6, 1.5), (0, 0, 1.), 40))
p, tg, fl = VW[view]; co.location = p; co.rotation_euler = (mathutils.Vector(tg)-mathutils.Vector(p)).to_track_quat('-Z', 'Y').to_euler(); c.lens = fl
s.render.filepath = out; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', time.time()-t)
