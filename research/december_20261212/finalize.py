from register import *
def finish(n,result,reason,findings,path):
    root=Path('../../ledger/experiments.jsonl')
    old=root.read_bytes()
    eid=f'K4-20261212-{n:04d}'
    item=next(json.loads(line) for line in reversed(old.splitlines()) if eid.encode() in line)
    assert item['result']=='predeclared'
    spec=item['fixed_parameters']
    for kind in ['code','inputs']: assert digest(spec[kind].keys())==spec[kind]
    item.update(result=result,reason=reason,global_scores={**findings,'artifact_sha256':sha(Path(path).read_bytes())},
                created_at=datetime.now(timezone.utc).isoformat(timespec='seconds'))
    item['artifacts'].append('research/december_20261212/'+path)
    append(root,old,item)
