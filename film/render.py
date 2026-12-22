"""blender -b -P film/render.py -- SHOT f0 f1 WIDTH SPP OUTDIR [step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'worlds'))
import bpy
a = sys.argv[sys.argv.index('--')+1:]; shot, f0, f1, W, spp, out = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]), a[5]; step = int(a[6]) if len(a) > 6 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *; import shots; from timeline import starts
n = starts()[0][shot][1] if shot in starts()[0] else 60; t0 = time.time(); os.makedirs(out, exist_ok=True)
ctx = shots.Ctx(shot, f0, f1, n); shots.SHOTS[shot](ctx); ctx.finish(); print(f'BUILD {shot} {time.time()-t0:.1f}s', flush=True)
s = scene(); s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = max(4, int(spp*ctx.spp)); c.use_adaptive_sampling = True; c.adaptive_threshold = .012 if spp > 20 else .03; c.adaptive_min_samples = max(8, spp//3); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE' if W > 2000 else 'FAST'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 24; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 0.; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = .5; c.use_light_tree = True; c.seed = 0; c.use_animated_seed = True
s.render.use_persistent_data = True; s.render.resolution_x = W; s.render.resolution_y = int(round(W/3840*1608/2))*2; s.render.resolution_percentage = 100; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; s.render.fps = 24; s.render.threads_mode = 'AUTO'
s.view_settings.view_transform = 'Raw' if False else 'Standard'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'; s.render.image_settings.exr_codec = 'DWAA'
for k, v in ctx.cyc.items(): setattr(c, k, v)
for f in range(f0, f1+1, step):
    t = time.time(); s.frame_set(f); s.render.filepath = os.path.join(out, f'{shot}_{f:04d}.exr'); bpy.ops.render.render(write_still=True); print(f'FRAME {shot} {f} {time.time()-t:.1f}s', flush=True)
