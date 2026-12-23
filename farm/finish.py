"""Finishing on the farm.
 plan               -> matrix of timeline segments (+ which shots each needs)
 fetch RUNS SHOTS   -> download the EXR artifacts for these shots
 seg A B            -> grade + title + encode one segment (HEVC 10-bit and H.264), plus QC stills
 join               -> lossless concat of all segments, add sound, make a 1080p copy, verify"""
import json, os, sys, subprocess, glob, shutil
sys.path.insert(0, 'film'); from timeline import EDIT, starts
J = json.load(open('farm/finish.json')); S, TOTAL = starts(); R = os.environ.get('GITHUB_REPOSITORY', ''); sh = lambda *a, **k: subprocess.run(a, check=True, **k)
def shots(a, b): return [s for s, (t, n, k) in S.items() if k == 'r' and t < b and t+n > a]
if sys.argv[1] == 'plan':
    a, b = J.get('range', [0, TOTAL]); n = J.get('segments', 20); w = [2.2 if k == 'r' else 1. for s, (t, m, k) in S.items() for _ in range(m)][a:b]; tot = sum(w); cuts = [a]; acc = 0.
    for i, x in enumerate(w):
        acc += x
        if acc >= tot*len(cuts)/n and len(cuts) < n: cuts.append(a+i+1)
    cuts.append(b); m = {'include': [{'id': i, 'a': p, 'b': q, 'shots': ' '.join(shots(p, q))} for i, (p, q) in enumerate(zip(cuts, cuts[1:]))]}
    open(os.environ.get('GITHUB_OUTPUT', '/dev/stdout'), 'a').write('matrix='+json.dumps(m)+'\n')
elif sys.argv[1] == 'fetch':
    os.makedirs('exr', exist_ok=True)
    for r in J['runs']:                                   # later runs overwrite earlier ones: re-rendered shots win
        for s in sys.argv[2:]:
            shutil.rmtree('dl', ignore_errors=True); p = subprocess.run(['gh', 'run', 'download', str(r), '-R', R, '-p', f'exr-{s}-*', '-D', 'dl'], capture_output=True, text=True); f = glob.glob('dl/**/*.exr', recursive=True); print(r, s, len(f), p.stderr.strip()[:200], flush=True); [shutil.move(x, 'exr/'+os.path.basename(x)) for x in f]
elif sys.argv[1] == 'seg':
    import cut, cv2, numpy as np; a, b = int(sys.argv[2]), int(sys.argv[3]); os.makedirs('seg', exist_ok=True); os.makedirs('qc', exist_ok=True); W = J.get('width', 3840); sys.argv.append('--strict')
    cut.run('exr', {f'seg/hevc_{a:05d}.mkv': 'hevc', f'seg/h264_{a:05d}.mkv': 'h264'}, a, b, W)
    for t in range(a, b):
        if t % J.get('qc', 12) == 0:
            sh('ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{max(0., (t-a)/24-.01):.4f}', '-i', f'seg/h264_{a:05d}.mkv', '-frames:v', '1', '-vf', 'crop=iw:iw*1608/3840,scale=960:-2:flags=area', '-q:v', '3', f'qc/{t:05d}_{cut.find(t)[0]}_{cut.find(t)[1]+1:04d}.jpg')
        if (t-a) % 60 == 30: sh('ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{max(0., (t-a)/24-.01):.4f}', '-i', f'seg/hevc_{a:05d}.mkv', '-frames:v', '1', '-vf', 'crop=1600:900', '-q:v', '2', f'qc/crop_{t:05d}_{cut.find(t)[0]}.jpg')
elif sys.argv[1] == 'join':
    N = J['name']; os.makedirs('out', exist_ok=True)
    for c, ext, au in (('hevc', 'mov' if False else 'mp4', []), ('h264', 'mp4', [])):
        L = sorted(glob.glob(f'segs/**/{c}_*.mkv', recursive=True), key=os.path.basename);   # by start frame, not by folder (seg-10 sorts before seg-2)
        print([os.path.basename(x) for x in L]); open(f'{c}.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in L)); o = f'out/{N}_4K_{"HEVC10" if c == "hevc" else "H264"}.mp4'
        sh('ffmpeg', '-y', '-loglevel', 'warning', '-f', 'concat', '-safe', '0', '-i', f'{c}.txt', '-i', 'audio/mix.flac', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-bsf:v', ('h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1,' if c == 'h264' else '')+'setts=time_base=1/24000:pts=round(PTS*TB*24)*1000:dts=round(DTS*TB*24)*1000:duration=1000', '-c:a', 'aac', '-b:a', '384k', '-movflags', '+faststart', '-metadata', 'title=The Long Way South', *(['-tag:v', 'hvc1'] if c == 'hevc' else []), o)
    sh('ffmpeg', '-y', '-loglevel', 'warning', '-i', f'out/{N}_4K_HEVC10.mp4', '-map', '0', '-vf', 'scale=1920:1080:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(J.get('hd_crf', 18)), '-maxrate', '14M', '-bufsize', '28M', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'copy', '-movflags', '+faststart', f'out/{N}_1080p.mp4')
    for f in sorted(glob.glob('out/*.mp4')):
        q = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_read_packets,duration,pix_fmt,color_space:format=size,bit_rate,duration', '-of', 'json', f], capture_output=True, text=True).stdout); print(f, json.dumps(q)); v = [s for s in q['streams'] if s.get('width')][0]; a, b = J.get('range', [0, TOTAL]); assert int(v['nb_read_packets']) == b-a, 'frame count'
        e = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'null', '-'], capture_output=True, text=True).stderr; print('decode errors:', len(e), e[:400]); assert not e
