"""Verify all registrations and generated results without modifying project evidence."""
from pathlib import Path
from hashlib import file_digest,sha256
import json,gzip,io,os,sys,subprocess
os.chdir(Path(__file__).resolve().parent)
def sha(p):
    with open(p,'rb') as f:return file_digest(f,'sha256').hexdigest()
def as_digest(o):
    return sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def uncompressed(p):
    with gzip.open(p,'rb') as f:return file_digest(f,'sha256').hexdigest()
def main():
    assert __debug__
    delta=Path('results/ledger_delta.jsonl').read_bytes()
    records=[json.loads(r) for r in delta.splitlines()]
    assert len(records)==12
    root=Path('../../ledger/experiments.jsonl')
    if root.exists() and Path.cwd().name=='december_20261212':
        b=root.read_bytes()
        assert sha256(b[:92257]).hexdigest()=='6a209b77ce25459045cddd8d5cae91089b080d174d841f1699b1a37783b755dd'
        assert b[92257:].startswith(delta)
        for j,rec in enumerate(records[::2]):
            assert sha256(b[:92257]+b''.join(delta.splitlines(True)[:2*j])).hexdigest()==rec['fixed_parameters']['preceding_ledger_sha256']
    # The public package splits the frozen gzip file at byte boundaries.
    parts = [Path(f'results/gromark.json.gz.part{i:02d}') for i in range(1, 7)]
    stream = b''.join(part.read_bytes() for part in parts)
    assert sha256(stream).hexdigest() == '11ed160fdc671296d13086242a45911d35e517381664fd5f6cf6f61e649384d5'
    with gzip.GzipFile(fileobj=io.BytesIO(stream)) as f:
        raw=file_digest(f,'sha256').hexdigest()
    del stream
    assert raw==read('results/catalog_summary.json')['raw_sha256']
    paths=['gromark','bounds','rows','parity','next_letter','comparison']
    for j,s in enumerate(paths):
        start,end=records[j*2:j*2+2]
        assert start['experiment_id']==end['experiment_id']==f'K4-20261212-{j+1:04d}'
        assert start['result']=='predeclared' and end['result'] in {'passed','failed'}
        assert start['fixed_parameters']==end['fixed_parameters']
        for kind,field in [('inputs','inputs_hash'),('code','solver_hash')]:
            d=start['fixed_parameters'][kind]
            assert as_digest(d)==start[field]==end[field]
            for path,h in d.items(): assert sha(path)==h,path
        assert end['global_scores']['artifact_sha256']==(raw if j==0 else sha('results/'+s+'.json'))
    assert uncompressed('inputs/alphabets.txt.gz')==read('results/catalog_summary.json')['catalog_sha256']
    for path,h in records[7]['global_scores']['second'].items():assert sha(path)==h
    assert sha('results/independent_next.json')==records[9]['global_scores']['independent']['results/independent_next.json']
    for path in ['results/independent_bounds.json','verify_bounds.py']:assert sha(path)==records[3]['global_scores'][path]
    inp=read('inputs/data.json')
    cases=read('inputs/cases.json')
    assert len(inp['cipher'])==97 and cases['cases'][-1]['cipher']==inp['cipher']
    assert cases['indices']==[start+j for start,b in inp['blocks'] for j,x in enumerate(b)]
    assert cases['cases'][-1]['known']==''.join(b for start,b in inp['blocks'])
    from setup_inputs import alphabet_variants
    stock=set(gzip.decompress(Path('inputs/alphabets.txt.gz').read_bytes()).decode().splitlines())
    assert len(stock)==617732 and all(a in stock for a in alphabet_variants('ALEXANDERPLATZ'))
    summary=read('results/next_letter.json')
    assert sorted((max(q['counts']),q['position']) for q in summary['positions'])[0]==(19,53)
    assert sum(q['counts'].count(0) for q in summary['positions'])==27
    assert all(x in next(q for q in summary['positions'] if q['position']==i)['forbidden']
               for i,x in read('results/comparison.json')['alone_incompatible'])
    assert records[10]['searched_parameters']['text_sha256']==read('results/comparison.json')['sha256']
    print('Six experiment input, code and output hashes verified. Controls and ciphertext align.')
    if Path('SHA256SUMS').exists():
        for line in Path('SHA256SUMS').read_text().splitlines():
            h,path=line.split('  ',1)
            assert sha(path)==h,path
        print('Package manifest verified.')
    if '--replay' in sys.argv:
        for script,log in [('bounds','bounds'),('verify_bounds','independent_bounds'),('rows','rows'),('parity','parity'),
                 ('verify_parity','independent_parity'),('next_letter','next_letter'),('check_next','independent_next')]:
            assert json.loads(subprocess.check_output([sys.executable,script+'.py']))==read('results/'+log+'.json'),script
            print(script,'matched',flush=True)
        if '--catalog' in sys.argv:
            # The all-zero planted key admits the whole alphabet catalog for
            # both signs. Hash the original output without a second large file.
            with subprocess.Popen([sys.executable,'gromark.py'],stdout=subprocess.PIPE) as proc:
                assert proc.stdout.readline().strip()==b'Catalog controls passed before K4'
                assert file_digest(proc.stdout,'sha256').hexdigest()==raw
                assert proc.wait()==0
            print('Catalog matched.')
if __name__=='__main__':main()
