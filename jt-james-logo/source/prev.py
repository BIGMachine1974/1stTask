import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor as X
views=json.load(open('views.json'));names=sys.argv[2:] or list(views)
def go(n):
    a=dict(views[n]);a['name']=n;a.setdefault('threads',4);a['k']=a.get('k',1)*float(sys.argv[1])
    p=subprocess.run(['v/bin/python','render.py',json.dumps(a)],capture_output=True,text=True)
    return n+' '+(p.stdout.strip().splitlines() or [''])[-1]+('' if p.returncode==0 else p.stderr[-500:])
with X(2) as e:
    for r in e.map(go,names):print(r)
