"""Structural leak check for questions-hard.json (or a given file).
Usage: python3 -I tools/hard_check.py [path]  (defaults to ../questions-hard.json)"""
import json, sys, re
import os
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'questions-hard.json')
d = json.load(open(P))
series = {q['id']: q['anime'] for q in d}
ids = [q['id'] for q in d]
errs = []
if len(ids) != len(set(ids)): errs.append('duplicate ids')
ORDER = ['easy'] * 3 + ['medium'] * 3 + ['hard'] * 2 + ['spy'] * 2

def name_parts(ans):
    parts = re.split(r'[()/,]', ans)
    out = set()
    for p in parts:
        p = p.strip()
        if len(p) >= 3: out.add(p)
        for w in p.split():
            if len(w) >= 3 and w.lower() not in {'the', 'and', 'san', 'kun', 'chan'}: out.add(w)
    return out

for q in d:
    i = q['id']
    if q.get('group') not in ('อนิเมะ', 'สัตว์', 'ซีรีส์ไทย', 'หนังไทย'): errs.append(f'{i}: bad group')
    if [c['type'] for c in q['cards']] != ORDER: errs.append(f'{i}: card order {[c["type"] for c in q["cards"]]}')
    common = None
    names = name_parts(q['answer'])
    for k, c in enumerate(q['cards'][:8]):
        f = set(c.get('fits', []))
        need = {'easy': 2, 'medium': 1}.get(c['type'], 0)
        if len(f) < need: errs.append(f'{i}#{k} {c["type"]} fits {len(f)} < {need}')
        if i in f or any(series.get(x) != q['anime'] for x in f): errs.append(f'{i}#{k} bad fit ids {sorted(f)}')
        if len(c['text']) > 90: errs.append(f'{i}#{k} text {len(c["text"])} chars')
        common = f if common is None else common & f
        for nm in names:
            if nm.lower() in (c['text'] + ' ' + c['label']).lower():
                errs.append(f'{i}#{k}: answer name "{nm}" in card')
    if common: errs.append(f'{i}: not unique, all 8 also fit {sorted(common)}')
print(f'{len(d)} questions | errors: {len(errs)}')
for e in errs: print(' ', e)
sys.exit(1 if errs else 0)
