"""Which single new anchor is compatible with a decimal primer? No guesses."""
from pathlib import Path
from string import ascii_uppercase as AZ
import os,json,sys
from bounds import build,relative,edges,arrangements,stream

def possibilities(p,a,c,k,free):
    # p and a map positions to letter indices. -1 denotes an unassigned slot.
    if c in a:
        z=p[(a.index(c)-k)%26]
        return free if z<0 else 1<<z
    mask=0
    for j,x in enumerate(a):
        if x<0:
            z=p[(j-k)%26]
            mask |= free if z<0 else 1<<z
    return mask

def run():
    assert __debug__
    f=json.load(open('inputs/cases.json'))
    ix=f['indices']; c=f['cases'][-1]
    assert c['id']=='K4'
    r=json.load(open('results/bounds.json'))
    graph=build(edges(c,ix))
    free=sum(1<<j for j,x in enumerate(AZ) if x not in c['known'])
    # Predict the known positions as a control too. For one new pair a
    # partial injection is sufficient. Other unobserved letters remain free.
    records={}
    for seed,expected in r['by_primer'].items():
        key=stream(int(seed)); rel=relative(graph,key)
        marks=[0]*97; n=0
        for p,a in arrangements(rel):
            n+=1
            for i,x in enumerate(c['cipher']):
                if marks[i]!=2**26-1:
                    marks[i]|=possibilities(p,a,ord(x)-65,key[i],free)
        assert n==expected['orbits'] and all(marks)
        for i,x in zip(ix,c['known']):
            assert marks[i]==1<<(ord(x)-65)
        records[seed]=[''.join(x for j,x in enumerate(AZ) if mask>>j&1) for mask in marks]
    seeds=sorted(records)
    rows=[]
    for i,x in enumerate(c['cipher']):
        if i in ix:continue
        counts=[sum(y in records[v][i] for v in seeds) for y in AZ]
        rows.append(dict(position=i+1,cipher=x,counts=counts,forbidden=''.join(y for y,t in zip(AZ,counts) if not t)))
    return dict(positions=rows,letters=AZ,primers=seeds,allowed=records,
                excluded_pairs=sum(len(r['forbidden']) for r in rows),
                positions_with_exclusions=sum(bool(r['forbidden']) for r in rows),
                total_pairs=73*26)
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    print(json.dumps(run(),indent=2))
