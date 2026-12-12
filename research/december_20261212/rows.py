"""A shared, unrestricted periodic key, with resets and directions set per line."""
from itertools import product
from string import ascii_uppercase as STD
from random import Random
from pathlib import Path
from functools import lru_cache
import json,os
KA='KRYPTOSABCDEFGHIJLMNQUVWXZ'
ALPH={'STD':STD,'KA':KA}
MODES=list(product(ALPH,ALPH,(1,-1)))
LENS=(13,3,8)
PLACES=tuple(range(21,34))+tuple(range(63,74))

def needs(c,p,mode):
    a,b,s=mode
    return tuple((ALPH[b].index(c[i])-s*ALPH[a].index(x))%26 for i,x in zip(PLACES,p,strict=True))

def segments(d,cut):
    return tuple(d[i:j] for i,j in zip((0,)+cut,cut+(24,)))

@lru_cache(maxsize=16384)
def allowed(a,b,p):
    # Delta = start of b minus start of a. Forbid every unequal overlap.
    bad={(i-j)%p for i,x in enumerate(a) for j,y in enumerate(b) if x!=y}
    return tuple(i for i in range(p) if i not in bad)

def agrees(a,p):
    return a[p:]==a[:-p]

def build_key(lines,p,starts):
    key=[None]*p
    for line,start in zip(lines,starts):
        for j,x in enumerate(line):
            u=(start+j)%p
            if key[u] is not None and x!=key[u]:return None
            key[u]=x
    return key

def fits(parts,p):
    # Normalize the first piece by simultaneous rotation and reflection.
    if not all(agrees(r,p) for r in parts):return
    a,b,c=parts
    for db,dc in product((1,-1),repeat=2):
        y,z=b[::db],c[::dc]
        ab,ac=allowed(a,y,p),allowed(a,z,p)
        if not ab or not ac:continue
        bc=set(allowed(y,z,p))
        for j in ab:
            for k in ac:
                if (k-j)%p in bc:
                    yield (db,dc,j,k)

def detail(parts,p,h):
    db,dc,j,k=h
    key=build_key([parts[0],parts[1][::db],parts[2][::dc]],p,[0,j,k])
    assert key is not None
    return dict(period=p,directions=[1,db,dc],starts=[0,(j if db==1 else j+len(parts[1])-1)%p,
        (k if dc==1 else k+len(parts[2])-1)%p],free=key.count(None),repeat_checks=24-p+key.count(None),key=key)

def check_recipe(parts,r):
    for l,s,d in zip(parts,r['starts'],r['directions']):
        assert all(r['key'][(s+d*j)%r['period']]==v for j,v in enumerate(l))

def direct(parts,p):
    # Cross-check by writing actual key slots without pairwise constraints.
    return {(db,dc,j,k) for db,dc in product((1,-1),repeat=2)
            for j,k in product(range(p),repeat=2)
            if build_key((parts[0],parts[1][::db],parts[2][::dc]),p,(0,j,k)) is not None}

def plant():
    r=Random(2026121203)
    t=0
    for mode in MODES:
        for db,dc in product((1,-1),repeat=2):
            p=r.choice([7,8,10,13,17,23]); key=r.choices(range(26),k=p)
            j,k=r.randrange(p),r.randrange(p)
            dirs=[1,db,dc]; starts=[0,j,k]
            a,b,s=mode; left,right=ALPH[a],ALPH[b]
            pt=''.join(r.choices(STD,k=97)); ct=[]; dec=[]
            for i,x in enumerate(pt):
                row=0 if i<35 else (1 if i<66 else 2)
                start=[21,63,66][row]; q=starts[row]
                if dirs[row]<0:q+=LENS[row]-1
                u=key[(q+dirs[row]*(i-start))%p]
                y=right[(s*left.index(x)+u)%26]; ct.append(y)
                dec.append(left[(s*(right.index(y)-u))%26])
            assert ''.join(dec)==pt
            known=''.join(pt[i] for i in PLACES)
            d=needs(ct,known,mode); parts=segments(d,(13,16))
            result=set(fits(parts,p))
            assert (db,dc,j,k) in result and result==direct(parts,p)
            check_recipe(parts,detail(parts,p,(db,dc,j,k)))
            bad=list(d)
            # Keep every old key entry fixed, perturb exactly one required entry.
            bad[0]=(bad[0]+1)%26
            assert bad[0]!=key[0]
            if p<13:
                assert (db,dc,j,k) not in set(fits(segments(tuple(bad),(13,16)),p))
            t+=1
    return t

def study(case,verify=False):
    out={}
    for mode in MODES:
        d=needs(case['cipher'],case['known'],mode)
        n=len(set(d))
        carved=segments(d,(13,16))
        counts={}; example={}; relaxed={}
        for p in range(1,27):
            physical=set(fits(carved,p))
            if verify:assert physical==direct(carved,p)
            if physical:
                assert p>=n
                counts[p]=len(physical)
                for h in sorted(physical):
                    detail_p=detail(carved,p,h)
                    check_recipe(carved,detail_p)
                    if p not in example or example[p]['repeat_checks']<detail_p['repeat_checks']:
                        example[p]=detail_p
            if p<n:continue
            # One arbitrary split inside either block, plus the interblock break.
            for cut in (*range(1,13),*range(14,24)):
                parts=segments(d,tuple(sorted((cut,13))))
                h=next(fits(parts,p),None)
                if h is not None:
                    recipe=detail(parts,p,h)
                    check_recipe(parts,recipe)
                    relaxed[p]=dict(cut_after_packed_count=cut,**recipe)
                    break
            assert not physical or p in relaxed
        out['/'.join(map(str,mode))]=dict(distinct=n,shifts=d,carved_counts=counts,
            carved_max_check_examples=example,one_split_witnesses=relaxed)
    return out

def run():
    assert __debug__
    cases=json.loads(Path('inputs/cases.json').read_text())['cases']
    assert cases[-1]['id']=='K4' and cases[-1]['known']=='EASTNORTHEASTBERLINCLOCK'
    assert [len(x) for x in cases[-1]['cipher'].split()]==[97]
    t=plant(); controls={}
    for c in cases[24:-1]:
        r=study(c)
        controls[c['id']]={key:{'physical':list(v['carved_counts']),'any_one':list(v['one_split_witnesses'])}
                           for key,v in r.items()}
    main=study(cases[-1],True)
    return dict(controls=controls,planted=t,primary=main,complete=True)
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    print(json.dumps(run(),indent=2))
