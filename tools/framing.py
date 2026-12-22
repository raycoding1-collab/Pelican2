"""blender -b -P tools/framing.py -- SHOT : where is his head, in every frame?  (no rendering)
prints the frames where the eyes, crown or bill tip leave the picture. x,y in -1..1"""
import sys; R = '/home/user/Pelican2/film'; sys.path[:0] = [R, R+'/worlds']; import bpy, numpy as np
shot = sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *; import shots; from timeline import starts
n = starts()[0][shot][1]; c = shots.Ctx(shot, 1, n, n); shots.SHOTS[shot](c); c.finish(); s = scene(); L = getattr(getattr(c, 'A', None), 'log', None); cam = s.camera
if not L: print(f'FRAMING {shot} no hero'); sys.exit()
for o in [o for o in bpy.data.objects if o.type not in ('CAMERA', 'EMPTY')]: bpy.data.objects.remove(o)
P = dict(crown=V(-.02, 0, .085), eye=V(.055, 0, .02), bill=V(.452, 0, -.045)); A = 3840/1608; D_ = []
for f in range(1, n+1):
    s.frame_set(f); m = np.linalg.inv(np.array(cam.matrix_world)); k = 2*cam.data.lens/cam.data.sensor_width; row = [f]
    for q in P.values(): w = L[f]['hp']+L[f]['Rh']@q; v = m[:3, :3]@w+m[:3, 3]; z = -v[2]; row += [k*v[0]/z if z > .05 else 9, k*v[1]/z*A if z > .05 else 9]
    D_.append(row)
D_ = np.array(D_); out = {}
for i, q in enumerate(P): b = (np.abs(D_[:, 1+2*i]) > .99) | (np.abs(D_[:, 2+2*i]) > .97); fr = D_[b, 0].astype(int); out[q] = f'{len(fr)}/{n}'+(f' [{fr[0]}..{fr[-1]}]' if len(fr) else '')
print(f'FRAMING {shot:5s} outside: '+'  '.join(f'{k} {v}' for k, v in out.items())+f'   crown y {D_[:, 2].min():+.2f}..{D_[:, 2].max():+.2f}', flush=True)
np.save(f'/tmp/claude-0/s/515699210678/scratchpad/chunk/{shot}.frm.npy', D_)
