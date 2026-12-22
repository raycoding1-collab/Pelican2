"""blender -b -P tools/chunk_dump.py -- SHOT f0 f1 k out.npz : state of the whole scene at frame k when built as chunk f0..f1"""
import sys, os; R = '/home/user/Pelican2/film'; sys.path[:0] = [R, R+'/worlds']; import bpy, numpy as np
a = sys.argv[sys.argv.index('--')+1:]; shot, f0, f1, k, out = a[0], int(a[1]), int(a[2]), int(a[3]), a[4]
bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *; import shots; from timeline import starts
n = starts()[0][shot][1]; c = shots.Ctx(shot, f0, f1, n); shots.SHOTS[shot](c); c.finish(); s = scene(); D = {}
for g in (k-.25, k, k+.25):
    s.frame_set(int(np.floor(g)), subframe=g-np.floor(g)); dg = bpy.context.evaluated_depsgraph_get(); t = f'@{g-k:+.2f}'
    for o in bpy.data.objects:
        D['M/'+o.name+t] = np.array(o.evaluated_get(dg).matrix_world)
        if o.type == 'MESH':
            m = o.evaluated_get(dg).data; N = len(m.vertices); v = np.zeros(N*3, np.float32); m.vertices.foreach_get('co', v); st = 1+N//3000; D['V/'+o.name+t] = v.reshape(-1, 3)[::st]; D['N/'+o.name+t] = np.array([N])
            for q in m.attributes:
                if q.data_type == 'FLOAT' and q.domain == 'POINT' and g == k: w = np.zeros(len(q.data), np.float32); q.data.foreach_get('value', w); D[f'A/{o.name}/{q.name}'] = w[::st]
        if o.type == 'LIGHT': D['L/'+o.name+t] = np.array([o.evaluated_get(dg).data.energy, *o.data.color])
        if o.type == 'CAMERA': d = o.evaluated_get(dg).data; D['C/'+o.name+t] = np.array([d.lens, d.dof.focus_distance, d.dof.aperture_fstop])
    for T in [m.node_tree for m in bpy.data.materials if m.use_nodes]+[s.world.node_tree]:
        if T.animation_data and T.animation_data.action:
            for F in T.animation_data.action.fcurves: D[f'S/{T.id_data.name}/{[m.name for m in bpy.data.materials if m.node_tree == T]}/{F.data_path}{t}'] = np.array([F.evaluate(g)])
np.savez(out, **D)
