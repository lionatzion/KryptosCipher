"""Build the single file report from the archived evidence."""
from pathlib import Path
import json,os,string
os.chdir(Path(__file__).resolve().parent)
def read(name):return json.loads(Path(name+'.json').read_text())
d=read('inputs/data')
raw=read('results/next_letter')
pos={r['position']:r for r in raw['positions']}
fixed={start+j+1:x for start,b in d['blocks'] for j,x in enumerate(b)}
parts=[]
for start,finish in [(1,4),(5,35),(36,66),(67,97)]:
    parts.append(f'<span class="range">{start}–{finish}</span>')
    if start==1:parts.append('<span style="grid-column:span 27" aria-hidden="true"></span>')
    for i in range(start,finish+1):
        c=d['cipher'][i-1]
        css='fixed' if i in fixed else 'here' if pos[i]['forbidden'] else ''
        label=f'Position {i}, ciphertext {c}'+(f', confirmed {fixed[i]}' if i in fixed else '')
        attr='disabled' if i in fixed else 'aria-pressed="'+str(i==53).lower()+'"'
        parts.append(f'<button class="cell {css}" data-pos="{i}" title="{label}" aria-label="{label}" {attr}>{c}</button>')
options=''.join(f'<option value="{i}" '+('selected' if i==53 else '')+f'>{i} · {v["cipher"]}</option>' for i,v in pos.items())
choices=''.join(f'<button class="choice" data-letter="{x}"><b>{x}</b><span>{n}</span></button>' for x,n in zip(string.ascii_uppercase,pos[53]['counts']))
ex=[f'<tr><td>{i}</td><td>{v["cipher"]}</td><td>{", ".join(v["forbidden"])}</td></tr>' for i,v in pos.items() if v['forbidden']]
z=''.join('<table><thead><tr><th>Position</th><th>Carved</th><th>Ruled out</th></tr></thead><tbody>'+''.join(chunk)+'</tbody></table>' for chunk in [ex[:10],ex[10:]])
rows=''
for model,r in read('results/rows')['primary'].items():
    p,c,s=model.split('/')
    rows+=f'<tr><td>{p} / {c}</td><td>{"+" if s=="1" else "−"}</td><td>{r["distinct"]}</td><td>{min(map(int,r["carved_counts"]))}</td><td>{min(map(int,r["one_split_witnesses"]))}</td></tr>'
template=Path('report.template.html').read_text()
for key,value in dict(CELLS=''.join(parts),OPTIONS=options,CHOICES=choices,ZEROS=z,ROWS=rows,DATA=json.dumps(raw,separators=(',',':'))).items():
    assert template.count('@@'+key+'@@')==1
    template=template.replace('@@'+key+'@@',value)
assert '@@' not in template
Path('Kryptos-K4-2026-12-12.html').write_text(template)
