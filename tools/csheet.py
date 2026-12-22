import sys, glob, cv2, numpy as np, math, os
# csheet.py NAME out cols width [filter...]
n, out, c, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); D = f'/tmp/claude-0/s/515699210678/scratchpad/farm/{n}/'
fs = [f for f in sorted(glob.glob(D+'*.jpg')) if len(sys.argv) < 6 or any(k in f for k in sys.argv[5:])]; ims = []
for f in fs:
    m = cv2.imread(f); m = cv2.resize(m, (w, int(m.shape[0]*w/m.shape[1])), interpolation=cv2.INTER_AREA); cv2.putText(m, os.path.basename(f)[:-4], (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); ims.append(m)
h = ims[0].shape[0]; r = math.ceil(len(ims)/c); S = np.zeros((r*(h+3), c*(w+3), 3), np.uint8)
for i, m in enumerate(ims): S[i//c*(h+3):i//c*(h+3)+h, i % c*(w+3):i % c*(w+3)+w] = m
cv2.imwrite(out, S); print(S.shape)
