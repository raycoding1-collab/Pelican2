# prev.sh "SHOT:frame SHOT:frame ..." width spp -> graded contact sheet (2 renders at a time)
export S=/tmp/claude-0/s/515699210678/scratchpad/pv W=${2:-800} SP=${3:-12} TO=${TO:-105}
mkdir -p "$S"; cd /home/user/Pelican2
one(){ s=${1%%:*}; f=${1##*:}; timeout $TO blender -b -t 2 -P film/render.py -- $s $f $f $W $SP "$S" > "$S/$s.$f.log" 2>&1; echo "$1 exit $?"; grep -E 'Traceback|File "/home|BUILD|FRAME|Error:' "$S/$s.$f.log" | grep -v 'Not freed' | tail -6; }
export -f one; echo $1 | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'one {}'
python3 tools/sheet.py "$S/sheet.png" $1
