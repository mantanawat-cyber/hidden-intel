"""Apply audit outputs and/or add new series to both datasets.
Usage: WORK_DIR=<folder with audit_out_*.json / new_*_<key>.json> python3 -I tools/final_merge.py [--audit a1,a2,...] [--new kuroko,haikyu]
WORK_DIR defaults to the current directory. Writes ../questions*.json, then runs hard_check.py."""
import json, os, subprocess, sys
T = os.path.dirname(os.path.abspath(__file__))
D = os.environ.get('WORK_DIR', os.getcwd())
H = os.path.join(T, '..', 'questions-hard.json')
N = os.path.join(T, '..', 'questions.json')
h = json.load(open(H)); n = json.load(open(N))
byid = {q['id']: q for q in h}

# 1. audit fixes
changed = 0
arg = lambda k: (sys.argv[sys.argv.index(k) + 1].split(',') if k in sys.argv else [])
for b in arg('--audit'):
    for qs in json.load(open(f'{D}/audit_out_{b}.json')).values():
        for q in qs:
            o = byid[q['id']]
            new8 = [{'type': c['type'], 'label': c['label'], 'text': c['text'], 'fits': sorted(c.get('fits', []))} for c in q['cards'][:8]]
            changed += sum(a != b for a, b in zip(new8, o['cards'][:8]))
            o['cards'] = new8 + o['cards'][8:]
print('audit cards changed:', changed)

# 2. new series
SPY = {'type': 'spy', 'label': '👀', 'text': 'แอบดูการ์ดในมือเพื่อน 1 ใบ โดยที่เพื่อนไม่รู้'}
for key in arg('--new'):
    for q in json.load(open(f'{D}/new_hard_{key}.json')):
        assert q['id'] not in byid, q['id']
        q['group'] = 'อนิเมะ'
        q['cards'] = [{'type': c['type'], 'label': c['label'], 'text': c['text'], 'fits': sorted(c.get('fits', []))} for c in q['cards'][:8]] + [dict(SPY), dict(SPY)]
        h.append(q); byid[q['id']] = q
    nids = {q['id'] for q in n}
    for q in json.load(open(f'{D}/new_normal_{key}.json')):
        assert q['id'] not in nids, q['id']
        q['group'] = 'อนิเมะ'
        q['cards'] = [{'type': c['type'], 'label': c['label'], 'text': c['text']} for c in q['cards'][:8]] + [dict(SPY), dict(SPY)]
        n.append(q)

for path, data in [(H, h), (N, n)]:
    with open(path, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
print('hard', len(h), '| normal', len(n))
sys.exit(subprocess.call([sys.executable, '-I', f'{T}/hard_check.py', H]))
