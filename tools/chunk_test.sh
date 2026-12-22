# chunk_test.sh "SHOTS" jobs : same frame, two chunkings, must be identical
O=/tmp/claude-0/s/515699210678/scratchpad/chunk; mkdir -p $O; cd /home/user/Pelican2
one() { s=$1; n=$(python3 -c "import sys;sys.path.insert(0,'film');from timeline import starts;print(starts()[0]['$s'][1])"); k=$((n*3/5)); [ $k -lt 3 ] && k=3
  timeout 400 blender -b -t 2 -P tools/chunk_dump.py -- $s 1 $n $k $O/$s.a.npz > $O/$s.a.log 2>&1; timeout 200 blender -b -t 2 -P tools/chunk_dump.py -- $s $k $((k+1)) $k $O/$s.b.npz > $O/$s.b.log 2>&1
  python3 - $s $k $O <<'P'
import sys, os, numpy as np
s,k,O=sys.argv[1:4]
try: A,B=np.load(f'{O}/{s}.a.npz'),np.load(f'{O}/{s}.b.npz')
except Exception as e: print(f'{s} BUILD FAILED', e); raise SystemExit
bad=[]; miss=set(A.files)^set(B.files)
for q in A.files:
    if q in B.files and A[q].size+B[q].size:
        a,b=A[q],B[q]
        if a.shape!=b.shape: bad.append((9e9,q,a.shape,b.shape)); continue
        d=float(np.nanmax(np.abs(a.astype(float)-b.astype(float)))) if a.size else 0.
        if np.isnan(a.astype(float)).any(): bad.append((9e9,q,'NaN'))
        if d>2e-3*max(1,float(np.abs(a).max())*.02): bad.append((round(d,4),q))
[os.remove(f"{O}/{s}.{c}.npz") for c in "ab"]; bad.sort(key=lambda t:-t[0]); print(f'{s} frame {k}: {len(A.files)} items,', 'IDENTICAL' if not bad and not miss else f'{len(bad)} DIFFER {bad[:5]} missing {list(miss)[:4]}', flush=True)
P
}
export -f one; export O; echo $1 | tr ' ' '\n' | xargs -P ${2:-2} -I{} bash -c 'one {}'
