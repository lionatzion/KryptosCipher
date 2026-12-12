"""Independent check via merging equations and counting letters in open intervals.
This script imports no project solver code. It uses one based anchor locations.
"""
from pathlib import Path
import json,os
from string import ascii_uppercase as ABC
os.chdir(Path(__file__).resolve().parent)

def generate(v):
    d=[]
    for j in range(5):
        v,t=divmod(v,10)
        d.insert(0,t)
    return [None]+d+extend(d.copy())

def extend(d):
    for i in range(92):
        d.append((d[i]+d[i+1])%10)
    return d[5:]

def separate(pairs,k):
    # Positive 1..26 = plaintext, negative = ciphertext. Merge relative
    # position dictionaries by shifting the group of the second endpoint.
    group={x:{x:0} for p,c,i in pairs for x in (p,c)}
    for p,c,i in pairs:
        x,y=group[p],group[c]
        need=(k[i]+x[p]-y[c])%26
        if x is y:
            if need: return
        else:
            for b,h in y.items():
                x[b]=(h+need)%26
                group[b]=x
    pieces=[]
    for b,r in group.items():
        if b!=min(r): continue
        if len(set((t>0,z) for t,z in r.items()))!=len(r): return
        pieces.append(r)
    # Normalize the component containing R, not the largest one.
    pieces.sort(key=lambda r:(18 not in r,-len(r)))
    return pieces

def place(pieces):
    state={}
    def go(j):
        if j==len(pieces):
            yield state
            return
        part=pieces[j]
        for rot in range(1 if j==0 else 26):
            coords=[(letter>0,(q+rot)%26) for letter,q in part.items()]
            if any(loc in state for loc in coords): continue
            state.update(zip(coords,map(abs,part)))
            yield from go(j+1)
            for loc in coords: del state[loc]
    yield from go(0)

def gaps(known):
    # A sorted arc through fixed letters x..y is possible exactly when the
    # free letters in each open interval cover all the unfilled positions.
    occupied=sorted(known)
    letters=sorted(known.values())
    rank={v:v-j-1 for j,v in enumerate(letters)}
    free=26-len(letters)
    stops=occupied+[x+26 for x in occupied]
    best=0
    n=len(occupied)
    for j,slot in enumerate(occupied):
        x=known[slot]
        left_gap=slot-(stops[j-1] if j else occupied[-1]-26)-1
        best=max(best,left_gap)
        start=slot-min(left_gap,rank[x])
        for u in range(j,j+n):
            v=known[stops[u]%26]
            room=stops[u+1]-stops[u]-1
            right=min(room,free-rank[v])
            best=max(best,min(26,stops[u]+right-start+1))
            w=known[stops[u+1]%26]
            if w<=v or rank[w]-rank[v]<room: break
    return 26-best

def verify():
    assert __debug__
    data=json.load(open('inputs/data.json'))
    out=json.load(open('results/bounds.json'))
    anchors={**dict(enumerate('EASTNORTHEAST',22)),**dict(enumerate('BERLINCLOCK',64))}
    pairs=[(ABC.index(p)+1,-1-ABC.index(data['cipher'][i-1]),i) for i,p in anchors.items()]
    keys=set(); count=0
    for seed in range(100000):
        k=generate(seed)
        if k[28]!=k[66]: continue  # the same R -> P occurs twice
        parts=separate(pairs,k)
        if parts is None: continue
        name='%05d'%seed
        keys.add(name)
        check=out['by_primer'][name]
        n=0; low=[100]*4
        for state in place(parts):
            n+=1
            for sign in [1,-1]:
                a,b=[gaps({(z*sign)%26:v for (side,z),v in state.items() if side==which})
                     for which in [False,True]]
                low=[min(prev,t) for prev,t in zip(low,(a,b,max(a,b),a+b))]
        assert n==check['orbits'] and low==[check['minima'][obj] for obj in ('cipher','plain','both_max','sum')]
        count+=n
        for obj,w in check['witnesses'].items():
            for side in ('cipher','plain'):
                alpha,prefix,cut=w[side]
                assert ''.join(sorted(alpha))==ABC
                assert alpha[cut:]+alpha[:cut]==''.join(dict.fromkeys(prefix+ABC))
            a,b=len(w['cipher'][1]),len(w['plain'][1])
            assert check['minima'][obj]==dict(cipher=a,plain=b,both_max=max(a,b),sum=a+b)[obj]
            for p,c,i in pairs:
                assert w['cipher'][0][(w['plain'][0].index(ABC[p-1])+w['sign']*k[i])%26]==ABC[-c-1]
    assert keys==set(out['by_primer']) and len(keys)==out['relative_pass']==out['packable']
    assert count==out['plus_sign_orbits']
    assert out['minimum']=={o:min(x['minima'][o] for x in out['by_primer'].values()) for o in out['minimum']}
    print(json.dumps(dict(primers_checked=100000,consistent=len(keys),placements=count,
            reflected_and_original=2*count,minimum=out['minimum'],all_witnesses_checked=True),indent=2))
if __name__=='__main__':verify()
