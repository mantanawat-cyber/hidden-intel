"""Validate audit_out_<batch>.json against audit_in_<batch>.json. Usage: WORK_DIR=<folder> python3 -I tools/audit_check.py <batch>"""
import json, sys, os, re
D = os.environ.get('WORK_DIR', os.getcwd())
b = sys.argv[1]
src = json.load(open(f'{D}/audit_in_{b}.json'))
out = json.load(open(f'{D}/audit_out_{b}.json'))
errs, changed = [], 0
for series, qs in src.items():
    ids = {q['id'] for q in qs}
    got = {q['id']: q for q in out.get(series, [])}
    for q in qs:
        o = got.get(q['id'])
        if not o: errs.append(f'{q["id"]}: missing'); continue
        if o.get('answer') != q['answer']: errs.append(f'{q["id"]}: answer changed')
        cs = o['cards']
        if [c['type'] for c in cs] != [c['type'] for c in q['cards']]:
            errs.append(f'{q["id"]}: type order changed'); continue
        names = {w for p in re.split(r'[()/,]', q['answer']) for w in [p.strip(), *p.split()] if len(w.strip()) >= 3}
        common = None
        for i, c in enumerate(cs):
            f = set(c.get('fits', []))
            if c != q['cards'][i]: changed += 1
            if q['id'] in f: errs.append(f'{q["id"]}#{i}: fits contains itself')
            if not f <= ids: errs.append(f'{q["id"]}#{i}: fits outside series {sorted(f - ids)}')
            if len(c['text']) > 90: errs.append(f'{q["id"]}#{i}: text {len(c["text"])} chars')
            need = {'easy': 2, 'medium': 1}.get(c['type'], 0)
            if len(f) < need: errs.append(f'{q["id"]}#{i} {c["type"]}: fits {len(f)} < {need}')
            for nm in names:
                if nm.strip().lower() in (c['text'] + ' ' + c['label']).lower(): errs.append(f'{q["id"]}#{i}: answer name "{nm.strip()}" in card')
            common = f if common is None else common & f
        if common: errs.append(f'{q["id"]}: not unique, all 8 cards also fit {sorted(common)}')
print('PASS' if not errs else f'FAIL ({len(errs)})', f'| cards changed: {changed}')
for e in errs[:40]: print(' ', e)
