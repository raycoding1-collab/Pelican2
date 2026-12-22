"""Splits farm/job.json into balanced bins -> GitHub Actions matrix.
job: {"name","width","spp","jobs","items":["S01:60","S03:1-135"],"exr":bool,"chunk":frames}"""
import json, os, sys
sys.path.insert(0, 'film'); from timeline import starts
J = json.load(open('farm/job.json')); ST = starts()[0]; cost = json.load(open('farm/cost.json')) if os.path.exists('farm/cost.json') else {}
SETUP = J.get('setup', 14.); tasks = []
for it in J['items']:
    s, _, r = it.partition(':'); r = r or 'all'; step = 1
    if '/' in r: r, step = r.split('/'); step = int(step)
    a, b = (1, ST[s][1]) if r == 'all' else map(int, r.split('-')) if '-' in r else (int(r), int(r)); c1 = cost.get(s, J.get('sec', 20.)); n = (max(1, round(J['minutes']*60/c1)) if 'minutes' in J else J.get('chunk', 10**6))*step
    if 'minutes' in J: tot = (b-a)//step+1; n = -(-tot//max(1, round(tot*step/n)))*step      # equal pieces, no short leftovers
    while a <= b: e = min(b, a+n-1); k = (e-a)//step+1; tasks.append((SETUP+k*c1, f'{s}:{a}-{e}/{step}')); a += ((e-a)//step+1)*step
N = min(J.get('jobs', 20), len(tasks))
if J.get('queue'):                     # many small jobs, GitHub hands the next one to whichever runner frees up
    tasks.sort(reverse=True); bins = [[t[1]] for t in tasks]; load = [t[0] for t in tasks]
else:
    bins = [[] for _ in range(N)]; load = [0.]*N
    for c, t in sorted(tasks, reverse=True): i = load.index(min(load)); bins[i].append(t); load[i] += c
tag = lambda t: '{}-{:04d}-{}'.format(t.split(':')[0], int(t.split(':')[1].split('-')[0]), t.split('-')[1].replace('/', 's'))
m = {'include': [{'id': i, 'items': ' '.join(b), 'tag': tag(b[0])} for i, b in enumerate(bins)]}
print(f'{len(tasks)} tasks, {len(bins)} jobs, longest {max(load)/60:.1f} min, total {sum(load)/3600:.2f} h', file=sys.stderr)
with open(os.environ.get('GITHUB_OUTPUT', '/dev/stdout'), 'a') as f:
    f.write('matrix='+json.dumps(m)+'\n'); [f.write(f'{k}={v}\n') for k, v in dict(name=J['name'], width=J['width'], spp=J['spp'], exr=str(bool(J.get('exr'))).lower(), os=J.get('os', 'ubuntu-latest')).items()]
