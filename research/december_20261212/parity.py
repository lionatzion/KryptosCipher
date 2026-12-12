"""Test affine shift generators after eliminating an arbitrary inner alphabet."""
import json,random,os,subprocess,tempfile,sys
from string import ascii_uppercase as STD
from pathlib import Path
KA='KRYPTOSABCDEFGHIJLMNQUVWXZ'

def differences(idx,plain):
    first={}
    pairs=[]
    for i,v in zip(idx,plain,strict=True):
        if v in first:pairs.append((first[v],i))
        else:first[v]=i
    assert len(pairs)==11
    return pairs

def targets(cipher,a,b,pairs):
    return [(a.index(cipher[j])-a.index(cipher[i])-b*((j&1)-(i&1)))%13 for i,j in pairs]

def search(binary,pairs,y):
    seq=[len(y)]+[q for p in pairs for q in p]+[q for t in y for q in t]
    lines=subprocess.check_output([binary],input=' '.join(map(str,seq)),text=True).splitlines()
    assert lines[-1].startswith('ranks ')
    ranks=list(map(int,lines[-1].split()[1:]))
    assert sum(ranks)==13**5
    found=[[] for _ in y]
    for line in lines[:-1]:
        t,v,r=map(int,line.split())
        found[t].append(dict(taps=[v//13**j%13 for j in range(5)],rank=r))
    return ranks,found

def controls(binary,indices,letters,pairs):
    rng=random.Random(2026121204)
    y=[]; actual=[]
    for j in range(16):
        a=(STD,KA)[j%2]; b=(0,1,-1,0)[(j//2)%4]
        taps=[rng.randrange(13) if h<=j%5 else 0 for h in range(5)]
        const=rng.randrange(13)
        u=[rng.randrange(13) for _ in range(5)]
        for i in range(5,97):u.append((const+sum(t*u[i-h-1] for h,t in enumerate(taps)))%13)
        if b: key=[2*x+((i+int(b<0))%2) for i,x in enumerate(u)]
        else: key=[(x+13*rng.randrange(2))%26 for x in u]
        p=rng.choices(STD,k=97); m=''.join(rng.sample(STD,26))
        t=''.join(rng.sample(STD,26))
        for h,x in zip(indices,letters):p[h]=t[STD.index(x)]
        c=''.join(a[(m.index(v)+k)%26] for v,k in zip(p,key))
        assert all(m[(a.index(x)-k)%26]==v for x,k,v in zip(c,key,p))
        y.append(targets(c,a,b,pairs)); actual.append(taps)
        i=pairs[0][1]
        bad=c[:i]+a[(a.index(c[i])+1)%26]+c[i+1:]
        assert targets(bad,a,b,pairs)[0]!=y[-1][0]
        y.append(targets(bad,a,b,pairs))
    ranks,found=search(binary,pairs,y)
    for j,a in enumerate(actual):
        assert a in [s['taps'] for s in found[2*j]]
        assert a not in [s['taps'] for s in found[2*j+1]]
    return dict(planted=len(actual),tampered=len(actual),ranks=ranks)

def run():
    assert __debug__
    data=json.load(open('inputs/cases.json'))
    idx=data['indices']
    cases=data['cases'][24:]
    assert len(cases)==33 and cases[-1]['id']=='K4'
    letters='EASTNORTHEASTBERLINCLOCK'
    pairs=differences(idx,letters)
    models=[('STD',0),('STD',1),('STD',-1),('KA',0),('KA',1),('KA',-1)]
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'field'
        subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','field.cpp','-o',binary],check=True)
        check=controls(binary,idx,letters,pairs)
        print('Parity controls passed',file=sys.stderr,flush=True)
        y=[]; rows={}
        for c in cases:
            assert c['known']==letters
            r=rows[c['id']]={}
            for name,b in models:
                a=STD if name=='STD' else KA
                y.append(targets(c['cipher'],a,b,pairs))
                r[f'{name}/{b}']=dict(alternating_parity_compatible=all(
                    (a.index(c['cipher'][j])-a.index(c['cipher'][i])+i-j)%2==0 for i,j in pairs))
        ranks,found=search(binary,pairs,y)
        assert ranks==check['ranks']
        for r,hits in zip((v for case in rows.values() for v in case.values()),found,strict=True):
            r['consistent_mod13_taps']=hits
    return dict(complete=True,coefficient_vectors=13**5,controls=check,pairs=pairs,cases=rows)
if __name__=='__main__':
    os.chdir(Path(__file__).resolve().parent)
    print(json.dumps(run(),indent=2))
