"""blender -b -P film/render.py -- SHOT f0 f1 WIDTH SPP OUTDIR [step]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'worlds'))
import bpy
a = sys.argv[sys.argv.index('--')+1:]; shot, f0, f1, W, spp, out = a[0], int(a[1]), int(a[2]), int(a[3]), int(a[4]), a[5]; step = int(a[6]) if len(a) > 6 else 1
bpy.ops.wm.read_factory_settings(use_empty=True)
from core import *; import shots; from timeline import starts
n = starts()[0][shot][1] if shot in starts()[0] else 60; t0 = time.time(); os.makedirs(out, exist_ok=True)
ctx = shots.Ctx(shot, f0, f1, n); shots.SHOTS[shot](ctx); ctx.finish(); import env; bk = env.bake_sky(); print('SKY', bk); print(f'BUILD {shot} {time.time()-t0:.1f}s', flush=True)
s = scene(); s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = max(4, int(spp*ctx.spp)); c.use_adaptive_sampling = True; c.adaptive_threshold = .012 if spp > 20 else .03; c.adaptive_min_samples = max(8, spp//2 if W > 2000 else spp//3); c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'ACCURATE' if W > 2000 else 'FAST'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 3; c.transparent_max_bounces = 96; c.sample_clamp_indirect = 4.; c.sample_clamp_direct = 0.; c.caustics_reflective = c.caustics_refractive = False; c.blur_glossy = .5; c.use_light_tree = True; c.seed = 0; c.use_animated_seed = True
s.render.use_persistent_data = True; s.render.resolution_x = W; s.render.resolution_y = int(round(W/3840*1608/2))*2; s.render.resolution_percentage = 100; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5; s.render.fps = 24; s.render.threads_mode = 'AUTO'
s.view_settings.view_transform = 'Raw' if False else 'Standard'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_mode = 'RGB'; s.render.image_settings.color_depth = '16'; s.render.image_settings.exr_codec = 'DWAA'
for k, v in ctx.cyc.items(): setattr(c, k, v)
RAW = float(os.environ.get('RAW', .20 if W > 2000 else 0))
if RAW:
    # A denoiser wipes out the finest feather texture. Put a share of the raw render back: real detail returns, and what noise comes
    # with it is as fine as film grain (the grade adds that much less). Outliers are limited to the denoised value +30% / -26%.
    s.view_layers[0].cycles.denoising_store_passes = True; s.use_nodes = True; T = s.node_tree; T.nodes.clear(); L = T.links.new; rl = T.nodes.new('CompositorNodeRLayers'); co = T.nodes.new('CompositorNodeComposite'); co.use_alpha = False
    def mx(mode, fac, x, y):
        n_ = T.nodes.new('CompositorNodeMixRGB'); n_.blend_type = mode; n_.use_clamp = False; n_.inputs[0].default_value = fac
        for i, q in ((1, x), (2, y)):
            if isinstance(q, float): n_.inputs[i].default_value = (q, q, q, 1.)
            else: L(q, n_.inputs[i])
        return n_.outputs[0]
    den, raw = rl.outputs['Image'], rl.outputs['Noisy Image']; hi = mx('ADD', 1., mx('MULTIPLY', 1., den, 1.3), .012); lo = mx('SUBTRACT', 1., mx('MULTIPLY', 1., den, .74), .008)
    L(mx('MIX', RAW, den, mx('LIGHTEN', 1., mx('DARKEN', 1., raw, hi), lo)), co.inputs[0]); s.render.use_compositing = True
if os.environ.get('CROP'):                      # look at one part of the full-size picture: CROP=x,y,w,h in pixels
    x_, y_, w_, h_ = map(int, os.environ['CROP'].split(',')); r_ = s.render; H_ = r_.resolution_y; r_.use_border = r_.use_crop_to_border = True; r_.border_min_x, r_.border_max_x = x_/W, (x_+w_)/W; r_.border_max_y, r_.border_min_y = 1-y_/H_, 1-(y_+h_)/H_
for f in range(f0, f1+1, step):
    t = time.time(); s.frame_set(f); s.render.filepath = os.path.join(out, f'{shot}_{f:04d}.exr'); bpy.ops.render.render(write_still=True); print(f'FRAME {shot} {f} {time.time()-t:.1f}s', flush=True)
