"""Objective review of the music: loudness arc, harmony per half-bar, spectral balance, melody audibility."""
from engine import *; import sys
m = np.load(sys.argv[1]); mono = m.mean(1); NM = 'C C# D D# E F F# G G# A A# B'.split()
SEC = [(0, 16, 'piano'), (16, 30, 'card/feather'), (30, 37, 'sprint'), (39, 52, 'night'), (52, 64, 'bell'), (64, 72, 'cards'), (72, 96, 'THEME'), (96, 108, 'desert'), (108, 117, 'city'), (117, 128, 'mountain'), (128, 144, 'salt'), (144, 148, 'c8'), (148, 159, 'STORM'), (159, 163, 'feather/wave'), (163.3, 171, 'silence'), (171, 183, 'piano2'), (183, 188, 'light'), (188, 192, 'hits'), (192, 207, 'FINALE'), (207.5, 212, 'air'), (212.3, 214, 'black'), (214, 222, 'TITLE'), (222, 226, 'c9'), (226, 236, 'stinger'), (236, 240, 'end')]
B = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000)]
print(f"{'section':13s} rms   peak  crest |", ' '.join(f'{a:>5d}' for a, _ in B))
for a, b, n in SEC:
    x = m[int(a*BEAT*SR):int(b*BEAT*SR)]; X = np.abs(np.fft.rfft(x.mean(1)))**2; f = np.fft.rfftfreq(len(x), 1/SR); t = X.sum()+1e-20; r = 20*np.log10(np.sqrt((x**2).mean())+1e-9); p = 20*np.log10(np.abs(x).max()+1e-9); print(f'{n:13s} {r:5.1f} {p:5.1f} {p-r:5.1f} |', ' '.join(f'{10*np.log10(X[(f>=c)&(f<d)].sum()/t+1e-9):5.0f}' for c, d in B))
def chroma(a, b):
    x = mono[int(a*BEAT*SR):int(b*BEAT*SR)]; N_ = 1 << 17; X = np.abs(np.fft.rfft(x*np.hanning(len(x)), N_)); f = np.fft.rfftfreq(N_, 1/SR); w = (f > 60) & (f < 2200); p = 69+12*np.log2(f[w]/440); c = np.zeros(12); d = p-np.round(p); k = np.abs(d) < .3; np.add.at(c, np.round(p[k]).astype(int) % 12, X[w][k]**1.5/f[w][k]**.3); return c/c.max()
EXP = {2: 'D', 10: 'G', 16: 'Bm', 21: 'G/D', 39: 'G', 44: 'Bm', 64: 'G', 68: 'A', 72: 'D', 76: 'A', 80: 'Bm', 84: 'G', 88: 'D', 92: 'A', 96: 'G', 98: 'G', 102: 'A', 106: 'Em', 108: 'Bm', 110: 'G', 113: 'G', 117: 'Em', 124: 'G', 126: 'A', 128: 'G', 132: 'D', 136: 'Em', 140: 'A', 144: 'Bm', 148: 'Bm', 152: 'G', 155: 'C', 183: 'D', 184: 'G', 186: 'A', 188: 'B', 192: 'E', 196: 'B', 200: 'C#m', 204: 'A', 208: 'A9', 214: 'E', 218: 'A', 220: 'E'}
print('harmony (top 5 pitch classes per span)'); K = sorted(EXP)
for i, a in enumerate(K): b = min(a+4, K[i+1] if i+1 < len(K) else a+4); c = chroma(a, b); print(f'{a:5.0f} {EXP[a]:5s}', ' '.join(f'{NM[j]}{c[j]:.1f}' for j in np.argsort(-c)[:5]), end='   ' if i % 3 < 2 else '\n')
print()
