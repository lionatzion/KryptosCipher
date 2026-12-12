"""Catalog search. The independent scalar checker uses no span filter."""
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import gzip, json, subprocess, tempfile, os

HERE=Path(__file__).resolve().parent
EXPECTED='7394cfd218f58e890a661c35341db0b5255c7693750c500649c2ead82e8c0175'

def stream(v):
    k=list(map(int,f'{v:05d}'))
    for i in range(5,97):
        k.append((k[i-5]+k[i-4])%10)
    return k

def recover(c, ix, a, v, sign):
    k=stream(v)
    mapping={}
    for x,i in zip(c['known'],ix,strict=True):
        d=(a.index(c['cipher'][i])-sign*k[i])%26
        assert mapping.setdefault(x,d)==d
    assert len(mapping)==len(set(mapping.values()))==13
    return dict(alphabet=a,sign=sign,primer=f'{v:05d}',plaintext_positions=mapping)

def scalar(c, ix, alph):
    # Compare consecutive appearances within each group, in sorted letter order.
    groups=[[ix[j] for j,y in enumerate(c['known']) if x==y] for x in sorted(set(c['known']))]
    pairs=[(u,v) for g in groups for u,v in zip(g,g[1:])]
    lookup=defaultdict(list)
    for v in range(100000):
        k=stream(v)
        for sign in (1,-1):
            lookup[bytes((sign*(k[u]-k[w]))%26 for u,w in pairs)].append((v,sign))
    queries=[(c['cipher'][u],c['cipher'][w]) for u,w in pairs]
    hits=[]
    matches=0
    for a in alph:
        signature=bytes((a.index(x)-a.index(y))%26 for x,y in queries)
        for v,s in lookup.get(signature,()):
            matches+=1
            k=stream(v)
            values={(a.index(c['cipher'][g[0]])-s*k[g[0]])%26 for g in groups}
            if len(values)==len(groups):
                hits.append(recover(c,ix,a,v,s))
    return matches,hits

def run(binary,cases,ix,catalog,alph):
    payload=(' '.join(map(str,ix))+'\n'+str(len(alph))+'\n').encode()+catalog
    payload+=''.join(f"{c['id']} {c['known']} {c['cipher']}\n" for c in cases).encode()
    lines=subprocess.check_output([binary],input=payload).decode().splitlines()
    out={}
    by_id={c['id']:c for c in cases}
    for line in lines:
        kind,name,u,v,s=line.split()
        batch=out.setdefault(name,dict(hits=[]))
        if kind=='hit':
            batch['hits'].append(recover(by_id[name],ix,alph[int(u)],int(v),int(s)))
        else:
            assert kind=='done' and len(batch['hits'])==int(s)
            batch.update(span_alphabets=int(u),equalities=int(v),survivors=int(s))
    assert list(out)==list(by_id)
    for c in cases:
        r=out[c['id']]
        if 'expected' in c:
            assert c['expected'] in r['hits']
        if 'excluded' in c:
            assert c['excluded'] not in r['hits']
    return out

def solve():
    assert __debug__, 'do not disable checks'
    data=json.loads(Path('inputs/cases.json').read_text())
    ix,cases=data['indices'],data['cases']
    catalog=gzip.decompress(Path('inputs/alphabets.txt.gz').read_bytes())
    assert sha256(catalog).hexdigest()==EXPECTED
    alph=catalog.decode().splitlines()
    assert len(alph)==len(set(alph))==617732
    assert all(''.join(sorted(a))=='ABCDEFGHIJKLMNOPQRSTUVWXYZ' for a in alph)
    out=dict(catalog_sha256=EXPECTED,alphabet_count=len(alph),primers=100000,signs=[1,-1],
             nominal_cells_per_case=200000*len(alph),pruning='necessary circular span, then exact difference join',
             scored=False,complete=True)
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'join'
        subprocess.run([os.environ.get('CXX','c++'),'-std=c++17','-O3','join.cpp','-o',binary],check=True)
        rows=run(binary,cases[:-1],ix,catalog,alph)
        for c in (cases[0],cases[5],cases[6]):
            r=rows[c['id']]
            assert scalar(c,ix,alph)==(r['equalities'],r['hits'])
        print('Catalog controls passed before K4',flush=True)
        assert cases[-1]['id']=='K4'
        rows.update(run(binary,cases[-1:],ix,catalog,alph))
        assert scalar(cases[-1],ix,alph)==(rows['K4']['equalities'],rows['K4']['hits'])
    out['scalar_crosschecks']=['plant0','tamper2','plant3','K4']
    out['cases']=rows
    return out

if __name__=='__main__':
    os.chdir(HERE)
    print(json.dumps(solve(),indent=2))
