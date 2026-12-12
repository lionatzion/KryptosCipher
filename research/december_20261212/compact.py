"""Make a lossless gzip copy and a human sized record without repeating the all-zero plant."""
import json,gzip,hashlib,shutil,sys
from pathlib import Path
from tempfile import TemporaryDirectory
def compact(file,destination):
    with file.open('rb') as raw:
        h=hashlib.file_digest(raw,'sha256').hexdigest()
    with file.open('rb') as raw, gzip.GzipFile(filename=str(destination),mode='xb',compresslevel=5,mtime=0) as out:
        shutil.copyfileobj(raw,out,1<<20)
    with gzip.open(destination,'rb') as out:
        assert hashlib.file_digest(out,'sha256').hexdigest()==h
    with file.open() as f:
        start=f.read(1024)
        f.seek(file.stat().st_size-100000)
        end=f.read()
    x=json.loads(start.split('"hits": [',1)[0]+'"hits": ['+end[end.index('],\n      "span_alphabets": 617732'):])
    p=x['cases']['plant0']
    assert p['survivors']==1235464
    del p['hits']
    p['exact_set']='For primer 00000 both signs work with every catalog alphabet. M(P) = A(C).'
    x['raw_sha256']=h
    return x
if __name__=='__main__':
    raw=Path('results/gromark.json')
    x=compact(raw,Path('results/gromark.json.gz'))
    assert x['raw_sha256']==json.loads(Path('results/ledger_delta.jsonl').read_text().splitlines()[1])['global_scores']['artifact_sha256']
    Path('results/catalog_summary.json').write_text(json.dumps(x,indent=2)+'\n')
    print('Verified raw hash',x['raw_sha256'])
    raw.unlink()
