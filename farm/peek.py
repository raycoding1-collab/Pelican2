"""Early look at a running EXR render: for every finished piece not listed in farm/peek.json "seen", check all frames and save graded pictures."""
import json, os, sys, subprocess, glob, shutil
sys.path.insert(0, 'film'); import numpy as np, cv2, post, cut
J = json.load(open('farm/peek.json')); R = os.environ['GITHUB_REPOSITORY']; os.makedirs('peek', exist_ok=True); A = []
for run in J['runs']:
    for p in range(1, 6):
        q = json.loads(subprocess.run(['gh', 'api', f'repos/{R}/actions/runs/{run}/artifacts?per_page=100&page={p}'], capture_output=True, text=True, check=True).stdout)['artifacts']; A += [dict(x, run=run) for x in q]
        if len(q) < 100: break
rep = open('peek/report.txt', 'w'); mb = 0
for a, run in sorted((x['name'], x['run']) for x in A if x['name'].startswith('exr-') and x['name'] not in J.get('seen', [])):
    shutil.rmtree('dl', ignore_errors=True); subprocess.run(['gh', 'run', 'download', str(run), '-R', R, '-n', a, '-D', 'dl']); f = sorted(glob.glob('dl/**/*.exr', recursive=True)); th = []; bad = []; L = []; prev = None
    for i, p in enumerate(f):
        mb += os.path.getsize(p)/1e6; x = post.read_exr(p); s, n = os.path.basename(p)[:-4].rsplit('_', 1); lum = float(np.nanmean(x)); L.append(lum)
        if x.shape[:2] != (1608, 3840) or not np.isfinite(x).all() or lum < 1e-4: bad.append((n, x.shape, int((~np.isfinite(x)).sum()), lum))
        g = (post.grade(x, cut.LOOKS[s], int(n))*255+.5).astype(np.uint8)[..., ::-1]
        if i in (0, len(f)//2, len(f)-1): cv2.imwrite(f'peek/{s}_{n}.jpg', g, [cv2.IMWRITE_JPEG_QUALITY, 92])
        th.append(cv2.resize(g, (640, 268), interpolation=cv2.INTER_AREA))
    [cv2.imwrite(f'peek/t_{os.path.basename(p)[:-4]}.jpg', t, [cv2.IMWRITE_JPEG_QUALITY, 88]) for p, t in zip(f, th)]
    print(a, len(f), 'frames', f'mean {min(L):.4f}..{max(L):.4f}' if L else '', 'BAD' if bad else 'ok', bad[:3], file=rep, flush=True)
print('MB', round(mb), file=rep); rep.close(); print(open('peek/report.txt').read())
