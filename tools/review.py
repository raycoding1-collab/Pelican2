"""review.py NAME OUTPREFIX : filmstrips for every shot + automatic scan for pops, dark or frozen frames"""
import sys, glob, os, re, cv2, numpy as np
sys.path.insert(0, 'film'); from timeline import EDIT
n, out = sys.argv[1:3]; per = int(sys.argv[3]) if len(sys.argv) > 3 else 9; D = f'/tmp/claude-0/s/515699210678/scratchpad/farm/{n}/'; rows = []; W = 344
for s, _, k in EDIT:
    if k != 'r': continue
    fs = sorted(glob.glob(f'{D}{s}_*.jpg'))
    if not fs: print(s, 'NO FRAMES'); continue
    ims = [cv2.imread(f) for f in fs]; g = [cv2.resize(cv2.cvtColor(i, cv2.COLOR_BGR2GRAY), (160, 67), interpolation=cv2.INTER_AREA).astype(np.float32) for i in ims]
    d = np.array([np.abs(a-b).mean() for a, b in zip(g, g[1:])]) if len(g) > 1 else np.array([0.]); md = np.median(d)+.4; L = np.array([x.mean() for x in g]); fl = [os.path.basename(fs[i+1])[-8:-4] for i in np.nonzero(d > 3.2*md)[0]]
    print(f'{s:6s} n={len(fs):3d} luma {L.min():5.1f}..{L.max():5.1f}  motion med {md:4.1f} max {d.max():5.1f}', ('POP? '+' '.join(fl)) if fl else '', 'FROZEN' if d.max() < .15 else '')
    ix = np.linspace(0, len(fs)-1, 6).round().astype(int); r = []
    for i in ix: m = cv2.resize(ims[i], (W, int(ims[i].shape[0]*W/ims[i].shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(m, os.path.basename(fs[i])[:-4], (5, 13), 0, .38, (255, 255, 255), 1, cv2.LINE_AA); r.append(cv2.copyMakeBorder(m, 0, 2, 0, 2, cv2.BORDER_CONSTANT))
    rows.append(np.hstack(r))
for i in range(0, len(rows), per): cv2.imwrite(f'{out}{i//per}.png', np.vstack(rows[i:i+per])); print(f'{out}{i//per}.png')
