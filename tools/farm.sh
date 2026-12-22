# farm.sh NAME WIDTH SPP "items" : push a job
cd /home/user/Pelican2
python3 - "$@" <<'P'
import json,sys
n,w,s,i=sys.argv[1:5]; json.dump(dict(name=n,width=int(w),spp=int(s),jobs=20,items=i.split()),open('farm/job.json','w'),indent=0)
P
python3 farm/plan.py >/dev/null && git add -A && git commit -qm "Farm job $1

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01TN6JeD1U27yg9VsmMZEDjZ" && git push -q 2>&1 | tail -2; git log --oneline | head -1
