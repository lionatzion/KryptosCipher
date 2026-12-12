"""Append an experiment to this working project's ledger. Replay does not require this script."""
from datetime import datetime, timezone
from pathlib import Path
from hashlib import sha256
import json,sys
def dump(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(buf): return sha256(buf).hexdigest()
def digest(paths): return {p:sha(Path(p).read_bytes()) for p in paths}
def register(n,name,code,data,free,cost,domain,accept,deny):
    ledger=Path('../../ledger/experiments.jsonl')
    old=ledger.read_bytes()
    assert sha(old[:92257])=='6a209b77ce25459045cddd8d5cae91089b080d174d841f1699b1a37783b755dd'
    eid=f'K4-20261212-{n:04d}'
    assert eid.encode() not in old and old.endswith(b'\n')
    spec=f'protocol{n}.md'
    inp=digest([spec,'inputs/data.json']+data)
    sol=digest(code)
    item=dict(experiment_id=eid,created_at=datetime.now(timezone.utc).isoformat(timespec='seconds'),
        hypothesis_family=name,track='construction',inputs_hash=sha(dump(inp).encode()),
        solver_hash=sha(dump(sol).encode()),assumptions=['Original alignment and all 24 confirmed letters.',
        'November roadmap, no privileged period 27, no candidate scoring or substitution for missing data.'],
        fixed_parameters=dict(inputs=inp,code=sol,project_revision='2f87cdb3258471e50b282b90b3dd5f49afbc5cd4',
        preceding_ledger_sha256=sha(old)),searched_parameters=domain,parameter_count=free,complexity_cost=cost,
        predeclared_pass_condition=accept,predeclared_fail_condition=deny,anchors_preserved=True,
        fixed_residues_matched=0,predicted_free_residues={},full_plaintext='',reencryption_exact=False,
        global_scores={},masked_island_scores={},null_percentile=None,multiple_test_adjusted_significance=None,
        result='predeclared',reason='Frozen before K4 execution. No P27 key tested. See '+spec,
        artifacts=['research/december_20261212/'+p for p in inp.keys()|sol.keys()])
    item['artifacts'].sort()
    append(ledger,old,item)
def append(ledger,old,item):
    schema=json.loads(Path('../../schemas/experiment.schema.json').read_text())
    assert set(item)==set(schema['required'])==set(schema['properties'])
    assert ledger.read_bytes()==old
    line=(dump(item)+'\n').encode()
    with ledger.open('ab') as f: f.write(line)
    assert ledger.read_bytes()==old+line
    Path('results/ledger_delta.jsonl').write_bytes((old+line)[92257:])
    print(item['experiment_id'],item['result'],sha(line))
