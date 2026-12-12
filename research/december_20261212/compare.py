"""Pass the continuous string from the cited public reconstruction on stdin."""
import json, sys, hashlib
from pathlib import Path
msg=''.join(c for c in sys.stdin.read().upper() if 'A'<=c<='Z')
assert len(msg)==97 and msg[21:34]=='EASTNORTHEAST' and msg[63:74]=='BERLINCLOCK'
t=json.loads(Path('results/next_letter.json').read_text())
s=set(t['primers'])
zero=[]
for r in t['positions']:
    i=r['position']-1
    valid={v for v in t['primers'] if msg[i] in t['allowed'][v][i]}
    assert len(valid)==r['counts'][ord(msg[i])-65]
    if not valid:zero.append([i+1,msg[i]])
    s&=valid
print(json.dumps(dict(source='https://solvekryptos.com/solution',verified_plaintext=False,
    sha256=hashlib.sha256(msg.encode()).hexdigest(),alone_incompatible=zero,possible_by_intersection=sorted(s)),indent=2))
