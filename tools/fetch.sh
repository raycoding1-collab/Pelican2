# fetch.sh NAME : wait for the job's preview archive (up to ~100 s per call), unpack, build sheets
D=/tmp/claude-0/s/515699210678/scratchpad/farm/$1; mkdir -p "$D"; R=raycoding1-collab/Pelican2
for i in $(seq 1 ${T:-9}); do
  st=$(gh api "repos/$R/actions/runs?per_page=5" --jq "[.workflow_runs[]|select(.name==\"farm\")][0]|.status+\" \"+(.conclusion//\"-\")+\" \"+(.id|tostring)")
  set -- $1 $st; [ "$2" = completed ] && break; sleep 10; done
echo "run $4 $2 $3"; [ "$2" = completed ] || exit 0
curl -sSL --max-time 90 -o "$D.tar" "https://github.com/$R/releases/download/farm-previews/$1.tar" && tar xf "$D.tar" -C "$D" && ls "$D" | grep -c jpg; grep -lE 'Traceback' "$D"/*.log
