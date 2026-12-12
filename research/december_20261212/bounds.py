"""Exact keyword lower bounds for the doubly mixed Gromark model. Python 3.11+."""
import json, itertools, random, os
from pathlib import Path
from string import ascii_uppercase as AZ
from collections import defaultdict
from gromark import stream

def edges(c,ix):
    return [(ord(x)-65,ord(c['cipher'][i])-65+26,i) for x,i in zip(c['known'],ix,strict=True)]

def build(rows):
    # A component has only one free additive offset. Each stored label is a
    # letter of P (0..25) or C (26..51). Use one spanning forest for every seed.
    adj=defaultdict(list)
    for p,c,i in rows:
        adj[p].append((c,i,1))
        adj[c].append((p,i,-1))
    seen=set()
    parts=[]
    for root in sorted(adj):
        if root in seen: continue
        paths=[root]; seen.add(root)
        tree=[]; check=[]
        for x in paths:
            for y,i,s in adj[x]:
                if y not in seen:
                    paths.append(y); seen.add(y)
                    tree.append((x,y,i,s))
                elif s==1: check.append((x,y,i))
        parts.append((paths,tree,check))
    return sorted(parts,key=lambda p:-len(p[0]))

def relative(parts,k):
    result=[]
    v=[0]*52
    for vertices,tree,check in parts:
        for a,b,i,s in tree: v[b]=(v[a]+s*k[i])%26
        if any((v[b]-v[a]-k[i])%26 for a,b,i in check): return None
        occupied={(x//26,v[x]) for x in vertices}
        if len(occupied)<len(vertices): return None
        result.append([(x,v[x]) for x in vertices])
    return result

def arrangements(parts):
    # Factor out simultaneous rotation by placing the first root at 0.
    shifts=[]
    for j,part in enumerate(parts):
        choices=[]
        for delta in range(26 if j else 1):
            placed=[(x,(v+delta)%26) for x,v in part]
            mask=sum(1<<((x//26)*26+d) for x,d in placed)
            choices.append((mask,placed))
        shifts.append(choices)
    ring=[-1]*52
    def visit(n,bits):
        if n==len(parts):
            yield ring[:26],ring[26:]
            return
        for mask,placed in shifts[n]:
            if not mask&bits:
                for x,d in placed: ring[x//26*26+d]=x%26
                yield from visit(n+1,bits|mask)
                for x,d in placed: ring[x//26*26+d]=-1
    yield from visit(0,0)

def successor(used,n=26):
    # next[x+1] is the first unassigned letter larger than x
    nxt=[n]*(n+1)
    for x in reversed(range(n)):
        nxt[x]=nxt[x+1] if x in used else x
    return nxt

def longest(ring,nxt):
    # First occurrence of a contradiction ends each consecutive sorted tail.
    n=len(ring)
    best=0; origin=0
    seq=ring+ring
    for j in range(n):
        prev=-1; t=j
        while t<j+n:
            x=seq[t]
            if x==-1: x=nxt[prev+1]
            if x==n or x<=prev: break
            prev=x; t+=1
        if t-j>best: best=t-j; origin=j
    return n-best,origin

def materialize(ring,cut,nxt):
    size,start=cut
    n=len(ring); a=ring.copy(); prev=-1
    for r in range(n-size):
        j=(start+r)%n
        if a[j]<0: a[j]=nxt[prev+1]
        prev=a[j]
    missing=iter(sorted(set(range(n))-set(a)))
    a=[next(missing) if v<0 else v for v in a]
    assert sorted(a)==list(range(n))
    a=''.join(AZ[x] for x in a)
    word=(a+a)[start+n-size:start+n]
    b=word+''.join(x for x in AZ[:n] if x not in word)
    assert (a+a)[start+n-size:][:size]==word
    assert (a+a)[(start-size)%n:(start-size)%n+n]==b
    return a,word,(start-size)%n

def inverse_check(rows,k,p,c,sign):
    return all((c.index(AZ[y-26])-p.index(AZ[x])-sign*k[i])%26==0 for x,y,i in rows)

def test():
    rng=random.Random(2026121202)
    for n in range(3,9):
        for _ in range(32):
            ring=rng.sample(range(n),n)
            for j in rng.sample(range(n),rng.randrange(min(5,n)+1)): ring[j]=-1
            nxt=successor(set(ring),n)
            got=longest(ring,nxt)
            materialize(ring,got,nxt)
            # Independent completion of all missing cells, all origins.
            best=n
            for rest in itertools.permutations(set(range(n))-set(ring)):
                free=iter(rest)
                a=[x if x!=-1 else next(free) for x in ring]
                for j in range(n):
                    z=a[j:]+a[:j]
                    t=max([i for i in range(1,n) if z[i-1]>z[i]] or [0])
                    # At a descent the left letter must be in the prefix.
                    best=min(t,best)
            assert best==got[0], (ring,best,got)
    return 192

def verify_plants(data):
    for c in data['cases'][:24]:
        p=c.get('expected') or c['excluded']
        mask=p['plaintext_positions']; ca=p['alphabet']
        k=stream(int(p['primer']))
        row=edges(c,data['indices'])
        good=all((ca.index(AZ[b-26])-mask[AZ[a]]-p['sign']*k[i])%26==0 for a,b,i in row)
        assert good==('expected' in c)
        if good:
            rel=relative(build(row),k)
            assert rel
            for part in rel:
                def pos(x): return mask[AZ[x]] if x<26 else ca.index(AZ[x-26])
                assert len({(pos(x)-p['sign']*v)%26 for x,v in part})==1
            a,b=next(arrangements(rel))
            alpha=[''.join(AZ[x] if x!=-1 else '?' for x in t) for t in [a,b]]
            assert inverse_check(row,k,*alpha,1)
    return 12

def run():
    assert __debug__
    data=json.loads(Path('inputs/cases.json').read_text())
    t=test(); u=verify_plants(data)
    print('Small exhaustive and planted checks passed',file=__import__('sys').stderr,flush=True)
    c=data['cases'][-1]; ix=data['indices']
    assert c['id']=='K4'
    rows=edges(c,ix); graph=build(rows)
    # Independent recurrence by propagation of basis vectors mod 10.
    basis=[[int(i==j) for i in range(5)] for j in range(5)]
    while len(basis)<97: basis.append([(x+y)%10 for x,y in zip(basis[-5],basis[-4])])
    pa=successor({p for p,q,i in rows}); ca=successor({q-26 for p,q,i in rows})
    valid={}
    for v in range(100000):
        k=stream(v)
        rel=relative(graph,k)
        if rel is None: continue
        assert k==[sum(x*y for x,y in zip(vec,k))%10 for vec in basis]
        valid[v]=rel
    result={}
    for v,rel in valid.items():
        k=stream(v)
        count=0
        opt={}; witnesses={}
        for p,a in arrangements(rel):
            count+=1
            for sign in (1,-1):
                # Reflection flips the sign. It commutes with joint translation up to rotation.
                if sign==1: x,y=p,a
                else: x,y=p[::-1],a[::-1]
                pp=longest(x,pa); cc=longest(y,ca)
                for obj,val in [('cipher',cc[0]),('plain',pp[0]),('both_max',max(pp[0],cc[0])),('sum',pp[0]+cc[0])]:
                    if opt.get(obj,99)<=val: continue
                    opt[obj]=val
                    pt=materialize(x,pp,pa); ct=materialize(y,cc,ca)
                    assert inverse_check(rows,k,pt[0],ct[0],sign)
                    witnesses[obj]=dict(sign=sign,plain=pt,cipher=ct)
        result[f'{v:05d}']=dict(orbits=count,minima=opt,witnesses=witnesses)
    good=[x for x in result.values() if x['orbits']]
    best={obj:min(x['minima'][obj] for x in good) for obj in ('cipher','plain','both_max','sum')} if good else {}
    return dict(primers=100000,component_sizes=[len(g[0]) for g in graph],relative_pass=len(valid),
                packable=len(good),positive_controls=u,tampered_checks=u,mini_instances=t,minimum=best,
                plus_sign_orbits=sum(x['orbits'] for x in good),complete=True,by_primer=result)

if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    print(json.dumps(run(),indent=2))
