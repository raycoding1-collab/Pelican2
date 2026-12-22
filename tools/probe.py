import bpy, time, math, random
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'; s.cycles.device='CPU'
s.render.resolution_x=3840; s.render.resolution_y=1608
s.cycles.samples=16; s.cycles.use_denoising=True
s.cycles.max_bounces=4; s.cycles.diffuse_bounces=2
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
sky=w.node_tree.nodes.new('ShaderNodeTexSky'); w.node_tree.links.new(sky.outputs[0],w.node_tree.nodes['Background'].inputs[0])
w.node_tree.nodes['Background'].inputs[1].default_value=.2
bpy.ops.mesh.primitive_plane_add(size=200)
random.seed(1)
bpy.ops.mesh.primitive_monkey_add(); m=bpy.context.object
sub=m.modifiers.new('s','SUBSURF'); sub.render_levels=3
for i in range(400):
    o=bpy.data.objects.new('m',m.data); s.collection.objects.link(o)
    o.location=(random.uniform(-15,15),random.uniform(0,40),1); o.rotation_euler=(0,0,random.random()*6)
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co
co.location=(0,-10,3); co.rotation_euler=(math.radians(82),0,0)
for d in (False,True):
    s.cycles.use_denoising=d
    t=time.time(); s.render.filepath='/tmp/probe.png'; bpy.ops.render.render(write_still=True)
    print('PROBE denoise',d,round(time.time()-t,1),'s',flush=True)
