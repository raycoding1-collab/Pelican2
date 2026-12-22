import sys, re, os, math, glob; sys.path.insert(0, '/home/user/Pelican2/film'); import numpy as np, cv2, post
D = '/tmp/claude-0/s/515699210678/scratchpad/pv/'; src = ''.join(open(p).read() for p in glob.glob('/home/user/Pelican2/film/act*.py')); L = {b: a for a, b in re.findall(r"@shot\('(\w+)'\)\ndef (\w+)", src)}; ims = []
for q in sys.argv[2:]:
    s, f = q.split(':'); p = D+f'{s}_{int(f):04d}.exr'
    if not os.path.exists(p): print('missing', q); continue
    m = (post.grade(post.read_exr(p), L[s], int(f))*255+.5).astype(np.uint8)[..., ::-1].copy(); cv2.putText(m, q, (8, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); ims.append(m)
if ims:
    c = 1 if len(ims) == 1 else 2; r = math.ceil(len(ims)/c); H, W = ims[0].shape[:2]; S = np.zeros((r*(H+4), c*(W+4), 3), np.uint8)
    for i, m in enumerate(ims): S[i//c*(H+4):i//c*(H+4)+H, i % c*(W+4):i % c*(W+4)+W] = m
    cv2.imwrite(sys.argv[1], S)
