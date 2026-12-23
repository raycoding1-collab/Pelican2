"""The cut: timeline frames [A, B) -> graded, titled, letterboxed video segment.
   cut.py SRC OUT A B WIDTH [hevc|h264|preview] [step]      SRC holds SHOT_0001.exr (or graded .jpg for the animatic)"""
import sys, os, re, glob, subprocess, numpy as np, cv2, math
import multiprocessing
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_)
from timeline import EDIT, starts
import post, titles
S, TOTAL = starts(); LOOKS = {b: a for a, b in re.findall(r"@shot\('(\w+)'\)\ndef (\w+)", ''.join(open(p).read() for p in glob.glob(H_+'/act*.py')))}
TWEAK = {}                                     # per-shot trims on top of the world's look, set after reviewing the frames
sm = titles.sm
def light(s, f, n):
    """exposure moves at the joins: (multiplier, added white)"""
    if s == 'S01': return float(sm(f, 0, 26))**2, 0.
    if s == 'S30': return float(sm(f, 0, 34))**2, 0.
    if s == 'S29' and f >= n-8: k = (f-(n-8))/7.; return 2**(2.2*k*k), 3.2*k**2.2
    return 1., 0.
def mood(x, s, f, n):
    """colour that changes inside a shot: the morning turns warm as he hears the bell"""
    if s == 'S33': k = float(sm(f, 20, 62)); x = x*(np.array([1+.20*k, 1+.035*k, 1-.16*k], np.float32)*2**(.18*k))
    return x
def find(t):
    for s, (a, n, k) in S.items():
        if a <= t < a+n: return s, t-a, n, k
def pic(t, src, W, step=1):
    s, f, n, k = find(t); H = int(round(W*1608/3840/2))*2; seed = t
    if k == 'k' and s != 'END': return np.zeros((H, W, 3), np.float32)
    if s == 'END': return titles.end(f, W, H, seed)
    if k == 'c': return titles.card(s, f, n, W, H, seed)
    q = f//step*step+1; p = f'{src}/{s}_{q:04d}'; m, w = light(s, f, n)
    if os.path.exists(p+'.exr'):
        x = post.read_exr(p+'.exr')
        if x.shape[1] != W: x = cv2.resize(x, (W, H), interpolation=cv2.INTER_AREA)
        if s == 'TITLE': return titles.title(x, f, seed, 'finale', **TWEAK.get(s, {}))
        return post.grade(mood(x, s, f, n)*m+w, LOOKS[s], seed, **TWEAK.get(s, {}))
    if os.path.exists(p+'.jpg'):
        x = cv2.resize(cv2.imread(p+'.jpg')[..., ::-1].astype(np.float32)/255, (W, H), interpolation=cv2.INTER_AREA)
        return titles.title(x**2.2*1.2, f, seed) if s == 'TITLE' else np.clip(x*min(m, 1.)+w*.3, 0, 1)
    if '--strict' in sys.argv: raise FileNotFoundError(p)
    z = np.full((H, W, 3), .12, np.float32); z[..., 0] = .3; return z
def frame(a):
    t, src, W, step, deep = a; y = pic(t, src, W, step); h = y.shape[0]; HH = W*9//16//2*2; o = np.zeros((HH, W, 3), np.uint16 if deep else np.uint8); y0 = (HH-h)//2; k = 65535 if deep else 255
    if not deep: r = np.random.default_rng(t); y = y+(r.random(y.shape, np.float32)-.5)/255
    o[y0:y0+h] = np.clip(y*k+.5, 0, k); return o.tobytes()
ENC = {'hevc': (1, '-c:v libx265 -preset slow -crf 15 -pix_fmt yuv420p10le -profile:v main10 -tag:v hvc1 -x265-params keyint=48:min-keyint=24:open-gop=0:aq-mode=3:psy-rd=2.0:psy-rdoq=1.5:rc-lookahead=40:colorprim=bt709:transfer=bt709:colormatrix=bt709:repeat-headers=1:log-level=error:high-tier=1:vbv-maxrate=95000:vbv-bufsize=50000'),
       'h264': (0, '-c:v libx264 -preset slow -crf 16 -maxrate 70M -bufsize 50M -pix_fmt yuv420p -profile:v high -level 5.1 -bf 3 -g 48 -keyint_min 24 -flags +cgop -aq-mode 3 -x264-params deblock=-1,-1'),
       'preview': (0, '-c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p')}
def run(src, outs, A, B, W, step=1, procs=None):
    """outs: {path: codec}; one grading pass feeds every encoder"""
    ps = []; deep = any(ENC[c][0] for c in outs.values())
    for o, c in outs.items(): ps.append(subprocess.Popen(['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb48le' if deep else 'rgb24', '-s', f'{W}x{W*9//16//2*2}', '-r', '24', '-i', '-', '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int:sws_dither=ed']+ENC[c][1].split()+['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', o], stdin=subprocess.PIPE))
    with multiprocessing.get_context('fork').Pool(procs or os.cpu_count(), initializer=cv2.setNumThreads, initargs=(1,)) as P:
        for i, b in enumerate(P.imap(frame, [(t, src, W, step, deep) for t in range(A, B)], 1)):
            for p in ps: p.stdin.write(b)
            if i % 60 == 0: print('frame', A+i, flush=True)
    for p in ps: p.stdin.close(); assert p.wait() == 0
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; run(a[0], {a[1]: a[5] if len(a) > 5 else 'preview'}, int(a[2]), min(int(a[3]), TOTAL), int(a[4]), int(a[6]) if len(a) > 6 else 1)
