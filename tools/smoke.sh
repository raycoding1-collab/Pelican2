# smoke.sh "SHOT:frame ..." : tiny renders, 4 at a time, only to catch build errors
export S=/tmp/claude-0/s/515699210678/scratchpad/smoke; mkdir -p "$S"; cd /home/user/Pelican2
one(){ s=${1%%:*}; f=${1##*:}; timeout 100 blender -b -t 1 -P film/render.py -- $s $f $f ${W:-240} 4 "$S" > "$S/$s.$f.log" 2>&1; r=$(grep -E 'BUILD|FRAME' "$S/$s.$f.log" | tr '\n' ' '); [ -f "$S/${s}_$(printf %04d $f).exr" ] && echo "ok   $1 $r" || { echo "FAIL $1"; grep -E 'Error|File "/home' "$S/$s.$f.log" | grep -v 'Not freed' | tail -4; }; }
export -f one; echo $1 | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'one {}'
