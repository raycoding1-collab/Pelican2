# local.sh NAME "SHOT:frame ..." width spp threads : sequential local previews, graded into farm/NAME like the farm does
export S=/tmp/claude-0/s/515699210678/scratchpad/farm/$1 W=${3:-640} SP=${4:-10} TH=${5:-3}; mkdir -p "$S"; cd /home/user/Pelican2
for i in $2; do s=${i%%:*}; f=${i##*:}; [ -f "$S/${s}_$(printf %04d $f).jpg" ] && continue
  timeout 150 blender -b -t $TH -P film/render.py -- $s $f $f $W $SP "$S" > "$S/$s.$f.log" 2>&1
  python3 - "$S" $s $f <<'P'
import sys,re,glob,os; sys.path.insert(0,'film'); import post,cv2,numpy as np
S,s,f=sys.argv[1],sys.argv[2],int(sys.argv[3]); L={b:a for a,b in re.findall(r"@shot\('(\w+)'\)\ndef (\w+)",''.join(open(p).read() for p in glob.glob('film/act*.py')))}; p=f'{S}/{s}_{f:04d}.exr'
if os.path.exists(p): im=post.grade(post.read_exr(p),L[s],f); cv2.imwrite(p[:-3]+'jpg',(im*255+.5).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93]); os.remove(p)
else: print('FAIL',s,f)
P
done; echo done
