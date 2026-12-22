# crop.sh "SHOT:F:x,y,w,h ..." spp : pieces of the real 4K picture, graded -> scratchpad/pv/crop.png
cd /home/user/Pelican2; S=/tmp/claude-0/s/515699210678/scratchpad/pv/crop; mkdir -p $S; rm -f $S/*.exr $S/*.log $S/*.png; i=0
for t in $1; do IFS=: read s f c <<<"$t"; i=$((i+1)); mkdir -p $S/$i; CROP=$c blender -b -P film/render.py -- $s $f $f 3840 ${2:-48} $S/$i > $S/$i.log 2>&1; grep "FRAME\|Error" $S/$i.log; mv $S/$i/*.exr $S/${i}_$s.exr; done
python3 - $S <<'P'
import sys, glob, re, cv2, numpy as np, os; sys.path.insert(0,'film'); import post
S=sys.argv[1]; L={b:a for a,b in re.findall(r"@shot\('(\w+)'\)\ndef (\w+)", ''.join(open(p).read() for p in glob.glob('film/act*.py')))}; R=[]
for p in sorted(glob.glob(S+'/*.exr'), key=lambda p:int(os.path.basename(p).split('_')[0])):
    s=os.path.basename(p)[:-4].split('_')[1]; im=(post.grade(post.read_exr(p),L[s],1,vig=0,bloom=0,hal=0,ca=0)*255).astype(np.uint8)[...,::-1]; cv2.putText(im:=im.copy(),s,(6,18),0,.5,(255,255,255),1,cv2.LINE_AA); R.append(im); cv2.imwrite(p[:-4]+'.png',im)
w=max(i.shape[1] for i in R); cv2.imwrite(S+'.png',np.vstack([cv2.copyMakeBorder(i,0,4,0,w-i.shape[1],cv2.BORDER_CONSTANT) for i in R])); print([i.shape for i in R])
P
