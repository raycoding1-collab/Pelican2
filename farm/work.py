"""Runs on a render node: renders each item, grades it, writes jpg/mp4 previews or keeps EXR."""
import os, subprocess, sys, glob, re, time
sys.path.insert(0, 'film'); W, SPP, EXR = int(os.environ['W']), int(os.environ['SPP']), os.environ['EXR'] == 'true'; BL = os.path.expanduser('~/blender/blender'+('.exe' if os.name == 'nt' else '')); src = ''.join(open(p, encoding='utf-8').read() for p in glob.glob('film/act*.py')); L = {b: a for a, b in re.findall(r"@shot\('(\w+)'\)\ndef (\w+)", src)}
os.makedirs('out/exr', exist_ok=True); os.makedirs('out/res', exist_ok=True); bad = 0
for it in sys.argv[1:]:
    s, r = it.split(':'); r, step = r.split('/'); a, b = map(int, r.split('-')); log = f'out/res/{s}_{a}.log'; t = time.time()
    p = subprocess.run([BL, '-b', '-P', 'film/render.py', '--', s, str(a), str(b), str(W), str(SPP), 'out/exr', step], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace'); q = [l for l in p.stdout.splitlines() if re.search(r'Traceback|File "|BUILD|FRAME|SKY|Error', l) and 'Not freed' not in l]; open(log, 'w').write('\n'.join(q)); print('\n'.join(q[-400:]), flush=True)
    fr = [f'out/exr/{s}_{f:04d}.exr' for f in range(a, b+1, int(step))]; miss = [f for f in fr if not os.path.exists(f)]
    if miss: print('MISSING', len(miss), miss[:3]); bad = 1
    if EXR: continue
    import post, cv2, numpy as np
    for f in fr:
        if os.path.exists(f): im = post.grade(post.read_exr(f), L[s], int(f[-8:-4])); cv2.imwrite(f'out/res/{s}_{f[-8:-4]}.jpg', (im*255+.5).astype(np.uint8)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93]); os.remove(f)
sys.exit(bad)
