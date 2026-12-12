"""Recompute every single-letter extension using the independent merger."""
from verify_bounds import separate,place,generate,ABC
import json
def check():
    assert __debug__
    ct=json.load(open('inputs/data.json'))['cipher']
    out=json.load(open('results/next_letter.json'))
    anchors={**dict(enumerate('EASTNORTHEAST',22)),**dict(enumerate('BERLINCLOCK',64))}
    pairs=[(ABC.index(p)+1,-1-ABC.index(ct[i-1]),i) for i,p in anchors.items()]
    blank=set(ABC)-set(anchors.values())
    full=set(ABC)
    verified=0
    for seed in out['primers']:
        k=generate(int(seed)); parts=separate(pairs,k)
        options=[set() for _ in ct]
        for state in place(parts):
            p={ABC[v-1]:h for (side,h),v in state.items() if side}
            a={ABC[v-1]:h for (side,h),v in state.items() if not side}
            open_p=set(range(26))-set(p.values())
            open_a=set(range(26))-set(a.values())
            for i,x in enumerate(ct):
                seen=options[i]
                if seen==full: continue
                # Instead of decrypting the candidate position, encrypt each
                # possible input to ask whether it lands in an allowed slot.
                step=k[i+1]
                ok={a[x]} if x in a else open_a
                for y,z in p.items():
                    if (z+step)%26 in ok: seen.add(y)
                if any((z+step)%26 in ok for z in open_p):seen.update(blank)
        assert [''.join(sorted(v)) for v in options]==out['allowed'][seed]
        verified+=1
    for row in out['positions']:
        i=row['position']-1
        assert row['cipher']==ct[i] and i+1 not in anchors
        counts=[sum(x in v[i] for v in out['allowed'].values()) for x in ABC]
        assert counts==row['counts'] and ''.join(x for n,x in zip(counts,ABC) if n==0)==row['forbidden']
    assert len(out['positions'])==len(set(x['position'] for x in out['positions']))==73
    return dict(primers=verified,cells_verified=verified*97*26,disagreements=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
