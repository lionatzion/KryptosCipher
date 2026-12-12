"""Build the alphabet catalog and deterministic controls. No K4 model fit."""
from pathlib import Path
from hashlib import sha256
from random import Random
from string import ascii_uppercase as ABC
import argparse, json, gzip

def alphabet_variants(word):
    key = ''.join(dict.fromkeys(x for x in word.upper() if x in ABC))
    rest = ''.join(x for x in ABC if x not in key)
    base = key + rest
    yield base
    yield key + ''.join(sorted(rest, key=lambda x: (ord(x)-ord(key[-1]))%26)) if key else base
    yield ''.join(base[key.index(x)::len(key)] for x in sorted(key)) if key else base

def make_catalog(src, out):
    raw = Path(src).read_bytes()
    assert sha256(raw).hexdigest() == 'be41ad97963bf8dabedd5871d5d691596175269d540956b0f9965a885c2bbab9'
    d = raw.decode('ascii').splitlines()
    context = Path('inputs/context.txt').read_text().splitlines()
    alph = sorted({a for w in d+context for a in alphabet_variants(w.strip())})
    assert len(alph)==617732 and all(''.join(sorted(a))==ABC for a in alph)
    buf = ('\n'.join(alph)+'\n').encode('ascii')
    out.write_bytes(gzip.compress(buf,compresslevel=6,mtime=0))
    print('web2, context, alphabets, uncompressed SHA256:',len(d),len(context),len(alph),sha256(buf).hexdigest())

def cases():
    d = json.loads(Path('inputs/data.json').read_text())
    positions = [s+j for s,b in d['blocks'] for j in range(len(b))]
    letters = ''.join(b for s,b in d['blocks'])
    rng = Random(2026121201)
    perm = lambda s: ''.join(rng.sample(s,len(s)))
    out = []
    for j,seed in enumerate(['00000','00001','00475','80802','56201','11380','02531','90612','23832','51753','87922','99999']):
        word = ('ABSCISSA','KRYPTOS','ALEXANDERPLATZ','PALIMPSEST')[j%4]
        ca = list(alphabet_variants(word))[j%3]
        pa = perm(ABC)
        sign = (-1,1)[j%2]
        k = list(map(int,seed))
        while len(k)<97:
            k.append((k[-5]+k[-4])%10)
        p = rng.choices(ABC,k=97)
        for i,x in zip(positions,letters.translate(str.maketrans(ABC,perm(ABC)))):
            p[i] = x
        c = ''.join(ca[(pa.index(v)+sign*u)%26] for v,u in zip(p,k))
        assert ''.join(pa[(ca.index(v)-sign*u)%26] for v,u in zip(c,k))==''.join(p)
        a = ''.join(p[i] for i in positions)
        spec = dict(alphabet=ca,sign=sign,primer=seed,plaintext_positions={x:pa.index(x) for x in sorted(set(a))})
        out.append(dict(id=f'plant{j}',cipher=c,known=a,expected=spec))
        idx = positions[a.index(a[0],1)]
        tampered = c[:idx]+ca[(ca.index(c[idx])+1)%26]+c[idx+1:]
        out.append(dict(id=f'tamper{j}',cipher=tampered,known=a,excluded=spec))
    for kind in ('shuffle','uniform'):
        for j in range(16):
            c = perm(d['cipher']) if kind=='shuffle' else ''.join(rng.choices(ABC,k=97))
            out.append(dict(id=f'{kind}{j}',cipher=c,known=letters))
    out.append(dict(id='K4',cipher=d['cipher'],known=letters))
    Path('inputs/cases.json').write_text(json.dumps(dict(indices=positions,cases=out),indent=2)+'\n')

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--dictionary',default='/usr/share/dict/web2')
    ap.add_argument('--out',type=Path,default=Path('inputs/alphabets.txt.gz'))
    a=ap.parse_args()
    make_catalog(a.dictionary,a.out)
    cases()
