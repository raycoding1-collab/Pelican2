# usage: st.sh name view w h spp pose crab
S=/tmp/claude-0/s/515699210678/scratchpad/st
timeout 110 blender -b -t ${T:-2} -P /home/user/Pelican2/tools/studio.py -- $S/$1.png $2 $3 $4 $5 "$6" "$7" 2>&1 | grep -E 'Error:|error|Traceback|line'
exit 0
